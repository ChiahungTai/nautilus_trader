# 文檔品質檢查報告 — concepts/data/catalog.md

**檔案**: `ai-analysis/docs-zh/concepts/data/catalog.md`（500 行，working tree 未 commit 版本，W2b 新頁批）
**基準**: EN `docs/concepts/data/catalog.md`（559 行，blob `31b05a208305b87005968b5bd14781a1d097cd9d`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔（flash）· 新頁批複驗
**整體評分**: **97/100**（🔴 0／🟡 0／🟢 1）

工單重點三項（吸收 11 節融合無縫／StreamingConfig 反轉語義／壓縮與列群組新節）逐項獨立驗證，全部成立，見機械驗證證據表。

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `31b05a20…`；`git status --porcelain` 乾淨 → **對齊新鮮** |
| 標題對位 | 結構腳本（`.agent-tmp/consistency_check.py`，略過 導讀/譯註、剝離 `## 正文` 標記行） | **24/24 同序同級**（1 H1＋12 H2＋11 H3，含 `### Recover from overlapping file names` 新子節）；ZH 另有導讀/譯註兩個 house 節 |
| code blocks | fence 抽取 byte diff | **14/14 IDENTICAL**（186/387/163/251/286/280/1029/447/1200/221/194/320/591/428 bytes——含 `131,072`、`65_536`、`1_000_000 USD`、`MakerTakerFeeModel(maker_rate=Decimal("0"),…)`、全部 UNIX 奈秒字面值） |
| 行內 token | 腳本反查 | EN 205 個（156 uniq）**0 missing**（含全部 storage option 鍵、`NautilusDataType.*` 列舉、`catalog_fs_rust_storage_options`、`batch_deltas`） |
| 表格列 | pipe 行計數 | **20/20**（協定表 7＋配置表 4＋codec 表 8＋壓縮欄位表 4，皆含表頭分隔；按節對位一致） |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（330 strict B-pairs, 0 bare occurrences；receipt 記錄的「葉層資料目錄」碰撞已修為「葉層資料夾」，現況歸零） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（1968 links all resolve，含 migrate_parquet_catalog／stream_parquet_catalog／apis-and-runs#order-book-delta-replay 三新目標與錨點） |
| 舊語義殘留 | `rg "OrderBookDepth10\|0\.2\.35\|2026c\|並未"` | 各 1 hit 且**全部位於譯註 498 行的歷史引文**（四處分歧改寫的對照記錄）；正文（house-strip 後 487 行）零殘留 |
| 11 節吸收（工單重點①） | `wc -l`＋`rg "待分流"`＋stub 對照 | index.md **1091→714 行**（receipt 宣稱吻合）；「## 待分流」整節移除、僅餘譯註 712 行完成敘述；EN index.md:620-624 "Data catalog" stub ↔ ZH index.md:563-565 導讀 stub 逐句同構（連結指 EN 新頁）；README:86 catalog 列 ✅＋譯文連結。**融合無縫成立**：無重複內容（舊節關鍵詞在 index.md 僅餘 stub 一句）、無孤兒段落 |
| StreamingConfig 反轉（工單重點②） | EN 544-547 vs ZH 485 逐句 | 反轉屬實且方向正確：ZH「**可以**…以 `StreamingConfig(writer_path=..., catalog=DataCatalogConfig(...))` 將其升級進 catalog」「在**升級成功之後**才對 catalog 查詢可用」＝EN 肯定語義；舊否定（「並未為 `BacktestNode` 提供」）正文零殘留（僅譯註歷史引文）；promotion on close／`promotion_interval_ms` 掛鐘（wall-clock）vs 供應時鐘／保留 Feather 來源三要素齊 |
| 壓縮與列群組新節（工單重點③） | EN 79-119 vs ZH 78-112 逐項 | 全新節完整：`DataCatalogConfig` 三欄位（10,000／`zstd` 等級 1／131,072）＋codec 名稱↔代碼表（0/1/2/4/5/6）＋零值建構失敗＋`params` 拒絕＋lz4/lz4_raw 同指 `LZ4_RAW`（代碼 5 vs Parquet 編號 7、Hadoop 框架保留可讀）＋LZO 建構期失敗——逐句屬實 |
| 數字核對 | 對照 EN@ref | IANA 2025b/2026e、chrono-tz 0.10.4、Jiff 0.2.38、1704067200000000000 系列全部一致 |

## 檢查結果

### 1. 自洽性 ✅

- 資料目錄（data catalog）全頁逐次括注（13、17、498 行等）；金融商品（instrument）／判斷述詞（predicate）／處理器（handler）／登錄表（registry）／資料完整性（data integrity）B 詞括注一致；「標準目錄」（canonical directories，165 行）與譯註 500 行「標準目錄／舊版布局」同形。
- 導讀（9 行）六要點（儲存後端／壓縮列群組／寫入約束／檔名組織／型別化查詢／Feather 升級）與正文一一兌現；「十二種內建市場資料型別」與 index.md 導讀同數。
- 🟢-1：**葉層一詞兩形**——382 行「每個葉層目錄，包括自訂布局」（EN:421 "each leaf directory"）vs 392 行「每個葉層資料夾」（EN:438 "each leaf data directory"）。EN 自身兩形（leaf directory／leaf data directory），ZH 鏡像為兩形尚屬對位，但 392 行「葉層資料夾」是 term_gate 碰撞修復後的既定形（receipt §3），382 行未跟隨；同頁 10 行距離內兩形並存，建議統一為「葉層資料夾」。

### 2. 矛盾性 ✅

- 重疊寫入語義三處互證不矛盾：warning（170 行「預設拋 `OSError`」）↔ 寫入約束句（142 行）↔ 譯註 499 行「拒絕非不相交（non-disjoint）的區間」——刻意重疊才 `skip_disjoint_check=True` 的條件一致。
- 「升級成功後才可查詢」（485 行）與「暫存沖刷與 catalog 提交是兩個分離的步驟」內部自洽；「從重疊檔名恢復」子節的失敗語義（386 行「失敗時每個檔名保持不變；在失敗目錄之前重設的目錄保留其新名稱」）與 5 步程序的備份警告（381 行「中途 I/O 失敗可能留下部分已改名」）相容。
- 刪除範圍三 bullet（449-451 行）與 `delete_data_range` 支援清單（453 行）、`Instrument` 拒絕（456 行）無衝突。

### 3. 順序（對照 EN）✅

24 個標題（12 H2＋11 H3）與 EN 1:1 同序（機械抽取）；4 個 admonition（info×1／warning×2／danger×1）同型同位；「從重疊檔名恢復」新子節位於「重設檔名」之後、「整併 catalog」之前＝EN 節序。

### 4. 自包含 ✅

- 8 個 markdown 連結全解析（corpus link_check 1968 全綠）；`../../../../docs/how_to/migrate_parquet_catalog.md`、`stream_parquet_catalog.md`、`apis-and-runs.md#order-book-delta-replay` 三個新目標與錨點逐一驗存在。
- 1 個外部 URL（parquet.apache.org）完整；檔頭 hash 三鏈一致。

### 5. 精準度 ✅（工單三重點全數屬實，見證據表末四行）

- 14 個 code block 逐位元組相同；`NautilusDataType` 列舉 12 個值（197 行）與 EN 213-215 行逐項同序同名；`delete_data_range` 只收 `NautilusDataType`、`NautilusDataType.Custom("MarketTickPython")`、`NautilusDataType.Instrument` 拒絕三處 API 語義逐字。
- 時區警示（344-346 行）兩個資料庫版本對（chrono-tz 0.10.4/IANA 2025b vs Jiff 0.2.38/IANA 2026e）與 EN 372-374 行一致；RustSec 忽略項建議句完整。

### 6. Signal/Noise ✅

- 導讀一段完成樞紐定位＋頁面遷移史（rc7 前位於 data 索引頁）；譯註三條皆高價值：首條四處分歧改寫（否定反轉／列舉化／操作 API 引數／時區版本）是本頁遷移的核心決策記錄，次條寫入器硬約束、末條新增內容清單＋fail-fast 設計註記。
- 表格逐欄譯且鍵名/列舉值/數字保留原文；無重複段落、無投機括注；舊金句 blockquote 已隨 EN 移除（receipt 宣稱經目視複核屬實）。

## 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽性 | 382（對 392） | 「葉層目錄」vs「葉層資料夾」同頁兩形（EN 源為 leaf directory／leaf data directory 兩形）；392 行為 term_gate 碰撞修復後既定形，建議 382 行統一。 |

## 改善建議

1. （🟢 可選）382 行「每個葉層目錄」→「每個葉層資料夾」，與 392 行及 receipt §3 既定形統一；單點改動。
