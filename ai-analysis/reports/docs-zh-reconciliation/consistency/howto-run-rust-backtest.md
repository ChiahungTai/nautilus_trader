# consistency 六維單檔檢查：how_to/run_rust_backtest.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/how_to/run_rust_backtest.md` | **評分**: 95/100

檢查基準：全文完整讀取（ZH 230 行、EN 210 行，非 diff）；對照 EN 原文 `docs/how_to/run_rust_backtest.md`（working tree 與 `55c0e82053` hash 相等＝零 drift）；10 個 code fence 逐位元組比對（10/10 相同）；ZH 16 標題＝EN 13 內容標題＋導讀／正文／譯註模板層；2 條內容 EN echo blockquote whitespace-normalized 比對（2/2 verbatim）；receipt `w1-dg-howto.md` run_rust_backtest 列（A=6/B=1）逐項獨立複核；舊值殘留掃描（0.61／stubs／backend::catalog）；U+2011／NBSP 掃描。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `17050fa636571f1460e36460d088627dbdd37408`：`git hash-object docs/how_to/run_rust_backtest.md` 實算完全一致；EN 檔 `git status --porcelain` 零輸出——零 drift。
- code fence：10/10（toml×1、rust×7、bash×2）與 EN **逐位元組相同**——含 0.65×5 版本、`test-support` feature、`fee_model` import 與 builder 行、`backend::parquet::catalog` 完整路徑。
- 舊值殘留：`rg '0\.61|features = \["stubs"\]|backend::catalog::ParquetDataCatalog'` 本頁 0 命中；U+2011／NBSP 0 命中；corpus gate link_check 1986（exit=0）／term_gate 336 pairs 0 bare（exit=0）。

### R5 獨立對照（receipt run_rust_backtest 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | 版本 0.61→0.65×5 | PASS | toml fence（27-31）五個 nautilus crate 皆 `"0.65"`；全文 `0\.61` 0 命中 |
| A | `stubs`→`test-support` feature | PASS | fence 29 `features = ["test-support"]`；譯註（226）同步記「`test-support` feature 提供測試樁（`stubs` 模組）」——殘留掃描空 |
| A | `fee_model` import＋builder 行新增 | PASS | fence 66 `use nautilus_execution::models::fee::{FeeModelAny, MakerTakerFeeModel};`＋fence 80 `.fee_model(FeeModelAny::MakerTaker(MakerTakerFeeModel::zero()).into())`——逐位元組在 |
| A | `backend::catalog`→`backend::parquet::catalog` | PASS | fence 143 `use nautilus_persistence::backend::parquet::catalog::ParquetDataCatalog;`——逐位元組 |

### 1. 自洽性 ✅（L47-48 重複括注除外）

- 低階/高階 API 二分貫穿：導讀 8（兩套官方 API 定位＋學習軌）、正文 12-13、兩節題（45/129）、drop 句（39-40 只需要低階可移除四項）——分工敘事一致。
- B 詞對統一：回測（backtesting）4 處、金融商品（instrument）3 處、成交（fill）模型（fill model）2 處（**內嵌複合形**＝glossary B:145 註明的 corpus 收斂形，含「run_rust_backtest 兩處縮形已對帳統一為內嵌形」——本頁現況與該收斂紀錄一致）、撮合引擎（matching engine）2 處、venue（交易場所）首現括注一次（47，＝glossary:23「prose 首現可括注一次」規則）、分塊（chunk）大小（chunk size）2 處（8/131，＝B:130 註冊雙形）。
- 譯註兩條（test-support 測試樁、chunk_size 記憶體影響）與正文/fence 內容一致無虛指。

### 2. 矛盾性 ✅

- 「`streaming` 與 `nautilus-persistence` 兩項只有高階 API 才需要」（22-23↔EN 14-16）與 drop 句「移除 `streaming`、`nautilus-persistence`、`tempfile` 與 `ustr`」（39-40↔EN 32-33）一致——drop 清單為前者的超集（多兩個非 nautilus crate），EN 同構非矛盾。
- BacktestEngine 四步（引擎→venue→商品與資料→註冊執行）與兩個 cargo run 完整範例（`--features examples` vs `--features examples,streaming`）feature 組合與相依敘事互證。
- `bon::Builder` 段（60-62：必填外退回有文件記載預設值、`build()` 回傳 `ConfigResult` 需傳播或 unwrap）與 fence 81 `.build()?` 用法一致。

### 3. 順序 ✅

- EN 13 個內容標題在 ZH 1:1 同序：相依套件→BacktestEngine（低階）→四步→執行完整範例→BacktestNode（高階）→三步→執行完整範例；加導讀／正文／譯註模板層，無跳級。
- 兩階段皆以「步驟 H3 → 完整範例 bash fence → 原始碼 GitHub 連結」收尾，結構對稱＝EN 同構。

### 4. 自包含 ✅

- 連結全解析：`concepts/backtesting/` 目錄、`concepts/rust.md#project-setup` 錨點、兩個 GitHub 絕對 URL（engine_ema_cross.rs／node_ema_cross.rs）、檔頭 glossary/README——corpus gate 1986 覆蓋。
- 譯註明示 `generate_quotes()` 是讀者自備函式（226），封閉了 fence 中未定義引用的理解缺口。

### 5. 精準度 ✅（L47-48 重複括注除外）

- code fence 10/10 逐位元組（第 0 節）；`SimulatedVenueConfig` 六 setter（venue/oms_type/account_type/book_type/starting_balances/fee_model）與 `.reject_stop_orders(false)`／`.allow_cash_borrowing(true)` 覆寫例（85-86↔EN 75-76）逐字。
- 高階三步 fence：`catalog.write_instruments`／`write_to_parquet(&quotes, None, None, None)`、`BacktestVenueConfig`/`BacktestDataConfig`/`BacktestRunConfig` builder 全欄位（chunk_size 100）、`node.get_engine_mut("ema-cross-run")` context 鏈——逐位元組由 fence 比對覆蓋。
- EN echo ×2（42-43 drop 句、134-135 高階 API 定位句）verbatim MATCH；對應譯文（39-40、131-132）要素齊（四移除項／ParquetDataCatalog 串流＋可配置分塊＋streaming feature 需求）。
- 導讀學習軌宣稱（actor/strategy 之後、live trading 之前）與四頁互連結（actor↔strategy↔backtest↔live）實存同向。

### 6. Signal/Noise ✅

- High Signal 充分：兩 API 的取捨敘事（直接控制 vs catalog 串流）、`ConfigResult` 傳播義務、測試樁 vs 正式資料路徑區分（譯註）、chunk_size 記憶體影響（譯註）——譯文未稀釋。
- Low Noise 控制良好：fence 為 EN 逐字鏡像；EN echo ×2 為 corpus 慣例。
- 引用語法全部 `[描述](path)` 形。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（字面） | 47-48 | 「…新增 venue（交易場所）與金融商品（instrument）<br>（instrument）、把資料載入記憶體…」——換行處產生**重複括注**「金融商品（instrument）（instrument）」，渲染後讀者可見；EN 無對應物、glossary 無此形，屬對帳編輯殘留（B 詞仍是註冊形故 term_gate 不攔）。修法＝刪第二個「（instrument）」（一行編輯）。 |

### 改善建議

1. （🟡 待修）L48 行首刪「（instrument）」，收斂為「…與金融商品（instrument）、把資料載入記憶體…」——與導讀 L8 同句語境的單次括注一致。

### 結論

六維通過（自洽／精準各帶 1 🟡 字面項）；無 🔴、1 🟡、0 🟢。R5 四項獨立對照全 PASS（版本×5、feature 改名、fee_model 兩行、catalog 路徑——fence 逐位元組覆蓋＋殘留掃描空）。機械基礎：EN blob 實算一致零 drift、10/10 fence 逐位元組、13:13 標題同序、2/2 echo verbatim、舊值三掃零命中、link_check 1986／term_gate 336 雙綠。🟡 為一行可修的字面殘留，修後滿分路徑清晰；gate 建議附修後複驗。

### 機械驗證證據表

| # | 項目 | 命令 | 結果 | exit |
| --- | --- | --- | --- | --- |
| 1 | EN blob 宣稱 | `git hash-object docs/how_to/run_rust_backtest.md` | `17050fa636…`＝宣稱 | 0 |
| 2 | EN 零 drift | `git status --porcelain docs/how_to/run_rust_backtest.md` | 空輸出 | 0 |
| 3 | code fence 逐位元組 | pagecheck 腳本 | 10/10 相同 | 0 |
| 4 | 標題序列 | fence 排除枚舉 | 13:13 同序＋3 模板層 | 0 |
| 5 | EN echo blockquote | whitespace-normalized 子串比對 | 2/2 MATCH | 0 |
| 6 | 舊值殘留 | `rg '0\.61\|features = \["stubs"\]\|backend::catalog::ParquetDataCatalog'` | 0 命中 | 1 |
| 7 | U+2011／NBSP | `rg $'\u2011'`／`rg $'\u00a0'` | 0 命中 | 1 |
| 8 | corpus 連結 | `link_check.py` | `[OK] 1986 link(s) all resolve` | 0 |
| 9 | corpus 術語 | `term_gate.py` | `[OK] 336 strict B-pairs, 0 bare occurrences` | 0 |

---

*READ-ONLY 聲明：本報告僅寫入 `ai-analysis/reports/docs-zh-reconciliation/consistency/howto-run-rust-backtest.md` 一檔；未修改任何頁面、glossary、README、receipt 或其他檔案（🟡 項依工單 READ-ONLY 約束不代修，回報主 session）。暫存輸出位於 `.agent-tmp/final-cons/`。*
