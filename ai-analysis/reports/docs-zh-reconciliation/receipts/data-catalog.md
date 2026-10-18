# Receipt：concepts/data/catalog.md（W2b 新頁全譯＋待分流吸收）

> 工單：docs-zh 新頁翻譯——concepts/data/catalog · 2026-10-18
> 原文：`docs/concepts/data/catalog.md` @ `55c0e82053`（559 行；`git show` 取原文）· EN blob `31b05a208305b87005968b5bd14781a1d097cd9d`（`git rev-parse 55c0e82053:docs/concepts/data/catalog.md`）
> 譯文：`ai-analysis/docs-zh/concepts/data/catalog.md`（新檔；檔頭三行：原文連結＋`最後對齊 55c0e82053`＋`EN blob:`＋譯名依據，照同目錄 pilot 頁 funding_rate_update.md 形）

## 1. 節覆蓋表（新 EN 頁 12 個 H2＋11 個 H3 全覆蓋；ZH 另有導讀／正文／譯註三個專屬節）

| # | EN 節 | 處置 | 要點 |
|---|---|---|---|
| 1 | intro（The data catalog stores…） | 新譯 | 資料目錄（data catalog）首現括注；回測＋即時交易（live trading）＋研究三用途 |
| 2 | Overview and architecture | 復用＋新增段 | 前兩段復用 data/index.md 舊譯（文字未變）；新增第三段：`Timestamp(Nanosecond, Some("UTC"))`／Duration 整數／SQL 讀取器微秒 `TIMESTAMPTZ` 截斷 |
| 3 | Initializing（＋Supported filesystem protocols 為 #4 子節） | 全復用 | 與舊譯逐字一致；code block 逐字 |
| 4 | Filesystem protocols and storage options | 復用＋改寫＋新增 | 表格 HTTP/WebDAV 選項「無」→`timeout`/`connect_timeout`/`proxy_url`（改寫）；新增：前綴鍵形式、`allow_http`、S3 舊版 `key`/`secret`、未知鍵指名失敗、遠端 URI 基底路徑字元限制段 |
| 5 | Compression and row groups | 全新譯 | 舊譯無此節（EN 新增）：`DataCatalogConfig` 三欄位表、codec 名稱↔代碼表、lz4/LZ4_RAW info、LZO 建構失敗 |
| 6 | Writing data | 全復用 | EN 與舊譯一致；寫入器清單 8 項與硬約束句逐字 |
| 7 | File naming and data organization | 復用＋改寫＋新增 | 檔名模式/目錄樹復用；新增：instrument 逐類別目錄段、**標準目錄** vs 舊版布局段＋migrate-parquet 連結；warning 加標題「重疊寫入」、舊金句 blockquote 移除（新 EN 無） |
| 8 | Reading data | 全復用 | 與舊譯逐字一致 |
| 9 | `BacktestDataConfig`: backtest data（5 個 H3） | 復用骨架＋改寫 | `data_type` 改 `NautilusDataType` 列舉（`OrderBookDepth10`→`OrderBookDepth`、新增 `Instrument` 說明句）；三個 code block 全改列舉形＋`NautilusDataType` import；新增 `batch_deltas` 參數（預設 `True`＋`F_LAST` 收批＋apis-and-runs 錨點連結）；RunConfig 範例新增 `Decimal`/`MakerTakerFeeModel`/`fee_model` |
| 10 | Direct catalog access | 改寫 | 整段改三 bullet；新增 `LiveNodeConfig.streaming` 僅配置 Feather 寫入句（分歧④家族） |
| 11 | Querying and filtering | 改寫 | 泛用 `query` 改「透過 `NautilusDataType` 選擇資料家族」；`data_type="quotes"`→`NautilusDataType.QuoteTick`；方法清單改三 bullet；時區警示 Jiff 0.2.35/IANA 2026c→0.2.38/IANA 2026e＋warning 加標題 |
| 12 | Catalog operations（5 個 H3） | 復用骨架＋改寫＋新增 | 新增型別選擇器三 bullet（`NautilusDataType`/`NautilusRecordType`/`NautilusInstrumentType`）＋`delete_data_range(...)` 只收 `NautilusDataType` 句；重設檔名改兩 bullet（先檢查區間再改名語義）；**「從重疊檔名恢復」子節全新**（5 步恢復程序＋單目錄逐一處理語義＋僅檔名損壞適用）；整併/依期間整併/刪除範圍 code 引數 `type_name`/`instrument_id`→`data_type`/`identifier`（列舉）；刪除範圍新增 `NautilusDataType.Custom("MarketTickPython")` 與 `NautilusDataType.Instrument` 拒絕句；`:::warning`→`:::danger[永久刪除資料]`、舊金句 blockquote 移除 |
| 13 | Feather streaming and conversion | 全節改寫（否定反轉） | 舊「並未為 `BacktestNode` 提供 `StreamingConfig`」→新 EN 明載 `StreamingConfig(writer_path=..., catalog=DataCatalogConfig(...))` 存在；**升級成功後才可查詢**；預設關閉時升級（promotion on close）＋保留已提交 Feather 來源；`promotion_interval_ms` 正值時 live 掛鐘／回測檢查時鐘；stream how-to 連結；`StreamingFeatherWriter` 保留直接暫存定位 |

統計：全新譯節 2（#1、#5）＋全新子節 1（Recover from overlapping file names）；復用為主 4（#3、#6、#8、＋#2 前兩段）；復用＋改寫＋新增混合 3（#4、#7、#12）；改寫 3（#9、#10、#11）；全節重寫 1（#13）。

## 2. 待分流搬移處置表（data/index.md 11 個子節逐項）

| # | 待分流子節（原行號） | 對應新節 | 處置 | 分歧改寫 |
|---|---|---|---|---|
| 1 | 資料目錄：總覽與架構（720-724） | #2 Overview and architecture | 復用 2 段＋新增 1 段 | —（新段全新譯） |
| 2 | 初始化（726-738） | #3 Initializing | 全復用 | 無 |
| 3 | 檔案系統協定與儲存選項（740-770） | #4 | 復用＋改寫＋新增 | HTTP 選項鍵「無」→三鍵；4 個新 bullet＋字元限制段 |
| 4 | 寫入資料（772-800） | #6 Writing data | 全復用 | 無（EN 無 diff） |
| 5 | 檔案命名與資料組織（802-825） | #7 | 復用＋改寫＋新增 | warning 加標題；金句 blockquote 刪；2 個新段落 |
| 6 | 讀取資料（827-843） | #8 Reading data | 全復用 | 無 |
| 7 | `BacktestDataConfig`（845-958） | #9 | 復用骨架＋改寫 | `data_type` 字串→`NautilusDataType` 列舉（分歧②）；`OrderBookDepth10`→`OrderBookDepth`；`Instrument`＋`batch_deltas` 新參數；RunConfig 範例擴充 |
| 8 | 直接存取 catalog（960-962） | #10 Direct catalog access | 改寫 | 改 bullet；`LiveNodeConfig.streaming` 新句（分歧④） |
| 9 | 查詢與過濾（964-985） | #11 Querying and filtering | 改寫 | `query` 經列舉選資料家族（分歧②）；`"quotes"`→列舉；Jiff 0.2.38/IANA 2026e（分歧④） |
| 10 | Catalog 操作（987-1086） | #12 Catalog operations | 復用骨架＋改寫＋新增 | `reset_data_file_names`/`consolidate_data`/`consolidate_data_by_period`/`delete_data_range` 改收 `NautilusDataType`（分歧③）；`custom/<TypeName>` 字串形→`NautilusDataType.Custom(...)`；「從重疊檔名恢復」全新子節；`order book depth 10` 表述全撤 |
| 11 | Feather 串流與轉換（1088-1090） | #13 Feather streaming and conversion | 全節改寫 | `StreamingConfig` 否定反轉（分歧①）——舊譯整段以新 EN 重寫 |

data/index.md 連動修改：①導讀括注「（ZH 譯頁待建立，舊譯暫存本頁頁尾「待分流」小節）」→「（ZH 譯頁已建立）」；②譯註第 4 條同步為搬移完成＋分歧改寫摘要；③`## 待分流` 整節刪除（banner＋11 子節，原 716-1090 行）；檔案 1091→714 行，`rg "待分流|待搬移"` 僅餘譯註條目本身的完成敘述。

## 3. 新術語待辦（glossary 未收；本頁已用自然化形，禁自改 glossary）

- 資料家族（data family）／記錄家族（record family）——`NautilusDataType`/`NautilusRecordType` 選擇器描述語，本頁譯「資料家族／記錄家族」未括注 EN。
- 葉層（leaf）目錄／葉層資料夾——leaf data directory；沿用 data/index.md 舊譯「葉層資料夾」（亦避開與 B 詞「資料目錄（data catalog）」的機械碰撞，見 §6 首輪 finding）。
- 涵蓋範圍擴展（coverage extension）——"a rejected coverage extension never renames files" 的描述性譯法。
- 已有詞對沿用無新增：關閉時升級（promotion on close）、非不相交（non-disjoint）、掛鐘（wall-clock）、指數價格（index price）、標記價格（mark price）、判斷述詞（predicate）、處理器（handler）、登錄表（registry）、資料完整性（data integrity）皆 B 表逐次括注。

## 4. README 處置

- catalog 行 `⬜ | —` → `[譯文](docs-zh/concepts/data/catalog.md) | ✅`。
- 分區計數：`### concepts/data（14）` 經核對＝表格 14 行＝`docs/concepts/data/` 14 個 EN 檔＝ZH 側 13→14 檔（本工單追平）——**計數已正確，無需更正**（工單「分區計數更正」項以核對證據結案；偏差記錄：工單預期計數有誤差，實查無誤）。

## 5. 機械逐字核對（L1 證據）

- Code fence 對照腳本（逐行 diff，`.agent-tmp/fence-diff.out`）：EN 14 個 code blocks vs ZH 14 個，**14/14 byte-identical、0 diffs**（含所有時間戳字面值、`131,072`、`65_536`、`DAY_NS`/`HOUR_NS`、`MakerTakerFeeModel(maker_rate=Decimal("0"), taker_rate=Decimal("0"))`、`1_000_000 USD`）。
- 標題結構對照：EN 12 H2＋11 H3＋4 admonition（info/warning×2/danger）全覆蓋且順序一致；ZH 額外導讀/正文/譯註三節（corpus 慣例）。
- 數字核對：IANA 2025b/2026e、chrono-tz 0.10.4、Jiff 0.2.38、codec 代碼 0/1/2/4/5/6 與 LZ4_RAW=7 之辨、zstd 等級 1——與 EN @55c0e82053 一致。

## 6. 驗證節錄（2026-10-18，最終樹狀態實跑）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1968 link(s) all resolve`，exit=0（corpus 全綠；含本頁新連結 migrate_parquet_catalog／stream_parquet_catalog／apis-and-runs#order-book-delta-replay，三目標與錨點均驗存在）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences`，exit=0。
  首輪曾有 1 finding：本頁「葉層資料目錄」與 B 詞「資料目錄（data catalog）」機械碰撞（leaf data directory 誤觸詞形）——改回舊譯「葉層資料夾」後歸零，corpus 0 findings。
- 硬 gate `--drift --en-ref` 未跑（模板禁令：dirty tree fail-closed；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作期間 `ai-analysis/README.md` 被並行 session 修改（concepts/behavioral_models、concepts/python、backtesting/simulation-modules、developer_guide/python_adapters、runtime_conformance 等行 ⬜→✅，`git status` 顯示 M）——本工單僅動 catalog 一行。gate 計數隨並行落地演進：link_check 首輪 1967 links → 最終輪 1968 links（本頁內容於兩輪間僅改「資料目錄」→「資料夾」四字，無連結變更，+1 來自並行頁），以最終實跑為準。本工單觸碰檔案：`ai-analysis/docs-zh/concepts/data/catalog.md`（新）、`ai-analysis/docs-zh/concepts/data/index.md`、`ai-analysis/README.md`（僅 catalog 行）、本 receipt；未 commit。

## 8. 模板反饋

- 「新頁翻譯＋待分流吸收」複合工單流程可行；待分流 banner 預載的四項分歧清單與實際 EN 差異完全吻合，逐項吸收無遺漏判定。
- 建議：term_gate 的 B 詞碰撞對「data directory」（普通名詞）vs「data catalog」值得在後續頁留意——凡譯「…資料目錄」複合詞前先查 B 表詞形。
