# 回測 API 與重複執行（Backtest APIs and Repeated Runs）

> 原文：[docs/concepts/backtesting/apis-and-runs.md](../../../../docs/concepts/backtesting/apis-and-runs.md) · 最後對齊 `77ca77bd8d`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁是實務上最常消費的一頁：低階 `BacktestEngine`（手動載入、串流批次、`reset()` 重用）與高階 `BacktestNode`（以資料目錄（data catalog）為後盾、`BacktestRunConfig` 描述、自動分塊（chunk））的選擇準則與程式碼樣板，加上 `shutdown_on_error` 與重複執行兩個主題。資料量大於記憶體時，低階解是 `run(streaming=True)` 迴圈、高階解是 `chunk_size` 自動分塊（chunk size）——兩者是同一問題的兩層解法。

## 正文

NautilusTrader 提供低階 `BacktestEngine` API 供直接控制，以及高階 `BacktestNode` API 供以資料目錄（data catalog）
（data catalog）為後盾、可配置的執行。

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

> Each `add_data()` call copies its input into an independent stream. The engine orders each stream
> by replay timestamp and merges all streams chronologically during the run.

```python
engine.add_data(instrument1_bars)
engine.add_data(instrument2_bars)
engine.add_data(instrument3_bars)
engine.run()
```

除非某個批次化流程刻意管理執行就緒狀態，否則請保留預設 `sort=True`。以 `sort=False` 呼叫會將引擎
標記為尚未就緒。除非之後某次 `add_data(..., sort=True)` 呼叫已恢復就緒，否則請在 `run()` 前呼叫
`sort_data()`：

```python
engine.add_data(instrument1_bars, sort=False)
engine.add_data(instrument2_bars, sort=False)
engine.sort_data()
engine.run()
```

`sort_data()` 將各條已獨立排序的資料流標記為可重放。重複呼叫是安全的。

引擎會複製每段輸入序列。在 `add_data()` 之後清空或修改原始的 Python list，並不會改變已載入的資料流。

### 手動串流批次

當完整資料集放不進記憶體時，使用串流模式：

```python
engine.add_strategy(strategy)

for batch in data_batches:
    engine.add_data(batch)
    engine.run(streaming=True)
    engine.clear_data()

engine.end()
```

`run(streaming=True)` 會在當前資料耗盡時暫停。它不會終結 trader，也不會讓計時器推進超過該批次。最後
一批之後呼叫 `end()`，以將計時器沖刷至最後一次執行邊界、觸發 stop 處理器（handler），並產生最終
結果。

低階 API 未提供基於 generator 的 `add_data_iterator()` 方法。`BacktestNode` 提供自動的 catalog
分塊（chunk）；直接使用引擎的人，則以上述迴圈串流。

## 高階 API

高階 API 以 `BacktestNode` 為核心。每個 `BacktestRunConfig` 包含：

- 一或多個 `BacktestVenueConfig` 物件。
- 一或多個 `BacktestDataConfig` 物件。
- 可選的 `BacktestEngineConfig`。
- 可選的分塊（chunk）大小（chunk size）、時間邊界、例外處理與 dispose 設定。

先建置 node，再透過其執行專屬方法加入 strategy：

```python
from nautilus_trader.config import BacktestDataConfig
from nautilus_trader.config import BacktestEngineConfig
from nautilus_trader.backtest import BacktestNode
from nautilus_trader.config import BacktestRunConfig
from nautilus_trader.config import BacktestVenueConfig
from nautilus_trader.model import AccountType
from nautilus_trader.model import BookType
from nautilus_trader.model import OmsType

venue = BacktestVenueConfig(
    name="SIM",
    oms_type=OmsType.HEDGING,
    account_type=AccountType.MARGIN,
    book_type=BookType.L1_MBP,
    starting_balances=["1_000_000 USD"],
)
data = BacktestDataConfig(
    data_type="QuoteTick",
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

`BacktestNode` 也提供為已建置的執行加入 actor 與內建 strategy 的方法。

## 錯誤時關閉

設定 `BacktestEngineConfig.shutdown_on_error=True`，可在 Rust 日誌器輸出錯誤記錄時，請求一次正常的
關閉：

```python
from nautilus_trader.config import BacktestEngineConfig

config = BacktestEngineConfig(shutdown_on_error=True)
```

> The backtest loop observes the request, stops the trader and engines, and returns results collected
> up to that point. It does not abort the process.

回測迴圈觀察到此請求後，會停止 trader 與各引擎，並回傳截至當時收集到的結果。它不會中止行程。被
元件過濾器或 `bypass_logging=True` 抑制的錯誤記錄，仍然會請求關閉；Python 的 `logging.error(...)`
呼叫則不會。

新的 kernel 執行開始時，觸發旗標會重置。最終 `on_stop` 與命令結算行為的細節，見
[關閉語義](../../../../docs/concepts/backtesting/execution-flow.md#shutdown-semantics)。

## 重複執行

`BacktestEngine.reset()` 會將交易狀態與已載入元件的狀態還原為初始值。它保留已註冊的資料、金融商品（instrument）
（instrument）、venue、actor、strategy 與執行演算法（execution algorithm）。

reset 會清除（purge）：

- 委託（order）、部位（position）與帳戶餘額。
- 元件 runtime 狀態。
- 引擎計數器與時間戳。

reset 會保留：

- 透過 `add_data()` 加入的資料。
- 金融商品（instrument）與 venue 配置。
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

- 自動分塊（chunk）載入屬高階 `BacktestNode`（`chunk_size`）；低階引擎的手動對應是 `run(streaming=True)` + `clear_data()` 迴圈——兩者是「資料放不進記憶體」同一問題的兩層解法。
- `reset()`／`clear_strategies()`／`clear_data()` 語義互補：reset 清交易狀態但保留資料與註冊、clear_strategies 換策略、clear_data 換資料集；參數掃描迴圈通常只需要 reset。
- `shutdown_on_error` 只對 Rust 日誌器的錯誤記錄生效——Python `logging.error()` 不觸發，自訂 adapter／strategy 的 Python 端錯誤處理不能依賴它。
