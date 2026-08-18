# 基於 Trade 的執行（Trade-Based Execution）

> 原文：[docs/concepts/backtesting/trade-execution.md](../../../../docs/concepts/backtesting/trade-execution.md) · 最後對齊 `77ca77bd8d`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

trade tick 是「流動性曾在該價位成交（fill）」的證據，trade 執行據此讓主動方（aggressor）對側的掛單（resting order）成交（fill）。本頁依序：trade 驅動的撮合與成交（fill）判定（含數量上限）、撮合狀態還原、主動方（aggressor）判讀、order book 與 trade 兩路資料的組合使用、佇列位置（queue position）追蹤（生命週期／book 變動／L1 追蹤／限制）。`queue_position=True` 需搭配 trade 資料（L2/L3 或 L1 quote+trade）才有意義。

## 正文

當 venue 設有 `trade_execution=True` 時，trade tick 預設會觸發撮合。一筆 trade 提供了流動性曾在
其價格成交（fill）的證據，因此它能成交（fill）被動方（passive）的掛單（resting order）。

> A trade provides evidence that liquidity traded at its price, so it can fill resting orders on the
> passive side.

設定 `trade_execution=False`，可將 trade 當作 strategy 資料使用，而不讓它們觸發撮合：

```python
from nautilus_trader.config import BacktestVenueConfig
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
)
```

停用 trade 執行時，trade tick 不會執行委託（order）撮合，也不會執行撮合引擎（matching engine）的
維護工作，例如 GTD 到期、追蹤停損的觸發與金融商品（instrument）到期檢查。稍後的 quote 或可執行
bar 可以執行這些維護。

## Trade 驅動的撮合

引擎暫時將其撮合參考移到 trade 價格：

- `SELL` trade 可撮合掛著的 BUY 委託（order）。
- `BUY` trade 可撮合掛著的 SELL 委託（order）。
- `NO_AGGRESSOR` trade 可影響兩側，因為被動方（passive）未知。

歷史 order book 保持不變。只有撮合核心的暫態 bid、ask 與 last 價格，在該次迭代中移動。

### 成交（fill）判定

當一筆 trade 觸發限價成交（fill）時：

1. 若 book 含有交叉流動性，引擎對那些 book 層級成交（fill）。
1. 若 book 未表達該 trade 價格，引擎可以在委託（order）的限價，產生 trade 驅動的成交（fill）。
1. trade 驅動的成交（fill）以 `min(order.leaves_qty, trade.size)` 為上限。

在 `liquidity_consumption=False` 時，同一份 trade 量可以在一次迭代中支撐多張委託（order）。在
`liquidity_consumption=True` 時，trade 驅動的成交（fill）共享一個消耗計數器，因此其總量不能超過
未消耗的 trade 量。

例如，一筆 100.00 的 `SELL` trade 可以成交（fill）一張 100.05 的 BUY LIMIT。若沒有 book 層級表達該筆
成交（fill），引擎會使用 100.05，而不是給出較好的 trade 價格。

### 撮合狀態還原

迭代之後，引擎從可用的市場基準還原撮合參考：

- 有 L2 或 L3 資料時，深度 book 仍是 bid／ask 狀態的獨立來源。
- 有 L1 quote 基準時，非主動方（non-aggressor）一側由最新的 quote 還原。
- 只有 L1 trade 資料時，沒有 quote 基準可以還原，因此最新的 trade 會持續定義可用的最佳報價層（top of book）
  （top of book）狀態。

在解讀沒有 quote 的 trade 串流時，這個區別很重要。重複出現的 trade 可以移動模擬的 L1 狀態，但有
quote 支撐的 L1 撮合，並不會漸進地丟棄最新 quote 的非主動方（non-aggressor）一側。

## 主動方（aggressor side）

主動方（aggressor）是越過價差的那位參與者：

- `SELL`：賣方敲在買價上（hit the bid）。該 trade 可成交（fill）掛著的 BUY 委託（order）。
- `BUY`：買方吃掉賣價（lifted the ask）。該 trade 可成交（fill）掛著的 SELL 委託（order）。
- `NO_AGGRESSOR`：資料未標識主動方（aggressor）。在功能需要指定某一側時，引擎將兩側都納入考量。

主動方（aggressor）為 `BUY` 的 trade，為被動（passive）的 `SELL` 委託（order）提供證據，而不是
`BUY` 委託（order）。主動方（aggressor）為 `SELL` 的 trade，為被動（passive）的 `BUY` 委託（order）
（order）提供證據，而不是 `SELL` 委託（order）。

> A trade with aggressor side `BUY` provides evidence for passive `SELL` orders, not `BUY` orders.

## 結合 order book 與 trade 資料

Book 更新建立價差與可見深度；trade tick 則在這些更新之間提供成交（fill）證據。這在深度快照（depth
snapshot）被節流（throttling）、而一筆 trade 發生在最新快照未包含的價格時，特別有用。

小心使用這兩路饋送：

- 一筆 trade 必須具有相反的主動方（aggressor）方向，才能成交（fill）掛著的委託（order）。
- Book 更新可以獨立於 trade，讓一張委託（order）交叉成交（fill）。
- 在缺少該 trade 價格層級之處的成交（fill），使用 trade 驅動的數量上限。
- 啟用消耗追蹤時，引擎會先扣除觸發用的 trade 已從 L2 或 L3 book 移走的量，再讓被觸發的委託（order）
  （order）消耗剩餘深度。

## 佇列位置（queue position）追蹤

設定 `queue_position=True` 並搭配 `trade_execution=True`，以追蹤每張 LIMIT 委託（order）前方的
顯示量（displayed size）：

```python
venue = BacktestVenueConfig(
    name="SIM",
    oms_type=OmsType.NETTING,
    account_type=AccountType.MARGIN,
    book_type=BookType.L2_MBP,
    starting_balances=["100_000 USD"],
    trade_execution=True,
    queue_position=True,
)
```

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

對 L3 MBO book：

- 對單一委託（order）的 DELETE，以該委託（order）受追蹤的剩餘量推進佇列。
- 數量減少時，以差值推進佇列。
- 數量增加時，維持較大的委託（order）在前面。
- 價格變動會將該 book 委託（order）移出受追蹤的佇列。

變動一張模擬委託（order）的價格，會重置其在新層級的佇列位置（queue position）。僅變動數量，則保留
已經獲得的進度。

### L1 佇列追蹤

在 `BookType.L1_MBP` 下，trade tick 減少前方的數量，而 quote 提供價格移動與顯示量（displayed
size）的證據：

- 報價穿越委託（order）價位並遠離時，清空佇列。
- 報價朝委託（order）價位移近時，保留佇列。
- 報價回到先前可見的價位時，以新的顯示量（displayed size）作為前方數量的上限。
- 位於 BBO 之後的委託（order）保持等待，直到 quote 抵達其價位、或有 trade 穿過它。

### 限制

- 佇列追蹤只適用於 `LIMIT` 委託（order）。
- 每張模擬委託（order）有各自獨立的佇列估計。
- 初始估計僅限於接受時刻可見的 book 狀態。
- `NO_AGGRESSOR` trade 會同時減少兩側的佇列。這可能比現實更早清空佇列並成交（fill）委託（order）
  （order），因此從 strategy 的執行視角來看是樂觀的。
- 歷史資料無法揭示隱藏委託（order），也無法涵蓋每個 venue 特有的優先序規則。

## 譯註

- 主動方（aggressor）判讀是本頁最易搞反的一點：`SELL` trade（賣方主動敲買價）成交（fill）的是掛著的 BUY 委託（order）；方向不匹配的 trade 只是資料，不觸發對側成交（fill）。
- `NO_AGGRESSOR` 的樂觀偏差：雙側同時減佇列可能使成交（fill）早於現實——依賴佇列位置（queue position）的策略，應先確認資料來源有標識 aggressor。
- `queue_position` 與 `liquidity_consumption` 正交：前者估「排隊優先序」、後者限「可用量」，`prob_fill_on_limit` 則是機率近似——三者是不同層級的成交（fill）假設（見 fill-prices-and-matching 與 fill-models 兩頁）。
