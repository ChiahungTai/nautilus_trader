# 成交（fill）模型（Fill Models）

> 原文：[docs/concepts/backtesting/fill-models.md](../../../../docs/concepts/backtesting/fill-models.md) · 最後對齊 `55c0e82053` · EN blob: `a1b1c21668db05e1ef9134385ac420f06434ea52`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

歷史資料無法顯示模擬委託（order）與其他市場參與者的互動，成交（fill）模型（fill model）就是控制這些假設的機制：限價被觸及時是否成交（`prob_fill_on_limit`）、每次成交（fill）的一 tick 滑價（`prob_slippage`）、以及可選的合成流動性（合成 L2 order book）。本頁依序：依 book 型別而異的行為、十一個內建模型表、配置方式（含自訂 Python 物件協定）、兩個機率參數、合成 order book。

## 正文

歷史資料無法顯示一張模擬委託（order）當時會如何與其他市場參與者互動。成交（fill）模型（fill model）控制
NautilusTrader 對限價委託（order）的成交（fill）資格、一 tick 滑價與可選合成流動性所做的假設。

> A **fill model** controls the assumptions NautilusTrader makes about limit-order eligibility, one-tick
> slippage, and optional synthetic liquidity.

## 依 book 型別而異的行為

有 L2 或 L3 資料時，錄製的 book 提供價位層級與量。撮合引擎（matching engine）走過這些層級，而
`prob_fill_on_limit` 可以用來建模「一張被觸及的限價單是否成交（fill）」。`prob_slippage` 不適用，
因為 book 本身已決定了價格影響。

在 L1 book（包括由 quote、trade 或 bar 更新的 book）下：

- `prob_fill_on_limit` 控制限價單在其價格被觸及時，是否成交（fill）。
- `prob_slippage` 對每次成交（fill）都會評估，無論委託（order）型別或流動性方向（liquidity
  side）。
- 滑價抽籤成功，會使成交（fill）朝對委託（order）不利的方向移動一 tick。
- 模型可提供一個合成 L2 book，代表最佳 bid 與 ask 之外的流動性。

例如 `prob_slippage=0.5` 時，每筆 BUY 成交（fill）有 50% 機率高一 tick。當某次執行必須重現該模型的
隨機抽籤時，請設定 `random_seed`。

若 venue 未指定成交（fill）模型（fill model），它會使用 `DefaultFillModel`，且：

- `prob_fill_on_limit=1.0`：被觸及的限價單具有成交（fill）資格。
- `prob_slippage=0.0`：L1 的成交（fill）不加機率性的一 tick 滑價。

這些預設值不會停用撮合引擎（matching engine）針對符合資格市價型委託（order）的另一條殘餘成交
（residual fill）規則。

:::warning
歷史 order book 資料在成交（fill）之後保持不可變。在 `liquidity_consumption=False` 下，同一份顯示
量可以在一次迭代中支撐多張模擬委託（order）。設 `liquidity_consumption=True`，以逐層追蹤已消耗的
量，直到新鮮資料到來。見
[order book 不可變性](../../../../docs/concepts/backtesting/fill-prices-and-matching.md#order-book-immutability)。
:::

## 可用模型

| 模型 | 流動性行為 |
| ------ | ------ |
| `DefaultFillModel` | 使用撮合引擎（matching engine）的錄製 book。 |
| `BestPriceFillModel` | 在最佳 bid 與 ask 提供無限量。 |
| `OneTickSlippageFillModel` | 在最佳價差一 tick 之處提供無限量。 |
| `ProbabilisticFillModel` | 選擇最佳價，或差一 tick 的價格。 |
| `TwoTierFillModel` | 在最佳價放 10 個單位，其餘差一 tick。 |
| `ThreeTierFillModel` | 跨三個層級放 50、30、20 個單位。 |
| `LimitOrderPartialFillModel` | 在最佳價放 5 個單位，其餘差一 tick。 |
| `SizeAwareFillModel` | 在委託（order）量為 10 單位處改變 book 形狀。 |
| `CompetitionAwareFillModel` | 在最佳價暴露 1,000 單位中可配置的比例。 |
| `VolumeSensitiveFillModel` | 將其內部成交量的 25% 放在最佳價。 |
| `MarketHoursFillModel` | 使用正常、或寬一 tick 的合成價差。 |

`BestPriceFillModel` 對價格落在價差上或價差內的限價單，也會以該委託（order）自身的價格成交
（fill）。

**金融商品（instrument）規模**：層級大小是以金融商品（instrument）數量單位表示的模型常數。使用分層模型之前，請先確認它們適合
該金融商品（instrument）的規模。

合成 book 會略過任何位於金融商品（instrument）`min_price` 與 `max_price` 之外的價位層級；當金融商品
（instrument）不允許零或負價格時，也會略過這類價格。

`CompetitionAwareFillModel` 接受 `[0.0, 1.0]` 範圍內的 `liquidity_factor` 值，預設為 `0.3`，並會
將計算出的量鉗制（clamp）到至少一個金融商品（instrument）數量單位。

**Python 狀態**：繫結（binding）未暴露 `VolumeSensitiveFillModel` 與 `MarketHoursFillModel` 的狀態
setter。從 Python 端，這兩個模型會分別保持初始值：1,000 個近期成交量單位，以及正常流動性模式。

## 配置

將內建模型物件直接傳給 `BacktestVenueConfig`：

```python
from decimal import Decimal

from nautilus_trader.config import BacktestVenueConfig
from nautilus_trader.execution import DefaultFillModel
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
    fill_model=DefaultFillModel(
        prob_fill_on_limit=0.2,
        prob_slippage=0.5,
        random_seed=42,
    ),
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
```

合成 book 模型使用相同的建構參數：

```python
from decimal import Decimal

from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.execution import ThreeTierFillModel

venue = BacktestVenueConfig(
    name="SIM",
    oms_type=OmsType.NETTING,
    account_type=AccountType.CASH,
    book_type=BookType.L1_MBP,
    starting_balances=["100_000 USD"],
    fill_model=ThreeTierFillModel(
        prob_fill_on_limit=1.0,
        prob_slippage=0.0,
        random_seed=42,
    ),
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
```

高階的 venue 配置接受內建的成交（fill）模型（fill model）。它不會從 import-path 的配置物件載入 fill
model。

### 自訂成交（fill）模型（fill model）

低階的 `BacktestEngine.add_venue()` 方法也接受自訂 Python 物件。該物件必須實作：

- `is_limit_filled() -> bool`
- `is_slipped() -> bool`

也可以實作：

- `fill_limit_inside_spread() -> bool`
- `get_orderbook_for_fill_simulation(instrument, order, best_bid, best_ask) -> OrderBook | None`

繼承 `nautilus_trader.execution.FillModel`，可為這些方法提供預設實作。此自訂物件協定僅適用於**低階
引擎**。

流動性 hook 在歷史 bid 或 ask 缺失時會收到 `None`；自訂模型必須處理這些可為 `None` 的價格。回傳值
決定成交（fill）行為：

- `None`：使用標準成交（fill）邏輯。
- 一個 `OrderBook`：將成交（fill）限制在該 book 的合格流動性上——即使因此沒有任何可用成交（fill）亦然。自訂 book 造成的部分成交（fill），剩餘量不會再以歷史流動性或 L1 殘餘成交（residual fill）規則補足。

## 機率參數

### `prob_fill_on_limit`（預設 `1.0`）

此值控制限價單在市場觸及（但未交叉）其價格時，是否成交（fill）：

- `0.0`：觸及時永不成交（fill）。
- `0.5`：平均有一半的合格觸及會成交（fill）。
- `1.0`：觸及即成交（fill）。

交叉限價是另一項獨立的撮合條件。若要明確追蹤佇列量，見
[佇列位置（queue position）追蹤](../../../../docs/concepts/backtesting/trade-execution.md#queue-position-tracking)。

### `prob_slippage`（預設 `0.0`）

對 L1 book，此值控制每次成交（fill）上的一 tick 不利移動：

- `0.0`：永不加模型滑價。
- `0.5`：平均有一半的成交（fill）會加一 tick。
- `1.0`：每筆成交（fill）都加一 tick。

此抽籤同時適用於 maker 與 taker 的成交（fill）。它不適用於 L2 或 L3 book。滑價若會越過金融商品
（instrument）的 `min_price` 或 `max_price`，會保留原始成交（fill）價格；若會觸及金融商品（instrument）
不允許的零或負價格，同樣保留原始價格。

## 合成 order book

在判定成交（fill）之前，撮合引擎（matching engine）會向模型請求一個可選的合成 order book。若模型
回傳 book，引擎就對其層級成交（fill）；若回傳 `None`，引擎使用錄製的 book。

:::warning[合成 book 消耗]
逐層的 `liquidity_consumption` 追蹤，不適用於合成的模型 book。自訂模型必須在其回傳的 book 中，
自行表達任何需要的消耗行為。
:::

## 譯註

- 預設 `DefaultFillModel(1.0, 0.0)`＝「觸及即成交（fill）、無機率滑價」——注意它與撮合引擎（matching engine）自身的殘餘成交（residual fill）規則（市價型殘量差一 tick）互不影響，是兩套獨立機制（見 fill-prices-and-matching 頁）。
- 分層模型的層級量是模型常數（以金融商品（instrument）數量單位計）：對規模差異大的商品直接套用會失真（例如整股 vs. 加密幣），使用前先核對規模。
- 自訂成交（fill）模型（fill model）的 Python 物件協定只在低階 `add_venue()` 有效；高階 `BacktestVenueConfig` 只收內建模型——與自訂保證金模型的限制相同（見 accounts-and-margin 頁）。
- EN 本頁以 "remainder-fill rule" 稱呼 L1 殘量規則（見自訂模型小節），他處（含 fill-prices-and-matching 頁）多作 "residual"；譯文統一採 glossary 的「殘餘成交（residual fill）規則」。
- 滑價保價條件：本頁 EN 僅列兩條（`min_price`/`max_price`、零或負價格），未提價格保護邊界；fill-prices-and-matching 頁殘餘規則列三條。兩處條文按各自原文翻譯，未互補增刪。
