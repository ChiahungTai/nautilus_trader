# 選擇權 greeks（Greeks）

> 原文：[docs/concepts/greeks.md](../../../docs/concepts/greeks.md) · 最後對齊 `a369dfd5b2`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

選擇權 greeks 雙路徑頁：venue 提供的路徑（`OptionGreeks` 訂閱、持久化與重放、核心 schema 與自訂資料分界、底層 Rust 型別與 Black-Scholes 函式）對上本地路徑（`GreeksCalculator`：金融商品（instrument）greeks、衝擊情境（shock scenario）、波動率更新、beta 加權、時間加權 vega 與投資組合（portfolio）彙總；`GreeksData`／`PortfolioGreeks` 欄位表與收益率曲線）。末段附兩路徑選擇對照表與五個 greek 的正式定義。互補頁：options（訂閱 API 與選擇權鏈）、custom_data（超出核心 schema 的欄位去處）。

## 正文

Nautilus 提供兩條使用選擇權 greeks 的路徑；greeks 衡量選擇權價格如何回應市場變數的變動：

1. **venue 提供的 greeks**：經 `OptionGreeks` 資料型別與選擇權鏈彙總系統，從支援的
   venue（交易場所）串流而來的即時 greeks。
1. **本地 greeks 計算器**：`GreeksCalculator` 從快取的市場資料計算 Black-Scholes greeks，
   支援投資組合（portfolio）彙總、衝擊情境（shock scenario）與 beta 加權。

> Venue-provided Greeks arrive through the data subscription system and require no local
> computation.

兩條路徑可獨立使用，也可合併。venue 提供的 greeks 經資料訂閱系統送達，無需本地計算；本地計算器則涵蓋不串流 greeks 的 venue、回測（backtesting），以及衝擊情境（shock scenario）、beta 加權與百分比 greeks 等自訂調整。

## venue 提供的 greeks

### OptionGreeks

`OptionGreeks` 型別表示單一選擇權契約由 venue 提供的敏感度。它是經 PyO3 暴露給 Python 的 Rust 原生型別。

| 欄位               | 型別               | 說明                                  |
| ------------------ | ------------------ | ------------------------------------- |
| `instrument_id`    | `InstrumentId`     | 此 greeks 適用的選擇權契約。         |
| `convention`       | `GreeksConvention` | 這些 greeks 的計價單位（numeraire）慣例。 |
| `delta`            | `float`            | 選擇權價格對每單位標的的變化率。      |
| `gamma`            | `float`            | delta 對每單位標的的變化率。          |
| `vega`             | `float`            | venue 回報的 vega。                   |
| `theta`            | `float`            | venue 回報的 theta。                  |
| `rho`              | `float`            | venue 回報的 rho；預設為零。          |
| `mark_iv`          | `float` or None    | 標記隱含波動率（implied volatility）。 |
| `bid_iv`           | `float` or None    | 買價隱含波動率（implied volatility）。 |
| `ask_iv`           | `float` or None    | 賣價隱含波動率（implied volatility）。 |
| `underlying_price` | `float` or None    | 計算當時的標的價格。                  |
| `open_interest`    | `float` or None    | 該契約的未平倉量（open interest）。   |
| `ts_event`         | `int`              | 事件的 UNIX 時間戳（奈秒）。          |
| `ts_init`          | `int`              | 初始化時的 UNIX 時間戳（奈秒）。      |

從 actor 或 strategy 訂閱：

```python
self.subscribe_option_greeks(instrument_id, client_id=ClientId("DERIBIT"))
```

處理更新：

```python
def on_option_greeks(self, greeks: OptionGreeks) -> None:
    self.log.info(f"delta={greeks.delta:.4f} gamma={greeks.gamma:.6f}")
```

完整訂閱 API（含選擇權鏈彙總、履約價（strike）範圍篩選與快照模式）見 [Options](../../../docs/concepts/options.md) 指南。

### 持久化與重放

`OptionGreeks` 是 `Data` enum 的原生成員，因此作為內建市場資料（而非自訂資料）持久化到資料目錄（data catalog）並在回測中重放。使用型別專屬的 catalog 方法寫入與查詢：

```python
catalog.write_option_greeks(greeks)  # greeks: list[OptionGreeks]
greeks = catalog.query_option_greeks()
```

重放期間，持久化的 greeks 經與 live 資料相同的 `on_option_greeks` 處理器（handler）送達已訂閱的 actor 或 strategy。它們也餵送選擇權鏈彙總：當 strategy 訂閱 `OptionChainSlice` 時，回測資料引擎（data engine）為每個選擇權金融商品（instrument）聯結重放的 `OptionGreeks` 與重放的 `QuoteTick` BBO 更新。`underlying_price` 欄位為 ATM 篩選播種，`delta` 則透過 `StrikeRange.delta(target, tolerance)` 支援以 delta 為基準的履約價（strike）篩選。

### 核心 schema 與自訂資料

原生 `OptionGreeks` 欄位構成核心 schema：五個標準 greeks（`delta`、`gamma`、`vega`、`theta` 與 `rho`），加上隱含波動率（implied volatility）、標的價格、未平倉量（open interest）與慣例。這些欄位名稱是穩定的。

> No single schema covers every Greeks use case.

沒有單一 schema 能涵蓋所有 greeks 使用情境。請將 venue 專屬或模型專屬的值（如 `vanna`、`volga`、`charm`、校準輸入或波動率曲面詮釋資料（metadata））放入[自訂資料](../../../docs/concepts/custom_data.md)，而非原生型別。可選的 venue 欄位為 nullable；`convention` 不可為 null，在 Python 預設為 `GreeksConvention.BLACK_SCHOLES`。

### 底層 Rust 型別

核心 Rust 實作橫跨 `crates/model/src/data/greeks.rs` 與 `crates/model/src/data/option_chain.rs`：

- `OptionGreekValues`：帶 `delta`、`gamma`、`vega`、`theta` 與 `rho` 欄位的純 struct。
  實作 `Add` 與 `Mul<f64>` 供彙總。
- `OptionGreeks`：以 `instrument_id`、`convention`、隱含波動率（implied volatility）欄位
  與時間戳包裝 `OptionGreekValues`。實作 `Deref<Target = OptionGreekValues>`，讓 Rust
  呼叫端可直接存取 greek 欄位。
- `HasGreeks` trait：提供回傳 `OptionGreekValues` 的 `greeks()` 方法。由 `OptionGreeks`、
  `GreeksData`、`PortfolioGreeks` 與 `BlackScholesGreeksResult` 實作。

### Black-Scholes 函式

來自 `crates/model/src/data/greeks.rs` 的低階定價函式也暴露給 Python：

```python
from nautilus_trader.model import (
    black_scholes_greeks,
    imply_vol,
    imply_vol_and_greeks,
    refine_vol_and_greeks,
)

# Compute Greeks given known volatility
result = black_scholes_greeks(s=100.0, r=0.05, b=0.0, vol=0.20, is_call=True, k=100.0, t=0.25)
# result.delta, result.gamma, result.vega, result.theta, result.price, result.vol

# Imply volatility from market price, then compute Greeks
result = imply_vol_and_greeks(s=100.0, r=0.05, b=0.0, is_call=True, k=100.0, t=0.25, price=5.0)

# Refine volatility from a starting estimate with one Halley iteration
result = refine_vol_and_greeks(
    s=100.0, r=0.05, b=0.0, is_call=True, k=100.0, t=0.25, target_price=5.0, initial_vol=0.18
)
```

`refine_vol_and_greeks()` 執行一步精化，不是完整的收斂迴圈。請搭配良好的起始估計使用；需要完整的隱含波動率（implied volatility）求解時使用 `imply_vol_and_greeks()`。

這些函式回傳的 `BlackScholesGreeksResult` 包含：`price`、`vol`、`delta`、`gamma`、`vega`、`theta` 與 `itm_prob`。

慣例：

- Vega 以 0.01 縮放（對 1 個百分點波動率變動的敏感度）。
- Theta 以 1/365.25 縮放（每日衰退）。
- 美式選擇權在 greeks 計算中以歐式定價。

## 本地 greeks 計算器

### GreeksCalculator

`GreeksCalculator` 從快取的市場資料計算 Black-Scholes greeks。它從 `nautilus_trader.common` 暴露，使用快取與時鐘，可從 actor 與 strategy 存取。

```python
from nautilus_trader.common import GreeksCalculator

# Typically created in on_start()
calculator = GreeksCalculator(cache=self.cache, clock=self.clock)
```

#### 金融商品（instrument）greeks

以數量 1 計算單一金融商品（instrument）（選擇權或標的）的 greeks：

```python
greeks = calculator.instrument_greeks(
    instrument_id=option_id,
    flat_interest_rate=0.0425,  # used if no yield curve in cache
)
# Returns GreeksData or None while market data is warming up.
```

對選擇權金融商品（instrument），計算器執行下列步驟：

1. 在快取中查找該金融商品（instrument）及其標的。
1. 從快取取價：標準金融商品（instrument）偏好 `MID`，後備為 `LAST`；真正的指數
   金融商品（instrument）偏好快取的指數價格（index price）。
1. 從快取查找收益率曲線，後備為 `flat_interest_rate`。
1. 以 `imply_vol_and_greeks` 從市場價格反推波動率。
1. 回傳帶計算值的 `GreeksData` 物件。

> Missing prices return `None`, which lets strategies treat warm-up as a normal no-op path.

缺少價格時回傳 `None`，讓 strategy 把暖機視為正常的無操作路徑；設置錯誤（如缺少金融商品（instrument）定義）則改為拋出 Python 例外。

對期貨與股票等非選擇權金融商品（instrument），計算器回傳的 `GreeksData` 帶 `delta=1` 或 beta 加權 delta，且 gamma、vega、theta 與 rho 為零。選擇權專屬欄位保留其預設值。

#### 衝擊情境

對現貨、波動率或時間套用假設的變動：

```python
greeks = calculator.instrument_greeks(
    instrument_id=option_id,
    spot_shock=10.0,  # +10 points on underlying
    vol_shock=0.02,  # +2 percentage points of volatility
    time_to_expiry_shock=1 / 365.25,  # roll forward one calendar day
)
```

#### 波動率更新

從快取的起點精化隱含波動率（implied volatility）：

```python
greeks = calculator.instrument_greeks(
    instrument_id=option_id,
    update_vol=True,  # use cached vol as starting point
    cache_greeks=True,  # store result for next iteration
)
```

有快取的 greeks 時，`update_vol=True` 使用上述單次迭代的精化器；若快取中沒有該金融商品（instrument）先前的 greeks，計算器會執行完整的隱含波動率（implied volatility）求解。

#### beta 加權 greeks

以指數表達 delta 與 gamma：

```python
greeks = calculator.instrument_greeks(
    instrument_id=option_id,
    index_instrument_id=InstrumentId.from_str("SPX.CBOE"),
    beta_weights={underlying_id: 1.15},
    percent_greeks=True,
)
```

#### 時間加權 vega

跨不同到期日正規化 vega：

```python
greeks = calculator.instrument_greeks(
    instrument_id=option_id,
    vega_time_weight_base=30,  # normalize to 30-day vega
)
```

#### 投資組合（portfolio）greeks

對符合篩選條件的所有未平倉部位（position）彙總 greeks：

```python
portfolio = calculator.portfolio_greeks(
    underlyings=["AAPL", "MSFT"],
    venue=Venue("CBOE"),
    strategy_id=StrategyId("DELTA_HEDGE-001"),
    flat_interest_rate=0.0425,
    index_instrument_id=InstrumentId.from_str("SPX.CBOE"),
    beta_weights=beta_dict,
    percent_greeks=True,
)
# Returns PortfolioGreeks.
```

篩選條件：

- `underlyings`：代號（symbol）前綴清單。例如 `["AAPL"]` 同時匹配 AAPL 股票與所有
  AAPL 選擇權。
- `venue`：限定單一 venue。
- `instrument_id`：限定單一金融商品（instrument）。
- `strategy_id`：限定單一 strategy。
- `side`：依部位（position）方向篩選，如 `LONG` 或 `SHORT`。
- `greeks_filter`：可呼叫物件，在 `pnl`、`price` 與各 greek 值以帶符號部位（position）
  數量縮放後，接收每個部位（position）的 `GreeksData`；回傳 `True` 即納入。

### GreeksData

`GreeksData` 承載單一金融商品（instrument）一次 greeks 計算的情境，從 `nautilus_trader.model` 暴露。傳入 `cache_greeks=True` 會將結果存入快取。Rust 的 `GreeksCalculator` 也可將它發布到 `data.GreeksData.instrument_id={symbol}` 主題（topic）；Python 介面（surface）不暴露該旗標。

| 欄位               | 型別           | 說明                                                          |
| ------------------ | -------------- | ------------------------------------------------------------- |
| `ts_init`          | `int`          | 初始化時間戳（奈秒）。                                        |
| `ts_event`         | `int`          | 事件時間戳（奈秒）。                                          |
| `instrument_id`    | `InstrumentId` | 本次計算的金融商品（instrument）。                            |
| `is_call`          | `bool`         | 買權或非選擇權結果為 `True`；賣權為 `False`。                 |
| `strike`           | `float`        | 履約價（strike）。                                            |
| `expiry`           | `int`          | 到期日，`YYYYMMDD` 整數。                                     |
| `expiry_in_days`   | `int`          | 距到期的天數。                                                |
| `expiry_in_years`  | `float`        | 距到期的年數（`expiry_in_days / 365.25`）。                   |
| `multiplier`       | `float`        | 契約乘數。                                                    |
| `quantity`         | `float`        | 數量，由 `instrument_greeks()` 設為 1。                       |
| `underlying_price` | `float`        | 計算所用的標的價格。                                          |
| `interest_rate`    | `float`        | 計算所用的利率。                                              |
| `cost_of_carry`    | `float`        | 持有成本（有提供時為 `r - 股利率`；否則為零）。               |
| `vol`              | `float`        | 隱含波動率（implied volatility）。                            |
| `pnl`              | `float`        | 相對部位（position）進場的損益（PnL）（有提供部位（position）時）。 |
| `price`            | `float`        | 選擇權模型價格；有提供時為非選擇權部位（position）損益（PnL）。 |
| `delta`            | `float`        | Delta。                                                       |
| `gamma`            | `float`        | Gamma。                                                       |
| `vega`             | `float`        | 每一個百分點波動率的 Vega。                                   |
| `theta`            | `float`        | 每日 theta。                                                  |
| `rho`              | `float`        | Rho，本地計算器設為零。                                       |
| `itm_prob`         | `float`        | 價內機率。                                                    |

在內部，`portfolio_greeks()` 先將 `pnl`、`price` 與各 greek 值乘以每個部位（position）的帶符號數量，再加入投資組合（portfolio）結果。中間的 `quantity` 欄位保持 `1`，且不屬於 `PortfolioGreeks`。計算不套用 `multiplier` 欄位，而公開的 Python 型別也不為此彙總暴露算術運算子。Rust 呼叫端可用 `quantity * &greeks_data` 套用相同的縮放，它會回傳 `pnl`、`price` 與各 greek 值已縮放的 `GreeksData`。

### PortfolioGreeks

`PortfolioGreeks` 是 `portfolio_greeks()` 的彙總結果。

Rust 型別實作 `Add` 以合併投資組合（portfolio）結果；Python 型別不暴露此運算子。

| 欄位      | 型別    | 說明                                    |
| --------- | ------- | --------------------------------------- |
| `ts_init` | `int`   | 初始化時間戳（奈秒）。                  |
| `ts_event` | `int`  | 事件時間戳（奈秒）。                    |
| `pnl`     | `float` | 帶符號數量縮放後的彙總損益（PnL）。     |
| `price`   | `float` | 帶符號數量縮放後的彙總模型價值。        |
| `delta`   | `float` | 投資組合（portfolio）delta。            |
| `gamma`   | `float` | 投資組合（portfolio）gamma。            |
| `vega`    | `float` | 投資組合（portfolio）vega。             |
| `theta`   | `float` | 投資組合（portfolio）theta。            |
| `rho`     | `float` | 投資組合（portfolio）rho；本地計算器結果為零。 |

### 收益率曲線

Python API 不暴露 Rust 的 `YieldCurveData` 型別。當 Python 計算需要與預設不同的利率時，對 `GreeksCalculator` 方法傳入 `flat_interest_rate` 與 `flat_dividend_yield`。Rust 呼叫端可使用 `YieldCurveData` 做插值利率或股利率曲線。

## 兩條路徑的選擇

| 準則                     | venue 提供（`OptionGreeks`）               | 本地計算器（`GreeksCalculator`）     |
| ------------------------ | ------------------------------------------ | ------------------------------------ |
| 計算                     | 由 venue 或經紀商完成                      | 本地 Black-Scholes                   |
| 延遲                     | 隨市場資料送達                             | 依需求計算                           |
| venue                    | Bybit、Deribit、Derive、Interactive Brokers 與 OKX | 任何具備所需價格的已快取選擇權 |
| 衝擊情境（shock scenario）                 | 不支援                                     | 現貨、波動率與時間衝擊               |
| 投資組合（portfolio）彙總 | 手動（如迭代 `OptionChainSlice`）        | 內建（經 `portfolio_greeks()`）      |
| beta 加權                | 不支援                                     | 內建                                 |
| 回測支援                 | 經錄製的 `OptionGreeks` 資料               | 從任一時間點的快取價格               |
| 數值                     | delta、gamma、vega、theta、rho、IV 與未平倉量（open interest） | delta、gamma、vega、theta、itm_prob 與 vol；rho 為零 |
| 資料型別                 | `OptionGreeks`                             | `GreeksData` 與 `PortfolioGreeks`    |

## greek 定義

這些術語出現在兩條路徑中。本地 Black-Scholes 函式如上所述縮放 vega 與 theta；`OptionGreeks` 保留各 venue 或經紀商回報的值，並記錄其 `convention`。

| greek     | 欄位      | 定義                                                                  |
| --------- | --------- | --------------------------------------------------------------------- |
| Delta     | `delta`   | 選擇權價格對標的價格的一階導數（`dV/dS`）。                            |
| Gamma     | `gamma`   | 選擇權價格對標的價格的二階導數（`d²V/dS²`）。                         |
| Vega      | `vega`    | 對隱含波動率（implied volatility）變動的敏感度（`dV/dVol`）。         |
| Theta     | `theta`   | 對時間流逝的敏感度（`dV/dt`）。                                       |
| Rho       | `rho`     | 對無風險利率變動的敏感度（`dV/dr`）。                                 |
| ITM prob | `itm_prob` | 選擇權到期時處於價內的機率：`P(ϕS_T > ϕK)`，其中買權 `ϕ = 1`、賣權 `ϕ = -1`。 |

## 範例

儲存庫提供完整可運行的範例：

- `examples/live/bybit/bybit_option_greeks.py`：訂閱 Bybit venue 提供的 greeks。
- `examples/live/deribit/deribit_option_greeks.py`：訂閱 Deribit venue 提供的 greeks。
- `examples/live/okx/okx_option_greeks.py`：訂閱 OKX venue 提供的 greeks。

## 相關指南

- [Options](../../../docs/concepts/options.md)：選擇權金融商品（instrument）、選擇權鏈訂閱與履約價（strike）篩選。
- [Data](../../../docs/concepts/data/)：內建資料型別、自訂資料與訂閱模型。
- [Actors](../../../docs/concepts/actors.md)：訂閱與處理器（handler）參考。
- [Strategies](../../../docs/concepts/strategies.md)：strategy 實作與處理器（handler）方法。

## 譯註

- 「衝擊情境（shock scenario）」為本頁新引入詞，首現括注一次、後續裸用，尚未登錄 glossary（建議見翻譯報告；corpus 既有「衝擊」裸用 3 行）。
- 「收益率曲線（yield curve）」「持有成本（cost of carry）」為本頁新引入的自然化財務詞（建議見報告）；`YieldCurveData`／`flat_interest_rate` 等型別與參數名依機械規則保留原文。
- ATM 依微結構慣例保留英文（at-the-money，價平）；`vanna`／`volga`／`charm` 為二階 greeks 專名，保留英文。
- 表格與正文中的 `convention` 譯「慣例」（`GreeksConvention` 型別名依機械規則保留）。
- 本頁 Python 範例皆為 `nautilus_trader.<module>` 頂層 import，無 v1 殘留。
