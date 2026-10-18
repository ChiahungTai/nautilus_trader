# 委託（Orders）

> 原文：[docs/concepts/orders/index.md](../../../../docs/concepts/orders/index.md) · 最後對齊 `55c0e82053`
> EN blob: `0982f6ac7262e23a2d21ca95f0e0bfcee3b85467`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁是 orders/ 子目錄的群入口：先建立委託（order）的用語與狀態機基礎——主動／被動、本地活躍（active local）／在途（in-flight）／未成交（open）／關閉（closed）的狀態分類（含重疊分組與 `is_closed` 判斷提醒）、mermaid 生命週期圖（含到期後成交（fill）行為）與 15 個狀態的定義表；再逐一說明共通執行指令（有效時間（time-in-force）、到期時間、post-only、reduce-only、顯示量（display quantity）、觸發類型、追蹤偏移（trailing offset）類型）與 `OrderFactory` 的角色。後半以九種 `OrderType` 的對照表（附 FIX `OrdType <40>` 映射）收束，並預告進階連動委託（contingency order）與 emulated 委託（order）兩個主題。各型別（market、limit、stop_market 等）的專屬指南另列於本子目錄。

## 正文

NautilusTrader 為跨 venue（交易場所）的委託（order）型別、執行指令與連動關係提供共通模型。

## 總覽

> All order types derive from two fundamentals: *Market* and *Limit* orders. *Market* orders seek
> immediate execution at the best available price.

所有委託（order）型別都源自兩個基礎：*Market*（市價）與 *Limit*（限價）委託（order）。市價委託（market order）
尋求以最佳可得價格立即執行。不可立即成交（non-marketable）的限價委託（limit order）以指定價格掛在 order book
中等待撮合，而可立即成交（marketable）的限價委託（limit order）則可以取走流動性。

NautilusTrader 支援九種委託（order）型別（`OrderType` enum 值），摘要列於[委託（order）型別](../../../../docs/concepts/orders/index.md#order-types)
一節，每種型別各有一篇專屬指南。

:::info
NautilusTrader 提供統一 API，但委託（order）與指令的支援程度依 venue 與 adapter 而定。adapter
可能在提交前就拒絕（deny）不支援的請求，或由 venue 駁回（reject）。依賴某個選項之前，請先查閱目標整合的能力。
:::

### 用語

- **主動（aggressive）**：型別為 `MARKET` 的委託（order），或以可立即成交（marketable）方式執行並取走
  流動性的委託（order）。
- **被動（passive）**：掛在 book 等待而不取走流動性的委託（order）。
- **本地活躍（active local）**：停留在本地系統邊界（system boundary）內、處於下列非終態狀態之一的
  委託（order）：
  - `INITIALIZED`
  - `EMULATED`
  - `RELEASED`
- **在途（in-flight）**：處於下列狀態之一的委託（order）：
  - `SUBMITTED`
  - `PENDING_UPDATE`
  - `PENDING_CANCEL`
- **未成交（open）**：處於下列非終態狀態之一的委託（order）：
  - `ACCEPTED`
  - `TRIGGERED`
  - `PENDING_UPDATE`
  - `PENDING_CANCEL`
  - `PARTIALLY_FILLED`
- **關閉（closed）**：處於下列終態狀態之一的委託（order）：
  - `DENIED`
  - `REJECTED`
  - `CANCELED`
  - `EXPIRED`
  - `FILLED`
  - `VOIDED`

**重疊的分組**：未成交（open）與關閉（closed）不是相反的兩端。

- `PENDING_UPDATE` 與 `PENDING_CANCEL` 同時是未成交（open）且在途（in-flight）：委託（order）仍在
  venue 上運作，同時尚有修改或取消請求待決。
- 有四個狀態既非未成交（open）也非關閉（closed）：`INITIALIZED`、`EMULATED` 與 `RELEASED` 屬於
  本地活躍（active local），而 `SUBMITTED` 在 venue 確認該委託（order）之前屬於在途（in-flight）。

:::warning[未成交（open）與關閉（closed）並非互補]
判斷委託（order）是否已結束，請使用 `is_closed`，絕不要以否定 `is_open` 代替。處於上述四個狀態
之一的委託（order）不是未成交（open），但也尚未結束。每張委託（order）在提交後立即進入
`SUBMITTED`，因此把「非未成交（open）」視同完成的程式碼，會棄置 venue 仍在處理的委託（order）。
等待 venue 的情境請改用 `is_inflight`。
:::

### 委託（order）狀態流

**主要轉換**：下圖描繪委託（order）生命週期與主要狀態轉換。每個狀態在圖中只出現一次，因此
`PENDING_UPDATE` 與 `PENDING_CANCEL` 雖然也屬於未成交（open），圖中將兩者畫在在途（in-flight）之下。

```mermaid
flowchart TB
    subgraph local ["Active Local"]
        Initialized
        Emulated
        Released
    end

    subgraph flight ["In-Flight"]
        Submitted
        PendingUpdate
        PendingCancel
    end

    subgraph open ["Open (on venue)"]
        Accepted
        Triggered
        PartiallyFilled
    end

    subgraph closed ["Closed (terminal)"]
        Denied
        Rejected
        Canceled
        Expired
        Filled
        Voided
    end

    Initialized -->|"Emulation trigger"| Emulated
    Initialized -->|"Submit"| Submitted
    Initialized -->|"System denied"| Denied
    Emulated -->|"Triggered locally"| Released
    Released --> Submitted

    Submitted -->|"Venue ACK"| Accepted
    Submitted --> Rejected

    Accepted -->|"Stop hit"| Triggered
    Accepted --> PartiallyFilled
    Triggered --> PartiallyFilled
    PartiallyFilled -->|"More fills"| PartiallyFilled

    Accepted --> PendingUpdate
    Accepted --> PendingCancel
    PartiallyFilled --> PendingUpdate
    PartiallyFilled --> PendingCancel
    PendingUpdate --> Accepted
    PendingCancel --> Canceled

    Accepted --> Filled
    Triggered --> Filled
    PartiallyFilled --> Filled
    Filled -->|"Fill correction"| Voided
    Filled -->|"Explicit reopened correction"| Accepted
    Filled -->|"Reopened correction with surviving fill"| PartiallyFilled
    PartiallyFilled --> Canceled
    Accepted --> Expired
```

上圖描繪主要轉換，而委託（order）模型針對恢復與 venue 邊緣情境，驗證完整的轉換集合。委託（order）
狀態描述的是本地狀態，而不是產生該狀態的證據。命令結果分類、事件來源（provenance）、遞送限制與
對帳（reconciliation）政策，見[執行政策（execution policy）](../../../../docs/concepts/execution/policies.md)。

**到期後的成交（fill）**：到期之後，成交（fill）仍會更新委託（order）與部位（position）。

- 部分成交（fill）會讓委託（order）維持 `EXPIRED`。
- 一筆補足其數量的成交（fill）會將狀態改為 `FILLED`。

若在最近一次到期之後又有成交（fill）送達，且委託（order）仍處於 `EXPIRED` 或 `FILLED`，Nautilus
會記錄下一個 `OrderExpired`。此事件不會改變委託（order）的狀態與時間戳。該事件會保留在委託（order）
的歷史中，執行引擎（execution engine）也會將它發布給 strategy 處理器（handler）。在下一次成交（fill）
到來之前，後續的到期事件都會被駁回。

### 委託（order）狀態定義

| 狀態              | 說明                                                                    |
| ----------------- | ----------------------------------------------------------------------- |
| `INITIALIZED`     | 委託（order）已在 Nautilus 系統內實例化。                               |
| `DENIED`          | 委託（order）因無效、無法處理或超過風控限制，被 Nautilus 拒絕（denied）。 |
| `EMULATED`        | 委託（order）正由 `OrderEmulator` 元件模擬。                            |
| `RELEASED`        | 委託（order）已從 `OrderEmulator` 元件釋出（release）。                 |
| `SUBMITTED`       | 委託（order）已提交至 venue（等待確認（acknowledgment））。             |
| `ACCEPTED`        | 委託（order）已獲 venue 確認收到且有效（此時可能已在運作）。            |
| `REJECTED`        | 委託（order）已進入終態：駁回（rejected）。`reconciliation` 與 `reason` 提供可取得的來源（provenance）資訊。 |
| `CANCELED`        | 委託（order）已進入終態：取消。僅憑狀態無法辨別原因屬 venue、本地或政策。 |
| `EXPIRED`         | 委託（order）到達 GTD 到期（終態）。                                    |
| `TRIGGERED`       | 停損限價（stop-limit）、追蹤停損限價（trailing-stop-limit）或觸及限價（limit-if-touched）委託（order）已在 venue 觸發。 |
| `PENDING_UPDATE`  | 委託（order）正在 venue 上等待修改請求的結果。                          |
| `PENDING_CANCEL`  | 委託（order）正在 venue 上等待取消請求的結果。                          |
| `PARTIALLY_FILLED` | 委託（order）已在 venue 上部分成交（fill）。                           |
| `FILLED`          | 委託（order）已完全成交（fill）（終態）。                               |
| `VOIDED`          | 委託（order）在權威的成交（fill）修正後作廢（void）（終態）。           |

## 執行指令

執行指令指定 venue 處理委託（order）的條件與限制。支援程度依 venue 與 adapter 而定。

### 有效時間（time-in-force）

有效時間（time-in-force）指定在未成交（fill）數量被取消之前，委託（order）保持活躍的時間長度。

- **`GTC`（Good Till Cancel）**：委託（order）保持活躍，直到交易者或 venue 取消它。
- **`IOC`（Immediate or Cancel／Fill and Kill）**：委託（order）立即執行，任何未成交（fill）
  部分隨即取消。
- **`FOK`（Fill or Kill）**：委託（order）要嘛立即全部成交（fill），要嘛完全不執行。
- **`GTD`（Good Till Date）**：委託（order）保持活躍，直到指定的到期日期與時間。
- **`DAY`（Good for session/day）**：委託（order）保持活躍，直到當前交易時段結束。
- **`AT_THE_OPEN`（OPG）**：委託（order）只在交易時段開盤時活躍。
- **`AT_THE_CLOSE`**：委託（order）只在交易時段收盤時活躍。

### 到期時間

搭配 `GTD` 使用 `expire_time`，指定委託（order）何時到期並離開 venue 的 order book 或
委託（order）管理系統（order management system，OMS）。

### Post-only

> An order marked `post_only` may provide liquidity but must not take it.

標記為 `post_only` 的委託（order）可以提供流動性，但不得取走流動性。若這種委託（order）會立即執行，
venue 通常會將其駁回（reject）或取消。從事造市（market making）的交易者可用此指令來爭取 maker 手續費。

### Reduce-only

> An order marked `reduce_only` may reduce an existing position but must not increase exposure or open
> a position while flat.

標記為 `reduce_only` 的委託（order）可以減少既有部位（position），但不得增加曝險（exposure），也不得在
空手時開倉。確切行為依 venue 而定。

**模擬環境中的 reduce-only 行為**：Nautilus 的 `SimulatedExchange` 套用以下規則。

- 相關部位（position）出清時，取消該委託（order）。
- 隨相關部位（position）縮小，調降該委託（order）的數量。

### 顯示量（display quantity）

`display_qty` 指定委託（order）在 limit order book 上可見的數量。顯示量（display quantity）小於總數量的
委託（order）一般稱為冰山單（iceberg）。若 venue 支援該行為，顯示量（display quantity）為零會使
委託（order）隱藏。

### 觸發類型

觸發類型（又稱 [trigger method](https://www.interactivebrokers.com/en/software/tws/usersguidebook/configuretws/Modify%20the%20Stop%20Trigger%20Method.htm)）
指定用來觸發條件單（conditional order）的市場價格。

未指定觸發類型時以 `None` 表示，且對需要觸發的委託（order）無效。

- **`DEFAULT`**：使用 venue 的預設觸發類型。
- **`LAST_PRICE`**：使用最後成交（fill）價。
- **`BID_ASK`**：BUY 委託（order）使用 ask，SELL 委託（order）使用 bid。
- **`DOUBLE_LAST`**：需要兩個連續相符的最後成交（fill）價。
- **`DOUBLE_BID_ASK`**：依委託（order）方向，需要兩個連續相符的 bid 或 ask 價。
- **`LAST_OR_BID_ASK`**：使用最後成交（fill）價，或依方向對應的 bid／ask。
- **`MID_POINT`**：使用 bid 與 ask 的中點。
- **`MARK_PRICE`**：使用 venue 對該金融商品（instrument）的標記價格（mark price）。
- **`INDEX_PRICE`**：使用 venue 對該金融商品（instrument）的指數價格（index price）。

### 追蹤偏移（trailing offset）類型

追蹤偏移（trailing offset）類型指定追蹤委託（order）如何從適用的市場價格計算其觸發偏移。

未指定追蹤偏移（trailing offset）類型時以 `None` 表示，且對追蹤委託（order）無效。

- **`PRICE`**：使用價格差。
- **`BASIS_POINTS`**：使用以基點（basis point）表示的百分比差；100 基點（basis point）等於 1%。
- **`TICKS`**：使用 tick 數。
- **`PRICE_TIER`**：使用 venue 專屬的價格檔位。

### 連動委託（contingency order）

連動關係可以持有子委託（child order）直到父委託（parent order）啟動或成交（fill），也可以取消連結
委託（linked order）或削減其數量。可用模型及其約束見
[進階委託（order）](../../../../docs/concepts/orders/advanced.md)。

## Order factory

使用內建的 `OrderFactory` 建立委託（order）。每個 Python `Strategy` 以 `self.order_factory` 暴露一個
factory。Rust strategy API 則透過 `self.order()` 暴露。

factory 會指派交易者與 strategy ID，並在需要時產生客戶端委託（order）ID（client order ID）與初始化 ID。
它會記錄初始時間戳，並為所選的委託（order）型別套用預設值。

這些指南中的範例都從 `Strategy` 環境出發建立委託（order）。

進一步細節見
[`OrderFactory` API 參考](https://nautilustrader.io/docs/python-api-latest/common.html#nautilus_trader.common.OrderFactory)。

## 委託（order）型別

NautilusTrader 支援下列委託（order）型別。每種型別都連到附程式碼範例的專屬指南。可選參數以顯示
預設值的註解標示。

| 委託（order）型別                                 | 類別                 | 說明                                                       |
| -------------------------------------------------- | -------------------- | ---------------------------------------------------------- |
| [`MARKET`](../../../../docs/concepts/orders/market.md) | 主動（aggressive） | 以最佳可得價格立即交易該數量。                              |
| [`LIMIT`](../../../../docs/concepts/orders/limit.md) | 被動（passive）     | 掛進 book，只在限價或更好的價格成交（fill）。                       |
| [`STOP_MARKET`](../../../../docs/concepts/orders/stop_market.md) | 條件（conditional） | 觸發價被觸及後，下達一張 *Market*（市價）委託（order）。 |
| [`STOP_LIMIT`](../../../../docs/concepts/orders/stop_limit.md) | 條件（conditional） | 觸發價被觸及後，以設定價格下達一張 *Limit*（限價）委託（order）。 |
| [`MARKET_TO_LIMIT`](../../../../docs/concepts/orders/market_to_limit.md) | 混合（hybrid） | 以 *Market*（市價）提交。任何剩餘量以成交（fill）價格轉為 *Limit*（限價）委託（order）掛在 book。 |
| [`MARKET_IF_TOUCHED`](../../../../docs/concepts/orders/market_if_touched.md) | 條件（conditional） | 觸發價被觸及後，下達一張 *Market*（市價）委託（order）。 |
| [`LIMIT_IF_TOUCHED`](../../../../docs/concepts/orders/limit_if_touched.md) | 條件（conditional） | 觸發價被觸及後，以設定價格下達一張 *Limit*（限價）委託（order）。 |
| [`TRAILING_STOP_MARKET`](../../../../docs/concepts/orders/trailing_stop_market.md) | 條件追蹤（conditional trailing） | 以偏移追蹤觸發價，然後下達一張 *Market*（市價）委託（order）。 |
| [`TRAILING_STOP_LIMIT`](../../../../docs/concepts/orders/trailing_stop_limit.md) | 條件追蹤（conditional trailing） | 以偏移追蹤觸發價，然後下達一張 *Limit*（限價）委託（order）。 |

### FIX OrdType 對應

**FIX 對應**：每種型別都對應到最接近的 FIX 5.0 SP2
[`OrdType <40>`](https://www.onixs.biz/fix-dictionary/5.0.sp2/tagnum_40.html) 值（僅限協定有定義者）。

| 委託（order）型別  | FIX `OrdType <40>`                   |
| ------------------ | ------------------------------------ |
| Market             | `1`（Market）                        |
| Limit              | `2`（Limit）                         |
| Stop-Market        | `3`（Stop）                          |
| Stop-Limit         | `4`（Stop Limit）                    |
| Market-To-Limit    | `K`（Market With Left Over as Limit） |
| Market-If-Touched  | `J`（Market If Touched）             |
| Limit-If-Touched   | 無專屬值 †                           |
| Trailing-Stop-Market | `3`（Stop）＋ trailing peg         |
| Trailing-Stop-Limit  | `4`（Stop Limit）＋ trailing peg    |

† FIX 未為 *Limit-If-Touched* 定義專屬 `OrdType`。實務上常以 `4`（Stop Limit）搭配有利方向的觸發
送出。追蹤停損同樣沒有專屬值，以 `3`／`4` 加 trailing peg 欄位建模。

## 進階委託（order）

委託（order）可以組成清單並以連動關係（OTO、OCO、OUO）連結，bracket 委託（bracket order）則把
停利（take-profit）與停損（stop-loss）子委託（child order）掛到進場委託（entry order）上。
委託（order）清單（order list）、連動類型、驗證規則與 bracket 的細節，見
[進階委託（order）](../../../../docs/concepts/orders/advanced.md)指南。

## Emulated 委託（order）

NautilusTrader 可以在本地模擬 venue 原生不支援的委託（order）型別，實際執行只使用 `MARKET` 與 `LIMIT`
委託（order）。emulation 生命週期、支援的型別、查詢與最佳實務，見
[Emulated orders](../../../../docs/concepts/orders/emulated.md) 指南。

## 相關指南

- [Events](../../../../docs/concepts/events/) — 委託（order）事件、部位（position）事件與處理器（handler）派發。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）執行與成交（fill）處理。
- [Positions](../../../../docs/concepts/positions.md) — 由委託（order）成交（fill）建立的部位（position）。
- [Strategies](../../../../docs/concepts/strategies.md) — 從 strategy 管理委託（order）。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的
  `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md 慣例）。
- 原文的同頁錨點（如 `#order-types`）改寫為原文檔完整路徑加英文錨點——譯文標題已中文化，GitHub
  渲染下英文錨點無法定位於譯文頁（同 execution.md 對 `#order-denied-reasons` 的處理）。
- 「主動（aggressive）／被動（passive）」「本地活躍（active local）」是原文 Terminology 節的委託（order）
  狀態形容詞譯法；「父委託（parent order）／子委託（child order）／連結委託（linked order）」為連動關係用語；
  「進場委託（entry order）」為 bracket 語境用語——均已錄入 glossary B 表。
- 「provenance」在本頁與 execution 家族譯「來源（provenance）」（事件證據語境）；glossary 現行條目僅收
  指標語境的「溯源（provenance）」，建議補錄 execution 語境條目。
- 原文以連字號複合詞稱呼型別（stop-limit、trailing-stop-limit、limit-if-touched 等），譯文在狀態表中以
  「停損限價（stop-limit）」等中譯加括注呈現，其餘處保留原文拼法。
- 本頁無 Python import 範例，無 v1 殘留需註記。
- 本頁於 W2a 尾批 B（2026-10-17）逐節對齊 `55c0e82053`；A/B/C 分類與處置紀錄見
  `ai-analysis/reports/docs-zh-reconciliation/receipts/orders-index.md`。
