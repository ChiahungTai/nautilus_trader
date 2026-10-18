# consistency 六維單檔檢查：concepts/events/position_changed.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/position_changed.md` | **評分**: 96/100

檢查基準：全文完整讀取（49 行，非 diff）；對照 EN 原文 `docs/concepts/events/position_changed.md`（38 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+4/−4，與 receipt 宣稱一致）逐 hunk 核對；W1 events-C 批 receipt（`receipts/w1-events-c.md`）position_changed 節（欄位 intro／`unrealized_pnl` 列／相關指南三處 A＝rewrap＋連字號正規化、ZH 正文零編輯；譯註維護＝峰值數量入 B 表）逐項獨立複核（未抄 receipt 結論）；欄位表 7 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 glossary.md（B 表峰值數量）與 portfolio.md（標記價格語境）取證；跨頁對照 events/index.md 部位事件表（:102）與 from-fill-to-position 因果鏈節。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `0901a2c15106c08ce86d6de3baf10ef48e1f1746`：`git hash-object docs/concepts/events/position_changed.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，4 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**0 單格溢出**。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 三處 A（rewrap＋mark-to-market／fill-to-position 連字號正規化，ZH 正文零編輯） | PASS | EN diff 僅重排與連字號；ZH 26 行「不是逐日盯市（mark-to-market）計算」＝EN "not a mark-to-market calculation"（ASCII 連字號）；13 行因果鏈連結＝EN 同錨點；語義零變更屬實 |
| 2 | 譯註維護：峰值數量已入 B 表 | PASS | glossary.md:209「peak quantity｜峰值數量（peak quantity）」位於 B 節——譯註 49 行宣稱成立；正文 21 行「峰值數量」與 49 行譯註括注形一致 |

**跨頁取證**：events/index.md:102 部位事件表列「成交（fill）或修正改變了開倉中的部位（position）」＋`on_position_changed`——與本頁 13 行發出條件（成交改變未平倉／修正後仍開倉）互證一致；13 行帶錨點 `#from-fill-to-position-the-causal-chain` 連結存在（corpus link_check）；`unrealized_pnl` 一律設零語義與 index 頁 PositionAdjusted／部位事件語境（:95-97）同向。

### 1. 自洽性 ✅

- 「維持開倉的更新」定義（13 行）與導讀「未使其歸零」（9 行）同向；欄位表 7 列與「開倉快照欄位之外」限定（17 行）自洽。
- 「峰值數量（peak quantity）」詞對貫穿（導讀 9、欄位 21、譯註 49）；「平均出場價」與 position_closed.md:24 同形。

### 2. 矛盾性 ✅

- 頁內無矛盾；`unrealized_pnl` 設零（26 行）與譯註 1「需要未實現數字時向 `Portfolio` 查詢」互補；`peak_qty`＝相容別名（22 行）與 `peak_quantity` 並列非衝突（EN 同款）。
- 與 position_opened.md（開倉快照）/position_closed.md（終態快照）欄位分工一致，無重疊錯置。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；欄位表 7 列順序與 EN 完全一致（程式比對 col0 簽名全等）；相關指南 3 條 1:1。

### 4. 自包含 ✅

- 8 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 `#from-fill-to-position-the-causal-chain`（13 行）、`#position-event-fields`（17 行）皆存在於 EN 目標頁標題集；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 7/7 列（2 欄式：欄位/型別/說明）與 EN 逐列對應：`avg_px_close`「迄今為止的平均出場價（若有任何數量已平倉）」＝EN "The average close price so far, if any quantity has closed"；`ts_opened` UNIX 時間戳（奈秒）逐字。
- 發出條件雙路徑（成交未平倉／修正後仍開倉）零漂移；handler 名逐字。

### 6. Signal/Noise ✅

- High Signal：維持開倉的語義邊界、`unrealized_pnl` 設零陷阱（譯註 1 向 `Portfolio` 查詢的正確姿勢）、峰值數量語義。
- Low Noise：譯註 2 條可稽核（glossary B 取證成立）；無重複解釋。

### 問題清單

無 🔴／🟡／🟢——六維全過、機械檢查全零、譯註宣稱全真。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；表格 7 列零溢出；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 兩項全 PASS——A 類零編輯宣稱屬實、譯註 glossary 維護落地。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
