# 回測資料與 venue（Backtest Data and Venues）

> 原文：[docs/concepts/backtesting/data-and-venues.md](../../../../docs/concepts/backtesting/data-and-venues.md) · 最後對齊 `55c0e82053` · EN blob: `358c28d4b2716ad7374524fc79867065ece8bfbb`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁回答回測配置的第一個對齊問題：資料粒度必須與 venue（交易場所）的 `book_type`（`L1_MBP`／`L2_MBP`／`L3_MBO`）匹配——L1 主要以 quote tick 與 bar 更新 book；L2/L3 以 order book delta 或適用的 depth 資料更新 book；trade tick 可另外觸發撮合，兩者錯配是「委託（order）看起來永遠不成交（fill）」的常見根因。頁首的粒度階梯（L3 → L2 → L1 → trades → bars）同時給出成本與精確度的取捨方向。對應 `crates/backtest` 的撮合路徑：`book_type` 決定哪些資料能更新 book 並驅動撮合。

## 正文

## 資料

歷史資料推進回測時鐘、更新模擬的市場狀態，並驅動 strategy 的回呼（callback）。venue 的
`book_type` 決定哪些資料能更新撮合用的 book，因此配置必須與可用資料匹配。

Order book 資料比 quote、trade 或 bar 暴露更多執行細節，但即使是錄製的 book 也無法顯示一筆模擬
委託（order）當時會如何改變市場。NautilusTrader 支援以下資料，依細節程度遞減：

```mermaid
flowchart LR
    L3["L3 Order Book<br/>(market-by-order)"]
    L2["L2 Order Book<br/>(market-by-price)"]
    L1["L1 Quotes<br/>(top of book)"]
    T["Trades"]
    B["Bars"]

    L3 --> L2 --> L1 --> T --> B

    style L3 fill:#2d5a3d,color:#fff
    style L2 fill:#3d6a4d,color:#fff
    style L1 fill:#4d7a5d,color:#fff
    style T fill:#5d8a6d,color:#fff
    style B fill:#6d9a7d,color:#fff
```

粒度越高的資料暴露越多錄製到的佇列與深度；粒度越低的資料則需要越多模擬假設。

> More granular data exposes more of the recorded queue and depth, while less granular data requires
> more simulation assumptions.

> Order book data exposes more execution detail than quotes, trades, or bars, but even a recorded
> book cannot show how a simulated order would have changed the market.

- **L3 order book 資料（market-by-order）**：每個錄製價位上的個別委託（order）。
- **L2 order book 資料（market-by-price）**：每個錄製價位上的聚合量。
- **L1 quote tick（market-by-price）**：最佳買價、賣價與其數量。
- **Trade tick**：錄製到的市場成交（execution）紀錄。
- **Bar**：固定區間內聚合的價格與成交量。

### 資料選擇：成本 vs. 精確度

Bar 資料對早期策略開發可能已經足夠，而且通常比 tick 或 order book 資料更便宜、更容易取得。但它
無法確立 bar 內（intrabar）價格順序、價差、深度或佇列位置（queue position），因此對執行敏感的策略
需要更細粒度的驗證。

:::tip
適當時先以 bar 測試核心訊號。在依賴那些取決於價差、精確 bar 內（intrabar）順序、貼價出場或佇列
位置（queue position）的結果之前，改用 quote、trade 或深度資料。
:::

## Venue

初始化回測 venue 時，為執行處理指定其內部委託（order）`book_type`：

- `L1_MBP`：Level 1 market-by-price（預設）。只維護 order book 的最上層。
- `L2_MBP`：Level 2 market-by-price。維護 book 深度，每個價位以單一聚合委託（order）表示。
- `L3_MBO`：Level 3 market-by-order。維護 book 深度，依資料所提供的樣貌追蹤所有個別委託（order）。

`book_type` 決定哪些資料會更新 book 狀態並驅動撮合。至於不適用於所選 book 的資料：

- 撮合引擎（matching engine）在 book 與價格更新上會將其忽略。
- 外層回測時鐘仍會前進。
- Strategy 仍會透過資料引擎（data engine）收到訂閱的資料。

精度驗證取決於撮合路徑。例如，被 L2 或 L3 venue 忽略的 bar，會在可執行 bar 的精度檢查之前就返回。

| 資料型別 | L1_MBP | L2_MBP | L3_MBO |
| ------------------ | --------- | --------- | --------- |
| `QuoteTick` | 更新 book | *忽略* | *忽略* |
| `TradeTick` | 觸發撮合 | 觸發撮合 | 觸發撮合 |
| `Bar` | 更新 book | *忽略* | *忽略* |
| `OrderBookDelta` | *忽略* | 更新 book | 更新 book |
| `OrderBookDeltas` | *忽略* | 更新 book | 更新 book |
| `OrderBookDepth` | 更新 book | 更新 book | 更新 book |

資料粒度必須與 order `book_type` 匹配。Nautilus **無法從 quote、trade 或 bar 這類較低層級的資料
生成更高粒度的資料**（L2 或 L3）。

:::warning[L2 與 L3 book 資料]
若將 venue 的 `book_type` 指定為 `L2_MBP` 或 `L3_MBO`，quote 與 bar 將不會更新 book。請確認有
提供 order book delta 資料，否則委託（order）可能看起來永遠不會成交（fill）。
:::

:::warning[L1 忽略 order book deltas]
使用 `L1_MBP`（預設值）時，order book deltas 會被撮合引擎（matching engine）忽略。若你訂閱了
order book deltas，請將 venue `book_type` 設為 `L2_MBP` 或 `L3_MBO`。這也適用於 sandbox 執行——
其撮合引擎（matching engine）使用同一份 `book_type` 配置。
:::

## 譯註

- 表中的「*忽略*」是對 book 與價格更新而言：資料仍會推進回測時鐘、strategy 仍會收到（見表格前列點）——不是資料被整體丟棄。
- 兩個 warning 是同一類錯誤的兩面：`book_type` 高於資料粒度（L2/L3 venue 餵 quote/bar）或資料高於 `book_type`（L1 venue 卻訂閱 deltas 且缺乏其他適用的 book 更新資料）都會使 book 停止更新、委託（order）不成交（fill）；sandbox 執行與回測共用同一份配置。
