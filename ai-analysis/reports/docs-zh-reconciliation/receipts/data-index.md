# Receipt：concepts/data/index.md（W2a 批次二）

> 工單：docs-zh 對帳——單頁（W2a 批次二）· 2026-10-17
> 對照組：`docs/concepts/data/index.md` @ `2b5a5534e4`（舊對齊）→ `55c0e82053`（EN ref）；diff 1201 行（大量刪除型：Data catalog 與 Data migrations 兩節整節收縮）
> 譯文：`ai-analysis/docs-zh/concepts/data/index.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 164a830c414569bafa7021dcef8f73a0d11ae7aa`

## 1. 逐節分類與處置（以新 EN index.md 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）；B＝新增段落（翻譯）；C＝語義改寫（整節重譯）。節內混合 A+C 者就高按 C。

| # | 新 EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | 頁首導言（# Data） | A | 沿用（EN 僅 non-breaking hyphen→hyphen 機械變換，譯文無感） |
| 2 | Built-in data types 表 | C | `OrderBookDepth10`→`OrderBookDepth` 行重譯：連結文字、說明「固定的買賣兩側前 10 檔價位」→「變動深度的買賣兩側快照」（型別改名＋語義＝可變深度快照）；其餘 11 行沿用 |
| 3 | 表後 message bus 主題段 | A | 重排為兩 bullet（live 串流／資料 pipeline）；語義不變 |
| 4 | Order books 本體 | A | `:::note` 併為正文段落（quote/trade/bar 驅動 `L1_MBP`）；「at every→at each price level」譯文等價無感 |
| 5 | └ Delta flags and event boundaries | C | `F_LAST` bullet 新增兩句譯出（`BacktestNode` 以 `F_LAST` 收批重放的 `OrderBookDeltas`＋apis-and-runs.md 連結）；warning 加標題（`:::warning[缺少 F_LAST 會讓受緩衝的消費者停滯]`，依 execution 群先例） |
| 6 | Instruments | A | 沿用 |
| 7 | Introduction to bars | A | `*bar*`／`*aggregation method*`→bold；譯文同步粗體 |
| 8 | Purpose of data aggregation | A | 沿用 |
| 9 | Aggregation methods 表＋尾段 | A | 沿用；尾段「imbalance and runs bars」改寫為帶括注全形（原譯括注為 term_gate 替換形「imbalance bars / runs bars」雙掛，改為乾淨單掛） |
| 10 | Information-driven bars | C | 兩段重譯：失衡 bar 收盤條件句合併（the absolute *net* … reaches the configured step）、連續 bar 段句構改寫（They reset…, making them…）；`:::note` 併為正文段落 |
| 11 | Types of aggregation 表 | A | 沿用（EN 僅 hyphen 機械變換） |
| 12 | Bar types | C | `:::note` 拆為 4 bullet＋兩段；新增句譯出（時間聚合必須可轉為 duration 與奈秒區間，超大 `DAY`／`WEEK`／`YEAR` 步長被拒絕）；標準/複合分類沿用 |
| 13 | Aggregation sources／字串語法各節／聚合語法範例 | A | 沿用（hyphen 變換） |
| 14 | Working with bars: request vs. subscribe | A | `Sequence[Bar]`；live→句號分句，譯文分號改句號 |
| 15 | Register indicators／Performance considerations | A | 效能清單改 bold 冒號導語形式；語義不變 |
| 16 | Time bar configuration | B | 表格新增 `time_bars_time_zone` 列譯出；新增段落（對齊本地日曆＋紐約 09:30 範例含 code block）＋兩新小節譯出：#### 時區覆寫（訂閱/請求參數、共用實例拒絕不同時區）、#### 日曆邊界（DST 空隙/重複邊界/月末鉗制（clamp）、build delay、UTC 奈秒） |
| 17 | Timestamps 全節 | A | 沿用（句式微調＝分句與措辭，語義不變） |
| 18 | Data flow | A | 段落重排為兩 bullet（live/sandbox vs 回測進入路徑）；「stores it in the Cache (for cached types)」→「將可快取型別存入 `Cache`」措辭同步 |
| 19 | Loading data／Data loaders | A | 刪贅詞「例如」（EN For example→直接引 API）；語義不變 |
| 20 | Arrow IPC wranglers 表 | C | `OrderBookDepth10DataWrangler`→`OrderBookDepthDataWrangler`、回傳 `list[OrderBookDepth10]`→`list[OrderBookDepth]`（型別改名） |
| 21 | Fixed-point precision and raw values | C＋B | 原始值要求：刪「來自 Nautilus 產出的 Arrow 資料」bullet＋新增段（現行 Arrow 欄位 decimal 值用 `Price.from_decimal`／`Quantity.from_decimal`）；warning 加標題（未驗證的原始值）；新增段譯出（`Decimal128(38, 16)`、物理 mantissa 儲存 scale≠model 原始整數 scale、`from_raw()` 僅限現行 model scale 整數）；**舊版原始值修正：語義反轉重譯**——「Arrow 解碼自動修正、免遷移可讀」→「明確遷移修正、執行時查詢前必須先遷移」（相容性 note 併入正文） |
| 22 | Transformation pipeline | A | 沿用（hyphen 變換） |
| 23 | Data catalog | C＋搬移 | 整節收縮為兩句＋catalog.md 連結，新句譯出；rc7 前完整譯文（總覽與架構→Feather 串流與轉換，11 個子節）移頁尾「### 待分流」逐字保留（見 §2） |
| 24 | Data migrations | C＋刪除 | 整節重譯為三句（`nautilus catalog migrate-parquet` CLI＋精度模式連結＋how_to 頁連結）；舊 to_json／to_parquet cargo 工具、兩種遷移流程、最佳實務——EN 已自 docs 全刪且無他頁去處（已驗證 `git grep to_parquet/to_json 55c0e82053 -- docs/` 僅餘無關命中；how_to 頁為 CLI 制），依工單「EN 刪除則譯文刪除」處置＝譯文刪除 |
| 25 | Custom data 本體 | A | 密集段落重排為 3 bullet（Python payload／註冊／Rust payload，bold 導語）；語義不變 |
| 26 | └ Pure Python catalog example | C | 整節重譯：範例改 `@customdataclass()`（imports、class 本體、`NautilusDataType.Custom(...)` 查詢全對新 EN）；新增手寫 class 介面清單、「Arrow schema 要求」3 bullet（`_schema`→`arrow_schema_py()` 退回、必含 `ts_init`、時間戳欄位須 `timestamp("ns", tz="UTC")`）、缺 `ts_init`/型別錯誤即 raise、整數時間戳舊檔走 CLI 遷移 |
| 27 | └ Publishing and subscribing／Cache storage | A | `subscribe_data` 的 client_id 兩情境改 bullet；`publish_data`／`on_data` 段句構微調；語義不變 |
| 28 | └ Publishing and receiving signal data | A | *A signal*→**訊號** bold；語義不變 |
| 29 | Related guides | A | 沿用 |
| 30 | （zh 專屬）導讀／譯註 | — | 導讀改寫（catalog 細節拆往 EN catalog.md、遷移改 CLI、本頁仍為 bar 聚合規則權威）；譯註更新 3 條（時間 bar 加時區/DST 條、F_LAST 加 BacktestNode 收批句、catalog 條改指向待分流）＋改寫 1 條（定點原始值——舊 catalog 處置語義反轉）＋新增 1 條（`@customdataclass()` 介面與時間戳欄位型別） |

統計（依上表 30 列，扣除 #30 zh 專屬列＝29 個 EN 節次）：A 19 節（#1、3、4、6、7、8、9、11、13、14、15、17、18、19、22、25、27、28、29）；B 1 節（#16）；C 9 節（#2、5、10、12、20、21、23、24、26）。EN 新增內容（B 元件）全數譯出：`time_bars_time_zone` 表列＋時區範例＋時區覆寫＋日曆邊界、`Decimal128(38, 16)` 段、from_decimal 段、F_LAST 的 BacktestNode 兩句、自訂資料 Arrow schema 要求。EN 刪除內容：catalog 11 子節＝搬移（待分流暫存）；遷移工具細節＝真刪除（無去處，譯文同步刪除）。

## 2. 待分流清單（catalog.md 譯文完成後搬移）

頁尾小節「## 待分流」收錄，內容逐字保留（已 diff 驗證僅標題加「（待搬移至 catalog.md）」後綴），附 EN 去向譯註：

| 內容塊 | 去向 |
|---|---|
| 總覽與架構／初始化／檔案系統協定與儲存選項／寫入資料／檔案命名與資料組織／讀取資料／`BacktestDataConfig`（核心參數＋基本用法＋雲端儲存過濾＋`BacktestRunConfig` 整合＋資料載入流程）／直接存取 catalog／查詢與過濾（含 chrono-tz warning）／Catalog 操作（重設檔名／整併／依期間整併／刪除資料範圍）／Feather 串流與轉換 | `docs/concepts/data/catalog.md`（EN 新頁，ZH 譯頁待 W2b 建立）——搬移時**必須以當時 EN 重對齊**，EN 搬移時同步改寫：`OrderBookDepth10`→`OrderBookDepth`、`delete_data_range(...)` 改收 `NautilusDataType`、`LiveNodeConfig` 新增 `streaming` 欄位（Feather 直寫）、Jiff 0.2.35→0.2.38 等；不可逐字照搬 |

w0-mapping 已登錄的 `order_book_depth10` catalog API key 字面（舊譯刪除資料範圍節）隨該節進入待分流，處置不變（等 W2b catalog 頁對新 EN 重判）。

## 3. C 類重譯要點（每節最易錯三件事）

- **#2 內建型別表（OrderBookDepth）**：① 說明從「固定前 10 檔」變「變動深度快照」——不是加檔數而是語義全變，不可沿用舊句；② 連結目標 W0 已改 `order_book_depth.md`，本次連結文字補上（舊譯文字仍寫 `OrderBookDepth10`）；③ 表內其餘 11 行勿順手改（EN 未動）。
- **#5 F_LAST bullet**：① 新增的是「`BacktestNode` 也以 `F_LAST` 收批每個重放的 `OrderBookDeltas`」——主詞是 BacktestNode 不是 DataEngine，兩者行為不同句；② 連結去 backtesting/apis-and-runs.md（ZH 未譯，指 EN 全路徑）；③ warning 標題是給讀者的警示語，用標題語法非正文語氣。
- **#10 資訊驅動 bar**：① 失衡 bar 收盤條件新句把「絕對值」併入第一句（the absolute *net* … configured step）——「絕對」修飾的是淨活動不是步長；② 連續 bar 段刪「Unlike imbalance bars」對比句，直譯新句構即可，勿保留舉譯的對比框架；③ 兩家族詞（失衡 bar／連續 bar）每次出現皆須括注（term_gate B 對）。
- **#12 Bar types 新句**：① 「Time aggregations must also convert to a duration and nanosecond interval」＝可轉換性要求，不是「會轉換」；② 「oversized … step is rejected」＝拒絕（建構失敗），不是截斷；③ 該句接在 DAY/WEEK/YEAR 不受限規則之後，是「不受限但仍有限度」的轉折，勿譯成獨立新規則。
- **#20 wrangler 表**：① 兩處改名（類別名＋回傳型別）都要改，只改一處即不同步；② `OrderBookDepth`（無 10）對應 `order_book_depth` 目錄語境，勿與待分流區的 `order_book_depth10`（舊 catalog 目錄名）混淆；③ 其餘四列 EN 未動。
- **#21 定點原始值**：① 語義反轉是本次最高風險點——舊文「Arrow 解碼自動修正→免遷移可讀」、新文「**明確遷移**修正→執行時查詢前**必須**遷移」，否定詞與條件全變；② 新增 `Decimal128(38, 16)` 段的「物理 mantissa 用儲存 scale」≠「model 原始整數 scale」——兩種 scale 區分不可塌縮；③ 「For decimal values from current Arrow columns use from_decimal」是替代指引（rather than from_raw），不是新增合法來源。
- **#23 資料目錄**：① EN 是收縮＋外連，不是刪除——主節留兩句＋catalog.md 連結；② 搬移的 11 子節必須逐字進待分流（已 diff 驗證），改寫會破壞 W2b 搬移基準；③ 譯註同步指向待分流，否則讀者以為內容散失。
- **#24 資料遷移**：① 新機制是 CLI（`nautilus catalog migrate-parquet`）不是 cargo bin（to_json/to_parquet 已退役）；② 連結兩處：precision mode（installation.md）＋how_to/migrate_parquet_catalog.md；③ 舊譯的「先小資料集測試／備份／staging」最佳實務在 EN 已無對應，不可殘留。
- **#26 自訂資料範例**：① `@customdataclass()` 自動生成序列化方法＋schema＋時間戳，時間戳「傳入但不宣告欄位」；② 查詢改 `NautilusDataType.Custom("MarketTickPython")`（字串 key 已非型別字串直呼）；③ 時間戳欄位型別錯誤或缺 `ts_init` 是 **raise**（fail-closed），不是警告。

## 4. 新術語待辦（glossary 未收，首現已括注或保留原文）

| 術語 | 處置 | 建議 |
|---|---|---|
| variable-depth（OrderBookDepth 說明） | 譯「變動深度」未括注 | 詞組隨型別語境，可不收 |
| time zone override／calendar boundary | 譯「時區覆寫」「日曆邊界」 | 高頻後再議 |
| DST gap／repeated boundary／month-end clamping | 譯「DST 空隙」「重複邊界」「月末鉗制（clamp）」（clamp 依 fill-models 頁先例） | 若 DST 時區文件增多可收「鉗制（clamp）」 |
| `@customdataclass`／`NautilusDataType` | API 名依機械規則保留原文 | 無需收 |
| mantissa／storage scale | 保留原文（mantissa）／「儲存 scale」 | Arrow 語境，暫不收 |

無自改 glossary。

## 5. 未涵蓋變更＝零聲明

本頁 2b5a5534e4..55c0e82053 全部 diff hunk 已逐節分類處置（§1 表 30 列涵蓋新 EN 全部節）；無未處置 hunk、無 TODO 殘留（`rg -n "TODO" 本頁` 零命中——本頁原本即無 TODO 標記）。

## 6. 驗證輸出節錄

本頁交付時點（僅本頁＋本 receipt 在 working tree 時）：

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1721 link(s) all resolve
exit=0（corpus 全綠；含本頁新增 catalog.md／how_to／apis-and-runs 連結）

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[OK] term_gate: 266 strict B-pairs, 0 bare occurrences
exit=0
```

（第一次跑 term_gate 曾 FAIL 2 筆＝本次新譯「連續 bar」兩處裸譯，已補括注後歸零；link_check 前後皆綠。依工單禁跑 `--drift --en-ref`，commit 後由主 session 統一驗。）

收尾時複跑（此時 working tree 已出現並行 worker 的 4 檔變更，見 §7）：link_check exit=0（1744 links，含並行檔新增連結）；term_gate exit=1＝5 findings **全在 `developer_guide/adapters.md`**（並行變更引入，非本頁）。本頁隔離複驗＝以 term_gate 同一解析邏輯單掃 `concepts/data/index.md`：**0 bare findings**（本頁 0 findings 硬要求達成；corpus FAIL 歸因＝非本頁）。

## 7. 並行變更聲明

本工單開始時 `git status --porcelain` 為乾淨 working tree（僅本頁與本 receipt 陸續入列）。收尾時偵測到並行 worker 變更：`ai-analysis/docs-zh/concepts/data/networking.md`、`developer_guide/adapters.md`、`developer_guide/rust.md`、`developer_guide/spec_exec_testing.md`（M，非本工單所動、未審未改）。gate 計數差異先歸因再解讀：link_check 1721→1744（並行檔新增連結，仍全綠）；term_gate 0→5 findings 全位於 adapters.md（並行檔引入，本頁隔離複驗 0）——收 gate 時主 session 應以並行工單的完成態為準重跑。
