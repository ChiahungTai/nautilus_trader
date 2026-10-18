# consistency 六維單檔檢查：custom_data.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/custom_data.md` | **評分**: 96/100

檢查基準：全文完整讀取（362 行，非 diff）；對照 EN 原文 `docs/concepts/custom_data.md`（395 行，working tree 與 `55c0e82053` dump 兩 source 同 blob）；3 個 code block 以 Python 腳本抽取＋byte diff（`uv run --project python --no-sync python .agent-tmp/cd-consistency/compare.py`，輸出重導 `.agent-tmp/cd-consistency/compare-out.txt` 再讀，exit=0）；跨頁對照對象相關節完整讀取——`ai-analysis/docs-zh/concepts/data/index.md`（自訂資料節 573-700、串流/待分流節 712-1090）、`message_bus.md`（自訂資料發布 155-188、envelope 段 324-348、譯註 607-613）、`backtesting/` 九頁（Feather 語彙掃描）、EN `docs/concepts/data/catalog.md`（disjoint 語彙）；舊語義殘留掃描含 corpus 層；glossary 宣稱逐條驗證；R5 四項對 `crates/` 取證引 file:line。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `5fa74a9912744c97f120819ec6e981e73e1e3543`：`git hash-object docs/concepts/custom_data.md` 實算完全一致；`git status --porcelain` 該 EN 檔乾淨（working tree EN 零變更）——freshness 宣稱準確（indexed identity 對比）。
- 宣稱 ref `55c0e82053` 為 HEAD 祖先（`git merge-base --is-ancestor` exit=0）；`git show 55c0e82053:docs/concepts/custom_data.md | git hash-object --stdin` 同為 `5fa74a99`。該檔在 HEAD 歷史中最後改動 commit 為其祖先 `474ec3305e`（release commit `55c0` 未再觸檔、blob 未變）——「最後對齊 55c0e82053」語義成立。
- ZH 檔為未 commit 修改狀態（` M`，工單明示正常）。
- code block：3/3（mermaid sequenceDiagram×2、flowchart×1）與 EN **逐位元組相同**（777／364／370 bytes，腳本 `ALL_FENCES_BYTE_EQUAL=True`），無翻譯介入面。
- 舊語義殘留掃描（本檔 0 命中為過）：`rg '持久化不可用|不會轉換|未來版本|OrderBookDepth10|engine/mod'` → 舊警告語義三否定句＋`OrderBookDepth10`＋舊路徑 `engine/mod.rs` 全 0 命中；唯一 `OSError` 命中在 361 行譯註、屬引用 data/index.md:712「重疊保護 `OSError`」的橋接語境（見第 5 節核實），非舊警告殘留。corpus 全域再加 `未來版本將` 同 0 命中。
- 舊限定詞掃描：`rg '覆寫|既有原生'` → 195 行「既有原生 JSON／Arrow 處理器（handler）」為 EN 保留 native 處（EN:209 "existing native JSON/Arrow handlers"）的鏡像；198 行冪等覆寫句「不會覆寫既有的處理器（handler）」無「原生」——EN 刪除 native 處（EN:213 "do not overwrite existing handlers"）正確跟隨，兩處分工未被平均化。
- 新詞用形：「關閉時升級（promotion on close）」262 行正文首現括注＋361 行譯註條目（term-name 語境重複全形）同型；「非不相交（non-disjoint）」同雙現同型；`promote_on_close=False` 參數名保留。corpus 掃描兩詞僅本檔命中（首現宣稱屬實）。

### 1. 自洽性 ✅

- **用語家族貫穿**：「自訂資料」＝glossary 自然化詞（glossary.md:396 custom data→自訂資料），全頁單一用名無客製/自定義變體；B 詞成對紀律機械驗證——`rg --pcre2` 裸用掃描（包裝器/處理器/抽取器/登錄表/信封/主題/回呼/訊息匯流排/資料引擎）僅「持久化」命中，而「持久化（persistence）」為譯註 360 行明載的自然化用語（與 B 詞「持久（durable）」交付語義區隔），其餘 B 詞全成對出現。
- **registry 語彙**：「全行程登錄表（registry）」單一用名（8、80、82、183-184、237、253 行），無註冊表/登記表變體；「登錄表（registry）模組」H3 與 `crates/model/src/data/registry.rs` 路徑指涉一致。
- **路徑布局語彙分工**：寫入側 `data/custom/<type_name>/<identifier...>`（140、243 行）與讀取側 `data/custom/{TypeName}`（261、268 行）兩套語彙各自單一，268 行「讀取只使用 `data/custom/{TypeName}`」劃界明確；導讀 8 行以「寫入路徑…讀取只認…」正確概括分工，與正文零偏離。
- **registration precedence 敘事鏈自洽**：清單步驟（195 行：已註冊原生抽取器＋既有原生 handler 優先→否則 Python wrapper）↔ 冪等段（198 行：不覆寫→first-wins→衝突 `ValueError`→重啟行程）互相咬合——first-wins 是「不覆寫」的 Arrow 具體化、`ValueError` 是「不同 class 掛 Rust 型別名」的硬拒絕、重啟是 schema 修正後的唯一退路，三句與清單無張力。
- **promotion on close 語義鏈自洽**：262 行（手動轉換才設 `promote_on_close=False`／預設升級／已升級 session 重寫同一 `ts_init` 區間遭拒）↔ 265 行 info（要略過暫存就 `ParquetDataCatalog.write_custom_data` 直寫）——拒絕語義在 catalog 端、替代路徑在直寫，兩者互補封閉，與寫入流程 7 步（229-241 行）無重疊矛盾。
- **信封（envelope）跨節一致**：114-124 行 H4 定義（`type`／`data_type`／`payload`）與 message_bus.md:324-348 使用側（「信封（envelope）必填 `type` 與 `payload`。`data_type` 在入口（ingress）端可選」）結構契約吻合——兩頁同指 `CustomData` JSON 外殼。

### 2. 矛盾性 ✅

- 頁內無自相矛盾。寫入驗證（234-236）↔ 查詢對稱句（257）↔ info 直寫路徑（265）鏈條封閉；高階模型表（41-42 行兩種模式）與註冊/包裝器後端兩節分工一致。
- **跨頁 data/index.md 互證一致**：該頁 629 行「若 `ts_init` 缺失或任一時間戳欄位型別錯誤，`write_custom_data` 會直接報錯，而不是寫出無法查詢的檔案」與本頁 234-236 行兩條件逐字同族；585 行 `@customdataclass` 供應 `ts_event`／`ts_init` 與本頁 173 行 schema 要求承接；API 名（`register_custom_data_class`／`write_custom_data`）兩頁一致；581 行「登錄表（registry）、包裝器（wrapper）與持久化架構見自訂資料」分工指向明確、無重複定義衝突。
- **message_bus.md 互容**：該頁譯註 609 行「Python 的受支援路徑自此有三條（主題（topic）訊息、自訂資料、訊號）」與本頁 runtime 整合節（326-329 行 msgbus 發布／switchboard 推導主題（topic））互容；155/177/188 行 `DataType`＋`CustomData` 路由用語與本頁 138 行主題（topic）推導語義一致。
- **唯一跨頁張力（非本頁缺陷）**：data/index.md:1088-1090 待搬移暫存節稱「並未為 `BacktestNode` 提供 `StreamingConfig`」，與本頁 262 行關閉時升級（promotion on close）預設行為所預設的 streaming session 存在性方向相反——但該頁 712 行搬移前言已自標「暫存譯文稱『並未提供 `StreamingConfig`』——現行 EN 已明載存在（否定反轉，搬移時須改寫）」，屬 W2b 搬移範圍的已登記事項；本頁對 EN 是正確側。詳問題清單 🟢-1。
- `backtesting/` 九頁 Feather 語彙 0 命中（rg exit=1），無矛盾面；apis-and-runs.md 的 `run(streaming=True)` 為記憶體批次串流、與 Feather 暫存不同概念。EN `docs/concepts/data/catalog.md`:186「Set `skip_disjoint_check=True` only when the overlap is intentional」與本頁 non-disjoint 拒絕語義同族一致。

### 3. 順序 ✅

- EN 全部 12 個 H2 內容節在本頁 1:1 存在且順序一致：Goals→目標（25）、High-level model→高階模型（35）、End-to-end flow→端到端流程（46）、Core components→核心元件（76）、Registration architecture→註冊架構（144）、Wrapper backends→包裝器（wrapper）後端（200）、Persistence architecture→持久化架構（221）、The Arrow C FFI bridge→Arrow C FFI 橋接（270）、Reconstruction on query→查詢時的重建（311）、Runtime integration→runtime 整合（320）、Cache database integration→快取資料庫整合（338）、Practical implications→實務影響（351）。
- H3 14:14 全同序（登錄表（registry）模組→`CustomData`→`DataType`→純 Python 註冊→同 binary Rust 註冊→註冊優先順序→`PythonCustomDataWrapper`→原生同 binary Rust payload→為何需要動態 Arrow 註冊→catalog 寫入流程→catalog 讀取流程→純 Python 編碼路徑→純 Python 解碼路徑→原生路徑）；H4 1:1（`CustomData` JSON 信封（envelope）＝EN `CustomData` JSON envelope，插位同在 `DataType` 前）。機械計數：H1 1:1、H2 12:15、H3 14:14、H4 1:1（差額＝導讀 6／正文 10／譯註 355 三個 corpus 慣例專屬節，與 positions.md 等 sibling 頁模板一致）。
- `:::` directive 序列兩側完全相同：EN `[:::info,:::]` ↔ ZH `[:::info,:::]`（各 1 組 info，位置同在 catalog 讀取流程節內）。

### 4. 自包含 ✅

- 連結 5 條全數解析（ls 實存驗證）：檔頭 `../../../docs/concepts/custom_data.md`（EN 原文）；173 行 `../../../docs/concepts/custom_data.md#catalog-write-flow`——錨點對 EN 頁 `### Catalog write flow`（EN:251，GitHub 式錨點成立；ZH 標題中文故指 EN 頁，receipt #9 記載與 message_bus／networking 頁同慣例）；268 行 `../../../docs/how_to/migrate_parquet_catalog.md`；`../../glossary.md`→`ai-analysis/glossary.md`；`../../README.md`→`ai-analysis/README.md`。
- 外部 URL 0 條（rg `https?://` 0 命中，免驗）。同頁錨點 0 條（無需求）。
- 導讀指名互補頁 data/（`ai-analysis/docs-zh/concepts/data/index.md`）與 message_bus（`concepts/message_bus.md`）皆實存，且兩頁確有對應主題節（總覽自訂資料節／主題（topic）路由）。
- 讀者無需外部資訊：註冊優先順序、catalog 兩流程、promotion on close 三個複雜概念均在本頁閉環或明確連結 EN 頁。

### 5. 精準度 ✅

- **R5 相關逐字核對**（詳下方 R5 節）：`timestamp("ns", tz="UTC")` 1/1 逐字（含雙引號與 `tz=`）；`promote_on_close=False`／`YieldCurve`／`ValueError`／`dispatch.rs`／`custom_binance_bar`／`ts_init_020`／`@customdataclass`／`arrow_schema_py()` 各 1/1；`_schema` 2/2；`StreamingFeatherWriter`／`convert_stream_to_data` 1/1；`write_custom_data` 2/2；`ensure_custom_data_registered` 3/3。`custom/{TypeName}` EN=3／ZH=4、`data/custom_<snake_case>` EN=1／ZH=2——差額經 rg 逐行定位皆在導讀 8 行複述，正文 1:1。
- inline backtick token 集合：EN-only＝0；ZH-only＝5（檔頭 hash×2＋譯註 `OSError`／`crates/model`／`nautilus catalog migrate-parquet`），全屬 zh 專屬 meta 語境，無正文缺漏。
- **crates 互證**（write flow 兩條件）：`crates/persistence/src/common/custom.rs:203`（`schema.field_with_name("ts_init").is_err()` → 報錯）＝條件一欄位存在性；`custom.rs:211-217`（`for name in ["ts_event", "ts_init"]` 逐欄位比對 `timestamp_data_type()`，錯誤訊息原文字 `declare it as timestamp(\"ns\", tz=\"UTC\")`）＝條件二任何時間戳欄位型別——與 234-236 行譯文兩條件逐一對應。
- **譯註宣稱逐條核實**：①「信封（envelope）為 B 詞、glossary 已收錄」——glossary.md:135 `envelope | 信封（envelope）（msgbus 自訂資料 JSON 外殼）` 屬實；②「抽取器（extractor）現已收錄 glossary」——glossary.md:231 屬實；③「promotion on close／non-disjoint 皆 glossary 未收、首現括注」——glossary 兩詞 0 命中（exit=1）＋corpus 僅本檔命中，屬實；④「後備（fallback）沿 corpus 既有用法自然化（多檔既有裸用）」——corpus 10 檔含 `後備`、glossary.md:394 fallback→後備在表，屬實；⑤「本頁無 Python import 範例」——rg import 0 命中，屬實。**無 positions.md 式的歸屬錯置**：361 行「與 data/index.md『重疊保護 `OSError`』同族語義」的引文在 data/index.md:712 逐字存在，cross-reference 成立。
- 建構子簽名（`CustomData(data_type, data)`、`DataType(type_name, metadata=None, identifier=None)`）、Redis 鍵 `custom:<ts_init_020>:<uuid>`、`Data::Custom`、五個 crates 路徑（含 `crates/data/src/engine/dispatch.rs` 新路徑）全數與 EN 等值。

### 6. Signal/Noise ✅

- High Signal 充分：本頁承載不可從 API 簽名推得的行為契約——first-wins Arrow 註冊與衝突 `ValueError` 的精確觸發三限定、catalog 寫入兩條件 schema 驗證（先於編碼）、Feather 暫存→Parquet 的 promotion on close 預設與 non-disjoint 拒絕、舊布局 migrate-parquet 遷移路徑、JSON 信封三欄位契約、`identifier` 不影響路由/相等性/雜湊——全為 high signal。
- 導讀（8 行）一段完成定位且與實際節構逐項對映（兩模式、registry、寫入/讀取路徑分工、schema 驗證、Feather 轉換、舊布局遷移、C FFI、runtime、PG/Redis），W2a 新主題全數補入。
- Low Noise 控制良好：code block 為 EN 逐字鏡像（byte diff 全等）；表格欄位值（API 名/路徑/型別名）保留原文；譯註 7 條皆為可稽核裁決紀錄且本報告逐條核實屬實；兩處英文金句 blockquote（14、333 行）為 corpus 成文慣例（positions.md:17/214、message_bus 頁同款）。
- 引用語法：全部 `[描述](path)` 形，無裸 URL、無損壞語法、無 `@` transclusion。

### R5 獨立對照（receipt §C 類要點逐項複核，未抄 receipt 結論）

| # | 要點 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | Registration precedence 三句規範語義＋「原生」限定詞不在場 | **PASS** | 198 行：「對每個型別名稱，第一個 Arrow 註冊會保留其 schema、編碼器與解碼器」（first-wins）／「在 PyO3 暴露之 Rust 型別（如 `YieldCurve`）的型別名稱下註冊不同的 class，會引發 `ValueError`」（三限定：PyO3 暴露／Rust 型別／不同 class 齊全）／「修正已註冊 Python class 的 Arrow schema 之後，須先重新啟動行程，才能再次註冊」（時序＝修正後→重啟→再註冊）——與 EN:213-216 逐點等值；前句「不會覆寫既有的處理器（handler）」無「原生」。crates 取證：`crates/model/src/python/data/mod.rs:671-675`（`conflicts_with_rust_class` → `to_pyvalue_err("...already registered for a different Rust class")`＝ValueError 語義）、`crates/model/src/data/registry.rs:243-244`（idempotent ensure「without overwriting」＝first-wins 前提） |
| 2 | Catalog write flow schema 驗證兩條件逐字 | **PASS** | 234-236 行：「驗證已註冊的 Arrow schema 含有 `ts_init`，且任何 `ts_event` 或 `ts_init` 欄位皆使用 `timestamp("ns", tz="UTC")`」——條件一存在性＋條件二型別、`timestamp("ns", tz="UTC")` 逐字、「任何…或…」涵蓋兩欄位，插位在取值之後查找編碼器之前（EN:259-260 同構）。crates 取證：`crates/persistence/src/common/custom.rs:203`＋`:211-217`（兩條件的實作，錯誤訊息原文字即 `timestamp("ns", tz="UTC")`） |
| 3 | Catalog read flow 語義反轉 | **PASS** | `:::info` 在場（264-266 行）：「`StreamingFeatherWriter.write()` **接受**已註冊且具 Arrow 能力之型別的 `CustomData`…`convert_stream_to_data` **會**將這些暫存的 Feather 串流轉換為 Parquet」（兩限定齊全）；舊 `:::warning` 語義 0 殘留（持久化不可用／不會轉換／未來版本三否定句本檔與 corpus 全 0 命中）；兩 bullet 在場（261 行 `custom/{TypeName}` 逐字＋`data/custom/{TypeName}` 而非 snake_case；262 行 `promote_on_close=False` 手動限定＋預設＋non-disjoint 拒絕）；268 行舊布局 `data/custom_<snake_case>`（例 `data/custom_binance_bar`）＋migrate-parquet 遷移段語義正確。crates 取證：`crates/persistence/src/writer/feather.rs:1426-1429`（`fn write_custom_data(&mut self, custom: &CustomData)`＝writer 接受 CustomData）、`crates/persistence/src/backend/parquet/catalog/write.rs:297`（「Writing would create non-disjoint timestamp intervals」＝non-disjoint 拒絕） |
| 4 | 抽語義點對 crates/ 取證 | **DONE** | 主取證＝write flow 兩條件（`common/custom.rs:203/211-217`，上表 #2）；輔證＝ValueError 衝突（`python/data/mod.rs:671-675`）、Feather 接受 CustomData（`writer/feather.rs:1426`）、non-disjoint 拒絕（`catalog/write.rs:293/297/328`：驗證錯誤列表＋`skip_disjoint_check`＋`make_path_custom_data`）、first-wins/idempotent（`registry.rs:234` vs `:243-244`） |

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 矛盾（跨頁鄰註） | 262（vs data/index.md:1088-1090） | data/index.md 待搬移暫存節「並未為 `BacktestNode` 提供 `StreamingConfig`」與本頁 promotion on close 預設行為方向相反；該頁 712 行已自標「否定反轉，搬移時須改寫」（W2b 範圍），**本頁對 EN 是正確側**，登記待 W2b 搬移時消化。 |
| 🟢 | 自洽（跨頁字級） | 262（vs data/index.md:712/822） | 「非不相交（non-disjoint）」（本頁，EN non-disjoint）vs「重疊」（data/index.md，EN overlap）字面家族差異——EN 源兩詞並存、各自忠實，譯註 361 行已顯式橋接（「與 data/index.md『重疊保護 `OSError`』同族語義」）；屬 glossary 層家族調和項（若 non-disjoint 升 B 入表可加交互參照）。 |
| 🟢 | 精準（譯註 meta） | 357（vs glossary.md:135） | 譯註稱信封（envelope）「語境源頭正是本頁」，glossary 條註記為「（msgbus 自訂資料 JSON 外殼）」——定義在本頁 H4 節、使用語境在 message_bus.md:324-348，兩者並立不衝突但表述框架不同；glossary 註記若補「定義見 custom_data 頁」可消歧。 |

### 改善建議

1. （🟢 登記）data/index.md 暫存節 `StreamingConfig` 否定反轉：移交 W2b 搬移工單（該頁 712 行已列冊），本頁不動。
2. （🟢 可選）「重疊／非不相交（non-disjoint）」登記為 glossary 層家族調和項（與 positions.md 報告「穿越零軸/零軸穿越」同批）；若 receipt §3 的 non-disjoint 升 B 建議被採納，入表時加 overlap 交互參照。
3. （🟢 可選）glossary.md:135 envelope 條註記補「定義見 custom_data 頁」，與本頁譯註「語境源頭」表述對齊（glossary 修改歸主 session/glossary 工單，非本頁事）。

### 機械驗證證據表

| 命令 | 結果 |
| --- | --- |
| `git status --porcelain -- docs/concepts/custom_data.md` | 空（EN 檔乾淨） |
| `git hash-object docs/concepts/custom_data.md` | `5fa74a9912744c97f120819ec6e981e73e1e3543`＝檔頭宣稱 |
| `git show 55c0e82053:docs/concepts/custom_data.md \| git hash-object --stdin` | 同上 hash；`git merge-base --is-ancestor 55c0e82053 HEAD` exit=0 |
| `uv run --project python --no-sync python .agent-tmp/cd-consistency/compare.py > compare-out.txt` | exit=0；fences 3/3 byte-equal（777/364/370B）；H1 1:1、H2 12:15、H3 14:14、H4 1:1；::: 序列 `[:::info,:::]` 兩側一致；token 19 項計數如第 5 節；EN-only backtick=0、ZH-only=5 |
| `rg '持久化不可用\|不會轉換\|未來版本\|OSError\|OrderBookDepth10\|engine/mod' <本檔>` | 1 命中（361 行譯註 `OSError`＝data/index.md 引用語境，非舊警告殘留）；其餘 pattern 0 命中 |
| `rg '持久化不可用\|不會轉換\|未來版本將' ai-analysis/docs-zh/` | 0 命中（exit=1，corpus 層） |
| `rg '覆寫\|既有原生' <本檔>` | 2 命中：195 行（EN 保留 native 處鏡像）、198 行（覆寫句無「原生」） |
| `rg '關閉時升級\|非不相交' ai-analysis/docs-zh/ -l` | 僅本檔（首現屬實） |
| `rg 'envelope\|extractor\|promotion on close\|non-disjoint' ai-analysis/glossary.md` | envelope:135、extractor:231 已收錄；新詞 0 命中（exit=1，未收屬實） |
| `rg --pcre2 '<B 詞>(?!\（EN\）)' <本檔>` | 僅「持久化」命中（自然化、譯註已載理由），其餘 B 詞全成對 |
| `rg 'import nautilus_trader\|from nautilus_trader\|https?://' <本檔>` | 各 0 命中（exit=1） |
| `ls` 連結目標 ×5＋互補頁 ×2 | 全實存 |
| `rg -n 'Feather' ai-analysis/docs-zh/concepts/backtesting/` | 0 命中（exit=1，重導檔 wc -l=0） |
| `rg` crates 取證 | `python/data/mod.rs:671-675`、`registry.rs:234/243-244`、`common/custom.rs:203/211-217`、`writer/feather.rs:1426-1429`、`catalog/write.rs:293/297/328` |

### 結論

六維全數通過；無 🔴、無 🟡、3 🟢（1 個跨頁鄰註登記項＋1 個 glossary 層家族調和項＋1 個譯註/glossary 表述對齊項，三者皆不需動本頁正文）。R5 四項全數 PASS：註冊優先順序三句規範語義＋原生限定詞缺席（crates `python/data/mod.rs:671-675` ValueError 與 `registry.rs:243-244` idempotent 互證）、catalog 寫入兩條件逐字（crates `common/custom.rs:203/211-217` 實作對應）、catalog 讀取語義反轉完整落地且舊 warning 語義本檔與 corpus 雙零殘留（crates `feather.rs:1426` 接受＋`write.rs:297` non-disjoint）、crates 取證引 5 處 file:line。機械基礎紮實：EN blob 宣稱實算一致且 working tree 乾淨（ref `55c0e82053` 在 HEAD 歷史內、blob 未再變）、3/3 code block 逐位元組相同、標題 H2-H4 與 `:::` 序列 1:1、token 計數 19 項全符、EN-only backtick token＝0、譯註 7 條宣稱逐條核實屬實。可過 gate。

---

> READ-ONLY 聲明：本報告由獨立檢查者產出，僅寫入本檔；未修改任何頁面／glossary／README／receipt。發現的 🔴/🟡（本次為零）修復由主 session 另行派工。gate 最終結果以 receipt（`ai-analysis/reports/docs-zh-reconciliation/receipts/custom-data.md`）輸出為準。
