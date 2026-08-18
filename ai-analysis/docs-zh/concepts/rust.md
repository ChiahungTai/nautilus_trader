# Rust

> 原文：[docs/concepts/rust.md](../../../docs/concepts/rust.md) · 最後對齊 `acda73b3e2`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader「Rust 支援」的使用者側總覽：先以能力矩陣與 adapter 覆蓋表定位三條實作路徑（v1 legacy Cython、v2 純 Rust、v2 PyO3）並給出選路建議，再依序涵蓋純 Rust 專案設定（crates.io 相依、功能旗標（feature flag）、mimalloc 記憶體配置器（memory allocator））、Rust 端 actor/strategy 的撰寫模型（`DataActor` trait、核心接線巨集（macro）、原生 trait 的適用邊界），最後是回測（backtesting）與即時交易（live trading）的 API 入口與各 adapter 範例位置。本頁與同主題另兩類文檔分工：how_to 系列（[write_rust_actor](../../../docs/how_to/write_rust_actor.md)、[write_rust_strategy](../../../docs/how_to/write_rust_strategy.md)、[run_rust_backtest](../../../docs/how_to/run_rust_backtest.md)、[run_rust_live_trading](../../../docs/how_to/run_rust_live_trading.md)）是逐步實作教學，[developer_guide/rust.md](../../../docs/developer_guide/rust.md) 是貢獻者向的開發規範——本頁回答「何時用 Rust、Python 與 Rust 的邊界在哪、PyO3 繫結（binding）是什麼形態」，後兩者回答「怎麼寫、怎麼跑」。與 [architecture](../../../docs/concepts/architecture.md) 頁互補：架構頁講系統設計與核心元件，本頁講 Rust 使用者如何消費這套核心。

## 正文

Nautilus 在 `crates/` 目錄下有一套完整的 Rust 實作。你可以完全不依賴 Python，直接撰寫 actor
與 strategy、執行回測並進行即時交易（live trading）。領域模型在所有路徑之間共享，而 v2 PyO3
路徑更讓 Python strategy 直接運行在 Rust 引擎之上。

> The domain model is shared across all paths, and the v2 PyO3 path runs
> Python strategies on the Rust engine directly.

:::warning
Rust API 仍在積極開發中。方法簽名與 trait 要求可能在不同版本之間變更。
:::

## 系統實作

Nautilus 有三種實作。了解各自目前的定位，有助於你為自己的使用情境選擇合適的一條：

- **v1 legacy**：`nautilus_trader/` 下的 Cython/Python 類別。功能最完整，元件覆蓋最廣。
- **v2 Rust**：`crates/` 下的純 Rust。無需 Python 即可運行。
- **v2 PyO3**：透過 PyO3 繫結（binding）運行在 Rust 核心上的 Python 使用者元件（actor、
  strategy）。結合 Python 的便利與 Rust 引擎的效能。

### 能力矩陣

| 元件                     | v1 legacy（Cython） | v2 Rust | v2 PyO3（Python on Rust） |
| ----------------------- | ------------------- | ------- | ------------------------- |
| Strategy                | ✓                   | ✓       | ✓                         |
| Actor                   | ✓                   | ✓       | ✓                         |
| DataEngine              | ✓                   | ✓       | ✓                         |
| ExecutionEngine         | ✓                   | ✓       | ✓                         |
| RiskEngine              | ✓                   | ✓       | ✓                         |
| BacktestEngine          | ✓                   | ✓       | ✓                         |
| BacktestNode            | ✓                   | ✓       | ✓                         |
| LiveNode                | ✓                   | ✓       | ✓                         |
| OrderEmulator           | ✓                   | ✓       | ✓                         |
| 撮合引擎（matching engine） | ✓                | ✓       | ✓                         |
| Portfolio               | ✓                   | ✓       | ✓                         |
| 帳戶                    | ✓                   | ✓       | ✓                         |
| Cache                   | ✓                   | ✓       | ✓                         |
| MessageBus              | ✓                   | ✓       | ✓                         |
| 資料目錄（data catalog） | ✓                   | ✓       | ✓                         |
| 指標                    | ✓                   | ✓       | ✓                         |
| 執行演算法（execution algorithm）              | TWAP                | TWAP    | TWAP                      |
| Controller              | ✓                   | -       | ✓                         |
| Tearsheets              | ✓                   | -       | ✓                         |
| 配置序列化              | ✓                   | -       | -                         |

### Adapters

| Adapter             | v1 legacy（Cython） | v2 Rust | v2 PyO3 |
| ------------------- | ------------------- | ------- | ------- |
| Architect AX        | ✓                   | ✓       | ✓       |
| Betfair             | ✓                   | ✓       | ✓       |
| Binance             | ✓                   | ✓       | ✓       |
| BitMEX              | ✓                   | ✓       | ✓       |
| Blockchain          | -                   | ✓       | ✓       |
| Bybit               | ✓                   | ✓       | ✓       |
| Coinbase            | -                   | ✓       | ✓       |
| Databento           | ✓                   | ✓       | ✓       |
| Deribit             | ✓                   | ✓       | ✓       |
| Derive              | -                   | ✓       | ✓       |
| dYdX                | ✓                   | ✓       | ✓       |
| Hyperliquid         | ✓                   | ✓       | ✓       |
| Interactive Brokers | ✓                   | ✓       | ✓       |
| Kraken              | ✓                   | ✓       | ✓       |
| Lighter             | -                   | ✓       | ✓       |
| OKX                 | ✓                   | ✓       | ✓       |
| Polymarket          | ✓                   | ✓       | ✓       |
| Sandbox             | ✓                   | ✓       | ✓       |
| Tardis              | ✓                   | ✓       | ✓       |

### 選擇路徑

- **v1 legacy** 目前最完整。若你需要 Controller 或配置序列化，請使用它。
- **v2 Rust** 提供無需 Python runtime 的原生效能。所有核心交易功能皆可使用。適合延遲敏感的
  部署，或偏好編譯語言的團隊。
- **v2 PyO3**：Python 使用者元件（actor、strategy）運行在 Rust 核心引擎上，資料處理與執行
  享有 Rust 效能，同時保留 Python 的撰寫體驗。

## 專案設定

Nautilus 的 crate 已發布到 [crates.io](https://crates.io/crates/nautilus-backtest)。將它們加入
你的 `Cargo.toml`：

```toml
[dependencies]
nautilus-backtest = "0.61"
nautilus-common = "0.61"
nautilus-execution = "0.61"
nautilus-model = { version = "0.61", features = ["stubs"] }
nautilus-trading = { version = "0.61", features = ["examples"] }

anyhow = "1"
log = "0.4"
```

進行即時交易（live trading）時，請再加上 live crate 與你所用 venue 的 adapter：

```toml
[dependencies]
nautilus-live = "0.61"
nautilus-okx = "0.61"
```

若要追蹤最新的開發分支，請將所有 Nautilus 相依指向同一個 git 來源，以避免 crates.io 版本與
git 版本之間的型別不一致：

```toml
[dependencies]
nautilus-backtest = { git = "https://github.com/nautechsystems/nautilus_trader.git", branch = "develop" }
nautilus-common = { git = "https://github.com/nautechsystems/nautilus_trader.git", branch = "develop" }
nautilus-execution = { git = "https://github.com/nautechsystems/nautilus_trader.git", branch = "develop" }
nautilus-model = { git = "https://github.com/nautechsystems/nautilus_trader.git", branch = "develop", features = ["stubs"] }
nautilus-trading = { git = "https://github.com/nautechsystems/nautilus_trader.git", branch = "develop", features = ["examples"] }
```

最低支援的 Rust 版本（MSRV）為 **1.97.1**。

### 功能旗標（feature flag）

| Flag             | Crate               | 效果                                                            |
| ---------------- | ------------------- | --------------------------------------------------------------- |
| `high-precision` | `nautilus-model`    | 16 位固定點精度（預設為 9）。加密貨幣必備。                     |
| `stubs`          | `nautilus-model`    | 測試用金融商品（instrument）stub（`audusd_sim` 等）。           |
| `examples`       | `nautilus-trading`  | 範例 strategy（`EmaCross`、`GridMarketMaker`）。                |
| `streaming`      | `nautilus-backtest` | 以 `BacktestNode` 進行基於資料目錄（data catalog）的資料串流。  |
| `defi`           | `nautilus-model`    | DeFi 資料型別。隱含啟用 `high-precision`。                      |

:::tip
標準的 9 位精度足以處理大多數傳統金融商品（instrument）。加密貨幣 venue 的價格可能帶有多位
小數（例如 `0.00000001`），此時請啟用 `high-precision`。
:::

### 記憶體配置器（memory allocator）

`nautilus` CLI 與 Python wheel 在 Rust 記憶體配置上使用
[mimalloc](https://crates.io/crates/mimalloc)。Rust binary 會自行選擇配置器（allocator），
因此請在你的 binary 同樣加入 mimalloc 以保持一致：

> A Rust binary chooses its own allocator, so add mimalloc to yours to match.

```toml
[dependencies]
mimalloc = "0.1"
```

```rust
use mimalloc::MiMalloc;

#[global_allocator]
static GLOBAL: MiMalloc = MiMalloc;
```

使用預設的系統配置器（allocator）也能運作，但回測吞吐量會明顯下降——尤其在 Windows 上，
配置器（allocator）的額外開銷可能達到熱迴圈（hot loop）執行時間的一半。背景說明見
[架構指南](../../../docs/concepts/architecture.md#memory-allocation)。

## Actors

actor 接收市場資料、自訂資料/訊號與系統事件，但不管理委託（order）。請實作 `DataActor`
trait，並使用 `nautilus_actor!` 將你的 `DataActorCore` 欄位接線進 runtime 合約。你的型別
須自行實作或 derive `Debug`；巨集（macro）則提供原生的 runtime 接線。使用者程式碼通常透過
`DataActor` 的門面（facade）方法處理訂閱、快取存取與時鐘存取。

### 處理器（handler）方法

覆寫 `DataActor` trait 上的任何處理器（handler），即可接收對應的資料或事件。所有
處理器（handler）都有預設的 no-op 實作，因此只需覆寫你需要的部分。

| 處理器（handler）      | 接收                      |
| ---------------------- | ------------------------- |
| `on_start`             | Actor 已啟動。             |
| `on_stop`              | Actor 已停止。             |
| `on_quote`             | `QuoteTick`                |
| `on_trade`             | `TradeTick`                |
| `on_bar`               | `Bar`                      |
| `on_book_deltas`       | `OrderBookDeltas`          |
| `on_book`              | `OrderBook`（依時間間隔）  |
| `on_instrument`        | `InstrumentAny`            |
| `on_mark_price`        | `MarkPriceUpdate`          |
| `on_index_price`       | `IndexPriceUpdate`         |
| `on_funding_rate`      | `FundingRateUpdate`        |
| `on_option_greeks`     | `OptionGreeks`             |
| `on_option_chain`      | `OptionChainSlice`         |
| `on_instrument_status` | `InstrumentStatus`         |
| `on_order_filled`      | `OrderFilled`              |
| `on_order_canceled`    | `OrderCanceled`            |
| `on_time_event`        | `TimeEvent`                |

逐步教學見 [Write an Actor (Rust)](../../../docs/how_to/write_rust_actor.md) how-to 指南。
完整範例見
[`BookImbalanceActor`](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/trading/src/examples/actors/imbalance)。

## Strategies

strategy 在 actor 之上擴充了委託（order）管理。資料處理上實作 `DataActor`，並使用
`nautilus_strategy!` 將你的 `StrategyCore` 欄位接線進 strategy 的 runtime 合約。
`StrategyCore` 保存 runtime 的 strategy 狀態；一般 strategy 邏輯透過 `self` 上的
門面（facade）方法存取它。runtime 註冊需要巨集（macro）產生的原生接線，而一般
strategy 邏輯使用的是 `Strategy` 的方法與 `self` 上的門面（facade）方法。

### 委託（order）管理

`Strategy` trait 透過門面（facade）提供委託（order）方法：

| 方法                  | 動作                                              |
| --------------------- | ------------------------------------------------- |
| `submit_order`        | 向 venue 提交一筆新委託（order）。                 |
| `submit_order_list`   | 提交一組連動委託（contingency order）。            |
| `modify_order`        | 修改價格、數量或觸發價。                           |
| `cancel_order`        | 取消特定委託（order）。                            |
| `cancel_orders`       | 取消一組經篩選的委託（order）。                    |
| `cancel_all_orders`   | 取消某金融商品（instrument）的所有委託（order）。  |
| `close_position`      | 以市價委託（market order）平掉一個部位（position）。|
| `close_all_positions` | 平掉所有未平倉部位（position）。                   |

`OrderApi`（透過 `self.order()` 存取）負責建構委託（order）與委託（order）清單（order list）：

- `generate_client_order_id`
- `generate_order_list_id`
- `market`
- `limit`
- `stop_market`
- `stop_limit`
- `market_to_limit`
- `market_if_touched`
- `limit_if_touched`
- `trailing_stop_market`
- `trailing_stop_limit`
- `bracket`
- `create_list`

### 核心接線巨集（macro）

Rust 的 actor、strategy 與執行演算法（execution algorithm）會把 runtime 核心保存為一個 struct 欄位。巨集（macro）
的作用是告訴 trait 這個欄位位於何處。

| 巨集（macro）                                  | 核心欄位                 | 產出                        |
| ---------------------------------------------- | ------------------------ | --------------------------- |
| `nautilus_actor!(Type)`                        | `DataActorCore`          | runtime 接線。               |
| `nautilus_strategy!(Type)`                     | `StrategyCore`           | runtime 接線與 `Strategy`。  |
| `nautilus_execution_algorithm!(Type, { ... })` | `ExecutionAlgorithmCore` | runtime 接線與演算法。       |

巨集（macro）預期欄位名為 `core`；必要時可在第二個參數傳入欄位名。巨集（macro）不會讓
actor、strategy 或 `StrategyCore` deref 到 runtime 內部。執行演算法（execution algorithm）巨集（macro）接受一個
`on_order()` 實作區塊，因為該方法定義了演算法所需的委託（order）處理。一般程式碼使用
門面（facade）方法，例如：

> They do not make the actor, strategy, or `StrategyCore` deref to runtime internals.

- `actor_id()`
- `trader_id()`
- `is_registered()`
- `config()`
- `strategy_id()`
- `clock()`
- `cache()`
- `order()`
- `portfolio()`

### 原生 trait

預設使用門面（facade）方法：

- `actor_id()`
- `trader_id()`
- `is_registered()`
- `config()`
- `strategy_id()`
- `clock()`
- `cache()`
- `order()`
- `portfolio()`

`DataActorNative`、`StrategyNative` 與 `ExecutionAlgorithmNative` 供門面（facade）之下的
原生專屬存取使用。本節記載的對象是引擎、runtime 以及明確標定延遲敏感的原生 Rust 程式碼，
而非可攜的撰寫路徑。

| 撰寫路徑              | 使用原生 trait？ | 一般 API                             |
| --------------------- | ---------------- | ------------------------------------ |
| 原生 Rust binary      | 僅在需要時       | `Strategy` 與 `DataActor` 門面（facade）。 |
| 由 Python 啟動的 Rust | 僅在需要時       | 同原生 Rust。                         |
| Python 撰寫的元件     | 否               | 僅門面（facade）。                    |

原生 trait 暴露借用的核心狀態、`Rc<RefCell<_>>` 與 runtime 引用。當原生 Rust 程式碼為了
一條明確的延遲敏感路徑而刻意接受這些借用規則時，才使用它們。引擎、runtime、註冊、PyO3 與
testkit 程式碼在需要存取 actor 核心、strategy 核心或執行演算法（execution algorithm）核心時，可以 import
`DataActorNative`、`StrategyNative` 或 `ExecutionAlgorithmNative`。不要在一般可攜的
actor、strategy 或執行演算法（execution algorithm）邏輯、或以 Python 撰寫的元件中使用它們，因為這些型別不會跨越
Python 邊界。

> Do not use them in ordinary portable actor, strategy, or execution algorithm logic or
> Python-authored components, because those types do not cross the Python boundary.

`ExecutionAlgorithmCore` 擁有一個 `DataActorCore`，但不會 deref 到它。一般的執行演算法（execution algorithm）邏輯
應使用 `id()`、`actor_id()`、`trader_id()`、`clock()` 與 `cache()`。只有在程式碼需要原生的
執行演算法（execution algorithm）狀態時，才動用 `ExecutionAlgorithmNative`。

選擇最小的原生 handle，並讓每次借用都保持在限定作用域內。一般 strategy 的委託（order）建構
使用 `order()`。只有當原生程式碼需要原始且可變的 factory 借用時，才動用 `order_factory()`。

#### `DataActorNative` 方法

| 原生方法         | 回傳形式                 | 使用時機                       |
| ---------------- | ------------------------ | ------------------------------ |
| `core()`         | `&DataActorCore`         | 讀取 actor 內部狀態。           |
| `core_mut()`     | `&mut DataActorCore`     | 修改 actor 內部狀態。           |
| `clock_mut()`    | `RefMut<'_, dyn Clock>`  | 需要可變的時鐘借用。            |
| `clock_rc()`     | `Rc<RefCell<dyn Clock>>` | 儲存或傳遞共享時鐘。            |
| `cache_ref()`    | `Ref<'_, Cache>`         | 需要短作用域的快取讀取。        |
| `cache_rc()`     | `Rc<RefCell<Cache>>`     | 修改、儲存或傳遞快取。          |

#### `StrategyNative` 方法

| 原生方法              | 回傳形式                     | 使用時機                        |
| --------------------- | ---------------------------- | ------------------------------- |
| `strategy_core()`     | `&StrategyCore`              | 讀取 strategy 內部狀態。        |
| `strategy_core_mut()` | `&mut StrategyCore`          | 修改 strategy 內部狀態。        |
| `order_factory()`     | `RefMut<'_, OrderFactory>`   | 需要原始可變 factory 借用。     |
| `order_factory_rc()`  | `Rc<RefCell<OrderFactory>>`  | 儲存或傳遞 factory。            |
| `portfolio_rc()`      | `Rc<RefCell<Portfolio>>`     | 儲存或傳遞 Portfolio。          |

#### `ExecutionAlgorithmNative` 方法

| 原生方法                   | 回傳形式                      | 使用時機                       |
| -------------------------- | ----------------------------- | ------------------------------ |
| `exec_algorithm_core()`    | `&ExecutionAlgorithmCore`     | 讀取執行演算法（execution algorithm）內部狀態。       |
| `exec_algorithm_core_mut()` | `&mut ExecutionAlgorithmCore` | 修改執行演算法（execution algorithm）內部狀態。       |

逐步教學見 [Write a Strategy (Rust)](../../../docs/how_to/write_rust_strategy.md) how-to
指南。完整範例見
[`EmaCross`](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/trading/src/examples/strategies/ema_cross)
與
[`GridMarketMaker`](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/trading/src/examples/strategies/grid_mm)。

### 執行 Rust 元件

Rust 的 strategy 與 actor 可透過兩條路徑運行。以下範例以 strategy 示範，但同樣的模式也適用於
隨附的 actor：透過 `add_actor`（純 Rust）與 `add_builtin_actor`（從 Python）。

#### 純 Rust

用 Rust 撰寫你的 strategy 與 `main` 函式，再以 `cargo build` 建置出獨立 binary。這條路徑
不需要 Python runtime。

```rust
let strategy = GridMarketMaker::new(config);
node.add_strategy(strategy)?;
node.run().await?;
```

完整教學見 [Run Live Trading (Rust)](../../../docs/how_to/run_rust_live_trading.md)。

#### 從 Python 使用內建範例

從 Python 端將型別名稱與配置傳給 `add_builtin_strategy`，即可註冊一個內建範例 strategy。
這條路徑的存在，是為了讓隨附的範例 strategy 程式碼在 Rust 與 Python 的文檔、範例與測試之間
維持單一來源。它不是新增原生 strategy 的一級擴充路徑；自訂原生元件請使用純 Rust。

> It is not a first-class extension path for adding native strategies. For custom native
> components, use pure Rust.

```python
from nautilus_trader.trading import GridMarketMakerConfig

config = GridMarketMakerConfig(
    instrument_id=InstrumentId.from_str("BTC-USDT-SWAP.OKX"),
    max_position=Quantity.from_str("10.0"),
    trade_size=Quantity.from_str("0.1"),
    num_levels=5,
    grid_step_bps=15,
)

node.add_builtin_strategy("GridMarketMaker", config)
```

內建 strategy 配置：

| 配置                         | Strategy               |
| ---------------------------- | ---------------------- |
| `CompositeMarketMakerConfig` | `CompositeMarketMaker` |
| `DeltaNeutralVolConfig`      | `DeltaNeutralVol`      |
| `EmaCrossConfig`             | `EmaCross`             |
| `ExecTesterConfig`           | `ExecTester`           |
| `GridMarketMakerConfig`      | `GridMarketMaker`      |
| `HurstVpinDirectionalConfig` | `HurstVpinDirectional` |

`add_builtin_actor` 對範例與測試所用的 actor 遵循同樣「僅限隨附」的規則。

內建 actor 配置（透過 `add_builtin_actor`）：

| 配置                       | Actor                |
| -------------------------- | -------------------- |
| `BookImbalanceActorConfig` | `BookImbalanceActor` |
| `DataTesterConfig`         | `DataTester`         |

## 回測（backtesting）

兩種 API 的逐步註解教學，見 [Run a Backtest (Rust)](../../../docs/how_to/run_rust_backtest.md)
how-to 指南。

### `BacktestEngine`（低階 API）

建構引擎、加入 venue 與金融商品（instrument）、載入資料、註冊 strategy，然後運行。完整可
運行範例：

```bash
cargo run -p nautilus-backtest --features examples --example engine-ema-cross
```

原始碼：
[`crates/backtest/examples/engine_ema_cross.rs`](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/backtest/examples/engine_ema_cross.rs)

### `BacktestNode`（高階 API）

從 `ParquetDataCatalog` 載入資料，並支援以可配置的區塊大小串流。需要在 `nautilus-backtest`
啟用 `streaming` feature。完整可運行範例：

```bash
cargo run -p nautilus-backtest --features examples,streaming --example node-ema-cross
```

原始碼：
[`crates/backtest/examples/node_ema_cross.rs`](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/backtest/examples/node_ema_cross.rs)

## 即時交易（live trading）

註解教學見 [Run Live Trading (Rust)](../../../docs/how_to/run_rust_live_trading.md) how-to
指南。

`LiveNode` 透過 adapter 客戶端連上真實的 venue 與資料來源。以 builder 模式（builder pattern）配置資料與執行
客戶端，接著 `run()` 啟動 async 事件迴圈。每個 adapter 都提供自己的 factory 與配置型別。

| Adapter             | 範例                                            |
| ------------------- | ----------------------------------------------- |
| Architect AX        | `crates/adapters/architect_ax/examples/`        |
| Betfair             | `crates/adapters/betfair/examples/`             |
| Binance             | `crates/adapters/binance/examples/`             |
| BitMEX              | `crates/adapters/bitmex/examples/`              |
| Blockchain          | `crates/adapters/blockchain/examples/`          |
| Bybit               | `crates/adapters/bybit/examples/`               |
| Coinbase            | `crates/adapters/coinbase/examples/`            |
| Databento           | `crates/adapters/databento/examples/`           |
| Deribit             | `crates/adapters/deribit/examples/`             |
| Derive              | `crates/adapters/derive/examples/`              |
| dYdX                | `crates/adapters/dydx/examples/`                |
| Hyperliquid         | `crates/adapters/hyperliquid/examples/`         |
| Interactive Brokers | `crates/adapters/interactive_brokers/examples/` |
| Kraken              | `crates/adapters/kraken/examples/`              |
| Lighter             | `crates/adapters/lighter/examples/`             |
| OKX                 | `crates/adapters/okx/examples/`                 |
| Polymarket          | `crates/adapters/polymarket/examples/`          |
| Sandbox             | `crates/adapters/sandbox/examples/`             |
| Tardis              | `crates/adapters/tardis/examples/`              |

大多數 adapter 都附有 `node_data_tester.rs` 與 `node_exec_tester.rs` 範例，用來對 live venue
測試資料請求、串流與委託（order）執行。

## 相關指南

- [Write an Actor (Rust)](../../../docs/how_to/write_rust_actor.md)－actor 逐步教學。
- [Write a Strategy (Rust)](../../../docs/how_to/write_rust_strategy.md)－strategy 逐步教學。
- [Run a Backtest (Rust)](../../../docs/how_to/run_rust_backtest.md)－`BacktestEngine` 與
  `BacktestNode` 的用法。
- [Run Live Trading (Rust)](../../../docs/how_to/run_rust_live_trading.md)－`LiveNode` 設定
  與 venue 連線。
- [Architecture](../../../docs/concepts/architecture.md)－系統設計與資料/執行流程。
- [Actors](../../../docs/concepts/actors.md)－actor 概念（Python 與 Rust 皆適用）。
- [Strategies](../../../docs/concepts/strategies.md)－strategy 概念與處理器（handler）參考。
- [Events](../../../docs/concepts/events/)－事件型別與處理器（handler）派發。
- [Backtesting](../../../docs/concepts/backtesting/)－回測（backtesting）概念與撮合引擎（matching engine）
  （matching engine）行為。

## 譯註

- 本頁開頭、「系統實作」與「選擇路徑」中的 v1 legacy（Cython）/ v2 Rust / v2 PyO3 對照是
  **現行**三路徑並存格局的合法說明（v2 開發中、v1 功能最全），不是過時殘留。完整的 v1→v2
  API rename 與模組路徑權威對照，見 repo root [MIGRATION_V2.md](../../../MIGRATION_V2.md)。
- 能力矩陣中「執行演算法（execution algorithm）」一行的值為 TWAP：三條路徑目前皆**僅**內建 TWAP 執行演算法（execution algorithm），並非
  全量演算法支援。
- `add_builtin_strategy` / `add_builtin_actor` 僅供隨附範例在 Rust 與 Python 文檔間單一
  來源化之用；自訂原生元件請走純 Rust 路徑（見對應 how_to 指南），不要把它當擴充機制。
- MSRV **1.97.1** 為原文對齊 commit 當下的值，會隨版本演進；crates.io 版本號 `0.61` 同理。
