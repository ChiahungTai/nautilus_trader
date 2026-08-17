# nautilus_model — 交易領域模型（框架骨幹）

> 對應 Python shell：`python/nautilus_trader/model/`（純 re-export，無 Python 邏輯）

## 模組職責

整個框架的型別安全交易領域模型：識別符、訂單、事件、市場資料、訂單簿、金融商品、帳戶。所有其他 crate 的共同語彙。

不做：引擎邏輯、I/O、網路、持久化——只定義資料與行為契約。

## 架構定位

Rust workspace 的底層（只依賴 `nautilus_core`），被幾乎所有 crate 消費。是「Rust truth」的核心：Python 端看到的 `nautilus_trader.model.*` 型別全部由本 crate 的 `src/python/` 綁定而來。

## Module Boundaries

- Depends on: `nautilus_core`（僅此）
- Consumed by: common / data / execution / portfolio / risk / trading / system / adapters（幾乎全部）
- Does NOT depend on: 任何引擎類 crate（common、data、execution…）——模型不知道引擎存在

## 內部結構與關鍵型別

### identifiers/
多種強型別 ID（`TraderId`、`StrategyId`、`InstrumentId`、`ClientOrderId`、`VenueOrderId`、`PositionId`…）+ `macros.rs`。強型別 ID 是刻意設計：編譯期擋下 ID 混用。

### orders/
各種 order 型別（market / limit / stop_limit / trailing_stop_market…）。架構關鍵：
- `Order` enum（`orders/any.rs`）——全系統傳遞的統一 order 表示
- `builder.rs`、`list.rs`

### events/
`order/`、`position/`、`account/`、`portfolio/`、`funding/`——事件驅動架構的事件載體。

### data/
市場資料型別（bar / quote / trade / depth / delta / funding / greeks / option_chain / status…）。
- `Data` enum（`data/mod.rs`）是**統一架構型別**：Delta / Deltas / Depth10 / Quote / Trade / Bar / MarkPrice / IndexPrice / FundingRate / OptionGreeks / InstrumentStatus / InstrumentClose / Custom /（defi feature）Defi——資料引擎與訂閱系統以此為交換單位

### orderbook/
`OrderBook`（`book.rs`）、`ladder.rs`、`level.rs`、`aggregation.rs`、`analysis.rs`。

### instruments/
多種金融商品型別（equity / futures_contract / crypto_perpetual / crypto_option / currency_pair / synthetic / tokenized_asset…）+ `any.rs`（統一 enum）。

### 其他
`accounts/`、`types/`（fixed-precision 定點數值）、`expressions/`、`defi/`、`ffi/`、`reports/`、`position.rs`、`venues.rs`、`currencies.rs`。

## 關鍵設計決策

- **fixed-precision 型別**（`types/`）：價格/數量不走 float；workspace 另有 `high-precision` feature（128-bit value types）——算術精確性是硬約束（對應 root `AGENTS.md` 的 exact arithmetic 規則）
- **enum 作為統一介面**（`Order`、`Data`、instruments `any.rs`）：Rust 側以 enum 達成多型，PyO3 綁定再展開
- Python 側 `model/__init__.py` 有 try/except 匯入可選的 `_libnautilus.blockchain`（feature-gated，失敗時給空 stub class）

## 測試

Rust 單元測試在 crate 內；跑法走 root Makefile 的 `cargo-test*` 家族（cargo-nextest，非裸 cargo test）。
