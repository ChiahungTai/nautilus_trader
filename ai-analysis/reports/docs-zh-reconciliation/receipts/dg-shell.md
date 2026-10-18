# Receipt：developer_guide/shell.md 對帳

- 目標頁：`ai-analysis/docs-zh/developer_guide/shell.md`（EN `docs/developer_guide/shell.md`）
- 對齊基準：`4a842ceb46` → `55c0e82053`（EN blob `361c36917661f4339b7dec3cc3a8b29ad2afcee0`，已寫入檔頭）
- drift：48+/45−（93 行）；EN 238 行，zh 196 行（工作樹變更 20+/12−）
- 頁域重點：本輪 EN 變更全屬編輯性重構——非斷行連字號（U+2011）全面正規化為 ASCII 連字號、多處因果／條件子句拆句與前置、兩處結構轉換（多函式組織行文→3 步編號清單、領域級套件句拆為獨立段落）；無語義事實變更、無新增節、無內容移頁
- 處置原則：條件／否定／句序重構 hunk 從寧認 C（POSIX sh 段條件、GitHub 輸出檔段條件前置、suppressions 段否定重構）；命令與 code sample 逐字核對

## 逐節分類→處置表

| 節 | 分類 | 處置 |
|----|------|------|
| 導讀（zh 自有） | — | 無需更動（頁面章節結構與主題未變） |
| 正文開頭兩段 | 無 diff | 零改動 |
| 何時撰寫腳本 | A | 僅表格連字號正規化（Multi‑step／Non‑trivial），譯文無對應差異，no-op |
| 選擇 shell 與副檔名 | C | 整節重譯：①shebang 段 because 子句拆為獨立句，譯文移除「因為」；②POSIX sh 段條件主語反轉——「只有當避免依賴 Bash 是介面一部分時才用」→「小型啟動程序或包裝器（wrapper）腳本的支援介面可能本身就必須避免依賴 Bash，只有這類腳本才使用」；③`/bin/sh` 測試句分號拆句（；→。） |
| 定義可攜性目標 | A | 表格與引號段連字號 no-op；LF 行尾段分號拆句（「儲存文字；不要加入」→「儲存文字。不要加入」） |
| 腳本擺放與命名 | A | 連字號 no-op（workflow‑specific／pre‑commit／component‑specific／kebab‑case） |
| 可靠執行的腳本結構 | B | 子程序執行句拆句（；→。）；「多函式組織」行文段改 3 步編號清單（照 EN `1.`×3 樣式，導語「腳本需要多個函式時：」→「若腳本需要多個函式：」） |
| 與 Make 及 GitHub Actions 整合 | C | 整節重譯：GitHub 專屬輸出檔段條件前置（when→If 開頭）＋「這類（such as）」列舉改獨立示例句（Examples include→「例如」承接）；前兩段（Make target、build workflow）EN 未變，重譯後收斂同文；`$GITHUB_OUTPUT`／`$GITHUB_ENV` 逐字保留 |
| 格式化與 lint | C | 整節重譯：suppressions 段否定／條件重構（「限制無法從程式碼看出時」→「若程式碼本身呈現不出該限制」）且「不要停用」拆為獨立句；補足段拆句（「，但無法取代」→「。它們無法取代」）；code block（prek×2）逐字不變 |
| 測試行為 | B | 首段句序調整（For logic…add→「對…加上」，語義不變）；領域級套件句拆為獨立段落（EN 一段→兩段，段內分號→句號）；「不可用時要失敗」bullet 分號拆句（；→。） |
| 審查檢查清單 | 無 diff | 零改動 |
| 譯註（zh 自有） | — | 譯註 4 改寫：wrapper／process substitution／cache busting／companion test 已登錄 glossary B 表（每次括注）、portability／secret／regression／bootstrap 已登錄 C 表（自然化）——原註「未登錄待裁決」狀態已過時；canonical path／suppression 仍未登錄（見新術語待辦） |

分類統計：A 機械 3 節（其中 2 節 no-op：純 EN 連字號正規化）｜B 結構轉換 2 節（編號清單、段落拆分）｜C 整節重譯 3 節｜無 diff 2 節＋zh 自有 2 處。

## C 類重譯要點（每節最易錯三件事）

1. **選擇 shell 與副檔名**：POSIX sh 段新邏輯是「小型啟動程序或包裝器（wrapper）腳本的支援介面**可能本身就必須避免** Bash 依賴→只有這類腳本才用 POSIX `sh`」——與舊版等價但主語反轉，逐字套舊譯會變成錯誤的條件方向；shebang 段 EN 已刪因果連接詞（because 子句→獨立句），譯文不可保留「因為」；bootstrap 是 glossary C 詞**不括注**、wrapper 是 B 詞**每次括注**，同段兩詞處理不同。
2. **與 Make 及 GitHub Actions 整合**：第三段條件已前置（「當腳本同時也是本地命令時」開頭），`$GITHUB_OUTPUT`／`$GITHUB_ENV` 由修飾列舉改為獨立示例句——變數名逐字保留；「專門為 GitHub Actions 而設的腳本，在該整合就是其明示用途時，可以寫入這些檔案」的許可語氣（may）不可譯成義務。
3. **格式化與 lint**：suppressions 段否定重構「If the code does not make the constraint clear」＝從程式碼端出發的否定（程式碼呈現不出限制），不是限制端（限制看不出）；「Do not disable…」已拆獨立句，譯文用句號斷開；「補足 ShellCheck。它們無法取代執行時測試」兩句斷開（EN 分號→句號），主詞「它們」指前句檢查。

## 新術語待辦（glossary 未收，待裁決）

- canonical path → 標準路徑——系統工具表列名（前次處理沿用，表列名語境未括注）；建議 glossary 收錄時與 C 表「標準基準測試（canonical benchmark）」家族一併考量
- suppression → 抑制（suppression）——ShellCheck 語境，首現括注（B 式處理）；glossary 未收

## 待分流清單

無（EN 本輪無內容移往他頁；diff 僅就地改寫）。

## 未涵蓋變更＝零聲明

`git diff 4a842ceb46..55c0e82053 -- docs/developer_guide/shell.md` 的全部 hunks 皆已分類處置（上表 12 列）；無遺漏 hunk。連字號正規化（Multi‑step、Non‑trivial、function‑local、CI‑only、platform‑specific、Linux‑only、In‑place、SHA‑256、case‑sensitive、repository‑relative、workflow‑specific、pre‑commit、component‑specific、kebab‑case、machine‑readable、side‑effect、platform‑sensitive）屬 A 類 no-op——譯文為中文，無對應非斷行連字號文字。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0：`[OK] link_check: 1835 link(s) all resolve`（corpus 全綠）
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit 1，**本頁 0 findings（硬要求達成）**；corpus 唯一剩餘 finding 在 `concepts/overview.md`（並行 worker 變更中頁面，非本頁）
- 機械補充驗證（本工單自加）：code block 逐字比對 EN/ZH → 2/2 identical；heading 骨架 → EN 11 個層級 `[1,2,2,2,3,2,2,2,2,2,2]` 與 ZH 對應一致（ZH 另有自有 導讀／正文／譯註 共 14）；舊句式殘留掃描 11 條（「因為工具與直接呼叫者」「才為小型啟動程序」「；語法簡單」「；不要加入平台特定」「；只有呼叫者必須共享」「腳本需要多個函式時：」「留在 workflow 邊界。若與」「；不要為了讓單一腳本」「，但無法取代執行時測試」「副作用。領域級測試套件」「；以「通過」收場」）→ 全 0 命中；inline token 對帳（39 個命令／flag／路徑 token）→ 僅 3 個 +1 差異且全數歸因 ZH 自有 導讀／譯註（`scripts/ci/`、`.pre-commit-hooks/`、`pipefail` 各 1 次），EN 正文出現全有 ZH 對應
- term_gate 首輪曾報本頁 1 finding（譯註誤用裸 B 詞「對帳」），改述為「本頁 receipt」後複歸 0——本頁最終態 0 findings
- 未跑 `--drift --en-ref`（依工單禁跑；commit 後由主 session 統一驗）

## 並行變更聲明

工作期間 `ai-analysis/docs-zh/` 下大量檔案由其他 worker 修改中（git status 所見 concepts/ 下 20+ 檔：actors.md、adapters.md、architecture.md、backtesting/ 三檔、cache.md、continuous_futures.md、custom_data.md、events/、instruments/、logging.md、options.md、order_book.md、orders/、overview.md 等；本工單僅改 `developer_guide/shell.md` 與本 receipt）。term_gate 跑訪期間本頁 finding 1→0（自行修復譯註裸 B 詞），corpus 剩餘 1 finding（`concepts/overview.md`「強化」）歸因並行 worker 頁面，非本頁。
