# 執行回測（Rust）（Run a Backtest (Rust)）

> 原文：[docs/how_to/run_rust_backtest.md](../../../docs/how_to/run_rust_backtest.md) · 最後對齊 `55c0e82053` · EN blob: `17050fa636571f1460e36460d088627dbdd37408`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 Rust authoring 學習軌「跑起來」的第一站：純 Rust 回測的兩套官方 API——低階 `BacktestEngine`（自行建立引擎、新增 venue 與金融商品（instrument）、把資料載入記憶體、註冊 strategy）與高階 `BacktestNode`（從 `ParquetDataCatalog` 串流載入，可配置分塊（chunk）大小（chunk size））。寫完自訂 actor 與 strategy 之後，用本頁把它們放進回測驗證；最後一階是 [Run Live Trading (Rust)](../../../docs/how_to/run_rust_live_trading.md)。回測（backtesting）概念、成交（fill）模型（fill model）與撮合引擎（matching engine）行為見 [Backtesting](../../../docs/concepts/backtesting/) 概念指南；專案設定與功能旗標（feature flag）見 [Rust](../../../docs/concepts/rust.md#project-setup)。

## 正文

Nautilus 提供兩套 Rust 回測（backtesting）API：`BacktestEngine`（低階）與
`BacktestNode`（高階，支援 catalog 串流）。本指南兩者都會涵蓋。

關於回測（backtesting）概念、成交（fill）模型（fill model）與撮合引擎（matching engine）行為的
背景知識，請參閱 [Backtesting](../../../docs/concepts/backtesting/) 概念指南。
關於專案設定與功能旗標（feature flag），請參閱
[Rust](../../../docs/concepts/rust.md#project-setup) 概念指南。

## 相依套件

在你的 `Cargo.toml` 加入以下內容。`streaming` 與 `nautilus-persistence`
兩項只有高階 `BacktestNode` API 才需要。

```toml
[dependencies]
nautilus-backtest = { version = "0.65", features = ["streaming"] }
nautilus-execution = "0.65"
nautilus-model = { version = "0.65", features = ["test-support"] }
nautilus-persistence = "0.65"
nautilus-trading = { version = "0.65", features = ["examples"] }

ahash = "0.8"
anyhow = "1"
tempfile = "3"
ustr = "1"
```

如果只需要低階 `BacktestEngine`，可以移除 `streaming`、`nautilus-persistence`、
`tempfile` 與 `ustr`。

> If you only need the low-level `BacktestEngine`, drop `streaming`,
> `nautilus-persistence`, `tempfile`, and `ustr`.

## BacktestEngine（低階 API）

低階 API 提供直接控制：你自行建立引擎、新增 venue（交易場所）與金融商品（instrument）
（instrument）、把資料載入記憶體、註冊 strategy，然後執行。

### 1. 建立引擎

```rust
use nautilus_backtest::{config::BacktestEngineConfig, engine::BacktestEngine};

let mut engine = BacktestEngine::new(BacktestEngineConfig::default())?;
```

### 2. 新增 venue

`SimulatedVenueConfig` 使用 `bon::Builder`：只需設定必填欄位，其他每項設定都會
退回有文件記載的預設值。`build()` 會驗證配置並回傳 `ConfigResult`，因此請把它往上
傳播或 unwrap。

```rust
use nautilus_backtest::config::SimulatedVenueConfig;
use nautilus_execution::models::fee::{FeeModelAny, MakerTakerFeeModel};
use nautilus_model::{
    enums::{AccountType, BookType, OmsType},
    identifiers::Venue,
    types::Money,
};

engine.add_venue(
    SimulatedVenueConfig::builder()
        .venue(Venue::from("SIM"))
        .oms_type(OmsType::Hedging)
        .account_type(AccountType::Margin)
        .book_type(BookType::L1_MBP)
        .starting_balances(vec![Money::from("1_000_000 USD")])
        .fee_model(FeeModelAny::MakerTaker(MakerTakerFeeModel::zero()).into())
        .build()?,
)?;
```

透過鏈式 setter 可覆寫任何預設值，例如 `.reject_stop_orders(false)` 或
`.allow_cash_borrowing(true)`。

### 3. 新增金融商品（instrument）與資料

```rust
use nautilus_model::instruments::{
    Instrument, InstrumentAny, stubs::audusd_sim,
};

let instrument = InstrumentAny::CurrencyPair(audusd_sim());
let instrument_id = instrument.id();
engine.add_instrument(&instrument)?;

let quotes = generate_quotes(instrument_id); // Your data loading function
engine.add_data(quotes, None, true, true)?;
```

### 4. 註冊 strategy 並執行

```rust
use nautilus_model::types::Quantity;
use nautilus_trading::examples::strategies::EmaCross;

let strategy = EmaCross::new(
    instrument_id,
    Quantity::from("100000"),
    10, // fast EMA period
    20, // slow EMA period
);

engine.add_strategy(strategy)?;
engine.run(None, None, None, false)?;
```

### 執行完整範例

```bash
cargo run -p nautilus-backtest --features examples --example engine-ema-cross
```

原始碼：
[`crates/backtest/examples/engine_ema_cross.rs`](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/backtest/examples/engine_ema_cross.rs)

## BacktestNode（高階 API）

高階 API 從 `ParquetDataCatalog` 載入資料，並以可配置的分塊（chunk）大小（chunk size）
串流載入。需要在 `nautilus-backtest` 上啟用 `streaming` feature。

> The high-level API loads data from a `ParquetDataCatalog` and streams in configurable chunk
> sizes. Requires the `streaming` feature on `nautilus-backtest`.

### 1. 將資料寫入資料目錄（data catalog）

```rust
use nautilus_model::instruments::{
    Instrument, InstrumentAny, stubs::audusd_sim,
};
use nautilus_persistence::backend::parquet::catalog::ParquetDataCatalog;
use tempfile::TempDir;

let instrument = InstrumentAny::CurrencyPair(audusd_sim());
let instrument_id = instrument.id();
let quotes = generate_quotes(instrument_id);

let temp_dir = TempDir::new()?;
let catalog_path = temp_dir.path().to_str()
    .context("temp dir path is not valid UTF-8")?
    .to_string();
let catalog = ParquetDataCatalog::new(
    temp_dir.path(), None, None, None, None,
);

catalog.write_instruments(vec![instrument])?;
catalog.write_to_parquet(&quotes, None, None, None)?;
```

### 2. 配置執行

```rust
use nautilus_backtest::config::{
    BacktestDataConfig, BacktestRunConfig, BacktestVenueConfig, NautilusDataType,
};
use nautilus_model::enums::{AccountType, BookType, OmsType};

let venue_config = BacktestVenueConfig::builder()
    .name("SIM")
    .oms_type(OmsType::Hedging)
    .account_type(AccountType::Margin)
    .book_type(BookType::L1_MBP)
    .starting_balances(vec!["1_000_000 USD".to_string()])
    .build()?;

let data_config = BacktestDataConfig::builder()
    .data_type(NautilusDataType::QuoteTick)
    .catalog_path(catalog_path)
    .instrument_id(instrument_id)
    .build()?;

let run_config = BacktestRunConfig::builder()
    .id("ema-cross-run".to_string())
    .venues(vec![venue_config])
    .data(vec![data_config])
    .chunk_size(100)
    .build()?;
```

### 3. 建置、新增 strategy 並執行

```rust
use nautilus_backtest::node::BacktestNode;
use nautilus_model::types::Quantity;
use nautilus_trading::examples::strategies::EmaCross;

let mut node = BacktestNode::new(vec![run_config])?;
node.build()?;

let engine = node.get_engine_mut("ema-cross-run")
    .context("engine not found for run config ID")?;
let strategy = EmaCross::new(
    instrument_id,
    Quantity::from("100000"),
    10,
    20,
);
engine.add_strategy(strategy)?;

node.run()?;
```

### 執行完整範例

```bash
cargo run -p nautilus-backtest --features examples,streaming --example node-ema-cross
```

原始碼：
[`crates/backtest/examples/node_ema_cross.rs`](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/backtest/examples/node_ema_cross.rs)

## 譯註

- `nautilus-model` 的 `test-support` feature 提供測試樁（`stubs` 模組，如 `audusd_sim()`）；範例中的
  `generate_quotes()` 是「你自己」的資料載入函式，正式資料請改走資料目錄（data
  catalog）或自建載入邏輯。
- 高階 API 的 `chunk_size` 決定每次從 catalog 串流載入的資料量，直接影響回測的
  記憶體用量。
