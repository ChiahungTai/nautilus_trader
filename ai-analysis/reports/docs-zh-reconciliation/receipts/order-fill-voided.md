# Receipt: order_fill_voided.md 對帳（W2b）

- ZH 頁：`ai-analysis/docs-zh/concepts/events/order_fill_voided.md`
- EN 頁：`docs/concepts/events/order_fill_voided.md`
- 對齊區間：`b3fab0b184..55c0e82053`（原檔頭 baseline → EP EN source pin）
- EN blob @ `55c0e82053`：`4429c91382a348cf528ecfd1c06b323f861f828c`（`git rev-parse 55c0e82053:docs/concepts/events/order_fill_voided.md`）
- diff 規模：4 hunks，+44/−30（74 行）
- 日期：2026-10-17

## 逐節分類與處置

| # | 節（EN 結構） | 分類 | 變更摘要 | 處置 |
|---|---|---|---|---|
| 1 | 標題下正文（intro） | A | 段落重排（原第 1 段拆為兩段）、every→each、remains→stays、`order‑only` 連字號正規化、"A correction" 加粗 `**correction**`——語義不變 | 譯文套用段落拆分（「`ExecutionEngine` 會將每個…」獨立成段）；「**修正**不是一筆反向的成交（fill）」加粗鏡像；remains/stays 同譯「仍然開啟」無需改。另移除譯文間殘留的 EN 原文 blockquote（編輯殘跡，內容＝正上方已譯句的舊 EN 原文，且用詞已 drift（retains→keeps））——非 EN diff 項，屬本頁清理，見「殘留」節 |
| 2 | ## Contract（含結果表＋### Adapter requirements＋### Status behavior＋admonition） | C | 五個實質變更（見下「C 類清單」）混雜 A 級 rewrap——節級就高 | 對照新 EN 全節重譯；結果表 `；`→`。`；`:::note`→`:::warning[先升級消費端，再讀取修正後的資料]`（corpus 慣例：admonition 標題中譯，如 live.md:33） |
| 3 | ## Fields | C | `causation_id` 列刪除（API/參數變更，C 從寧）；`venue_order_id` 說明連字號正規化＋intro rewrap（A） | 刪除 `causation_id` 列；其餘 16 列逐列對照 EN 核對後保留；表格補齊 `commission_voided`/`info` 兩處欄寬與反引號對齊 |
| 4 | ## Example | 無變更 | — | 未動（code sample 逐字核對一致） |
| 5 | ## Related guides | A | EN `../execution.md`→`../execution/`（路徑正規化） | ZH 該連結本就指向 `execution/index.md`，零編輯 |
| 6 | 導讀／譯註（ZH 專有節，無 EN 對映） | — | — | 導讀未動（EN 變更不影響其摘要）；譯註 3 處維護：①「運作中/重開未入 glossary」已過時→改為「working／leaves 為 C 表自然化詞對、reopen 為 B 表詞對」；②`:::note` 引用→`:::warning`；③新增「毛額（gross）」譯註 |

分類統計（節級）：A=2（正文、相關指南——後者零編輯）／B=0（新增內容併入 Contract 節級 C）／C=2（Contract、Fields）／無變更=1（Example）。

## C 類清單（實質變更點）

1. **Contract 條件句 → bullet 清單**：原「事件必須與委託身分相符、不可超過委託數量，且不可作廢非零的手續費」拆為 4 條 bullet，且「不可超過」的主詞明確化為 `voided_qty`；另增引導句「For an unapplied non-reopened correction:」。
2. **Adapter requirements 新增第 4 條**：`OrderUpdated.quantity` 須以毛額（gross）申報（含已成交數量與非重開作廢數量）；Nautilus 已自 leaves 排除非重開作廢數量，adapter 再淨額化＝扣減兩次；例外＝以 `FILLED` 結案的對帳更新（其 `quantity` 為有效 `filled_qty`）。與 EN `order_updated.md#contract`（@55c0e82053）語義互證一致（該頁 EN Contract 有完整毛額/leaves 公式/terminal reconciliation 例外）。
3. **狀態行為第 2 條 bullet 擴充**：非重開作廢數量的 leaves 排除「跨後續 `OrderUpdated` 事件保留」；leaves 推導公式 `max(quantity - filled_qty - non_reopened_voided_qty, 0)` 逐字核對（與 EN order_updated 的 code block 形同款）。
4. **`ACCEPTED` 推導條件改述**：EN 「when no effective fill remains」→「when the effective fill quantity is zero」——譯文同步「沒有有效成交存留時」→「有效成交（fill）數量為零時」。
5. **Fields 刪除 `causation_id` 列**（causation_id 移入 events/index 共通欄位表：EN index @55c0e82053 有、@b3fab0b184 無；ZH events/index.md:89 已譯——非待分流，見下）。
6. **admonition 升級**：`:::note` → `:::warning[Upgrade consumers before they read corrected data]`（標題中譯）。

### C 類重譯要點（每節最易錯三件事）

Contract 節：
- **否定詞與主詞**：「cannot decrease／cannot exceed／cannot void」三個不可的對象分別是數量修正、`voided_qty`、事件——bullet 化後主詞易錯置（事件 vs `voided_qty`）。
- **毛額/淨額方向**：EN 「inclusive of」＝quantity 變大方向；「nets it out」＝扣掉；「subtracts it twice」的「it」指非重開作廢數量（非 commission、非 leaves）——方向譯反即語義反轉。
- **例外歸屬**：「The exception is a reconciliation update that closes the order as `FILLED`」——例外修飾的是「毛額申報規則」，且該更新之 `quantity`＝有效 `filled_qty`，不是說所有對帳更新都免毛額。

Fields 節：
- **只刪不改**：`causation_id` 一列整列刪除，其餘 16 列（名稱/型別/必填/說明）逐字核對 EN——禁止順手重寫未變更列。
- **型別字串逐字**：`Money` 或 `None`、`dict[str, str]` 或 `None` 的反引號配對（本次自抓到一處漏反引號並修正）。
- **刪列的因果**：確認 EN 是「移入共通欄位」而非單純刪除（已查 events/index），避免誤留「待分流」或誤刪譯文。

## 新術語待辦

- 「毛額（gross）」：本頁首用（`OrderUpdated.quantity` 語境，相對＝把作廢數量淨額化後的淨值）。未入 glossary（禁自改），建議 B 表收錄「gross | 毛額（gross）」——EN `order_updated.md` Contract 節（尚待對帳的 ZH 頁）同詞，收錄時兩頁同批生效。
- 「淨額化（net out）」：本頁採 glossary C 表既有「淨額化」（netting 家族）自然化用法，未新增詞對。

## 待分流清單

無。EN 內容唯一「移走」項＝`causation_id` 欄位移入 events/index 共通欄位表（EN index @55c0e82053:91；ZH index:89 已譯在案），非移往未譯頁，無需「待分流」小節。

## 未涵蓋變更聲明

**未涵蓋變更＝零**：diff 區間（`b3fab0b184..55c0e82053`）內 4 個 hunk 全數處置（上表 #1–#5）；Example 節與 Fields 其餘列、Related guides 於區間內零語義變更。ZH 專有節（導讀/譯註）的 3 處維護屬一致性跟隨（glossary 狀態、admonition 引用、新術語），非 EN diff 遺漏。

## 檔頭更新

- `最後對齊` `b3fab0b184` → `55c0e82053`
- 新增 `> EN blob: 4429c91382a348cf528ecfd1c06b323f861f828c`（格式沿 pilot funding_rate_update 慣例）

## 驗證證據

| gate | 指令 | exit code | 輸出尾行 |
|---|---|---|---|
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | 0 | `[OK] link_check: 1838 link(s) all resolve` |
| term_gate（corpus 全量，本頁修正後重跑） | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 1 | `[FAIL] 4 bare B-term occurrence(s):`（4 筆全位於 `developer_guide/python.md`） |
| term_gate（收尾終跑，receipt 落盤後） | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 0 | `[OK] term_gate: 324 strict B-pairs, 0 bare occurrences` |

term_gate 附註：

- 本頁 findings＝0（硬要求達成）：首跑曾出現本頁 1 筆（譯註「作廢數量」漏 `（void）` 括注），修正後重跑即無任何 `order_fill_voided.md` 命中（`rg -c "order_fill_voided"` 0 匹配，`.agent-tmp/ofv-term-gate-2.txt`）。
- 中段重跑的 4 筆 findings 全在 `developer_guide/python.md`——該檔非本工單範圍、當時正被並行工單修改；收尾終跑時並行工單已修畢，corpus 全綠（exit 0）。歸因鏈：本頁貢獻恆為 0。
- 未跑 `--drift --en-ref`（依模板：dirty tree fail-closed，commit 後由主 session 統一驗）。

## 並行變更聲明

工作期間 working tree 另有並行工單產物（非本工單所動）：`docs-zh/concepts/backtesting/data-and-venues.md`、`docs-zh/concepts/index.md`、`docs-zh/concepts/synthetics.md`、`docs-zh/developer_guide/benchmarking.md`、`docs-zh/developer_guide/python.md`（M）＋未追蹤 receipt `concepts-index.md`、`data-and-venues.md`。gate 計數解讀：link_check 1838 links 含並行頁新增連結（全綠，無歸因問題）；term_gate 4 筆 findings 位於並行中的 `developer_guide/python.md`，計數隨並行進度變動屬預期，本頁貢獻＝0。

## 殘留

- 本工單 working tree 變更：`ai-analysis/docs-zh/concepts/events/order_fill_voided.md`＋本 receipt；未 commit（依約束）。
- 移除的 EN 原文 blockquote（原 ZH 行 18–19）：判定為編輯殘跡（與正上方譯文重複、用詞已隨 EN drift），若主 session 驗收認屬必要保留可自 git 歷史復原。
- 頁域對照已核：execution/index ZH（:501–505 重開/非重開/終態語義、:505 連本頁 `#contract` 錨點）與 events/index ZH（:74 轉移表列「修正已知成交，或對未知成交斷言終態」）與本頁新譯一致，零術語衝突。
- 相關後續（非本工單）：EN `order_updated.md` @55c0e82053 已新增 Contract 節（毛額規則全文）與 `protection_price` 欄位，ZH order_updated 頁尚對齊 `b3fab0b184`——建議列入後續波次；本頁兩處指向其 `#contract` 的連結以 EN 頁為目標，屬 corpus 既有慣例。
