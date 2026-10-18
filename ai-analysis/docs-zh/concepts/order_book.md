# Order Book

> 原文：[docs/concepts/order_book.md](../../../docs/concepts/order_book.md) · 最後對齊 `55c0e82053`
> EN blob: `edbbd75312777a1b6e432e4dc43bdec280ea622f`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NT v2 order book 體系的總覽：Rust 實作的 `OrderBook`（`L3_MBO`／`L2_MBP`／`L1_MBP` 三種 book 型別）與 `OwnOrderBook`（自身委託（order）追蹤），加上訂閱（含 managed book 與共享訂閱規則）、完整性檢查（含亂序 delta 套用與序號高水位（high-water）語義）、分析方法、美化列印與過濾檢視（filtered view）。own order book 一節是本頁重點——造市（market making）與報價策略用過濾檢視（filtered view）扣除自身掛單（resting order），估計每個價格檔位的淨可用流動性，並支援狀態／時間過濾與二元市場（Polymarket YES/NO）的平價轉換（parity transform）合併。與 [order book delta](../../../docs/concepts/data/order_book_delta.md)（資料型別面）互補，本頁偏重 book 結構與分析 API。

## 正文

NautilusTrader 以 Rust 實作其 order book。`OrderBook` 為單一金融商品（instrument）維護公開市場深度；`OwnOrderBook` 另行追蹤你自己的委託（order），讓過濾檢視（filtered view）能把它們從公開流動性中扣除。

> `OwnOrderBook` tracks your own orders separately so filtered views can subtract them
> from public liquidity.

:::note
本指南的 book 操作使用 Rust model API；訂閱與處理器（handler）範例使用 Python 的 strategy 與 actor API。Python 將 book 型別暴露為 `nautilus_trader.model.OrderBook` 與 `nautilus_trader.model.OwnOrderBook`；Python 介面見 [model API 參考](https://nautilustrader.io/docs/python-api-latest/model/book.html)。
:::

## Book 型別

回測（backtesting）與即時交易（live trading）都是按金融商品（instrument）各維護一份 `OrderBook` 實例：

- `L3_MBO`：Level 3 market-by-order（MBO）資料。追蹤每個價格檔位上的每筆委託（order），以 order ID 為鍵。在 book 的同一側，一個 order ID 恰好對應一個價格檔位。同一 ID 在不同價格重複出現時，該委託（order）會移到新檔位。MBP 式輸入使用由價格推導的 ID。零值 order ID 同樣表示缺少身分，唯一的例外是最佳報價層（top of book）輸入：它以委託（order）方向作為 ID。
- `L2_MBP`：Level 2 market-by-price（MBP）資料。按價格檔位聚合委託（order）（每個價格一個條目）。
- `L1_MBP`：Level 1 market-by-price（MBP）最佳報價層（top of book）資料，又稱最佳買賣報價（best bid and offer，BBO）。只捕捉最佳價格。

:::note
quote、trade 與 bar 資料（`QuoteTick`、`TradeTick` 與 `Bar`）也可以驅動 `L1_MBP` book。
:::

## 訂閱 book 資料

Strategy 與 actor 透過以下方法訂閱 order book 更新。訂閱與處理器（handler）屬於 Python 的 strategy/actor 層：

```python
from nautilus_trader.model import BookType
from nautilus_trader.model import OrderBook
from nautilus_trader.model import OrderBookDeltas
from nautilus_trader.model import OrderBookDepth


# Incremental book deltas
self.subscribe_book_deltas(instrument_id, BookType.L2_MBP)

# Depth snapshots (adapter default; venue limits apply)
self.subscribe_book_depth(instrument_id, BookType.L2_MBP, managed=False)

# Full book snapshots at a timed interval
self.subscribe_book_at_interval(instrument_id, BookType.L2_MBP, interval_ms=1000)
```

每種訂閱類型會把資料遞送給對應的處理器（handler）：

```python
def on_book_deltas(self, deltas: OrderBookDeltas) -> None: ...


def on_book_depth(self, depth: OrderBookDepth) -> None: ...


def on_book(self, order_book: OrderBook) -> None: ...
```

### Managed book 與共享訂閱

資料引擎（data engine）為每個金融商品（instrument）維護一份快取的 `OrderBook`。managed 訂閱會選定自己的更新來源：`OrderBookDeltas` 或 `OrderBookDepth`。delta 訂閱與間隔（interval）訂閱可以共用一份由 delta 管理的 book。對同一個金融商品（instrument），managed 深度訂閱不能與 managed delta 或間隔訂閱並存，引擎會拒絕該衝突請求。

要在 managed delta 或間隔 book 之外同時收到深度回呼（callback），請在深度訂閱上設 `managed=False`（如上所示）；這些回呼（callback）不會更新快取的 book。只有深度訂閱時，則用 `managed=True` 從深度快照（depth snapshot）維護快取的 book。

共用同一來源的消費端必須在 client、book 型別、深度與訂閱參數上一致。`depth=None` 選擇 adapter 預設值；它不是萬用字元，不會匹配明確指定的深度。當來源的所有消費端都未受管理時，不同 client 可以使用不同配置。退訂一個消費端時，只要仍有其他消費端需要，來源會繼續保留。

間隔遞送（interval delivery）訂閱 delta，並以計時器定期發布快取的 book。`OrderBookDepth` 事件不會更新那份由 delta 管理的 book，回測期間也是如此。

- **只有深度的重放**：使用 `subscribe_book_depth` 與 `on_book_depth`。
- **間隔遞送**：供給 `OrderBookDeltas`；必要時先將深度快照（depth snapshot）轉換為帶快照旗標的 delta 再重放。

feed 中斷或恢復期間，間隔計時器可以繼續發布最後一次快取的 book。

## 存取 book

`OrderBook` 暴露最佳報價層（top of book）存取器：

```rust
let best_bid: Option<Price> = book.best_bid_price();
let best_ask: Option<Price> = book.best_ask_price();
let spread: Option<f64> = book.spread();
let midpoint: Option<f64> = book.midpoint();
```

## 分析方法

`OrderBook` 支援市場深度分析與執行模擬：

```rust
// Average fill price for a given quantity
let avg_fill_px = book.get_avg_px_for_quantity(quantity, OrderSide::Buy);

// Average price, filled quantity, and worst price for a target exposure
let (avg_px, filled_qty, worst_px) =
    book.get_avg_px_qty_for_exposure(target_exposure, OrderSide::Buy);

// Cumulative quantity available at or better than a price
let qty = book.get_quantity_for_price(price, OrderSide::Buy);

// Quantity at a specific price level only
let qty = book.get_quantity_at_level(price, OrderSide::Buy, 2);

// Simulate fills against the book
let fills: Vec<(Price, Quantity)> = book.simulate_fills(&order);

// All crossed levels regardless of order quantity
let levels = book.get_all_crossed_levels(OrderSide::Buy, price, 2);
```

## 完整性檢查

呼叫 `book_check_integrity` 可驗證 book 狀態與其型別一致：

- **L1_MBP**：每側至多一個檔位。
- **L2_MBP**：每個價格檔位至多一筆委託（order）。
- **L3_MBO**：沒有額外的每檔位約束。多筆委託（order）可共用同一價格。
- **所有型別**：最佳買價不得超過最佳賣價——book 不得交叉（crossed）。鎖定市場（locked market，bid == ask）則視為有效。

這是一個**顯式檢查**：套用 delta 時並不會自動呼叫它。Rust 的 `apply_delta` 與 `apply_deltas` 方法會另行驗證傳入的金融商品（instrument） ID 與 book 是否相符，不符時回傳 `BookIntegrityError::InstrumentMismatch`。

> This is an **explicit check**: applying a delta does not call it.

對非零的 order ID，方向為 `None` 的 delta 會先嘗試從階梯（ladder）快取解析出方向。若快取中沒有方向，`Add` 會回傳 `BookIntegrityError::NoOrderSide`，而 `Update` 或 `Delete` 會被跳過。若該 ID 同時存在於兩側，`Add` 會回傳 `BookIntegrityError::AmbiguousOrderSide`，而 `Update` 或 `Delete` 會跳過並發出警告。

亂序的 delta 與深度快照（depth snapshot）會被**套用而不是拒絕**，因此會重放或重排事件的 venue，仍會到達那些事件所描述的狀態。受保護的只有 book 的詮釋資料（metadata）：`ts_last` 永不回退；`sequence` 除了下述完整清空（full clear）之外也永不回退。

過時更新會對每個回退的欄位各記一條警告，`sequence` 與 `ts_event` 分別計算。警告頻率取決於更新的到達方式：

- **增量 delta**：每筆過時 delta 一次。
- **快照 delta**：每份快照一次——不論它以 `F_SNAPSHOT` 批次還是單筆 `F_SNAPSHOT` delta 到達。重建中的每筆 delta 共用該快照的序號與時間戳。
- **深度快照（depth snapshot）**：一次，因為一份 `OrderBookDepth` 會以單次更新取代整個 book。

有些 venue feed 在清空 book 時會重置序號計數器：

- **不帶 `F_SNAPSHOT` 的完整清空（full clear）**：清空會先對照舊的序號高水位（high-water）檢查，之後它的序號成為新的高水位（high-water）。後續 delta 改從該值起算比較，而不是從清空前收到的值。公開的 `clear()` 方法就是這個行為。
- **帶快照旗標的清空**：保留目前的高水位（high-water）。
- **單側清空**：`clear_bids()` 與 `clear_asks()` 保留目前的高水位（high-water）。

快照回報描述的是送入的快照本身，因此不依賴其中每筆 delta 是否真的到達 book。由 quote 或 trade 驅動的 `L1_MBP` book 是上述一切的例外：過時的 `QuoteTick` 或 `TradeTick` 會被跳過並發出警告，book 保持不變。

## 美化列印

`OrderBook` 與 `OwnOrderBook` 都提供 `pprint` 方法，把 book 以人類可讀的表格回傳：

```rust
println!("{}", book.pprint(5, None));
println!("{}", book.pprint(5, Some(Decimal::new(1, 2)))); // group_size = 0.01
```

`group_size` 參數把價格檔位分桶成較粗的群組，方便 tick 細小的金融商品（instrument）檢視。輸出是一張格式化表格：買方在左、價格在中、賣方在右。

## Own order book

`OwnOrderBook` 把你自己的運作中委託（order）與公開 book 分開追蹤。造市（market making）與其他報價策略用它估計：扣掉自身委託（order）後，每個價格檔位上還剩多少可用流動性。

啟用 `manage_own_order_books` 時，執行引擎（execution engine）會維護 own book。快取會隨委託（order）事件改變狀態而更新既有的 own book。符合資格的委託（order）帶有價格、不使用 `IOC` 或 `FOK` 有效時間（time-in-force），且不由 order emulator 持有。

- **emulated 委託（order）**：從不掛在公開 book 上，因此只在釋出（release）時加入。
- **quote-quantity 委託（order）**：一旦某次更新把它的數量轉換為基準（base）單位，即加入。
- **終態事件**：即使該委託（order）在其他情況下不符合追蹤資格，仍可能清理既有的 own book 條目。

### 委託（order）生命週期

`OwnOrderBook` 在委託（order）的整個生命週期中追蹤它：

- **加入**：委託（order）在提交期間被加入，或從對帳（reconciliation）物化（materialize）而來。送往外部執行客戶端的委託（order），會在自己的第一個委託（order）事件時加入。
- **更新**：`OrderStatus::Accepted`、`OrderStatus::PendingUpdate`、`OrderStatus::PendingCancel` 與 `OrderStatus::PartiallyFilled` 等非終態會更新條目。
- **移除**：`OrderStatus::Denied`、`OrderStatus::Rejected`、`OrderStatus::Canceled`、`OrderStatus::Expired`、`OrderStatus::Filled` 與 `OrderStatus::Voided` 等關閉狀態會移除條目。

每個 `OwnBookOrder` 帶有：

- `trader_id`：擁有該委託（order）的 trader ID。
- `client_order_id`：客戶端委託（order） ID（client order ID），用來讓 own book 與快取狀態對帳（reconciliation）。
- `venue_order_id`：venue（交易場所）已分配 order ID 時的該 ID。
- `side`、`price` 與 `size`：委託（order）方向、價格與剩餘量。
- `order_type` 與 `time_in_force`：保留供檢視的委託（order）詮釋資料（metadata）。
- `status`：當前委託（order）狀態，如 `SUBMITTED`、`ACCEPTED` 或 `PENDING_CANCEL`。
- `ts_last`：套用到此 own book 委託（order）的最新委託（order）事件時間戳。
- `ts_accepted`：venue 接受該委託（order）的時間戳，接受前為零。
- `ts_submitted`：該委託（order）提交的時間戳，提交前為零。
- `ts_init`：該委託（order）初始化的時間戳。

`status` 與 `ts_accepted` 欄位驅動[狀態與時間過濾](../../../docs/concepts/order_book.md#status-and-time-filtering)所述的可選過濾器。

### 稽核

`audit_open_orders` 方法以一組有效的客戶端委託（order） ID（client order ID）對 own book 進行對帳（reconciliation）。任何不在提供集合內的 own book 委託（order）都會被移除並發出警告。`Cache::audit_own_order_books` 從未成交（fill）委託（open order）、在途（in-flight）委託（order）與 active-local 委託（order）建立這個集合，因此在正常的事件處理與 venue 延遲窗口內，非終態條目會被保留。即時系統可透過 own book 稽核間隔定期執行此稽核。

### 查詢

```rust
// Check if a specific order is tracked
let in_book = own_book.is_order_in_book(&client_order_id);

// Get all tracked order IDs per side
let bid_ids = own_book.bid_client_order_ids();
let ask_ids = own_book.ask_client_order_ids();

// Aggregated quantities per price level
let bid_qty = own_book.bid_quantity(None, None, None, None, None);
let ask_qty = own_book.ask_quantity(None, None, None, None, None);

// Pretty print
println!("{}", own_book.pprint(5, None));
```

### 過濾檢視（filtered view）

從公開 book 扣除你自己的委託（order），即可看到淨可用流動性：

```rust
// Filtered maps of price -> quantity (own orders subtracted)
let net_bids = book.bids_filtered_as_map(Some(10), Some(&own_book), None, None, None);
let net_asks = book.asks_filtered_as_map(Some(10), Some(&own_book), None, None, None);

// Full filtered OrderBook with all analysis methods available
let filtered = book.filtered_view(Some(&own_book), Some(10), None, None, None);
let avg_px = filtered.get_avg_px_for_quantity(quantity, OrderSide::Buy);
```

`filtered_view` 方法回傳一個扣掉自身數量後的新 `OrderBook`，讓你在淨 book 上使用全套分析方法（`spread`、`midpoint`、`get_avg_px_for_quantity` 等）。

### 狀態與時間過濾

過濾檢視（filtered view）支援對自身委託（order）的可選狀態與時間過濾：

```rust
let statuses = AHashSet::from([OrderStatus::Accepted]);

// Only subtract ACCEPTED orders (ignore SUBMITTED, PENDING_CANCEL, etc.)
let filtered = book.filtered_view(Some(&own_book), None, Some(&statuses), None, None);
```

`accepted_buffer_ns` 參數提供寬限期。有設定 `ts_now` 時，只有當 `ts_accepted + accepted_buffer_ns <= ts_now`，檢視才會納入該自身委託（order）。這會排除最近才被接受、可能尚未出現在公開 book feed 中的委託（order）。

時間檢查與委託（order）狀態無關，因此要與狀態過濾器搭配，才能一併排除非已接受的委託（order）。省略 `ts_now` 會停用接受時間過濾；而正的 `accepted_buffer_ns` 必須搭配 `ts_now`。

```rust
// Only subtract orders accepted at least 500ms ago
let filtered = book.filtered_view(
    Some(&own_book),
    None,
    None,
    Some(500_000_000),
    Some(clock.timestamp_ns().as_u64()),
);
```

## 二元市場

二元市場可以暴露互補結果的金融商品（instrument），例如 Polymarket 的 YES 與 NO token。對已知的互補配對，平價轉換（parity transform）把一個結果上的價格 `p` 映射為另一個結果上的 `1 - p`。在此轉換下，0.40 的 NO 買價會成為 0.60 的 YES 賣價。

`OwnOrderBook::combined_with_opposite` 方法處理這個轉換，把兩個結果金融商品（instrument）的委託（order）合併成第一個 book 的檢視：

```rust
let yes_own = own_yes_book
    .cloned()
    .unwrap_or_else(|| OwnOrderBook::new(yes_instrument_id));

let no_own = own_no_book
    .cloned()
    .unwrap_or_else(|| OwnOrderBook::new(no_instrument_id));

// Merge NO orders with the parity price transform (1 - price)
let combined = yes_own.combined_with_opposite(&no_own).unwrap();

// Filter the public YES book using the combined own book
let filtered = book.filtered_view(Some(&combined), None, None, None, None);
```

轉換方式如下：

- NO 在價格 `p` 的賣方，在合併 book 中成為價格 `1 - p` 的買方。
- NO 在價格 `p` 的買方，在合併 book 中成為價格 `1 - p` 的賣方。

:::warning
此方法會拒絕相同的金融商品（instrument） ID，但無法驗證兩個金融商品（instrument）確實互補。呼叫端必須提供實際的相反金融商品（instrument）。產生的 own book 可以用你在任一結果金融商品（instrument）上的委託（order），過濾公開的 YES book。
:::

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/model/book.html`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。
- 原文同頁錨點（`#status-and-time-filtering`）改指原文 `docs/` 路徑附錨點（同 positions.md 慣例）。
- 本頁引入、glossary 尚未登錄的暫譯：過濾檢視（filtered view）、交叉（crossed）、鎖定市場（locked market）、階梯（ladder）快取、平價轉換（parity transform），以及本版新增——managed book／managed 訂閱（managed subscription）、間隔遞送（interval delivery）、完整清空（full clear）、帶快照旗標的清空（snapshot-flagged clear）、單側清空（side clear）、快照回報（snapshot report）、quote-quantity 委託（order）、active-local 委託（order）——建議列入 glossary（見本頁 receipt）。
- 本版同步 API 改名：`OrderBookDepth10`→`OrderBookDepth`、`subscribe_book_depth10`→`subscribe_book_depth`（新增 `managed` 參數）；「高水位（high-water）」沿 glossary 既有 B 詞「高水位（high-watermark）」詞族（原文此頁拼法為 high-water）；「亂序」「過時」沿 reconciliation.md 先例。
- `order book`／`book`／`delta`／`BBO`／`market-by-order`／`market-by-price` 依 glossary A 類保留英文；譯文不出現「訂簿」。
- 本頁範例為 v2 淺層 import 樣式（`from nautilus_trader.model import ...`），無 v1 `nautilus_trader.(model|common).<深層>` import 殘留。
