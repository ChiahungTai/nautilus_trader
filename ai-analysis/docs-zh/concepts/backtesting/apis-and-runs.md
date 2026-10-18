# 回測 API 與重複執行（Backtest APIs and Repeated Runs）

> 原文：[docs/concepts/backtesting/apis-and-runs.md](../../../../docs/concepts/backtesting/apis-and-runs.md) · 最後對齊 `55c0e82053` · EN blob: `6a0ea07b54c0e8d47a67a1eed5f05170c738e674`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁是實務上最常消費的一頁：低階 `BacktestEngine`（手動載入、串流批次、`reset()` 重用）與高階 `BacktestNode`（以資料目錄（data catalog）為後盾、`BacktestRunConfig` 描述、自動分塊（chunk））的選擇準則與程式碼樣板，加上 `fee_model` 歸屬 venue 配置、order book delta 批次重放、`shutdown_on_error` 與重複執行等主題。資料量大於記憶體時，低階解是 `run(streaming=True)` 迴圈、高階解是 `chunk_size` 自動分塊（chunk size）——兩者是同一問題的兩層解法。

## 正文

NautilusTrader 提供**低階** `BacktestEngine` API 供直接控制，以及**高階** `BacktestNode` API 供以
資料目錄（data catalog）為後盾、可配置的執行。

## 選擇 API 層級

以下情況使用低階 API：

- 資料放得進記憶體，或者你將手動串流批次。
- 你想從 Nautilus Parquet catalog 以外的格式載入資料。
- 你需要對 venue、金融商品（instrument）、actor、strategy 或執行演算法（execution algorithm）的直接控制。
- 你想在更換部分元件的情況下，重跑同一批已載入資料。

以下情況使用高階 API：

- 資料存放在 `ParquetDataCatalog`。
- 資料需要自動的分塊（chunk）載入。
- 你想用單一配置物件描述並標識一次以 catalog 為後盾的執行。
- 你希望每次獨立執行都使用全新引擎。

## 低階 API

低階 API 以 `BacktestEngine` 為核心。以 `BacktestEngineConfig` 建立引擎，然後在呼叫 `run()` 之前
加入 venue、金融商品（instrument）、元件與資料：

```python
from nautilus_trader.backtest import BacktestEngine
from nautilus_trader.config import BacktestEngineConfig

engine = BacktestEngine(BacktestEngineConfig())
engine.add_venue(...)
engine.add_instrument(instrument)
engine.add_strategy(strategy)
engine.add_data(data)
engine.run()
```

### 資料載入

每次 `add_data()` 呼叫都會將輸入複製進一條獨立的資料流。引擎以重放時間戳排序每條資料流，並在執行
期間按時間先後合併所有資料流。對每個金融商品（instrument）各加一批資料，並不會反覆地對一份累積
清單重新排序：

```python
engine.add_data(instrument1_bars)
engine.add_data(instrument2_bars)
engine.add_data(instrument3_bars)
engine.run()
```

**執行就緒**：除非某個批次化流程刻意管理就緒狀態，否則請保留預設 `sort=True`。以 `sort=False` 呼叫
會將引擎標記為尚未就緒。除非之後某次 `add_data(..., sort=True)` 呼叫已恢復就緒，否則請在 `run()`
前呼叫 `sort_data()`：

```python
engine.add_data(instrument1_bars, sort=False)
engine.add_data(instrument2_bars, sort=False)
engine.sort_data()
engine.run()
```

`sort_data()` 將各條已獨立排序的資料流標記為可重放。重複呼叫是安全的。

**輸入所有權（input ownership）**：在 `add_data()` 之後清空或修改原始的 Python list，並不會改變已
載入的資料流。

### 手動串流批次

當完整資料集放不進記憶體時，使用**串流模式**：

```python
engine.add_strategy(strategy)

for batch in data_batches:
    engine.add_data(batch)
    engine.run(streaming=True)
    engine.clear_data()

engine.end()
```

`run(streaming=True)` 會在當前資料耗盡時暫停。它不會終結 trader，也不會讓計時器推進超過該批次。最後
一批之後呼叫 `end()`。這會將計時器沖刷至最後一次執行邊界、觸發 stop 處理器（handler），並產生最終
結果。

低階 API 未提供基於 generator 的 `add_data_iterator()` 方法。`BacktestNode` 提供自動的 catalog
分塊（chunk）。直接使用引擎的人，則以上述迴圈串流。

## 高階 API

高階 API 以 `BacktestNode` 為核心。每個 `BacktestRunConfig` 包含：

- 一或多個 `BacktestVenueConfig` 物件。
- 一或多個 `BacktestDataConfig` 物件。
- 可選的 `BacktestEngineConfig`。
- 可選的分塊（chunk）大小（chunk size）、時間邊界、例外處理與 dispose 設定。

先建置 node，再透過其執行專屬方法加入 strategy：

```python
from decimal import Decimal

from nautilus_trader.config import BacktestDataConfig
from nautilus_trader.config import BacktestEngineConfig
from nautilus_trader.backtest import BacktestNode
from nautilus_trader.config import BacktestRunConfig
from nautilus_trader.config import BacktestVenueConfig
from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.model import AccountType
from nautilus_trader.model import BookType
from nautilus_trader.model import NautilusDataType
from nautilus_trader.model import OmsType

venue = BacktestVenueConfig(
    name="SIM",
    oms_type=OmsType.HEDGING,
    account_type=AccountType.MARGIN,
    book_type=BookType.L1_MBP,
    starting_balances=["1_000_000 USD"],
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
data = BacktestDataConfig(
    data_type=NautilusDataType.QuoteTick,
    catalog_path="/data/catalog",
    instrument_id=instrument_id,
)
config = BacktestRunConfig(
    venues=[venue],
    data=[data],
    engine=BacktestEngineConfig(),
    chunk_size=100_000,
)

node = BacktestNode([config])
node.build()
node.add_strategy_from_config(config.id, strategy_config)
results = node.run()
```

手續費屬於 venue 配置，不屬於金融商品（instrument）。每個 venue 都需要明確的 `fee_model`——包括為
無摩擦基準（frictionless baseline）配置一個明確的零費率模型。兩個帳戶可以在不更動金融商品
（instrument）定義的情況下，以不同的費率表交易同一個金融商品（instrument）。

將 `chunk_size` 設為 `[1, 1_000_000]` 範圍內的值可啟用串流。留為 `None` 則一次載入全部資料。

`BacktestNode` 也提供為已建置的執行加入 actor 與內建 strategy 的方法。

### Order book delta 重放

`BacktestNode` 預設在一次性（one-shot）與串流執行中，都會將 `OrderBookDelta` catalog 資料重放為
`OrderBookDeltas` 批次。它把每個金融商品（instrument）的 delta 依 catalog 順序群組，並在 `F_LAST`
delta 處收批，因此每個批次承載一個完整的 book 事件。

每個批次的旗標、序號與時間戳都取自其收批 delta，並以該 delta 的 `ts_init` 重放。

批次化改變了回測處理 book 事件的方式：

- **撮合**：撮合引擎（matching engine）會先套用整個事件，再撮合委託（order）。因此，委託（order）
  無法成交（fill）於僅存在於事件中段的 book 狀態。成交（fill）結果可能與逐筆 delta 重放不同。
- **回呼（callback）**：即使資料引擎（data engine）的 `buffer_deltas` 已停用，strategy 仍會在單一次
  `on_book_deltas` 回呼（callback）中收到每個事件。
- **分塊大小（chunk size）**：串流執行時，`chunk_size` 把每個批次計為一個重放項目，因此一個分塊
  （chunk）容納的資料列數可能超過 `chunk_size`。

每個事件必須以 `F_LAST` delta 結尾。若某次查詢結束時，某個金融商品（instrument）的 delta 仍在等待
該收尾 delta，執行會失敗，錯誤訊息會指名該金融商品（instrument）。

時間邊界與 `filter_expr` 選取的是個別資料列。選擇時須讓事件保持完整：截掉事件開頭的邊界不會被
偵測到。

設定 `batch_deltas=False` 可逐筆重放每個 delta：

```python
data = BacktestDataConfig(
    data_type=NautilusDataType.OrderBookDelta,
    catalog_path="/data/catalog",
    instrument_id=instrument_id,
    batch_deltas=False,
)
```

## 錯誤時關閉

設定 `BacktestEngineConfig.shutdown_on_error=True`，可在 Rust 日誌器輸出錯誤記錄時，請求一次正常的
關閉：

```python
from nautilus_trader.config import BacktestEngineConfig

config = BacktestEngineConfig(shutdown_on_error=True)
```

回測迴圈觀察到此請求後，會停止 trader 與各引擎，並回傳截至當時收集到的結果。它不會中止行程。

在 `shutdown_on_error=True` 下：

- 即使錯誤記錄被元件過濾器或 `bypass_logging=True` 抑制，Rust 日誌器的錯誤記錄仍然會請求關閉。
- Python 的 `logging.error(...)` 呼叫不會請求關閉。

新的 kernel 執行開始時，觸發旗標會重置。最終 `on_stop` 與命令結算行為的細節，見
[關閉語義](../../../../docs/concepts/backtesting/execution-flow.md#shutdown-semantics)。

## 重複執行

`BacktestEngine.reset()` 會將交易狀態與已載入元件的狀態還原為初始值。

**清除的狀態**：

- 委託（order）、部位（position）與帳戶餘額。
- 元件 runtime 狀態。
- 引擎計數器與時間戳。

**保留的資料與註冊**：

- 透過 `add_data()` 加入的資料。
- 已註冊的金融商品（instrument）與 venue，包括 venue 配置。
- 已註冊的 actor、strategy 與執行演算法（execution algorithm）。

金融商品（instrument）保持載入，因為預設的回測快取配置設定了
`drop_instruments_on_reset=False`。

### 獨立執行使用全新 node

`BacktestNode` 接受單一 `BacktestRunConfig`。要執行多個獨立配置，請一次建立並 dispose 一個 node：

```python
configs = [
    BacktestRunConfig(...),
    BacktestRunConfig(...),
    BacktestRunConfig(...),
]
results = []

for config in configs:
    node = BacktestNode([config])
    try:
        results.extend(node.run())
    finally:
        node.dispose()
```

當 strategy 不是由 controller 供應時，請在 `run()` 之前先建置各 node 並註冊其 strategy。

### 參數化執行重用已載入資料

當多次執行應共享已載入的資料與 venue 設定時，使用 `reset()`：

```python
engine = BacktestEngine(BacktestEngineConfig())
engine.add_venue(...)
engine.add_instrument(instrument)
engine.add_data(data)

engine.add_strategy(strategy1)
engine.run()

engine.reset()
engine.run()

engine.reset()
engine.clear_strategies()
engine.add_strategy(strategy2)
engine.run()
```

替換 strategy 實例之前，先呼叫 `clear_strategies()`。只有下一次執行要載入不同資料集時，才使用
`clear_data()`。

## 譯註

- 自動分塊（chunk）載入屬高階 `BacktestNode`（`chunk_size`，有效範圍 `[1, 1_000_000]`）；低階引擎的手動對應是 `run(streaming=True)` + `clear_data()` 迴圈——兩者是「資料放不進記憶體」同一問題的兩層解法。
- `reset()`／`clear_strategies()`／`clear_data()` 語義互補：reset 清交易狀態但保留資料與註冊、clear_strategies 換策略、clear_data 換資料集；參數掃描迴圈通常只需要 reset。
- `shutdown_on_error` 只對 Rust 日誌器的錯誤記錄生效——Python `logging.error()` 不觸發，自訂 adapter／strategy 的 Python 端錯誤處理不能依賴它。
- 手續費掛在 `BacktestVenueConfig.fee_model`（venue 層級），不在金融商品（instrument）上——零費率也須明確配置；兩個帳戶共用同一商品定義仍可走不同費率表。
- `OrderBookDeltas` 批次重放以 `F_LAST` 收批（事件不完整＝執行失敗）；`batch_deltas=False` 可退回逐筆重放，但撮合語義與 `on_book_deltas` 回呼（callback）粒度隨之改變——`F_LAST` 硬規則見 data 索引頁。
