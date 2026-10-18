# consistency 六維單檔檢查：data/quote_tick.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/quote_tick.md`（85 行）| **評分**: 97/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/data/quote_tick.md`（working tree 版，經 hash 驗證 = pin `55c0e82053` blob）。依 receipt `receipts/w1-data.md`（本頁 A=4／C=1：正文合併句、Related guides 改名、行為節 `extract_price`/`extract_size` 改寫）。corpus gate 證據：`link_check` exit=0（1986 links）、`term_gate` exit=0（336 B-pairs, 0 bare），2026-10-18。

### 1. 自洽性 ✅

- 檔頭（`quote_tick.md:3`）blob 宣稱 `65d47ce2a965afebaa8d870cb5b27279410cc553`——pin 與 working tree hash 機械驗證同值。
- C 類重寫落地：行為第三條（`:32`）「`extract_price(...)` 回傳 `BID`、`ASK` 或 `MID` 價格，`extract_size(...)` 回傳對應的數量；其他價格型別視為錯誤」＝EN 現行兩句（`quote_tick.md:22-23`）——舊譯的 `PriceType.BID | ASK | MID` 引數列舉形式已移除（rg 全頁 0 命中）。
- 導讀對 `OrderBookDepth` 的括注「（快照型）」（`:8`）與 order_book_delta 導讀同形（w1-data receipt term_gate 修正項——避開 B 詞裸用），詞形決策已兌現。

### 2. 矛盾性 ✅

- 行為五條（`:30-34`）與 EN（`quote_tick.md:20-25`）逐條對應；「錯誤宣示」未弱化（視為錯誤＝is an error）；「`MID` 結果多攜帶一位精度，上限為 `FIXED_PRECISION`」= "one extra digit of precision, capped at `FIXED_PRECISION`" 精度語義無損。
- 「買賣價必須相同精度」「買賣量必須相同精度」兩條（`:30-31`）與譯註「固定點表示的小數位數必須一致」（`:84`）互洽。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro → Fields → Behavior → Example（Rust→Python）→ Related guides；模板節位置同 sibling。
- 欄位表 7 列順序與 EN 完全相同（instrument_id→bid_price→ask_price→bid_size→ask_size→ts_event→ts_init）。

### 4. 自包含 ✅

- 引用全數實存：`trade_tick.md`（`:8`）、`order_book_depth.md`（`:8`、`:76`——W1 改名後新路徑）、`data/index.md#bars-and-aggregation`（`:77`——EN `index.md:74` H2 實存）、glossary/README；link_check corpus 全綠。
- 譯註首條 URL 改寫宣稱（`:82`）與 EN `quote_tick.md:69` 對照屬實。

### 5. 精準度 ✅

- 欄位表 7 列型別/必填與 EN 逐字；Rust／Python 範例（`0.65000`/`0.65002`、`1000000`/`1200000`、`Quantity.from_int`）與 EN 逐字一致。
- Related guides 首條「含頂部檔位的可變深度快照（depth snapshot）」（`:76`）＝EN 現行 "variable-depth snapshots with top levels"——`OrderBookDepth10`＋fixed-depth 舊詞已同步更新（rg 0 命中）。
- 正文（`:12`）為 EN 合併後冒號句的同構譯文，引塊（`:14`）為 EN intro 逐字。

### 6. Signal/Noise ✅

- 譯註第三、四條（`:84-85`）高信號：精度的固定點語境與商品定義來源、MID 的價差/指標計算角色。
- 「資料引擎（data engine）」導讀括注（`:8`）＝glossary B 詞形（本群 7 頁中採標準形的 2 頁之一）。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽 | 14 | 引塊使用 EN intro 原句（含 `QuoteTick` code span），而正文 `:12` 已是同義中文——資訊重複但屬模板慣例（可 grep 原文錨點），同款見全 corpus。 |

### 改善建議
1. 無必改項；`:14` 引塊維持模板慣例即可。

### 結論
六維全部通過，無 🔴／🟡。C 類行為節重寫三要點（錯誤宣示、雙方法拆分、精度上限）全數正確；改名關聯詞（variable-depth）同步完整；blob 吻合。可過 gate。
