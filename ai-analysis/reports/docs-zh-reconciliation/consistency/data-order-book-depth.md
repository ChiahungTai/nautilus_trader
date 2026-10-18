# consistency 六維單檔檢查：data/order_book_depth.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/order_book_depth.md`（122 行）| **評分**: 96/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/data/order_book_depth.md`（working tree 版，經 hash 驗證 = pin `55c0e82053` blob）。本頁為跨路徑搬移＋整頁重寫頁（W0 改名 `order_book_depth10`→`order_book_depth`；W1 承接可變深度語義重對齊），依 receipt `receipts/w1-data.md` 第 10 列（C=整頁）＋ `w0-mapping.md` §4。corpus gate 證據：`link_check` exit=0（1986 links）、`term_gate` exit=0（336 B-pairs, 0 bare），2026-10-18。

### 1. 自洽性 ✅

- 檔頭（`order_book_depth.md:3`）blob 宣稱 `bd756ea679209cc9f6e0db579cf319e88ba03003`——pin 與 working tree hash 機械驗證同值；W0 註記行（`:4`）「可變深度語義已於 W1 對齊 `55c0e82053`」與 w0-mapping §4 的處置記錄一致（W0 註記已按 receipt 更新）。
- `OrderBookDepth10` 全頁 3 處（rg 驗證）全屬合法：`:4` W0 改名記錄、`:39` Legacy 相容性節（=EN `order_book_depth.md:29-30` 逐義）、`:121` 譯註 Legacy 面——正文（欄位表/行為/範例）零殘留。
- 譯註「`SmallVec<[BookOrder; 10]>` 的 `10` 是 inline 容量而非固定長度」（`:120`）與行為第二條「inline 容量為十，更大的快照會按需配置」（`:34`）＝EN "The inline capacity is ten. Larger snapshots allocate as needed."（`:24`）三處互洽——w1-data receipt 點名的最易錯項已正確落地。

### 2. 矛盾性 ✅

- 行為三條＋Legacy 節（`:33-40`）與 EN（`:22-31`）逐條對應；「兩側長度可以不同」「每筆委託（order）各對應一個筆數」「不可互換」三硬語義無反轉。
- Legacy 節「型別名稱已不復存在」vs「目錄仍會遷移、schema 仍會轉碼（transcode）」的並存敘述忠实於 EN（gone ≠ deprecated-but-alive；目錄/schema 舊名僅讀入相容入口），譯註（`:121`）再收攏一次，無矛盾。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro → Fields → Behavior（含 **Legacy compatibility** 子塊）→ Example（Rust→Python）→ Related guides；模板節位置同 sibling。
- 欄位表 9 列順序與 EN 完全相同（instrument_id→bids→asks→bid_counts→ask_counts→flags→sequence→ts_event→ts_init）。

### 4. 自包含 ✅

- 引用全數實存：`quote_tick.md`（`:9`、`:111`）、`order_book_delta.md`（`:9`）、`data/index.md#order-books`（`:112`——EN `index.md:33` H2 實存）、w0-mapping.md（`:4`）、glossary/README；link_check corpus 全綠。
- 譯註首條 URL 改寫宣稱（`:117`）與 EN `order_book_depth.md:104` 對照屬實。

### 5. 精準度 ✅

- 欄位表 9 列與 EN 逐字：`SmallVec<[BookOrder; 10]>`×2、`SmallVec<[u32; 10]>`×2（w0-mapping §4 的型別同步點）、`RecordFlag` 位元欄位說明、「venue 序號，若無則為零」= "or zero if absent"。
- Rust 範例（單檔 `vec![...]` 兩側、`vec![1]`/`vec![1]`）與 Python 範例（`range(3)`/`range(2)`、`[1] * len(bids)`/`[1] * len(asks)`）與 EN 逐字一致；Python import 非 Alphabetical 序照原文保留（`:119` 譯註已宣告此忠實性決策）。
- 「可變深度快照（depth snapshot）」首現括注（`:9` 導讀）＝glossary B 詞形（`glossary.md:347`）。

### 6. Signal/Noise ✅

- 譯註四條（`:119-122`）皆高信號：import 序忠實保留宣告、SmallVec inline 容量 vs 固定陣列語義對比、Legacy 相容面邊界（讀入入口 vs 新寫入一律 `OrderBookDepth`）、快照自足性 vs 增量串流不可混接。
- EN 引塊 1 處（`:15`）；W0 註記行是有效 provenance 標示。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（詞形） | 121 | 譯註「Arrow 轉碼持續支援」的「轉碼」為裸用（正文 `:39` 已括注「轉碼（transcode）」）——glossary `glossary.md:541` 已將此登記為待補注後升 B 的追蹤項，屬已知登記債，非新發現。 |

### 改善建議
1. （🟢 追蹤）`:121` 補「（transcode）」括注後即可觸發 glossary 該條升 B——隨 glossary 批次統一處理（glossary 條目已指名本頁）。

### 結論
六維全部通過，無 🔴／🟡。整頁重寫的三個最易錯項（inline 容量語義、每委託一筆數、Legacy gone≠alive）全數正確；`OrderBookDepth10` 正文零殘留；blob 吻合；W0/W1 雙重 provenance 完整。唯一 🟢 為 glossary 已登記的轉碼括注債。可過 gate。
