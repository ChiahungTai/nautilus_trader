# 合成商品（Synthetics）

> 原文：[docs/concepts/synthetics.md](../../../docs/concepts/synthetics.md) · 最後對齊 `a369dfd5b2`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是合成商品的公式語言與生命週期總覽：合成金融商品（instrument）是在本地定義、價格由成分金融商品（instrument）價格代入數值運算式推導的金融商品（instrument），掛在固定 venue 代號（symbol）`SYNTH` 下。內容主軸是公式語言（語法、運算子優先順序、內建函式、型別規則與編譯期限制）與實務流程（建立、更新公式、以合成價格觸發 emulated 委託（order）），末段附量測數據（求值 12-28 ns、編譯 675 ns-1.4 us）與每個邊界的錯誤處理。與 [SyntheticInstrument](../../../docs/concepts/instruments/synthetic_instrument.md)（欄位結構）互補；合成商品不可直接交易。

## 正文

合成金融商品（instrument）是在本地定義、價格由其他金融商品（instrument）推導而來的金融商品（instrument）。它們可以結合單一或多個 venue（交易場所）的成分，並以標準 Nautilus 金融商品（instrument）的形式暴露結果，帶有合成的 venue 代號（symbol）`SYNTH`。

合成金融商品（instrument）適合用於：

- 讓 `DataActor` 與 `Strategy` 元件訂閱 quote 或 trade feed。
- 從推導價格觸發 emulated 委託（order）。
- 從合成 quote 或 trade 構建 bar。

合成金融商品（instrument）不能直接交易。它們只存在於平台本地，作為分析工具。未來 Nautilus 可能支援根據合成金融商品（instrument）的行為，交易其成分金融商品（instrument）。

> Synthetic instruments cannot be traded directly. They exist locally within the platform and serve
> as analytical tools.

## 公式語言

每個合成金融商品（instrument）都定義一條推導公式。Nautilus 以內建的數值運算式引擎（expression engine）求值這條公式，並把最終數值結果轉換為合成的 `Price`。

### 支援的語法

公式可以直接引用成分 `InstrumentId`，包括含 `/` 與 `-` 的 ID。

| 構造 | 範例 | 說明 |
| ------------------- | ---------------------------------------------- | --------------------------------------------------------------------- |
| 成分引用 | `BTCUSDT.BINANCE` | 使用原始 `InstrumentId` 文字。 |
| 成分引用 | `AUD/USD.SIM` | 含 `/` 的 ID 有效。 |
| 成分引用 | `ETH-USDT-SWAP.OKX` | 含 `-` 的 ID 有效。 |
| 數值字面值 | `1`、`0.5`、`1.2e-3` | 以 `f64` 語義求值。 |
| 布林字面值 | `true`、`false` | 用於條件與邏輯運算式。 |
| 括號 | `(a + b) / 2` | 用括號覆蓋優先順序。 |
| 一元運算子 | `-x`、`!flag` | 一元 `-` 對數值取負；一元 `!` 對布林取反。 |
| 二元運算子 | `+ - * / % ^`、`== !=`、`< <= > >=`、`&& \|\|` | 算術運算子作用於數值；邏輯運算子作用於布林。 |
| 區域賦值 | `spread = a - b; spread / 2` | 語句由左至右執行；公式必須以一個值結尾。 |
| 註解 | `// line`、`/* block */` | 註解會被忽略。 |

:::note
新公式應使用原始 `InstrumentId`。為了向後相容，把成分 ID 中 `-` 換成 `_` 的公式仍被接受。
:::

### 運算子優先順序

運算式引擎按以下順序求值運算子，從最高優先順序到最低：

| 層級 | 運算子 | 說明 |
| ------- | -------------------- | ------------------------------------------------------------ |
| 最高 | `^` | 指數運算。右結合。 |
| | 一元 `-`、一元 `!` | `-2 ^ 2` 求值為 `-(2 ^ 2)`。 |
| | `*`、`/`、`%` | 乘法、除法與模除。 |
| | `+`、`-` | 加法與減法。 |
| | `<`、`<=`、`>`、`>=` | 數值比較。 |
| | `==`、`!=` | 相等與不相等。兩側型別必須相同。 |
| 最低 | `&&`、`\|\|` | 布林運算子。 |

賦值不是運算式運算子。用 `;` 分隔語句，並讓最後一條語句成為你要合成商品產生的值。

### 內建函式

| 函式 | 簽名 | 說明 |
| -------- | -------------------------------------- | --------------------------------------------------------------------------------------- |
| `abs` | `abs(x)` | 絕對值。 |
| `ceil` | `ceil(x)` | 上取整。 |
| `floor` | `floor(x)` | 下取整。 |
| `round` | `round(x)` | 以 Rust `f64` 規則四捨五入到最近整數。 |
| `min` | `min(x1, x2, ...)` | 接受一個或多個數值引數。 |
| `max` | `max(x1, x2, ...)` | 接受一個或多個數值引數。 |
| `if` | `if(condition, when_true, when_false)` | 條件必須是布林；兩個分支型別須一致；只求值選中的分支。 |

### 型別規則

- 成分輸入是數值。
- 算術運算子要求數值運算元並回傳數值結果。
- `<`、`<=`、`>`、`>=` 要求是數值運算元並回傳布林結果。
- `==` 與 `!=` 接受任何相符的型別（兩側皆數值或皆布林）並回傳布林結果。
- `&&`、`||` 與一元 `!` 要求布林運算元。
- `&&` 與 `||` 短路：只有需要時才求值右側。
- 區域變數必須先賦值再使用。
- 區域變數名稱必須以字母或 `_` 開頭，其後使用字母、數字或 `_`。
- 公式的最終結果必須是數值。以賦值結尾或產生布林結果的公式，對合成金融商品（instrument）而言無效。

### 限制

運算式引擎強制以下編譯期限制。超過限制的公式會在建構時產生明確的錯誤。

| 限制 | 值 | 說明 |
| --------------- | ----- | ----------------------------------------------------------------------------------------------- |
| 堆疊深度 | 32 | 求值堆疊上中間值數量的上限。 |
| 區域變數 | 16 | 相異區域變數名稱數量的上限。 |
| 巢狀深度 | 128 | 語法巢狀與運算式樹深度的上限；頂層運算式計為一層。 |

8 個成分的加權和會用到峰值堆疊深度 3 與零個區域變數。N 個成分的加權和會建構深度 N + 1 的樹，因此巢狀深度限制把加權和上限壓在 127 個成分。

### 範例

```python
# Simple spread
formula = "BTCUSDT.BINANCE - ETHUSDT.BINANCE"

# Average of two FX pairs
formula = "(AUD/USD.SIM + NZD/USD.SIM) / 2"

# Reuse an intermediate value
formula = "spread = BTCUSDT.BINANCE - ETHUSDT.BINANCE; spread / 2"

# Conditional output
formula = "if(BTCUSDT.BINANCE > ETHUSDT.BINANCE, BTCUSDT.BINANCE, ETHUSDT.BINANCE)"
```

## 建立合成金融商品（instrument）

定義新的合成金融商品（instrument）之前，先確認所有成分金融商品（instrument）都已存在於快取。

以下範例以 actor 或 strategy 建立一個合成金融商品（instrument）。這個合成商品代表 Binance 上 Bitcoin 與 Ethereum 現貨價格的簡單價差，並假設 `BTCUSDT.BINANCE` 與 `ETHUSDT.BINANCE` 已存在於快取。

```python
from nautilus_trader.model.instruments import SyntheticInstrument

btcusdt_binance_id = InstrumentId.from_str("BTCUSDT.BINANCE")
ethusdt_binance_id = InstrumentId.from_str("ETHUSDT.BINANCE")

synthetic = SyntheticInstrument(
    symbol=Symbol("BTC-ETH:BINANCE"),
    price_precision=8,
    components=[
        btcusdt_binance_id,
        ethusdt_binance_id,
    ],
    formula=f"{btcusdt_binance_id} - {ethusdt_binance_id}",
    ts_event=self.clock.timestamp_ns(),
    ts_init=self.clock.timestamp_ns(),
)

self._synthetic_id = synthetic.id
self.add_synthetic(synthetic)
self.subscribe_quotes(self._synthetic_id)
```

:::note
上例的合成 `instrument_id` 是 `{symbol}.SYNTH`，也就是 `BTC-ETH:BINANCE.SYNTH`。
:::

## 更新公式

你可以隨時更新合成公式。

```python
synthetic = self.cache.synthetic(self._synthetic_id)

new_formula = "(BTCUSDT.BINANCE + ETHUSDT.BINANCE) / 2"
synthetic.change_formula(new_formula)

self.update_synthetic(synthetic)
```

## 觸發金融商品（instrument）ID

你可以從合成價格觸發 emulated 委託（order）。以下範例中，一旦合成價格到達觸發條件，合成金融商品（instrument）就會釋出（release）一筆 emulated 委託（order）。

```python
order = self.strategy.order_factory.limit(
    instrument_id=ETHUSDT_BINANCE.id,
    order_side=OrderSide.BUY,
    quantity=Quantity.from_str("1.5"),
    price=Price.from_str("30000.00000000"),
    emulation_trigger=TriggerType.DEFAULT,
    trigger_instrument_id=self._synthetic_id,
)

self.strategy.submit_order(order)
```

## 效能

公式在建構時編譯一次，之後在每個傳入的成分價格 tick 上求值。運算式引擎採用「編譯一次、求值多次」的架構與零配置（zero-allocation）的 f64 堆疊，因此求值對 tick 處理路徑增加的開銷可以忽略。

> Formulas compile once at construction time and evaluate on every incoming component
> price tick.

量測環境：Apple M4 Pro、rustc 1.94.1、release profile（opt-level 3）。

### 求值（hot path）

| 公式模式 | 時間 |
| --------------------------------------- | ----- |
| `(A + B) / 2.0` | 12 ns |
| `A * 0.4 + B * 0.3 + C * 0.2 + D * 0.1` | 18 ns |
| `if(A > B, A - B, B - A)` | 12 ns |
| `spread = A - B; mid = ...; mid + ...` | 19 ns |
| `max(min(A, B * 20), abs(A - B))` | 15 ns |

### 求值縮放（加權和）

| 成分數 | 時間 |
| ---------- | ----- |
| 2 | 14 ns |
| 4 | 18 ns |
| 8 | 28 ns |

### 編譯（cold path）

| 公式模式 | 時間 |
| ---------------- | ------ |
| 簡單平均 | 675 ns |
| 4 輸入加權 | 1.4 us |
| 條件式 | 1.0 us |
| 含區域變數 | 1.3 us |
| 連字號 ID | 755 ns |

## 錯誤處理

Nautilus 在每個邊界驗證合成金融商品（instrument）。公式編譯會拒絕未知的 symbol、型別錯誤與容量溢位；求值則會在錯誤的輸入數量與非有限價格（NaN、Infinity）到達公式之前予以拒絕。

> Nautilus validates synthetic instruments at every boundary.

輸入要求與例外見 [`SyntheticInstrument` API 參考](https://nautilustrader.io/docs/python-api-latest/model/instruments.html#nautilus_trader.model.instruments.synthetic.SyntheticInstrument)。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/model/instruments.html#...SyntheticInstrument`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。
- 「運算式」採 zh-TW 慣用譯法（同 developer_guide/rust.md 先例）；instruments/synthetic_instrument.md 曾用「數值表達式」一次，屬同義用法不一致，建議後續統一為「運算式」。
- 「零配置（zero-allocation）」的「配置」是 zh-TW 記憶體配置語義（allocation），與 config 的「配置」（C 類）同形——靠語境與括注區分，glossary 可考慮登錄。
- 本頁引入、glossary 尚未登錄的暫譯：數值運算式引擎（numeric expression engine）、模除（modulo）、冷路徑（cold path，對稱熱路徑（hot path）條目）——建議列入 glossary（見翻譯報告）。
- 「建立合成金融商品（instrument）」範例的 `from nautilus_trader.model.instruments import SyntheticInstrument` 為原文即有的深層子模組路徑，依「程式碼塊原樣不譯」規則保留；非譯文引入的 v1 殘留。

## 相關指南

- [Instruments](../../../docs/concepts/instruments/)：金融商品（instrument）定義與 venue 專屬的金融商品（instrument）型別。
- [Data](../../../docs/concepts/data/)：引用金融商品（instrument）的市場資料型別。
- [Orders](../../../docs/concepts/orders/)：委託（order）可以使用合成金融商品（instrument）ID 作為 emulation 觸發。
