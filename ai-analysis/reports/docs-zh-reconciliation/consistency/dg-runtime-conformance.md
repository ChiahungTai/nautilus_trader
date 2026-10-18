# 文檔品質檢查報告 — developer_guide/runtime_conformance.md

**檔案**: `ai-analysis/docs-zh/developer_guide/runtime_conformance.md`（89 行，working tree 未 commit 版本，W2b 新頁批）
**基準**: EN `docs/developer_guide/runtime_conformance.md`（141 行，blob `bd643fa52c07da405434a6a63ef9a36fb3ea3f1a`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔（flash）· 新頁批複驗
**整體評分**: **98/100**（🔴 0／🟡 0／🟢 1）

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `bd643fa5…`；EN 檔乾淨 → **對齊新鮮** |
| 標題對位 | 結構腳本（略過 導讀/譯註） | **5/5 同序同級**（H1＋Evidence and outcome provenance→證據與結果溯源（provenance）＋Callback ordering and ownership→回呼（callback）順序與所有權（ownership）＋Recovery→恢復（Recovery）＋Overload handling→過載處理（Overload handling）） |
| code blocks／表格 | fence／pipe 計數 | EN 0 組、ZH 0 組（本頁 EN 無 code block；實作表 5 列在 50-56 行，pipe 行 ZH=EN=7 含表頭分隔） |
| 行內 token | 腳本反查 | EN 46 個（41 uniq）**0 missing**（`check_inflight_orders`、`SubmissionRecoveryPolicy::RetainUnresolved`、`retain_unresolved_submissions`、`perform_startup_reconciliation`、16 個測試名、兩個 40-hex commit）——receipt「zh 側多出 3 項＝檔頭 hash×2＋導讀重提」宣稱複驗成立 |
| 原始碼連結與符號（獨立複驗） | `[ -f ]`＋`rg` 於 working tree | 8 個連結目標**全存在**（dispatch.rs／access.rs／live/src/dispatch.rs／runner.rs／node/mod.rs／execution/manager.rs／tests/integration/manager.rs／node.rs）；`PublicationScope`×25、`AllocationGuard`×14、`AsyncRunner`×55、`drain_callbacks`（live:23）、`run_with_mode`（node:1092）、`perform_startup_reconciliation`（node:528/909）、`resolve_missing_order`（manager:2610/3665）、`retain_unresolved_submissions`／`register_submission_retention`／`submission_is_retained`／`check_inflight_orders` 全部在場 |
| 測試名存在（獨立複驗） | `rg` 全 crates | **16 個點名測試全數存在**於所指模組（dispatch／access／runner／node 整合／manager 整合）——receipt 事實抽查擴大為全量複驗 |
| term_gate | corpus 跑法 | **exit 0**（330 strict B-pairs, 0 bare occurrences）——receipt 首輪導讀「在途」裸用已修為「在途（inflight）逾時」（8 行） |
| link_check | corpus 跑法 | **exit 0**（1968 links all resolve）——本頁 27 條連結（相對路徑＋4 個外部 GitHub commit URL＋EN 錨點）全解析 |

## 檢查結果

### 1. 自洽性 ✅

- 頁題「runtime 符合規範（conformance）合約」與 design_principles.md 連入詞對（L8/L14/L141，receipt 宣稱）同形；全頁主詞統一。
- **基準標籤三元組**嚴格對位（receipt 易錯點 1 複驗成立）：「歷史原始碼基準」（20、73 行＝Historical source baseline）／「原始碼基準」（73 行＝Source baseline）／「原始碼審查版」（36、83 行＝Source reviewed at），與導語「除非標示為歷史」（14 行＝unless labeled historical）交互指涉一致——46f87cd1×2 配歷史/基準、16f2163a×2 配審查版，零錯配。
- 提交保留（submission retention）詞形（21、25、26 行）與 reconciliation／policies 先例一致；後備儲存（backing store）／監督器（supervisor）／事件儲存（event store）／節流（throttling）B 詞括注統一（79、85、89 行）。

### 2. 矛盾性 ✅

- 「點名的測試是原始碼引用，不是測試執行記錄」（16 行）與導讀同宣稱（8 行）一致；「兩者皆不對未來變更構成保證」（14 行）的雙重限定完整。
- 未實作宣稱精確（receipt 易錯點 2 複驗）：46 行「啟用必須在接納回呼（callback）之前，拒絕以獨立啟動進行的佇列交付。**該拒絕尚未實作**。」——缺口未被讀成已修；「僅有對帳（reconciliation）旗標無法區分 venue 回報與本地政策解析」（32 行）的標的＝旗標單獨使用；「除非委託（order）從未被接受**且**要求保留」（26 行）雙限定在位。
- 每節 Limit 三段式收束一致；過載節末句（89 行）「佇列監控提供營運訊號，但不會**自動**節流（throttling）feed 或停止交易」——without 譯為不自動（非禁令），與 live.md 無界佇列 warning 同族語氣（receipt 易錯點 3 成立）。

### 3. 順序（對照 EN）✅

5 標題同序；導語三段→四節各含「基準宣告→正文→實作/代表性檢查/限制」結構＝EN 逐位；實作表 5 列（Dispatch／配置存取／Live 有界排空／Runner／Live node）與 7 個代表性檢查 bullet 順序全等。

### 4. 自包含 ✅

- 27 連結全解析；8 個 crates 原始碼連結存在且點名符號在場（獨立複驗，見證據表）；4 個 GitHub commit URL 與兩個 40-hex 字面值逐字一致；`policies.md#terminal-reconciliation-provenance`／`#reconciliation-authority`、`callback_dispatch.md#live-startup-and-standalone-lifecycle`／`#activation-requirements`、`live.md#dispatch-priority-and-overload-behavior` 錨點全解析。
- 檔頭三鏈一致。

### 5. 精準度 ✅

- provenance 節三組語彙逐句：已提交委託（order）→`INFLIGHT_TIMEOUT` 駁回（rejected）／待處理更新與取消→`OrderCanceled` unless 雙限定／`reconciliation=true`＋RetainUnresolved 保留路徑（25-28 行）＝EN 24-31。
- Recovery 節六項檢查欄位（75 行「數量、價格、交易識別、手續費、部位（position）數量與終態狀態」）＝EN 112-113 逐項；「對帳（reconciliation）錯誤會中止啟動」「事件儲存（event store）重放也會跳過 live client 連線與對帳（reconciliation）」（75、79 行）否定句在位。
- Callback 節三 bullet（live 啟動／live 銷毀／獨立生命週期，42-44 行）＝EN 60-64；「這不要求在每個生命週期或沖刷（flush）方法中都有排空」（40 行）＝EN 57-58。
- Overload 節「無界的訊息 channel」「不對生產端施加背壓，也不設佇列深度上限」「另行強制保留計數、已知儲存與回呼（callback）鏈的上限」（85 行）＝EN 128-130。

### 6. Signal/Noise ✅

- 導讀一段完成「政策→證據索引」定位＋四條目預覽＋判讀姿勢（基準自帶／引用非執行／不認證）＋與 testing／spec 測試頁分工——本頁「回答設計要求落在哪些程式碼與測試、還缺什麼」的消費契約清楚。
- 無譯註堆砌（本頁無 zh 譯註節，僅導讀）；測試名/符號/commit 全原樣；表格逐欄譯。

## 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（詞形） | 23、53（對 38、67） | 「配置」一詞雙義並存：23 行＝configured（配置的重試耗盡）、53 行表列「配置存取」＝Allocation access——allocation 語義已於 38、67 行括注「配置（allocation）」消歧，表列標題未括注屬連結標籤；zh-TW 固有用法，建議 glossary 裁決時考慮 allocation 優先「記憶體配置」類詞形防歧。 |

## 改善建議

1. （🟢 可選）allocation 譯形（配置 vs 記憶體配置）登記 glossary 裁決（callback_dispatch 頁同詞族）；53 行表列標題可改「配置（allocation）存取」即完全消歧。
