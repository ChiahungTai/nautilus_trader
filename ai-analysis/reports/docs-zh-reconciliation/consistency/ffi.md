# consistency 六維單檔檢查：developer_guide/ffi.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/developer_guide/ffi.md` | **評分**: 90/100

檢查基準：全文完整讀取（107 行，非 diff）；對照 EN 原文 `docs/developer_guide/ffi.md`（111 行）；EN drift 形態以 `git diff 709d414aa8..55c0e82053`（+17/−13，與 wave-plan 底冊一致）逐 hunk 核對——CVec 段句構重譯、opaque pointers 段 bullets 化＋「例如：」、U+2011→ASCII 全數在 diff 中確認；W1 dg-howto 批 receipt（`receipts/w1-dg-howto.md`）ffi 列（A=5/B=1/C=1）逐項獨立複核；三列表格逐 cell 程式比對＋CJK 欄寬量測；code block 逐位元組 diff；殘留掃描 rg 機械執行；譯註 4 詞況宣稱對 glossary.md 逐詞取證（含 git 歷史比對）；導讀宣稱對 rust.md 回連取證。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `589c8f1e1fd4f1df63f4c872ed414ee9398c23ec`：`git hash-object docs/developer_guide/ffi.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（rust×1，`orderbook_new`/`orderbook_drop` 範例含 docstring）與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011/NBSP/零寬 0 命中（EN 本輪 8 處 U+2011 正規化，ZH 譯文無感屬實）；fee/BitMEX 0 命中（本頁無涉）。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 5 條）；`term_gate.py` 330 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt §逐頁處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | CVec 段句構重譯（短句化） | PASS | EN diff 確認單句「…but C can still copy its fields, so callers must enforce…」→三句制；ZH 26 行鏡像三句制：「它在 Rust 中刻意既非 `Copy` 也非 `Clone`。但 C 仍可複製其欄位。因此，呼叫端必須強制同一條恰好一次（exactly-once）擁有規則。」——In Rust 前置語態、But/Thus 拆句逐點對應 |
| B/C | opaque pointers 段改 bullets＋「例如：」 | PASS | EN diff 確認三子句併合句→三 bullet＋"For example:"；ZH 57-63 行三 bullet（建構子/存取器/drop 配對）＋63 行「例如：」＝EN 66-73 結構逐點對應 |
| A | U+2011→ASCII 連字號正規化 ×8 | PASS | ZH 譯文 0 命中 U+2011；對應詞（plug-in／type-specific／caller-provided／null-pointer／forward-declares）譯文無感（中文不含連字號），表格內 `vec_drop_*` 等機械保留 |
| 附帶 | 譯註 4 詞況改寫為核實版 | PARTIAL | 6 個 B 詞宣稱全真（見 §5 取證）；唯「客端（guest）仍為 glossary 尚未收錄的詞」與現狀不符（見 🟡-1） |

**取證**：

- 導讀回連宣稱：`ai-analysis/docs-zh/developer_guide/rust.md:724`「對跨 FFI 的原始 vector，遵循 [FFI 記憶體合約](../../../docs/developer_guide/ffi.md)」＝EN rust.md:891 回連本頁——導讀「Rust 開發慣例的 FFI 段落即連結本頁」屬實。
- 與 plugins.md 分工宣稱：兩頁分述 `nautilus-plugin` 客端 ABI 與 core/model FFI 合約（ffi 導讀末句＋plugins 頁 manifest 節），互不重疊——「兩套互不相干的合約」屬實。

### 1. 自洽性 ✅（表格欄寬與譯註詞況除外）

- 「恰好一次（exactly-once）」三處（8、26、32、89 行）同詞同形；「所有權（ownership）」貫穿（8、26、38、53、89、99 行）無變體。
- 「外部」（foreign 譯）與表格擁有者欄「外部」一致（譯註 2 明載映射）；「持有」（owning）與「不透明指標（opaque pointer）」用詞單一。
- EN 引句 blockquote（18 行）＝corpus 裝置（47 頁 59 處），記錄嚴格性宣示句（本輪 U+2011 正規化觸及）的對照。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處①：8 行「只有 `nautilus-core` 與 `nautilus-model` 暴露 `ffi` feature」vs 95 行審查清單「實作保持在 `nautilus-core` 或 `nautilus-model`」——同一約束的宣示/審查兩面，一致。②：`CVec` 「刻意既非 `Copy` 也非 `Clone`」vs「但 C 仍可複製其欄位」——Rust 型別層防護與 C 端繞過的分層陳述＝EN 同構。
- 跨頁 rust.md：724 行對 `vec_drop_*` 恰好一次的轉述與本頁 CVec 表第 3 步同義零矛盾。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（10）、Panic handling→Panic 處理（20）、`CVec` ownership→`CVec` 所有權（24）、Type-specific drop functions→型別專屬 drop 函式（45）、Borrowed foreign buffers→借用的外部緩衝區（51）、Opaque pointers→不透明指標（55）、Review checklist→審查清單（91）。H2 雙語括注形與 developer_guide 家族一致。
- CVec 三步表次序＝EN；審查清單 6 bullet 次序＝EN；rust 範例位置（opaque 段內）＝EN。
- ZH 增設節位置與家族模板一致：導讀（6）、譯註（102，尾節）；無相關指南節＝EN 同構。

### 4. 自包含 ✅

- 5 條連結程式全驗（corpus link_check 1986/1986）：導讀 2 條（rust.md、plugins.md）＋檔頭 glossary/README＋原文連結——全部存在；對外 URL 0 條；code block 自包含（單檔範例）。
- 無錨點連結、無 transclusion、無裸 URL。

### 5. 精準度 ✅（表格欄寬與譯註一子句除外）

- 三步表 3/3 列與 EN 逐列對應：col2 長句「恰好一次（exactly-once）呼叫對應的型別專屬 `vec_drop_*` 函式，釋放該配置。」＝EN "Call the matching type-specific `vec_drop_*` function exactly once to release the allocation."（限定詞 exactly once 位置正確）。
- 空值語義：36 行「空的 `CVec` 值具有 `len == 0` 與 `cap == 0`。其指標是不透明的哨兵值（sentinel），不得提領（dereference）」＋「`CVec::into_vec`——它會在檢查指標之前處理空案例」＝EN 35-37 逐點；unsafe 四義務 bullet（40-43 行）＝EN 43-46。
- 譯註 4 詞況核實（glossary.md 行號）：memory leak:171、double free:178、sentinel:179、opaque pointer:180、exactly-once:181、dereference:182——**六詞全部已登錄，宣稱為真**；`vec_drop_*`/`ptr`/`len`/`cap` 機械保留屬實；唯 guest 子句失準（🟡-1）。

### 6. Signal/Noise ✅

- High Signal 充分：panic 不得跨 `extern "C"` unwind、`CVec` exactly-once 擁有規則與雙重釋放/洩漏後果、空哨兵值不得提領、型別專屬 drop 的存在理由（`Vec<u8>` 重構錯布局）、opaque 指標僅經匯出函式操作——皆為記憶體安全契約。
- Low Noise：譯註 4 的詞況清單有核實價值（除 guest 子句）；無重複解釋。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準（譯註詞況） | 107 | 譯註 4 宣稱「客端（guest）仍為 glossary 尚未收錄的詞（譯文逐處括注，建議已列於翻譯報告，待裁決）」——**與 glossary 現狀不符**：glossary.md:288 `| host / guest | 宿主（host）／客端（guest）（插件語境）|` 已登錄，且早於本批存在（`git log -S` 追溯：commit `5128f45eca` 2026-08-19 加入；本頁編輯為 2026-10-18 working tree）。receipt「補列 guest 仍為未收錄詞」的交接註記在當下即未核實 glossary。誤導讀者以為譯名未定。 |
| 🟡 | 自洽（表格欄寬） | 32 | 三步表 col2 單格溢出（程式量測）：「恰好一次（exactly-once）呼叫對應的型別專屬 `vec_drop_*` 函式，釋放該配置。」顯示寬 74>64（分隔線）。EN 側表格經 prettier 對齊，ZH 換譯後未重排。markdown 渲染不受影響，違反 corpus「最長格定欄寬」標準。 |

### 改善建議

1. （🟡 應修）譯註 4 guest 子句改寫為已登錄現狀（glossary.md:288 host/guest 詞對，插件語境），一併刪「建議已列於翻譯報告，待裁決」的懸置語。
2. （🟡 應修，可交格式工單）三步表 col2 以最長格（74）重排，機械可做、不涉文字變更。

### 結論

六維全數通過；內容面精準乾淨（術語家族一致、碼範例逐字）。無 🔴、2 🟡（譯註 guest 詞況過時——寫入時即不真；表格欄寬 1 格）。對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 四項中三項 PASS、一項 PARTIAL（譯註 4 六詞真、guest 子句失準）。可過 gate；🟡 修復屬譯註/格式層、零正文風險。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
