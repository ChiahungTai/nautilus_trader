# consistency 六維單檔檢查：concepts/events/position_closed.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/position_closed.md` | **評分**: 95/100

檢查基準：全文完整讀取（54 行，非 diff）；對照 EN 原文 `docs/concepts/events/position_closed.md`（44 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+5/−5，與 receipt 宣稱一致）逐 hunk 核對；W1 events-C 批 receipt（`receipts/w1-events-c.md`）position_closed 節（正文 intro／欄位 intro／相關指南三處 A＝rewrap＋連字號正規化、ZH 正文零編輯；譯註無過時項）獨立複核（未抄 receipt 結論）；欄位表 10 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 events/index.md（翻轉情境 :153-154）取證；跨頁對照 events/index.md 部位事件表（:103）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `f37531caf203e7a261c328a486c0dba0396afdd6`：`git hash-object docs/concepts/events/position_closed.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，5 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**1 單格溢出**（21 行 col2 75>49，`closing_order_id` 說明欄，cosmetic）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 三處 A（rewrap＋連字號正規化，ZH 正文零編輯） | PASS | EN diff 僅重排；ZH 13 行發出條件（成交出清／修正後維持關閉）＝EN "when a fill flattens the position or a fill correction leaves the corrected position closed"；語義零變更屬實 |
| 2 | 譯註無過時項（未動） | PASS | 譯註 1 翻轉情境宣稱與 events/index.md:153-154「平掉原始部位（position）（`PositionClosed`），另一部分開出新部位（position）（`PositionOpened`）」逐點互證——仍成立，無需維護 |

**跨頁取證**：events/index.md:103 部位事件表列「成交（fill）或修正使數量歸零」＋`on_position_closed`——與本頁 13 行互證一致；32 行「平倉時 `side` 為 `FLAT`，且 `unrealized_pnl` 為零」＝EN "On close, `side` is `FLAT` and `unrealized_pnl` is zero"——與 position 家族 `FLAT` 語義一致。

### 1. 自洽性 ✅

- 「最終快照」定位（13 行）與導讀「終點快照＋最終成績單」（9 行）同向；「最終已實現報酬／最終已實現損益（PnL）」（25、26 行）與 position_changed.md「迄今為止」形成週期對比，家族內一致。
- `closing_order_id` 說明與譯註 1（翻轉時指向平舊倉那張）互補。

### 2. 矛盾性 ✅

- 頁內無矛盾；`unrealized_pnl` 由引擎設零（27 行，無逐日盯市限定——EN 本頁無此短語，與 position_changed.md:26 的差異＝EN 源頭差異各自跟隨）；`ts_closed` 或 `None`（30 行）與平倉語境自洽。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；欄位表 10 列順序與 EN 完全一致（程式比對 col0 簽名全等）；`side`/`FLAT` 句位置＝EN（表格後獨立段）；相關指南 3 條 1:1。

### 4. 自包含 ✅

- 8 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 `#from-fill-to-position-the-causal-chain`（13 行）、`#position-event-fields`（17 行）皆存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 10/10 列與 EN 逐列對應：`duration`「總開倉持有期間（奈秒）」＝EN "The total open duration in nanoseconds"；`peak_qty` 相容別名、`avg_px_close`（若有）限定逐字。
- 發出條件雙路徑（出清／修正後維持關閉）零漂移；handler 名逐字。

### 6. Signal/Noise ✅

- High Signal：終態快照語義、`FLAT`＋零未實現 invariant、翻轉成對發出機制（譯註 1 跨頁取證成立）、`closing_order_id` 歸屬。
- Low Noise：譯註 1 條可稽核；無重複解釋。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準（表格欄寬） | 21 | col2 顯示寬 75>49（`closing_order_id` 說明欄）——CJK 顯示寬度溢出，cosmetic；內容與 EN 一致。 |

### 改善建議

1. （🟢 可選）21 行說明欄寬對齊（cosmetic，需全表重排）。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 兩項全 PASS——A 類零編輯宣稱屬實、譯註翻轉情境宣稱跨頁核實成立。無 🔴、無 🟡、1 🟢（欄寬 cosmetic）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
