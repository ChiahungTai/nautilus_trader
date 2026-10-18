# 文檔品質檢查報告（consistency 六維／flash 層）

**檔案**: `ai-analysis/docs-zh/developer_guide/shell.md`（W2b 對齊後，未 commit——工作單所述正常狀態）
**對照 EN**: `docs/developer_guide/shell.md`
**整體評分**: 95/100（🔴 0／🟡 0／🟢 6）

## 檢查基準

- 對照基準：EN `docs/developer_guide/shell.md` @ blob `361c36917661f4339b7dec3cc3a8b29ad2afcee0`（＝頁首宣告＝對齊 commit `55c0e82053`＝HEAD，見第 0 節）。
- 方法：whole-document 全文逐段對照（非 diff hunk）；六維＝自洽性／矛盾性／順序／自包含／內容精準度／Signal-Noise。
- 機械驗證：rg 抽取比對＋Python 逐字 diff（`uv run --project python --no-sync python .agent-tmp/dg_shell_check.py`，輸出重導 `.agent-tmp/dg_shell_check.out`）。
- 術語基準：`ai-analysis/glossary.md`（A 保留英文／B 中譯＋每次括注／C 自然化不括注）。

## 第 0 節：對齊宣稱機械驗證（新鮮度）

| 頁首宣稱 | 驗證命令 | 結果 |
| --- | --- | --- |
| EN blob `361c36917661f4339b7dec3cc3a8b29ad2afcee0` | `git hash-object docs/developer_guide/shell.md` | `361c36917661f4339b7dec3cc3a8b29ad2afcee0` — **一致**（exit 0） |
| 最後對齊 `55c0e82053` | `git rev-parse 55c0e82053` ＋ `git ls-tree` | commit `55c0e82053142bce3a5cba4de4221d3929c2d3bc`（exit 0）；該 commit 與 HEAD 的 EN shell.md blob 皆為 `361c3691…` — 對齊後 EN 未再變動，譯文不 stale |
| EN 檔乾淨 | `git status --porcelain -- docs/developer_guide/shell.md` | 無輸出（exit 0）— 乾淨 |

## 工單重點項結論（R5-lite 獨立對照，未抄 receipt）

| # | 重點項 | 結論 | 證據 |
| --- | --- | --- | --- |
| 1 | POSIX sh 段條件重構（「介面可能必須避免依賴，只有這類腳本才用」）對 EN 原句語義 | **PASS** | :54 vs EN :55-57：雙重情態保留——"can have a supported interface that must avoid a Bash dependency" → 「支援介面，可能本身就必須避免依賴 Bash」（可能＝can、必須＝must 皆在）；主語反轉句 "Use POSIX `sh` only for such scripts" → 「只有這類腳本才使用 POSIX `sh`」限制方向等值（限制的是「誰可用 POSIX sh」非「何時該用」）；後兩句（`/bin/sh` 下測試／語法簡單不足證明相容）逐義對應。與 :12（呼叫端安裝面）、:48（呼叫端需求面）互證相容——EN 本身即三個互補角度，非頁內矛盾 |
| 2 | Make/GHA 整合節條件前置＋示例句獨立的結構與 EN 一致 | **PASS（附註）** | 條件前置保留：「當腳本同時也是本地命令時…」（:141 = EN :179 "If the script is also a local command"）；Make 段示例句（:137 `check-generated-drift`）與 EN :172-173 同為獨立句。**附註**：GHA 段示例併入首句尾「，例如 `$GITHUB_OUTPUT` 與 `$GITHUB_ENV`」，EN :179-180 為獨立句 "Examples include…"——結構偏離、語義等值，列 🟢。後半許可條件（「在該整合就是其明示用途時」= EN :180-181 "when that integration is its stated purpose"）方向一致 |
| 3 | suppressions 段否定重構（code does not make the constraint clear）語義方向 | **PASS** | :156 vs EN :201-202：否定條件未翻轉——"If the code does not make the constraint clear" → 「若程式碼本身呈現不出該限制」（否定），後果 "add a reason nearby" → 「就在附近加註原因」；首句 "narrowest applicable line" → 「適用的最窄一行」保留最窄化要求；末句目的子句前移（「不要為了讓單一腳本安靜，就在整個 repo 停用」= "Do not disable a check for the whole repository to silence one script"）方向等值 |
| 4 | 譯註 4 glossary 現況宣稱（4B＋4C＋2 待裁決）逐詞核實 | **PASS** | B 表（`## B. 中譯＋每次括注` :48-368）：wrapper :262「包裝器（wrapper）」、process substitution :263、cache busting :264、companion test :288 — 4/4 命中且譯名與本頁用法一致；C 表（:369 起）：回歸/regression :407、啟動程序/bootstrap :408、可攜性/portability＋機密/secret :409 — 4/4；A 表 production :34（保留英文，:169「production 程式碼」確為保留形）；待裁決二詞 `rg 'canonical path|suppression|標準路徑|抑制' glossary.md` → 0 命中（exit 1）— 「仍未登錄」宣稱屬實 |

## 六維檢查結果

### 1. 自洽性 (Self-Consistency) ⚠️（僅 🟢 級）

- 🔴／🟡 無。
- 🟢 EN "caller" 一詞兩譯並存：呼叫端 ×5（:12、:33、:48、:62、:70）／呼叫者 ×10 行（:50、:60、:85、:116、:123、:125、:130、:175、:186、:194），無譯註聲明分工；且平行結構譯名不一——:12（呼叫端，EN :4 "a supported caller"）vs :60（呼叫者，EN :65 "its callers run"），兩處同為「腳本支援環境意義上的 caller」。glossary 無 caller 詞條（rg 0 命中），建議統一或登錄。
- 🟢 待裁決二詞括注形式不一致：suppression 括注（:156「抑制（suppression）」，B 風格）、canonical path 不括注（:81「標準路徑」，C 風格）——裁決定表後需回補一致。
- 通過面：B 表四詞「每次括注」全頁落實（wrapper :54、:164×2；process substitution :52；cache busting :83；companion test :8、:162、:166）；C 表四詞全頁裸譯（可攜性 :8/:58/:145/:185、機密 :22/:35/:120/:187、回歸 :96/:162、啟動程序 :54）；shell／腳本語彙全頁一致（「指令稿／腳本稿」probe 0 命中）；「直譯器」一致（:45、:50、:137）；「可被 source」用法與譯註 2 宣稱相符（:43、:123、:125）。

### 2. 矛盾性 (Contradiction) ✅

- 全頁無互相矛盾陳述。易生疑義處均相容：
  - POSIX sh 使用條件三處互證（:12 呼叫端無法依賴 Bash 已安裝／:48 表「確實需要在沒有 Bash 的環境執行」／:54 介面必須避免依賴）——安裝面、需求面、介面面同一限制的三個角度。
  - :62 Bash 3.2 語言下限 vs :70 CI-only 腳本可用較新版本——後者有明確條件（每個 workflow 呼叫端保證該環境），互補不衝突。
  - :50 保留 shebang vs :154 ShellCheck 依 shebang 選語言——後者正是前者的理由，互證。
  - Make/GHA 整合：:35（運算式／權限／機密／runner 留 workflow）與 :137-139（target 依賴／建置變數／並行上限留 Makefile、`TARGET_DIR` 與 matrix 條件屬 build workflow）與 :141（GitHub 專屬輸出檔留邊界、明示用途例外）邊界一致；:139 示例（`check-generated-drift.bash`）與 :137 示例同一腳本，相互支撐。
  - :158「這些檢查補足 ShellCheck。它們無法取代執行時測試」與 :162 測試節要求相容。

### 3. 順序 (Order/Structure) ✅

- `rg '^#{2,4} '` 機械抽取：EN 9 個 H2＋1 個 H3（When to write a script→…→Review checklist，H3 System utilities 僅在 Define the portability target 之下）與 ZH 9 H2＋1 H3（何時撰寫腳本→…→審查檢查清單，H3 系統工具）一一同序；ZH 僅加掛 corpus 標準包裝（頁首 導讀／正文、頁尾 譯註），與 testing.md／rust.md 同構。
- `:::` directive：兩檔皆 0（rg exit 1）。
- 段落級順序忠實：Place and name scripts 的 4＋2 bullet 分組（含組間空行）照 EN :107-116 保留；Structure 節末 `main` 定義順序清單保留 EN 的 `1./1./1.` 重複編號形式；Review checklist 7 bullets 一一對應。
- 樣式觀察（非缺陷）：ZH 內文 H2 純中文無 EN 括注——corpus 內 rust.md、coding_standards.md 同款（testing.md 為雙語括注款），corpus 本身兩式並存，本頁內部一致。

### 4. 自包含 (Self-Contained) ✅

- 頁首三連結全數解析（自 `ai-analysis/docs-zh/developer_guide/` 出發）：`../../../docs/developer_guide/shell.md` → repo `docs/developer_guide/shell.md`（存在）；`../../glossary.md` → `ai-analysis/glossary.md`（存在）；`../../README.md` → `ai-analysis/README.md`（存在，:208 有 shell 列行：EN docs 連結＋譯文連結雙向正確）。
- 同頁錨點：本頁未使用 `#anchor`；跨頁錨點：無。
- 對外 URL：兩檔 `https?://` 皆 0——無外部連結完整性風險。

### 5. 內容精準度 (Accuracy) ✅

- Fenced code blocks：EN/ZH 各 2 個，Python 逐行 list 比對 → 2/2 IDENTICAL（writer「2/2 逐字」宣稱複驗成立）。
- Inline code spans（fence 外全文）：EN 61 unique／82 total，ZH 缺漏 0；ZH 多出 9 項全數歸因頁首宣告與譯註（`.`、`source` 各 1＝譯註 1/2；`55c0e82053`、blob hash＝頁首；`pipefail`、`shfmt` +2＝導讀/譯註；`scripts/`、`scripts/ci/`、`.pre-commit-hooks/` 各 +1＝導讀 :8 重列）——非譯文漂移。writer 稱「39 token 對帳」：receipt 未隨 repo（`fd receipt` 無命中），39 這個口徑無法逐條復原，但本次以更強的全量 span 對帳（61 unique、0 缺漏）覆蓋該宣稱。
- 表格：4 表列數逐一相同（5/4/5/8）；命令與 flag 逐字正確（由 span 全量對帳覆蓋：`sed -i ''`、`stat -c '%s'`、`stat -f '%z'`、`shasum -a 256`、`readlink -f`、`grep -P`、`grep -E`、`date +%N`、`${{ github.ref }}`、`set -euo pipefail`、`set -eu`、`mktemp -d`、`make test-scripts`、`prek run shfmt/shellcheck --files scripts/ci/test-wheel.bash`、`check-generated-drift`、`$GITHUB_OUTPUT`/`$GITHUB_ENV`、`TARGET_DIR`、`${BASH_SOURCE[0]}`、`test-<script-name>.bash/.sh`、`check_*`/`test_check_*` 等）。
- bullet/清單結構：頂層 bullet EN=31＝ZH=31；ordered items EN=3（`main` 順序清單）＝ZH 正文 3＋譯註 4。
- 舊句式殘留：writer 稱 11 條舊句式 0 命中——receipt 未隨附無法逐條核對，抽驗 5 條自構 probe（見機械證據）全 0 命中，含指定之「因為」shebang 舊句與 POSIX sh 舊條件句構；全頁「因為」僅 :62（= EN :68 "because it is available on supported macOS systems"，EN 原生 because）、「因此」僅 :56/:110/:154（皆 = EN "so"），無譯文自加的因果連接詞殘留。

### 6. Signal/Noise Ratio ✅（僅 🟢 級）

- 高訊號：導讀（頁面定位＋適用範圍）、譯註 1（生態詞保留決策）、譯註 2（sourceable 譯法界定）、譯註 4（10 詞 glossary 對帳全記錄，可審計）。
- 2 處 EN blockquote（:37、:177）＋中譯為 corpus 保留 EN 規範句慣例（與 dg-testing 報告 :61 所記同源），屬可接受冗餘。
- 🟢 譯註 3「本頁無 v1 深 import 殘留」對 shell 頁為空集合宣稱（本頁不可能有 Python import）——訊號價值低，若為模板統一性可保留。
- 表格與命令區塊為上游鏡像，是本頁功能（shell 慣例總論）必要內容；無填充段落。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟢 | 結構 | :141 | GHA 整合段示例併入首句（「，例如 `$GITHUB_OUTPUT` 與 `$GITHUB_ENV`」），EN :179-180 為獨立句 "Examples include…"；R5-lite 2「示例句獨立」子項偏離，語義等值 |
| 🟢 | 自洽 | :12 等 | EN "caller" 兩譯並存：呼叫端 ×5／呼叫者 ×10 行，平行結構譯名不一（:12 vs :60），無譯註聲明、glossary 無詞條 |
| 🟢 | 自洽 | :81、:156 | 待裁決二詞括注形式不一致：抑制（suppression）括注／標準路徑（canonical path）不括注；裁決定表後需回補 |
| 🟢 | 精準 | :162 | EN :209 "a companion shell test" 譯「配套測試（companion test）」丟失 shell 修飾詞（glossary B 詞條即 companion test，影響微小；:166 EN 本為 "Each companion test" 無此問題） |
| 🟢 | 表達 | :115 | 「而非組命令字串」壓縮 EN :138-139 "instead of building a command string" 的動詞（組＝組合），初讀易卡；可改「組合命令字串」 |
| 🟢 | Noise | :195 | 譯註 3 深 import 宣稱對 shell 頁為空集合，訊號價值低（模板統一性可保留） |

## 改善建議

1. :141 示例拆回獨立句：「…留在 workflow 邊界。例如 `$GITHUB_OUTPUT` 與 `$GITHUB_ENV`。」與 EN :179-180 句界對齊。
2. 統一 caller 譯名（建議全頁「呼叫端」或全頁「呼叫者」），或於譯註聲明分工規則／登錄 glossary。
3. canonical path／suppression 裁決後回補：若列 B 則 :81 補「標準路徑（canonical path）」；若列 C 則 :156 去括注。
4. 可選：:162 改「配套 shell 測試（companion test）」或「配套測試」加註一次 shell 範圍；:115 改「組合命令字串」；譯註 3 可留可刪。

## 機械驗證證據

| 項目 | 命令／方法 | 結果 |
| --- | --- | --- |
| EN blob | `git hash-object docs/developer_guide/shell.md` | `361c36917661f4339b7dec3cc3a8b29ad2afcee0` ＝頁首宣告（exit 0） |
| 對齊 commit | `git rev-parse 55c0e82053`＋`git ls-tree 55c0e82053/HEAD -- <EN path>` | commit 存在；兩處 blob 皆 `361c3691…`（exit 0） |
| EN 乾淨 | `git status --porcelain -- docs/developer_guide/shell.md` | 無輸出（exit 0） |
| Fenced blocks | Python 逐行比對（`.agent-tmp/dg_shell_check.py`） | EN=2／ZH=2，block 1、block 2 皆 IDENTICAL（exit 0） |
| Inline spans | 同上（fence 外反引號 span 計數比對） | EN 61 unique／82 total，缺漏 0；ZH +9 全歸因頁首/導讀/譯註 |
| 表格列數 | 同上 | EN{5,4,5,8}＝ZH{5,4,5,8} |
| bullet／ordered／blockquote | 同上 | bullet 31=31；ordered EN 3＝ZH 正文 3（+譯註 4）；blockquote EN 0／ZH 4（2 頁首＋2 corpus 慣例句） |
| 外部 URL／`:::` | `rg 'https?://'`、`rg ':::'` 兩檔 | 皆 0 命中 |
| 舊句式 probe ×5 | `rg`（詳下） | 全 0 命中（各 exit 1） |
| glossary 對帳 | `rg 'wrapper\|process substitution\|cache busting\|companion test\|portability\|secret\|regression\|bootstrap\|production' ai-analysis/glossary.md` | B :262/:263/:264/:288、C :407/:408/:409、A :34 — 4B＋4C＋A(production) 全命中；`rg 'canonical path\|suppression\|標準路徑\|抑制'` → 0 命中（exit 1，待裁決屬實） |
| README 索引 | `rg -i 'shell' ai-analysis/README.md` | :208 shell 列行（docs＋譯文連結） |

舊句式 probe 明細（5 條，均 0 命中）：① shebang-因為舊句 `保留 shebang，因為|因為工具與|因為.*辨識直譯器`；② POSIX sh 舊條件句構 `如果.*介面|介面.*，就使用|當.*介面必須`；③ Bash 偏好-因為舊句 `偏好 Bash，因為|因為 repo|因為儲存庫`；④ scripts/ci-因為舊句 `因為 CI|Linux 專屬，因為`；⑤ 舊詞彙／口語句式 `腳本稿|指令稿|的話|來說|假如`。輔證：全頁 因為 僅 :62、因此 僅 :56/:110/:154，四處逐一對上 EN because/so，無譯文自加因果詞。

_檢查層級：L1 靜態全文＋機械字串比對；產出時間：2026-10-18；檢查範圍：單檔內部一致性＋與 EN 之結構／逐字對照（flash 層）。_

_READ-ONLY 聲明：本次檢查僅產出本報告檔，未修改任何頁面／glossary／README；working tree 其他頁的並行未提交變更未檢查、未觸碰。_
