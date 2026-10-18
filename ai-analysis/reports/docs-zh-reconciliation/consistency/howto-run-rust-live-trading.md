# consistency 六維單檔檢查：how_to/run_rust_live_trading.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/how_to/run_rust_live_trading.md` | **評分**: 98/100

檢查基準：全文完整讀取（ZH 196 行、EN 175 行，非 diff）；對照 EN 原文 `docs/how_to/run_rust_live_trading.md`（working tree 與 `55c0e82053` hash 相等＝零 drift）；5 個 code fence 逐位元組比對（5/5 相同）；ZH 10 標題＝EN 7 內容標題＋導讀／正文／譯註模板層；2 條內容 EN echo blockquote whitespace-normalized 比對（2/2 verbatim）；adapter 範例表 18 列逐列對照；receipt `w1-dg-howto.md` run_rust_live_trading 列（A=7/C=1）逐項獨立複核；舊值殘留掃描（OKXExecClientConfig／execution.md#／reconciliation.md 舊路徑／BitMEX）。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `de7100e7f012e00f3fee1afe49ddd356955636a4`：`git hash-object docs/how_to/run_rust_live_trading.md` 實算完全一致；EN 檔 `git status --porcelain` 零輸出——零 drift。
- code fence：5/5（toml×1、rust×3、bash×1）與 EN **逐位元組相同**——含 `OKXExecutionClientConfig` 新名、無 `.trader_id()` 行、0.65×5。
- 舊值殘留：`rg 'OKXExecClientConfig|concepts/execution\.md#|concepts/reconciliation\.md|BitMEX'` 本頁 0 命中；U+2011／NBSP 0 命中；corpus gate link_check 1986（exit=0）／term_gate 336 pairs 0 bare（exit=0）。

### R5 獨立對照（receipt run_rust_live_trading 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | intro 連結重定向 execution.md#command-outcomes→execution/policies.md＋譯「執行政策（execution policies）」 | PASS | ZH 16 `[執行政策（execution policies）](../../../docs/concepts/execution/policies.md#command-outcomes)`＝EN 7 `[Execution policies](../concepts/execution/policies.md#command-outcomes)`；舊路徑殘留掃描空 |
| A | 版本 0.65×5 | PASS | toml fence（28-32）五個 crate 皆 `"0.65"` |
| A | `OKXExecClientConfig`→`OKXExecutionClientConfig`＋`.trader_id()` 行移除 | PASS | fence 52／63-66 用 `OKXExecutionClientConfig`；`:::warning` 前後 builder 鏈（73-88）與 EN 63-78 逐位元組同（無 trader_id 行） |
| A | BitMEX 列刪除 | PASS | adapter 表（171-188）18 列對 EN 158-175 18 列逐列同名同路徑，兩側皆無 BitMEX |
| 附帶 | `:::warning` reconciliation 連結已由 commit `45e69d440b` 先修於 baseline | PASS | ZH 93-94 warning 內連結指向 `concepts/execution/reconciliation.md`（與 15-18 正文三連結同址）；directive 序列兩側 warning 1:1 |

### 1. 自洽性 ✅

- 對帳（reconciliation）敘事三處一致：builder `.with_reconciliation(false)` 註解（fence 86 "Simplified; enable in production"）、`:::warning`（92-94 停用原因＋生產環境移除＋引擎啟動對齊快取狀態）、譯註（192-193）——同一語義三層口徑統一。
- B 詞對統一：即時交易（live trading）H1/導讀/正文 3 處、venue（交易場所）首現括注（12）、對帳（reconciliation）5 處、功能旗標（feature flag）、builder 模式（builder pattern）2 處（8/42，＝B:131）、市價委託（market order）（策略頁家族詞形一致）。
- 譯註 2 的 OKX 連字號限制與 fence 116-117（`// OKX rejects hyphens in client order IDs`＋`use_hyphens_in_client_order_ids = false`）互證。

### 2. 矛盾性 ✅

- 「節點會持續運行，直到被中斷（Ctrl+C）或以程式方式關閉」（125）＝echo（127）＋EN 115 三方一致；與 async runtime 節（150 `node.run().await?`）互證不矛盾。
- demo 交易句（139-140：兩個 config builder 都設 `.environment(OKXEnvironment::Demo)`＋demo API 憑證）與資料/執行兩 config 的 builder 結構（fence 59-66）對位——「兩個」有所指。
- adapter 表 18 列 vs 導讀「頁尾整理各 adapter 的範例目錄」兌現；表列路徑 `crates/adapters/<name>/examples/` 格式全列一致。

### 3. 順序 ✅

- EN 7 個內容標題在 ZH 1:1 同序：相依套件→建置節點→新增 strategy 並執行→環境變數→async runtime→adapter 範例；加導讀／正文／譯註模板層，無跳級。
- `:::warning` 位置（建置節點末尾）兩側一致；directive 序 1:1。

### 4. 自包含 ✅

- 連結全解析：`concepts/live.md`、`execution/policies.md#command-outcomes`、`execution/reconciliation.md`、`concepts/rust.md#project-setup`、`integrations/` 目錄、warning 內 reconciliation 連結——corpus gate 1986 覆蓋。
- 三個環境變數（OKX_API_KEY/SECRET/PASSPHRASE）在 bash fence 完整給出；讀者無需外部資訊。

### 5. 精準度 ✅

- code fence 5/5 逐位元組（第 0 節）；GridMarketMaker builder 八參數（instrument_id/max_position/num_levels/grid_step_bps/skew_factor/requote_threshold_bps/expire_time_secs/on_cancel_resubmit）逐字。
- adapter 表 18 列：Adapter 名（Architect AX→Tardis）與範例目錄路徑逐列逐字＝EN 158-175。
- EN echo ×2（127 node 持續運行、142-143 demo trading）verbatim MATCH；譯文（125、139-140）要素齊。
- 導讀學習軌宣稱（最後一階；actor→strategy→backtest 前置）與四頁互連結實存同向；「節點生命週期、命令結果與狀態恢復…分別在 live、execution、reconciliation 三頁」（8）與正文 15-18 三連結對位。

### 6. Signal/Noise ✅

- High Signal 充分：`with_reconciliation(false)` 僅示範用的 warning、OKX 連字號限制、demo 環境切換、Tokio runtime 必要性、`#[tokio::main]` 樣板——全為 live 部署必需，譯文未稀釋。
- Low Noise 控制良好：fence 為 EN 逐字鏡像；表格為參考核心；EN echo ×2 為 corpus 慣例。
- 引用語法全部 `[描述](path)` 形。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（字面） | 1 | H1「執行即時交易（live trading）（Rust）（Run Live Trading (Rust)）」——B 詞括注（live trading）與標題括注（Rust）／（English H1）三層嵌套，較 sibling run_rust_backtest H1「執行回測（Rust）（Run a Backtest (Rust)）」多一層；譯名語義正確（live trading 為 B 詞需括注），登記為標題模板層面的可觀察差異，非缺陷。 |

### 改善建議

1. （🟢 免動）H1 括注層數差異源於 B 詞括注義務與 H1 模板的疊加，兩頁各自自洽；若後續統一 how_to H1 模板可一併考量。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢（H1 括注層數模板差異，語義零風險）。R5 五項獨立對照全 PASS（連結重定向＋詞形、版本×5、OKX 新名＋trader_id 移除、BitMEX 刪除、warning 連結位址）。機械基礎：EN blob 實算一致零 drift、5/5 fence 逐位元組、7:7 標題＋1:1 directive 同序、2/2 echo verbatim、18 列表格逐列、舊值四掃零命中、link_check 1986／term_gate 336 雙綠。可過 gate。

### 機械驗證證據表

| # | 項目 | 命令 | 結果 | exit |
| --- | --- | --- | --- | --- |
| 1 | EN blob 宣稱 | `git hash-object docs/how_to/run_rust_live_trading.md` | `de7100e7f0…`＝宣稱 | 0 |
| 2 | EN 零 drift | `git status --porcelain docs/how_to/run_rust_live_trading.md` | 空輸出 | 0 |
| 3 | code fence 逐位元組 | pagecheck 腳本 | 5/5 相同 | 0 |
| 4 | 標題／directive 序列 | fence 排除枚舉 | 7:7 同序；warning 1:1 | 0 |
| 5 | EN echo blockquote | whitespace-normalized 子串比對 | 2/2 MATCH | 0 |
| 6 | 舊值殘留 | `rg 'OKXExecClientConfig\|concepts/execution\.md#\|concepts/reconciliation\.md\|BitMEX'` | 0 命中 | 1 |
| 7 | U+2011／NBSP | `rg $'\u2011'`／`rg $'\u00a0'` | 0 命中 | 1 |
| 8 | corpus 連結 | `link_check.py` | `[OK] 1986 link(s) all resolve` | 0 |
| 9 | corpus 術語 | `term_gate.py` | `[OK] 336 strict B-pairs, 0 bare occurrences` | 0 |

---

*READ-ONLY 聲明：本報告僅寫入 `ai-analysis/reports/docs-zh-reconciliation/consistency/howto-run-rust-live-trading.md` 一檔；未修改任何頁面、glossary、README、receipt 或其他檔案。暫存輸出位於 `.agent-tmp/final-cons/`。*
