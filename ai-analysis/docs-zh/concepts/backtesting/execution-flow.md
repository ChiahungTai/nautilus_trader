# 回測執行流（Backtest Execution Flow）

> 原文：[docs/concepts/backtesting/execution-flow.md](../../../../docs/concepts/backtesting/execution-flow.md) · 最後對齊 `77ca77bd8d`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁拆解回測主迴圈的三階段（交易所處理資料 → strategy 收資料 → 結算 venue 命令），以及同時間戳級聯委託（order）的結算機制；另有三個主題：僅計時器的回測、`end()` 的關閉語義（`on_stop` 之後事件不再觸發處理器（handler））、以及回測與 sandbox 共用的確定性 `TradeId` 生成。這些順序保證正是回測與 live 行為一致（backtest-live parity）的基礎。

## 正文

回測迴圈會先處理市場狀態、再執行 strategy 的回呼（callback），然後結算在同一時間戳產生的命令。

## 資料與訊息順序

在主回測迴圈中，新市場資料會先被處理供委託（order）執行，再經由資料引擎（data engine）派發給
actor／strategy。

### 主迴圈流程

對每個資料點，引擎執行三個階段：

- **交易所處理資料。** 模擬交易所以新進的市場資料更新其 order book，並迭代撮合引擎（matching
  engine）。這會成交（fill）所有與新市場狀態相匹配的既有委託（order）。
- **Strategy 收到資料。** 資料引擎（data engine）透過回呼（callback）（如 `on_quote`、`on_bar`）
  將資料點派發給 actor 與 strategy。Strategy 可在這些回呼（callback）期間提交、取消或修改委託（order）
  （order）。
- **結算 venue。** 引擎排空所有排隊的 venue 命令，接著迭代撮合引擎（matching engine）以成交（fill）
  （fill）新提交的委託（order）。此迴圈會重複直到沒有待處理命令為止，因此級聯委託（order）（如從
  `on_order_filled` 提交的避險單）會在同一時間戳內結算。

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
    note right of ME: Fills may trigger strategy callbacks<br/>that enqueue further commands,<br/>repeats until no pending commands
    BL->>Exch: run simulation modules
    BL->>Exch: check instrument expirations
    end
```

> The three phases ensure resting orders see the incoming market before newly submitted orders do.

三個階段確保掛單（resting order）比新提交的委託（order）更早見到新進的市場。

計時器事件使用相同的結算機制，但按時間戳分批：時間戳 T 的所有回呼（callback）先執行，然後 venue
為 T 結算，之後才推進到 T+1。內部聚合 bar 所用到的計時器行為，見
[內部 bar 聚合時序](../../../../docs/concepts/backtesting/bar-execution.md#internal-bar-aggregation-timing)。

### 命令結算

當一次委託（order）成交（fill）觸發了提交額外委託（order）的 strategy 回呼（callback）（例如在
`on_order_filled` 中提交的停損單（stop order））時，這些級聯命令會在同一時間戳／事件週期內結算。引擎反覆排空
venue 命令佇列與任何新生成的命令，直到當前時間戳沒有命令待處理為止。模擬模組在每個週期只執行
一次——在所有命令結算之後。

配置 `LatencyModel` 時，命令會被放進 venue 的在途（inflight）佇列，並帶著由模擬延遲推導出的未來
時間戳。結算迴圈將在當前時間戳到期的在途（inflight）命令視為待處理，因此零延遲或同 tick 延遲的配置
仍能正確結算。帶未來時間戳的命令會被遞延，待引擎的時間推進到那一刻再處理。

### 關閉語義

`BacktestEngine::end()` 有別於[回測 API 與重複執行](../../../../docs/concepts/backtesting/apis-and-runs.md#shutdown-on-error)
中的 `shutdown_on_error` 配置。它會喚起每個 strategy 的 `on_stop` 處理器（handler），排空並結算其
發出的任何命令（如 `close_all_positions`、`cancel_all_orders`），然後停止各引擎。

- `on_stop` 命令使用正常的 venue 排隊與延遲。它們不會比更早在途（inflight）的命令優先。
- 若停止前的委託（order）在某個 `on_stop` 取消之前抵達 venue，它仍可能成交（fill）。之後的
  reduce-only 平倉，則可能在這次成交（fill）改變了淨曝險（exposure）時被拒。
- 需要確定性出清的 strategy，應在停止前進入只出不進（exit-only）狀態，並在取消與平倉命令在途（inflight）
  （inflight）時，避免新的開倉委託（order）。
- Strategy 的事件處理器（handler）不會為後續事件觸發：strategy 已是 `Stopped`，因此 `OrderFilled`
  與類似事件只記錄日誌，並繞過 `on_order_filled` 等處理器（handler）。對成交（fill）有反應的邏輯，
  必須在 `on_stop` 返回之前執行。
- 模擬模組不會在關閉時重新執行。`SimulationModule::process` 每個時間戳一次；重新喚起會重複施加
  副作用（如 FX 展期利息）。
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

> Deterministic across runs: the same replayed data produces the same `TradeId` every time, so
> downstream dedup and golden-output comparisons stay stable.

- 跨執行確定：同樣的重放資料每次都產生同樣的 `TradeId`，因此下游的去重與黃金輸出（golden
  output）比對保持穩定。
- 跨 reset 無碰撞：`ts_init` 在回測資料中被釘住，在 live／sandbox 中單調遞增，因此
  `BacktestEngine.reset()`（或 sandbox 中帶持久化委託（order）時，對記憶體內 `IdsGenerator` 的
  reset）不可能鑄造出與快取中既有 `TradeId` 碰撞的 ID。
- 長度有界：無論 venue 名稱長短，雜湊使識別碼保持在 36 字元的 `TradeId` 上限之內。

`use_random_ids` venue 旗標仍管轄 `VenueOrderId` 與 `PositionId` 的生成，但 `TradeId` 永遠是確定性
的，不受該旗標影響。

## 譯註

- 三階段順序是回測與 live 行為對齊的核心：既有掛單（resting order）先按新市價撮合、同時間戳的級聯命令在同一週期內結清——理解這點，才能解釋「為什麼 `on_bar` 提交的委託（order）要到下一個資料點才生效」。
- 關閉語義的兩個實務陷阱：(1) `on_stop` 之後的事件繞過 handler，收尾邏輯必須在 `on_stop` 內同步完成；(2) `on_stop` 命令不插隊，停止前已在途（inflight）的委託（order）可能先成交（fill），導致 reduce-only 平倉被拒。
- `TradeId` 的確定性讓「逐次比對成交（fill）流」成為可行的回歸手段：同資料 → 同 ID 序列。
