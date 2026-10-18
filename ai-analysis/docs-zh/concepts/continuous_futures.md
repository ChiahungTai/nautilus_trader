# 連續期貨（Continuous Futures）

> 原文：[docs/concepts/continuous_futures.md](../../../docs/concepts/continuous_futures.md) · 最後對齊 `55c0e82053`
> EN blob: `b39f8c0a11c185deb4fa10a94e39eed88ce86951`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

concepts 根層的連續期貨頁：把連續到期的期貨合約拼接成單一調整後價格流的資料工程——四種調整模式（方向回溯／前推 × 運算價差／比率）、以 `continuous_future_transitions` 參數明確供給轉倉轉換表（引擎不自動發現 roll）、目標 `BarType` 必須內部聚合、段（segment）調度（請求路徑經引擎正常請求處理派發：已註冊的資料目錄（data catalog）先服務、缺口由 client 補齊）與 `BarBuilder.set_adjustment` 的入口調整、bar 中段轉倉邊界行為與精度限制。與 instruments/futures_contract.md（真實合約模型）、data/index.md（bar 聚合）互補。

## 正文

> A **continuous future** is a derived series that splices consecutive futures contracts into one adjusted price stream.

**連續期貨**是一種衍生序列，把連續的期貨合約拼接成單一調整後的價格流。每個標的合約都會到期，因此連續序列會在轉換點轉倉到下一張合約。每一段都被調整到共同的價格框架，使合約切換不會引入人工的價格跳空。

Nautilus 將連續期貨建模為一個目標 `BarType`，加上在請求或訂閱參數中明確供給的轉倉轉換（transition）清單。資料引擎（data engine）為每個時段選取真實合約並計算其累計價格調整，再把調整後的來源資料餵進正常的 bar 聚合路徑。

## 調整模式

`ContinuousFutureAdjustmentType` 結合方向（回溯 backward／前推 forward）與運算（價差 spread／比率 ratio）：

| 模式              | 運算 | 錨定段                     |
| ----------------- | ---- | -------------------------- |
| `BACKWARD_SPREAD` | 加法 | 調整範圍中最後一張合約。   |
| `FORWARD_SPREAD`  | 加法 | 調整範圍中第一張合約。     |
| `BACKWARD_RATIO`  | 乘法 | 調整範圍中最後一張合約。   |
| `FORWARD_RATIO`   | 乘法 | 調整範圍中第一張合約。     |

`N` 個轉換中第 `k` 段的累計調整為：

```text
BACKWARD_SPREAD: sum over i in [k, N) of (post_i - pre_i)
FORWARD_SPREAD:  sum over i in [0, k) of (pre_i - post_i)
BACKWARD_RATIO:  product over i in [k, N) of (post_i / pre_i)
FORWARD_RATIO:   product over i in [0, k) of (pre_i / post_i)
```

價差模式累加加性偏移；比率模式累乘乘性因子，並要求價格嚴格為正。

## 輸入

連續期貨的請求或訂閱，是任何在 `params` 中帶有 `continuous_future_transitions` 條目的 `RequestBars` 或 `SubscribeBars`：

```python
params = {
    "continuous_future_transitions": [
        {
            "transition_time_ns": 1773671460000000000,  # when ESH26 rolls to ESM26
            "pre_instrument_id": "ESH26.XCME",
            "post_instrument_id": "ESM26.XCME",
            "pre_price": "6001.00",  # last ESH26 price pre-roll
            "post_price": "5995.50",  # first ESM26 price post-roll
        },
        # ... more transitions ...
    ],
    "continuous_future_adjustment_mode": "BACKWARD_SPREAD",
    # Optional: cap the upper end of cumulative adjustment at the transition whose
    # post_instrument_id matches (the backward-mode anchor).
    # "last_post_instrument_id": "ESM26.XCME",
    # Optional: cap the lower end of cumulative adjustment at the transition whose
    # pre_instrument_id matches (the forward-mode anchor).
    # "first_pre_instrument_id": "ESM26.XCME",
}
```

省略時 `continuous_future_adjustment_mode` 預設為 `BACKWARD_SPREAD`。

請求或命令上的 `bar_type` 是連續期貨的**目標** bar 型別，例如 `"ES.XCME-1-MINUTE-LAST-INTERNAL@1-MINUTE-EXTERNAL"`。根識別符（`ES.XCME`）是連續根，不是真實合約。每一段的原始來源資料來自轉換清單中的真實合約。

連續目標 bar 型別必須為**內部聚合**。外部聚合的 bar 不支援作為連續目標，但可作為逐段來源。

### 有界鏈

兩個可選邊界限制哪些轉換參與累計調整。它們不會從請求或訂閱中移除合約段：

- `last_post_instrument_id` 把上端封頂在第一個 `post_instrument_id` 相符的轉換。回溯模式以相符的 post 合約作為零調整錨點。前推模式把較晚的轉換排除在累計調整之外。
- `first_pre_instrument_id` 把下端封底在第一個 `pre_instrument_id` 相符的轉換。前推模式以相符的 pre 合約作為零調整錨點。回溯模式把較早的轉換排除在累計調整之外。

這些邊界讓呼叫端可以傳入更寬的轉換表，同時選定調整範圍。

## 驗證

請求與訂閱路徑在配置聚合器或子段狀態之前，套用同一套轉換參數驗證規則：

- 有提供時，`continuous_future_adjustment_mode` 必須能解析為有效的 `ContinuousFutureAdjustmentType`。
- `continuous_future_transitions` 必須是非空的轉換列陣列。
- 每列必須包含非負整數 `transition_time_ns`，且轉換時間必須嚴格遞增。
- 每個 `pre_instrument_id` 與 `post_instrument_id` 必須能解析為有效 `InstrumentId`，且其 venue 等於目標 venue。
- 鏈必須連續：第 `i` 列的 `post_instrument_id` 必須等於第 `i + 1` 列的 `pre_instrument_id`。
- 每列必須包含有限的 `pre_price` 與 `post_price`。比率模式另要求兩個價格皆為正。
- 呼叫端若供給 `last_post_instrument_id`，它必須能解析為 `InstrumentId`、符合目標 venue，且在轉換清單中以 `post_instrument_id` 出現。`first_pre_instrument_id` 同理。

因此，驗證錯誤會在任何一條路徑展開聚合工作流程之前回傳。

驗證之後，若設置或首段派發失敗，請求路徑會釋放其請求範圍的聚合器。派發較後段時失敗，仍會以完成回應與正常聚合器清理結束請求。

## 目標金融商品（instrument）自動合成

連續根（例如 `ES.XCME`）是一個自身沒有市場資料的合成 id，但下游消費者（聚合器、快取查詢、序列化）仍預期快取中有一個 `Instrument`。驗證之後，請求與訂閱兩條路徑都會確保目標金融商品（instrument）存在：

- 若目標 id 已在快取中，目標設置是無操作。呼叫端可以預先註冊自訂的連續金融商品（instrument），引擎會予以尊重。
- 否則目標設置會從快取取第一段的金融商品（instrument）並複製之，僅覆寫 `id`、`raw_symbol`，並把 `activation_ns` 與 `expiration_ns` 清為 `0`。其餘每個欄位（currency、precision、increment、multiplier、lot size、underlying、fees、margins、exchange、tick scheme、info）都從該段沿用。
- 若第一段尚未進入快取、或不是 `FuturesContract`，設置會記錄警告並返回。呼叫端屆時必須手動註冊連續金融商品（instrument）。

## 架構總覽

```mermaid
flowchart TD
    User([User/Strategy]) -->|"params['continuous_future_transitions']"| Entry{"Entry point"}
    Entry -->|RequestBars| ReqPath[Request path]
    Entry -->|SubscribeBars| SubPath[Subscription path]

    ReqPath --> ReqSegments[Segment dispatcher]
    SubPath --> SubRoller[Active segment + time alert]

    ReqSegments -->|per segment| ChildReq[Child request for segment contract]
    SubRoller -->|active segment| ChildSub[Child subscription for segment contract]

    ChildReq --> Agg[(Primary aggregator<br/>BarBuilder.set_adjustment)]
    ChildSub --> Agg2[(Live aggregator<br/>BarBuilder.set_adjustment)]

    Agg -->|adjusted bars| ReqAgg[(Request-scoped aggregator chain)]
    ReqAgg -->|bars at every level| Cache[(Cache)]
    Agg2 -->|adjusted bars| MsgBus[(msgbus: data.bars.*)]
```

請求路徑的 bar 落入快取。訂閱路徑的 bar 發布到訊息匯流排（message bus）。

兩條路徑使用同樣的分段、來源解析與調整計算。請求路徑依序處理各段。訂閱路徑保持單一活躍來源，並在下一個轉換的時間警示（time alert）觸發時切換。

## 段

**段**（segment）是由一張真實合約擁有的連續時間切片。轉換把段隔開。給定 `transitions[0..N)`：

- 段 0：`(-inf, transitions[0].time)`，掛在 `transitions[0].pre_instrument_id` 上。
- 段 k（k 在 `[1, N)`）：`[transitions[k-1].time, transitions[k].time)`，掛在 `transitions[k].pre_instrument_id` 上。
- 段 N：`[transitions[N-1].time, +inf)`，掛在 `transitions[N-1].post_instrument_id` 上。

請求路徑把每段裁剪到請求的時間範圍並依序派發各段。訂閱路徑用引擎時鐘選取活躍段，並排程下一個剩餘轉換。

## 請求流程

請求路徑經由引擎的正常請求處理，一次派發一個子請求。因此，已註冊的資料目錄（data catalog）會先供應某段的資料，缺口再由 client 補齊。子回應到達時，引擎聚合其資料並推進到下一段。一段的資料若分別來自資料目錄（data catalog）與 client，必須等每一部分都到達後才會推進。

```mermaid
sequenceDiagram
    participant User
    participant Engine as DataEngine
    participant Agg as Primary aggregator
    participant Client as Catalog or DataClient

    User->>Engine: RequestBars with transitions
    Engine->>Agg: initialize aggregators and cursor
    loop one iteration per segment
        Engine->>Agg: BarBuilder.set_adjustment(offset, mode)
        Engine->>Client: child request for segment contract
        Client-->>Engine: DataResponse
        Engine->>Agg: aggregate child response
        Engine->>Engine: advance cursor
    end
    Engine->>User: completion response
```

:::info
每個子回應被處理時，調整後的 bar 會寫入快取。完成回應標誌請求已結束並回報來源記錄數。它不含調整後 bar 的合併向量。
:::

### 鏈式聚合器

若請求為多級內部聚合設 `bar_types = (bar_type_1, bar_type_2)`，引擎會為每級建立隔離的請求範圍聚合器。段來源回應進入主連續目標，其產出的 bar 餵給相符的下游聚合器。只有主 builder 收到調整。更高層級是對已調整資料重新聚合。

## 訂閱流程

一個小型狀態機透過單一待觸發的時間警示驅動每個活躍訂閱：

```mermaid
stateDiagram-v2
    [*] --> Active: subscribe(segment_i active, timer for transition_i)
    Active --> Active: roll(deactivate segment_i, activate segment_{i+1}, schedule next timer)
    Active --> [*]: unsubscribe(cancel timer, deactivate segment)
```

轉換觸發時，引擎會：

1. 退訂來源以停用當前段。
1. 套用下一段的調整。
1. 訂閱新來源。
1. 為下一個轉換設好計時器。

## 來源解析

對任何連續期貨目標 `BarType`，餵給主聚合器的原始資料都在**段合約**上，不在連續 id 上。目標的形狀決定來源類型：

```mermaid
flowchart TD
    Target[target_bar_type] --> Check1{is_composite?}
    Check1 -->|yes| Ref[reference = target.composite]
    Check1 -->|no| RefNo[reference = target]
    Ref --> Check2{externally_aggregated?}
    RefNo --> Check2
    Check2 -->|yes| Bars["source = bars (RequestBars / SubscribeBars)"]
    Check2 -->|no| Check3{price_type}
    Check3 -->|LAST| Trades["source = trades (TradeTicks)"]
    Check3 -->|MID/BID/ASK| Quotes["source = quotes (QuoteTicks)"]
```

內部聚合的來源中，`LAST` 使用 trade，而 `BID`、`ASK` 與 `MID` 使用 quote。quote 聚合不支援其他價格類型。

## BarBuilder 調整

> The builder applies the adjustment **at ingress** on each `update(price, ...)` and `update_bar(bar, ...)` call.

builder 在每次 `update(price, ...)` 與 `update_bar(bar, ...)` 呼叫的入口（ingress）套用調整。因此運行中的 OHLC 狀態恆處於調整後的共同框架。在 bar 進行中更改調整只影響後續輸入。

```mermaid
flowchart LR
    Tick[raw price] --> AdjCheck{adjustment_mode}
    AdjCheck -->|inactive| Raw[pass through]
    AdjCheck -->|spread| SpreadApply[price + adjustment_raw]
    AdjCheck -->|ratio| RatioApply[price * adjustment_ratio]
    Raw --> Update[update OHLC state]
    SpreadApply --> Update
    RatioApply --> Update
    Update --> Build[build on trigger]
```

`BarBuilder` 只用模式來選擇加法或乘法。引擎在呼叫 `set_adjustment` 之前，已把調整方向解析成累計值。`reset()` 方法為下一個 bar 清除單 bar 的 OHLCV 狀態，但保留段範圍的調整。

## Bar 內轉倉邊界

若轉倉落在進行中的目標 bar 內，builder 保留目前的 OHLC 狀態，只對後續更新套用新調整。邊界前的部分停留在舊偏移；邊界後的部分使用新偏移。要以新調整重寫既有的 OHLC，需要 builder 未保留的原始輸入。

## 限制

> The feature requires supplied transition metadata. The engine does not discover rolls, choose contracts, or infer roll prices: that is the caller's responsibility.

- 此功能需要呼叫端供給轉換詮釋資料（metadata）。引擎不會發現轉倉、挑選合約或推斷轉倉價格：那是呼叫端的責任。
- 比率調整會把因子與每個價格經過 `f64` 轉換，再重建調整後的 `Price`。對高精度金融商品（instrument），結果可能不同於等效的 `Decimal` 乘法。價差調整在定點表示中保持精確，因為它直接加到 `PriceRaw` 上。

## 譯註

- 「轉倉」（roll）沿用 corpus 既有用法（instruments/futures_contract.md 與 futures_spread.md 的「涵蓋轉倉調整的連續期貨序列」；afml ch2 同譯）。「轉換」（transition）、「段」（segment）、「回溯／前推」（backward/forward）已入 glossary C 表。
- 功能面性質：引擎不做 roll 發現、不選合約、不算轉倉價——`pre_price`／`post_price` 須由呼叫端從資料（如 Databento 的 continuous futures 產品或自建規則）供給；本頁 Input 範例的 `ESH26`→`ESM26` 即手工轉換表。
- 對回測可重現性敏感的場景注意：原文明示比率模式經 `f64` 重建 `Price`，可能偏離等效 `Decimal` 乘法；價差模式直接加到 `PriceRaw`、在定點表示中精確。
- 四張 mermaid 圖（架構總覽、請求 sequence、訂閱狀態機、來源解析 flowchart）與程式碼塊依「原樣不譯」原則保留。
