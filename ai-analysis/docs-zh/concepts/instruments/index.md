# 金融商品（Instruments）

> 原文：[docs/concepts/instruments/index.md](../../../../docs/concepts/instruments/index.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

instruments/ 群的入口頁——金融商品（instrument）是可交易資產、合約或本地合成市場的規格書，市場資料、委託（order）、部位（position）、會計、投資組合（portfolio）計算與 adapter 代號（symbol）體系（symbology）全部回指某個 `InstrumentId` 與其金融商品（instrument）定義。本頁依序給出：19 種型別總覽表、市場結構分類樹、共通欄位、代號（symbol）體系（symbology）（`{symbol}.{venue}` 唯一性）、Rust 與 Python 兩側介面、載入與查找方式，以及精度／限制／費率在 `RiskEngine` 驗證中的語意。與 [Data](../../../../docs/concepts/data/index.md)（引用金融商品（instrument）的市場資料型別）、[Orders](../../../../docs/concepts/orders/index.md)（引用金融商品（instrument）的委託（order）欄位）互補。

## 正文

金融商品（instrument）代表可交易資產、合約或本地合成市場的規格。市場資料、委託（order）、部位（position）、會計、投資組合（portfolio）計算與 adapter 代號（symbol）體系（symbology）全部回指一個 `InstrumentId` 與其金融商品（instrument）定義。

NautilusTrader 對 Rust 與 Python 使用者暴露同一套金融商品（instrument）模型。Rust 範例使用 `nautilus_model`；Python 範例使用 `nautilus_trader.model`。

## 金融商品（instrument）型別

| 金融商品（instrument）型別                        | 類別               | 說明                                                   | 典型 adapter                     |
| ------------------------------------------------- | ------------------ | ------------------------------------------------------ | -------------------------------- |
| [`Equity`](../../../../docs/concepts/instruments/equity.md) | Spot        | 在現金市場交易的上市股票或 ETF。                         | Databento、Interactive Brokers。 |
| [`CurrencyPair`](../../../../docs/concepts/instruments/currency_pair.md) | Spot   | 以 base/quote 形式表示的法幣外匯或加密貨幣現貨貨幣對。     | Binance、Kraken、OKX、Tardis。   |
| [`Commodity`](../../../../docs/concepts/instruments/commodity.md) | Spot   | 黃金或石油等現貨商品。                                    | Interactive Brokers。            |
| [`Cfd`](../../../../docs/concepts/instruments/cfd.md)       | 差價合約            | 追蹤標的的差價合約。                                     | Interactive Brokers。            |
| [`IndexInstrument`](../../../../docs/concepts/instruments/index_instrument.md) | 現貨參考 | 參考指數，不可直接交易。                            | Interactive Brokers。            |
| [`TokenizedAsset`](../../../../docs/concepts/instruments/tokenized_asset.md) | 代幣化現貨 | 加密 venue（交易場所）上的代幣化資產。            | Kraken。                         |
| [`FuturesContract`](../../../../docs/concepts/instruments/futures_contract.md) | 期貨 | 有到期日的期貨合約。                                 | Databento、Interactive Brokers。 |
| [`FuturesSpread`](../../../../docs/concepts/instruments/futures_spread.md) | 期貨價差 | 交易所定義的多腿期貨策略。                            | Databento、Interactive Brokers。 |
| [`CryptoFuture`](../../../../docs/concepts/instruments/crypto_future.md) | 加密期貨 | 有到期日的加密貨幣期貨合約。                          | BitMEX、Bybit、Deribit、OKX。    |
| [`CryptoFuturesSpread`](../../../../docs/concepts/instruments/crypto_futures_spread.md) | 加密價差 | 交易所定義的加密貨幣期貨價差。                  | Deribit、OKX。                   |
| [`CryptoPerpetual`](../../../../docs/concepts/instruments/crypto_perpetual.md) | 交換合約（swap） | 加密貨幣永續合約。                        | Binance、BitMEX、Bybit、dYdX。   |
| [`PerpetualContract`](../../../../docs/concepts/instruments/perpetual_contract.md) | 泛用 swap | 跨資產類別的永續合約。                             | Architect AX、Binance。          |
| [`OptionContract`](../../../../docs/concepts/instruments/option_contract.md) | 選擇權 | 交易所上市的賣權或買權。                              | Databento、Interactive Brokers。 |
| [`OptionSpread`](../../../../docs/concepts/instruments/option_spread.md) | 選擇權價差 | 交易所定義的多腿選擇權策略。                        | Databento、Interactive Brokers。 |
| [`CryptoOption`](../../../../docs/concepts/instruments/crypto_option.md) | 加密選擇權 | 以加密貨幣為標的的選擇權。                           | Bybit、Deribit、OKX、Tardis。    |
| [`CryptoOptionSpread`](../../../../docs/concepts/instruments/crypto_option_spread.md) | 加密價差 | 交易所定義的加密貨幣選擇權價差。                    | Deribit、OKX。                   |
| [`BinaryOption`](../../../../docs/concepts/instruments/binary_option.md) | 二元結果 | 結算為 0 或 1 的二元金融商品（instrument）。            | Hyperliquid、OKX、Polymarket。   |
| [`BettingInstrument`](../../../../docs/concepts/instruments/betting_instrument.md) | 博彩市場 | 體育或遊戲市場的投注選項（selection）。               | Betfair。                        |
| [`SyntheticInstrument`](../../../../docs/concepts/instruments/synthetic_instrument.md) | 本地合成 | 由公式推導的本地金融商品（instrument）。                  | 僅本地。                         |

## 分類體系

NautilusTrader 依金融商品（instrument）所代表的市場結構分群：

```mermaid
flowchart TD
    I[Instrument Types]
    I --> Spot
    I --> Derivatives
    I --> Other

    Spot --> Equity
    Spot --> CurrencyPair
    Spot --> Commodity
    Spot --> IndexInstrument
    Spot --> TokenizedAsset

    Derivatives --> Futures
    Derivatives --> Options
    Derivatives --> Swaps
    Derivatives --> Cfd

    Futures --> FuturesContract
    Futures --> FuturesSpread
    Futures --> CryptoFuture
    Futures --> CryptoFuturesSpread

    Options --> OptionContract
    Options --> OptionSpread
    Options --> CryptoOption
    Options --> CryptoOptionSpread
    Options --> BinaryOption

    Swaps --> CryptoPerpetual
    Swaps --> PerpetualContract

    Other --> BettingInstrument
    Other --> SyntheticInstrument
```

## 共通欄位

大多數具體金融商品（instrument）共用相同的核心結構。各型別頁列出了該型別完整的建構子與 struct 欄位。

| 欄位              | 意義                                                                |
| ----------------- | ------------------------------------------------------------------- |
| `id`              | Nautilus `InstrumentId`，由代號（symbol）與 venue 組成。               |
| `raw_symbol`      | Nautilus 正規化前的 venue 原生代號（symbol）。                        |
| `price_precision` | 設定的價格小數位數。                                                  |
| `size_precision`  | 設定的數量小數位數。                                                  |
| `price_increment` | 最小有效價格變動單位。                                                |
| `size_increment`  | 最小有效數量變動單位。                                                |
| `multiplier`      | 用於名目金額（notional）與損益（PnL）計算的合約乘數。                  |
| `lot_size`        | venue 公布時，取整的每手數量（lot size）或整股單位（board size）。      |
| `margin_init`     | 初始保證金率，以名目金額（notional）的小數比例表示。                   |
| `margin_maint`    | 維持保證金率，以名目金額（notional）的小數比例表示。                   |
| `maker_fee`       | maker 費率。負值代表退佣（rebate）。                                   |
| `taker_fee`       | taker 費率。負值代表退佣（rebate）。                                   |
| `max_quantity`    | 已知時的委託（order）數量上限。                                        |
| `min_quantity`    | 已知時的委託（order）數量下限。                                        |
| `max_notional`    | 已知時的委託（order）名目金額（notional）上限。                        |
| `min_notional`    | 已知時的委託（order）名目金額（notional）下限。                        |
| `max_price`       | 已知時的有效報價或委託（order）價格上限。                              |
| `min_price`       | 已知時的有效報價或委託（order）價格下限。                              |
| `info`            | 從 venue 或資料來源保留的 adapter 詮釋資料（metadata）。                           |
| `ts_event`        | 定義事件發生時的 UNIX 奈秒時間戳。                                     |
| `ts_init`         | Nautilus 初始化物件時的 UNIX 奈秒時間戳。                              |
| `tick_scheme`     | 型別支援時，已註冊的變動 tick scheme 名稱。                            |

## 代號（symbol）體系（symbology）

每個金融商品（instrument）都有一個唯一的 `InstrumentId`，由 Nautilus 代號（symbol）與 venue 組成，以句點分隔。獨立的 `raw_symbol` 欄位則保留 venue 的原生代號（symbol）。例如 Binance Futures 將以太幣永續合約表示為：

```text
ETHUSDT-PERP.BINANCE
```

原生代號（symbol）在同一 venue 內應該唯一，但並非每個交易所都保證這一點。Nautilus 的 `{symbol}.{venue}` 組合在系統內必須唯一。

:::warning
金融商品（instrument）定義必須與市場資料及 venue 的委託（order）語意一致。不正確的金融商品（instrument）可能截斷價格或數量、用錯誤貨幣計算名目金額（notional），或讓回測接受即時 venue 會拒絕的價格。
:::

## Rust 與 Python 介面

Rust 使用者操作 `nautilus_model` 的金融商品（instrument）struct 與 `InstrumentAny`：

```rust
use nautilus_model::instruments::{CurrencyPair, InstrumentAny};
```

Python 使用者通常操作來自 `nautilus_trader.model` 的金融商品（instrument）類別：

```python
from nautilus_trader.model import CurrencyPair
```

兩個介面（surface）代表同一份金融商品（instrument）合約：身分、精度、變動單位、幣別、限制、保證金、費用、詮釋資料（metadata）與時間戳。

## 載入金融商品（instrument）

通用測試金融商品（instrument）可透過 `TestInstrumentProvider` 實例化：

```python
from nautilus_trader.testkit.providers import TestInstrumentProvider

audusd = TestInstrumentProvider.default_fx_ccy("AUD/USD")
```

live 整合 adapter 會提供快取金融商品（instrument）定義的 `InstrumentProvider` 物件。在整合支援處使用 `InstrumentProviderConfig(load_all=True)`，或以 `load_ids` 載入一組已知的金融商品（instrument）。提交委託（order）前，中央快取中必須已存在對應的金融商品（instrument）定義。

## 查找金融商品（instrument）

strategy 與 actor 從中央快取取用金融商品（instrument）：

```rust tab="Rust"
use nautilus_model::identifiers::InstrumentId;

let instrument_id = InstrumentId::from("ETHUSDT-PERP.BINANCE");
let instrument = cache.instrument(&instrument_id);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId

instrument_id = InstrumentId.from_str("ETHUSDT-PERP.BINANCE")
instrument = self.cache.instrument(instrument_id)
```

也可以訂閱單一金融商品（instrument），或訂閱某個 venue 的全部金融商品（instrument）：

```python
self.subscribe_instrument(instrument_id)
self.subscribe_instruments(venue)
```

`DataEngine` 收到金融商品（instrument）更新時，會將物件傳給 `on_instrument()` 處理器（handler）。

## 精度

在委託（order）驗證上，`price_precision` 與 `size_precision` 設定 `RiskEngine` 接受的最大小數位數；`price_increment` 與 `size_increment` 記錄對應的最小變動單位。

| 欄位              | 約束                                  | 範例              |
| ----------------- | ------------------------------------- | ----------------- |
| `price_precision` | 委託（order）價格、觸發價、成交（fill）。 | `2` -> `50000.01` |
| `size_precision`  | 委託（order）數量與成交（fill）大小。     | `5` -> `1.00001`  |

價格最小變動單位（price increment）的精度必須與 `price_precision` 一致，數量最小變動單位（size increment）的精度必須與 `size_precision` 一致。例如 `price_precision=2` 對應 `price_increment=Price(0.01, 2)`。

使用金融商品（instrument）的 factory 方法將數值無條件進位到設定的精度：

```python
instrument = self.cache.instrument(instrument_id)

price = instrument.make_price(0.90500)
quantity = instrument.make_qty(150)
```

這些方法會進位到對應的變動單位精度——金融商品（instrument）建構時即要求兩者與宣告的精度一致。它們不保證結果是 `0.25` 這類變動單位的倍數。

:::warning
`RiskEngine` 不會自動進位。若為支援 2 位小數的金融商品（instrument）建立 5 位小數的 `Price`，委託（order）會被拒絕（denied）。請用 `instrument.make_price()` 與 `instrument.make_qty()` 明確進位。`RiskEngine` 也不驗證變動單位的倍數，送出前請自行確保價格與數量符合 venue 的級距。
:::

## 限制、保證金與費用

venue 與 adapter 定義可包含可選的限制：

- `max_quantity` 與 `min_quantity`。
- `max_notional` 與 `min_notional`。
- `max_price` 與 `min_price`。

保證金模型使用 `margin_init` 與 `margin_maint` 計算初始與維持保證金。maker 與 taker 費率套用於手續費計算。Nautilus 在所有 adapter 與回測之間採用單一費率慣例：

- 正費率代表手續費。
- 負費率代表退佣（rebate）。

更深入的會計行為見 [Accounting](../../../../docs/concepts/accounting.md)。

## 詮釋資料（metadata）

`info` 欄位以可 JSON 序列化的字典保留原始或 adapter 專屬的詮釋資料（metadata）。當 venue 公布了不屬於 Nautilus 統一金融商品（instrument）API 的有用細節時，可使用它。

## 相關指南

- [Data](../../../../docs/concepts/data/) — 涵蓋引用金融商品（instrument）的市場資料型別。
- [Orders](../../../../docs/concepts/orders/) — 涵蓋引用金融商品（instrument）的委託（order）欄位。
- [Synthetics](../../../../docs/concepts/synthetics.md) — 涵蓋本地公式推導的金融商品（instrument）。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/instruments.html) — 列出 Python 建構子與成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/model/instruments.html`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 bar.md 慣例）。
- 「型別」欄的分類標籤（Spot／Future／Swap 等）對應 `InstrumentClass` enum 的成員值（見 `crates/model` 的 `enums` 模組）；`CryptoPerpetual` 與 `PerpetualContract` 的「swap」即永續合約的英文業界慣稱（perpetual swap），非利率交換。
- 精度節的兩個 warning 是本頁實務重點：`RiskEngine` 只按精度驗證、不自動進位也不驗證變動單位倍數——`make_price()`／`make_qty()` 負責進位，倍數符合與否是使用者責任。
- 本頁 Python 範例皆為 v2 頂層 import（`nautilus_trader.model`、`nautilus_trader.testkit.providers`），無 v1 殘留。
