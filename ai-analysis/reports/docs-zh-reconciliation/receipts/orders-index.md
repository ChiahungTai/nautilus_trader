# Receipt：concepts/orders/index.md（W2a 尾批 B）

> 工單：docs-zh 對帳——單頁（W2a 尾批 B）· 2026-10-17
> 對照組：`docs/concepts/orders/index.md` 舊對齊 `a878206761` → `55c0e82053`（diff 178 行 tier：106 insertions / 72 deletions）
> 譯文：`ai-analysis/docs-zh/concepts/orders/index.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 0982f6ac7262e23a2d21ca95f0e0bfcee3b85467`

## 1. 逐節分類與處置（依 EN 頁序）

分類：A＝機械（路徑/格式/語義不變）；B＝新增段落翻譯；C＝語義改寫整節重譯（節級就高）。

| # | EN 節／hunk | 分類 | 處置 |
|---|---|---|---|
| 1 | Overview 首段 non-breaking hyphen→hyphen（`Non‑marketable`→`Non-marketable`） | A | 譯文無對應字符，無動作 |
| 2 | Terminology 六個定義 bullet 句構改寫（"An order is **X** if…"→"**X**: an order…"） | C | 整節重譯：定義句式改「**術語（EN）**：描述」；六組狀態清單（active local 3／in-flight 3／open 5／closed 6）逐項核對無增減 |
| 3 | Terminology 後新增「Overlapping groups」段＋`:::warning[Open and closed are not complements]` | B | 新譯：重疊分組兩 bullet（PENDING_UPDATE／PENDING_CANCEL 雙屬、四狀態皆非 open/closed）；warning 譯 `is_closed`／`is_open`／`is_inflight` 判斷指引，admonition 標題中譯（同 corpus 慣例） |
| 4 | Order state flow 導語改寫（"**Primary transitions**"＋每狀態圖中僅出現一次說明） | C | 重譯段落；mermaid 圖 EN 未變、沿用 |
| 5 | 圖後新增兩塊：complete transition set／Execution policies 連結段；「**Fills after expiry**」段 | B | 新譯：`OrderExpired` 事件語義（狀態與時間戳不變、留歷史、發布至 handler、後續到期事件拒絕至下一筆成交（fill））；兩 bullet（部分成交（fill）維持 `EXPIRED`／補足數量改 `FILLED`） |
| 6 | Order status definitions 表：`REJECTED`／`CANCELED` 兩列語義改寫（terminal as…＋provenance／cause 說明）；其餘列僅連字號與欄寬 | C | 表整節重譯（節級就高）：REJECTED＝終態駁回＋`reconciliation`／`reason` 提供可取得的來源（provenance）資訊；CANCELED＝終態取消＋僅憑狀態無法辨別原因屬 venue／本地／政策；其餘 14 列沿用（EN 未變義） |
| 7 | Time in force：`remains`→`stays`＋bullet bold 重構（`- \`GTC\` **(…)**:`→`- **\`GTC\` (…)**:`） | A | 機械套用：七個 bullet bold 位置同步；「保持活躍」譯文涵蓋 remains/stays 不變義 |
| 8 | Reduce-only：lead-in 加粗標籤「**Simulated reduce-only behavior**」 | B | 新譯標籤句「**模擬環境中的 reduce-only 行為**：」；兩規則 bullet 沿用 |
| 9 | Trigger type：刪 `- NO_TRIGGER` bullet→改「An absent trigger type is represented by `None`…」敘述句＋bullet 加粗 | C | 整節重譯：API 語義變更（enum 哨兵值→`None`）；其餘九 bullet 內容不變、bold 同步 |
| 10 | Trailing offset type：刪 `- NO_TRAILING_OFFSET`→`None` 敘述句＋bullet 加粗 | C | 整節重譯：同上；`PRICE`／`BASIS_POINTS`（100 基點＝1%）／`TICKS`／`PRICE_TIER` 數值逐字核對 |
| 11 | Order factory：單段拆兩段＋hyphen 修正 | A | 機械套用：譯文同步拆段（expose 段／factory 職責段） |
| 12 | Order types 導語句拆分（`;`→`.`） | A | 機械套用 |
| 13 | 型別表 `MARKET_TO_LIMIT` 列（`;`→`.`） | A | 機械套用 |
| 14 | FIX OrdType：lead-in 加「**FIX mapping**」標籤＋表內連字號修正＋腳註句構重排 | B | 標籤新譯「**FIX 對應**：」；表九列值（`1`/`2`/`3`/`4`/`K`/`J`/†/trailing peg）逐字核對不變；腳註 `；`→`。` 同步 |
| 15 | Related guides：`../execution.md`→`../execution/` | A | 路徑解析＝`execution/index.md`；譯文原已連 `execution/index.md`，零動作（link_check 複驗通過） |
| 16 | （zh 專屬）導讀／譯註 | — | 導讀補「（含重疊分組與 `is_closed` 判斷提醒）」「（含到期後成交（fill）行為）」；譯註修正「均未登錄 glossary」過時陳述（該等詞條已錄 B 表）＋新增 provenance 譯註與 W2a 對齊紀錄 |

統計：15 個 EN hunk——A 7（#1、7、11、12、13、15 及 #14 表內機械部分）、B 4（#3、5、8、14 標籤）、C 4（#2、4、6、9、10 中取重譯節，#9/#10 各含 B 級 bold 機械件）。EN 刪往他頁內容：無；本頁零刪除。

## 2. C 類重譯要點（每節最易錯三件事）

- **#2 Terminology**：① 定義方向反轉（先術語後條件），勿沿用「一張委託（order）是…的，若…」舊句構貼補；② 六組狀態清單成員不可增減（EN 僅改句構未改成員）；③ "active local" 條件順序改為「停留本地邊界內＋處於非終態」雙條件並列，非舊譯的因果句。
- **#4 狀態流導語**：① 「Each status appears once」指圖面繪製約束，非狀態機約束；② PENDING_UPDATE／PENDING_CANCEL「雙屬 open 且 in-flight」須與 #3 重疊分組段一致；③ 導語由冒號結尾改為句號（圖不再是導語語法的一部分）。
- **#6 狀態表 REJECTED/CANCELED**：① REJECTED 刪除「被 venue 駁回」舊義——新文只說終態＋provenance 查詢面（`reconciliation`／`reason` 為 code，不譯）；② CANCELED「Status alone does not identify…cause」＝否定詞句，三個原因面向（venue／本地／policy）不可漏譯；③ 舊譯「（終態）」綴尾改為「已進入終態：」句構，與 EXPIRED 列的「（終態）」綴尾型態分化是 EN 原文使然。
- **#9/#10 Trigger／Trailing offset**：① `NO_TRIGGER`／`NO_TRAILING_OFFSET` 是刪除而非改名——不可留舊 bullet；② 「以 `None` 表示」屬 API 事實，`None` 逐字保留；③ 「且對…無效」的且字對應 EN "and"，勿譯成因果。

## 3. 新術語待辦（glossary 未收，禁自改）

- **provenance（execution 語境）**：本頁譯「來源（provenance）」，與 execution/index、policies 譯文一致（「終態對帳（reconciliation）來源」）；glossary 現行僅收指標語境「溯源（provenance）」——建議補錄 execution 語境條目（本頁譯註已記）。
- **overlapping groups／complements（重疊分組／互補）**：狀態分類語彙，本頁首用，暫不建議入 glossary（單頁語境詞）。

## 4. 待分流清單

無。本頁 EN 無內容移往他頁（Related guides 的 `../execution/` 僅路徑解析變更）。

## 5. 未涵蓋變更

**零**。178 行 diff（106+/72-）的每個 hunk 均已逐節處置（翻譯／重譯／機械套用／驗證後零動作）；無略過、無「只改 hash」段。

## 6. 驗證輸出節錄（2026-10-17，working tree＝W2a 批次多頁未提交＋本工單變更）

- 基線（編輯前）：link_check `[OK] 1818 link(s) all resolve` exit=0；term_gate `[OK] 302 strict B-pairs, 0 bare occurrences` exit=0。
- 編輯後：`uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1820 link(s) all resolve`，exit=0。
- 編輯後：`uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → `[OK] term_gate: 302 strict B-pairs, 0 bare occurrences`，exit=0（本頁 0 findings，硬要求達成）。
- 未跑 `--drift --en-ref`（dirty tree fail-closed，設計行為；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作期間 working tree 同時有多個 W2a 批次頁面被其他 worker 修改（actors、architecture、events/index、orders/advanced、positions、rust、developer_guide/* 等，見 `git status`）；term_gate.py 與 test_term_gate.py 亦有修改。link_check 計數 1818→1820（+2）中，本頁僅貢獻 +1（新增 execution/policies.md 連結），另 +1 歸因並行 worker 變更；兩 gate 於混合 working tree 全綠，本頁 0 findings 歸因成立。

## 8. 備註（非本工單處置）

- emulated.md 譯文仍有的 `NO_TRIGGER` 屬 `EmulationTrigger` enum（emulation 語境），與本頁 `TriggerType` 的 `None` 化無衝突；`NO_TRIGGER` 於 `TriggerType` 的移除不影響該頁。
- RELEASED 列譯文「釋放」與 glossary B 表 emulation 語境「釋出（release）」存在既存分歧（EN 該列未變，非本工單 scope）；建議後續 consistency 波次統一。
