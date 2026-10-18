# 值型別（Value Types）

> 原文：[docs/concepts/value_types.md](../../../docs/concepts/value_types.md) · 最後對齊 `55c0e82053`
> EN blob: `2dd0c73c9ac21e8aa1c8b402312daa2e6b91d8ae`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

overview 值型別（value type）規格表的展開頁：`Price`／`Quantity`／`Money` 三個定點值型別（value type）的完整語義——不可變性、運算結果型別規則（同型別加減保型別、乘除退 `Decimal`、混合運算隨 Python 數值塔拓寬）、精度語義（precision 控制顯示與序列化而非相等比較；`Money` 精度跟隨貨幣；float 轉換精度上限 16 個小數位）、型別專屬約束（`Quantity` 非負、`Money` 貨幣相符）與常見模式。金融商品（instrument）層的精度約束見 instruments/index.md 的 Precision 節。

## 正文

NautilusTrader 提供專門的值型別（value type）來表達核心交易概念：`Price`、`Quantity` 與 `Money`。這些型別內部使用定點算術，在不同平台與環境間提供高效、確定性的計算。

## 總覽

| 型別       | 用途                                        | 帶號 | 貨幣 |
| ---------- | ------------------------------------------- | ---- | ---- |
| `Quantity` | 交易規模、委託（order）數量、部位（position）。 | 否   | -    |
| `Price`    | 市場價格、報價、價格檔位。                  | 是   | -    |
| `Money`    | 貨幣金額、損益（PnL）、帳戶餘額。           | 是   | 是   |

## 不可變性

> In Python, all value types are **immutable**. Once a value is constructed, it cannot be changed.

在 Python 中，所有值型別（value type）都是**不可變的**。值一旦建構就無法改變。運算不會變動原物件。

```python
from nautilus_trader.model import Quantity

qty1 = Quantity(100, precision=0)
qty2 = Quantity(50, precision=0)

# This creates a NEW Quantity; qty1 and qty2 are unchanged
result = qty1 + qty2

print(qty1)  # 100
print(qty2)  # 50
print(result)  # 150
```

這種設計提供幾項好處：

- **執行緒安全**：不可變值可以安全地跨執行緒共享，無需同步。
- **可預測性**：值絕不會意外改變，除錯更容易。
- **可雜湊性**：不可變型別可用作字典鍵並放進集合。

## 算術運算

值型別（value type）支援標準算術運算子（`+`、`-`、`*`、`/`、`%`、`//`）與一元運算子（`-`、`+`、`abs`）。回傳型別取決於運算子與運算元型別。

### 同型別二元運算

同一值型別（value type）的加法與減法回傳該型別，保留領域語義（價格加價格仍是價格）：

| 運算                 | 結果      |
| -------------------- | --------- |
| `Quantity + Quantity` | `Quantity` |
| `Quantity - Quantity` | `Quantity` |
| `Price + Price`       | `Price`    |
| `Price - Price`       | `Price`    |
| `Money + Money`       | `Money`    |
| `Money - Money`       | `Money`    |

```python
from nautilus_trader.model import Price

price1 = Price(100.50, precision=2)
price2 = Price(0.25, precision=2)

result = price1 + price2  # Returns Price(100.75, precision=2)
print(type(result))  # <class 'nautilus_trader.model.Price'>
```

兩個同型別值之間的乘法、除法、整除與取模回傳 `Decimal`：

| 運算            | 結果      |
| --------------- | --------- |
| `Price * Price`  | `Decimal` |
| `Price / Price`  | `Decimal` |
| `Price // Price` | `Decimal` |
| `Price % Price`  | `Decimal` |

同樣的模式適用於 `Quantity` 與 `Money`。

> Multiplying a price by a price produces "price squared", not a price. Dividing a quantity by a quantity produces a dimensionless ratio, not a quantity.

這些運算回傳 `Decimal`，因為結果具有不同的維度語義：

- 價格乘以價格產生「價格平方」，不是價格。
- 數量除以數量產生無因次比值，不是數量。

回傳 `Decimal` 讓單位變化顯式化，防止把結果誤讀為帶原單位的值。

### 一元運算

一元運算子在結果對該型別有效時保留值型別（value type）：

| 運算       | `Price`    | `Quantity` | `Money`    |
| ---------- | ---------- | ---------- | ---------- |
| `-x`（負） | `Price`    | `Decimal`  | `Money`    |
| `+x`（正） | `Price`    | `Quantity` | `Money`    |
| `abs(x)`   | `Price`    | `Quantity` | `Money`    |
| `int(x)`   | `int`      | `int`      | `int`      |
| `float(x)` | `float`    | `float`    | `float`    |
| `round(x)` | `Decimal`  | `Decimal`  | `Decimal`  |

`Quantity.__neg__` 回傳 `Decimal` 而非 `Quantity`，因為 `Quantity` 是無號型別，無法表示負值。

```python
from nautilus_trader.model import Currency, Money, Price, Quantity

USD = Currency.from_str("USD")

price = Price(100.50, precision=2)
print(-price)  # -100.50
print(type(-price))  # <class 'nautilus_trader.model.Price'>

money = Money(-50.00, USD)
print(abs(money))  # 50.00 USD
print(type(abs(money)))  # <class 'nautilus_trader.model.Money'>

qty = Quantity(10, precision=0)
print(+qty)  # 10
print(type(+qty))  # <class 'nautilus_trader.model.Quantity'>
```

### 混合型別運算

與其他數字型別運算時，結果型別遵循 Python [數值塔（numeric tower）](https://docs.python.org/3/library/numbers.html)慣例。運算向更通用的型別拓寬。`float` 運算回傳 `float`，而 `int` 與 `Decimal` 運算為保留精度回傳 `Decimal`。

這適用於全部六個二元運算子（`+`、`-`、`*`、`/`、`//`、`%`），且雙向皆可（`value op scalar` 與 `scalar op value`）：

| 左運算元          | 右運算元      | 結果型別   |
| ----------------- | ------------- | ---------- |
| 值型別（value type） | `int`         | `Decimal`  |
| 值型別（value type） | `float`       | `float`    |
| 值型別（value type） | `Decimal`     | `Decimal`  |
| `int`             | 值型別（value type） | `Decimal`  |
| `float`           | 值型別（value type） | `float`    |
| `Decimal`         | 值型別（value type） | `Decimal`  |

```python
from decimal import Decimal

from nautilus_trader.model import Quantity

qty = Quantity(100, precision=0)

# Quantity + int -> Decimal
result1 = qty + 50
print(type(result1))  # <class 'decimal.Decimal'>

# Quantity + float -> float
result2 = qty + 50.5
print(type(result2))  # <class 'float'>

# Quantity + Decimal -> Decimal
result3 = qty + Decimal("50")
print(type(result3))  # <class 'decimal.Decimal'>
```

## 精度處理

每個值型別（value type）都帶有指示小數位數的精度。`Price` 與 `Quantity` 儲存明確的 `precision` 欄位，`Money` 則使用其貨幣的精度。精度在建構時設定且不可變。這些型別沒有「未指定」的精度。

### 定點表示

值型別（value type）內部儲存為縮放到全域固定精度的整數（如高精度模式（precision mode）下的 10^16），而非浮點數。精度追蹤建構時使用的小數位數，控制顯示格式化與序列化；但底層原始值恆使用全域標度。

```python
from nautilus_trader.model import Price

p1 = Price(1.23, precision=2)  # displays as "1.23"
p2 = Price(1.230, precision=3)  # displays as "1.230"

p1 == p2  # True: same underlying value
str(p1)  # "1.23"
str(p2)  # "1.230"
```

> **Precision and identity**: two prices with the same decimal value but different precisions are equal.

**精度與相等性**：小數值相同但精度不同的兩個價格相等。精度控制顯示，而非相等性。`precision` 欄位決定字串格式化與顯示的小數位數；相等比較基於底層數值。

**市場資料序列化**：市場資料型別（如 quote、trade、order book deltas）寫入 Parquet 或 Arrow 時，檔案的詮釋資料（metadata）會儲存其精度，讓讀取端能正確解碼值。單一檔案內所有市場資料值必須共享同一精度。

:::warning
若 venue 變更某金融商品（instrument）的 tick size（連帶其精度），變更前後寫入的資料檔會有不同的精度詮釋資料（metadata），不得整併成單一檔案。
:::

金融商品（instrument）層級精度如何約束有效價格與數量，見 Instruments 指南的[精度](../../../docs/concepts/instruments/index.md#precision)一節。

### 算術精度

對不同精度的值做算術時，結果使用運算元中較大的精度。

```python
from nautilus_trader.model import Price

price1 = Price(100.5, precision=1)  # 1 decimal place
price2 = Price(0.125, precision=3)  # 3 decimal places

result = price1 + price2
print(result)  # 100.625
print(result.precision)  # 3 (max of 1 and 3)
```

## 型別專屬約束

### Quantity

`Quantity` 表示非負值。企圖建立負數量、或從較小數量減去較大數量會拋出錯誤：

```python
from nautilus_trader.model import Quantity

# This raises ValueError: Quantity cannot be negative
qty = Quantity(-100, precision=0)

# This also raises ValueError
qty1 = Quantity(50, precision=0)
qty2 = Quantity(100, precision=0)
result = qty1 - qty2  # Would be -50, which is invalid
```

### Money

`Money` 值帶有貨幣。`Money` 值之間的加減要求**貨幣相符**：

```python
from nautilus_trader.model import Currency, Money

USD = Currency.from_str("USD")
EUR = Currency.from_str("EUR")

usd_amount = Money(100.00, USD)
eur_amount = Money(50.00, EUR)

# This works - same currency
result = usd_amount + Money(25.00, USD)

# This raises ValueError - currency mismatch
result = usd_amount + eur_amount
```

## 常見模式

### 累加值

值型別（value type）不可變，因此以重新賦值累加：

```python
from nautilus_trader.model import Currency, Money

USD = Currency.from_str("USD")

total = Money(0.00, USD)
amounts = [Money(100.00, USD), Money(50.00, USD), Money(25.00, USD)]

for amount in amounts:
    total = total + amount  # Reassign to new Money instance

print(total)  # 175.00 USD
```

### 轉換為其他型別

值型別（value type）提供轉換方法：

```python
from nautilus_trader.model import Price

price = Price(123.456, precision=3)

# Convert to Decimal (preserves precision)
decimal_value = price.as_decimal()

# Convert to float
float_value = price.as_double()

# Convert to string
string_value = str(price)  # "123.456"
```

float 轉換支援至多 16 個小數位的精度。精度為 17 或 18 個小數位時，`float()`、`as_double()` 與帶 `float` 運算元的算術會拋出 `ValueError`，而不是把額外位數捨棄。精度 16（含）以下的轉換仍可能捨入，因為 float 約可容納 16 位有效數字。需要精確值時請使用 `as_decimal()`。

### 從字串建立

從字串表示解析值型別（value type）：

```python
from nautilus_trader.model import Money, Price, Quantity

qty = Quantity.from_str("100.5")
price = Price.from_str("99.95")
money = Money.from_str("1000.00 USD")
```

## 譯註

- 原文範例已改用 v2 頂層 import（`from nautilus_trader.model import Price`；docs/concepts/strategies.md 等多處先例），並以 `Currency.from_str("USD")` 取代 `nautilus_trader.model.currencies` 匯入；程式碼塊依「原樣不譯」原則逐字保留原文。
- 精度＝顯示／序列化語義，而非相等比較語義：兩個顯示字串不同的 `Price` 可以相等（底層原始值相同）；venue 變更 tick size 前後寫出的資料檔精度詮釋資料（metadata）不同，是不可整併的硬邊界——對 golden fixture 對照與資料目錄（data catalog）整併決策直接相關。
- float 轉換的精度上限（16 個小數位；17 或 18 拋 `ValueError`）與 positions 頁[數值精度](../../../docs/concepts/positions.md#numerical-precision)節的邊界同源——該節記載啟用 `defi` feature 時，17 或 18 個小數位的 `Price`／`Quantity` 轉為 `f64` 會 panic；需要精確值一律走 `as_decimal()`。
- 精度模式（precision mode）（128／64 位元）的範圍表在 overview.md「值型別（Value types）」節；官方 Python wheel 恆為 128 位元高精度，本頁「10^16 全域標度」即高精度模式（precision mode）的值。
