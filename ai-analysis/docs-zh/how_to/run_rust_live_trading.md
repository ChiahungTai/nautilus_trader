# 執行即時交易（live trading）（Rust）（Run Live Trading (Rust)）

> 原文：[docs/how_to/run_rust_live_trading.md](../../../docs/how_to/run_rust_live_trading.md) · 最後對齊 `acda73b3e2`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 Rust authoring 學習軌的最後一階：純 Rust 的即時交易（live trading）。`LiveNode` 以 builder 模式（builder pattern）組裝 adapter client（本頁以 OKX 為例）、設定日誌與對帳（reconciliation），再交給 Tokio async runtime 常駐運行。完成 write_rust_actor → write_rust_strategy → run_rust_backtest 之後，用本頁把同一套 Rust 元件推上真實 venue（交易場所）。頁尾整理各 adapter 的範例目錄；節點生命週期、命令結果與狀態恢復的概念背景分別在 live、execution、reconciliation 三頁。

## 正文

`LiveNode` 透過 adapter client 連接真實的 venue（交易場所）與資料來源。本指南以
OKX 為例，帶你走完一整套即時交易（live trading）設定。

關於節點生命週期，請參閱 [Live trading](../../../docs/concepts/live.md)；關於命令
結果，請參閱 [Execution](../../../docs/concepts/execution/index.md#command-outcomes)；關於
狀態恢復，請參閱
[Execution reconciliation](../../../docs/concepts/execution/reconciliation.md)；關於專案設定與
功能旗標（feature flag），請參閱
[Rust](../../../docs/concepts/rust.md#project-setup) 概念指南。

## 相依套件

將 live crate、你的 venue adapter 與支援用 crate 加進 `Cargo.toml`：

```toml
[dependencies]
nautilus-common = "0.61"
nautilus-live = "0.61"
nautilus-model = "0.61"
nautilus-okx = "0.61"
nautilus-trading = { version = "0.61", features = ["examples"] }

anyhow = "1"
dotenvy = "0.15"
log = "0.4"
tokio = { version = "1", features = ["full"] }
```

## 建置節點

`LiveNode` 使用 builder 模式（builder pattern）。為你的 venue 加入資料與執行
client 的 factory、配置日誌，然後建置。

```rust
use log::LevelFilter;
use nautilus_common::{enums::Environment, logging::logger::LoggerConfig};
use nautilus_live::node::LiveNode;
use nautilus_model::identifiers::{AccountId, TraderId};
use nautilus_okx::{
    common::enums::OKXInstrumentType,
    config::{OKXDataClientConfig, OKXExecClientConfig},
    factories::{OKXDataClientFactory, OKXExecutionClientFactory},
};

let trader_id = TraderId::from("TESTER-001");
let account_id = AccountId::from("OKX-001");

let data_config = OKXDataClientConfig::builder()
    .instrument_types(vec![OKXInstrumentType::Swap])
    .build();

let exec_config = OKXExecClientConfig::builder()
    .trader_id(trader_id)
    .account_id(account_id)
    .instrument_types(vec![OKXInstrumentType::Swap])
    .build();

let log_config = LoggerConfig {
    stdout_level: LevelFilter::Info,
    ..Default::default()
};

let mut node = LiveNode::builder(trader_id, Environment::Live)?
    .with_name("MY-NODE-001".to_string())
    .with_logging(log_config)
    .add_data_client(
        None,
        Box::new(OKXDataClientFactory::new()),
        Box::new(data_config),
    )?
    .add_exec_client(
        None,
        Box::new(OKXExecutionClientFactory::new()),
        Box::new(exec_config),
    )?
    .with_reconciliation(false) // Simplified; enable in production
    .with_delay_post_stop_secs(5)
    .build()?;
```

:::warning
本範例為了簡化而停用對帳（reconciliation）。在生產環境中，請移除
`.with_reconciliation(false)`，讓引擎在啟動時將快取狀態與 venue 對齊。請參閱
[Execution reconciliation](../../../docs/concepts/execution/reconciliation.md)。
:::

## 新增 strategy 並執行

```rust
use nautilus_model::{identifiers::InstrumentId, types::Quantity};
use nautilus_trading::examples::strategies::{
    GridMarketMaker, GridMarketMakerConfig,
};

let mut config = GridMarketMakerConfig::builder()
    .instrument_id(InstrumentId::from("ETH-USDT-SWAP.OKX"))
    .max_position(Quantity::from("0.10"))
    .num_levels(3)
    .grid_step_bps(100)
    .skew_factor(0.5)
    .requote_threshold_bps(10)
    .expire_time_secs(8)
    .on_cancel_resubmit(true)
    .build();

// OKX rejects hyphens in client order IDs
config.base.use_hyphens_in_client_order_ids = false;

let strategy = GridMarketMaker::new(config);

node.add_strategy(strategy)?;
node.run().await?;
```

節點會持續運行，直到被中斷（Ctrl+C）或以程式方式關閉。

> The node runs until interrupted (Ctrl+C) or shut down programmatically.

## 環境變數

OKX 從環境變數讀取 API 憑證。使用 `dotenvy` 搭配 `.env` 檔，或在 shell 中設定：

```bash
export OKX_API_KEY="your_api_key"
export OKX_API_SECRET="your_api_secret"
export OKX_API_PASSPHRASE="your_passphrase"
```

若要進行 demo 交易，請在兩個 config builder 上都設定
`.environment(OKXEnvironment::Demo)`，並使用 OKX 的 demo API 憑證。

> For demo trading, set `.environment(OKXEnvironment::Demo)` on both config builders and use
> demo API credentials from OKX.

每個 adapter 都會在該 venue 的[整合指南](../../../docs/integrations/)中說明其必要
變數。

## async runtime

`LiveNode::run()` 是 async 且需要 Tokio runtime。請在你的 main 函式上使用
`#[tokio::main]`：

```rust
#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    dotenvy::dotenv().ok();

    // ... node setup ...

    node.run().await?;
    Ok(())
}
```

## adapter 範例

多數 adapter 都附有可執行的範例，包含資料測試器與執行測試器：

| Adapter             | 範例目錄                                        |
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

## 譯註

- `:::warning` 是本頁最重要的實務提醒：範例為了簡化而以 `.with_reconciliation(false)`
  停用對帳（reconciliation），生產環境必須移除該行。
- OKX 拒絕客戶端委託（order） ID（client order ID）含連字號，故範例將
  `use_hyphens_in_client_order_ids` 設為 `false`；其他 venue 的類似限制見各 adapter
  的整合指南。
