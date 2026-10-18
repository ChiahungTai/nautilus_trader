# Receipt：developer_guide/coding_standards.md 對帳（rc7 單頁）

- 目標頁：`ai-analysis/docs-zh/developer_guide/coding_standards.md`（EN `docs/developer_guide/coding_standards.md`）
- 對齊基準：`4a842ceb46` → `55c0e82053`（EN blob `c1cbfbd46d9059effd740d5bacac1d44e2a8d705`）
- diff 規模：58+/31−（89 行 drift）；檔頭已寫入新基準＋blob
- 頁域要求：與已對齊 developer_guide 頁文體一致（design_principles／testing 先例）；adapters.md L598-607 已含同名命名規則成稿——「限定詞」「已連線的 client 就是預設」「專案擁有」「factory 直接消耗…配置包裝器（wrapper）」等表述沿其先例，避免同規則兩種譯法
- 日期：2026-10-18

## 逐節分類→處置

分類統計：A×4｜B×1｜C×5（共 10 個 EN 變更處置單元；節級就高原則已套用，未變更節另列）。

| 節 | 類 | 處置 |
| -- | -- | ---- |
| Code Style 開頭段 | A | 兩句併一句（Use the codebase…supplemented by），重譯為單句「以程式碼庫作為…再輔以下方規則」 |
| 通用格式化規則 | C | bullet 2 分號→句號；bullet 3 從「偏好拼字」擴為強制規則：`.typos.toml` 強制＋精確識別字例外保留外部 API 拼字＋排除逐字資料/產生的檔案＋`prek run typos --all-files` 命令——規則條目＋條件＋命令，全節重譯 |
| Shell 腳本 | – | EN 未變 |
| 註解慣例 | C | 第 4 點例外句重構（unless…此時… → except when…＋獨立句「對這些例外，保留連結所需的標點」）、第 6 點分號→句號——規則條目含否定詞/條件，保守認定 C，全節重譯 |
| 文件註解語氣 | A | 兩段併一段、`**Rust**` 粗體移除、should be written→Write（祈使）；語義不變，譯文隨之併段 |
| 用詞與措辭 | – | EN 未變 |
| 命名慣例 | B | 新增第 4-6 點全文翻譯：執行術語（`Execution`/`Exec` 家族）、runtime 限定詞（`Live`）、adapter factory 配置；venue 首現括注「venue（交易場所）」自門面節移至第 4 點（新首現位置） |
| 資料載入 API | – | EN 未變 |
| adapter 套件門面 | C | 首段句構重排（；→。＋Thus 獨立句「因此，runtime 與 stub 的匯出完全一致」）；keep-thin 段重構：Never add→Do not add、開放列舉（or other internals）→「內部物件」統稱＋封閉 This includes 清單、endpoint helpers→endpoint URL resolvers（端點 URL 解析器）、venue 常數例外句改 4 bullet；RUF022 句分號→句號；全節重譯 |
| 格式化 | C | 第 1 點句構重寫：建議主語從動作（you should take a new line）改為排版本身（the recommended layout uses the next logical indent）、survives 改獨立句；規則條目保守認定 C |
| 主旨列 | A | U+2011 不連字號正規化（commit‑message→commit-message ×2），語義不變；ZH 原譯已用 ASCII 連字號，無改動 |
| Conventional Commits | C | 禁令段句構重構＋刪 "ceremony"（「type 與 scope 的儀式性前綴重複了主旨已承載的資訊」→「type 與 scope 重複了主旨已經給出的資訊」）；保守認定 C 整段重譯；節首 EN 引用塊為 ZH-only 強調慣例（新舊 EN 皆無此塊，見 dg 前批），保留不動 |
| 內文 | – | EN 未變 |
| issue 引用 | A | 第 2 bullet 併句拆兩句（不要手工加上該後綴。也不要…）＋squash‑merged 連字號正規化；語義不變 |
| 譯註（zh-only） | – | 譯註 3 重整：wrapper／single source of truth／trailing comma／free function 等已入 glossary B 類者改列括注組；新增 qualifier／resolver／identifier／verbatim data／migration 表／PascalCase 處理方式 |

## C 類重譯要點（每節最易錯三件事）

- **通用格式化規則**：①拼字規則從偏好（Prefer）升級為強制（Use…enforced by `.typos.toml`），漏譯強制機制會把政策弱化回建議；②「精確識別字例外」是保留外部 API 拼字的手段（以 exact identifier 例外列點，不是放寬拼字檢查）；③排除項（逐字資料、產生的檔案）與命令 `prek run typos --all-files` 逐字核對。
- **註解慣例**：①第 4 點結構從「不得…除非…此時…」改為「不得…，例外是…。對這些例外，…」——禁止與例外的句式變了，語義未變，不可沿用舊破折號長句；②第 6 點分號改句號是兩個獨立指令（concise／favor clarity），非同一句；③第 4 點「keep the punctuation that the link needs」的標的是連結（link）不是行（line），譯「保留連結所需的標點」。
- **adapter 套件門面**：①範圍反轉——舊「絕不要把 X、Y、Z 或其他內部物件加進 `__all__`」→新「不要只為結構對等把內部物件加進 `__all__`。這包括 X、Y、Z」：統稱提前、列舉收尾，照舊譯會保留開放式列舉結構；②endpoint helpers 改稱 endpoint URL resolvers，術語變更須跟（端點輔助函式→端點 URL 解析器）；③venue 常數例外從句中列舉改 4 個 bullet（資料供應商／`blockchain`／`sandbox`／`interactive_brokers`），逐項核對；「sandbox 執行 client」順手對齊 glossary C 詞「執行客戶端」。
- **格式化**：①建議的主語從開發者動作變成排版本身（recommended layout uses the next logical indent）——照舊譯「你應該換行」會保留 EN 已改掉的動作框架；②survives（改名後仍然成立）從三連動詞尾拆為獨立句，是「排版性質」而非「做法優點」的並列項；③對齊對象仍是「下一個邏輯縮排」，與第 2 點右括號規則共用同一基準，不可譯成兩種縮排。
- **Conventional Commits**：①"ceremony"（儀式性前綴）一詞已被 EN 刪除，照舊譯會保留 EN 已棄用的評價性表述；②新句式是三個獨立短句（預設輸出該格式。但歷史無使用。type/scope 重複資訊。）——轉折節奏是論證結構，不可併回長句；③"Do NOT" 大寫強調由「**不要**」粗體承載，維持禁令強度不變。

## 新術語待辦（glossary 未收，建議裁決）

- qualifier／runtime 限定詞：adapters.md L605 先例沿用（「才保留該限定詞」）；建議隨 runtime 家族條目備查。
- resolver／endpoint URL resolver（端點 URL 解析器）：本頁為 URL 解析函式命名語境；corpus「解析器」既有用法多為 parser 語境，兩者同形，建議備查不新條。
- identifier exception／識別字（identifier）：markdown_style.md L100 先例；typos 機制語彙，建議隨 CI 語彙一併裁決。
- verbatim data（逐字資料）：typos 排除項一次性描述，建議備查。
- migration tables（migration 表）：v2 migration 文檔語境保留英文；adapters.md「遷移記錄」（tracking record）為不同語境，不混用。
- PascalCase：與 sentence case／Title Case 同族文檔風格詞，保留英文，建議隨風格語彙條目備查。

## 待分流清單

無（diff 無整節刪除或移往他頁；range 內 beaac71e00「Centralize v2 migration documentation」對本頁僅體現為命名規則中對 migration 表的提及，無內容移出）。

## 未涵蓋變更＝零聲明

`git diff 4a842ceb46..55c0e82053 -- docs/developer_guide/coding_standards.md` 全部 hunk 均已分類處置（上表 10 個 EN 變更單元），無未分類 hunk。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1835 link(s) all resolve`，exit=0（corpus 全綠）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → `[OK] term_gate: 319 strict B-pairs, 0 bare occurrences`，exit=0（corpus 0 findings，含本頁 0 findings 硬要求達成）。
- 殘留檢查：`rg '額外的準則如下|偏好美式英文|絕不要只為了結構對等|端點輔助函式|儀式性前綴|執行 client'` 對本頁 0 命中（exit=1）；`rg 'venue（交易場所）'` 僅命中 L64 命名慣例第 4 點（新首現，唯一括注）；`rg 'nautilus_trader\.(model|common)\.'` 0 命中（譯註 2 宣告複驗）；`prek run typos --all-files`／`.typos.toml`／`BinanceExecutionClientConfig`／`OkxExecType`／`HyperliquidExchangeAction`／`DatabentoHistoricalClient` 等新字面 5 行全數在頁。
- 禁跑 `--drift --en-ref` 已遵守（留給主 session commit 後統一驗）。

## 並行變更聲明

工作期間 working tree 有其他並行工單的修改（89 個條目：多個 docs-zh 頁面、`ai-analysis/glossary.md`、`ai-analysis/scripts/term_gate.py` 與 `test_term_gate.py` 本身、多份未追蹤 receipt/consistency 報告）。上述 gate 計數（1835 links／319 B-pairs）是含並行修改後的 corpus 總數；本工單只動 `ai-analysis/docs-zh/developer_guide/coding_standards.md` 與本 receipt，gate 結果若與其他 receipt 數字不同，歸因於並行變更的計數漂移。本次 term_gate 未出現 concepts/overview.md 強化學習類 finding（在飛修補已生效）。
