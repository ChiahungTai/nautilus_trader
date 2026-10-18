# Receipt: events 家族 C 批（6 頁）對帳（W1）

- 批次頁（ZH → EN）：
  1. `ai-analysis/docs-zh/concepts/events/order_filled.md`（對齊區間 `e0493f10cd..55c0e82053`；blob `b59c21ca0b9133f92e6ed5a8294fba6665b23b1c`）
  2. `ai-analysis/docs-zh/concepts/events/order_updated.md`（`b3fab0b184..55c0e82053`；blob `0859381c67203ccbcde5522942c01de835882acf`）
  3. `ai-analysis/docs-zh/concepts/events/position_opened.md`（`b3fab0b184..55c0e82053`；blob `9cccdd36a682d59a426c9886c89c45cc30affef2`）
  4. `ai-analysis/docs-zh/concepts/events/position_changed.md`（`b3fab0b184..55c0e82053`；blob `0901a2c15106c08ce86d6de3baf10ef48e1f1746`）
  5. `ai-analysis/docs-zh/concepts/events/position_closed.md`（`b3fab0b184..55c0e82053`；blob `f37531caf203e7a261c328a486c0dba0396afdd6`）
  6. `ai-analysis/docs-zh/concepts/events/account_state.md`（`b3fab0b184..55c0e82053`；blob `741bae539637bb9f3dddfe878f6afc9f76d68620`）
- 日期：2026-10-18

## 逐頁分類與處置

### 1. order_filled（+8/−2）

| 節 | 分類 | 變更摘要 | 處置 |
|---|---|---|---|
| 正文（典型轉移之後） | B | 新增 2 段：`trade_id` 重複＋新 `last_px`＝**price restatement**；累加 `last_qty` 的 handler 須跳過重述（以 `order.events` 中同 `trade_id` 異 `event_id` 的較早 `OrderFilled` 偵測） | 翻譯。詞形沿 execution/index（:469）與 policies（:44–45）成稿：「**價格重述（price restatement）**」首現括注、次段「重述（restatement）」；「重述該交易的會計價格」沿 execution/index:517「重述該交易的會計」；「portfolio economics」譯「投資組合（portfolio）經濟數字」（live.md:195／adapters-concepts:248 詞形） |
| 欄位 | A | `venue_order_id`／`info` 兩列連字號正規化（venue‑assigned→venue-assigned；venue‑ or adapter‑specific→venue-specific or adapter-specific） | ZH 零編輯——語義不變，「venue（交易場所）指派的…」「venue 或 adapter 專屬…」已涵蓋兩種 EN 形態 |
| 範例／相關指南 | 無變更 | — | 未動（code sample 逐字核對一致） |
| 譯註（ZH 專有） | — | — | 2 處維護：新增重述詞彙註（glossary C 表出處＋與 `OrderFillVoided`「更正數量而非價格」的分工互補）；Events 索引「尚未翻譯時請讀原文」過時註記→「ZH 譯本已上線」 |

### 2. order_updated（+24/−5）

| 節 | 分類 | 變更摘要 | 處置 |
|---|---|---|---|
| 正文 intro | C | 定義擴充：列舉欄位加入「or calculated protection price」 | 對照新 EN 整段重譯（定義/欄位列舉＝C 從寧）；ZH 導讀同步（「數量、價格、觸發價或計算保護價（protection price）已被修改」） |
| ## Contract（全新節） | B | 毛額規則全文：`quantity`＝毛額（含 filled 與非重開作廢量）；`leaves_qty = max(quantity - filled_qty - non_reopened_voided_qty, 0)`；adapter 自行淨額化＝扣減兩次；**terminal reconciliation** 例外（`reconciliation=True` 且 `quantity`＝非零 `filled_qty` → 以 `FILLED` 結案，此處 `quantity` 為淨值） | 翻譯為「## 契約」。術語全沿 order_fill_voided 成稿：毛額（gross）（B 表）、剩餘量（leaves）（C 表 working／leaves）、淨額化、非重開（reopen）作廢（void）、「以 `FILLED` 結案」；code block 逐字。order_fill_voided receipt「相關後續」預告的兩項（Contract 節＋`protection_price`）本次落地 |
| 欄位 | B＋A | 新列 `protection_price`（`Price` 或 `None`／`None`／計算保護價）；`venue_order_id` 連字號正規化（A） | 新列翻譯（見新術語待辦）；A 部零編輯 |
| 範例／相關指南 | 無變更 | — | 未動 |
| 譯註（ZH 專有） | — | — | 3 條維護：①「計價貨幣未登錄 glossary」過時→已入 B 表；②新增計算保護價新術語註；③新增契約節與 order_fill_voided「adapter 需求」第 4 條互證註 |

### 3. position_opened（+10/−10）

| 節 | 分類 | 變更摘要 | 處置 |
|---|---|---|---|
| 欄位 | A | 段落重排：手續費扣減句與 NETTING 重開句自表格前移至表格後，並拆為兩段；「remains」→「stays」；Related guides 連字號正規化 | 機械套用：兩句譯文原樣移至表後拆兩段（語義零變更）；intro「；」改句點跟隨 EN 句式 |
| 其餘節 | 無變更 | — | 未動 |
| 譯註（ZH 專有） | — | — | 1 處維護：「成本貨幣/計價貨幣未登錄 glossary」過時→已入 B 表（base / quote / cost currency 家族） |

### 4. position_changed（+4/−4）

| 節 | 分類 | 變更摘要 | 處置 |
|---|---|---|---|
| 欄位 intro／`unrealized_pnl` 列／相關指南 | A | 三處 rewrap＋連字號正規化（mark‑to‑market→mark-to-market、fill‑to‑position→fill-to-position） | ZH 正文零編輯——語義不變 |
| 譯註（ZH 專有） | — | — | 1 處維護：「峰值數量未登錄 glossary」過時→已入 B 表 |

### 5. position_closed（+5/−5）

| 節 | 分類 | 變更摘要 | 處置 |
|---|---|---|---|
| 正文 intro／欄位 intro／相關指南 | A | 三處 rewrap＋連字號正規化 | ZH 正文零編輯——語義不變（譯註無過時項，未動） |

### 6. account_state（+11/−8）

| 節 | 分類 | 變更摘要 | 處置 |
|---|---|---|---|
| 正文 intro | A | 發布時機句重排為「The system publishes it when:」＋2 bullets（內容與原句逐項等價）；連字號正規化 | 機械套用：重排為引導句＋2 bullets＋其後兩段獨立（`Portfolio` 訂閱段、`is_reported` 段） |
| 欄位 | B＋A | 新列 `info`（`dict`／`None`／"Venue-specific account data with no typed field (empty dict when unset)"）；`base_currency`／`is_reported` 連字號正規化（A） | 新列翻譯「沒有對應型別欄位的 venue 專屬帳戶資料（未設定時為空 `dict`）」——型別字串逐字 `dict`（非 `dict[str, str]` 或 `None`）；A 部零編輯 |
| 範例／相關指南 | 無變更 | — | 未動 |
| 譯註（ZH 專有） | — | — | 1 處維護：「基準貨幣未登錄 glossary」過時→已入 B 表 |

分類統計（節級，6 頁合計）：B=4（order_filled 正文、order_updated 契約、order_updated 欄位新列、account_state 欄位新列）／C=1（order_updated 正文定義）／A=6（order_filled 欄位、position_opened 欄位、position_changed、position_closed、account_state 正文、order_updated 欄位連字號——其中 4 處 ZH 零編輯）／無變更=其餘。

## C 類重譯要點（order_updated 正文定義）

- **列舉完整性**：EN 從「quantity, price, or trigger price」擴為「quantity, price, trigger price, or calculated protection price」——漏譯新欄位或沿用舊「或觸發價」收尾即定義缺項；導讀同句須跟隨。
- **詞形家族**：「calculated protection price」對齊 glossary C 表「計算保證金（calculated margin）」構詞→「計算保護價」；intro 與表格列用形須一致。
- **括注**：protection price 為新詞，首現（導讀）即括注，正文/表格/譯註三處任一裸用都會誤導讀者查無出處。

## 契約節翻譯要點（B 類高風險段）

- **公式逐字**：`leaves_qty = max(quantity - filled_qty - non_reopened_voided_qty, 0)` 與 order_fill_voided「本地成交時的狀態行為」節同式——兩頁 code block 須逐字一致（已核對）。
- **方向詞**：「inclusive of」＝包含（`quantity` 變大方向）；「net it out」＝淨額化扣掉；「double-subtract」＝扣減兩次——方向譯反即語義反轉（毛額規則整段失效）。
- **例外歸屬**：「**Terminal reconciliation** is the exception」修飾的是毛額申報規則；觸發條件是「`reconciliation=True` 且 `quantity`＝**非零** `filled_qty`」，此處 `quantity` 為**淨值**（扣作廢量後）——與前段毛額定義相反，須顯性譯出對比。

## 新術語待辦

- **「保護價（protection price）」**：本批首用（order_updated 導讀/正文/表格/譯註，`protection_price` 欄位語境）。未入 glossary（禁自改）。EN corpus 僅 order_updated 一頁使用此詞。建議 B 表收錄「protection price | 保護價（protection price）」；若收錄，order_updated 四處括注形已就位。派生形「計算保護價（calculated protection price）」隨詞對自然化（對齊「計算保證金（calculated margin）」先例）。
- 「價格重述（price restatement）／重述（restatement）」：glossary C 表既有（execution 語境），本批沿用 execution/index 與 policies 成稿詞形＋首現括注，未新增詞對。
- 「毛額（gross）」：glossary B 表既有（order_fill_voided 起用）——本批 order_updated 契約節為其規則定義主頁，詞對落地無新增。

## 待分流清單

無。order_updated 的 Contract 節為全新內容（非他頁移入）；order_fill_voided receipt 預告的「EN order_updated 新增 Contract 節＋`protection_price` 欄位」於本批落地，該頁兩處指向 EN `order_updated.md#contract` 的連結目標不變（corpus 慣例：ZH 頁跨頁連結指向 EN docs）。

## 未涵蓋變更聲明

**未涵蓋變更＝零**：六頁的 diff 區間 hunk 全數處置（上表）；未變更節（範例 code sample、相關指南、position 家族表格列）逐字核對 EN 一致。ZH 專有節（導讀/譯註）的 8 處維護屬一致性跟隨（glossary 狀態更新 5、新術語註 1、互證註 1、Events 索引上線註記 1），非 EN diff 遺漏。

## 語彙對照檢查（position 家族 vs positions.md）

- 一致項：峰值數量（peak quantity）、成本貨幣（cost currency）、平均出場價（`avg_px_close`，縮形於 positions.md「平均出場價格」）、翻轉情境（flip case）家族、重開（reopen）。
- 已知差異（非衝突，EN 源頭即不同）：`avg_px_open` 本頁譯「平均開倉價格」（EN "The average open price"）vs positions.md:363「平均進場價格」（EN "Average entry price"）——兩頁 EN 用詞相異、譯文各自跟隨本地 EN；主 session 收線時若要統一，屬跨頁裁決非本批範圍。
- order_filled 重述段落與 execution/index:458（`trade_id` 查重規則）、:469（價格重述語義）、execution/policies:44–45（重述路由）零術語衝突。

## 檔頭更新

六頁均：`最後對齊` → `55c0e82053`＋新增 `> EN blob: <hash>` 獨立行（沿 order_fill_voided/funding_rate_update 慣例）。樣式觀察（模板反饋）：並行 events A/B 批採「最後對齊 `55c0e82053` · EN blob: `<hash>`」同行式——兩形並存，建議主 session 收線時統一擇一。

## 驗證證據

| gate | 指令 | exit code | 輸出尾行 |
|---|---|---|---|
| link_check（首跑） | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | 0 | `[OK] link_check: 1980 link(s) all resolve` |
| term_gate（首跑） | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 1 | 2 findings：均在本批 order_updated 譯註（裸「毛額」1、裸「對帳」1）→即修 |
| term_gate（修正後複跑） | 同上 | 1 | `[FAIL] 2 bare B-term occurrence(s):`——2 筆全在 `concepts/data/quote_tick.md`（並行中頁面），本批 6 頁 0 命中 |
| link_check（複跑） | 同上 | 0 | `[OK] link_check: 1980 link(s) all resolve` |
| term_gate（收尾終跑，receipt 落盤後） | 同上 | 0 | `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences` |
| link_check（收尾終跑） | 同上 | 0 | `[OK] link_check: 1979 link(s) all resolve` |

term_gate 附註：

- 本批 6 頁 findings＝0（硬要求達成）：首跑 2 筆在本批 order_updated 譯註，修正（毛額（gross）申報規則、見本批 receipt）後複跑，六頁皆無命中（輸出僅餘 quote_tick 2 筆）。
- 複跑 exit 1 的 2 筆位於 `concepts/data/quote_tick.md`——該檔非本工單範圍、正被並行 W1 data 批修改中；計數隨並行進度變動屬預期，本批貢獻恆為 0。收尾終跑時該並行批已修畢，corpus 全綠（exit 0）。
- 收尾終跑 link_check 1979 links（較複跑少 1）——並行批修改連結所致，全綠無歸因問題。
- 未跑 `--drift --en-ref`（依模板：dirty tree fail-closed，commit 後由主 session 統一驗）。

## 並行變更聲明

工作期間 working tree 另有並行工單產物（非本工單所動）：events 家族 A/B 批 6 頁（`order_submitted`、`order_rejected`、`order_pending_update`、`order_pending_cancel`、`order_modify_rejected`、`order_triggered`）＋ `concepts/data/` 10 頁＋ `concepts/instruments/` 15 頁。gate 計數解讀：link_check 1980 links 含並行頁（全綠無歸因問題）；term_gate 2 筆 findings 位於並行中的 `quote_tick.md`，本批 6 頁貢獻＝0。

## 殘留

- 本工單 working tree 變更：上列 6 頁＋本 receipt；未 commit（依約束）。
- `.agent-tmp/w1c-link-check.txt`、`w1c-link-check-2.txt`、`w1c-link-check-final.txt`、`w1c-term-gate.txt`、`w1c-term-gate-2.txt`、`w1c-term-gate-final.txt`：gate 輸出存檔（驗證證據原始檔）。
