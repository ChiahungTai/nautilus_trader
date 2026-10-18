# 進階委託（Advanced Orders）

> 原文：[docs/concepts/orders/advanced.md](../../../../docs/concepts/orders/advanced.md) · 最後對齊 `55c0e82053`
> EN blob: `1a6fbc942d1b145041380ed25a830159b4dd8cf7`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁涵蓋委託（order）的進階語義：委託（order）清單（order list）的分組規則（單一 venue 限制與混合金融商品（instrument）的五項注意事項）、OTO／OCO／OUO 三種連動類型在回測與 strategy 管理下的觸發、定量與取消行為（含 `support_contingent_orders` 與 reduce-only 強制下的回測數量調整與零容量取消）、連動委託（contingency order）的建構路徑與驗證規則，以及以 `OrderFactory.bracket` 一次建立「進場＋停利（take-profit）＋停損（stop-loss）」的 bracket 委託（bracket order）。核心提醒：清單與連動 metadata 只描述意圖，實際行為由處理清單的元件（回測撮合引擎（matching engine）、order emulator、live adapter／venue 或 strategy 程式碼）決定，跨整合使用前須逐一驗證。

## 正文

委託（order）清單（order list）將相關委託（order）分組，連動（contingency）metadata 則描述成交（fill）、
取消或更新應如何影響連結的委託（order）。

> The component that handles the list determines the behavior: the backtest matching engine, local
> order emulator, live adapter and venue, or strategy code.

行為由處理清單的元件決定：回測撮合引擎（matching engine）、本地 order emulator、live adapter 與
venue（交易場所），或 strategy 程式碼。

:::warning
`OrderList` 或 `ContingencyType` 不保證所有 live adapter 或 venue 都實作了該關係。依賴原生連動行為之前，
請先查閱目標整合。
:::

## 委託（order）清單（order list）

委託（order）清單（order list）以單一 `order_list_id` 將連動委託（contingency order）或較大批次的
委託（order）分組。清單中的委託（order）不一定有連動關係。任何關係都由各委託（order）自身的
metadata 定義。

production 建構子要求清單中的每筆委託（order）使用同一個 venue。這些委託（order）可以瞄準該 venue 上的
不同金融商品（instrument），例如配對交易、日曆價差或多腿策略。

清單的代表 `instrument_id` 取自第一筆委託（order）。需要實際金融商品（instrument）的消費端必須逐一解析
每筆委託（order）。

**混合金融商品（instrument）注意事項**：

- **交易前檢查**：價格精度、數量精度與 GTD 到期，使用每筆委託（order）自身的金融商品（instrument）。
- **累計風控檢查**：可用餘額、名目金額（notional）邊界、部位（position）縮減曝險（exposure）與市場資料，
  使用清單的代表金融商品（instrument）。對混合清單而言，這會產生單一金融商品（instrument）的邊界，
  而非逐金融商品（instrument）的精度。
- **快取查詢**：像 `cache.order_lists(instrument_id=...)` 這類查詢，是以代表 `instrument_id` 篩選；
  包含其他金融商品（instrument）的清單，不會命中針對那些金融商品（instrument）的查詢。
- **部位（position）ID**：有提供 `position_id` 時，執行引擎（execution engine）會拒絕（denied）混合
  金融商品（instrument）清單（部位（position）屬於單一金融商品（instrument），無論 OMS 為何）。
- **adapter 批次**：adapter 的 `submit_order_list` 實作各異。有些會逐腿迭代委託（order），對 venue API
  解析每筆委託（order）自身的 `instrument_id`；有些仍以清單的代表 `instrument_id` 建構批次請求，因而會
  錯誤路由非第一筆的委託（order）。請把混合金融商品（instrument）清單視為 adapter 專屬行為；依賴它之前，
  先驗證目標 adapter 的行為。回測與 strategy 自行管理的路由，則避免依賴 adapter 的混合
  金融商品（instrument）批次行為。

## 連動類型

- **OTO（One-Triggers-Other，一個觸發其他）**：父委託（parent order）在滿足配置的成交（fill）條件後，
  釋出（release）一或多個子委託（child order）。
- **OCO（One-Cancels-Other，一個取消其他）**：某張連結委託（linked order）成交（fill）時，請求取消
  其餘委託（order）。
- **OUO（One-Updates-Other，一個更新其他）**：某張連結委託（linked order）成交（fill）時，請求對其餘
  委託（order）做數量更新。

:::info
這些類型對應 FIX
[`ContingencyType <1385>`](https://www.onixs.biz/fix-dictionary/5.0.sp2/tagnum_1385.html)。
:::

### Strategy 管理的連動關係

啟用 `StrategyConfig.manage_contingent_orders`，可為非本地活躍（active local）的委託（order）管理仍有效
（open）的 OTO、OCO 與 OUO 關係。strategy 會把由此產生的取消與數量更新命令，先透過正常執行路徑送出，
之後才呼叫特定與彙總的使用者委託（order）事件處理器（handler）。

`OrderEmulator` 永遠擁有本地活躍（active local）委託（order）。因此，啟用 strategy 管理並不會讓
strategy 與 emulator 同時管理同一筆委託（order）。

此選項管理的是已存在且未成交（open）的非本地活躍（active local）委託（order）。它不會新增原生
venue 支援，也不會提交非本地活躍（active local）的 OTO 子委託（child order）。

### One-Triggers-Other（OTO）

**OTO 序列**：OTO 關係有兩個部分。

1. 父委託（parent order）進入其執行路徑。
1. 一或多個子委託（child order）參照父委託（parent order），等待配置的釋出（release）條件。

子委託（child order）在哪裡等待由處理器（handler）決定。回測引擎可以在本地持有它們。live adapter
可能改送原生 venue 指令、提交全部腿、駁回整張清單，或要求 strategy 自行管理該關係。

#### 子委託（child order）數量計算

在父委託（parent order）首次成交（fill）之前，strategy 管理會把父委託（parent order）的數量更新，
傳播給未成交（open）、非本地活躍（active local）的 OTO 子委託（child order）。

開始成交（fill）之後，每個父委託（parent order）事件都會以父委託（parent order）的累計已成交數量，
作為子委託（child order）目標的起點。若為執行衍生群組（execution spawn），此數量包含群組內每筆
委託（order）的成交（fill）。

**與部位（position）連動的定量**：父委託（parent order）連結到部位（position）時，管理器會接著依序
調整目標：

1. 對帶有 reduce-only 子委託（child order）的非價差父委託（parent order），將總目標約束在
   子委託（child order）的已成交數量，加上目前[經手續費調整](../../../../docs/concepts/positions.md#base-currency-commissions)
   的部位（position）數量之內。這讓子委託（child order）的剩餘數量不超出開倉部位（position）。
1. 將總目標無條件捨去至子金融商品（instrument）數量最小變動單位（size increment）的整數倍。
1. 有配置時，捨去後低於子金融商品（instrument）最小數量的目標視為零。

**未覆蓋的殘餘**：此計算不會捨入部位（position）或帳戶狀態。剩餘的部位（position）若小於子
金融商品（instrument）的數量最小變動單位（size increment）與選配的最小數量，會保持開倉，沒有
reduce-only 子委託（child order）覆蓋。

價差父委託（parent order）因為執行引擎（execution engine）不會為其建立部位（position），會跳過
部位（position）約束。非 reduce-only 的子委託（child order）也跳過該約束。兩者仍套用子
金融商品（instrument）的數量規則。

#### 數量計算所需狀態

**數量計算前提**：當成交（fill）事件、快取中的父委託（parent order），或已成交的執行衍生群組
（execution spawn）兄弟委託（sibling order）識別出某個部位（position）時，數量計算需要以下狀態：

- 父委託（parent order）與子委託（child order）的金融商品（instrument）都在快取中。
- 子金融商品（instrument）具有正的數量最小變動單位（size increment）。
- 對帶有 reduce-only 子委託（child order）的非價差父委託（parent order），其連結的部位（position）
  須在快取中。
- 兩者皆存在時，成交（fill）事件的部位（position）ID 與快取中的部位（position）ID 必須一致。

成交（fill）事件上的部位（position）ID 若與快取中的歸屬衝突，會中止該父委託（parent order）事件的
處理。其他數量計算狀態缺失時，受影響的子委託（child order）保持不變，處理繼續進行其餘連結的
子委託（child order）。

#### 子委託（child order）生命週期

**目標套用**：父委託（parent order）事件會依子委託（child order）與父委託（parent order）的狀態，
套用驗證過的目標。

| 條件                                                 | 動作                                       |
| ---------------------------------------------------- | ------------------------------------------ |
| 受管理的子委託（child order）帶有不同的正目標        | 更新其總數量。                              |
| 目標為零，且父委託（parent order）或執行衍生群組（execution spawn）仍在運作 | 保持子委託（child order）不變，等待可執行的數量。 |
| 目標為零，且父委託（parent order）或執行衍生群組（execution spawn）關閉 | 取消該子委託（child order）。 |
| 子委託（child order）的成交（fill）達到或超過正目標  | 取消任何剩餘數量。                          |
| 本地活躍（active local）子委託（child order）達到可執行的正目標 | 本地活躍（active local）emulator 提交它一次。 |

子委託（child order）的成交（fill）或更新不會立即重算目標；下一個父委託（parent order）事件會刷新它。

#### 觸發模型

| 觸發模型          | 回測釋出（release）條件                                                 |
| ----------------- | ------------------------------------------------------------ |
| **部分（Partial）** | 父委託（parent order）首次部分成交（fill）後，釋出（release）子委託（child order）。 |
| **全部（Full）**    | 父委託（parent order）的累計成交（fill）達到其數量後，釋出（release）子委託（child order）。 |

:::info
`BacktestVenueConfig` 的預設模式是 `OtoTriggerMode.PARTIAL`。將 `oto_trigger_mode` 設為
`OtoTriggerMode.FULL` 可等待完全成交（fill）。此設定只控制釋出（release）時機，不保證子委託（child order）
數量按比例（pro rata）分配。父委託（parent order）部分成交（fill）時，請驗證子委託（child order）
的數量。
:::

啟用 `support_contingent_orders` 時，回測 venue 會把每個子委託（child order）的數量定為足以覆蓋父
委託（parent order）的全部數量。父委託（parent order）被修改或關閉時，每個子委託（child order）的
剩餘數量覆蓋父委託（parent order）還能持有的部分；子委託（child order）之間已成交的數量不計入。

**父委託（parent order）容量**：

- 運作中，以它的數量計。
- 一旦取消、到期，或被減量至已成交數量，以它的已成交數量計。

**子委託（child order）生命週期**：在同樣啟用的設定下，修改只有在提高父委託（parent order）數量時
才會放大子委託（child order），關閉父委託（parent order）則只會縮小它們。

- 已釋出（release）的子委託（child order）持續為父委託（parent order）的已成交數量運作。沒有剩餘可覆蓋的
  子委託（child order）會被取消。
- 把父委託（parent order）減量至其已成交數量會使它完結。因此 `OtoTriggerMode.FULL` 會以該數量
  釋出（release）持有的子委託（child order）。釋出（release）時即成交（fill）的子委託（child order），
  只會留給其他子委託（child order）它未成交的部分。
- 取消或讓父委託（parent order）到期，會取消持有的子委託（child order）；因此在 `OtoTriggerMode.FULL`
  下以這類方式關閉的部分成交（fill）父委託（parent order），其成交（fill）不會留下子委託（child order）。

**數量單位**：venue 以父委託（parent order）的單位比較數量。

- 在數量以基準（base）計的父委託（parent order）之下，仍持有報價數量（quote quantity）的
  子委託（child order）會換算為基準數量（base quantity）再比較。換算依序使用它的價格，缺漏時使用它的
  觸發價；兩者皆無時，賣方使用父委託（parent order） book 的最佳買價，買方使用最佳賣價。一旦
  venue 調整過它的數量，以及上述父委託（parent order）關閉時，它就持有該基準數量（base quantity），
  因此之後的換算不會讓它超過父委託（parent order）的成交（fill）。沒有這類價格時，它不會被調整數量。
- 仍持有報價數量（quote quantity）的父委託（parent order）——例如成交（fill）時才換算的
  停損單（stop order）——只調整同樣持有報價數量（quote quantity）的子委託（child order）。
- 反向金融商品（instrument）沒有報價換算，其數量按原樣比較。
- 掛在其他金融商品（instrument）上的子委託（child order），以一比一覆蓋父委託（parent order）的
  數量。一旦它自身金融商品（instrument）的撮合引擎（matching engine）撮合它，它仍需覆蓋的數量會
  無條件捨去至該金融商品（instrument）的數量精度；此時報價數量（quote quantity）以該
  金融商品（instrument）換算，且只能使用它自身的價格或觸發價。

reduce-only 子委託（child order）在這些事件之間也會追蹤部位（position），見
[回測 reduce-only 數量調整](#回測-reduce-only-數量調整)。

reduce-only 的 OTO 子委託（child order）會在父委託（parent order）成交（fill）釋出（release）時
調整數量，並在其後每次父委託（parent order）成交（fill）時再次調整。等待快取送達的成交（fill）計入
可用部位（position）數量。當 [OHLC 價格模擬](../../../../docs/concepts/backtesting/bar-execution.md#ohlc-price-simulation)
的較後步驟觸及其匹配價時，被釋出（release）的出場委託（exit order）可以在同一根 bar 內成交（fill）。

#### 在 strategy 程式碼中強制全量成交（fill）觸發

**全量後備做法**：若執行環境無法提供所需的全量成交（full fill）行為，依以下步驟：

1. 提交不帶連動子委託（child order）的父委託（parent order）。
1. 處理父委託（parent order）的 `OrderFilled` 事件。
1. 確認父委託（parent order）已達 `FILLED` 狀態。
1. 提交停損（stop-loss）、停利（take-profit）或其他子委託（child order）。

:::warning
全量釋出（release）會讓部分成交（fill）的部位（position）在父委託（parent order）完成之前，處於沒有連動出場保護的
狀態。部分釋出（release）能縮短這段延遲。在回測中，啟用強制時，reduce-only 子委託（child order）會追蹤
可用部位（position）數量，並受父委託（parent order）上限約束；其他子委託（child order）不會自動跟隨
每次部分成交（fill）調整。把子委託（child order）當成完整保護之前，請先檢查數量與 adapter 行為。
:::

### One-Cancels-Other（OCO）

**取消歸屬**：OCO 的取消行為取決於處理該關係的元件。

- **回測本地撮合**：某張 OCO 委託（order）的全部或部分成交（fill），會對其未成交（open）的
  兄弟委託（sibling order）發出盡力而為（best-effort）的取消請求。
- **本地 order manager**：只在仍有兄弟委託（sibling order）處於本地活躍（active local）時套用此行為。
- **啟用 strategy 管理**：strategy 會對未成交（open）、非本地活躍（active local）的兄弟委託（sibling
  order）請求取消；未啟用時，取消行為由 adapter 或 venue 決定。

取消完成前，另一張兄弟委託（sibling order）仍可能成交（fill）。

### One-Updates-Other（OUO）

#### 兄弟委託（sibling order）成交（fill）後的更新

**兄弟目標**：在回測本地撮合中，某張 OUO 委託（order）的成交（fill）會以該委託（order）的剩餘數量，
作為每張未成交（open）兄弟委託（sibling order）的目標。

- 目標為零、或兄弟委託（sibling order）的已成交數量已達目標時，取消該兄弟委託（sibling order）。
- 否則，在需要時更新兄弟委託（sibling order）的數量。

此行為適合彼此等量的同儕，不會保留起始數量不等時的比例。啟用 strategy 管理時，strategy 會對未成交
（open）、非本地活躍（active local）的兄弟委託（sibling order）套用同樣的更新或取消行為；未啟用時，
live 行為依 adapter 與 venue 的支援而定。

#### 回測 reduce-only 數量調整

啟用 reduce-only 強制時，成交（fill）可以將掛單（resting order）狀態的 reduce-only 委託（order）調整為
可用部位（position）數量，並受父委託（parent order）上限約束。

**符合條件的兄弟委託（sibling order）**：同時啟用連動委託（contingency order）支援時，被調整的
OUO 委託（order）會把它的剩餘數量傳播給同時滿足以下兩個條件的兄弟委託（sibling order）：

- 未成交（open）且非本地活躍（active local）。
- 被動掛單（passive resting）掛在同一金融商品（instrument） book 上。

**兄弟委託（sibling order）的數量**：兄弟委託（sibling order）不必是 `reduce_only`。每張
兄弟委託（sibling order）的數量更新遵循以下規則：

- 把兄弟委託（sibling order）先前的成交（fill）加到傳播來的剩餘數量，得到它的總數量。
- 有快取的父委託（parent order）時，套用其已成交數量的上限。
- 絕不讓總數量低於兄弟委託（sibling order）先前的成交（fill）。

已在成交（fill）中的委託（order）保有其活躍成交（fill）迴路的數量規則；此傳播本身不觸發撮合。

調整後的數量以基準（base）計。仍持有報價數量（quote quantity）的委託（order）（例如尚未觸發的
停損單（stop order）），其調整後的數量取為基準數量（base quantity），因此觸發時不會再次換算。反向
金融商品（instrument）沒有報價換算，委託（order）保有其數量單位。

#### 回測零容量取消

**零容量**：同時啟用 reduce-only 強制與連動委託（contingency order）支援時，適用以下規則：

- reduce-only 委託（order）沒有剩餘容量時，取消它與符合條件的兄弟委託（sibling order），且不調整
  兄弟委託（sibling order）的數量。這也涵蓋接受事件仍在等待送達的兄弟委託（sibling order）。
- 兄弟委託（sibling order）只是耗盡自身父委託（parent order）配額時，先把它調整為其已成交數量，
  再取消它。

## 建構連動委託（contingency order）

使用 `OrderFactory.bracket` 建構 bracket 委託（bracket order）的連動（contingency）metadata。

**分組既有委託（order）**：

- **Rust**：`self.order().create_list(...)` 會為該群組指派全新的 `order_list_id`。
- **Python**：把普通 list 傳給 `self.submit_order_list(...)`，必要時它會建立 `OrderList`。

**驗證限制**：這些分組路徑不會建立父子或連結委託（linked order）關係。模型只強制了其餘一致性的
一部分：

- 連動委託（contingency order）必須至少有一個 `linked_order_id`。
- 子委託（child order）透過 `parent_order_id` 識別其父委託（parent order）。
- Rust 的 `create_list` 要求非空清單，且清單內的委託（order）使用同一個 venue。
- strategy 提交清單時，`OrderList.validate` 會檢查客戶端委託（order）ID（client order ID）非空且唯一。
- `OrderList.validate` 不驗證共用的 `order_list_id` 值、父委託（parent order）參照或其他跨欄位關係。

修改、取消與駁回（rejection）行為取決於管理連動關係的元件。不要假設父委託（parent order）的更新或
取消在所有 live 整合中都會串聯生效。

:::warning
> Handle `OrderDenied` and `OrderRejected` events for each leg.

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

**範例**：為一張買進（BUY）10 口 ETHUSDT-PERP 合約的 *Market*（市價）進場建立 bracket：
停利（take-profit）*Limit*（限價）設在 3,300 USDT，停損（stop-loss）*Stop-Market* 於 2,800 USDT 觸發。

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
  「進場委託（entry order）／出場委託（exit order）」已登錄 glossary B 表（逐次括注）；與
  執行演算法（execution algorithm）語境的「主委託（primary order）／衍生委託（spawned order）」
  刻意區分（同 execution.md 譯註先例——兩組用語指不同關係，不可混用）。
  「執行衍生群組（execution spawn）」指以 `exec_spawn_id` 綁聚的主委託（primary order）與其
  衍生委託（spawned order）群組，為本頁引入的描述性譯名（glossary 待辦見 receipt）。
- OTO／OCO／OUO 標題保留英文縮寫全稱（同 execution.md 保留「Own order books」標題的先例），中文釋義
  見「連動類型」清單。
- 原文同頁錨點 `[Backtest reduce-only resizing](#backtest-reduce-only-resizing)` 改指譯文自身的中文
  標題錨點（live.md 先例）；跨頁錨點（positions.md 的 base-currency-commissions、bar-execution.md 的
  ohlc-price-simulation）依 strategies.md 先例指 EN 原文路徑＋EN 錨點。
- OTO 語境的 "release" 一律譯作「釋出（release）」：對齊 glossary B 表 release 條目的權威形，並與
  accounting.md 同機制（`oto_full_trigger` 全量觸發）的既有譯法一致；資源釋放語境仍譯「釋放」，
  本頁無該語境。
- 本頁 Python 範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
