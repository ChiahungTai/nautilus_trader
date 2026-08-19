# Portfolio（投資組合）

> 原文：[docs/concepts/portfolio.md](../../../docs/concepts/portfolio.md) · 最後對齊 `a369dfd5b2`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

concepts 根層的 `Portfolio` 頁：`Portfolio` 元件為交易節點或回測維護帳戶與部位（position）衍生的狀態。前半是貨幣轉換（八個支援 `target_currency` 的損益（PnL）／曝險（exposure）查詢、失敗封閉（fail closed）語義、轉換價格類型與價格覆寫）；中段是權益與逐日盯市（mark-to-market）（權益公式按帳戶類型分三路、四層價格後備、快照估值詮釋資料（metadata）、自動權益曲線（equity curve）與缺價追蹤）；後段是 `Portfolio` 統計與兩條報酬序列（部位（position）報酬 vs 投資組合（portfolio）報酬）的選擇規則。與 accounting（帳戶層會計）、positions（部位（position）模型）、visualization/reports（下游消費）互補。

## 正文

`Portfolio` 為交易節點或回測維護帳戶與部位（position）衍生的狀態。各 strategy 透過它查詢帳戶、損益（PnL）、曝險（exposure）、保證金、權益與績效統計。

## 貨幣轉換

Python `Portfolio` 可以把損益（PnL）與曝險（exposure）從原生成本貨幣（cost currency）轉換為帳戶基準貨幣（base currency）或明確指定的目標貨幣。這支援不同成本貨幣（cost currency）的金融商品（instrument）與不同基準貨幣（base currency）的帳戶。

### 支援的轉換

以下投資組合（portfolio）查詢支援貨幣轉換：

- `realized_pnl()` 與 `realized_pnls()` 轉換已實現損益（PnL）。
- `unrealized_pnl()` 與 `unrealized_pnls()` 轉換未實現損益（PnL）。
- `total_pnl()` 與 `total_pnls()` 轉換總損益（PnL）。
- `net_exposure()` 與 `net_exposures()` 轉換淨曝險（exposure）。

這八個方法都接受可選的 `target_currency`。成功的指定目標查詢只包含該貨幣。即使帳戶使用不同的基準貨幣（base currency），`Portfolio` 也會把每個原生值直接轉換到目標貨幣。

### 單一帳戶行為

在 `PortfolioConfig.convert_to_account_base_currency=true`（預設）下，對單一帳戶且未指定 `target_currency` 的查詢，會在帳戶設有基準貨幣（base currency）時把值轉換為該貨幣；否則結果保持原生成本貨幣（cost currency）。

```python
# Returns exposure in the account's base currency (e.g., USD)
exposure = portfolio.net_exposures(venue=BINANCE, account_id=account_id)
```

### 多帳戶行為

未指定 `target_currency` 而查詢多個帳戶時，輸出取決於方法回傳的是貨幣映射還是單一 `Money` 值：

- 集合方法可以回傳一個字典，每個輸出貨幣各一個條目：有配置的用帳戶基準貨幣（base currency），其餘用原生成本貨幣（cost currency）。提供 `target_currency` 可把完整結果彙總成單一貨幣。
- 單值方法在不同帳戶的值無法解析成單一輸出貨幣時回傳 `None`。

若同一個金融商品（instrument）橫跨基準貨幣（base currency）不同的多個帳戶，`net_exposures()` 也會回傳 `None`，因為該金融商品（instrument）逐項的曝險（exposure）無法解析成單一輸出貨幣。

```python
# Multiple accounts with the same base currency
exposures = portfolio.net_exposures(venue=BINANCE)
# Returns {USD: Money(...)}

# Accounts with different base currencies and separately resolvable instruments
exposures = portfolio.net_exposures(venue=BINANCE)
# Returns {USD: Money(...), EUR: Money(...)}

# Force single currency across accounts
exposures = portfolio.net_exposures(venue=BINANCE, target_currency=USD)
# Returns {USD: Money(...)}
```

### 計算失敗

當任何所需價格、xrate 或精確算術運算不可用時，損益（PnL）與曝險（exposure）查詢會失敗封閉（fail closed）。其 Python 行為取決於方法類型：

- 單值方法（`realized_pnl`、`unrealized_pnl`、`total_pnl` 與 `net_exposure`）回傳 `None`。
- `realized_pnls`、`unrealized_pnls` 與 `total_pnls` 拋出 `RuntimeError`。
- `net_exposures` 回傳 `None`。

> Collection queries fail as one unit. They never return a partial result or combine target and source currencies.

集合查詢以整體為單位失敗，絕不回傳部分結果，也絕不混合目標與來源貨幣。例如，一個未定價的金融商品（instrument）會使整個 `unrealized_pnls` 或 `total_pnls` 結果失效。投資組合（portfolio）淨部位（position）為零時，有效的全範圍 `net_exposures()` 查詢回傳 `{}`。

:::warning
使用 `target_currency` 進行跨貨幣彙總時，必須有可用的匯率資料。
:::

### 轉換價格類型

啟用 `use_mark_prices` 時，部位（position）估值優先使用目前的 `MARK` 價格；否則先對多頭部位（position）用 `BID`、空頭部位（position）用 `ASK`，再嘗試其餘價格後備。貨幣轉換使用快取中目前的 `MID` xrate。若啟用 `use_mark_xrates`，目前的 `MARK` xrate 優先，`MID` 仍為後備。明確指定目標貨幣的查詢不會重用延續下來的過時 xrate。

### 曝險（exposure）彙總

`net_exposure()` 先對單一金融商品（instrument）的每個未平倉部位（position）估值，再加上多頭名目金額（notional）、減去空頭名目金額（notional）。它回傳該淨估值名目金額（notional）的大小，因此結果不保留方向。呼叫端供給的 `price` 會以同一價格對每個選中的部位（position）估值。若沒有覆寫價格或共同的標記價格（mark price），逐邊的買賣價格可能為等量對向部位（position）留下估值殘差。

`net_exposures()` 按輸出貨幣對非零的逐金融商品（instrument）大小分組加總。它不做不同金融商品（instrument）之間的方向性曝險（exposure）互抵。

### 價格覆寫

Python 方法 `unrealized_pnl`、`total_pnl` 與 `net_exposure` 接受可選的 `price`。提供時，`Portfolio` 會以該價格對選定的金融商品（instrument）估值，而不是讀取快取的市場價格。這項計算是當場新算的：它不會取代後續查詢使用的快取損益（PnL）、曝險（exposure）或市場價格。

## 權益與逐日盯市（mark-to-market）

`Portfolio` 提供拉取式查詢，用於連續的投資組合（portfolio）估值與已記錄的快照。逐貨幣結果使用對應的帳戶基準貨幣（base currency）或原生成本貨幣（cost currency）。

| 方法                                             | 回傳                                                   |
| ------------------------------------------------ | ------------------------------------------------------ |
| `mark_values(venue, account_id)`                 | 未平倉部位（position）的帶號 MTM 總計。                |
| `equity(venue, account_id)`                      | 結合餘額與部位（position）估值的總權益。               |
| `build_snapshot(account_id)`                     | 全帳戶 MTM 總計與估值詮釋資料（metadata）。            |
| `snapshots(account_id)`                          | 按發布順序排列的已記錄帳戶快照。                       |
| `missing_price_instruments(venue, account_id)`   | 目前被標記為無法定價的金融商品（instrument）。         |

多頭貢獻正名目金額（notional），空頭貢獻負名目金額（notional）。已平倉的部位（position）會被跳過。

對未知帳戶，帳戶範圍的 `equity()` 查詢回傳 `{}`。對已知帳戶，若精確快照估值失敗則拋出 `RuntimeError`，而不是把失敗呈現為空權益。

### 權益公式

權益結合帳戶餘額與未平倉部位（position）估值，第二項依帳戶類型而不同：

- **沒有基準貨幣（base currency）的 Cash 帳戶與 Wallet 帳戶**：從 `balances_total` 開始。對該帳戶持有的部位（position），當餘額已持有該資產、且金融商品（instrument）的成本貨幣（cost currency）不同於其基準貨幣（base currency）時，不加計基準資產的標記價值；反向（inverse）金融商品（instrument）與未由已入帳餘額資產代表的部位（position）則加計標記價值。
- **有基準貨幣（base currency）的 Cash 帳戶與 betting 帳戶**：`balances_total + Σ mark_value(open positions)`。
- **Margin 帳戶**：`balances_total + Σ unrealized_pnl(open positions)`。

`mark_values()` 永遠回傳未平倉部位（position）的毛值，包括已存在於多貨幣 Cash 或 Wallet 餘額中的資產。「只計一次」規則意味著 `equity()` 與權益快照對每個非反向（inverse）基準資產要麼計為餘額、要麼計為標記價值，不會兩者都計。保證金路徑使用與 `unrealized_pnls()` 同一套快取未實現損益（PnL）管線。

> The value‑once rule means `equity()` and equity snapshots count each non‑inverse base asset either as a balance or as a mark value, not both.

### 價格後備

估值按此順序向 `Cache` 要求價格，命中即停：

1. 標記價格（mark price）：`PortfolioConfig` 中 `use_mark_prices=true`（預設）且已有快取標記價格（mark price）時。
2. 對應方向的報價：多頭用 `BID`，空頭用 `ASK`。
3. 最新成交（fill）價。
4. 最近快取的 bar 收盤價（`bar_updates=true` 時填充）。

設 `use_mark_prices=false` 可跳過標記層，從對應方向的報價開始。

若四層都取不到目前價格，`Portfolio` 會沿用該金融商品（instrument）與部位（position）方向的最後一個有效價格。下一個快照會把該金融商品（instrument）列入 `stale_instruments`。若該部位（position）從未有過有效價格，則進入缺價追蹤器、列入 `unpriced_instruments`，並從加總中排除。

### 基準貨幣（base currency）轉換

當 `convert_to_account_base_currency=true`（預設）且帳戶設有 `base_currency` 時，成本貨幣（cost currency）值會以 `Cache.get_xrate()` 的 `MID` xrate 轉換為基準貨幣（base currency）。`use_mark_xrates=true` 時，先使用 `Cache.get_mark_xrate()` 快取的標記 xrate，不可用時退回 `MID`。輸出字典便只有對應基準貨幣（base currency）的單一鍵。

當 `convert_to_account_base_currency=false`，或帳戶沒有 `base_currency` 時，結果以各部位（position）的原生成本貨幣（cost currency）為鍵，不做 xrate 轉換。

若所需轉換沒有目前的 xrate，`Portfolio` 會沿用最後一個有效匯率，並把其來源貨幣列入 `stale_currencies`。若從未有過有效匯率，該部位（position）視為無法定價，透過缺價追蹤器標記，而不是默默以 1.0 匯率估值。

### 快照估值詮釋資料（metadata）

`PortfolioSnapshot.total_equity` 永遠提供逐貨幣的 MTM 明細。啟用基準貨幣（base currency）轉換且帳戶設有基準貨幣（base currency）時，`base_currency_equity` 提供該貨幣的主要純量值。轉換停用或帳戶沒有基準貨幣（base currency）時為 `None`。

快照使用了延續的價格或 xrate，或排除了從未取得全部所需估值輸入的部位（position）時，`is_stale` 為真。相關欄位指出原因：

- `stale_instruments`：以延續價格估值的金融商品（instrument）。
- `stale_currencies`：以延續 xrate 轉換的來源貨幣。
- `unpriced_instruments`：因從未有完整有效估值而被排除的金融商品（instrument）。

呼叫 `build_snapshot(account_id)` 可隨需取樣；呼叫 `snapshots(account_id)` 讀取有界的已記錄序列。這些方法可從 Rust `Portfolio` 與 `Strategy` API 以及 Python `Portfolio` 繫結（binding）使用。建立快照不會把它加進已記錄序列；只有配置的生命週期發布會記錄快照。

### 自動權益曲線（equity curve）

`PortfolioConfig.equity_curve=true`（預設）會在每個帳戶註冊時、每個 UTC 午夜（即使帳戶淨部位（position）為零）、以及回測或 live 節點關閉時，記錄並發布逐日盯市（mark-to-market）快照。對不消費權益曲線（equity curve）的工作負載（如最佳化器運行），設 `equity_curve=false`。隨需的 `equity()` 與 `build_snapshot()` 計算仍然可用。

另一個 `snapshot_interval_ms` 設定仍為選用。設定後，只在帳戶持有未平倉部位（position）時加入細粒度快照。

### 缺價追蹤

追蹤器為每個帳戶過濾的查詢範圍與未過濾的 venue 範圍，各自保存最新的缺價集合。`missing_price_instruments(venue)` 回傳它們的 venue 層級聯集。傳入 `account_id` 則只回傳該帳戶目前的集合。每次觀察結果在相同範圍再次運行前保持權威；過濾結果不會宣告較早的未過濾結果已解決。它有兩個可觀察行為：

- 警告日誌對每個金融商品（instrument）只在其從「無範圍回報」轉為「至少一個範圍回報」時發出一次，而非每次後續呼叫都發出。一旦所有回報範圍都觀察到恢復，未來再次缺價會重新警告。
- 當 venue 淨部位（position）歸零（無未平倉部位（position））時，其追蹤器條目會被清除，過時的金融商品（instrument）不會持續被標記。

呼叫 `missing_price_instruments(venue)` 可檢查目前集合。

:::tip
若 `equity()` 低於你的預期，先查 `missing_price_instruments(venue)` 再檢查數學。沒有可用標記、報價、trade 或 bar 價格的金融商品（instrument）會被排除在總計之外，並出現在缺價追蹤器中。
:::

### Venue 與帳戶範圍

Python 集合查詢接受可選的 `venue` 與 `account_id` 範圍。兩者同時提供時必須解析到同一個帳戶，否則查詢拋出 `ValueError`。`account_id=None` 時，venue 查詢彙總該 venue 上的所有帳戶。

帳戶過濾的估值只核對該帳戶自己的觀察，因此同 venue 上其他帳戶舉起的旗標會保留。

### Python 查詢邊界

Python `Portfolio` 是一個唯讀查詢門面（facade）。它不暴露初始化、重置或更新命令；權威變動仍由 Rust 引擎負責。它也不暴露內部已記錄的已實現損益（PnL）快取。`account()` 回傳分離的當時時點副本。該副本不反映之後的帳戶更新，修改它也不影響 `Portfolio`。再次呼叫 `account()` 即可取得最新的帳戶狀態。

## Portfolio 統計

`Portfolio.statistics()` 從所有帳戶、快取部位（position）、部位（position）快照、已記錄的平倉時損益（PnL）與投資組合（portfolio）快照，計算出一個新的 `PortfolioStatistics` 值。它每次呼叫都會重算統計，因此在熱路徑（hot path）上應節制呼叫。

結果包含：

- 每種貨幣的損益（PnL）統計。
- 由下述偏好報酬序列得出的報酬統計。
- 由部位（position）推導的一般統計。

預設集包含 `WinRate`、`ProfitFactor`、`SharpeRatio` 與 `LongRatio`。所有內建統計類型見 [Analysis API 參考](https://nautilustrader.io/docs/python-api-latest/analysis.html)。獨立的 `PortfolioAnalyzer` 可以註冊其他內建類型如 `MaxDrawdown`，但這不會改變 `Portfolio.statistics()`、回測結果或運行後日誌使用的預設集。

回測後，`engine.get_result()` 透過 `stats_pnls`、`stats_returns` 與 `stats_general` 以及選定的 `returns_series` 暴露這些類別。`run_analysis=true` 時，引擎還會在運行後把三個統計類別記錄在 `PORTFOLIO PERFORMANCE` 之下。

對內建集以外的指標，請從報告、快照或部位（position）資料計算，再併入相容的離線 tearsheet 輸入。見[視覺化](../../../docs/concepts/visualization.md)。請為空資料或資料不足的情況定義結果：指標未知時回傳 `None`，或使用領域合適的預設值如 `0.0`。

## 報酬：部位（position）vs 投資組合（portfolio）

分析器追蹤兩條不同的報酬序列：

- **部位（position）報酬**（`analyzer.position_returns()`）以相對平均開倉價格、具方向感知的價格報酬，衡量每個部位（position）的已實現報酬。這反映金融商品（instrument）在進場與出場之間的價格變動，與帳戶規模或槓桿無關。
- **投資組合（portfolio）報酬**（`analyzer.portfolio_returns()`）衡量逐日盯市（mark-to-market）帳戶權益的每日百分比變化。100,000 美元帳戶獲利 900 美元，當天約回報 0.9%。

> Portfolio returns require every account's snapshot equity to resolve to one common currency.

當完整的投資組合（portfolio）快照橫跨至少兩個不同的 UTC 日期時，分析器取每個日期的最終快照並自動計算投資組合（portfolio）報酬。它將其用作統計、tearsheet 與月報酬熱力圖（heatmap）的主要序列。恰在 UTC 午夜發布的快照會結算前一個日期，讓日級層與細粒度樣本保持一致。第一個有效註冊樣本為不完整的首日錨定起始值。在每個帳戶都有初始有效樣本後，缺漏或未定價的帳戶日期會被前向填充。同一天的多個快照算作一個日期，因此僅有日內交易不會產生投資組合（portfolio）報酬。投資組合（portfolio）報酬不可用時，分析器退回部位（position）報酬；Python tearsheet 也可以退回帳戶報告。

便利存取器 `analyzer.returns()` 即體現此偏好：有投資組合（portfolio）報酬時用之，否則用部位（position）報酬。

### 多貨幣帳戶

投資組合（portfolio）報酬要求每個帳戶的快照權益都能解析到同一個共同貨幣。基準貨幣（base currency）轉換通常即提供該純量。快照暴露多種貨幣、或各帳戶解析到不同貨幣時，分析器退回部位（position）報酬。明確指定 tearsheet 貨幣可在可用時選取相符的逐貨幣權益。

若需要多貨幣帳戶的投資組合（portfolio）層級報酬，請在外部先把餘額轉換到共同貨幣，再計算百分比變化。

### 多帳戶計算

回測分析先將所有快取帳戶解析到共同貨幣，再予以彙總。多 venue 回測的 tearsheet 遵循同一條全帳戶彙總規則。

## 相關指南

- [Positions](../../../docs/concepts/positions.md)：投資組合（portfolio）內的部位（position）追蹤。
- [Reports](../../../docs/concepts/reports.md)：產生投資組合（portfolio）分析報告。
- [Visualization](../../../docs/concepts/visualization.md)：視覺化投資組合（portfolio）績效。

## 譯註

- `Portfolio` 為 NT 元件名，依機械規則保留原文；泛指概念譯「投資組合（portfolio）」——本頁兩種用法並存（如「投資組合（portfolio）快照」為泛指，`Portfolio.statistics()` 指元件）。
- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/analysis.html`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。
- 「MTM」為逐日盯市（mark-to-market）的縮寫，原文兩者並用，譯文保留 MTM 以對齊 `stale_instruments` 等快照欄位語境。
- accounting.md「投資組合（portfolio）層級查詢」節明確將權益公式、價格後備鏈與缺價追蹤器的細節指向本頁——兩頁是同一查詢 API 的帳戶層／組合層分工。
- 本頁原文無 Python import 代碼塊，無 v1 `nautilus_trader.(model|common).` 深 import 殘留。
