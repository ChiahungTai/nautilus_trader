# 回測執行流（Backtest Execution Flow）

> 原文：[docs/concepts/backtesting/execution-flow.md](../../../../docs/concepts/backtesting/execution-flow.md) · 最後對齊 `55c0e82053` · EN blob: `dd31267030d3d58bebb0f2bc35e9125a4b8576bf`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁拆解回測主迴圈的三階段（交易所處理資料 → strategy 收資料 → 結算 venue 命令）與同時間戳級聯（cascading）委託（order）的結算機制，並依結算點（settlement point）整理 `LatencyModel` 遞延命令的釋出（release）規則；另有五個主題：選擇權到期時的遞延結算（`defer_option_settlement`）、sandbox 的入站（inbound）延遲（含事件與命令時序、連動委託（contingency order）、停止時的在途（inflight）命令處置）、僅計時器的回測、`end()` 的關閉語義（`on_stop` 之後事件不再觸發處理器（handler））、以及回測與 sandbox 共用的確定性 `TradeId` 生成。這些順序保證正是回測與 live 行為一致（backtest-live parity）的基礎。

## 正文

回測迴圈會先處理市場狀態、再執行 strategy 的回呼（callback），然後結算在同一時間戳產生的命令。

## 資料與訊息順序

在主回測迴圈中，新市場資料會先被處理供委託（order）執行，再經由資料引擎（data engine）派發給
actor／strategy。

### 主迴圈流程

對每個資料點，引擎執行三個階段：

1. **交易所處理**：模擬交易所以新進的市場資料更新其 order book，並迭代撮合引擎（matching
   engine）。這會成交（fill）所有與新市場狀態相符的既有委託（order）。
1. **Strategy 回呼（callback）**：資料引擎（data engine）透過回呼（callback）（例如 `on_quote`、
   `on_bar`）將資料點派發給 actor 與 strategy。Strategy 可在這些回呼（callback）期間提交、取消或修改
   委託（order）。
1. **Venue 結算**：引擎排空所有排隊的 venue 命令，接著迭代撮合引擎（matching engine）以成交（fill）
   新提交的委託（order）。此迴圈會重複直到沒有命令符合資格（eligible），因此級聯委託（order）（例如從
   `on_order_filled` 提交的避險單）會在同一時間戳內結算。較早發出、因延遲而遞延的命令，遵循
   [命令結算](#命令結算)一節中以金融商品（instrument）為範圍的規則。

```mermaid
sequenceDiagram
    participant BL as Backtest Loop
    participant Exch as SimulatedExchange
    participant ME as MatchingEngine
    participant DE as DataEngine
    participant Stgy as Strategy

    BL->>BL: next data point (ts=T)

    rect rgb(240, 248, 255)
    note right of BL: Phase 1 - Exchange processes data
    BL->>Exch: process_quote_tick / process_bar
    Exch->>ME: update book + iterate()
    note right of ME: Matches existing orders<br/>against new market state
    note right of ME: Option expiry cancels open orders<br/>Settlement waits for the expiry timer
    end

    rect rgb(245, 255, 245)
    note right of BL: Phase 2 - Strategy receives data
    BL->>DE: process(data)
    DE->>Stgy: on_quote() / on_bar()
    Stgy-->>Exch: submit_order (queued or immediate)
    end

    rect rgb(255, 248, 240)
    note right of BL: Phase 3 - Settle venues
    BL->>BL: _process_and_settle_venues(T)
    BL->>Exch: _drain_commands(T)
    note right of Exch: Processes queued commands,<br/>adds orders to matching core
    BL->>ME: _core.iterate(T)
    note right of ME: Matches newly added orders<br/>against current market state
    note right of ME: Fills may trigger strategy callbacks<br/>that enqueue further commands,<br/>repeats until no eligible commands
    BL->>Exch: run simulation modules
    end
```

> The three phases ensure resting orders see the incoming market before newly submitted orders do.

三個階段確保掛單（resting order）比新提交的委託（order）更早見到新進的市場。

計時器事件使用相同的結算機制，但按時間戳分批：時間戳 T 的所有回呼（callback）先執行，然後 venue
為 T 結算，之後時鐘才推進到 T+1。僅含投資組合（portfolio）快照計時器的時間戳，不會釋出（release）
較早因延遲而遞延的命令。

內部聚合 bar 所用到的計時器行為，見
[內部 bar 聚合時序](../../../../docs/concepts/backtesting/bar-execution.md#internal-bar-aggregation-timing)。

### 選擇權遞延結算

在選擇權的到期時間戳，自動到期檢查會關閉其市場、取消未成交委託（open order），並駁回（rejected）
新委託（order）。部位（position）結算會等到該時間戳的所有市場資料都處理完才進行，因此結算看得到
該時間戳可取得的最新標的價格。

帶有 `InstrumentCloseType::ContractExpired` 的明確 `InstrumentClose` 會立即嘗試結算。串流批次必須把
**同一時間戳的所有資料放在一起**；`BacktestNode` 會自動做到。

`SimulatedVenueConfig.defer_option_settlement` 預設為 `true`。回測引擎會將結算排在到期時間戳的
所有市場資料之後，而不等待下一個時間戳。直接驅動 `SimulatedExchange` 時，請將到期處理排在該時間戳
的資料之後，或明確將 `defer_option_settlement` 設為 `false` 以立即結算。若同時間戳的更新尚未被
處理，立即結算可能用到**較舊的標的價格**。

### 命令結算

#### 同週期命令

一筆委託（order）成交（fill）可能觸發提交另一張委託（order）的 strategy 回呼（callback），例如
`on_order_filled` 中提交的停損（stop-loss）單。引擎會排空 venue 命令佇列，並處理由這些命令的事件
所產生的命令，直到當前週期沒有符合資格（eligible）的命令為止。在該時間戳建立且已到期的命令會在
同一週期內結算，包括另一金融商品（instrument）的零延遲與同 tick 命令。

模擬模組在命令迴圈完成後執行一次。

#### 因延遲而遞延的命令

`LatencyModel` 會將每個命令放入 venue 的在途（inflight）佇列，並附上抵達時間戳。命令一旦到期，
就由結算點（settlement point）決定引擎是否釋出（release）它：

| 結算點（settlement point）        | 會被釋出（release）的到期命令                                        |
| ---------------------------------- | -------------------------------------------------------------------- |
| 市場資料                           | 同時間戳命令，以及該資料所屬金融商品（instrument）的較舊命令。       |
| 僅投資組合（portfolio）快照計時器 | 僅同時間戳命令。                                                     |
| 其他計時器                         | 所有在該計時器時間戳到期的命令。                                     |
| 資金費率（funding rate）結算      | 所有在資金費用（funding）結算時間戳到期的命令。                     |
| 關閉排空                           | 時鐘推進至最後在途（inflight）抵達期間，所有到期的命令。             |

另一金融商品（instrument）的市場資料，不會讓較舊的命令在過時的市場狀態下生效。帶未來抵達時間戳的
命令會留在在途（inflight）佇列中。

### Sandbox 入站延遲

`SandboxExecutionClientConfig.latency_model` 可直接接受 `StaticLatencyModel` 物件，跟隨
`fee_model` 的配置模式。它會在提交、修改與取消抵達撮合引擎（matching engine）之前，分別按模型的
insert、update、delete 延遲加以推遲。

venue 產生的事件（接受、成交（fill）、取消、到期）不受延遲，因此模型只涵蓋**入站側（inbound
leg）**。未配置延遲模型時，客戶端行為不變。

```python
from decimal import Decimal

from nautilus_trader.adapters.sandbox import SandboxExecutionClientConfig
from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.execution import StaticLatencyModel
from nautilus_trader.model import Money
from nautilus_trader.model import Venue

config = SandboxExecutionClientConfig(
    venue=Venue("BINANCE"),
    starting_balances=[Money.from_str("10_000 USDT")],
    latency_model=StaticLatencyModel(base_latency_nanos=1_000_000_000),
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0.001"),
        taker_rate=Decimal("0.001"),
    ),
)
```

#### 事件與命令時序

無論是否配置延遲模型，每個客戶端事件都依發出順序使用 runner 的執行通道（execution channel）：

- 委託（order）的 `OrderSubmitted` 早於其 venue 事件。
- 來自市場資料的成交（fill）早於在它之後釋出（release）的任何命令的回應。

**命令時序**：

- 命令會套用於其到期時間之後處理的任何市場資料之前。客戶端會在每個 tick 前排空自身佇列；沒有
  資料流動時，則由其時鐘警示釋出（release）排隊的命令。
- 零延遲段的命令在抵達時即套用，除非已另有命令到期且尚未釋出（release）；此時它會排到該命令
  之後。
- 全數取消只會取消 venue 已收到的委託（order）。提交仍在途（in transit）的委託（order）會保持
  原樣，直到 venue 處理其提交為止。

#### 連動委託（contingency order）

在回測與 sandbox 中，連動動作都以 venue 的接收狀態為準：

- 成交（fill）、更新、到期與取消無法啟動、修改或取消 venue 尚未收到的連結委託（linked order）。
- 每份提交清單會作為一個單位送達。
- venue 已收到的 OTO 子委託（child order），仍會在其父委託（parent order）成交（fill）時啟動。
- 較晚送達的提交會對照其連結委託（linked order）的當前狀態檢查，若某連結委託（linked order）
  已關閉，可能被駁回（rejected）。
- 接收前被跳過的連動數量變更，不會在提交送達時重放。委託（order）保持其提交數量，除非另有
  適用規則改變它。

#### 仍有命令在途時停止

停止客戶端會丟棄仍在途（in flight）的一切：

- 被丟棄的提交、修改或定向取消會被駁回（rejected）（`OrderRejected`、`OrderModifyRejected`、
  `OrderCancelRejected`），使其委託（order）不會永遠停在 `SUBMITTED` 或擱置狀態。sandbox 不產生
  委託（order）狀態回報，因此沒有其他機制能解決它。
- 被丟棄的 `CancelAllOrders` 會直接捨棄。strategy 不會為它將任何委託（order）標記為
  `PENDING_CANCEL`，因此沒有需要釋放的擱置狀態。

### 關閉語義

`BacktestEngine::end()` 有別於[回測 API 與重複執行](../../../../docs/concepts/backtesting/apis-and-runs.md#shutdown-on-error)
中的 `shutdown_on_error` 配置。它會喚起每個 strategy 的 `on_stop` 處理器（handler），排空並結算其
發出的任何命令（如 `close_all_positions`、`cancel_all_orders`），然後停止各引擎。

- `on_stop` 命令使用正常的 venue 排隊與延遲。它們不會比更早在途（inflight）的命令優先。
- 若停止前的委託（order）在某個 `on_stop` 取消之前抵達 venue，它仍可能成交（fill）。之後的
  reduce-only 平倉，則可能在這次成交（fill）改變了淨曝險（exposure）時被拒。
- 需要確定性出清的 strategy，應在停止前進入只出不進（exit-only）狀態，並在取消與平倉命令在途
  （in-flight）時，避免新的開倉委託（order）。
- Strategy 的事件處理器（handler）不會為後續事件觸發：strategy 已是 `Stopped`，因此 `OrderFilled`
  與類似事件只記錄日誌，並繞過 `on_order_filled` 等處理器（handler）。對成交（fill）有反應的邏輯，
  必須在 `on_stop` 返回之前執行。
- 模擬模組不會在關閉時重新執行。`SimulationModule::process` 每個時間戳一次；重新喚起會重複施加
  副作用（如 FX 展期（rollover）利息）。
- `LatencyModel` 會對尾隨命令（即在最後一個資料 tick 上或 `on_stop` 中發出的命令）加上其配置的
  延遲。關閉路徑會將引擎時鐘推進到最新的在途（inflight）抵達時間戳，讓這些命令仍能在各引擎停止
  前結算。

## 僅計時器的回測

回測引擎支援只有計時器、沒有市場資料的執行。這對排程操作或測試基於計時器的邏輯很有用。計時器按
時間先後觸發。

## 確定性的 trade ID

模擬交易所（回測與 sandbox 執行共用）為每次產生的成交（fill）發出確定性的 `TradeId`。ID 格式為
`T-{hash:016x}-{count:03d}`，其中 16 字元的十六進位值是 `(venue, raw_id, ts_init)` 的 FNV-1a
雜湊，尾端的計數器則區分同一 `ts_init` 下的多次成交（fill）（例如 bar 驅動成交（fill）的多個腿）。

確定性 trade ID 具有這些性質：

- **跨執行確定**：同樣的重放資料每次都產生相同的 `TradeId`，讓下游的去重與黃金輸出（golden
  output）比對保持穩定。
- **跨 reset 無碰撞**：`ts_init` 在回測資料中被釘住，在 live／sandbox 中單調遞增，因此
  `BacktestEngine.reset()` 不可能鑄造出與快取中既有 `TradeId` 碰撞的 ID；同樣的保證也適用於
  sandbox 中帶持久化委託（order）時，對記憶體內 `IdsGenerator` 的 reset。
- **長度有界**：無論 venue 名稱長短，雜湊使識別碼保持在 36 字元的 `TradeId` 上限之內。

`use_random_ids` venue 旗標仍管轄 `VenueOrderId` 與 `PositionId` 的生成，但 `TradeId` 永遠是確定性
的，不受該旗標影響。

## 譯註

- 三階段順序是回測與 live 行為對齊的核心：既有掛單（resting order）先按新市價撮合、同時間戳的級聯命令在同一週期內結清——理解這點，才能解釋「為什麼 `on_bar` 提交的委託（order）要到下一個資料點才生效」。
- 關閉語義的兩個實務陷阱：(1) `on_stop` 之後的事件繞過 handler，收尾邏輯必須在 `on_stop` 內同步完成；(2) `on_stop` 命令不插隊，停止前已在途（inflight）的委託（order）可能先成交（fill），導致 reduce-only 平倉被拒。
- `TradeId` 的確定性讓「逐次比對成交（fill）流」成為可行的回歸手段：同資料 → 同 ID 序列。
- 結算點（settlement point）規則表是本次對齊的核心增量：`LatencyModel` 遞延命令不是「時間到就生效」，還取決於觸發結算的事件種類——特別是「僅投資組合（portfolio）快照計時器的時間戳，不釋出（release）較舊的遞延命令」與「另一金融商品（instrument）的市場資料不喚醒較舊命令」兩條，直接影響跨商品策略的命令時序。
- sandbox 延遲模型只涵蓋入站側（inbound leg）：venue 產生的事件（接受、成交（fill）、取消、到期）不受延遲，雙向延遲須另行建模。Python 範例為 `nautilus_trader.<module>` 頂層 import，無 v1 殘留。
- 「結算點（settlement point）」「入站側（inbound leg）」「執行通道（execution channel）」已入 glossary B 表（每次括注）；「級聯（cascading）」已入 glossary C 表。
