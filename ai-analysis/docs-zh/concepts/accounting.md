# 會計（Accounting）

> 原文：[docs/concepts/accounting.md](../../../docs/concepts/accounting.md) · 最後對齊 `55c0e82053`
> EN blob: `86f912c607cdac6d4bb170045d65e19d72c41605`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 會計引擎的概念主頁：四種帳戶類型（Cash／Margin／Betting／Wallet）各自的語義與引擎鎖定的內容——含 Cash 帳戶買入／賣出委託（order）的鎖定語義與模擬放空（short-selling）檢查——`AccountBalance` 三值模型與其不變量（invariant）、貨幣與估值合約（會計值保留來源貨幣、不可用值不以零替代），以及保證金的兩種範圍與 `MarginAccount` 查詢 API。後半涵蓋兩個內建保證金模型（`StandardMarginModel`／`LeveragedMarginModel`）、HEDGING 模式的淨額化規則，以及 adapter 建構 `AccountBalance`／`MarginBalance` 的慣例。overview 頁的帳戶類型清單在此展開；回測配置面見 backtesting/accounts-and-margin 頁，權益與逐日盯市（mark-to-market）公式見 portfolio 頁。

## 正文

會計子系統追蹤平台互動之每個帳戶的餘額、保證金與損益（PnL）。本指南涵蓋資料模型、strategy 使用的查詢 API，以及 adapter 作者為跨 venue（交易場所）保持一致而必須遵循的慣例。

它同樣適用於回測與即時交易（live trading）。回測專屬配置（起始餘額、逐 venue 的保證金模型選擇）見[回測（backtesting）](../../../docs/concepts/backtesting/)。

## 帳戶類型

把 venue（交易場所）掛上引擎進行即時交易（live trading）或回測時，請以 `account_type` 選擇 Cash、Margin 或 Betting。

Wallet 建模鏈上錢包狀態，由 Blockchain adapter 選用。其執行客戶端支援本地簽署的 Uniswap V3 市價交換（market swap），但尚未達生產等級。

| 帳戶類型 | 典型用途                        | 引擎鎖定的內容                                                                      |
| -------- | ------------------------------- | ----------------------------------------------------------------------------------- |
| Cash     | 現貨交易（如 BTC/USDT、股票）   | 待處理買入委託（order）的名目金額（notional）；待處理賣出委託（order）的基準資產（base asset）數量。 |
| Margin   | 衍生性商品或任何允許槓桿的產品  | 每筆委託（order）的初始保證金，加上未平倉部位（position）的維持保證金。            |
| Betting  | 體育投注、收注業務              | venue 要求的投注金額（stake）。無槓桿。                                             |
| Wallet   | 區塊鏈錢包（DeFi）              | 為待處理委託（order）在本地保留的數量。無槓桿或借貸。                              |

### Cash 帳戶

Cash 帳戶**全額結算**交易；沒有槓桿，因此沒有保證金概念。鎖定餘額反映為待處理委託（order）保留的價值：每筆待處理買入委託（order）的名目金額（notional），以及每筆待處理賣出委託（order）將交付的數量。

賣出交付的是金融商品（instrument）的基準資產（base asset），因此保留量歸屬於該資產。`base_currency()` 為 `None` 的金融商品（instrument）（如二元選擇權與股票）不建模此類資產；這類金融商品（instrument）上的待處理賣出委託（order）**不鎖定任何東西**，其售得款項也不與可用的計價貨幣（quote currency）餘額比較。

若以計價貨幣（quote currency）為委託（order）數量做保留，會把股份或契約的件數標記成貨幣，並鎖定賣出永遠不會動用的擔保品；若以可用擔保品來比對售得款項，則會因為缺少「這筆賣出本身就會入帳的餘額」而否決賣出。

在即時交易（live trading）中，這類金融商品（instrument）的庫存（inventory）可用性不在本地追蹤或檢查，跨多筆併發賣出亦然；庫存（inventory）由 venue 把關，任何駁回（rejected）都會透過正常的委託（order）生命週期送達。此邊界是刻意為之：要在本地重現 venue 的庫存（inventory）檢查，需要 adapter 收不到的逐資產餘額。對確實建模基準資產（base asset）的金融商品（instrument），買入保留與賣出檢查維持不變。

#### 模擬放空（short-selling）檢查

回測與 sandbox 會在送單時檢查 Cash 帳戶上的每筆股票或二元選擇權賣出委託（order）：委託（order）的剩餘數量不得超過其所選部位（position）中的多頭庫存（long inventory），包含已執行、仍在等待部位（position）更新的成交（fill）。減少或平掉該部位（position）的賣出委託（order）仍然有效。

此檢查對以計價貨幣（quote currency）規模表示的賣出，以委託（order）價格或當前買價計算契約單位。觸發式的市價委託（market order）與追蹤委託（trailing order）在成交（fill）時可能以不同價格換算，從而改變契約數量。

進場委託（entry order）只有在成交（fill）實際執行時，才會對其連動出場委託（contingent exit）貢獻庫存（inventory）。預設 `oto_full_trigger` 為 `false`，因此進場委託（entry order）只部分成交（fill）時，全尺寸的出場委託（exit order）仍可能被駁回（rejected）。將 `oto_full_trigger` 設為 `true`，可讓出場委託（exit order）只在進場委託（entry order）完全成交（fill）後才釋出（release）。部位（position）更新被推遲時亦同。

此送單檢查不會為其他運作中（working）的賣出保留庫存（inventory），也不會在其後數量變更時重新驗證。

### Margin 帳戶

Margin 帳戶支援需要擔保品的金融商品（instrument），如期貨或槓桿加密貨幣永續合約。它們追蹤帳戶餘額、為未成交委託（open order）與部位（position）保留保證金，並對每個金融商品（instrument）套用可配置的槓桿。引擎以兩種範圍追蹤保證金。見下方[保證金範圍](../../../docs/concepts/accounting.md#margin-scopes)。

**術語**：

- **槓桿**：相對於帳戶權益放大曝險（exposure）。較高的槓桿同時提高潛在報酬與風險。
- **初始保證金**：提交委託（order）時保留的擔保品。
- **維持保證金**：維持未平倉部位（position）所需的最低擔保品。
- **鎖定餘額**：作為擔保品保留、無法用於新委託（order）的資金。

:::note
reduce-only 委託（order）只能減少曝險（exposure）；因此它們在現金帳戶上不計入 `balance_locked`，在保證金帳戶上也不增加初始保證金。Wallet 委託（order）仍會保留輸入資產，因為即使委託（order）減少部位（position），鏈上交易仍會花用該資產。
:::

### Betting 帳戶

Betting 帳戶專為「投入一筆金額、贏得或輸掉固定賠付」的 venue 設計（預測市場、運動博彩）。引擎只鎖定 venue 要求的投注金額（stake）。槓桿與保證金不適用。

### Wallet 帳戶

Wallet 帳戶代表區塊鏈錢包：無槓桿、多貨幣持有原生幣與 ERC-20 代幣餘額，沒有保證金也沒有借貸。

回報狀態方面：

- `total` 是觀察到的鏈上餘額。
- `locked` 追蹤本地待處理委託（order）的保留量。
- `free = total - locked`。

帳戶狀態事件**只提供總額**：帳戶忽略送入的 `locked` 與 `free` 值，保留其本地保留量，並重新推導 `free`。live 啟動期間，帳戶會從已提交與未成交委託（open order）重建暫時性保留。

當修改尚在待定時，帳戶會保留扣款貨幣的全部觀察餘額，因為待定事件並不攜帶請求的條款。若保留金額超過最新觀察到的 `total`，`locked` 以 `total` 為上限，且 `free` 保持為零，直到餘額或保留量改變為止。

總額為負的餘額會被拒絕，不會被套用。ERC-20 allowance 屬於對 spender 的授權，永遠不會表示為餘額或鎖定資金。

## 餘額模型

一個 `AccountBalance` 持有三個同貨幣的值：

- `total`：venue 回報的總餘額數字（依 venue 而定，可能是錢包餘額、淨清算值或保證金餘額）。
- `locked`：為未成交委託（open order）與部位（position）保留的金額。
- `free`：可用於新委託（order）的金額（`total - locked`）。

**餘額不變量（invariant）** `total == locked + free` 必須隨時在貨幣精度下成立。

Python 的 `AccountBalance(total, locked, free)` 建構子需要預先提供全部三個欄位。以 Rust 撰寫的 adapter code 另有兩個衍生建構子，集中強制此不變量（invariant）。每當 venue 只回報三值中的兩個時，請優先使用它們而非 `AccountBalance::new`：

| Rust 建構子                              | 使用時機                                              |
| --------------------------------------- | ----------------------------------------------------- |
| `AccountBalance::from_total_and_locked` | venue 回報 total 與 locked；`free` 由兩者推導。       |
| `AccountBalance::from_total_and_free`   | venue 回報 total 與 free；`locked` 由兩者推導。       |
| `AccountBalance::new`                   | 三個值皆已知且一致（測試、透通（pass-through））。    |

當 `total >= 0` 時，每個衍生建構子會把 venue 回報的欄位鉗制於 `[0, total]`，因此 venue 捨入造成的暫時性超額永遠不會讓帳戶處於損壞狀態。

## 貨幣與估值合約

會計數值保留其來源貨幣，直到明確的轉換成功為止。這防止有效數字被標上錯誤貨幣，或不可用的值被當作零。

| 數值                                             | 貨幣合約                                                                                              |
| ------------------------------------------------ | ----------------------------------------------------------------------------------------------------- |
| 金融商品（instrument）成本貨幣（cost currency）  | 反向（inverse）為基準貨幣（base currency），quanto 為結算貨幣，其餘為計價貨幣（quote currency）。      |
| 部位（position）損益（PnL）                      | 部位（position）開立時擷取的金融商品（instrument）成本貨幣（cost currency）。                          |
| 計算的鎖定與保證金                               | 每個計算金額自身的貨幣，各自獨立轉換。                                                                |
| 投資組合（portfolio）彙總                        | 原生貨幣桶，或轉換成功後的帳戶基準貨幣（base currency）。                                             |

彙總只合併相容的 `Money` 值。沒有基準貨幣（base currency）的帳戶保留分開的原生貨幣桶。單一金融商品（instrument）的已實現損益（PnL）查詢會回傳「不可用」，而不是混合多種貨幣。

會計與估值路徑也遵循這些規則：

- 無效或無法表示的名目金額（notional）、損益（PnL）、手續費、鎖定餘額與保證金結果，會產生錯誤、不可用值或未定價狀態，絕不以零替代。失敗的已實現損益（PnL）重算也會清除任何較早的快取結果。
- 對沒有基準貨幣（base currency）的多貨幣現金帳戶，`equity()` 對已入帳的非反向（inverse）基準資產只計一次。`mark_values()` 仍是毛額（gross）的部位（position）價值查詢，會包含該資產。
- MTM 快照區分從先前延續下來的過時輸入，與從未取得完整估值資料的部位（position）。過時價格詮釋資料（metadata）只涵蓋未平倉的金融商品（instrument）與部位（position）方向配對。

權益公式、價格與 xrate 選擇、快照詮釋資料（metadata）與缺價查詢範圍，見 [Portfolio 指南](../../../docs/concepts/portfolio.md#equity-and-mark-to-market)。

## 保證金範圍

`MarginBalance` 有四個欄位：`initial`、`maintenance`、`currency`，以及從兩種範圍擇一的 `Optional[InstrumentId]`。

### 逐金融商品（instrument）範圍

`MarginBalance.instrument_id` 設為具體金融商品（instrument）。用於：

- 逐倉（isolated margin）：以每個部位（position）為單位的擔保品。
- 回測或計算保證金：`AccountsManager` 在本地從未成交委託（open order）與部位（position）逐金融商品（instrument）推導保證金。

### 帳戶整體範圍

`MarginBalance.instrument_id` 為 `None`。條目以 `currency`（擔保品貨幣）為鍵。用於每種擔保品貨幣回報單一彙總值的全倉（cross margin）venue。venue 可發出一個帳戶整體條目——即單一擔保品全倉（cross margin）——或多個（每種擔保品幣各一）。

兩種範圍並存於同一個 `MarginAccount` 的不同內部儲存。一個 `AccountState` 事件可攜帶任一或兩種範圍的條目，`MarginAccount.apply()` 依 `instrument_id` 是否設置，把每個條目路由到正確的儲存。

:::warning
`MarginAccount.apply()` 會以送入事件**取代**兩個保證金儲存，不會與先前狀態合併。未攜帶任何餘額或保證金的事件會讓先前的儲存保持不變。

發出部分快照的 adapter 必須在每次更新納入每個 live 保證金條目，否則這些條目會被丟棄，直到下一個完整快照。

事件攜帶的餘額會取代該貨幣對應的既有儲存條目；事件未攜帶的貨幣則予以保留。
:::

## Strategy 查詢 API

使用與 venue 回報形態相符的查詢。venue 若回報逐金融商品（instrument）保證金，就以 `InstrumentId` 查詢；若回報帳戶整體保證金，就以 `Currency` 查詢。

| 範圍                     | 查詢                                                                       |
| ------------------------ | -------------------------------------------------------------------------- |
| 逐金融商品（instrument） | `margin`、`initial_margin` 與 `maintenance_margin`                          |
| 帳戶整體                 | `account_margin`、`account_initial_margin` 與 `account_maintenance_margin`  |
| 兩種範圍                 | `total_initial_margin` 與 `total_maintenance_margin`                        |

下列簽名描述 Python 繫結（binding）。點查詢在條目不存在時回傳 `None`；總計查詢永遠回傳 `Money`（無相符項時為該貨幣的零）。

### 逐金融商品（instrument）查詢（`MarginAccount`）

- `margin(instrument_id) -> MarginBalance | None`
- `initial_margin(instrument_id) -> Money | None`
- `maintenance_margin(instrument_id) -> Money | None`
- `margins() -> dict[InstrumentId, MarginBalance]`（所有逐金融商品（instrument）條目）
- `initial_margins() -> dict[InstrumentId, Money]`
- `maintenance_margins() -> dict[InstrumentId, Money]`

這些方法只看得到逐金融商品（instrument）儲存。在全倉（cross margin）venue 上，它們回傳空 dict 或 `None`。請改用下方帳戶整體查詢。

### 帳戶整體查詢（`MarginAccount`）

- `account_margin(currency) -> MarginBalance | None`
- `account_initial_margin(currency) -> Money | None`
- `account_maintenance_margin(currency) -> Money | None`
- `account_margins() -> dict[Currency, MarginBalance]`（所有帳戶整體條目）
- `account_initial_margins() -> dict[Currency, Money]`
- `account_maintenance_margins() -> dict[Currency, Money]`

### 總計（`MarginAccount`）

這些查詢會對給定貨幣，跨逐金融商品（instrument）與帳戶整體條目加總：

- `total_initial_margin(currency) -> Money`
- `total_maintenance_margin(currency) -> Money`

適用於 strategy 在兩種範圍都可能出現的 venue 交易時（例如逐倉（isolated margin）部位（position）與全倉（cross margin）擔保品並存）。

### Python 繫結（binding）邊界

此查詢介面（surface）不暴露內部 Rust 變動方法 `update_margin`、`clear_margin`、`clear_account_margin`、`clear_initial_margin`、`clear_maintenance_margin` 或 `set_margin_model`。Python 確實會暴露其他變動方法，包括 `update_initial_margin`、`update_maintenance_margin`、`set_default_leverage` 與 `set_leverage`。

### 投資組合（portfolio）層級查詢

保證金查詢：

- `portfolio.instrument_initial_margins(venue=..., account_id=...) -> dict[InstrumentId, Money] | None`
- `portfolio.instrument_maintenance_margins(venue=..., account_id=...) -> dict[InstrumentId, Money] | None`

`account_id` 會選定該帳戶。僅帶 venue 的查詢只有在該 venue 底下恰好發行一個帳戶時才能解析；因此多個帳戶共用同一個 venue 時，請傳入 `account_id`。

當保證金帳戶可解析時，這些查詢回傳與 `MarginAccount.initial_margins` 與 `MarginAccount.maintenance_margins` 相同的逐金融商品（instrument）金額視圖；若無保證金帳戶可解析，則回傳 `None`。

要取得全倉（cross margin）venue 的帳戶整體資料，請透過 `portfolio.account(venue=venue).account_initial_margin(ccy)` 直接查詢帳戶。回傳的帳戶是**分離快照（detached snapshot）**，無法變動 `Portfolio` 狀態。

損益（PnL）、曝險（exposure）、逐日盯市（mark-to-market）與權益查詢都接受 `venue` 與可選的 `account_id`，以限定多帳戶 venue 的範圍：

- `portfolio.unrealized_pnls(venue=..., account_id=..., target_currency=...) -> dict[Currency, Money]`
- `portfolio.realized_pnls(venue=..., account_id=..., target_currency=...) -> dict[Currency, Money]`
- `portfolio.total_pnls(venue=..., account_id=..., target_currency=...) -> dict[Currency, Money]`
- `portfolio.net_exposures(venue=..., account_id=..., target_currency=...) -> dict[Currency, Money] | None`
- `portfolio.mark_values(venue=..., account_id=...) -> dict[Currency, Money]`
- `portfolio.equity(venue=..., account_id=...) -> dict[Currency, Money]`
- `portfolio.missing_price_instruments(venue, account_id=...) -> list[InstrumentId]`

若兩個範圍引數同時存在，它們必須指向同一個帳戶。缺價、目標貨幣轉換失敗或算術溢位會使整個受影響的集合失效：查詢絕不會回傳部分或混合貨幣的總計。

權益公式、價格後備鏈、基準貨幣（base currency）轉換行為與僅警告一次的缺價追蹤器，見 [Portfolio 指南](../../../docs/concepts/portfolio.md#equity-and-mark-to-market)。

### 計算範例

單一擔保品全倉（cross margin）（一個帳戶整體條目）：

```python
usdc_margin = margin_account.account_initial_margin(USDC)
usdc_total = margin_account.total_initial_margin(USDC)
```

逐幣全倉（cross margin）（每種擔保品貨幣一個條目）：

```python
for ccy, margin_balance in margin_account.account_margins().items():
    print(ccy, margin_balance.initial, margin_balance.maintenance)
```

## 保證金模型

NautilusTrader 為計算路徑提供彈性的保證金計算模型（回測，以及以 `calculate_account_state=True` 執行、用於對帳（reconciliation）的 live strategy）。來自 venue 的回報保證金直接流入帳戶的 `margins` 或 `account_margins` 儲存，不經過模型。

### 總覽

不同 venue 對槓桿的處理不同：

- **傳統經紀商**（如 Interactive Brokers）：無論槓桿大小，保證金百分比固定。
- **加密貨幣交易所**（Binance 等）：槓桿可能降低保證金需求。

兩個內建模型都以金融商品（instrument）的 `margin_init` 與 `margin_maint` 欄位，把保證金算成名目金額（notional）的百分比，差別只在槓桿是否折減保留量。對真正採每契約固定保證金的 venue（CME／ICE），請設定 `instrument.margin_init` 與 `margin_maint`，讓百分比還原出期望的金額。

### HEDGING 模式的淨額化

在 `OmsType.HEDGING` 下，新部位（position）ID 的第一筆成交（fill）會開立一個 `Position`，後續成交（fill）可以更新該部位（position）。因此帳戶可以對同一金融商品（instrument）持有多個未平倉子部位（sub-position）。帳戶管理器（`AccountsManager`）會按 `ts_opened` 順序，把這些子部位（sub-position）淨額化到一個假想的 NETTING 部位（position）上，再對得出的淨帶符號數量與平均開倉價格跑一次保證金模型。

此重放遵循與 `Position.apply` 相同的規則：

- 同側成交（fill）產生數量加權平均開倉價格。
- 反側成交（fill）以既有平均值部分平倉。
- 穿越零的成交（fill）使殘餘量採用翻轉成交（fill）的價格。

共享同一個 `ts_opened` 的子部位（sub-position）會依 `(ts_opened, position_id)` 順序折算（fold），因此結果不依賴快取迭代順序。

在相同保證金模型與槓桿下，若折算後的淨數量與平均開倉價格一致，HEDGING 與 NETTING 的維持保證金就會一致；保證金需求隨**淨經濟曝險（exposure）**縮放。

### 可用模型

#### `StandardMarginModel`

使用**固定百分比、不做槓桿除算**，符合傳統經紀商行為。

```python
# Fixed percentages - leverage ignored
margin = notional * instrument.margin_init
```

- 初始保證金：`notional_value * instrument.margin_init`
- 維持保證金：`notional_value * instrument.margin_maint`

**適用場景**：傳統經紀商（Interactive Brokers）、保證金需求固定的外匯經紀商。

#### `LeveragedMarginModel`

將保證金需求**以槓桿除算**。

```python
# Leverage reduces margin requirements
adjusted_notional = notional / leverage
margin = adjusted_notional * instrument.margin_init
```

- 初始保證金：`(notional_value / leverage) * instrument.margin_init`
- 維持保證金：`(notional_value / leverage) * instrument.margin_maint`

**適用場景**：以槓桿降低保證金的加密貨幣交易所，以及槓桿會影響保證金需求的 venue。

### 預設行為

`MarginAccount` 預設使用 `LeveragedMarginModel`。回測可將 `StandardMarginModel` 直接傳給 `BacktestVenueConfig.margin_model` 來選用。

### 計算範例：EUR/USD

- **金融商品（instrument）**：EUR/USD
- **數量**：100,000 EUR
- **價格**：1.10000
- **名目金額（notional）**：$110,000
- **槓桿**：50x
- **`instrument.margin_init`**：3%

| 模型      | 計算                   | 結果   | 百分比 |
| --------- | ---------------------- | ------ | ------ |
| Standard  | $110,000 × 0.03        | $3,300 | 3.00%  |
| Leveraged | ($110,000 ÷ 50) × 0.03 | $66    | 0.06%  |

在 $1,000 的帳戶上：標準模型會擋下該交易。槓桿模型允許它。

### Python 模型選擇

直接把 `StandardMarginModel()` 或 `LeveragedMarginModel()` 傳給回測 venue。Python 繫結（binding）不接受自訂保證金模型子類別或 `MarginModelConfig` 包裝器（wrapper）。見[回測（backtesting）](../../../docs/concepts/backtesting/accounts-and-margin.md#margin-models)。

## Adapter 慣例

live adapter 把 venue 回應轉換為 `AccountBalance` 與 `MarginBalance` 實例。adapter 作者必須遵循的慣例：

### 建構 `AccountBalance`

優先使用衍生建構子，讓鉗制與 `total == locked + free` 不變量（invariant）集中強制。手算三個欄位再傳給 `AccountBalance::new`，只適合三值皆已是權威值的透通（pass-through）路徑（例如測試）。

### 建構 `MarginBalance`

選擇與 venue 回報相符的範圍：

| venue 回報                              | 範圍                     | 發出形式                                             |
| ---------------------------------------- | ------------------------ | ---------------------------------------------------- |
| 逐金融商品（instrument）——逐倉（isolated margin）部位（position） | 逐金融商品（instrument） | `MarginBalance::new(initial, maint, Some(id))`       |
| 每擔保品單一彙總，全倉（cross margin）   | 帳戶整體                 | `MarginBalance::new(initial, maint, None)`           |
| 多個彙總、每種擔保品一個                  | 帳戶整體                 | 每種貨幣一個 `instrument_id=None` 的 `MarginBalance` |

:::info
不使用合成的 `ACCOUNT.{VENUE}` 或 `ACCOUNT-{COIN}.{VENUE}` `InstrumentId` 佔位符。帳戶整體條目攜帶 `instrument_id=None`，以 `currency` 為鍵。
:::

## 譯註

- 帳戶類型名 Cash／Margin／Betting／Wallet 是 `AccountType` 變體，依機械規則保留原文；譯文以「Cash 帳戶」等形式表述。
- 「逐倉（isolated margin）」與「全倉（cross margin）」採加密貨幣社群慣用譯名；「淨額化」對應 HEDGING 章節的 netting 程序（`OmsType.NETTING` 型別名保留原文）。per-instrument 與 account-wide 分別譯「逐金融商品（instrument）」與「帳戶整體」。
- 「逐日盯市（mark-to-market）」為本頁統一用語；corpus 早期的兩種變體已於 2026-08-20 統一為本詞。
- 本次對齊（55c0e82053）首次引入「基準資產（base asset）」「庫存（inventory）」「放空（short-selling）」「連動出場委託（contingent exit）」等 Cash 檢查相關譯名，暫以首現括注處理；`glossary.md` 補錄待收單後統一辦理。
- 本頁程式碼塊無任何 `nautilus_trader.` import，無 v1 深層 import 殘留。

## 相關指南

- [回測（backtesting）](../../../docs/concepts/backtesting/)：起始餘額、保證金模型與回測專屬的帳戶設定。
- [Portfolio](../../../docs/concepts/portfolio.md)：投資組合（portfolio）層級的損益（PnL）、曝險（exposure）與貨幣轉換。
- [Positions](../../../docs/concepts/positions.md)：部位（position）生命週期、聚合與損益（PnL）。
- [Adapters](../../../docs/concepts/adapters.md)：adapter 作者的需求與最佳實踐。
- [Blockchain](../../../docs/integrations/blockchain.md)：選用錢包帳戶的 adapter 及其執行狀態。
