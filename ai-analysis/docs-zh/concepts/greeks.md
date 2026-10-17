# 選擇權 greeks（Greeks）

> 原文：[docs/concepts/greeks.md](../../../docs/concepts/greeks.md) · 最後對齊 `55c0e82053` · EN blob: `03ceceb11d70fc13e63510cbef77ef6f8bdba8ee`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

選擇權 greeks 雙路徑頁：venue 提供的路徑（`OptionGreeks` 訂閱、持久化與重放、核心 schema 與自訂資料分界、底層 Rust 型別與 Black-Scholes 函式）對上本地路徑（`GreeksCalculator`：金融商品（instrument）greeks、衝擊情境（shock scenario）、波動率更新、beta 加權、時間加權 vega 與投資組合（portfolio）彙總；`GreeksData`／`PortfolioGreeks` 欄位表、`YieldCurve` 自訂資料收益率曲線與 Arrow 錄製）。末段附兩路徑選擇對照表與五個 greek 的正式定義。互補頁：options（訂閱 API 與選擇權鏈）、custom_data（超出核心 schema 的欄位去處）。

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

重放期間，持久化的 greeks 經與 live 資料相同的 `on_option_greeks` 處理器（handler）送達已訂閱的 actor 或 strategy。它們也餵送選擇權鏈彙總。

當 strategy 訂閱 `OptionChainSlice` 時，回測資料引擎（data engine）為每個選擇權金融商品（instrument）聯結重放的 `OptionGreeks` 與重放的 `QuoteTick` BBO 更新。`underlying_price` 欄位為 ATM 篩選播種，`delta` 則透過 `StrikeRange.delta(target, tolerance)` 支援以 delta 為基準的履約價（strike）篩選。

### 核心 schema 與自訂資料

原生 `OptionGreeks` 欄位構成核心 schema：五個標準 greeks（`delta`、`gamma`、`vega`、`theta` 與 `rho`），加上隱含波動率（implied volatility）、標的價格、未平倉量（open interest）與慣例。這些欄位名稱是穩定的。

> No single schema covers all Greeks use cases.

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
# result.delta, result.gamma, result.vega, result.theta, result.rho, result.price, result.vol

# Imply volatility from market price, then compute Greeks
result = imply_vol_and_greeks(s=100.0, r=0.05, b=0.0, is_call=True, k=100.0, t=0.25, price=5.0)

# Refine volatility from a starting estimate, with a full-solver fallback
result = refine_vol_and_greeks(
    s=100.0, r=0.05, b=0.0, is_call=True, k=100.0, t=0.25, target_price=5.0, initial_vol=0.18
)
```

`refine_vol_and_greeks()` 先執行一步 Halley 精化。唯有當波動率維持在精化邊界內，且模型價格與權利金的偏差在 0.01% 以內時，才接受該結果；否則執行完整的隱含波動率（implied volatility）求解。

Python 定價函式對無效的輸入或結果拋出 `ValueError`。IV 函式也會拒絕不存在有限正值隱含波動率（implied volatility）的權利金。`imply_vol()` 回傳純量解而不重新定價。求解 IV 並回傳 greeks 的函式要求重新定價偏差在 0.01% 以內，並在快速核心（fast kernel）精度不足時改用精確實作。已知波動率的定價在快速結果非有限或不一致時，也改用精確實作。若精確結果仍未通過驗證，函式拋出 `ValueError`。

這些函式回傳的 `BlackScholesGreeksResult` 包含：`price`、`vol`、`delta`、`gamma`、`vega`、`theta`、`itm_prob` 與 `rho`。

慣例：

- Vega 以 0.01 縮放（對 1 個百分點波動率變動的敏感度）。
- Theta 以 1/365.25 縮放（每日衰退）。
- Rho 以 0.01 縮放（對 1 個百分點利率變動的敏感度）。
- 美式選擇權在 greeks 計算中以歐式定價。

對 Python 定價函式而言，`db_dr=0.0` 在利率變動時保持持有成本（cost of carry）固定。當持有成本為 `r - q` 且股利率 `q` 保持固定（包括 `r == q`）時，使用 `db_dr=1.0`。此可選的最尾參數保留了既有位置呼叫的相容性。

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

1. 查找金融商品（instrument），並在使用快取的 greeks 前拒絕已到期選擇權或不支援的選擇權價差（spread）。
1. 當全新或受衝擊的評價需要標的時，解析標的。
1. 從快取取價：標準金融商品（instrument）偏好 `MID`，後備為 `LAST`。真正的指數
   金融商品（instrument）偏好快取的指數價格（index price）。
1. 從快取查找收益率曲線，後備為 `flat_interest_rate`。
1. 從有效的市場權利金求解隱含波動率（implied volatility），並計算經檢核的 greeks。
1. 回傳帶計算值的 `GreeksData` 物件。

> Missing prices return `None`, which lets strategies treat warm-up as a normal no-op path.

缺少價格時回傳 `None`，讓 strategy 把暖機視為正常的無操作路徑。缺少金融商品（instrument）定義、已到期選擇權、選擇權價差、無效的衝擊輸入或結果，以及隱含波動率（implied volatility）求解失敗，都會拋出 `ValueError`。回傳快取的選擇權 greeks 前會先檢查到期。

有股利率或曲線可用時，計算器將持有成本（cost of carry）推導為 `r - q`，否則將持有成本固定為零。受衝擊的快取評價保留其快取的數值輸入，並從本次呼叫的股利率或可用的股利曲線選擇持有成本對利率的敏感度。

對期貨與股票等非選擇權金融商品（instrument），計算器回傳的 `GreeksData` 帶 `delta=1` 或 beta 加權 delta，且 gamma、vega、theta 與 rho 為零。選擇權專屬欄位保留其預設值。

#### 衝擊情境（shock scenario）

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

有快取的 greeks 時，`update_vol=True` 以快取的波動率作為精化種子，並採用上述的驗證與完整求解器後備。若快取中沒有該金融商品（instrument）先前的 greeks，計算器會執行完整的隱含波動率（implied volatility）求解。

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
- `greeks_filter`：可呼叫物件，在 `pnl`、`price` 與各 greek 值先按契約乘數（multiplier）、
  再按帶符號部位（position）數量縮放後，接收每個部位（position）的 `GreeksData`；
  回傳 `True` 即納入。金融商品（instrument）情境（含 `multiplier` 與 `quantity`）保持不變。
  請直接使用這些值：`to_portfolio_greeks()` 或 Python 純量乘法會再次套用乘數。

單一金融商品（instrument）評價失敗或彙總值非有限時，計算器拋出 `ValueError`；計算不會回傳部分的投資組合（portfolio）結果。

### GreeksData

`GreeksData` 承載單一金融商品（instrument）一次 greeks 計算的情境，從 `nautilus_trader.model` 暴露。請求的快取與發布只在驗證成功後使用未受衝擊的選擇權評價；快取的評價則略過這些操作，套用衝擊時亦然。Rust 的 `GreeksCalculator` 可發布到 `data.GreeksData.underlying={underlying}.instrument_id={instrument_id}` 主題（topic），以標的代號（symbol）與完整選擇權金融商品（instrument）ID 為鍵。Python 介面（surface）不暴露該旗標。

| 欄位               | 型別           | 說明                                                          |
| ------------------ | -------------- | ------------------------------------------------------------- |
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
| `cost_of_carry`    | `float`        | 持有成本（有提供時為 `r - 股利率`，否則為零）。               |
| `vol`              | `float`        | 隱含波動率（implied volatility）。                            |
| `pnl`              | `float`        | 相對部位（position）進場的損益（PnL）（有提供部位（position）時）。 |
| `price`            | `float`        | 選擇權模型價格，或非選擇權部位（position）損益（PnL）。       |
| `delta`            | `float`        | Delta。                                                       |
| `gamma`            | `float`        | Gamma。                                                       |
| `vega`             | `float`        | 每一個百分點波動率的 Vega。                                   |
| `theta`            | `float`        | 每日 theta。                                                  |
| `rho`              | `float`        | 每一個百分點利率的 Rho。                                      |
| `itm_prob`         | `float`        | 價內機率。                                                    |
| `ts_event`         | `int`          | 事件時間戳（奈秒）。                                          |
| `ts_init`          | `int`          | 初始化時間戳（奈秒）。                                        |

`GreeksData.to_portfolio_greeks()` 對 `pnl`、`price` 與全部五個 greek 值（含 `rho`）一次套用契約乘數（multiplier），回傳帶相同時間戳的 `PortfolioGreeks`。它把部位（position）數量的縮放留給呼叫端，並保留每單位的 `GreeksData`。在 Python 中，`scalar * greeks_data` 會轉換並縮放結果，回傳 `PortfolioGreeks`。

`portfolio_greeks()` 在篩選與彙總前採用這種「先乘數、後數量」的縮放。中間的 `quantity` 欄位保持 `1`，且不屬於 `PortfolioGreeks`。Rust 呼叫端可用 `quantity * &greeks_data.to_portfolio_greeks()` 得到相同結果；Rust 運算式 `quantity * &greeks_data` 則保持僅按數量縮放，回傳 `GreeksData`。

### PortfolioGreeks

`PortfolioGreeks` 是轉換與投資組合（portfolio）彙總的結果。

Rust 與 Python 皆支援投資組合（portfolio）結果的相加，並保留左運算元的時間戳。純量在左的乘法縮放 `pnl`、`price` 與全部五個 greek 值，同時保留時間戳；Rust 使用 `scalar * &portfolio_greeks`，Python 使用 `scalar * portfolio_greeks`。Python 的 `GreeksData` 與 `PortfolioGreeks` 型別僅支援純量在左的乘法。

| 欄位       | 型別    | 說明                                          |
| ---------- | ------- | --------------------------------------------- |
| `pnl`      | `float` | 帶乘數與帶符號數量縮放後的彙總損益（PnL）。   |
| `price`    | `float` | 帶乘數與帶符號數量縮放後的彙總模型價值。      |
| `delta`    | `float` | 投資組合（portfolio）delta。                  |
| `gamma`    | `float` | 投資組合（portfolio）gamma。                  |
| `vega`     | `float` | 投資組合（portfolio）vega。                   |
| `theta`    | `float` | 投資組合（portfolio）theta。                  |
| `rho`      | `float` | 每一個百分點利率的投資組合（portfolio）rho。  |
| `ts_event` | `int`   | 事件時間戳（奈秒）。                          |
| `ts_init`  | `int`   | 初始化時間戳（奈秒）。                        |

### 收益率曲線

`YieldCurve` 以年為單位的期限（tenor）持有利率或股利率。只有一個利率的曲線為平坦曲線，三個點（含）以上的曲線則做插值。計算器以 `curve_name` 查找快取的曲線：利率用選擇權的計價貨幣（quote currency）代碼（如 `USD`），股利率用標的金融商品（instrument）ID。沒有匹配的曲線時，使用 `flat_interest_rate` 與 `flat_dividend_yield`。

`YieldCurve` 是自訂資料。將每條曲線包進 `CustomData`，即可寫入資料目錄（data catalog）、在回測（backtesting）中重放，或發布給已訂閱的 actor。資料引擎（data engine）不會快取曲線，因此收到曲線的 actor 必須先呼叫 `cache.add_yield_curve()`，計算器才能使用它：

```python
from nautilus_trader.model import CustomData
from nautilus_trader.model import DataType

YIELD_CURVES = DataType("YieldCurve", {"curve_name": "USD"})


def on_start(self) -> None:
    self.subscribe_data(YIELD_CURVES)


def on_data(self, data: CustomData) -> None:
    self.cache.add_yield_curve(data.data)
```

Python 建構子為 `YieldCurve(curve_name, tenors, interest_rates, ts_event, ts_init)`。當 `tenors` 與 `interest_rates` 長度不一致、僅含兩個點或零個點、含非有限值，或 `tenors` 未以足以插值的步長嚴格遞增時，它會拋出 `ValueError`。`cache.add_yield_curve()` 會拒絕相同的曲線，包括從資料目錄（data catalog）或 JSON 解碼的曲線，因此計算器永遠不會評價它們。Python 在 import 時註冊該型別；Rust 需在資料目錄（data catalog）或串流寫入與查詢之前，呼叫 `nautilus_serialization::ensure_custom_data_registered::<YieldCurve>()`。

### 錄製計算值

`GreeksData` 與 `PortfolioGreeks` 支援在對應的 `NautilusRecordType` 選擇器（selector）下進行原生 Arrow 錄製。Rust 串流寫入器直接接受這些 record。已訂閱的寫入器也會捕捉 Rust 計算器發布的型別化 `GreeksData`。

在 Python 中，`StreamingFeatherWriter.write()` 接受 `GreeksData` 與 `PortfolioGreeks`。使用 `nautilus_trader.serialization.pyobjects_to_arrow_record_batch_bytes()` 編碼這些物件，再以 `ParquetDataCatalog.write_record_arrow_bytes()` 搭配對應的 record 選擇器儲存。

以 `query_record_arrow_bytes()` 或 `query_record_arrow_stream()` 讀取錄製的值。這些查詢回傳 Arrow 資料。計算得出的 record 不參與 `OptionGreeks` 市場資料重放，也不會填入計算器的快取。收益率曲線是自訂資料而非 record；見[收益率曲線](#收益率曲線)。

## 兩條路徑的選擇

| 準則                     | venue 提供（`OptionGreeks`）               | 本地計算器（`GreeksCalculator`）     |
| ------------------------ | ------------------------------------------ | ------------------------------------ |
| 計算                     | 由 venue 或經紀商完成                      | 本地 Black-Scholes                   |
| 延遲                     | 隨市場資料送達                             | 依需求計算                           |
| venue                    | Bybit、Deribit、Derive、Interactive Brokers 與 OKX | 任何具備所需價格的已快取選擇權 |
| 衝擊情境（shock scenario）                 | 不支援                                     | 現貨、波動率與時間衝擊               |
| 投資組合（portfolio）彙總 | 手動（如迭代 `OptionChainSlice`）        | 內建（經 `portfolio_greeks()`）      |
| beta 加權                | 不支援                                     | 內建                                 |
| 回測支援                 | 來自錄製的 `OptionGreeks` 資料             | 從任一時間點的快取價格               |
| 數值                     | delta、gamma、vega、theta、rho、IV 與未平倉量（open interest） | delta、gamma、vega、theta、rho、itm_prob 與 vol |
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

- 「衝擊情境（shock scenario）」已登錄 glossary B 表，本頁正文每次出現皆括注；「衝擊」單字裸用不受限（corpus 既有先例）。
- 「收益率曲線（yield curve）」「持有成本（cost of carry）」已登錄 glossary 自然化詞表；`YieldCurve`／`flat_interest_rate` 等型別與參數名依機械規則保留原文（`YieldCurveData` 舊名已隨 EN 改版消失）。
- 「期限（tenor）」為本頁新引入詞，首現括注一次、後續裸用，尚未登錄 glossary（建議見翻譯報告）。
- ATM 依微結構慣例保留英文（at-the-money，價平）；`vanna`／`volga`／`charm` 為二階 greeks 專名，保留英文。
- 表格與正文中的 `convention` 譯「慣例」（`GreeksConvention` 型別名依機械規則保留）。
- 本頁 Python 範例皆為 `nautilus_trader.<module>` 頂層 import，無 v1 殘留。
