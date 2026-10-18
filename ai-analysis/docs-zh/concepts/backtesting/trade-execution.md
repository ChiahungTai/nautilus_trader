# 基於 Trade 的執行（Trade-Based Execution）

> 原文：[docs/concepts/backtesting/trade-execution.md](../../../../docs/concepts/backtesting/trade-execution.md) · 最後對齊 `55c0e82053` · EN blob: `567c25b4c06207caf052d2592e0122d9f2b0225d`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

trade tick 是「流動性曾在該價位成交（fill）」的證據，trade 執行據此讓主動方（aggressor）對側的掛單（resting order）成交（fill）。本頁依序：停用 trade 執行時的行為、trade 驅動的撮合與成交（fill）判定（含 L1 trade 預算（trade budget）與數量上限）、撮合狀態還原、主動方（aggressor）判讀、order book 與 trade 兩路資料的組合使用、佇列位置（queue position）追蹤（sandbox 配置／生命週期／book 變動（含快照重定基準（rebase））／L1 追蹤／限制）。`queue_position=True` 需搭配 trade 資料（L2/L3 或 L1 quote+trade）才有意義。

## 正文

當 venue 設有 `trade_execution=True` 時，trade tick 預設會觸發撮合。一筆 trade 提供了流動性曾在
其價格成交（fill）的證據，因此它能成交（fill）被動方（passive）的掛單（resting order）。

> A trade provides evidence that liquidity traded at its price, so it can fill resting orders on the
> passive side.

設定 `trade_execution=False`，可將 trade 當作 strategy 資料使用，而不把它們視為普通掛單（resting
order）的執行流動性：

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
    trade_execution=False,
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
```

停用 trade 執行時，行為取決於 venue 的 book 類型：

- L1 資料下，被接受的 trade tick 會更新 L1 book，但跳過撮合與維護。稍後的 quote tick 或可執行
  bar 會驅動這些工作。
- L2 或 L3 資料下，被接受的 trade tick 會推進 `LastPrice`，並對所有觸發類型執行追蹤停損維護。
  它們可以觸發 `LastPrice` 停損單（stop order），這類停損單（stop order）對既有 book 流動性成交
  （fill）。該 tick 不會撮合掛著的限價委託（limit order），也不會觸發使用其他觸發類型的停損單
  （stop order）。它也會執行已啟用的 GTD 到期與金融商品（instrument）到期檢查。

## Trade 驅動的撮合

引擎暫時將其撮合參考移到 trade 價格：

- `SELL` trade 可撮合掛著的 BUY 委託（order）。
- `BUY` trade 可撮合掛著的 SELL 委託（order）。
- `NO_AGGRESSOR` trade 可影響兩側，因為被動方（passive）未知。

L1 trade 會把模擬的最佳報價層（top of book）兩側層級，更新為該 trade 的價格與數量。L2 與 L3 的
深度 book 保持不變。只有撮合核心的暫態 bid、ask 與 last 價格，在該次迭代中移動。

### 成交（fill）判定

當一筆 trade 觸發限價成交（fill）時：

- L1 資料下，即使模擬 book 含有該 trade 價格，引擎仍使用該 trade 的量。掛著的 maker 委託
  （order）以其限價成交（fill）。taker 委託（order）在 trade 價格滿足其限價時，以 trade 價格成交
  （fill）；若 trade 價格不滿足其限價，則保留限價後備。
- L2 或 L3 資料下，引擎對交叉的 book 層級成交（fill）。若 book 未表達該 trade 價格，引擎可以在
  委託（order）的限價，產生 trade 驅動的成交（fill）。
- trade 驅動的成交（fill）以 `min(order.leaves_qty, trade.size)` 為上限。

trade 量的消耗取決於 `liquidity_consumption`：

- `False` 時，同一份 trade 量可以在一次迭代中支撐多張委託（order）。
- `True` 時，trade 驅動的成交（fill）共享一個消耗計數器，因此其總量不能超過未消耗的 trade 量。

**L1 trade 預算（trade budget）**：啟用消耗時，每筆 trade 各有一份新預算，包括價格與數量相同的
連續 trade。該預算適用於兩側的限價成交（fill），並跨撮合輪與結算輪持續有效，直到新的市場資料
取代它。一旦耗盡，L1 的成交（fill）不會退回使用 book 流動性。

例如，在 L2 或 L3 資料下，一筆 100.00 的 `SELL` trade 可以成交（fill）一張 100.05 的 BUY LIMIT。
若沒有 book 層級表達該筆成交（fill），引擎會使用 100.05，而不是給出較好的 trade 價格。

### 撮合狀態還原

迭代之後，引擎從可用的市場基準還原撮合參考：

- 有 L2 或 L3 資料時，深度 book 仍是 bid／ask 狀態的獨立來源。
- 有 L1 quote 基準時，非主動方（non-aggressor）一側由最新的 quote 還原。
- 只有 L1 trade 資料時，沒有 quote 基準可以還原，因此最新的 trade 會持續定義可用的最佳報價層
  （top of book）狀態。

在解讀沒有 quote 的 trade 串流時，這個區別很重要。重複出現的 trade 可以移動模擬的 L1 狀態，但有
quote 支撐的 L1 撮合，並不會漸進地丟棄最新 quote 的非主動方（non-aggressor）一側。

## 主動方（aggressor side）

**主動方（aggressor）**是越過價差的那位參與者：

- `SELL`：賣方敲在買價上（hit the bid）。該 trade 可成交（fill）掛著的 BUY 委託（order）。
- `BUY`：買方吃掉賣價（lifted the ask）。該 trade 可成交（fill）掛著的 SELL 委託（order）。
- `NO_AGGRESSOR`：資料未標識主動方（aggressor）。在功能需要指定某一側時，引擎將兩側都納入考量。

已知的主動方（aggressor side），不為同側的被動（passive）委託（order）提供證據。

## 結合 order book 與 trade 資料

Book 更新建立價差與可見深度；trade tick 則在這些更新之間提供成交（fill）證據。這在深度快照（depth
snapshot）被節流（throttling）、而一筆 trade 發生在最新快照未包含的價格時，特別有用。

小心使用這兩路饋送：

- 一筆 trade 必須具有相反的主動方（aggressor）方向，才能成交（fill）掛著的委託（order）。
- Book 更新可以獨立於 trade，讓一張委託（order）交叉成交（fill）。
- 在缺少該 trade 價格層級之處的成交（fill），使用 trade 驅動的數量上限。
- 啟用消耗追蹤時，引擎會先扣除觸發用的 trade 已從 L2 或 L3 book 移走的量，再讓被觸發的委託（order）
  消耗剩餘深度。

## 佇列位置（queue position）追蹤

設定 `queue_position=True` 並搭配 `trade_execution=True`，以追蹤每張 LIMIT 委託（order）前方的
顯示量（displayed size）：

```python
from decimal import Decimal

from nautilus_trader.execution import MakerTakerFeeModel

venue = BacktestVenueConfig(
    name="SIM",
    oms_type=OmsType.NETTING,
    account_type=AccountType.MARGIN,
    book_type=BookType.L2_MBP,
    starting_balances=["100_000 USD"],
    trade_execution=True,
    queue_position=True,
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
```

### Sandbox 配置

sandbox paper trading 使用相同的撮合引擎（matching engine）旗標。將它們傳給
`SandboxExecutionClientConfig`（預設保持關閉，與目前 sandbox 行為一致）：

```python
from decimal import Decimal

from nautilus_trader.adapters.sandbox import SandboxExecutionClientConfig
from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.model import BookType
from nautilus_trader.model import Money
from nautilus_trader.model import Venue

config = SandboxExecutionClientConfig(
    venue=Venue("BINANCE"),
    starting_balances=[Money.from_str("10_000 USDT")],
    book_type=BookType.L2_MBP,
    trade_execution=True,
    queue_position=True,
    liquidity_consumption=True,
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0.001"),
        taker_rate=Decimal("0.001"),
    ),
)
```

sandbox 的 `venue` 必須與資料客戶端之金融商品（instrument）的 venue 一致，且 strategy 必須訂閱
trade（使用深度時也要訂閱 L2/L3 delta）。

### 佇列生命週期

1. 收到接受時，一張 LIMIT 委託（order）對其價位上同側的顯示量（displayed size）做快照。
1. 該價位上正確一側的 trade，會減少前方的數量。
1. 前方數量歸零時，委託（order）變為可成交（fill）。
1. 只有超過已清空佇列的 trade 量，才能在該 tick 上用於成交（fill）。

例如：

1. 100.00 的買價含有 100 個單位。
1. 一張 50 單位的 BUY LIMIT 加入，前方有 100 個單位。
1. 一筆 80 單位的 `SELL` trade 將前方佇列減為 20。
1. 一筆 30 單位的 `SELL` trade 清空佇列，留下 10 個單位可用於成交（fill）。
1. 下一筆正確一側的 trade，可成交（fill）委託（order）剩餘的數量。

### Book 變動

對 L2 book 與聚合式的 L3 更新：

- DELETE 會清掉該價位層級及其佇列。
- UPDATE 會以該層級新的顯示量（displayed size），作為前方數量的上限。
- 一份完成的 book 快照，會以每個受追蹤佇列位置（queue position）所在價位的新可見量，對其重定基準
  （rebase）。前方數量以快照的量為上限。新加入的流動性，不會把既有的模擬委託（order）往更後面移。
  快照批次可能以 `F_SNAPSHOT` 清除開始，並以較後的 `F_LAST` delta 結束。
- `BookDepth` 替換會在完整深度替換後，套用同一條重定基準（rebase）規則。

對 L3 MBO book：

- 對單一委託（order）的 DELETE，以該委託（order）受追蹤的剩餘量推進佇列。
- 數量減少時，以差值推進佇列。
- 數量增加時，維持較大的委託（order）在前面。
- 價格變動會將該 book 委託（order）移出受追蹤的佇列。
- 一份完成的 book 快照，只會在前方保留仍存續的受追蹤委託（order）ID，各以其先前的數量為上限。

變動一張模擬委託（order）的價格，會重置其在新層級的佇列位置（queue position）。僅變動數量，則保留
已經獲得的進度。

### L1 佇列追蹤

在 `BookType.L1_MBP` 下，trade tick 減少前方的數量，而 quote 提供價格移動與顯示量（displayed
size）的證據：

- 報價穿越委託（order）價位並遠離時，清空佇列。
- 報價朝委託（order）價位移近時，保留佇列。
- 報價回到先前可見的價位時，以新的顯示量（displayed size）作為前方數量的上限。
- 報價位於委託（order）價位時，以同側顯示量（displayed size）作為前方數量的上限。
- 顯示量（displayed size）增加時，保留佇列進度。
- 位於 BBO 之後的委託（order）保持等待，直到 quote 抵達其價位、或有 trade 穿過它。

### 限制

- 佇列追蹤只適用於 `LIMIT` 委託（order）。
- 每張模擬委託（order）有各自獨立的佇列估計。
- 初始估計僅限於接受時刻可見的 book 狀態。
- 歷史資料無法揭示隱藏委託（order），也無法涵蓋所有 venue 特有的優先序規則。

:::warning[未知的主動方（aggressor side）]
`NO_AGGRESSOR` trade 會同時減少兩側的佇列。這可能比現實更早清空佇列並成交（fill）委託（order），
因此從 strategy 的執行視角來看是樂觀的。
:::

## 譯註

- 主動方（aggressor）判讀是本頁最易搞反的一點：`SELL` trade（賣方主動敲買價）成交（fill）的是掛著的 BUY 委託（order）；方向不匹配的 trade 不觸發對側成交（fill）。
- `NO_AGGRESSOR` 的樂觀偏差：雙側同時減佇列可能使成交（fill）早於現實——依賴佇列位置（queue position）的策略，應先確認資料來源有標識 aggressor（EN 已將此限制移入 warning 提示區塊（admonition））。
- 停用 trade 執行的行為隨 book 類型分裂：L1 跳過撮合與維護、稍後由 quote 或 bar 驅動；L2/L3 仍推進 `LastPrice`、觸發 `LastPrice` 停損單（stop order）並執行 GTD 與金融商品（instrument）到期檢查——把 `trade_execution=False` 理解成「trade 完全不參與撮合」在 L2/L3 是錯的。
- `queue_position` 與 `liquidity_consumption` 正交：前者估「排隊優先序」、後者限「可用量」（L1 語境即 L1 trade 預算（trade budget）——每筆 trade 一份新預算、耗盡後不退回 book 流動性），`prob_fill_on_limit` 則是機率近似——三者是不同層級的成交（fill）假設（見 fill-prices-and-matching 與 fill-models 兩頁）。
