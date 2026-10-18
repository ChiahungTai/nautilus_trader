# 基於 Bar 的執行（Bar-Based Execution）

> 原文：[docs/concepts/backtesting/bar-execution.md](../../../../docs/concepts/backtesting/bar-execution.md) · 最後對齊 `55c0e82053` · EN blob: `720795986276950233f06adc17184521de8add54`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

bar 只有 OHLCV，沒有區間內的先後順序——bar 執行因此是「合成四個價格點、依配置順序走過」的模擬，而非重現原始 trade。本頁依序：`ts_init` 必須等於區間收盤的時間戳慣例、適用條件與處理流程、OHLC 路徑模擬（含 adaptive 高低順序）、委託（order）提交時機（延遲模型的影響），以及內部 bar 聚合的計時器時序。對 bar 策略的回測而言，時間戳慣例與路徑順序是兩個最影響結果正確性的配置點。

## 正文

Bar 資料記錄一個區間的開、高、低、收與成交量。它不記錄各價格在區間內發生的時刻，也不記錄高點是否
先於低點。基於 bar 的執行因此模擬一條合理的 bar 內（intrabar）路徑，而非重構原始的 trade。

> Bar-based execution thus simulates a plausible intrabar path rather than reconstructing the
> original trades.

NautilusTrader 將每根可執行 bar 轉換為 L1 order book 的合成市場更新。掛單（resting order）在這些
更新走過 bar 的過程中撮合。

## Bar 時間戳慣例

:::warning
對執行模擬而言，每根 bar 的初始化時間戳（`ts_init`）必須代表**區間的收盤**。這能防止完整的 bar
在其形成之前就變得可見。
:::

事件時間戳（`ts_event`）可代表開盤或收盤，取決於資料來源：

- 對以收盤為時間戳的 bar，將 `ts_init` 設為相同的時間戳。
- 對以開盤為時間戳的 bar，設 `ts_init = ts_event + interval_ns`。例如一分鐘 bar 加上
  `60_000_000_000` 奈秒。

若 adapter 提供如 `bars_timestamp_on_close=True` 的設定，優先使用它，讓儲存的資料採用預期的慣例。

對自訂資料，請在建構 `Bar` 物件、編碼 Arrow record batch、寫入 catalog 或呼叫 `add_data()`
之前，先填好 `ts_event` 與 `ts_init`。`BarDataWrangler` 消費明確的時間戳欄位，並未提供
`ts_init_delta` 參數。跑回測之前，先以小樣本驗證結果。

## Bar 資料的處理

bar 執行僅在以下條件成立時適用：

- venue 設有 `bar_execution=True`。
- venue 使用 `BookType.L1_MBP`。
- bar 具有外部的聚合來源。

內部聚合的 bar 與送往 L2 或 L3 venue 的 bar 仍會到達已訂閱的 strategy。這些 bar 不會更新撮合引擎
（matching engine）的 book，也不會觸發撮合。

對每根適用的 bar，引擎會：

1. 為該金融商品（instrument）選擇已配置當中粒度最細的 bar 型別。
1. 將 bar 成交量拆分到四個合成更新上。
1. 以配置的順序處理開、高、低，然後是收。
1. 在每個合成更新之後撮合委託（order）。
1. 將完整的 bar 派發給 actor 與 strategy。

因此，bar 開始時已掛在簿上的委託（order）可以在中間的 OHLC 價格點成交（fill）；而從 `on_bar`
提交的委託（order），要等到該 bar 的四個價格點都處理完之後才會到達。

## OHLC 價格模擬

引擎將 bar 成交量平均分配到四個價格點，並將任何餘數分配給收盤，使合成更新保留總成交量。若成交量
的四分之一低於金融商品（instrument）的最小 `size_increment`，則每個價格點都使用該最小增量。

venue 的 `bar_adaptive_high_low_ordering` 選項控制 bar 內（intrabar）路徑：

- `False`（預設）時，每根 bar 都使用 `Open -> High -> Low -> Close`。
- `True` 時，引擎先造訪距離開盤最近的極值：
  - 若開盤較接近高點，使用 `Open -> High -> Low -> Close`。
  - 若開盤較接近低點，使用 `Open -> Low -> High -> Close`。

> The adaptive path is a **deterministic heuristic**, not a reconstruction of the actual trade sequence.

適應式路徑是**確定性的啟發法**，不是實際成交（fill）序列的重構。其準確度取決於市場、區間與資料來源。一篇
[探索性的 EUR/USD 分析](https://gist.github.com/stefansimik/d387e1d9ff784a8973feca0cde51e363)提出
了距離啟發法的動機，但未確立通用的準確率。

先被造訪的價位決定哪張委託（order）能先成交（fill）；因此，當保護性停損與獲利目標位於同一根 bar
內時，路徑順序就很重要。

在 venue 上配置適應式順序：

```python
from decimal import Decimal

from nautilus_trader.backtest import BacktestEngine
from nautilus_trader.config import BacktestEngineConfig
from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.model import AccountType
from nautilus_trader.model import Money
from nautilus_trader.model import OmsType
from nautilus_trader.model import Venue

engine = BacktestEngine(BacktestEngineConfig())
engine.add_venue(
    venue=Venue("SIM"),
    oms_type=OmsType.NETTING,
    account_type=AccountType.CASH,
    starting_balances=[Money.from_str("10_000 USDT")],
    bar_adaptive_high_low_ordering=True,
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
```

## 委託（order）提交時機

第 N 根 bar 的 OHLC 序列會在 `on_bar(N)` 之前跑完。沒有延遲模型時，從 `on_bar` 提交的委託（order）
會立即對第 N 根 bar 收盤留下的 book 結算。

延遲模型會推遲委託（order）的有效抵達時間。命令一旦到達其抵達時間戳，引擎可以用兩種方式把它從
venue 的在途（inflight）佇列中釋出（release）：

- **金融商品（instrument）市場資料**：經交易所路由、屬於該委託（order）金融商品（instrument）
  的資料，會釋出（release）該命令。在只有 bar 的資料、且沒有中介計時器事件的情況下，抵達時間戳
  當時或之後的第一根 bar 會先跑完 OHLC 掃描，委託（order）才結算，因此它見到的是該 bar 的收盤。
  Quote tick 或 trade tick 可以讓命令更早釋出（release），對上它們所建立的 book 狀態。
- **不受限結算（unrestricted settlement）**：actor 或 strategy 計時器、資金費率（funding rate）
  結算、關閉排空等結算點（settlement point），會釋出（release）當時所有到期的命令。

另一金融商品（instrument）的市場資料，不會把遞延命令釋出（release）到過時的 book 狀態上。用於每日權益曲線
（equity curve）的投資組合（portfolio）快照計時器，以及 `PortfolioConfig.snapshot_interval_ms`
取樣，不會釋出（release）較舊的遞延命令。

```python
from decimal import Decimal

from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.execution import StaticLatencyModel

engine.add_venue(
    venue=Venue("SIM"),
    oms_type=OmsType.NETTING,
    account_type=AccountType.CASH,
    starting_balances=[Money.from_str("10_000 USDT")],
    latency_model=StaticLatencyModel(base_latency_nanos=1_000_000_000),
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
```

:::warning[以下一根開盤價成交（fill）與前視（look-ahead）]
引擎不提供原生的「以下一根開盤價成交（fill）」模式。Strategy 可以從已完成的上一根 bar 形成訊號而不引入
前視（look-ahead）；但引擎會在派發下一根 bar 之前，先處理該 bar 的開盤。若 strategy 在 `on_bar`
回呼（callback）中使用當前 bar 的開盤價，就會引入前視（look-ahead）。在只有 bar 的資料上使用延遲，
通常是對較晚的 book 狀態（而非下一個開盤）結算。
:::

## 內部 bar 聚合時序

當資料引擎（data engine）從 tick 聚合時間 bar 時，是由一個計時器在區間邊界收 bar。帶有完全相同
時間戳的資料，若沒有處理，可能會在該收盤計時器之後才被處理。

在 `DataEngineConfig` 中設定 `time_bars_build_delay` 以推遲該計時器：

```python
from nautilus_trader.config import BacktestEngineConfig
from nautilus_trader.config import DataEngineConfig

config = BacktestEngineConfig(
    data_engine=DataEngineConfig(
        time_bars_build_delay=1,
    ),
)
```

數值單位是微秒。一微秒這樣的小延遲，能讓邊界資料在 bar 收盤前抵達。它**只影響內部聚合的 bar**。

## 譯註

- `ts_init`＝區間收盤是硬性慣例：外部資料（尤其以開盤為時間戳的來源）若未換算，完整 bar 會提早在回測中可見，造成前視（look-ahead）污染；`BarDataWrangler` 沒有 delta 參數，時間戳欄位必須在上游備好。
- 「停損與獲利目標同在一根 bar 內」時路徑順序最敏感：預設固定 O-H-L-C 與 adaptive 距離啟發法都只是假設而非重構；此情境應改用 quote／trade／order book 資料驗證。
