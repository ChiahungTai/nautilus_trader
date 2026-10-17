# 進階委託（Advanced Orders）

> 原文：[docs/concepts/orders/advanced.md](../../../../docs/concepts/orders/advanced.md) · 最後對齊 `a878206761`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁涵蓋委託（order）的進階語義：委託（order）清單（order list）的分組規則（單一 venue 限制與混合金融商品（instrument）的五項注意事項）、OTO／OCO／OUO 三種連動類型在回測中的觸發與釋放行為、連動委託（contingency order）的建構路徑與驗證規則，以及以 `OrderFactory.bracket` 一次建立「進場＋停利（take-profit）＋停損（stop-loss）」的 bracket 委託（bracket order）。核心提醒：清單與連動 metadata 只描述意圖，實際行為由處理清單的元件（回測撮合引擎（matching engine）、order emulator、live adapter／venue 或 strategy 程式碼）決定，跨整合使用前須逐一驗證。

## 正文

委託（order）清單（order list）將相關委託（order）分組，連動（contingency）metadata 則描述成交（fill）、
取消或更新應如何影響連結的委託（order）。

> The component that handles the list determines the behavior: the backtest matching engine, local
> order emulator, live adapter and venue, or strategy code.

行為由處理清單的元件決定：回測撮合引擎（matching engine）、本地 order emulator、live adapter 與
venue（交易場所），或 strategy 程式碼。

:::warning
`OrderList` 或 `ContingencyType` 不保證每個 live adapter 或 venue 都實作了該關係。依賴原生連動行為之前，
請先查閱目標整合。
:::

## 委託（order）清單（order list）

委託（order）清單（order list）以單一 `order_list_id` 將連動委託（contingency order）或較大批次的
委託（order）分組。清單中的委託（order）不一定有連動關係；任何關係都由各委託（order）自身的 metadata 定義。

production 建構子要求清單中的每筆委託（order）使用同一個 venue。這些委託（order）可以瞄準該 venue 上的
不同金融商品（instrument），例如配對交易、日曆價差或多腿策略。清單的代表 `instrument_id` 取自第一筆
委託（order）；需要實際金融商品（instrument）的消費端必須逐一解析每筆委託（order）。

混合金融商品（instrument）清單的注意事項：

- 價格精度、數量精度與 GTD 到期等交易前檢查，使用每筆委託（order）自身的金融商品（instrument）。
- 針對可用餘額、名目金額（notional）邊界、部位（position）縮減曝險（exposure）與市場資料的累計風控檢查，
  使用清單的代表金融商品（instrument）。對混合清單而言，這會產生單一金融商品（instrument）的邊界，
  而非逐金融商品（instrument）的精度。
- 像 `cache.order_lists(instrument_id=...)` 這類快取查詢，是以代表 `instrument_id` 篩選；包含其他
  金融商品（instrument）的清單，不會命中針對那些金融商品（instrument）的查詢。
- 有提供 `position_id` 時，執行引擎（execution engine）會拒絕（denied）混合金融商品（instrument）清單
  （部位（position）屬於單一金融商品（instrument），無論 OMS 為何）。
- adapter 的 `submit_order_list` 實作各異。有些會逐腿迭代委託（order），對 venue API 解析每筆委託（order）
  自身的 `instrument_id`；有些仍以清單的代表 `instrument_id` 建構批次請求，因而會錯誤路由非第一筆的
  委託（order）。請把混合金融商品（instrument）清單視為 adapter 專屬行為；依賴它之前，先驗證目標 adapter
  的行為。回測與 strategy 自行管理的路由，則避免依賴 adapter 的混合金融商品（instrument）批次行為。

## 連動類型

- **OTO（One-Triggers-Other，一個觸發其他）**：父委託（parent order）在滿足配置的成交（fill）條件後，
  釋放一或多個子委託（child order）。
- **OCO（One-Cancels-Other，一個取消其他）**：某張連結委託（linked order）成交（fill）時，請求取消
  其餘委託（order）。
- **OUO（One-Updates-Other，一個更新其他）**：某張連結委託（linked order）成交（fill）時，請求對其餘
  委託（order）做數量更新。

:::info
這些類型對應 FIX
[`ContingencyType <1385>`](https://www.onixs.biz/fix-dictionary/5.0.sp2/tagnum_1385.html)。
:::

### One-Triggers-Other（OTO）

OTO 關係有兩個部分：

1. 父委託（parent order）進入其執行路徑。
1. 一或多個子委託（child order）參照父委託（parent order），等待配置的釋放條件。

子委託（child order）在哪裡等待由處理器（handler）決定。回測引擎可以在本地持有它們，而 live adapter
可能改送原生 venue 指令、提交全部腿、駁回整張清單，或要求 strategy 自行管理該關係。

#### 觸發模型

| 觸發模型          | 回測釋放條件                                                 |
| ----------------- | ------------------------------------------------------------ |
| **部分（Partial）** | 父委託（parent order）首次部分成交（fill）後，釋放子委託（child order）。 |
| **全部（Full）**    | 父委託（parent order）的累計成交（fill）達到其數量後，釋放子委託（child order）。 |

:::info
`BacktestVenueConfig` 的預設模式是 `OtoTriggerMode.PARTIAL`。將 `oto_trigger_mode` 設為
`OtoTriggerMode.FULL` 可等待完全成交（fill）。此設定只控制釋放時機，不保證
子委託（child order）數量按比例（pro rata）分配。父委託（parent order）部分成交（fill）時，
請驗證子委託（child order）的數量。
:::

#### 在 strategy 程式碼中強制全量成交（fill）觸發

若執行環境無法提供所需的全量成交（full fill）行為：

1. 提交不帶連動子委託（child order）的父委託（parent order）。
1. 處理父委託（parent order）的 `OrderFilled` 事件。
1. 確認父委託（parent order）已達 `FILLED` 狀態。
1. 提交停損（stop-loss）、停利（take-profit）或其他子委託（child order）。

:::warning
全量釋放會讓部分成交（fill）的部位（position）在父委託（parent order）完成之前，處於沒有連動出場保護的
狀態。部分釋放能縮短這段延遲，但目前回測模式不保證子委託（child order）數量會跟著每次部分成交（fill）
調整。把子委託（child order）當成完整保護之前，請先檢查數量與 adapter 行為。
:::

### One-Cancels-Other（OCO）

在回測本地撮合中，某張 OCO 委託（order）的全部或部分成交（fill），會對其未成交（open）的
兄弟委託（sibling order）發出盡力而為（best-effort）的取消請求。本地 order manager 只在仍有
兄弟委託（sibling order）處於本地活躍（active local）時套用此行為。釋放之後，取消行為由 adapter
或 venue 決定。取消完成前，另一張兄弟委託（sibling order）仍可能成交（fill）。

### One-Updates-Other（OUO）

在回測本地撮合中，某張 OUO 委託（order）的成交（fill）會以該委託（order）的剩餘數量，作為每張
未成交（open）兄弟委託（sibling order）的目標。目標為零、或兄弟委託（sibling order）的已成交（fill）
數量已達目標時，引擎會取消該兄弟委託（sibling order）；否則會在需要時更新
兄弟委託（sibling order）。此行為適合彼此等量的同儕，不會保留起始數量不等時的比例。
live 行為則依 adapter 與 venue 的支援而定。

## 建構連動委託（contingency order）

使用 `OrderFactory.bracket` 建構 bracket 委託（bracket order）的連動（contingency）metadata。在 Rust 中，
`self.order().create_list(...)` 會為既有的一組委託（order）指派全新的 `order_list_id`。Python 程式碼
則是把普通 list 傳給 `self.submit_order_list(...)`，必要時它會建立 `OrderList`。

> These grouping paths do not create parent or linked-order relationships.

這些分組路徑不會建立父子或連結委託（linked order）關係。目前的模型只強制了其餘一致性的一部分：

- 連動委託（contingency order）必須至少有一個 `linked_order_id`。
- 子委託（child order）透過 `parent_order_id` 識別其父委託（parent order）。
- Rust 的 `create_list` 要求非空清單，且清單內的委託（order）使用同一個 venue。
- strategy 提交清單時，`OrderList.validate` 會檢查客戶端委託（order）ID（client order ID）非空且唯一。
- `OrderList.validate` 不驗證共用的 `order_list_id` 值、父委託（parent order）參照或其他跨欄位關係。

修改、取消與駁回（rejection）行為取決於管理連動關係的元件。不要假設父委託（parent order）的更新或
取消在每個 live 整合中都會串聯生效。

:::warning
> Handle `OrderDenied` and `OrderRejected` events for every leg.

對每一腿都要處理 `OrderDenied` 與 `OrderRejected` 事件。adapter 或 venue 的失敗可能各自獨立地影響
不同腿，讓部位（position）失去預期的保護。
:::

## Bracket 委託（bracket order）

bracket 委託（bracket order）將進場委託（entry order）與停利（take-profit）及停損（stop-loss）
子委託（child order）結合。預設上，`OrderFactory.bracket` 建立 `MARKET` 進場、`LIMIT`
停利（take-profit）與 `STOP_MARKET` 停損（stop-loss）。它把進場委託（entry order）標記為 `OTO`
連動（contingency）、把兩張出場委託（exit order）都標記為 `reduce_only`，並以 `OUO` 連動把兩張
出場連結起來。預設的 `LIMIT` 停利（take-profit）同時是 `post_only`。

factory 負責建立委託（order）及其關係 metadata。執行環境則決定子委託（child order）是在本地等待、
使用原生 venue 指令、與父委託（parent order）一同進入 venue，還是需要 strategy 手動處理。

以 [`OrderFactory`](https://nautilustrader.io/docs/python-api-latest/common.html#nautilus_trader.common.OrderFactory)
建立 bracket 委託（bracket order），它也支援不同的進場／出場型別、觸發設定與執行指令。

以下範例為一張買進（BUY）10 口 ETHUSDT-PERP 合約的 *Market*（市價）進場建立 bracket：停利（take-profit）
*Limit*（限價）設在 3,300 USDT，停損（stop-loss）*Stop-Market* 於 2,800 USDT 觸發。進場預設為 `MARKET`、
停利（take-profit）為 `LIMIT`、停損（stop-loss）為 `STOP_MARKET`；停利與停損腿是 `reduce_only`，
並以 `OUO` 連動連結：

```rust tab="Rust"
use nautilus_model::{
    enums::OrderSide,
    identifiers::InstrumentId,
    types::{Price, Quantity},
};

// `bracket()` returns a `bon` builder; finalize with `.call()`.
// The result is a `Vec<OrderAny>` ordered as [entry, stop-loss, take-profit].
let orders = self
    .order()
    .bracket()
    .instrument_id(InstrumentId::from("ETHUSDT-PERP.BINANCE"))
    .order_side(OrderSide::Buy)
    .quantity(Quantity::from(10))
    .tp_price(Price::from("3300.00"))         // take-profit LIMIT (default)
    .sl_trigger_price(Price::from("2800.00")) // stop-loss STOP_MARKET (default)
    .call();
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import OrderSide
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity

orders = self.order_factory.bracket(
    instrument_id=InstrumentId.from_str("ETHUSDT-PERP.BINANCE"),
    order_side=OrderSide.BUY,
    quantity=Quantity.from_int(10),
    tp_price=Price.from_str("3300.00"),  # <-- take-profit LIMIT (default)
    sl_trigger_price=Price.from_str("2800.00"),  # <-- stop-loss STOP_MARKET (default)
)
```

:::warning
某些 venue 會為 bracket 的各腿預留保證金。請查閱 venue 的保證金規則，並處理進場成交（fill）後
子委託（child order）被駁回（rejected）的情況。
:::

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md) — 委託（order）概念、執行指令與 order factory。
- [Emulated orders](../../../../docs/concepts/orders/emulated.md) — 在沒有原生支援的 venue 上模擬委託（order）型別。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）執行與成交（fill）處理。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的
  `https://nautilustrader.io/docs/...` URL，連結目標相同（同 execution.md 慣例）。
- 「父委託（parent order）／子委託（child order）／兄弟委託（sibling order）／連結委託（linked order）」
  「進場委託（entry order）」為本頁連動與 bracket 語境的用語，未登錄 glossary（建議見翻譯報告）；與
  執行演算法（execution algorithm）語境的「主委託（primary order）／衍生委託（spawned order）」刻意區分
  （同 execution.md 譯註先例——兩組用語指不同關係，不可混用）。
- OTO／OCO／OUO 標題保留英文縮寫全稱（同 execution.md 保留「Own order books」標題的先例），中文釋義
  見「連動類型」清單。
- 本頁 Python 範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
