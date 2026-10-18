# runtime 符合規範（conformance）合約（Runtime Conformance Contract）

> 原文：[docs/developer_guide/runtime_conformance.md](../../../docs/developer_guide/runtime_conformance.md) · 最後對齊 `55c0e82053` · EN blob: `bd643fa52c07da405434a6a63ef9a36fb3ea3f1a`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 runtime 符合規範（conformance）合約——把[設計原則（Design Principles）](../../../docs/developer_guide/design_principles.md)選定的政策對應到「實作位置 → 代表性檢查 → 已知限制」的證據索引。四個條目：證據與結果溯源（provenance）（在途（inflight）逾時的本地解析、`reconciliation=true` 與提交保留）、回呼（callback）順序與所有權（ownership）（私有派發原語與 running loop 排空、啟用前尚缺的序列測試覆蓋）、恢復（啟動對帳（reconciliation）的終態成交（fill）恢復），以及過載處理（無界 channel、私有上限與佇列監控訊號）。判讀姿勢：各節帶自己的原始碼基準（歷史基準或審查版），點名的測試是原始碼引用而非測試執行記錄，條目也不認證每個 adapter 或失敗模式。與 [testing.md](../../../docs/developer_guide/testing.md)（測試方法論總論）及兩份 spec 測試頁（adapter 驗收矩陣）分工：本頁回答「設計要求落在哪些程式碼與測試、還缺什麼」，是 design_principles 證據與權威面的落地對照。

## 正文

使用本參考，為選定的[設計原則](../../../docs/developer_guide/design_principles.md)定位實作邊界與代表性檢查。

各節分別記錄自己的原始碼基準。原始碼連結相對於本文件的修訂版解析。除非標示為歷史，基準指該節證據所用的修訂版。較新的行為以本文件修訂版上的連結原始碼與測試為準。兩者皆不對未來變更構成保證。

各條目描述 Rust 原始碼與測試覆蓋。它們不認證每個 adapter、Python 進入點、配置或失敗模式。點名的測試是原始碼引用，不是測試執行記錄。

## 證據與結果溯源（provenance）

歷史原始碼基準：[46f87cd1b7af576495418761bbf11db23e89124c](https://github.com/nautechsystems/nautilus_trader/commit/46f87cd1b7af576495418761bbf11db23e89124c)。
以下的提交保留行為，由本文件修訂版上的連結原始碼與測試涵蓋。

[執行政策（execution policies）](../../../docs/concepts/execution/policies.md#terminal-reconciliation-provenance)區分 venue 證據與本地政策解析。在 Rust 的 live execution manager 中，`check_inflight_orders` 對配置的重試耗盡處理如下：

- **已提交的委託（order）**：提交保留不適用時，manager 產生以 `INFLIGHT_TIMEOUT` 為原因的駁回（rejected）。
- **待處理的更新與取消**：除非委託（order）從未被接受且要求保留，manager 產生 `OrderCanceled`。

這些事件帶有 `reconciliation=true`。在 `SubmissionRecoveryPolicy::RetainUnresolved` 之下、或當委託（order）的 client 從 `retain_unresolved_submissions` 回傳 `true` 時，manager 會保留未經確認（acknowledgment）的委託（order）。

- **實作**：[Execution manager](../../../crates/live/src/execution/manager.rs)：`check_inflight_orders`、`register_submission_retention`、`submission_is_retained` 與 `resolve_missing_order`。
- **代表性檢查**：[Manager 整合測試](../../../crates/live/tests/integration/manager.rs)：`test_inflight_order_generates_rejection_after_max_retries`、`test_retained_submission_survives_recovery_and_accepts_late_evidence`、`test_check_open_orders_submitted_missing_at_venue_obeys_recovery_policy`、`test_inflight_pending_update_generates_canceled` 與 `test_inflight_pending_cancel_generates_canceled`。
- **限制**：重試耗盡不能確立 venue 結果。僅有對帳（reconciliation）旗標無法區分 venue 回報與本地政策解析，且 `OrderCanceled` 沒有原因欄位。消費端需要伴隨的輸入與日誌，才能保住這一區分。

## 回呼（callback）順序與所有權（ownership）

原始碼審查版：[16f2163a3cefd5ae212cbddda7dc5253f8fe0bbc](https://github.com/nautechsystems/nautilus_trader/commit/16f2163a3cefd5ae212cbddda7dc5253f8fe0bbc)。

[回呼（callback）派發合約（callback dispatch contract）](../../../docs/developer_guide/callback_dispatch.md)要求跨收受者的發布順序與元件獨佔存取。私有的 Rust 原語會保留發布順序，並拒絕對同一配置（allocation）重疊的受檢存取。production 的回呼（callback）遞送不使用這些原語。回測使用邊界排空（drain）與回呼（callback）清理（teardown）。live 的 running loop 會在選取下一個事件之前使用有界排空，並在待處理批次之間進行讓出與停止檢查。

runtime 在少數幾個明確的所有權（ownership）邊界上掌管排程。啟動與關閉路徑在啟用之前，仍需要所有權（ownership）與排程覆蓋。這不要求在每個生命週期或沖刷（flush）方法中都有排空。

- **live 啟動**：成功啟動後，第一次 running loop 排空即是既有的遞送邊界。
- **live 銷毀**：在 kernel 銷毀之後釋放被保留的 runner，接著嘗試回呼（callback）清理。外部根仍可能阻擋清除。
- **獨立生命週期**：`start`／`stop` 沒有連續的佇列回呼（callback）遞送排程，保有既有的同步行為。

[live 生命週期合約](../../../docs/developer_guide/callback_dispatch.md#live-startup-and-standalone-lifecycle)將初始的佇列啟用限制於 Rust `run`／`run_with_mode` 與 Python `run`／`run_async`。啟用必須在接納回呼（callback）之前，拒絕以獨立啟動進行的佇列遞送。該拒絕尚未實作。

- **實作**：

  | 原始碼                                                       | 符號                                              |
  | ------------------------------------------------------------ | ---------------------------------------------------- |
  | [Dispatch](../../../crates/common/src/actor/dispatch.rs)     | `PublicationScope` 與 `drain`。                      |
  | [配置存取](../../../crates/common/src/actor/access.rs)       | `AllocationGuard`。                                   |
  | [Live 有界排空](../../../crates/live/src/dispatch.rs)        | `drain_callbacks` 包裹 `actor::drain_callbacks`。    |
  | [Runner](../../../crates/live/src/runner.rs)                 | `AsyncRunner::run`。                                  |
  | [Live node](../../../crates/live/src/node/mod.rs)            | `run_with_mode` 與 `dispose`。                       |

- **代表性檢查**：

  - dispatch 模組中的 `nested_publication_reserves_all_outer_recipients` 檢查巢狀發布中跨外層收受者的順序。
  - access 模組中的 `test_actor_and_component_views_share_access` 檢查跨視圖的互斥。
  - runner 模組中的 `test_runner_callback_failure_stops_before_next_command` 檢查失敗傳播、待處理訊息的保留，以及 fatal 閂鎖（fatal latch）。
  - runner 模組中的 `test_runner_stop_preserves_messages_and_channel_only_scheduling` 檢查停止之後的有序重用，且僅 channel 工作不額外讓出。
  - live node 模組中的 `test_callback_failure_stops_later_live_events` 檢查失敗行為。失敗必須停止後續的事件派發與 trader，並將閂鎖保留到銷毀為止。
  - live node 模組中的 `test_dispose_releases_retained_callback_roots` 檢查 runner 所有權（ownership）的釋放與 fatal 閂鎖的清理。它也檢查外部根存在時的拒絕，以及銷毀時的錯誤診斷。
  - live node 模組中的 `test_dispose_releases_stop_generated_callback_roots` 檢查銷毀會釋放停止時產生的有根訊息，而不遞送它們。
- **限制**：這些檢查無法確立 production 的回呼（callback）順序或所有權（ownership）安全性。runtime 整合必須在排空之前結束外層包裹的可變借用，並保住 native、Python 與動態後端的生命週期資格。未受檢的存取位於私有的配置（allocation）guard 之外。

  在啟用之前，透過真實 native 與 Python 元件驗證確切回呼（callback）序列的測試，必須確立確定性的順序。此要求適用於同步核心與回測（backtesting）。覆蓋必須包含巢狀發布、扇出（fan-out）、回呼（callback）產生的命令、同時間戳工作，以及跨有界趟次的延續。僅有最終計數與餘額，並不能證明順序。見[啟用要求](../../../docs/developer_guide/callback_dispatch.md#activation-requirements)。

## 恢復（Recovery）

原始碼基準：[46f87cd1b7af576495418761bbf11db23e89124c](https://github.com/nautechsystems/nautilus_trader/commit/46f87cd1b7af576495418761bbf11db23e89124c)。

對啟用了執行對帳（reconciliation）的 Rust live node，啟動會在啟動 trader 元件之前先執行對帳（reconciliation）。對帳（reconciliation）錯誤會中止啟動。以下的啟動整合測試透過測試執行客戶端供給終態的委託（order）與成交（fill）回報。它檢查恢復後的數量、價格、交易識別、手續費、部位（position）數量與終態狀態。

- **實作**：[Live node](../../../crates/live/src/node/mod.rs)：`perform_startup_reconciliation` 及其呼叫端。
- **代表性檢查**：[Node 整合測試](../../../crates/live/tests/integration/node.rs)：`test_live_node_startup_recovers_terminal_fill_exactly`。
- **限制**：此檢查涵蓋基於回報的啟動恢復，不含後備儲存（backing store）的持久性、監督器（supervisor）重啟或任意 panic 恢復。對帳（reconciliation）可以停用。事件儲存（event store）重放也會跳過 live client 連線與對帳（reconciliation）。venue 完整性仍受[對帳（reconciliation）政策](../../../docs/concepts/execution/policies.md#reconciliation-authority)約束。

## 過載處理（Overload handling）

原始碼審查版：[16f2163a3cefd5ae212cbddda7dc5253f8fe0bbc](https://github.com/nautechsystems/nautilus_trader/commit/16f2163a3cefd5ae212cbddda7dc5253f8fe0bbc)。

[live runner](../../../docs/concepts/live.md#dispatch-priority-and-overload-behavior)使用無界的訊息 channel。輪詢優先順序不對生產端施加背壓，也不設佇列深度上限。私有的回呼（callback）派發器另行強制保留計數、已知儲存與回呼（callback）鏈的上限。

- **實作**：[Runner](../../../crates/live/src/runner.rs)：`AsyncRunner::new` 與 `recv`；[Dispatch](../../../crates/common/src/actor/dispatch.rs)：準入計量與 `drain`。
- **代表性檢查**：runner 模組中的 `test_recv_processes_system_event_before_command` 檢查該 channel 對的優先順序；dispatch 模組中的 `event_count_limit_latches_after_exact_capacity` 與 `progress_limit_persists_between_bounded_drains` 檢查私有上限。
- **限制**：單一輪詢順序測試不能證明持續負載下的有界延遲或進展。私有回呼（callback）上限不約束 live runner 佇列或整個程序的記憶體。儘管 running loop 排空已實作，production 回呼（callback）啟用與 live 生命週期的所有權（ownership）覆蓋仍是整合需求。佇列監控提供營運訊號，但不會自動節流（throttling）feed 或停止交易。
