# Callstack Plan（三軌枚舉）

> 狀態：✅ 14/14 鏈生成完成（agent 群模式）——589 幀／588 步（步化率 99.8%）／graph same 531（90.2%）／moved 47（工具重錨校正）／not-in-graph 8（macro 生成與索引器設計性）／skip 1（Makefile shell 設計性）。76 場景 tour 落地 `.tours/arch/` 14 族；全 corpus 106 tours validate 0 fails。edu 軌 P3† 未生成（重複度盤點裁定）
> 錨點慣例：path + symbol（fork 持續 rebase on upstream nightly；生成期才逐幀實讀落實 path:line）
> 枚舉環境：corpus 生成期用 CRG graph.db（`.code-review-graph/`——工具已除役、目錄已移除；fd 偵測曾因其自帶 .gitignore 而漏——「工具產物目錄須 ls 直查」教訓仍通用）。圖譜面現走 code-reality（`.code-reality/`：graph.db＋SCIP 索引；MCP refs/callers/closure，消費前照樣驗新鮮度）。機制軌仍以 Cargo workspace 依賴統計為主（透明可重算：`rg -l "nautilus-<dep>" --glob 'crates/**/Cargo.toml'` 計數）；生成期 graph 已知盲區＝Python↔Rust 邊 0、.pyi 節點 0（見 .tours/README.md 生成日誌），跨縫靠 boundary_build.py sidecar 補。

## 軌①入口鏈（ops——「這入口失敗去哪查」）

| # | 鏈名 | 錨點 | 一句職責 | 優先序 |
|---|---|---|---|---|
| ops-1 | wheel 建置鏈 | Makefile `build`/`build-wheel`/`py-stubs`/`check-generated-drift`；crates/pyo3 `bin/stub_gen.rs`（python-stub-gen）；python/pyproject.toml | 從 cargo build 到可 import 的 nautilus_trader：stub 生成→fixup→drift gate 全鏈 | P0 |
| ops-2 | live node 啟動 | crates/live `src/node/builder.rs` LiveNodeBuilder → `src/node/mod.rs` LiveNode → run loop | live 節點起不來／中途停止的啟動鏈與狀態機 | P0 |
| ops-3 | backtest 執行 | crates/backtest `src/engine.rs` BacktestEngine／`src/node.rs` BacktestNode（kernel TestClock 驅動） | 回測跑不起來／結果異常時的執行鏈 | P1 |
| ops-5 | DST／madsim 測試入口 | Makefile `check-code-sim`/`cargo-test-sim`；`simulation` feature＋`RUSTFLAGS=--cfg madsim` 雙開關 | 模擬測試沒生效（靜默 fallback 回真 tokio）的排查鏈（concepts/dst.md 已載概念——限縮到機械閘門排查子場景） | P2 |
| ops-4 | nautilus CLI | crates/cli `src/bin/cli.rs` + `src/opt.rs` Commands（DatabaseCommand／BlockchainCommand） | 營運 CLI（DB 管理、blockchain sync）入口與子命令鏈——docs+corpus 雙重零覆蓋 | P0 |
| ops-6 | adapter tester 入口 | examples/live/\<adapter\>/ `data_tester.py`／`exec_tester.py`（統一命名） | adapter 即時聯試失敗的統一入口（Python 消費面驅動 Rust 引擎） | P2 |

## 軌②機制鏈（mech——「為什麼擋單／改這模組誰受影響」）

hub 統計（被依賴 crate 數；機械統計，rebase 後可重算驗證）：core 42、model 40、common 36、system 24、testkit 24、live 23、trading 22、network 21、persistence 14、serialization 13、execution 12、portfolio 9。

| # | 鏈名 | 錨點 | 一句職責 | 優先序 |
|---|---|---|---|---|
| mech-1 | risk 擋單全鏈 | crates/risk `src/engine/mod.rs` RiskEngine（TradingState、滑動視窗節流） | 下單被擋／被節流的完整判定鏈（modify 超限 reason 硬編碼點） | P0 |
| mech-2 | msgbus 路由 | crates/common msgbus（typed vs Any 雙軌、`*` 字元級萬用、topic 命名真相源） | 訊息為何沒送到——雙軌混用靜默丟訊的機制 | P0 |
| mech-3 | matching core 共用 | crates/execution `src/matching_core.rs` OrderMatchingCore（matching engine 與 emulator 共用一顆） | 改撮合／emulator 觸發邏輯的影響域（重用非平行） | P1 |
| mech-4 | value types 算術 | crates/model `src/types/fixed.rs` fixed-point（Price/Quantity/Money；f64 邊界 half-away-from-zero vs Decimal 邊界 banker's）——真身在 model 非 core（生成期實證修正） | 精度／溢出行為的底層不變量（溢出即崩潰） | P1 |
| mech-5 | cache 狀態中心 | crates/common cache（snapshot-apply-swap；Redis 寫入 buffered、dispose 才 flush） | 狀態讀寫與落地時機——改 cache 誰受影響 | P1 |
| mech-6 | network client 層 | crates/network（GCRA 等待式 vs common Throttler drop 式；WS epoch 綁定不 replay） | 限流／重試語義——下單路徑嚴禁盲目重試的機制根據 | P2 |
| mech-7 | serialization 三軌 | crates/serialization（Arrow=持久化軸、capnp/SBE=線格式軸；encoding 隨訊息旅行） | 資料轉換邊界（精度 per-batch metadata、不自適應點） | P2 |
| mech-8 | clock／timer | crates/common clock（TestClock/LiveClock；全域 AtomicTime 單例 CAS 遞增） | 時間語義與 timer 生命週期（cancel_timer 非 stop_timer） | P2 |

## 軌③流程主題鏈（edu——「這流程端到端」；教育裁定待人類確認）

| # | 鏈名 | 錨點 | 一句職責 | 優先序 |
|---|---|---|---|---|
| edu-1 | 一張訂單的旅程 | Strategy submit → RiskEngine → ExecutionEngine → SimulatedExchange／adapter → fill → Position → Account | 訂單端到端：下單到損益入帳 | P3† |
| edu-2 | 一個 bar 的旅程 | subscribe_bars → crates/data DataEngine（`src/engine/mod.rs`）→ aggregator（priority 5）→ strategy on_bar | 資料端到端：訂閱到策略收到 | P3† |
| edu-3 | kernel 雙模驅動 | crates/system NautilusKernel（`src/builder.rs`/`src/config.rs`；TestClock↔LiveClock、SimulatedExchange↔adapter） | backtest／live 同核互換的編排機制 | P3† |
| edu-4 | 崩潰恢復 replay | crates/event_store（RunIdentity/RunManifest）→ crates/system EventStoreConfig | append-only 日誌、崩潰恢復即初始化 | P3† |
| edu-5 | 啟動對帳 | crates/execution ExecutionManager（mass status 批次編排）→ external order 三態 | live 啟動時與 venue 對齊的流程 | P3† |
| edu-6 | 接一個新 venue | crates/adapters factory trait（OMS 型別決定點）＋ LiveNodeBuilder 接線 | adapter 整合標準動線（案例：bybit） | P3† |
| edu-7 | custom data 註冊到消費 | type_name registry（Python `register_custom_data_class` vs Rust `#[custom_data]`）→ data.* 路由 → Parquet 往返 | 動態型別系統的使用流程 | P3† |
| edu-8 | 純 Rust 使用面 | crates/testkit tester、examples/tutorials（workspace bin）、crates.io 消費 | 不經 Python 的完整使用路徑（cfg 不對稱 fail-loud 點） | P3† |

## 重複度盤點（生成前強制——docs × corpus × plan 三源對照）

本 repo docs 為行為契約權威（docs/AGENTS.md：docs 決定 capability、source 顯示 implementation）——concepts 34 章＋how_to 任務導向（run_rust_* 四篇、configure_live_trading、get_started_lighter）＋integrations 每 venue 一篇。既有 30 條 tour corpus 是 **skill 體系成立前的手動委製產物**（LLM 參考 concepts 撰寫＋背景 agent 逐錨點 grounding，manifest generator=manual）——與 concepts 同源、走讀載體。新 callstack corpus 是**第三層**，每軌須對前兩層證明邊際值：

| 軌 | docs 覆蓋 | corpus 覆蓋 | 裁決 |
|---|---|---|---|
| edu 8 鏈 | 高（concepts 各域專章；edu-8 另有 how_to 四篇；edu-6 另有 integrations） | 高（corpus 即 concepts 鏡像） | **全部降 P3†——概念×走讀雙層同源覆蓋，生成邊際值≈0**；僅在其他鏈跨縫幀經過時附帶引用，不單獨成篇 |
| mech 8 鏈 | 概念段高（message_bus／cache／networking／value_types／execution 專章） | 高 | **保留生成，價值軸移到 docs 沒有的三樣**：影響域機械事實（hub 統計）／幀級呼叫樹（可機械重錨）／「docs 宣稱 vs 實作縫」（corpus findings 已證此類縫存在：value_types doc drift、reports 20/34 註冊）。敘事規則：概念引用 concepts 連結不重寫；不變量段只寫 docs 未載陷阱 |
| ops 6 鏈 | 中——how_to 講「怎麼用」（configure_live_trading、run_rust_*、get_started_lighter、installation），不講「壞了去哪查」 | 幾乎零（僅 #12/#24 部分） | **排查視角無人提供＝新 corpus 主定位**。ops-4（nautilus CLI）docs+corpus 雙重零覆蓋升 P0；ops-5（DST）concepts/dst.md 專章高覆蓋，降 P2 並限縮到機械閘門排查子場景 |

## scripts／probe／一次性（plan 索引行，不成鏈——無對應使用者場景）

- adapter probe／fixture-capture bins：crates/adapters/*/bin/*（`*-http-public`、`*-ws-data`、`capture-*`）
- 資料轉換工具：crates/persistence `bin/to_json.rs`、`bin/to_parquet.rs`
- tutorials bins：examples/tutorials/src/bin/*（required-features examples）
- 文檔翻譯 gate：ai-analysis/scripts/ link_check.py、term_gate.py

## 生成執行（✅ 完成——user 裁定 agent 群全跑 13+1；前置檢查全過：F1 已修並行為驗證、graph 新鮮、profile 已補 python/+examples/ 前綴；過程紀律：並行 ≤3、每篇 agent 自測達標才回報、主 session 逐篇獨立複跑＋抽驗原文後落地）

- **agent 群並行**：token ~150M、牆鐘 ~2h；每篇自帶錨定機械驗證（chain_tour 暫存自測）、可並行
- **單 session 逐鏈**：一天額度；原版實證形態（16 篇／一 session）
- **前置依賴（ai-rules 反饋未固化前）**：chain_tour 幀錨正則只認 `.py`（Rust 載體 chain_tour REF_RE——crates/code-reality/src/chain_tour.rs）——Rust 幀全數落無錨跳過類。**本 repo 生成前需 ai-rules 先支援 `.rs` 錨**，否則鏈生成後場景落空
- **生成前置檢查（mosaic M2 實證坑吸收）**：
  1. 確認 ai-rules HEAD 已含 F1（動手前 `git -C ~/Github/ai-rules log --oneline -3`——mosaic D-f 教訓：對方 session 可能搶先落地）
  2. graph.db update（本 repo graph build 於 8/21 已 stale；mosaic 教訓：舊 graph 使重錨統計 same 偏低、搬家幀誤判）
  3. 生成 agent prompt 契約逐字嵌入：幀附註**雙空格** `  # `（M2 單空格→ident 污染→2,390 幀行批次返工）；幀行 path 用完整相對路徑禁裸檔名；入口總表含環境警語（NT 例：v1/v2 不可同 venv、examples 需先 `make build`、madsim 雙開關）
  4. agent 群並行上限 3（rate limit 實證），失敗者**序列重試**一次一個，勿立即重 spawn
  5. 重錨統計判讀預期：`.pyi` 幀與跨縫幀會進 skip/not-in-graph 分佈（graph .pyi 節點=0 已知盲區）——非失敗；moved-file 少量=真實函數搬家提示該幀重錨，正確行為
  6. 落地階段族名＝人類標題（無軌前綴，軌分類只在 README/plan）；工具用新版（`{NN}.tour`——ai-rules 5a9a270 已修）
  7. 驗收借用 rename 相似度當證據：100%=內容冪等純改名；顯著低=幀附註實質變化
- 分批菜單按軌分批（重複度盤點後）：P0 先（ops-4、ops-1、mech-1、mech-2 共 4 條）→ P1（ops-2/3、mech-3/4/5 共 5 條）→ P2（mech-6/7/8、ops-5/6 共 5 條）→ edu 軌 P3† 不單獨生成（雙層覆蓋，見盤點段）
