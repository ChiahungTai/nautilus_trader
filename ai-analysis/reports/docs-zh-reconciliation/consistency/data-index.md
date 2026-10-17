# consistency 六維單檔檢查：data/index.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/index.md` | **評分**: 93/100

檢查基準：全文完整讀取 1091 行（非 diff）；對照 EN 原文 `docs/concepts/data/index.md`（現行 working tree 版）；「待分流」banner 事實宣稱逐項對照現行 EN `docs/concepts/data/catalog.md` 機械驗證。檢查日期：2026-10-17。

工作單四個重點（待分流 11 子節／遷移語義反轉／OrderBookDepth 改名殘留／to_json-to_parquet 孤兒引用）全部以機械證據覆核，結論見各維度與下方彙總。

### 1. 自洽性 ✅（含重點 1、2、3）

- **重點 3（OrderBookDepth 改名殘留）— 正文零殘留**：內建型別表 `index.md:23` 為 `OrderBookDepth`（= EN `index.md:15`）、wrangler 表 `index.md:508` 為 `OrderBookDepthDataWrangler`（= EN `index.md:554`）。`rg "OrderBookDepth10|order_book_depth10"` 全頁僅 3 處：`index.md:851`（待分區暫存譯文）、`index.md:1059`（同上）、`index.md:718`（banner 本身記錄改名事實）——皆在宣告過期的暫存區或其狀態標示內，正文（1-714 行）乾淨。
- **重點 1（待分流 11 子節）**：`## 待分流` 下 `###` 子節共 11 個（`index.md:720`、`726`、`740`、`772`、`802`、`827`、`845`、`960`、`964`、`987`、`1088`），全部帶「（待搬移至 catalog.md）」後綴，無漏標；banner（`index.md:718`）在區塊頂部。banner 列舉的四項 EN 改寫逐項對照現行 EN catalog.md 全數屬實：`OrderBookDepth10`→`OrderBookDepth`（`catalog.md:214`）、`delete_data_range(...)` 收 `NautilusDataType`（`catalog.md:389`、`506-508`）、`LiveNodeConfig` 新增 `streaming` 欄位（`catalog.md:343`）、Jiff 0.2.35→0.2.38（`catalog.md:373`）。「ZH 譯頁待建立」（導讀 `index.md:9`）↔「待 W2b 建立」（banner `index.md:718`）↔ 譯註 `index.md:712` 三處口徑一致。
- **重點 2（免遷移→必須明確遷移反轉）**：正文 `index.md:536`「這些 catalog 在執行時查詢前必須先完成明確遷移」↔ 資料遷移節 `index.md:571`（`nautilus catalog migrate-parquet`）↔ 導讀 `index.md:9` ↔ 譯註 `index.md:713`「處置已反轉——須先…明確遷移才能執行時查詢（rc7 前文件為 Arrow 解碼自動修正、免遷移可讀）」四處一致。`rg "免遷移|自動修正"` 僅命中 `index.md:713` 的歷史對比子句（顯式標注為 rc7 前舊語義），全頁無任何地方以現在式宣稱舊語義。
- 譯註 `index.md:712` 所列「硬約束（單身分＋`ts_init` 升序＋`OSError`＋檔名時間戳範圍）待搬移時併入」與暫存區內容（`index.md:800`、`804`、`821-825`）及現行 EN（`catalog.md:151`、`185-186`）三方可互相印證，宣稱準確。
- 數量宣稱自洽：導讀「十二種內建市場資料型別」= 表格 12 列；「18 種聚合方法」= 聚合表 18 列（與譯註 `index.md:709`「18 種」一致）。
- 術語統一：「金融商品（instrument）」「即時交易（live trading）」「主動方（aggressor side）」「門檻／資訊／時間」分類詞、「哨兵值（sentinel）」全篇一致；EN 註記格式與 sibling 頁同款。

### 2. 矛盾性 ✅

- 正文內部無互相矛盾陳述。時間戳表、DataEngineConfig 表、聚合輸入表與前後文敘述互洽。
- 暫存區與現行 EN 的分歧（型別名、字串簽名、Jiff 版本、StreamingConfig 存在性）皆屬「已宣告過期」內容，由 banner「搬移時必須以當時 EN 為準重對齊…不可逐字照搬」統攝，不構成本頁矛盾——唯一缺口見問題清單 🟡（列舉未涵蓋兩處語義級反轉）。
- `index.md:536`「修正會在 Arrow 解碼時增加少量工作」與前句「必須先完成明確遷移」並讀有歧義（解碼發生在遷移程序內還是查詢時）——EN 原文 `index.md:593-594` 結構完全相同，譯文忠實繼承，非譯者引入（見 🟢）。

### 3. 順序 ✅

- 章節順序與 EN `docs/concepts/data/index.md` 逐節 1:1：內建型別表 → Order books（→ Delta 旗標）→ Instruments → Bar 與聚合（13 個子節含 4 個範例子節、時區覆寫、日曆邊界）→ 時間戳（5 個子節）→ 資料流 → 載入資料（4 個子節）→ 資料目錄 → 資料遷移 → 自訂資料（4 個子節）→ 相關指南（6 項同序）。無跳級（最深 ####，皆在 ### 之下）、無編號斷序。
- ZH 模板增補節（導讀／正文置頂、譯註／待分流置尾）位置與 sibling 頁（`synthetics.md`、`networking.md`、`data/order_book_deltas.md` 等）一致。

### 4. 自包含 ✅

- 全部 27 個引用（25 檔案＋2 目錄）機械驗證存在：12 個型別指南、message_bus、apis-and-runs、architecture、catalog、migrate_parquet_catalog、installation、custom_data、options、greeks、cache、adapters、instruments/、tutorials/、`ai-analysis/glossary.md`、`ai-analysis/README.md`——全數 OK。
- 5 個 anchor 對照目標檔標題實存：`message_bus.md:19`（Topic hierarchy）、`apis-and-runs.md:154`（Order book delta replay）、`architecture.md:148`（Environment contexts）與 `:168`（Data flow: life of a quote tick）、`installation.md:441`（Precision mode）；`EN index.md#custom-data` 對應 EN `index.md:636`（## Custom data）。
- **重點 4（to_json/to_parquet 孤兒引用）**：`rg to_parquet` 0 命中；`to_json` 僅 `index.md:621`（手寫 class 介面：`to_json()`/`from_json()` 等）與 `index.md:676`（`custom.to_json_bytes()`），兩處皆為現行 EN 對應內容（EN `index.md:691-693`、`:756`），非已刪舊節的殘留。全文所有「見…」交互引用逐條解析，無指向已刪段落或不存在 anchor 的孤兒。
- Freshness 宣稱準確：`git hash-object docs/concepts/data/index.md` = `164a830c414569bafa7021dcef8f73a0d11ae7aa`，與檔頭 `index.md:4` EN blob 宣稱逐字一致；對齊 commit `55c0e82053` 存在（`git cat-file -t` = commit）。

### 5. 精準度 ✅

- 逐欄對照 EN 全部吻合：內建型別表（12 列名稱/連結/分類）、聚合方法表（18 列含分類：門檻×5、資訊×3、價格×1、時間×8）、資訊驅動變體表、聚合輸入表、request/subscribe 表、DataEngineConfig 表（7 選項同名同型別同預設，`time_bars_time_zone`/`None` 等逐字）、時間戳典型含義表（9 列同序）、wrangler 表（5 列含 `list[OrderBookDepth]`）。
- 型別名／API 名無漂移：`RecordFlag`、`F_SNAPSHOT | F_LAST`、`BarType.from_str` 語法模板、`Decimal128(38, 16)`、`FIXED_SCALAR`、`@customdataclass()`、`timestamp("ns", tz="UTC")` 與 EN 逐字一致。
- banner 與譯註的事實宣稱（四項 EN 改寫、rc7 前語義、`Decimal128(38, 16)`、catalog 硬約束）經機械驗證全數屬實（見維度 1 證據）。

### 6. Signal/Noise ✅

- High Signal 充分且已驗證：譯註六條各承載非顯而易見知識——前視污染規則源（`index.md:710`）、`F_LAST` 飢餓硬規則（`:711`）、`from_raw()` 整除性陷阱與處置反轉（`:713`）、`@customdataclass` schema 硬檢查（`:714`）；導讀對 mosaic 數據鏈給出權威分界（本頁 vs catalog.md 為準的議題切分）。待分流 banner 是有效的狀態/風險標示（非元資訊噪音）。
- Low Noise：範例與表格為 EN 逐字同構內容（翻譯忠實性要求，非 ZH 增噪）；7 處 EN 關鍵句引塊（`index.md:58`、`338`、`444`、`450`、`561`、`825`、`1086`）屬 docs-zh 模板慣例（可 grep 的原文錨點），與 sibling 同款。
- 引用語法：全部為 `[描述](path)` 形，無 `@` transclusion、無裸 URL（外部連結僅 parquet.apache.org 與 Databento docs 兩處正文內合法出現）。
- 暫存區 376 行（`index.md:716-1091`，佔全頁 34%）為宣告過期內容——S-N 成本已知且為過渡態設計（W2b 搬移後消失），標示紀律完整，不扣 gateway 分（見 🟢 建議追蹤）。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（待分流） | 718 vs 851, 871-929, 1090 | banner 分歧清單列四項＋「等」，但暫存區另含兩處**語義級**反轉僅由「等」覆蓋：(a) `index.md:1090` 宣稱「並未為 `BacktestNode` 提供 `StreamingConfig`」，現行 EN `catalog.md:544-545` 已明載 `StreamingConfig(writer_path=..., catalog=DataCatalogConfig(...))` 存在——否定反轉，W2b 搬移者若信賴該句會寫出與事實相反的陳述；(b) 暫存區 `BacktestDataConfig` 全部範例用字串 `data_type="QuoteTick"`（`index.md:871` 等），現行 EN 已改收 `NautilusDataType` 列舉（`catalog.md:213`、`241`）——超出 banner 中「`delete_data_range(...)` 改收 `NautilusDataType`」的字面範圍。 |
| 🟢 | 精準度 | 536 | 「修正會在 Arrow 解碼時增加少量工作」與前句「執行時查詢前必須先完成明確遷移」並讀有歧義（解碼指遷移程序內或查詢時）；EN `index.md:593-594` 原文同構，譯文忠實繼承、非譯者引入。可加譯註或向上游反饋。 |
| 🟢 | 自包含 | 485 | 「定義並發布其他資料型別見[自訂資料](…/docs/concepts/data/index.md#custom-data)」連到 EN 頁 anchor（EN 原文為自頁 anchor `#custom-data`）；ZH 本頁即有「## 自訂資料」節，連本頁 anchor 對 ZH 讀者更直接。與全頁「連 EN」慣例一致故非缺陷，屬可改善的讀者動線。 |
| 🟢 | Signal/Noise | 716-1091 | 暫存區佔全頁 34%（376/1091 行），頁面過渡期 S-N 偏低為已知成本；依賴 banner＋逐節後綴防呆。W2b 搬移後應歸零，建議在 wave-plan 追蹤。 |
| 🟢 | 自洽 | 80, 101-103, 435 | glossary 機械插入式「成交（fill）量」讀感生硬（「Traded volume」譯為「成交量」即可，「fill」註記插在中綴）；全篇一致無漂移，純文風議題。 |

### 改善建議
1. （🟡）在 `index.md:718` banner 括號中補入第五、六項：`StreamingConfig` 已存在（runtime staging，EN `catalog.md:542-558`）與 `BacktestDataConfig.data_type` 改收 `NautilusDataType` 列舉（EN `catalog.md:213`）——將「等」承載的語義反轉顯式化，降低 W2b 搬移者只修四項的風險。
2. （🟢 可選）`index.md:536` 加一句譯註釐清「解碼」指遷移程序內的 Arrow 解碼；或向上游提出 EN 措辭澄清。
3. （🟢 可選）`index.md:485` 改連本頁 `#自訂資料` anchor（或維持現況，與全頁連 EN 慣例一致）。
4. （🟢 追蹤）W2b 建立 `docs-zh/concepts/data/catalog.md` 時，以當時 EN 為準重對齊（banner 主規則），搬移後刪除本頁「## 待分流」全區與譯註 `index.md:712` 的暫存指示。

### 結論
六維全部通過，無 🔴。工作單四重點全數過關：待分流 11 子節標示齊全且 banner 宣稱經機械驗證屬實；遷移語義反轉在導讀/正文/譯註三層一致且舊語義僅存於顯式歷史對比；OrderBookDepth 改名正文零殘留（殘留僅在宣告過期的暫存區且被 banner 記錄）；to_parquet 零命中、to_json 兩處皆現行內容、無孤兒引用。EN blob hash 逐字吻合（freshness 準確）。唯一 🟡 為 banner 分歧清單未顯式涵蓋兩處語義級反轉（StreamingConfig 存在性、data_type 列舉化），建議 W2b 前補入。可過 gate。
