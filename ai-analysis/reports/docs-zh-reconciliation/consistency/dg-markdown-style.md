# Consistency 六維單檔檢查：developer_guide/markdown_style.md

- ZH 頁：`ai-analysis/docs-zh/developer_guide/markdown_style.md`（全文 200 行完整讀取，非僅 diff）
- EN 對照：`docs/developer_guide/markdown_style.md`（218 行）
- 對齊基準：檔頭 `55c0e82053` · EN blob `40ca61290ced8ea6c67e95125a8903e0e371aa07`（`git hash-object` 實測＝檔頭聲明，**fresh**）
- 檢查日期：2026-10-17 · 依 receipt `receipts/dg-markdown-style.md`（本報告命名沿用 receipts 之 dg- 前綴慣例）

## 總評

**9.6 / 10 — Gate PASS（0 🔴 / 0 🟡 / 1 🟢）**

工單重點三項全數過關：(1) 要求層級三級定義（L20-22）自洽——全文標籤使用與定義完全對位；(2) Transitional 標籤與採用節（L192-194）一一對應，且已對 repo 實際 lint 配置機械複驗（MD003 啟用、MD029/MD040 停用屬實）；(3) admonitions 六規則與 EN 逐條對位。6 個 markdown code block 與 EN 逐位元組相同（difflib 0 差異）。

## 六維小節

### 1. 自洽性（10/10）

三級層級定義 ↔ 正文規則標籤逐類對位：

| 層級 | 定義（L20-22） | 正文使用核對 |
| --- | --- | --- |
| 必要（Required） | 無限定祈使句／"must" | 全文 25+ 條「使用／不要／遵循」祈使句規則，無一誤標 |
| 偏好（Preferred） | "Prefer" 表述、不影響 conformance | L62-64 行長、L63-64 斷行、L114 對齊、L163-164 連結、L170 HTML——共 5 處皆以「偏好」起頭 ✓ |
| 過渡（Transitional） | 新增/大幅編輯時適用＋標示 | 全文恰 2 處：L70（有序清單重複 `1.`）、L130（fence 標語言）✓ |

「"may"/"allowed" 授予有界許可、限制條件屬必要」（L24）在 L47「可使用有記錄的排除項目」得到正確實踐——許可句式＋條件限定（「有記錄的」）。

### 2. 矛盾性（10/10）

- Transitional 兩規則 ↔ 過渡採用節（L194）閉環：`MD029` ↔ L70 重複 `1.` 規則、`MD040` ↔ L130 fence 語言規則、`MD003` ↔ L51 ATX 規則（必要級）——三組映射無錯配。
- 採用節宣稱已對實際配置機械複驗：`.markdownlint.jsonc:2` `"default": false`（全部規則預設停用）＋`:6` `MD003` 明確啟用；`MD029`/`MD040` 未出現於配置＝停用——**「MD029 與 MD040 保持停用」屬實**。
- L87-88 admonition 規則鏈（有記錄且渲染 → GitHub alert；否則可攜 blockquote）與本頁自身實踐一致：兩個金句 blockquote（L43/L45）屬 corpus 慣例而非 admonition 宣告，不與「只使用有記錄語法」衝突（其標示對象是 repo 受此文規範的 EN 文檔，非本翻譯集）。
- `normalize markdown table padding` hook 宣稱（L113）實存：`.pre-commit-config.yaml:562`。

### 3. 順序（10/10）

H2 結構與 EN 一一映射（要求層級 → 語言與擴充 → 強制機制 → 標題 → 段落 → 清單 → 提示區塊 → 表格 → 程式碼 → 強調 → 主題分隔線 → 連結與圖片 → HTML → 檔案 → 編輯指引 → 過渡採用），無跳級。EN 無 H3，ZH 亦無——層級全同。

### 4. 自包含（10/10）

- 檔頭三連結實存；規格書外連（CommonMark/GFM）為參考資料引用，L33 明確「不是例行前置要求」。
- `MD003`/`MD029`/`MD040`/`MD060` 規則代碼、`.markdownlint.jsonc`、pre-commit hook 名稱均可在 repo 內對到實體（見上）；corpus `link_check.py` 1835 links all resolve、`term_gate.py` 319 B-pairs 0 bare，exit 0。
- 導讀 L8 的分工宣稱（coding_standards 管程式碼與 commit）屬實：`docs/developer_guide/coding_standards.md:147` `## Commit messages`。

### 5. 內容精準度（10/10）

- 6 個 markdown code block（清單範例、alert、可攜後備、表格、rust fence、分隔線）與 EN 逐位元組相同。
- 規則代碼語義抽查：MD060「檢查 pipe 對齊但不管格子內容」（L111）與 markdownlint MD060 文檔語義相符（padding 寬度不檢）。
- 表格範例（L121-124）首尾 pipe、分隔格空格填充（`| ----- |`）、數值欄右對齊（`----:`）——示範與自身規則一致（self-demonstrating 通過）。

### 6. Signal/Noise（9.5/10）

- 規則型頁面本身即高密度信號；譯註 1 明確劃定本頁對中文頁「僅遵循其精神」的適用邊界（大小寫規則、英文字元行長不適用），消解了「翻譯頁違反自身規範」的表觀矛盾——這是必要的邊界宣告，high signal。
- 兩處金句 blockquote（L43/L45）＝corpus 慣例（README:25）。
- 🟢 唯一減分：層級定義以英文關鍵詞錨定（"Use"、"Do not"、"must"、"Prefer"，L20-21），正文規則卻以中文祈使詞呈現（使用／不要／偏好）——讀者須自行映射「使用↔Use」；譯註 1 的精神適用宣告已覆蓋此落差，屬可接受的形式縫隙。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（形式） | L20-22 vs 正文 | 層級判定關鍵詞為英文引文，正文規則為中文祈使詞；建議譯註補一行「使用/不要/偏好 ↔ Use/Do not/Prefer」映射，或維持現狀（精神適用已宣告） |

## 改善建議

1. 可在譯註 1 補一句中英祈使詞映射，讓三級判定在不回讀 EN 的情況下可操作（單行改動，非必要）。
