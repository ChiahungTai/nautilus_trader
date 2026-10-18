# Receipt：developer_guide/markdown_style.md 對帳（W2b 尾段單頁）

- 目標頁：`ai-analysis/docs-zh/developer_guide/markdown_style.md`（EN `docs/developer_guide/markdown_style.md`）
- 對齊基準：`4a842ceb46` → `55c0e82053`（EN blob `40ca61290ced8ea6c67e95125a8903e0e371aa07`）
- diff 規模：62+/20−（82 行 drift）；檔頭已寫入新基準＋blob
- 頁域要求：文檔 markdown 樣式規範——樣式規則變更屬控制面，C 類從寧（節級混合 A+C 一律就高整節按 C 重譯）
- 日期：2026-10-17

## 逐節分類→處置

分類統計：A×0｜B×2｜C×9（共 11 個 EN 變更處置單元；本波 drift 全數落在語義改寫與新增節，無純機械 hunk）。未變更節×6 另列。

| 節 | 類 | 處置 |
| -- | -- | ---- |
| 導讀（zh-only） | C 隨動 | EN 正文刪除 AgentSkills 自述（maintained source 句移除）；導讀首句改為「副本須與維護來源逐位元組一致」並補一句三級要求層級概述；「Agent 編輯 Markdown 時的指引」隨節名改「編輯 Markdown 的指引」 |
| 正文開頭段 | C | 三句縮兩句：刪 AgentSkills 維護來源句、byte-for-byte 併入第二句（「副本必須與維護來源逐位元組相同」），全段重譯 |
| Requirement levels（新節） | B | 全節翻譯：三層級定義（必要／偏好／過渡）＋ may/allowed 許可語義段；層級標籤全數括注 |
| 語言與擴充 | – | EN 未變（「渲染器元件」譯名沿用） |
| 強制機制 | – | EN 未變；節尾兩行英文 blockquote 為既有「金句引文」慣例（positions.md 譯註同型），非 drift，保留不動 |
| 標題 | – | EN 未變 |
| 段落與換行 | C | 第 3-4 點從祈使（Treat／Break）改 Prefer 語式（要求層級降級），全節重譯 |
| 清單 | C | 第 3 點加 **Transitional:** 標籤（要求層級變更）；節內混合 A+C 就高，全節重譯 |
| Admonitions（新節） | B | 全節翻譯：6 條規則＋GitHub alert（`> [!WARNING]`）與可攜後備（`> **Warning:**`）兩範例逐字核對 |
| 表格 | C | 第 7 點 Left-align→Prefer left-aligned；就高，全節重譯 |
| 程式碼 | C | 第 2 點加 **Transitional:** 標籤；就高，全節重譯 |
| 強調 | – | EN 未變 |
| 主題分隔線 | – | EN 未變 |
| 連結與圖片 | C | 第 2-3 點併為一條 Prefer 語式；就高，全節重譯；第 5 點句尾懸置的「（reference-style link / inline link / alt text）」括注殘留隨 C 重譯清掉（alt text 括注留於首現） |
| HTML | – | EN 未變 |
| 檔案 | C | 第 4 點擴充：加「也不要以行尾空格製造 Markdown 硬換行（hard line break）」；就高，全節重譯 |
| Editing guidance（原 Agent guidance） | C | 標題改名＋When generating→creating（「產生」→「建立」）；6 條 bullet EN 未變，逐條複核後保留原譯 |
| Transitional adoption（原 Adoption state） | C | 標題改名＋「適用於新增或大幅編輯的內容」改「屬於過渡規則」；全節重譯 |
| 譯註（zh-only） | 隨動 | 譯註 3 增補本次新詞處理（hard line break／GitHub alert／blockquote／Required-Preferred-Transitional）；admonition 標注已入 glossary B |

## C 類重譯要點（每節最易錯三件事）

- **正文開頭段**：①AgentSkills 自述已被 EN 刪除——照舊譯會保留已撤回的出處宣告（導讀同時清掉「是 AgentSkills 標準的逐位元組一致副本」句）；②「byte-for-byte identical to the maintained source」的比對對象從「repository copies 之間」改為「副本對維護來源」；③清理後本頁（含導讀、譯註）與全 corpus 均無 AgentSkills 殘留。
- **段落與換行／表格／連結與圖片**：①Use/Treat→Prefer 是要求層級降級（不影響 conformance），照舊譯「將…視為」「使用」會把偏好升回強制；②「100-120 字元」「一到三個單字」等數字逐字核對未變；③連結節兩 bullet 併一條後，inline link／reference-style link 括注各自保留在其術語上，不可因併句掉一個。
- **清單／程式碼（Transitional 標籤）**：①標籤**過渡（Transitional）：**是規則強度宣告，須置於 bullet 首位粗體，不可譯成一般描述；②標籤後主句語義未變（`1.` 標記／fence 語言標示），逐字沿用原譯僅加標籤；③「Transitional applies when added or substantially edited」的適用範圍由要求層級節定義，兩處用語須一致（大幅編輯）。
- **檔案**：①新句子是雙重禁止（不要留下行尾空白＋不要以行尾空格製造硬換行），漏後半會漏掉 Markdown 硬換行（hard line break）禁令；②hard line break 為 Markdown 規格詞，首現括注；③前 3 點（UTF-8／LF／單一換行符）EN 未變。
- **Editing guidance／Transitional adoption**：①兩個節名都是控制面改名（Agent guidance→Editing guidance；Adoption state→Transitional adoption），舊節名殘留＝錯誤；②「are transitional rules」呼應要求層級機制，譯「屬於過渡規則」而非沿用「適用於新增或大幅編輯的內容」舊表述；③ MD003 強制／MD029、MD040 停用的狀態描述逐字核對未變。
- **要求層級（B 但屬定義節，從寧處理）**：①三層級的判定語義互斥且全頁規則依此解讀——Required 界定含「無限定詞祈使句或 must」、Preferred 明示「不影響符合規範（conformance）」、Transitional 明示「既有實例可保留」，漏任何半句都會改變控制面判定；②may/allowed 段是「許可非義務」＋「限制條件屬必要（Required）」的雙向界定，不可譯成建議語氣；③層級標籤在清單／程式碼節以粗體標籤形式回用，全頁譯名必須同形（必要／偏好／過渡）。

## 新術語待辦（glossary 未收，建議裁決）

- Required／Preferred／Transitional（必要／偏好／過渡）：本頁要求層級機制的三個控制面標籤，全頁逐處括注；docs-zh 其他頁暫無使用者，建議隨文檔風格語彙備查。
- hard line break（硬換行）：Markdown 規格詞，本次首現括注，建議備查。
- GitHub alert／blockquote：生態詞保留英文（docs.md、networking.md 譯註先例），建議隨文檔風格語彙一併裁決。
- admonition（提示區塊）已入 glossary B 表，本次直接依 B 類逐處括注，非待辦。

## 待分流清單

無（diff 無整節刪除或移往他頁；AgentSkills 自述句為 EN 主動刪除而非搬移——本頁清零後 `rg "AgentSkills"` 對 zh corpus 與 EN docs 均 0 命中，譯註歷史記錄亦未保留該詞）。

## 未涵蓋變更＝零聲明

`git diff 4a842ceb46..55c0e82053 -- docs/developer_guide/markdown_style.md`（62+/20−）全部 hunk 均已分類處置（上表 11 個 EN 變更單元＋6 個未變節），無未分類 hunk。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1835 link(s) all resolve`，exit=0（corpus 全綠）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → `[OK] term_gate: 319 strict B-pairs, 0 bare occurrences`，exit=0（corpus 0 findings，含本頁 0 findings 硬要求達成）。
- 殘留檢查：`rg "軟性行長|預設使用行內連結|## Agent 指引|## 採用狀態|AgentSkills|適用於新增或大幅編輯的內容"` 對本頁 0 命中（exit=1）；`rg "nautilus_trader\.(model|common)\."` 0 命中（譯註 2 宣告複驗）。
- 新字面計數：`過渡（Transitional）` 4 行（導讀／要求層級／清單／程式碼）、`提示區塊（admonition）` 4 行（皆帶括注，gate 0 bare 背書）；`MD003|MD029|MD040|MD060|100-120|NOTE|TIP|IMPORTANT|CAUTION|[!WARNING]|**Warning:**` 合計 8 行全數在頁；檔頭 `55c0e82053`＋EN blob `40ca61290ced8ea6c67e95125a8903e0e371aa07` 已寫入。
- 禁跑 `--drift --en-ref` 已遵守（留給主 session commit 後統一驗）。

## 並行變更聲明

工作期間 working tree 有其他並行工單修改（`ai-analysis/docs-zh/concepts/backtesting/apis-and-runs.md`、`bar-execution.md`、`fill-models.md`、`developer_guide/test_datasets.md`——後三者於本工單進行中先後出現）。上述 gate 計數（1835 links／319 B-pairs）為含並行修改後的 corpus 總數；本工單只動 `ai-analysis/docs-zh/developer_guide/markdown_style.md` 與本 receipt，gate 數字若與其他 receipt 有差，歸因於並行變更的計數漂移。

## 模板反饋

無（單頁全流程適用良好）。備註一點供派工者參考：本波 EN 變更主軸是「要求層級機制引入＋既有規則降級標注」，11 個變更單元全部落在 B/C、A×0——控制面頁 drift 分類就高原則下 A 類缺位屬預期形態，非分類遺漏。
