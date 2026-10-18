# consistency 六維單檔檢查：developer_guide/docs.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/developer_guide/docs.md` | **評分**: 97/100

檢查基準：全文完整讀取（ZH 258 行、EN 257 行，非 diff）；對照 EN 原文 `docs/developer_guide/docs.md`（working tree 與 `55c0e82053` 兩方 hash 相等＝零 drift）；7 個 code fence 以抽取腳本逐位元組比對（7/7 相同）；ZH 27 個標題＝EN 24 個內容標題＋導讀／正文／譯註三個模板層；2 條內容 EN echo blockquote 以 whitespace-normalized 子串比對（2/2 verbatim）；receipt `w1-dg-howto.md` docs 列（A=5/B=1/C=2）逐項獨立複核；譯註 5 詞況宣稱對 glossary 逐詞取證；殘留掃描（0.61／18 個子頁等 receipt 清單＋U+2011＋NBSP）rg 機械執行。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `f88776270c53ec2d572f8b854510ee127b9d7277`：`git hash-object docs/developer_guide/docs.md` 實算完全一致；`git status --porcelain` 對該 EN 檔零輸出——對齊以來 EN 零 drift，freshness 宣稱準確。
- code fence：7/7（markdown×7，含跳脫 fence 示範 `` \`\`\`rust tab="Rust" `` 與 Tabs/Steps/Accordions/Files/Cards 模板）與 EN **逐位元組相同**。
- 殘留掃描：receipt 清單項（`0\.61` 等）本頁 0 命中；U+2011 0 命中；NBSP 0 命中。
- corpus gate 重跑：`link_check.py` → `[OK] 1986 link(s) all resolve`（exit=0）；`term_gate.py` → `[OK] 336 strict B-pairs, 0 bare occurrences`（exit=0）。

### R5 獨立對照（receipt w1-dg-howto docs 列複核，禁抄結論）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | 一般原則 4→3 條，「簡單結構＋精簡行文」合併不可漏「可讀」 | PASS | EN 11 "Prefer simple structure and concise, readable prose"；ZH 18「偏好簡單的結構與**精簡可讀**的行文」——readable 語義在 |
| C | "Use this guide for…" 祈使句不可譯回「本指南概述…」 | PASS | ZH 12「**請以本指南處理** NautilusTrader 的文件風格與寫作實踐」＝祈使語態 |
| C | `index.md` 標題例外段新增、位置在 title case 句與專有名詞句之間 | PASS | ZH 102 title case 句→104 例外段（「指名個別文件的標題與導覽連結，使用目標文件確切的 H1 標題（含其大小寫）」＝EN 105-107）→106 專有名詞句，三段序與 EN 102-110 同構 |
| B | admonition 句號化＋EN 引句同步 | PASS | ZH 147「避免浮濫使用提示區塊（admonition）。數量太多會削弱其效果。」與 echo 145（EN 150 逐字）成對 |
| A | 表格／清單機械同步 | PASS | 文件類型四列（Tutorial/How-to/Explanation/Reference→`tutorials/`/`how_to/`/`concepts/`/`api_reference/`）逐 cell 對 EN 21-26；admonition 五行表對 EN 142-148；支援指示符五條（`✓`／`-`／`*Not supported by <venue>*`／`*Not currently implemented*`）對 EN 86-91 |

### 1. 自洽性 ✅

- 提示區塊（admonition）全形 3 處（133 節題、135、137 表首 cell）用名單一；`:::note`…`:::danger` 五個 directive 名在表內逐字。
- 教學（Tutorial）／操作指南（How-to guide）／解說（Explanation）／參考（Reference）四詞貫穿類型表、選擇清單、echo 中譯與例外段，無變體；與譯註 1 宣稱一致。
- 「與 Markdown 風格指南分工」敘事三層（導讀 8、正文 14、各節 68/96/102/110/116 逐節回指 `markdown_style.md` 錨點）口徑統一，錨點各異（#tables/#code/#headings/#lists/#links-and-images）且與 EN 逐個對應。

### 2. 矛盾性 ✅

- 「本頁只補 NautilusTrader 特有取捨」（8/14）與五節「遵循 Markdown 風格指南」回指句分工互斥不重疊——EN 5-7 同構。
- 選擇清單四問句與類型表四行 1:1（帶新手走過學習歷程↔教學；回答「我要怎麼……？」↔操作指南；解釋為什麼↔解說；列出 class/欄位/enum/能力↔參考）。
- 兩例外區段（getting_started 結合教學＋安裝；integrations 混參考＋操作指南）與「多數頁面應歸入四種類型之一」不矛盾——EN 28-34 同構。

### 3. 順序 ✅

- EN 全部 24 個內容標題在本頁 1:1 且順序完全一致（# Docs Style→一般原則→文件類型→選擇正確的類型→語言與語氣→Markdown 表格→備註與描述→範例→支援指示符→程式碼參照→標題→清單→連結與參照→技術術語→範例與程式碼樣本→提示區塊→MDX 元件→Tabs→Steps→Accordions→Files→Cards→TypeTable→API 文件）；ZH 增設導讀（6）／正文（10）／譯註（252）位置與 sibling 頁模板一致，無跳級。
- 無 `:::` directive（兩側皆 0，與內容一致——本頁是講述 admonition 語法的頁面，directive 名僅以表內 code span 出現）。

### 4. 自包含 ✅

- 相對路徑全數解析：檔頭 `../../glossary.md`／`../../README.md`（自 `docs-zh/developer_guide/` 上兩層）；正文全部指向 `../../../docs/developer_guide/markdown_style.md`（含 5 個錨點變體）與外部 Divio URL——corpus link gate 1986 全解析覆蓋。
- 讀者無需外部資訊：Divio 系統在頁內自我定位（四類型表＋用途欄），MDX 元件每個附最小可用範例 fence。

### 5. 精準度 ✅

- code fence 7/7 逐位元組（第 0 節）；`file_path::function_name`／`file_path::ClassName`（98↔EN 97）逐字。
- `LiveNodeConfig`（55↔EN 51）、`.markdownlint.jsonc`（14↔EN 6）、`tutorials/`／`how_to/`／`concepts/`／`api_reference/`／`getting_started/`／`integrations/` 六路徑逐字。
- 語氣規則六條（59-64↔EN 56-61）逐條：主動語態例句「配置 adapter」vs「adapter 應被配置」＝EN "Configure the adapter" vs "The adapter should be configured"；填充詞 "basically/simply/just" 保留原文列舉。
- EN echo ×2（47-48 教學/操作指南對句、145 admonition）whitespace-normalized 全文子串 **2/2 MATCH**。
- 譯註 5 詞況逐條核實屬實：admonition＝glossary B:294「提示區塊（admonition）」；symbology＝B:268「代號體系（symbology）」；fence＝A 表群組行 glossary.md:34；tab／onboarding＝C:544「頁籤／入門（docs 頁從寬處理先例…）」含 render 分裂註記——與本頁 169「正確 render」保留英文的實況一致；導讀宣稱各節（四類型、語氣、表格、標題、MDX 元件）逐一有正文對應。

### 6. Signal/Noise ✅

- High Signal 充分：`index.md` 標題例外規則、支援指示符 `✓`/`-` 慣例（不用 `✗`）、Tabs 的 Rust-left-most 預設、`tab="..."` 僅限相鄰 fence、MDX 內容上下空行——皆為不可從語法推得的站點慣例，譯文未稀釋。
- Low Noise 控制良好：fence 為 EN 逐字鏡像；EN echo ×2 為 corpus 慣例；譯註 5 條皆核實屬實。
- 引用語法全部 `[描述](path)` 形，無裸 URL（Divio 為 `[Divio 文件系統](https://...)` 帶描述）。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（跨頁字面） | 36 | 「代號（symbol）體系（symbology）」疊注形與 glossary B:268 註冊形「代號體系（symbology）」不同——receipt §ffi↔dg/rust 已登記為家族調和池項（docs／instruments 群 vs options 頁兩形並存、皆過 term_gate），非本頁新造，留待主 session 統一裁決。 |
| 🟢 | 精準（receipt 引用行號） | —（receipt 側） | receipt w1-dg-howto 記「admonition B:293、symbology B:267」，glossary 後續收詞後實際行號已移至 B:294/B:268——本頁譯註未引用行號故無頁內影響，僅 receipt 行號引用過時。 |

### 改善建議

1. （🟢 隨家族）symbology 詞形隨主 session 家族調和清單一併裁決，本頁不單獨動。
2. （🟢 登記）receipt 行號引用過時屬 receipt 側狀態，無需動頁面。

### 結論

六維全數通過；無 🔴、無 🟡、2 🟢（皆為已登記的家族調和項／receipt 側狀態）。R5 五項獨立對照全 PASS（三條合併原則含「可讀」語義、祈使句語態保持、`index.md` 例外段三段序同構、admonition 引句成對、表格逐 cell）。機械基礎：EN blob 宣稱實算一致且 WT 零 drift、7/7 fence 逐位元組、24:24 標題同序、2/2 echo verbatim、殘留三掃零命中、link_check 1986 全解析、term_gate 336 pairs 0 bare。可過 gate。

### 機械驗證證據表

| # | 項目 | 命令 | 結果 | exit |
| --- | --- | --- | --- | --- |
| 1 | EN blob 宣稱 | `git hash-object docs/developer_guide/docs.md` | `f88776270c53…`＝宣稱 | 0 |
| 2 | EN 零 drift | `git status --porcelain docs/developer_guide/docs.md` | 空輸出 | 0 |
| 3 | code fence 逐位元組 | 抽取腳本（`.agent-tmp/final-cons/pagecheck.py`） | 7/7 相同 | 0 |
| 4 | 標題序列 | 同上（fence 排除枚舉） | 24:24 同序＋3 模板層 | 0 |
| 5 | EN echo blockquote | whitespace-normalized 子串比對 | 2/2 MATCH | 0 |
| 6 | receipt 殘留掃描 | `rg '0\.61\|18 個子頁\|…'`（8 頁批次） | 0 命中 | 1 |
| 7 | U+2011／NBSP | `rg $'\u2011'`／`rg $'\u00a0'` | 0 命中 | 1 |
| 8 | corpus 連結 | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | `[OK] 1986 link(s) all resolve` | 0 |
| 9 | corpus 術語 | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | `[OK] 336 strict B-pairs, 0 bare occurrences` | 0 |
| 10 | 譯註詞況取證 | `rg` glossary.md（admonition/symbology/fence/tab/onboarding/render） | 全數屬實（294/268/34/544） | 0 |

---

*READ-ONLY 聲明：本報告僅寫入 `ai-analysis/reports/docs-zh-reconciliation/consistency/dg-docs.md` 一檔；未修改任何頁面、glossary、README、receipt 或其他檔案。暫存輸出（pagecheck 腳本與輸出、gate log）位於 `.agent-tmp/final-cons/`。*
