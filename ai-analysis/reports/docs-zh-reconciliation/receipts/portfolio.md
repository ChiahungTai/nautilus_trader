# Receipt：docs-zh/concepts/portfolio.md（W2a 批次四）

- 對齊基準：`a369dfd5b2` → `55c0e82053`（EN blob `9909e1c93fd1eee544feef3a22520fafe22425af`）
- 工單：per-page-workorder.md 模板 v1；頁域＝投資組合（部位查詢/保證金/幣種轉換），會計域從寧對照 accounting.md 成稿
- 完成日：2026-10-17

## 逐節分類→處置表

| EN 節/區塊 | 分類 | 處置 |
| --- | --- | --- |
| 開頭段（`position‑derived` 連字號正規化） | A | 譯文無需變動 |
| Single account behavior（rewrap＋remains→stays） | A | 不動（語義不變） |
| Multi-account behavior（連字號） | A | 不動 |
| Calculation failures（`**fail as one unit**` 粗體＋連字號） | A | blockquote EN 引文同步粗體＋譯文對應加粗 |
| Conversion price types（段落→兩粗體 bullet） | A（格式重排） | 譯文重排為「部位（position）估值／貨幣轉換」兩 bullet |
| Exposure aggregation（rewrap＋retain→keep） | A | 不動 |
| Equity and MTM 導言表（刪 currently；多空句改述） | C（節級就高） | 表列刪「目前」；「多頭貢獻其名目金額（notional），空頭貢獻其相反數」 |
| Equity formula（三 bullet→四列帳戶類型表＋Cash/Wallet 估值＋保證金估值子節＋note＋兩 bullet） | C | 整節重譯；刪除 value-once blockquote 與舊「快取管線」句（EN 已改述） |
| Price fallback（新增負價/零價有效性段） | B | 新段翻譯（商品清單沿用 execution/index.md 慣例） |
| Base currency conversion（句拆分） | A | 不動 |
| Snapshot valuation metadata（句拆分＋連字號） | A | 不動 |
| Automatic equity curve（→三個發布時機 bullet） | A（格式重排） | 譯文重排 bullet |
| Missing-price tracking（重組；警告句改寫；新增 `build_snapshot` 與追蹤器互動段） | B（新段）＋A（改寫句語義不變） | 段落拆分；警告句依新 EN 重譯；新段翻譯 |
| Venue and account scope（解析條件語義改寫＋新增 `balances_locked` 等單帳戶查詢段） | C | 整節重譯 |
| Python query boundary（範圍限投資組合狀態＋統計註冊例外＋粗體） | C | 整節重譯 |
| Portfolio statistics（`register_statistic()` 機制改寫；刪舊「內建集以外」段） | C | 該段重譯；舊段刪除（見待分流聲明） |
| Custom statistics（新節：方法表＋code sample＋warning） | B | 全新翻譯 |
| Returns: position vs portfolio（日級取樣規則→四 bullet＋粗體） | A（格式重排） | 譯文重排＋「**至少兩個不同的 UTC 日期**」加粗 |
| Multi-currency accounts（every→each＋末段句式改寫） | A | blockquote 引文 each＋末段句式對齊 |
| Multi-account calculation／Related guides | 無 diff／A | 不動 |

統計：A 機械/格式 12 區塊｜B 新增內容 3 區塊（負價段、`build_snapshot` 互動段、Custom statistics 節）｜C 語義重譯 4.5 節（權益導言表、權益公式、Venue 範圍、Python 邊界、統計註冊段）。zh 檔頭「導讀」與「譯註」同步更新（分三路→分四路＋負價＋自訂統計；code block 註記改寫；新增會計語彙對齊註記）。

## C 類重譯要點（每節最易錯三件事）

1. **權益導言表＋多空句**：①表列 `missing_price_instruments` 已刪 "currently"，譯文不可保留「目前」；②"shorts its negation"＝「其相反數」，不是舊句「負名目金額（notional）」的重述；③多空句與表格同區變更，須整段對照而非單句貼補。
2. **權益公式**：①計算保證金列「其餘部位（position）的未實現損益（PnL）」——"other positions" 指非權利金型部位（權利金部位走帶號標記價值），漏譯 "other" 會把兩路加總重複計；②value-once 規則新表述「只計一次——透過其餘額或其標記價值」是 EN 改述後的精確形式，不可把舊 blockquote 譯文貼回；③venue 總計 note 的「未經正規化直接使用」＝不做現金/部位價值歸一的 fail-transparent 語義，不可譯成「未調整即錯誤」。
3. **Venue and account scope**：①新解析條件是「發行於該 venue **或**持有部位（position）」的析取，非舊版「必須解析到同一個帳戶」；②`balances_locked` 等三個單帳戶查詢在無 `account_id` 時「恰好一個帳戶」才解析、否則 `None`——與集合查詢的 ValueError 路徑不同；③"each account"譯「每個帳戶」，非全稱「所有帳戶」。
4. **Python query boundary**：①門面範圍限「投資組合（portfolio）狀態」；②統計註冊例外及其理由（配置的是分析而非組合狀態）——漏譯會讓 `register_statistic()` 與唯讀宣稱矛盾；③粗體「**不反映之後的帳戶更新**」須保留強調。
5. **統計註冊段**：①語義反轉——舊文「獨立 analyzer 註冊不改變 `Portfolio.statistics()`」→ 新文「傳給 `Portfolio.register_statistic()` 即**加進**統計/回測結果/日誌」；②「獨立 `PortfolioAnalyzer` 保有的註冊不會到達 `Portfolio`」；③同時新機制取代了舊「從報告/快照外部計算」指引，該舊段須刪（見下）。

## 新術語待辦（glossary 未收，禁自改——待 glossary session 收錄）

- calculated margin / reported margin → 計算保證金／回報保證金（與 accounting.md 成稿一致；本頁首現已括注）
- spread combo → 價差組合（combo）（crypto_futures_spread.md 已有「組合（combo）」自然化用法）
- pure function → 純函數（pure function）（首次出現已括注）
- spot commodity → 現貨商品（instruments/commodity.md 頁名已用；建議 glossary 收錄）
- premium-based instrument → 以權利金（premium）計價的金融商品（instrument）（語境性譯法）

## 待分流清單

無。EN 刪除段「For metrics outside the built-in set, calculate them from reports…See Visualization」經 `git grep 55c0e82053 -- docs/` 全文查證未移往任何他頁：其「為空資料定義結果」句被同頁 Custom statistics 節吸收改寫，其餘為 EN 直接刪除（被 `register_statistic()` 機制取代），故 zh 同步刪除、不移入待分流。

## 未涵蓋變更＝零聲明

EN diff（`a369dfd5b2..55c0e82053`，480 行）之所有 hunk 皆已於上表分類並處置；無未處理 hunk、無僅部分翻譯之新增內容。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0：`[OK] link_check: 1794 link(s) all resolve`（編輯後複跑第二次同為 exit 0）
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → 第一輪 exit 1（corpus 12 findings，其中本頁 6：門面×1、成交（fill）×4、部位（position）×1）；修 4 處括注後第二輪 exit 1（corpus 7 findings）——**本頁 portfolio.md 0 findings（硬要求達成）**，殘餘 7 個全在他頁（greeks.md×1、message_bus.md×2、developer_guide/environment_setup.md×4），皆非本工單所動檔案
- 依模板禁跑 `--drift --en-ref`（dirty tree fail-closed，設計行為；commit 後由主 session 統一驗）

## 併行變更聲明

工作期間 `git status` 顯示 `event_sourcing.md`、`greeks.md`、`message_bus.md`、`developer_guide/environment_setup.md` 為 dirty（其他 worker 進行中）。本工單僅修改 `portfolio.md` 與本 receipt。term_gate corpus 計數 12→7 的差異：本頁 6→0（修復）；environment_setup.md 3→4（併行 worker 編輯新增 1 個 finding，非本頁影響）。gate 計數差異已歸因如上。
