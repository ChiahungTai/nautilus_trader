# 成交（fill）價與撮合（Fill Prices and Matching）

> 原文：[docs/concepts/backtesting/fill-prices-and-matching.md](../../../../docs/concepts/backtesting/fill-prices-and-matching.md) · 最後對齊 `55c0e82053` · EN blob: `ce19a6564f53a88335626fd144ad033c6a537737`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁是撮合行為的總規則頁：歷史 order book 與 trade 資料不可變（模擬成交（fill）不回寫歷史 book），因此「同一份顯示流動性能否成交（fill）多張模擬委託（order）」需要顯式假設——`liquidity_consumption` 與成交（fill）模型（fill model）的 `random_seed` 是兩個控制。依序：L2/L3 與 L1 的成交（fill）價規則表（L1 殘量差一 tick 帶三個防護條件）、bar 觸發的市價委託（market order）成交（fill）（跳空 vs. 區間內）、價格保護、order book 不可變性與消耗追蹤、精度要求（`FIXED_PRECISION` 兩層規則）。與 trade-execution／bar-execution／fill-models 三頁互為交叉引用。

## 正文

回測撮合引擎（matching engine）將錄製的 order book 與 trade 資料視為**不可變**：模擬的成交（fill）不會編輯歷史 book。這保留了重放的市場，同時要求對「同一份顯示流動性能否成交（fill）多於一張模擬委託（order）」做出顯式假設。

> The backtest matching engine treats recorded order book and trade data as **immutable**: simulated
> fills do not edit the historical book.

引擎為這些假設提供兩個控制：

- `liquidity_consumption=True` 追蹤每個價位層級被消耗的顯示量（displayed size）。
- 為成交（fill）模型（fill model）固定 `random_seed`，可讓該模型的機率決策可重複。它不配置該模型以外的
  隨機性或執行順序。

## 成交（fill）價決定

成交（fill）價取決於委託（order）型別、流動性方向（liquidity side）、book 型別，以及觸發該次撮合的市場
狀態。

### L2 與 L3 book

有深度資料時，市價型委託（order）會走過交叉的 book 層級。限價型委託（order）在作為 taker 時收到
交叉的 book 價格，在作為 maker 時使用其限價。

| 委託（order）型別 | 成交（fill）行為 |
| ---------------------- | ----------------------------------------------------------------- |
| `MARKET` | 作為 taker 走過交叉的 book 層級。 |
| `MARKET_TO_LIMIT` | 走過 book，之後以首次成交（fill）價讓剩餘數量掛著。 |
| `LIMIT` | 作為 taker 用交叉層級，或作為 maker 用限價。 |
| `STOP_MARKET` | 觸發後走過交叉層級。 |
| `STOP_LIMIT` | 觸發後使用限價型規則。 |
| `MARKET_IF_TOUCHED` | 觸發後走過交叉層級。 |
| `LIMIT_IF_TOUCHED` | 觸發後使用限價型規則。 |
| `TRAILING_STOP_MARKET` | 啟動（activation）並觸發後走過交叉層級。 |
| `TRAILING_STOP_LIMIT` | 啟動（activation）並觸發後使用限價型規則。 |

當可用的交叉量小於剩餘數量時，深度委託（order）可以部分成交（fill）。

### L1 book

在 L1 book 下，錄製的市場只暴露最佳 bid 與 ask：

| 委託（order）類別 | 成交（fill）行為 |
| ------ | ------ |
| `MARKET`、`MARKET_IF_TOUCHED`、`STOP_MARKET` 與 `TRAILING_STOP_MARKET` | 使用市場價或觸發價規則，之後將任何殘量以差一 tick 的較差價格成交（fill）。 |
| `MARKET_TO_LIMIT` | 使用最佳對側報價，之後以首次成交（fill）價讓剩餘數量掛著。 |
| 限價型 taker | 使用最佳交叉報價，以限價為界。 |
| 限價型 maker | 被 trade 或市場移動撮合時，使用限價。 |

在符合資格的市價型委託（order）耗盡 L1 顯示量（displayed size）之後，引擎會將殘量以差一 tick 的較差價格成交（fill），除非該價格會：

- 越過配置的價格保護邊界。
- 越過金融商品（instrument）的 `min_price` 或 `max_price`。
- 觸及零或負的價格，而金融商品（instrument）不允許這種價格。

這條**確定性的殘餘規則**，與成交（fill）模型（fill model）的機率性滑價是分開的。

Trade 驅動的撮合還有一條額外規則。若一筆 trade 在 book 未含的價格上提供了成交（fill）證據，引擎會以委託（order）的限價成交（fill）。該次成交（fill）的數量，以該筆 trade 的量為上限。見
[基於 trade 的執行](../../../../docs/concepts/backtesting/trade-execution.md#trade-driven-matching)。

成交（fill）模型（fill model）可以改變價格，或提供合成的深度 book。見
[成交（fill）模型（fill model）](../../../../docs/concepts/backtesting/fill-models.md)。

### 以 bar 觸發的市價委託（market order）成交（fill）

bar 執行會為 `STOP_MARKET`、`MARKET_IF_TOUCHED` 與 `TRAILING_STOP_MARKET` 委託（order），區分跳空
與 bar 內（intrabar）移動。

若 bar 開在觸發價之外，委託（order）以模擬的市場價格成交（fill）。例如，觸發價 100 的 SELL stop，
可在下一根 bar 開在 90 時以 90 成交（fill）。

若 bar 開盤時尚未越過觸發價，而稍後的高、低或收盤穿越了它，引擎會使用觸發價。例如：

1. 一張 SELL stop 的觸發價為 100。
1. bar 開在 102。
1. 低點來到 98。
1. 委託（order）以 100 成交（fill）。

此規則假設價格連續地穿越觸發價。當策略需要更精確的跳空與路徑行為時，請改用 quote、trade 或
order book 資料。

## 價格保護

**價格保護**限制 `MARKET` 與 `STOP_MARKET` 委託（order）可以把 book 走多遠。以金融商品（instrument）
價格最小變動單位（price increment）的點數來配置偏移：

```python
from decimal import Decimal

from nautilus_trader.config import BacktestVenueConfig
from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.model import AccountType
from nautilus_trader.model import BookType
from nautilus_trader.model import OmsType

venue = BacktestVenueConfig(
    name="SIM",
    oms_type=OmsType.NETTING,
    account_type=AccountType.MARGIN,
    book_type=BookType.L2_MBP,
    starting_balances=["100_000 USDT"],
    price_protection_points=100,
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
```

引擎在成交（fill）時計算邊界：

- BUY：`ask + (points * price_increment)`
- SELL：`bid - (points * price_increment)`

對價格最小變動單位（price increment）為 0.01 的金融商品（instrument），100 點允許一張 BUY 最多在
當前 ask 之上 1.00 成交（fill）。邊界之外的層級會被排除，因此委託（order）可能保持部分成交（fill）。

- 市價委託（market order）在被處理時取得其邊界。
- Stop-market 委託（order）則在觸發時取得邊界，使用當時的 bid 或 ask。

設 `price_protection_points=0` 可停用保護。

## Order book 不可變性

模擬的成交（fill）永不遞減歷史 book。預設情況下，每次撮合迭代都可以使用完整的錄製量：

```python
from decimal import Decimal

from nautilus_trader.config import BacktestVenueConfig
from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.model import AccountType
from nautilus_trader.model import BookType
from nautilus_trader.model import OmsType

venue = BacktestVenueConfig(
    name="SIM",
    oms_type=OmsType.NETTING,
    account_type=AccountType.CASH,
    book_type=BookType.L1_MBP,
    starting_balances=["100_000 USD"],
    liquidity_consumption=True,
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
```

在 `liquidity_consumption=True` 下，引擎為每個價位層級記錄原始量與已消耗量。可用量為
`original_size - consumed`。該層級新鮮的 book 更新，會把記錄重置為新的顯示量（displayed size）。

### L1 被動方（passive）成交（fill）

當 L1 市場穿越一張被動限價單時：

| `liquidity_consumption` | 剩餘數量的行為 |
| ----------------------- | --------------------------------------------------------------------- |
| `False` | 以限價成交（fill）完整剩餘數量的委託（order）。 |
| `True` | 只成交（fill）未消耗的顯示量（displayed size），其餘保持未成交（fill）。 |

例如：

1. Ask 為 100.10、50 個單位。
1. 一張 1,000 單位的 BUY LIMIT 掛在 100.05。
1. 下一個 ask 為 100.00、30 個單位。
1. 啟用消耗時，成交（fill） 30 個單位，970 個單位保持未成交（fill）。
1. 之後的更新可以提供更多新鮮的量。

### Trade 消耗

一筆 trade 可以在當前 book 未含的價格上，提供可執行的量。啟用消耗時，trade 驅動的成交（fill）會
共享該量，而不是讓每張委託（order）都消耗完整的 trade。

對 L2 與 L3 book，觸發用的 trade 可能已經消耗了顯示深度。引擎會在被觸發的委託（order）使用剩餘
層級之前，先扣除該部分量。當較新的 book 更新已經反映該 trade 時，引擎會跳過這項調整。

成交（fill）模型（fill model）回傳的合成 book，不使用逐層消耗追蹤。模型必須自行表達其流動性假設。

### 限制

> Consumption tracking estimates **available size**, not **order priority**.

消耗追蹤估計的是**可用量**，而不是委託（order）的**優先序**。要追蹤顯示佇列，請搭配 book 與 trade 資料
設定 `queue_position=True`，或使用 `prob_fill_on_limit` 做機率近似。

Trade 驅動的成交（fill）也是機會式的：一筆成交（fill）證明流動性曾經短暫存在，不代表它在該錄製 trade
之後仍然可用。

## 精度要求

當金融商品（instrument）配置的精度未超過建置的 `FIXED_PRECISION` 時，撮合引擎（matching engine）對新委託（order）與委託（order）更新接受較低或相等的精度。例如，數量 `1` 對 size 精度 3 有效，價格 `100` 對價格精度 2 有效。

對這類金融商品（instrument），較高的精度會被拒絕，即使多出的小數位都是零：`1.0000` 對 size 精度 3 無效。

非整數的成交（fill）與數量削減會保持精確值。一張數量 `1` 的委託（order）被部分成交（fill） `0.500` 時，會回報 `0.500` 已成交（fill）、`0.500` 剩餘。

DeFi 建置可以使用高於 `FIXED_PRECISION` 的金融商品（instrument）精度。對這類金融商品（instrument），下表列出的受驗證委託（order）欄位要求**精確精度（exact precision）**：金融商品（instrument）要求 18 時，精度 17 與精度 0 都會被拒絕。列出的市場資料欄位必須與金融商品（instrument）配置的 `price_precision` 與 `size_precision` 完全相符。

無效精度的後果，取決於它從哪個位置進入撮合引擎（matching engine）：

| 輸入 | 被驗證欄位 | 無效精度的後果 |
| ------ | ------ | ------ |
| `QuoteTick` | bid 與 ask 的價格及數量 | 記錄警告並跳過該 tick。 |
| `TradeTick` | 價格與數量 | 記錄警告並跳過該 tick。 |
| 可執行 `Bar` | 開、高、低、收與成交量 | 記錄警告並跳過該 bar。 |
| 新委託（order） | 數量、顯示量（display quantity）、價格與觸發價 | 拒絕該委託（order）。 |
| 委託（order）更新 | 數量、價格與觸發價 | 拒絕該修改。 |
| 產生的成交（fill） | 成交（fill）價與數量 | 相容時正規化；否則記錄警告並跳過該成交（fill）。 |

引擎在連續 **20 次市場資料精度不匹配**後，會記錄一則錯誤。在 `shutdown_on_error=True` 下，該錯誤可請求
一次正常的回測關閉。一筆有效的 quote、trade 或可執行 bar，會重置連續不匹配的計數。

**Bar 成交量**：`Bar.volume` 必須使用金融商品（instrument）的數量單位與 size 精度。建立 bar 之前，請先轉換資料
供應商特定的 quote-volume 欄位。

使用金融商品（instrument）的工廠方法來建構相容的值：

```python
price = instrument.make_price(raw_price)
quantity = instrument.make_qty(raw_quantity)
```

同時也請確認金融商品（instrument）定義與資料來源相符，且自訂載入器保留了來源精度。

## 譯註

- 「跳空 vs. 區間內」規則假設價格連續穿越觸發價——跳空以模擬市價成交（fill）、區間內以觸發價成交（fill）；需要更真實的路徑行為時改用 tick 級資料。
- 差一 tick 的殘餘規則帶三個防護條件（價格保護邊界、`min_price`／`max_price`、零或負價格）——任一條件成立，即不以差一 tick 的較差價格成交（fill）；此規則是確定性的，與成交（fill）模型（fill model）的機率性滑價分開。
- 精度驗證分兩層：金融商品（instrument）精度未超過建置的 `FIXED_PRECISION` 時，委託（order）欄位接受較低或相等精度、拒絕較高精度（補零亦然），非整數的成交（fill）與數量削減會保持精確值；DeFi 建置（精度可高於 `FIXED_PRECISION`）的委託（order）欄位則要求精確精度（exact precision），市場資料欄位必須與配置精度完全相符。
- 精度表「警告並跳過」的累積後果：連續 20 次 → 錯誤記錄 → 搭配 `shutdown_on_error=True` 可觸發正常關閉；有效的 quote／trade／bar 會重置計數（不會無限累積）。
- `liquidity_consumption` 與 `queue_position` 是兩個正交控制：前者估可用量、後者模擬顯示佇列的優先序，`prob_fill_on_limit` 則是機率近似——三者的取捨見 trade-execution 與 fill-models 兩頁。
