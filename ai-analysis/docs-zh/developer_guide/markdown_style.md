# Markdown 風格（Markdown Style）

> 原文：[docs/developer_guide/markdown_style.md](../../../docs/developer_guide/markdown_style.md) · 最後對齊 `4a842ceb46`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁定義 repo 共用的 Markdown 基線，是 AgentSkills 標準（`references/markdown-style.md`）的逐位元組一致副本：以 CommonMark 為底、GitHub Flavored Markdown 為輔，規範標題、段落換行、清單、表格、程式碼、連結與檔案編碼的格式，並界定 markdownlint 的強制範圍與 Agent 編輯 Markdown 時的指引。與 coding_standards.md 的分工：那頁是程式碼與 commit 的規範，本頁只管 Markdown 文檔本身。

## 正文

標準修訂版：1

本文件定義 AgentSkills 及採用本地副本之各 repository 共用的 Markdown 基線。維護來源是 AgentSkills repository 的 `references/markdown-style.md`。各 repository 副本必須逐位元組相同，repository 特有的增補則放在單獨的本地方針。

## 語言與擴充

- 以 [CommonMark](https://spec.commonmark.org/current/) 作為基礎規格。
- 使用 [GitHub Flavored Markdown](https://github.github.com/gfm/) 提供表格、任務清單、刪除線與自動連結。
- 只有在 repository 有記錄並支援時，才使用額外的 front matter、Markdown 擴充或渲染器元件。
- 不要引入依賴未記錄渲染器擴充的語法。

上述連結的規格書是參考資料，不是例行前置要求。只有當本地方針、周邊內容與 markdownlint 都無法回答某個具體的解析器或渲染器歧義時，才打開它們。

## 強制機制

- 遵循 repository 的 `.markdownlint.jsonc` 或等價的本地配置。
- 將本標準視為意圖中的風格，markdownlint 則是其機械子集的自動強制。
- 本標準與本地配置之間未記錄的衝突，視為待解決的漂移（drift），而不是隱含的例外。
- 確認 repository lint 範圍內所有撰寫的 Markdown 都通過其配置的 Markdown 檢查。
- 不要手工編輯產生的 Markdown。改其來源並執行產生器。

> Treat an undocumented conflict between this standard and the local configuration as drift to resolve, not an implicit exception.

> Do not hand-edit generated Markdown. Change its source and run the generator.

產生的檔案、匯入的第三方文件與渲染器夾具（fixture），可使用有記錄的 repository 排除項目。

## 標題

- 使用 ATX 標題（`#`、`##`、`###` 等）。
- 只用一個 H1 作為第一個 Markdown 標題。
- H1 使用 Title Case（每個主要單字字首大寫）。
- H2 以下使用 sentence case（首字母大寫、其餘小寫）。
- 維持邏輯層級，不跳過標題層級。
- 每個標題的上下各留一個空行。

## 段落與換行

- 段落之間以一個空行分隔。
- 不要連續多個空行。
- 將 100-120 字元視為軟性行長目標。
- 在自然邊界斷行；寧可讓某行稍長，也不要在下一行留下一到三個單字。
- 程式碼塊、表格與長連結目的地必要時可超過目標。

## 清單

- 無序清單項目使用 `-`。
- 只有順序重要時才使用有序清單。
- 有序清單的每個來源項目都使用 `1.`，讓渲染器提供顯示用的編號。
- 清單的縮排與間距與本地 markdownlint 配置保持一致。
- 清單前後各留一個空行。

範例：

```markdown
- First item
- Second item

1. First step
1. Second step
```

## 表格

- 表格內容使用 GFM pipe 表格。
- 包含首尾 pipe。
- pipe 字元垂直對齊。
- 將每欄填充至該欄最寬格子的寬度、兩側各留一個空格，這與 Prettier 的預設表格輸出一致。MD060 檢查 pipe 是否對齊但不管格子內容，因此它也接受填充得遠寬於內容的欄。
- 分隔格以空格填充（`| ----- |`，而非 `|-----|`）；MD060 同樣不檢查這點。
- `normalize markdown table padding` pre-commit hook 會將表格改寫為此形式，因此無需人工數字元。
- 適當之處，文字欄靠左對齊、數值欄靠右對齊。
- 讓分隔列與預期的渲染對齊方式一致。
- 除非 Markdown 無法表達所需結構、或 repository 有記錄此需求，否則避免 HTML 表格。

範例：

```markdown
| Name  | Value |
| ----- | ----: |
| Alpha |    42 |
| Beta  |    17 |
```

## 程式碼

- 使用反引號 fence 程式碼塊，而不是縮排程式碼塊。
- 每個起始 fence 都標示語言。沒有更具體文法的純文字或輸出使用 `text`。
- 記錄 fenced Markdown 時，使用較長的外層 fence。
- 命令、檔名、函式、型別、環境變數、配置鍵與識別字使用行內程式碼。

範例：

````markdown
```rust
fn main() {
    println!("Hello");
}
```
````

執行 `cargo test` 並編輯 `.markdownlint.jsonc`。

## 強調

- 使用 `*italic*` 做強調。
- 使用 `**bold**` 做強力強調。
- 避免不增加意義的強調。

## 主題分隔線（thematic break）

使用三個連字號：

```markdown
---
```

## 連結與圖片

- 使用描述性的連結文字。
- 預設使用行內連結（inline link）。
- 同一目的地在一份文件中出現多次時，使用參考式連結（reference-style link）。
- 避免裸 URL。
- repository 的渲染器支援時，內部連結保持相對路徑。
- 給圖片有用的替代文字（alt text）。只有刻意裝飾性的圖片才使用空的替代文字（reference-style link / inline link / alt text）。

## HTML

- 偏好可攜的 Markdown 語法而非原始 HTML。
- 只有在 Markdown 無法表達所需結果、或 repository 有記錄該元素或元件時，才使用原始 HTML。
- 編輯周邊內容時，保留受支援的 front matter、MDX 元件、fence 屬性與其他 repository 擴充。

## 檔案

- 使用 UTF-8 編碼。
- 使用 LF 行尾。
- 每個檔案以單一換行符結尾。
- 不要留下行尾空白。

## Agent 指引

產生或修改 Markdown 時：

- 小範圍編輯時，保留周邊風格並使用 markdownlint，無需載入完整方針——除非兩者都無法回答某個具體問題。
- 建立或大幅重組文檔之前，只查閱 repository 本地 Markdown 方針的相關章節。
- 除非任務要求變更，保留既有文件結構。
- 格式與周邊內容及受支援的渲染器擴充保持一致。
- 不要重新格式化無關章節。
- 有提供時，執行 repository 的聚焦 Markdown 檢查。

## 採用狀態

ATX 標題透過 `MD003` 強制。重複的 `1.` 有序清單標記與起始 code fence 上的語言標示，適用於新增或大幅編輯的內容；但在既有文件完成個別的機械遷移之前，`MD029` 與 `MD040` 保持停用。不要只為了遷移那些既有構件，而擴大本來範圍狹窄的文檔變更。

## 譯註

1. 本頁規範對象是 repo 內以英文撰寫的 Markdown 文檔；本 docs-zh 翻譯集的中文頁僅遵循其精神，部分規則不直接適用（如標題的 sentence case／Title Case 大小寫規則、以英文字元計的 100-120 行長目標對中文的意義）。
2. 本頁無 v1 殘留（rg `nautilus_trader\.(model|common)\.` 無命中）。
3. 未登錄 glossary 的詞依以下方式處理（建議已列於翻譯報告，待裁決）：thematic break 譯「主題分隔線（thematic break）」、reference-style link 譯「參考式連結（reference-style link）」、inline link 譯「行內連結（inline link）」、alt text 譯「替代文字（alt text）」建議 B 類；front matter、fence（fence 已在 glossary A 表）、markdownlint、ATX、MDX、squash 類生態詞保留英文；drift 譯「漂移（drift）」；fixture 依 glossary 既有 B 類「夾具（fixture）」。
