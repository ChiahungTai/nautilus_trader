# 執行對帳（Execution Reconciliation）

> 原文：[docs/concepts/execution/reconciliation.md](../../../../docs/concepts/execution/reconciliation.md) · 最後對齊 `1c9513641e`
> W0 結構遷移（2026-10-17）：主體自 concepts/reconciliation.md 遷入，並去重併入原 concepts/execution.md 的對帳回報節族（對齊 hash `77ca77bd8d`）；內容未對齊 rc7——見 [w0-mapping.md](../../../reports/docs-zh-reconciliation/w0-mapping.md)
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁說明 live 環境的執行對帳（reconciliation）：`LiveExecutionEngine` 在啟動時以大量狀態（mass status）三段程序（委託（order）→成交（fill）→部位（position））恢復狀態，涵蓋四種對帳（reconciliation）回報變體、僅委託（order）成交（fill）投影、外部委託（external order）建立與認領、金融商品（instrument）可用性、有界歷史安全性的證據條件，以及 runtime 的在途（in-flight）委託（order）逾時、未成交（fill）委託（open order）輪詢與 own books 稽核。對 mosaic 而言，這是 live 狀態恢復的權威頁——重啟後本地事件溯源（event sourcing）狀態如何與 venue 對齊、證據不足時哪些經濟數字會被保守地不套用。互補頁：[執行（Execution）](../../../../docs/concepts/execution/index.md)（命令結果分類）、[執行演算法（execution algorithm）](../../../../docs/concepts/execution/algorithms.md)（主委託（primary order）／衍生委託（spawned order）模型）、live（節點生命週期）。

## 正文

執行對帳（reconciliation）讓 venue 實際的委託（order）與部位（position）狀態，和系統內部的事件溯源（event sourcing）狀態對齊。本指南說明啟動時的狀態恢復，以及偵測 runtime 差異的持續檢查。

未解決的 live 命令結果是狀態分歧的來源之一。Nautilus 如何分類本地失敗、確定結果與未知結果，見[命令結果](../../../../docs/concepts/execution/index.md#command-outcomes)。

完整的節點生命週期見[即時交易（live trading）](../../../../docs/concepts/live.md)。可用設定與建議值見[配置即時交易（live trading）節點](../../../../docs/how_to/configure_live_trading.md#executionengine-configuration)。

## 對帳（reconciliation）模型

> Only the `LiveExecutionEngine` performs reconciliation, since backtesting controls both sides.

只有 `LiveExecutionEngine` 會執行對帳（reconciliation），因為回測（backtesting）控制兩端。

兩種情境：

- **快取狀態存在**：以回報資料產生缺少的事件來對齊狀態。
- **無快取狀態**：venue 上的所有委託（order）與部位（position）都從頭產生。

:::tip
請將所有執行事件持久化到快取資料庫。這能降低對 venue 歷史的依賴，並讓對帳（reconciliation）擁有解讀較短歷史窗口所需的保留委託（order）與部位（position）狀態。
:::

<!-- TODO(W2a): Component responsibilities（LiveNode／ExecutionManager／ExecutionEngine 職責與 UML） -->
<!-- TODO(W2a): Execution-client origins（執行客戶端 origin 繫結） -->

### 對帳（reconciliation）回報

執行引擎（execution engine）消費來自 live adapter 的四種對帳（reconciliation）回報變體。當快取中缺少對應委託（order）時，各變體有不同的正常角色。有明確界限的歷史可改用[僅委託（order）成交（fill）投影](../../../../docs/concepts/execution/reconciliation.md#order-only-fill-projection)。

| 變體                 | 用途                    | 缺少委託（order）時的行動                  |
| -------------------- | ----------------------- | ------------------------------------------- |
| `OrderStatusReport`  | 委託（order）狀態更新。 | 建立委託（order）並推斷任何回報的成交（fill）。 |
| `FillReport`         | 獨立成交（fill）。      | 建立市價委託（market order），再套用成交（fill）詮釋資料（metadata）。 |
| `OrderWithFills`     | 委託（order）狀態加成交（fill）。 | 建立委託（order）、套用成交（fill）並推斷殘餘量。 |
| `PositionStatusReport` | venue 部位（position）快照。 | 記錄回報；部位（position）仍由成交（fill）推導。 |

#### 各變體的使用時機

adapter 選擇與 venue 事件相符的變體：

- 當成交（fill）細節經由另一條串流送達時，對委託（order）生命週期更新使用 `OrderStatusReport`。
- 對有成交（fill）但沒有使用者層級委託（order）的 venue 主動平倉，使用 `FillReport`。
  Hyperliquid 的強制平倉（liquidation）遵循此模式。
- 當單一 venue 事件同時包含委託（order）狀態與其成交（fill）時，使用 `OrderWithFills`。
  Binance Futures 對交易所產生的 ADL（自動減倉）、強制平倉（liquidation）與結算委託（order）
  使用此變體。

<!-- TODO(W2a): Snapshot freshness and fill corrections（快照新鮮度與成交修正判定） -->

### 僅委託（order）成交（fill）投影

在啟動對帳（reconciliation）期間，有界限的歷史回報可以證明委託（order）的狀態與成交（fill）數量，但無法證明其成交（fill）屬於當前部位（position）生命週期。此時引擎只將 `OrderFilled` 事件投影到委託（order）上。委託（order）達到回報的精確狀態，而該成交（fill）不會建立或改變部位（position），也不更新投資組合（portfolio）經濟數字。

此投影僅適用於對帳（reconciliation）恢復。原始回報仍可用，且權威的部位（position）回報可另行對帳（reconciliation）當前 venue 部位（position）。所需證據見[有界歷史安全性](../../../../docs/concepts/execution/reconciliation.md#bounded-history-safety)。

### 外部委託（external order）的建立

當回報引用快取中不存在的委託（order）時，引擎會建立*外部委託（external order）*。這涵蓋 venue 主動的 ADL、強制平倉（liquidation）或結算、由另一個行程下達的委託（order），以及本地尚未觀察到的委託（order）。引擎會將所有權（ownership）指派給：

- 透過 `register_external_order_claims` 認領該金融商品（instrument）的 strategy。
- 作為預設後備的 `EXTERNAL` strategy。

外部委託（external order）在回報含有 `client_order_id` 時使用之，否則從 `venue_order_id` 衍生一個。引擎將該委託（order）加入快取、註冊其 venue 委託（order）ID，並發出適用的 `OrderAccepted`、`OrderFilled`、`OrderCanceled` 或 `OrderExpired` 事件。部位（position）隨後經由正常事件管線更新。

<!-- TODO(W2a): Reducing external positions（縮減外部部位；含 Position selection／Ownership and events／Linked reduction checks 三個 H4） -->

## 對帳（reconciliation）配置

除非 `reconciliation` 設為 false，執行引擎（execution engine）會在啟動時對每個 venue 對帳（reconciliation）狀態。`reconciliation_lookback_mins` 參數控制引擎回溯請求歷史的時間長度。

:::tip
不要設定 `reconciliation_lookback_mins`。這讓引擎請求 venue 提供的最大執行歷史。
:::

:::warning
有界歷史窗口可能從開倉部位（position）的那筆成交（fill）之後才開始。當 adapter 在其大量狀態（mass status）中宣告下界時，引擎只有在有界回報集與保留狀態證明了連貫的部位（position）轉移時，才套用歷史成交（fill）經濟數字。未宣告下界的 adapter 會走相容的成交（fill）調整路徑，該路徑可能產生帶資訊損失的合成事件。部分 venue 也會過濾或捨棄較舊的執行資料。
:::

<!-- TODO(W2a): Order ownership and tags（EN 已將下列認領／標籤敘述拆為獨立 H3） -->

每個 strategy 可透過 `external_order_claims` 配置參數，認領某個金融商品（instrument）ID 的 venue 來源外部委託（external order）與已物化（materialize）的對帳（reconciliation）活動。這讓 strategy 在沒有快取狀態時，仍能恢復管理未成交（fill）委託（open order）與部位（position）。

未認領的外部委託（external order）使用 strategy ID `EXTERNAL` 與標籤 `VENUE`。部位（position）對帳（reconciliation）期間產生的未認領委託（order），使用 strategy ID `EXTERNAL` 與標籤 `RECONCILIATION`。已認領的委託（order）與成交（fill）使用認領者的 strategy ID，且不帶 external／reconciliation 標籤，因此該 strategy 可以繼續管理恢復的狀態。

:::tip
要在 strategy 中偵測未認領的外部委託（external order），檢查 `order.strategy_id.value == "EXTERNAL"`。無論歸屬為何，這些委託（order）仍參與部位（position）追蹤與投資組合（portfolio）計算。歷史成交（fill）在適用時仍遵循[有界歷史安全性](../../../../docs/concepts/execution/reconciliation.md#bounded-history-safety)規則。
:::

<!-- TODO(W2a): Submission recovery（提交恢復；含 Exhaustion diagnostic／Recovery budget／Acknowledgement／Registration／Recovery limits 五個 H4） -->

所有即時交易（live trading）選項，見 `LiveExecEngineConfig` [API 參考](https://nautilustrader.io/docs/python-api-latest/config.html#nautilus_trader.live.LiveExecEngineConfig)。

### 金融商品（instrument）可用性

adapter 解析對帳（reconciliation）回報時需要金融商品（instrument），因此回報引用的每個金融商品（instrument）都必須已載入。adapter 不會在對帳（reconciliation）期間從 venue 擷取缺少的金融商品（instrument）。

金融商品（instrument）範圍來自 adapter 的 provider 配置而非引擎。`InstrumentProviderConfig.load_ids` 決定 adapter 持有哪些金融商品（instrument），而 `reconciliation_instrument_ids` 只在 adapter 產出回報後才過濾它們。

位於明確 `load_ids` 範圍之外的金融商品（instrument）回報屬預期情況：它們會以 debug 級別丟棄，因此範圍限定在單一金融商品（instrument）的節點，不會對 venue 其餘部分發出雜訊。範圍內的金融商品（instrument）無法解析則代表有問題——無論它是明列於 `load_ids` 或被 `load_all=True` 涵蓋——而結果取決於回報描述的內容：

- 未成交（fill）委託（open order）或部位（position）回報會使對帳（reconciliation）失敗，因此系統不會啟動。

  > A live position that cannot be priced is never silently dropped.

  無法定價的 live 部位（position）絕不會被靜默丟棄。
- 已關閉或歷史紀錄則記錄警告而不中止啟動。當 adapter 宣告有界歷史時，該紀錄還會將回報集標記為不完整，套用[有界歷史安全性](../../../../docs/concepts/execution/reconciliation.md#bounded-history-safety)規則。到期結算經常讓較舊成交（fill）仍引用的金融商品（instrument）除名。

## 對帳（reconciliation）程序

所有 adapter 執行客戶端都遵循相同的對帳（reconciliation）程序，呼叫三個方法產生執行大量狀態（mass status）：

- `generate_order_status_reports`
- `generate_fill_reports`
- `generate_position_status_reports`

```mermaid
flowchart TD
    Start[Startup Reconciliation] --> Fetch[Fetch venue reports<br/>orders, fills, positions]
    Fetch --> Dedup[Deduplicate reports<br/>log warnings for duplicates]
    Dedup --> Orders[Order Reconciliation<br/>align order states, generate missing events]
    Orders --> Fills[Fill Reconciliation<br/>verify fills, generate missing OrderFilled events]
    Fills --> Pos[Position Reconciliation<br/>compare net positions per instrument]
    Pos --> Match{Positions<br/>match venue?}
    Match -->|Yes| Done[Reconciliation complete<br/>system ready for trading]
    Match -->|No| Gen[Generate missing orders<br/>strategy: EXTERNAL, tag: RECONCILIATION]
    Gen --> Done
```

這些回報代表外部現實。程序依圖示順序處理它們，讓每次部位（position）檢查都建立在已對帳（reconciliation）的委託（order）與成交（fill）狀態之上。

### 大量狀態（mass status）歷史合約

`ExecutionMassStatus` 可宣告其歷史回報的溯源（provenance）：

- `lookback_start=None` 表示 adapter 未宣告明確的時間下界。
- `lookback_start=Some(timestamp)` 表示歷史委託（order）與成交（fill）回報不含該時間戳之前的 venue 活動。
- `reports_complete=true` 表示解讀該有界歷史所需的每個委託（order）、成交（fill）與部位（position）來源都已完成，且所有必要紀錄都成功映射。

歷史來源失敗時，adapter 仍可回傳權威的作用中委託（order）。它會將大量狀態（mass status）標記為不完整，讓引擎能恢復這些委託（order），而不把部分歷史當作部位（position）或投資組合（portfolio）經濟數字的證據。

### 回報去重

- 對批次內的委託（order）回報去重並記錄警告。
- 將重複的 trade ID 記錄為警告以供調查。

### 委託（order）對帳（reconciliation）

- 產生並套用事件，將委託（order）從快取狀態移到當前狀態。
- 對無法辨識的客戶端委託（order） ID（client order ID），或缺漏客戶端委託（order） ID（client order ID）的回報，產生外部委託（external order）事件。

### 成交（fill）對帳（reconciliation）

- 為缺少的交易回報推斷 `OrderFilled` 事件。
- 以基於容差（tolerance）的價格與手續費比較，驗證成交（fill）回報資料一致性。

<!-- TODO(W2a): Event ordering（事件排序規則） -->

### 部位（position）對帳（reconciliation）

- 以金融商品（instrument）精度，將每個帳戶與金融商品（instrument）的淨部位（position），與 venue 部位（position）回報比對。
- 當委託（order）對帳（reconciliation）後留下的部位（position）與 venue 不同時，產生外部委託（external order）事件。
- 當 `generate_missing_orders` 啟用（預設 True）時，產生帶 strategy ID `EXTERNAL` 與標籤 `RECONCILIATION` 的委託（order）來對齊差異。
- 當同一帳戶與金融商品（instrument）的 NETTING 所有權（ownership）分裂於多個 strategy 時記錄警告，因為 venue 部位（position）回報是帳戶層級的淨部位（position）。

產生對帳（reconciliation）委託（order）時，引擎使用此價格階層：

1. **計算出的對帳（reconciliation）價格**（優先）：以正確的平均部位（position）為目標。
1. **市場中間價**：使用當前買賣價差（bid-ask spread）中點。
1. **當前部位（position）均價**：使用現有部位（position）的平均價格。
1. **市價委託（market order）**（最後手段）：只在沒有任何價格資料（無部位（position）、無市場資料）時使用。

當價格可判定（情況 1-3）時，引擎使用限價委託（limit order）以保留損益（PnL）精度，並在精度捨入後跳過數量為零的差異。

<!-- TODO(W2a): Synthetic orders（合成委託定價與產生細節） -->
<!-- TODO(W2a): Replayed fills（重放成交驗證） -->
<!-- TODO(W2a): Startup position validation（啟動部位驗證） -->
<!-- TODO(W2a): Reported entry averages（回報進場均價） -->
<!-- TODO(W2a): Recovery prerequisites and filters（恢復前提與過濾器） -->

### 無明確回報下界的成交（fill）調整

為了相容，未宣告明確 `lookback_start` 的大量狀態（mass status）遵循既有的成交（fill）調整路徑。當回報的成交（fill）無法解釋當前 venue 部位（position）時，引擎可分析零軸穿越（zero-crossing）、移除已關閉生命週期，並產生一筆合成成交（fill）。

對歷史截斷的 adapter，應透過[大量狀態（mass status）歷史合約](../../../../docs/concepts/execution/reconciliation.md#mass-status-history-contract)宣告，而不是依賴此推斷。

### 有界歷史安全性

對未帶 venue 部位（position）ID 的明確有界 NETTING 歷史，引擎只有在以下所有證據一致時，才將歷史成交（fill）套用到部位（position）與投資組合（portfolio）：

- 回報集完整，且每筆成交（fill）的帳戶、金融商品（instrument）、委託（order）、方向與 strategy 所有權（ownership）連貫。
- 保留的成交（fill）已被排除，且任何快取的前身（predecessor），都是同一帳戶、金融商品（instrument）與 strategy 的明確 NETTING 部位（position）。
- reduce-only 成交（fill）有足夠的反向前身（predecessor）。
- 成交（fill）區間有序，沒有使其順序模糊的重疊或相等時間戳邊界。
- 從保留狀態重放這些成交（fill），恰好吻合一個明確的權威部位（position）回報（包括明確的 FLAT 回報）。

任一條件失敗時，引擎只將受影響的歷史成交（fill）投影到其委託（order）上。這保留了回報的委託（order）狀態與已成交（fill）數量，而不開倉、平倉或改變部位（position），也不向投資組合（portfolio）發布成交（fill）經濟數字。原始對帳（reconciliation）回報仍可用，且部位（position）對帳（reconciliation）可另行對齊權威的當前部位（position）。

帶有明確 `venue_position_id` 的回報，遵循部位（position）專屬的對帳（reconciliation）路徑，不需要 NETTING 生命週期推斷。

### 失敗處理

- 個別來源失敗後，adapter 仍可保留成功的回報分支。明確有界的大量狀態（mass status）必須將結果標記為不完整，使不受支援的歷史成交（fill）僅投影到委託（order）。
- 早於委託（order）狀態回報送達的成交（fill）回報，會被延後直到委託（order）狀態可用。

#### 手續費失敗

依 [adapter 合約](../../../../docs/developer_guide/adapters.md#commission-failure-handling)，無法計算或表示的 adapter 成交（fill）手續費，會使回報請求失敗。adapter 不會丟棄該成交（fill），也不會以零或通用公式取代其手續費。啟動會在套用該客戶端的大量狀態（mass status）前停止。

當引擎要求負責的執行客戶端計算推斷成交（fill）的手續費時，失敗會使推斷數量與相依的終態轉移延後，直到稍後的對帳（reconciliation）週期成功。同一回報集中有效的明確成交（fill）仍可套用。對外部委託（external order），引擎會在將委託（order）加入快取或發布其初始事件前先解析手續費，因此失敗會延後整筆外部委託（external order）。無法連上的負責執行客戶端，會有相同的失敗封閉（fail closed）結果。

套用其他方面成功的大量狀態（mass status）時，推斷成交（fill）手續費的失敗不會中止啟動。未解決的工作保持擱置，等待稍後的對帳（reconciliation）週期。

若啟動對帳（reconciliation）因其他原因失敗，系統會記錄錯誤且不啟動。

## runtime 檢查

啟動對帳（reconciliation）完成後，持續對帳（reconciliation）隨即開始。它會：

- 監控在途（in-flight）委託（order）是否出現超過配置門檻的延遲。
- 依配置間隔與 venue 對帳（reconciliation）未成交（fill）委託（open order）。
- 依配置間隔與 venue 檢查部位（position）狀態。
- 將內部 *own* order book 與 venue 的公共 book 稽核比對。

此迴圈會等啟動對帳（reconciliation）結束後，才開始週期檢查。`reconciliation_startup_delay_secs` 參數在啟動對帳（reconciliation）完成*之後*再加入延遲，給系統時間穩定。

### 在途（in-flight）委託（order）逾時解析

在途（in-flight）委託（order）逾時解析（venue 在最大重試後仍未回應）：

| 當前狀態         | 解析為      | 理由                                                 |
| ---------------- | ----------- | ----------------------------------------------------- |
| `SUBMITTED`      | `REJECTED`  | 在重試上限前未收到接受。                              |
| `PENDING_UPDATE` | `CANCELED`  | 在途（in-flight）檢查器套用終態對帳（reconciliation）事件。 |
| `PENDING_CANCEL` | `CANCELED`  | 在途（in-flight）檢查器套用終態對帳（reconciliation）事件。 |

> A missing open-order report does not by itself prove a pending modify or cancel outcome.

這些終態結果來自在途（in-flight）逾時檢查器。缺少未成交（fill）委託（open order）回報本身並不能證明待定修改或取消的結果，因此下方的一致性檢查讓這些狀態保持未解決，直到另一項檢查能判定 venue 狀態。

### 委託（order）一致性檢查

委託（order）一致性檢查（當快取狀態與 venue 狀態不同時）：

*Not found*（找不到）各列僅適用於完整歷史模式（`open_check_open_only=False`）；預設為 open-only 模式。

| 快取狀態          | venue 狀態   | 解析            | 理由                                                       |
| ----------------- | ------------ | --------------- | ----------------------------------------------------------- |
| `SUBMITTED`       | *Not found*  | `REJECTED`      | 委託（order）從未被 venue 確認（例如在網路錯誤中遺失）。   |
| `ACCEPTED`        | *Not found*  | `REJECTED`      | 委託（order）不存在於 venue，很可能從未成功下單。           |
| `ACCEPTED`        | `CANCELED`   | `CANCELED`      | venue 取消了委託（order）（使用者操作或 venue 主動）。      |
| `ACCEPTED`        | `EXPIRED`    | `EXPIRED`       | 委託（order）在 venue 到達 GTD 到期。                      |
| `ACCEPTED`        | `REJECTED`   | `REJECTED`      | venue 在初始接受後駁回（rejected）（罕見但可能）。          |
| `PENDING_UPDATE`  | *Not found*  | *Unresolved*    | 修改結果仍未知。                                             |
| `PENDING_CANCEL`  | *Not found*  | *Unresolved*    | 取消結果仍未知。                                             |
| `PARTIALLY_FILLED` | `CANCELED`  | `CANCELED`      | 委託（order）在 venue 被取消，成交（fill）保留。            |
| `PARTIALLY_FILLED` | *Not found* | `CANCELED`      | 委託（order）不存在但曾有成交（fill）（會對帳（reconciliation）成交（fill）歷史）。 |

:::note
**runtime 對帳（reconciliation）注意事項：**

- **Open-only 模式**：venue「open orders」端點設計上就排除已關閉委託（order），因此無法區分缺少的委託（order）與最近才關閉的委託（order）。當缺少委託（order）的檢查無法證明最終 venue 狀態時，待定取消／更新的委託（order）保持未解決。
- **近期委託（order）保護**：引擎會跳過最後事件落在 `open_check_threshold_ms` 窗口內之委託（order）的對帳（reconciliation）。這能避免 venue 仍在處理時，因競爭情況（race condition）產生的誤判。
- **定向查詢防護**：套用終態「找不到」解析之前，引擎會對 venue 發出一次單一委託（order）查詢。這能捕捉大量查詢限制或時序延遲造成的漏判。
- **部位（position）回報失敗**：若 venue 部位（position）查詢失敗，引擎會在該週期跳過該 venue 的快取部位（position），而不是把缺少回報當作 FLAT。
- 在 venue「找不到」的 **`FILLED` 委託（order）** 會被靜默忽略。venue 通常會將已完成委託（order）從查詢結果中剔除。

:::

<!-- TODO(W2a): Position checks（部位檢查程序與權威回報處理） -->

### 重試協調

在途（in-flight）迴圈會對每筆委託（order）依 `inflight_check_retries` 遞增自身的重試計數，並將該值映射到缺少委託（order）的追蹤。未成交（fill）委託（open order）迴圈則依 `open_check_missing_retries` 遞增缺少委託（order）的計數。兩個迴圈各套用各自的上限；任一設定都不會自動覆蓋另一個。

當未成交（fill）委託（open order）迴圈耗盡重試時，引擎會在套用終態、或讓模糊的待定取消／更新保持未解決之前，發出一次定向 `GenerateOrderStatusReport` 探測。若 venue 回傳該委託（order），對帳（reconciliation）繼續並清除缺少委託（order）的追蹤。若待定狀態仍未解決，引擎也會重置在途（in-flight）計數，再於配置門檻後重新檢查。

部位（position）檢查對每個金融商品（instrument）與帳戶使用獨立的重試計數器。部位（position）比對成功會清除計數器，而反覆未解決的差異會停止該配對地主動對帳（reconciliation），直到差異消除。

### 單一委託（order）查詢節流（throttling）

引擎透過 `max_single_order_queries_per_cycle` 限制每週期的單一委託（order）查詢數。剩餘的委託（order）延後到下一週期。`single_order_query_delay_ms` 將連續查詢拉開間隔以避免速率限制。這能處理橫跨數百筆委託（order）的大量查詢失敗，而不會壓垮 venue API。

## 常見對帳（reconciliation）情境

下表涵蓋啟動對帳（reconciliation）（大量狀態（mass status））與 runtime 檢查（在途（in-flight）委託（order）檢查、未成交（fill）委託（open order）輪詢、own books 稽核）。

### 啟動對帳（reconciliation）

| 情境                                     | 說明                                                            | 系統行為                                                       |
| ---------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------------- |
| **委託（order）狀態差異**                | 本地狀態與 venue 不同（例如本地 `SUBMITTED`、venue `REJECTED`）。 | 更新本地委託（order）以符合 venue 狀態，並發出缺少的事件。       |
| **漏掉的成交（fill）**                   | 完整的 venue 歷史包含引擎漏掉的成交（fill）。                    | 產生缺少的 `OrderFilled` 事件並套用其經濟數字。                 |
| **多筆成交（fill）**                     | 完整且連貫的回報集，包含某委託（order）的多筆成交（fill）。      | 依事件順序重構回報的成交（fill）歷史。                           |
| **不完整的有界歷史**                     | 必要的委託（order）、成交（fill）或部位（position）來源失敗或無法映射。 | 恢復委託（order）狀態，但歷史成交（fill）只投影而不影響部位（position）或投資組合（portfolio）。 |
| **模糊的有界生命週期**                   | 有界回報無法證明單一連貫的 NETTING 部位（position）轉移。        | 保留委託（order）狀態，將當前部位（position）對齊留給部位（position）對帳（reconciliation）。 |
| **外部委託（external order）**           | 委託（order）存在於 venue 但不在本地快取。                      | 以 strategy ID `EXTERNAL` 與標籤 `VENUE` 建立未認領委託（order）。 |
| **部分成交（fill）後取消**               | 委託（order）部分成交（fill）後被 venue 取消。                  | 更新狀態為 `CANCELED`，保留成交（fill）歷史。                    |
| **成交（fill）資料不同**                 | venue 回報的成交（fill）價格／手續費與快取不同。                | 保留快取資料，記錄差異。                                         |
| **被過濾的委託（order）**                | 透過配置標記為過濾的委託（order）。                              | 依 `filtered_client_order_ids` 或金融商品（instrument）過濾器跳過。 |
| **無法解析的金融商品（instrument）**     | 回報引用了範圍內但 adapter 未載入的金融商品（instrument）。      | 對未成交（fill）委託（open order）與部位（position）回報使啟動失敗；其他情況記錄警告並將有界歷史標記為不完整。 |
| **成交（fill）手續費失敗**               | adapter 建立回報時，無法表示必要的成交（fill）手續費。           | 使大量狀態（mass status）產生失敗，並在套用該客戶端回報前中止啟動。 |
| **推斷成交（fill）手續費失敗**           | 負責的執行客戶端無法計算必要的手續費。                           | 延後推斷工作；外部委託（external order）保持不存在，而有效的明確成交（fill）仍可套用。 |
| **重複的委託（order）回報**              | 多筆委託（order）共用同一識別碼。                                | 去重並記錄警告。                                                 |
| **部位（position）數量不符（多頭）**     | 內部多頭部位（position）與 venue 不同（例如 100 對 150）。       | 當 `generate_missing_orders=True` 時，以計算價格產生 BUY 限價委託（limit order）。 |
| **部位（position）數量不符（空頭）**     | 內部空頭部位（position）與 venue 不同（例如 -100 對 -150）。     | 當 `generate_missing_orders=True` 時，以計算價格產生 SELL 限價委託（limit order）。 |
| **部位（position）縮減**                 | venue 部位（position）小於內部（例如內部多頭 150、venue 多頭 100）。 | 以計算價格產生反向限價委託（limit order）。                      |
| **部位（position）方向翻轉**             | 內部部位（position）與 venue 相反（例如內部多頭 100、venue 空頭 50）。 | 產生限價委託（limit order）以平掉內部並建立外部部位（position）。 |
| **內部對帳（reconciliation）委託（order）** | 為對齊部位（position）差異而產生的委託（order）。             | 有配置時使用認領；否則 `EXTERNAL` + `RECONCILIATION`。           |

<!-- TODO(W2a): Runtime scenarios 節標題（EN 新增 H3；下表為其內容） -->

| 情境                             | 說明                                        | 系統行動                                        |
| -------------------------------- | -------------------------------------------- | ------------------------------------------------ |
| **在途（in-flight）提交逾時**    | `SUBMITTED` 在重試耗盡後仍未確認。           | 以 `INFLIGHT_TIMEOUT` 解析為 `REJECTED`。        |
| **在途（in-flight）取消／更新逾時** | `PENDING_CANCEL` 或 `PENDING_UPDATE` 超過重試次數。 | 透過對帳（reconciliation）解析為 `CANCELED`。 |
| **未成交（fill）委託（open order）檢查差異** | 週期輪詢偵測到 venue 狀態變動。          | 確認狀態並套用轉移。                             |
| **部位（position）檢查差異**     | 週期輪詢偵測到部位（position）不符。         | 在符合資格時產生對帳（reconciliation）事件。     |
| **手續費建構失敗**               | 必要的成交（fill）手續費無法表示。           | 將受影響的工作延後到稍後週期。                   |
| **own books 稽核不符**           | own order book 與 venue 公共 book 出現分歧。 | 稽核並記錄不一致。                                |

### 無明確下界的成交（fill）調整情境

這些情境適用於大量狀態（mass status）未宣告 `lookback_start` 時：

| 情境                             | 說明                                            | 系統行為                                        |
| -------------------------------- | ------------------------------------------------ | ------------------------------------------------ |
| **完整生命週期**                 | 從開倉到當前狀態的所有成交（fill）都被捕捉。    | 不調整。                                         |
| **不完整的單一生命週期**         | 回報缺少開倉成交（fill），且無零軸穿越（zero-crossing）。 | 以計算價格加入一筆合成開倉成交（fill）。   |
| **多個生命週期，當前相符**       | 零軸穿越（zero-crossing）分隔較早與當前生命週期。 | 過濾掉舊生命週期，保留當前的。                 |
| **多個生命週期，當前不符**       | 當前生命週期與 venue 部位（position）不同。     | 以單一合成成交（fill）取代。                     |
| **FLAT 部位（position）**        | 無論成交（fill）歷史為何，venue 回報 FLAT。     | 不調整。                                         |
| **無成交（fill）**               | 回報集不含成交（fill）。                         | 回傳空成交（fill）集。                           |

**概念：**

- **零軸穿越（zero-crossing）**：部位（position）數量穿越零（FLAT），標記生命週期邊界。
- **生命週期**：兩次零軸穿越（zero-crossing）之間的成交（fill）序列，代表一個開倉-平倉週期。
- **合成成交（fill）**：代表缺少活動的計算成交（fill）回報，定價以達到正確的平均部位（position）。
- **容差（tolerance）**：部位（position）比對使用可配置的價格容差（預設 0.0001 = 0.01%），以吸收微小的計算差異。

### 有界歷史情境

| 情境                                   | 證據                                                        | 經濟成交（fill）行為                       |
| -------------------------------------- | ------------------------------------------------------------ | -------------------------------------------- |
| **完整連貫序列**                       | 有序成交（fill）重放恰吻合一個權威部位（position）回報。    | 正常套用成交（fill）。                       |
| **孤立的 reduce-only 平倉**            | 不存在足夠的相關前身（predecessor）。                        | 只更新委託（order）。                        |
| **相關的快取前身（predecessor）**      | 同帳戶、金融商品（instrument）與 strategy，且數量足夠。     | 正常套用成交（fill）。                       |
| **無關或數量不足的部位（position）**   | 快取狀態無法完全支撐該轉移。                                 | 快取部位（position）保持不變，只更新委託（order）。 |
| **不完整的回報來源**                   | 必要的委託（order）、成交（fill）或部位（position）分支失敗或未映射。 | 只更新受影響的歷史委託（order）。     |
| **模糊的成交（fill）順序**             | 成交（fill）區間重疊或共用邊界時間戳。                      | 只更新受影響的歷史委託（order）。            |
| **缺少或模糊的部位（position）回報**   | 沒有單一權威 NETTING 回報能證明最終數量。                   | 只更新受影響的歷史委託（order）。            |
| **明確的 venue 部位（position）身份**  | 回報帶有 `venue_position_id`。                               | 使用部位（position）專屬的對帳（reconciliation）路徑。 |

## 常見對帳（reconciliation）問題

- **缺少交易回報**：部分 venue 會過濾較舊的交易。調大 `reconciliation_lookback_mins` 或將所有事件本地持久化。明確有界的 adapter 會將歷史標記為不完整，使不受支援的成交（fill）不會改變部位（position）或投資組合（portfolio）經濟數字。
- **部位（position）不符**：早於回看窗口的外部委託（external order）會造成部位（position）漂移（drift）。加大窗口、還原保留狀態，或讓權威部位（position）回報對帳（reconciliation）當前數量。只有作為深思熟慮的營運恢復步驟時，才將帳戶出清。
- **NETTING 所有權（ownership）分裂**：多個 strategy 可為同一帳戶與金融商品（instrument）持有快取部位（position），但 venue 回報的是單一帳戶層級淨部位（position）。恢復外部狀態時，建議每個 NETTING 帳戶／金融商品（instrument）配對只用一個認領 strategy。
- **重複的委託（order）ID**：去重並記錄警告。頻繁重複可能代表 venue 資料完整性（data integrity）問題。
- **無法解析的金融商品（instrument）**：回報引用了 adapter 從未載入的金融商品（instrument）。將它加入 `load_ids` 或設定 `load_all=True`。位於明確 `load_ids` 範圍外的回報屬設計上丟棄，無需處理。
- **精度差異**：以金融商品（instrument）精度處理微小的小數差異。巨大差異可能代表缺少委託（order）。
- **亂序回報**：早於委託（order）狀態回報送達的成交（fill）回報，會被延後直到委託（order）狀態可用。

:::tip
面對持續問題時，在丟棄狀態或出清帳戶之前，先檢視 venue 回報與快取的所有權（ownership）。
:::

<!-- TODO(W2a): 常見問題——EN 已將上述清單拆為七個 H3（Missing trade reports／Position mismatches／Split NETTING ownership／Duplicate order IDs／Unresolved instruments／Precision differences／Out-of-order reports） -->

## 對帳（reconciliation）不變量（invariant）

對帳（reconciliation）路徑對其處理的回報與部位（position），保留這些保證：

1. **委託（order）狀態**：即使有界歷史無法支援經濟重放，權威回報仍能恢復精確的委託（order）狀態與已成交（fill）數量。
1. **證據把關的經濟數字**：明確有界的歷史成交（fill），只有在完整且連貫的證據證明該轉移時，才會改變 NETTING 部位（position）與投資組合（portfolio）。
1. **部位（position）數量**：對帳（reconciliation）後的部位（position），在金融商品（instrument）精度內與權威 venue 回報相符。
1. **價格與損益（PnL）完整性**：套用或產生的經濟成交（fill），使用回報或計算的價格，保留對帳（reconciliation）後的平均進場價格與未實現損益（PnL）。
1. **ID 確定性**：合成 `trade_id` 與 `venue_order_id` 是邏輯事件的確定性函數，因此重放會跨重啟對它們去重。

> Incomplete or ambiguous bounded history therefore does not claim to reconstruct historical average
> entry price or realized PnL. It recovers the order record and leaves unsupported historical
> economics unapplied.

因此，不完整或模糊的有界歷史不會宣稱能重構歷史平均進場價格或已實現損益（PnL）。它恢復委託（order）紀錄，並讓不受支援的歷史經濟數字保持未套用。

## 相關指南

- [即時交易（live trading）](../../../../docs/concepts/live.md)：節點生命週期、配置、指標與關閉。
- [配置即時交易（live trading）節點](../../../../docs/how_to/configure_live_trading.md)：節點與引擎配置。
- [Adapters](../../../../docs/concepts/adapters.md)：venue 連線。
- [Execution](../../../../docs/concepts/execution/index.md)：命令結果與執行流程。

## 譯註

- 原文站內絕對路徑連結（`/docs/python-api-latest/config.html#...LiveExecEngineConfig`）在譯文中改寫為完整 `https://nautilustrader.io/docs/...` URL（站內相對前綴在譯文位置無法解析，連結目標相同）。
- 原文同頁錨點（`#bounded-history-safety`、`#massstatus-history-contract`）在譯文中改連原文檔案的對應錨點——譯文標題已中文化，中文錨點不穩定。
- 金句 blockquote：原文關鍵句以 `>` 保留英文（afml 風格），譯文緊隨其後。
- 新詞處理（皆未動 glossary，建議見翻譯報告）：zero-crossing 譯「零軸穿越（zero-crossing）」、tolerance 譯「容差（tolerance）」、synthetic fill 譯「合成成交（fill）」、lifecycle 譯「生命週期」（corpus 既有 39 檔高頻自然化用法）。
- 所有權（ownership）在 glossary 登錄為 Rust 語境；本頁用於 NETTING 委託（order）／部位（position）歸屬語境，仍每次括注以通過機械 gate。
- 本頁無 Python import 語境，無 v1 `nautilus_trader.(model|common).` 深 import 殘留。
- 本頁由 W0 結構遷移自查 concepts/reconciliation.md 遷入，並併入原 concepts/execution.md 的「對帳（reconciliation）回報」節族（回報變體表／各變體使用時機／僅委託（order）成交（fill）投影／外部委託（external order）建立——兩頁無同一概念的重複整節，併入為唯一份）；節序已按 rc7 新骨架重排（runtime 檢查升為 H2、情境四表歸入常見情境），逐節內容對齊屬 W2a。
