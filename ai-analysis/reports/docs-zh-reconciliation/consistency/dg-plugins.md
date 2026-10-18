# consistency 六維單檔檢查：developer_guide/plugins.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/developer_guide/plugins.md` | **評分**: 98/100

檢查基準：全文完整讀取（ZH 57 行、EN 61 行，非 diff）；對照 EN 原文 `docs/developer_guide/plugins.md`（working tree 與 `55c0e82053` hash 相等＝零 drift）；1 個 code fence 逐位元組比對（相同）；ZH 7 標題＝EN 4 內容標題＋導讀／正文／譯註模板層；directive 序列 1:1（warning）；receipt `w1-dg-howto.md` plugins 列（A=2/C=3）逐項獨立複核；譯註 3 詞況對 glossary 逐詞取證（plug-in／target triple／entry symbol／manifest／cdylib／alpha／ABI／host／guest）；U+2011／NBSP 掃描。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `91980d242d5fb53eb1c4c0935c530d46cab3d816`：`git hash-object docs/developer_guide/plugins.md` 實算完全一致；EN 檔 `git status --porcelain` 零輸出——零 drift。
- code fence：1/1（rust×1，`nautilus_plugin!` manifest 巨集）與 EN **逐位元組相同**。
- receipt 指定修正項「行 17『插件ABI』→『插件 ABI』空格」：本檔 17 行現為「插件 ABI 處於早期 alpha」——空格已落地。
- U+2011 0 命中；NBSP 0 命中；corpus gate link_check 1986（exit=0）／term_gate 336 pairs 0 bare（exit=0）。

### R5 獨立對照（receipt plugins 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | intro 拆兩段 | PASS | EN 3-5（定義句）／7-8（範圍句）兩段；ZH 12（`nautilus-plugin` crate 定義產物合約…交換值）／14（該 crate 只涵蓋…不在本 repo 之內）兩段鏡像，句界一致 |
| C | manifest 相容性句拆短句 | PASS | EN 35-38 單句 "takes…returns…If…returns null"；ZH 36 拆三句「接收一個不透明的宿主（host）指標。它回傳…。若宿主（host）指標為 null 或呼叫 panic，則回傳 null。」——句界與 EN 分號/句號結構同步 |
| C | 邊界規則分號→句號 | PASS | EN 53-56 三句（`#[repr(C)]` 限定／`String`、`Vec`、`Box<dyn Trait>` 禁越界／panic 不得 unwind＋進入點捕捉）；ZH 47 三句制鏡像，無分號併句 |
| A | 檔頭／機械同步 | PASS | blob 實算一致（第 0 節）；warning directive 16-18＝EN 10-13（早期 alpha／合約不穩定／釘在相符版本）三要素齊 |

### 1. 自洽性 ✅

- 宿主（host）5 處（8、14、36×2、41）用名單一＝glossary B:289「宿主（host）／客端（guest）（插件語境）」；與 benchmarking 頁「主機（實體機）」的語境區分在譯註 1 明示。
- 進入點符號（entry symbol）兩處（22、47）皆 ZH-first 全形；`nautilus_plugin_init`／`NAUTILUS_PLUGIN_ABI_VERSION`／`PLUGIN_BUILD_ID_VERSION`／`PluginManifest::validate`／`build_id.schema_version`／`build_id.precision_mode`／`build_id.fixed_precision`／`crate-type = ["cdylib"]` 識別字逐字。
- manifest／cdylib／alpha／ABI／target triple 用法與譯註 3 詞況紀錄一致（見 §5 取證）。

### 2. 矛盾性 ✅

- 「不載入、註冊或執行插件」（14）與「載入端（host）是 Nautilus 內部部署細節」（14 尾）自洽封閉；與導讀 8「該 crate 只定義產物身份與邊界原語，不負責載入或執行」同一口徑。
- validate 失敗四條件（38-41）與「精度模式之所以驗證是因為改變型別佈局；其餘欄位僅供診斷」（43）分工互斥——EN 45-49 同構。
- 與 ffi.md 分工宣稱（導讀 8「與 FFI 記憶體合約互不相干」）經 ffi 報告反向確認（ffi 報告「兩套互不相干的合約」取證 plugins manifest 節）——兩頁互證不矛盾。

### 3. 順序 ✅

- EN 4 個內容標題（# Plugins／## Artifact contract／## Manifest compatibility／## Boundary rules）在 ZH 1:1 同序（＋導讀／正文／譯註三模板層）；無跳級。
- `:::warning` 序列 1:1（兩側皆單一 warning，位置皆在 intro 之後、Artifact contract 之前）。

### 4. 自包含 ✅

- 連結 3 條全解析：檔頭 glossary/README 兩條＋`[該 crate 文件](https://docs.rs/nautilus-plugin)`（51↔EN 61 外部 URL 同址）；corpus link gate 覆蓋。
- 讀者無需外部資訊：產物合約／相容性驗證／邊界規則三節自含；docs.rs 連結為補充性文件非必要前置。

### 5. 精準度 ✅

- code fence 1/1 逐位元組（第 0 節）；四條件清單（38-41↔EN 40-45）逐條：`abi_version`≠`NAUTILUS_PLUGIN_ABI_VERSION`、`build_id.schema_version`≠`PLUGIN_BUILD_ID_VERSION`、`plugin_name`/`plugin_version` 為空、字串格式錯誤（非零長度＋null 指標／非 UTF-8）、`precision_mode`/`fixed_precision` 與宿主建置不一致——**四條件對 EN 四 bullet 逐項**（第一 bullet 含兩個以「或」連接的版本檢查＝EN 同構）。
- 「Any manifest string is malformed: a null pointer with non-zero length, or bytes that are not valid UTF-8」→「非零長度搭配 null 指標，或位元組不是有效的 UTF-8」（40）——兩分支語義等價倒裝，無損。
- 剩餘欄位列舉（43↔EN 48-49）：`nautilus-plugin` 版本、`rustc` 版本、目標三元組（target triple）、建置 profile 四項齊＝diagnostic。
- 譯註 3 詞況逐條核實屬實：plug-in＝C:430 群組行（自然化「插件」不括注——正文 8 處「插件」皆裸用，合規）；target triple＝B:184；entry symbol＝C:543（含「同頁譯註 EN（ZH） 反序形待對齊後升 B」註記——譯註 3 自述與 glossary 紀錄互為鏡像）；manifest/cdylib/alpha＝A 表群組行 glossary.md:53；ABI＝glossary 全檔 0 命中（`rg 'ABI'`）＝尚未收錄屬實。

### 6. Signal/Noise ✅

- High Signal 充分：不透明指標＋null/panic→null 回傳語義、validate 四條件（版本對位/空欄位/字串畸形/精度模式）、精度模式改變型別佈局的因果、`String`/`Vec`/`Box<dyn Trait>` 依賴不穩定 ABI 禁越界、插件不卸載→manifest 生命週期——全為不可從 crate 簽名推得的行為契約，譯文未稀釋。
- Low Noise：57 行小頁無贅餘；導讀一段完成定位（crate 範圍＋與 ffi 分工＋alpha 狀態）。
- 引用語法 3 條全部規範形式。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準（登記項） | 57 | 譯註 3 的 entry symbol 條以 EN-first 反序形「entry symbol（進入點符號）」書寫，正文兩處為 ZH-first——glossary C:543 已登記此反序形為已知狀態（「待對齊後升 B」），隨 glossary 升 B 決議一併收斂，非本頁缺陷。 |

### 改善建議

1. （🟢 隨 glossary）entry symbol 升 B 時譯註 3 同步改 ZH-first 形；現狀已登記，不動無風險。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢（已登記的 glossary 升級路徑項）。R5 四項獨立對照全 PASS（intro 兩段／manifest 三短句／邊界三句制／warning 三要素）。機械基礎：EN blob 實算一致零 drift、1/1 fence 逐位元組、4:4 標題＋1:1 directive 同序、U+2011/NBSP 零命中、「插件 ABI」空格修正已落地、譯註 5 詞族逐詞 glossary 取證屬實、link_check 1986／term_gate 336 雙綠。可過 gate。

### 機械驗證證據表

| # | 項目 | 命令 | 結果 | exit |
| --- | --- | --- | --- | --- |
| 1 | EN blob 宣稱 | `git hash-object docs/developer_guide/plugins.md` | `91980d242d5f…`＝宣稱 | 0 |
| 2 | EN 零 drift | `git status --porcelain docs/developer_guide/plugins.md` | 空輸出 | 0 |
| 3 | code fence 逐位元組 | pagecheck 腳本 | 1/1 相同 | 0 |
| 4 | directive 序列 | fence 排除枚舉兩側 | warning 1:1 | 0 |
| 5 | U+2011／NBSP | `rg $'\u2011'`／`rg $'\u00a0'` | 0 命中 | 1 |
| 6 | 譯註詞況取證 | `rg 'plug-in\|target triple\|entry symbol\|cdylib\|alpha\|manifest\|ABI' glossary.md` | C:430／B:184／C:543／A:53；ABI 0 命中 | 0 |
| 7 | corpus 連結 | `link_check.py` | `[OK] 1986 link(s) all resolve` | 0 |
| 8 | corpus 術語 | `term_gate.py` | `[OK] 336 strict B-pairs, 0 bare occurrences` | 0 |

---

*READ-ONLY 聲明：本報告僅寫入 `ai-analysis/reports/docs-zh-reconciliation/consistency/dg-plugins.md` 一檔；未修改任何頁面、glossary、README、receipt 或其他檔案。暫存輸出位於 `.agent-tmp/final-cons/`。*
