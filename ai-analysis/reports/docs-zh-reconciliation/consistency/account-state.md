# consistency 六維單檔檢查：concepts/events/account_state.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/account_state.md` | **評分**: 96/100

檢查基準：全文完整讀取（60 行，非 diff）；對照 EN 原文 `docs/concepts/events/account_state.md`（47 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+11/−8，與 receipt 宣稱一致）逐 hunk 核對；W1 events-C 批 receipt（`receipts/w1-events-c.md`）account_state 節（正文 A、欄位 B＋A、譯註維護）逐項獨立複核（未抄 receipt 結論）；欄位表 10 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 glossary.md 取證；跨頁對照 events/index.md 帳戶事件節（:207-214）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `741bae539637bb9f3dddfe878f6afc9f76d68620`：`git hash-object docs/concepts/events/account_state.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——working tree＝對齊 ref＝宣稱 hash 三方一致；EN 檔乾淨零 drift。
- code block：1/1（python 查詢範例，5 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**0 單格溢出**（10 列全欄對齊）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 6 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 正文 A：發布時機句重排為引導句＋2 bullets（內容逐項等價）＋連字號正規化 | PASS | EN 3-7 行 "The system publishes it when:" 兩 bullets；ZH 13-16 行「系統在下列時機發布它：」兩 bullets 逐項對應（venue 經執行客戶端回報／`Portfolio` 重算＋`calculate_account_state` 限定）；`Portfolio` 訂閱段（18）與 `is_reported` 段（20）獨立成段＝EN 重排形態 |
| 2 | 欄位 B：`info` 新列（`dict`／`None`），型別字串逐字 `dict` | PASS | ZH 35 行「`info`｜`dict`｜`None`｜沒有對應型別欄位的 venue 專屬帳戶資料（未設定時為空 `dict`）。」＝EN "Venue-specific account data with no typed field (empty dict when unset)"；型別非 `dict[str, str]`，逐字跟隨 |
| 3 | 譯註維護：基準貨幣已入 B 表 | PASS | glossary.md:208「base / quote / cost currency｜基準貨幣（base currency）／計價貨幣（quote currency）／成本貨幣（cost currency）」位於 B 節（:55 起）——譯註 59 行宣稱成立 |

**跨頁取證**：events/index.md:207「`AccountState` 事件代表餘額與保證金的快照」＋:214「曝險（exposure）與餘額追蹤。完整欄位清單見 AccountState」與本頁 13/18 行互證一致；index:20 來源列（`ExecutionClient` / `Portfolio`）與本頁兩個發布時機互補不矛盾。

### 1. 自洽性 ✅

- 「快照」語義貫穿導讀（9）、正文（13）、範例引言（39）同一用語。
- 導讀「不由 strategy 專屬處理器消費、由 `Portfolio` 內部訂閱」與正文 18 行、範例 39 行三處一致；查詢示例 `self.portfolio.account(venue=...)` 導讀與 code block 一致。
- 譯註 2「v2 風格 import（`nautilus_trader.model`）」與 code block 首行互證成立。

### 2. 矛盾性 ✅

- 頁內無矛盾：`is_reported` 的交易所回報／系統計算二分（20 行）與兩個發布時機 bullets（15、16 行）一一對應；49 行「修改回傳的帳戶物件不會改變引擎持有的權威帳戶」與 `Portfolio` 權威追蹤語義同向。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；ZH 增設節（導讀 7、譯註 57）位置＝events 家族 sibling 模板。
- 相關指南 3 條 1:1（Events／Accounting／Portfolio），描述句逐條對應 EN。

### 4. 自包含 ✅

- 6 條連結程式全驗（corpus link_check 1986/1986）：檔頭 `../../../glossary.md`、`../../../README.md`、events/index、accounting、portfolio 均實存；無錨點連結、無對外 URL；code block 自包含。

### 5. 精準度 ✅

- 欄位表 10/10 列欄位名、型別、必填/預設與 EN 逐列對應（程式比對 col0 簽名全等）；`CASH`、`MARGIN`、`BETTING`、`WALLET` 列舉逐字；`list[AccountBalance]`／`list[MarginBalance]` 型別字串逐字。
- 語義限定保留：多幣別帳戶 `None`（28 行）、餘額/保證金「可為空」（30、31 行）、回傳分離警告（49 行）——否定/限定語氣零弱化。

### 6. Signal/Noise ✅

- High Signal：發布時機二源（venue 回報 vs `calculate_account_state` 重算）、`is_reported` 二分語義、回傳物件分離警告——皆行為契約層知識。
- Low Noise：譯註 2 條皆可稽核且取證成立；無重複解釋。

### 問題清單

無 🔴／🟡／🟢——六維全過、機械檢查全零、譯註宣稱全真。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；表格 10 列零溢出；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 三項全 PASS——發布時機重排、`info` 新列（型別逐字 `dict`）、glossary 譯註維護全部落地。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
