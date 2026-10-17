# 文檔品質檢查報告（consistency 六維／flash 層）

**檔案**: `ai-analysis/docs-zh/developer_guide/spec_exec_testing.md`（W2a 對帳後）
**對照 EN**: `docs/developer_guide/spec_exec_testing.md`
**整體評分**: 82/100

## 新鮮度宣告（機械驗證）

- EN 當前 blob = `9fdfb8fe9d3fe7b5b93f037ceeecb9d622ce8547`（`git hash-object`），與譯文頁首宣告的對齊 blob **一致**；對齊 commit `55c0e82053` 存在（`git cat-file -t` = commit）。譯文與 EN 同步、無 stale。

## 工單重點項結論

| 重點項 | 結論 | 證據 |
| --- | --- | --- |
| 1. 時間戳尺度新節數字與他節一致 | **PASS** | `10^16` ns = 10^7 s = 115.7 天 ≈「116 天」（`ai-analysis/docs-zh/developer_guide/spec_exec_testing.md:89`）；`000000000` 對應 1 s = 10^9 ns（:90）；TC-E84（:1959）與 TC-E85（:1977）的「`ts_event` 必須是 Unix 奈秒」與本節尺度規範同向、無矛盾 |
| 2. TC-E14 否定清單；TC-E30/31/32/44/84 斷言方向 | **PASS** | TC-E14 否定清單 `OrderExpired`／`OrderRejected` 兩項與 EN 603-604 逐字同集（:587）；TC-E30/31 的「quiet book 非 inconclusive／無旗標時無移動屬 inconclusive 不是失敗」方向保留（:959-962）；TC-E32 一次性觸發「先取消、`OrderCanceled` 後才重送」語序保留（:1054）；TC-E44「預設 `OrderCancelRejected`、文檔化冪等則無新事件、二次 cancel 未離 process 屬 inconclusive」保留（:1416-1423）；TC-E84「EXTERNAL 未認領、以 open-order 端點比對而非 mass-status 長度、active claim」保留（:1956-1958） |
| 3. label 樣式全頁統一（`**Python 配置**：` 形） | **PASS** | `**Python 配置**`×36、`**Rust 配置**×33、`**注意事項**`×39 全為同形（bold＋全形冒號、無半形冒號變體）；僅 :138 冒號後多一個半形空格（🟢） |
| 4. 測試表新增列與配置表新列完整 | **PASS** | TC-ID 集合 EN/ZH 各 71 個、`diff` 為空；配置表參數列各 63 列、排序 diff 為空且順序相同（`strategy_id`→`log_commands`）；Group 8 摘要表 E70-E78 九列齊；h3 卡片數 67=67（E74-E78 併「結果不明的失敗」卡，兩文同構） |

## 六維檢查結果

### 1. 自洽性 (Self-Consistency) ⚠️

- 🔴 無。
- 🟡 TC-E36 標題「修改被拒絕（denied）」（:943 表列、:1216 卡標題）與本頁譯註 1 及 `ai-analysis/glossary.md:270-271` 的 denied／rejected 二分衝突：事件 `OrderModifyRejected` 屬「venue 端駁回（rejected）」族，標題卻標（denied）。EN 標題為 "Modify rejected"。卡身事件與說明正確，僅標籤族別錯置。（對照組皆正確：TC-E70/71/96 用「駁回」、TC-E72/73 用「拒絕（denied）」。）
- 🟡 導讀（:8）「每張測試卡附…與對應 Python／Rust 配置」過度宣稱：67 張卡中僅 35 張有 Python 配置（`**Python 配置**` 36 處含煙霧測試 1 處）、32 張無任何配置區塊（與 EN 一致，EN 亦未做此宣稱）。
- 🟡 :1840 Group 9 摘要表頭「名稲」為日文漢字 稲（U+7A32），應為 稱（U+7A31）；全頁另 9 處「名稱」正確。
- 通過面：denied/rejected 區分（除 TC-E36 外）全頁一致；「結論不明（inconclusive）」用語一致；「10 個群組」與實際群組數一致；config 表預設值（`cancel_orders_on_stop=True`、`close_positions_on_stop=True` 等）與各卡敘述一致。

### 2. 矛盾性 (Contradiction) ⚠️（單項）

- 唯一的跨節矛盾即上述 TC-E36 標籤與譯註 1 的衝突（歸自洽面，不重複計分）。
- 時間戳尺度節 ↔ TC-E84/85 無矛盾（秒級精度＋奈秒尺度＝通過 vs 必須奈秒尺度，兩者相容）；smoke test 30 秒／500 ticks／各卡數值與配置表無衝突。其餘全頁無互相矛盾陳述。

### 3. 順序 (Order/Structure) ✅

- h2 順序與 EN 完全對應（前置條件→時間戳尺度→煙霧測試→Group 1-10→配置參考）；ZH 加掛的 導讀／正文（頁首）與 譯註（頁尾）為 corpus 標準包裝。
- h3 卡片順序逐群組數值遞增，Group 4 的 `trigger_limit_order_maintenance_once` 注意段與 EN 同位（表後卡前）；Group 8「結果不明的失敗」併卡位置同 EN（E70 卡之前）。無跳級標題。

### 4. 自包含 (Self-Contained) ✅

- 引用目標全數存在：`ai-analysis/glossary.md`、`ai-analysis/README.md`、`docs/developer_guide/testing.md`、`docs/developer_guide/spec_data_testing.md`、`docs/concepts/execution/policies.md`。
- :1814 連結 anchor `#terminal-reconciliation-provenance` 可解析——對應 `docs/concepts/execution/policies.md:256` 標題 "Terminal reconciliation provenance" 的 slug（EN 原文 :1863 同一 anchor）。
- 譯註 2 對跳號（E30-E36／E40-E44／Group 10 缺 E93/E95/E97/E98）的說明與實際編號分佈核對無誤。

### 5. 內容精準度 (Accuracy) ⚠️

機械逐字項全數通過（證據見文末）：

- TC-ID 71/71 一致；配置表 63 參數列一致；Python kwargs（4 縮排 `key=`）計數與內容一致；Rust builder 呼叫（`.field(`）計數與內容一致；`Order*` 事件名差 +5 全數可解釋（譯註 1 增 `OrderDenied`/`OrderRejected`/`OrderCancelRejected`/`OrderModifyRejected` 各 1，:667 雙語 blockquote 增 `OrderExpired` 1），非漂移。

偏差項：

- 🟡 TC-E05 通過準則（:342）：ZH 為「成交（fill）數量以基準貨幣（base / quote / cost currency）計」，但對齊 blob（=當前 EN:356）明言 "Fill quantity is in base currency."——「（base / quote / cost currency）」為譯文側添加，將單一幣別的規範性準則擴張成三幣別模糊表述，測試者可能誤收 quote/cost 幣別數量為通過。
- 🟡 主動價／被動價 8 處（:435、:437、:565、:580、:594、:1537、:2070、:2092）都以同一詞對「（aggressive / passive price）」括注，兩個相反方向的詞共用同一括注，讀者無法判別映射方向；glossary:161 示範逐詞括注「主動價（aggressive）／被動價（passive）」。另 :565/:580 形成雙層巢狀括號。
- 🟢 :138 `**通過準則**： 日誌…` 冒號後多一個半形空格（全頁唯一）。

### 6. Signal/Noise Ratio ✅（附註）

- 譯文側增值訊號（導讀、譯註 1-4 的 denied/rejected 區分、跳號說明、跨頁設計原則對照）明確；配置表與程式碼區塊為上游參考材料的忠實映射，屬翻譯鏡像頁的必要內容。
- 6 處雙語 blockquote（:16、:22、:667、:1426、:1692、:1706）重複緊鄰的 ZH 譯文（保留 EN 規範句），屬可接受的譯者慣例但為冗餘源，日後若 corpus 慣例改變可一次清除。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟡 | 自洽／矛盾 | :943、:1216 | TC-E36 標題「修改被拒絕（denied）」與譯註 1／glossary 的 denied↔`OrderDenied`、rejected↔`OrderRejected` 族二分衝突；事件為 `OrderModifyRejected`，應作「修改被駁回（rejected）」 |
| 🟡 | 精準 | :342 | TC-E05 通過準則添加「（base / quote / cost currency）」；EN 規範句為 "Fill quantity is in base currency."，譯文擴張且方向模糊 |
| 🟡 | 自洽 | :8 | 導讀宣稱「每張測試卡…對應 Python／Rust 配置」；實際 67 卡中 32 卡無配置區塊（與 EN 一致） |
| 🟡 | 精準 | :435、:437、:565、:580、:594、:1537、:2070、:2092 | 主動價與被動價共用同一括注「（aggressive / passive price）」，方向不可辨；glossary:161 慣例為逐詞括注 |
| 🟡 | 自洽 | :1840 | 「名稲」（U+7A32 日文漢字）應為「名稱」（U+7A31）；Group 9 摘要表表頭 |
| 🟢 | 樣式 | :138 | `**通過準則**：` 冒號後多一個半形空格 |
| 🟢 | S-N | :16、:22、:667、:1426、:1692、:1706 | 雙語 blockquote 與緊鄰譯文重複（既有慣例，非本次缺陷） |

## 改善建議

1. TC-E36（:943、:1216）改「修改被駁回（rejected）」，與譯註 1、glossary 270-271 對齊（EN "Modify rejected"）。
2. TC-E05（:342）刪除「／quote／cost」，還原為「成交（fill）數量以基準貨幣計」以貼合 EN 規範句；若要保留 venue 幣別差異提示，移到注意事項並標明為譯註性質。
3. 導讀（:8）改為「多數測試卡附…配置」或「需配置的測試卡附對應 Python／Rust 配置」。
4. 8 處主動／被動價括注改逐詞形式：主動價（aggressive price）／被動價（passive price），並順帶消除 :565/:580 的巢狀括號。
5. :1840「名稲」改「名稱」；:138 去除冒號後空格。

## 機械驗證證據

- `git hash-object docs/developer_guide/spec_exec_testing.md` → `9fdfb8fe9d3fe7b5b93f037ceeecb9d622ce8547`（= 譯文頁首宣告，exit 0）；`git cat-file -t 55c0e82053` → commit（exit 0）。
- TC-ID 集合：EN/ZH 各 71 個 `sort -u` 後 `diff` 無輸出（exit 0）。
- 配置表參數列：EN/ZH 各 63 列 `sort` 後 `diff` 無輸出（exit 0）；人工全文比對順序相同。
- h3 計數：EN 67／ZH 67。
- label 型錄：`rg -o '^\*\*[^*]+\*\*' | sort | uniq -c` → 注意事項 39、Python 配置 36、Rust 配置 33、其餘單發項；半形冒號變體 `rg '\*\*: '` → 0 命中；全形冒號後帶空格 → 僅 :138。
- Python kwargs／Rust builder 呼叫：`sort | uniq -c` 後 `diff` 皆無輸出（exit 0）。
- `Order*` 事件名：ZH 計數 +5（`OrderCancelRejected`3→4、`OrderDenied`7→8、`OrderExpired`3→4、`OrderModifyRejected`4→5、`OrderRejected`11→12），逐項歸因於譯註 1（:2282）與 blockquote（:667），非譯文漂移。
- 連結目標 `ls` 全存在；anchor 由 `rg '^#{1,4} '` 找到 `docs/concepts/execution/policies.md:256` "Terminal reconciliation provenance" 對應 slug。
- 對齊 blob 內文 `rg 'Fill quantity'` → blob:356 "Fill quantity is in base currency."（TC-E05 偏差之對照證據）。

_檢查層級：L1 靜態全文＋機械字串比對；產出時間：2026-10-17；檢查範圍：單檔內部一致性＋與 EN 之結構／逐字對照（flash 層）。_
