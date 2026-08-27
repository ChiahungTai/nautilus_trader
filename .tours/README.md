# NautilusTrader v2 CodeTour 導覽集

30 條編號導覽（CodeTour 格式），為 cold-start 走讀 NT v2（Rust-native）而生成——**docs/concepts 所有主要章節＋核心 crates 均有專屬 tour**。行號錨定於 commit `61590e4867`（provenance 見 `manifest.toml`）——多數步帶 pattern 雙錨，rebase 後行號漂移時由 pattern 自動校正（thread 頂標 L→L）；無 pattern 的步以步驟描述內的符號名重錨。

## 使用方式

- VS Code 安裝 **CodeTour** 擴充套件後，`.tours/` 自動被偵測；命令面板 `CodeTour: Start Tour` 開始，或從 Explorer 的 CodeTour treeview 點選。
- 排序與 Next Tour 由 **title 的數字前綴**決定（`NN - ` 兩位 zero-pad，與檔名無關）；primary tour 以 `"isPrimary": true` 標記（首次開 workspace 會主動詢問；現持旗標者＝`arch/LiveNode 啟動與狀態機/01.tour`）。步驟描述內的交叉引用為**可點擊 tour link**（方括號形式 `[目標 title#步號]`，點擊直達目標 tour）。
- 每條的最終步附 cross-tour links；不照順序跳讀也可以，各條自足。

## Corpus 結構（2026-08-24 整合後）

`.tours/` 三個目錄＋本 README＋manifest：

- **`arch/`（14 族）**：chain 排查導讀——由 `ai-analysis/blueprint/callstack/` 14 篇 callstack 文檔經 chain_tour 生成，`{NN}.tour` 純序號、`generator = "chain_tour"`（sources 連結各 md，重產冪等）。推薦動線 `01-`～`04-` 補零前綴（panel 群組 alphabetical 排序，前綴讓群序＝動線序：01-nautilus CLI 營運入口 → 02-wheel 建置與 stub 生成鏈 → 03-風控擋單判定鏈 → 04-MessageBus 路由機制）；其餘 10 族按任務查（LiveNode 啟動／Backtest 執行／撮合核心／實數算術／Cache 落地／網路用戶端／序列化三軌／時鐘計時器／DST 測試入口／Adapter 聯試）。文檔源含環境警語與 🟡🟢 findings；總索引見 blueprint README 的問題→入口表。
- **`learn/`（學習層，主題軸子層 `learn/rust/`）**：遷移對照走讀——服務精通 C++/Python 的開發者融合 Rust（mosaic v2 porting 學習線）。對照軸是**語義層心智模型遷移**（C++ std::move／RAII／copy ctor／dangling；Python 名字綁定／引用計數），與 archived 縫點的 **NT API 邊界對照**（.pyi↔crates）不同層。`generator = "manual"`；rust book 章節溯源寫在各條 description 首行（manifest `sources` 僅收 repo 內路徑——validator 驗存在性），`docs/concepts/rust.md` 為 repo 內錨；不設 isPrimary（全 corpus 前門維持單一）。首族 `01-所有權借用-vs-RAII`（4 條：所有權與 move／借用與可變參考／lifetime 與克隆／共享所有權）。
- **`archived/`（30 條）**：舊主題導讀 corpus——docs/concepts 章節鏡像、跨鏈策展（下方「閱讀順序與索引」所述），`generator = "manual"` curated 資產（重產前逐列提示保留）。primary 前門已移轉至 `arch/LiveNode 啟動與狀態機/01.tour`（archived 01 不再持旗標）。

**錨定**：三邊同機制——`line`＋`pattern` 雙錨，行號漂移由 pattern 校正；chain 族與 learn 族行號為生成時 working tree 快照（manifest `anchored_commit` 記錄）。

## 閱讀順序與索引

### 系列一：主幹（1-12）

| # | Tour | 檔案 | 縱切 |
|---|------|------|------|
| 1 | LiveNode 生命週期 | `livenode-lifecycle.tour` | Python 合約 → Rust 事件迴圈（系列破題） |
| 2 | Backtest 回測鏈 | `backtest-engine.tour` | 同一顆 NautilusKernel 的歷史資料驅動，與 live 對照 |
| 3 | 資料流 | `data-flow.tour` | 一個 Bar 的旅程：subscribe_bars → DataEngine → on_bar |
| 4 | 訂單流 | `order-flow.tour` | 一張訂單的旅程：submit → risk → execution → fill 回報 |
| 5 | Strategy 生命週期 | `strategy-lifecycle.tour` | Python subclass 背後的 Rust 引擎：註冊→啟動→事件→停止 |
| 6 | Actor 模式 | `actor-model.tour` | DataActor、thread-local registry 與 dispatch 機制 |
| 7 | Cache 與 persistence | `cache-persistence.tour` | 狀態的中心與落地：三張臉、snapshot-apply-swap、Parquet catalog |
| 8 | Portfolio 與會計 | `portfolio-accounting.tour` | 成交如何變成損益：Position 狀態機→PnL 公式→帳戶→聚合 |
| 9 | Adapter 整合 | `adapter-integration.tour` | venue client trait、factory 生產線與 LiveNode 接線（案例：bybit） |
| 10 | Event-store replay | `event-store-replay.tour` | v2 新子系統：append-only 日誌、崩潰恢復與無連線回放 |
| 11 | MessageBus 路由 | `msgbus-routing.tour` | typed router、endpoint vs topic、topic 命名真相源 |
| 12 | PyO3 建置鏈 | `pyo3-build-chain.tour` | Rust 如何長出 Python API（其他專案 Rust 遷移參考） |

### 系列二：進階/周邊（13-24）

| # | Tour | 檔案 | 縱切 |
|---|------|------|------|
| 13 | Reconciliation | `reconciliation.tour` | live 啟動對帳：mass status → 差異事件 → external order 三態 |
| 14 | Emulated orders | `order-emulator.tour` | 本地觸發、釋放轉正與 OTO/OUO 依附鏈 |
| 15 | Order book | `order-book.tour` | L1/L2/L3 訂單簿、own orders 與淨流動性視圖 |
| 16 | Instruments 與 synthetics | `instruments-synthetics.tour` | 可交易標的的定義層與兩種合成標的 |
| 17 | Value types | `value-types.tour` | Price/Quantity/Money 的 fixed-point 算術與溢出即崩潰 |
| 18 | Bar 聚合器 | `bar-aggregation.tour` | 從 tick 到 bar 的內部聚合生成線 |
| 19 | Risk engine | `risk-engine.tour` | 下單前檢查全鏈、TradingState 與滑動視窗節流 |
| 20 | Networking | `networking.tour` | HTTP/WS/TCP 共用 client 層與 reliability policy 積木 |
| 21 | Serialization | `serialization.tour` | Arrow 列存與 Cap'n Proto/SBE 線格式三軌 |
| 22 | Reports 與 tearsheet | `reports-tearsheet.tour` | 從 Rust 統計到互動報表（含 CanonicalBacktestResult） |
| 23 | Configuration 系統 | `configuration.tour` | T vs Option<T>、bon Builder 與跨語言 config |
| 24 | DST | `dst.tour` | 確定性模擬測試：seed、source-level seam 與機械閘門 |

### 系列三：補全覆蓋（25-30）

| # | Tour | 檔案 | 縱切 |
|---|------|------|------|
| 25 | Options 與 Greeks | `options-greeks.tour` | venue 串流與本地 Black-Scholes 雙路徑；option chain 聚合 |
| 26 | Logging | `logging.tour` | MPSC 高效能日誌管線；從 log 巨集到 stdout/file |
| 27 | Events | `events-causal-chain.tour` | 一筆 OrderFilled 的因果鏈：order→position→account |
| 28 | Custom data | `custom-data.tour` | type_name 註冊、data.* 路由與 Parquet 往返 |
| 29 | Clock 與時間 | `clock-time.tour` | TestClock/LiveClock 雙模時間軸與 timer 生命週期 |
| 30 | 純 Rust 路徑 | `pure-rust-path.tour` | 不經 Python 的使用面與 testkit（系列收尾） |

**推薦路線**：主系列 1→2（live/backtest 對照組）→ 3→4（資料與訂單兩條主幹）→ 5→6（擴充點）→ 7→8（狀態與會計）→ 9（接 venue）→ 10→11（事件日誌與訊息基礎設施）→ 12（建置鏈收尾）。只走三條的最短路徑：1、3、4。系列二按需跳讀（每條自足）；若要走系統，13→14 接 4 的下游、17 是量化使用者必讀、24 是 v2 測試哲學的總結。系列三是補全：25（若交易選擇權）、26-29 是基礎設施總覽、30 是 Rust-first 世界觀的收束（mosaic v2 全 Rust 目標的預演）。

## 生成日誌

- 方法：SCAN/MAP（CRG graph 已建）之後的 NARRATE+TOUR 量產。29 條新 tour（2-30）各由一個背景調查 agent 做 grounding——**rg 定位＋Read（錨點行 ±15 行）實證＋回報附該行原文 quote**；主 session 對每條回報抽 2-4 個關鍵錨點複驗後才寫入 tour JSON。
- 錨點自檢：三階段抽樣——系列一（seed=42）、系列二（seed=24）、系列三（seed=30）各從步驟池隨機抽 20 步重 Read。**含撰寫期抽驗共約 129 次獨立錨點驗證，全數命中、0 mismatch**。
- 規模：30 條 tour、358 步、30 個縫點標註（每條至少一次 .pyi ↔ crates 對照；10/30 為「缺席的綁定」等變體）。
- 行號基準：commit `61590e4867` working tree（2026-08-21/22 生成）。
- CRG graph 角色：grounding 以 rg＋Read 為主——先前實證 graph 的 Python↔Rust 邊=0、.pyi 節點=0，跨語言縫靠讀兩側補，graph 對本任務增益有限。
- 工具紀律：並行 agent 上限 3（實測撞 rate limit 後調降為 2）；CodeTour 排序機制經查證為 title 數字前綴（檔名無關），故檔名採 kebab-case、編號放 title。
- 契約：description 一律 markdown、錨點一律 `file:line`——內容層與 renderer 分離，日後可換投影。

## Findings（生成過程發現的 v2 事實/陷阱/命名變遷）

### 架構與命名（系列一）

1. v1 `TradingNode` → v2 `LiveNode`；v2 沒有 LiveEngine/Trader 的 Python 物件——`Trader` 是 `crates/system` 的純 Rust struct，由 Kernel 持有。
2. **backtest 與 live 共用同一顆 `NautilusKernel`**：被替換的只有 clock（TestClock↔LiveClock）、clients（SimulatedExchange↔adapter）、驅動迴圈；撮合真身在 `crates/execution`（backtest crate 對撮合零實作）。
3. `DataClient`/`ExecutionClient` trait 都在 **crates/common**（不在同名 crate）；v1 `FactoryRouter` → v2 factory trait＋LiveNodeBuilder；**OMS 型別在 factory 決定**。
4. v2 沒有 `decompose`（rg 全 repo 零命中）；生命週期收尾是 stop→reset→dispose。
5. `EventStoreConfig` 的家在 `crates/system`（`crates/event_store` 反向 re-export）；`NautilusKernelConfig` 是 **trait 不是 struct**（三個實作者）。
6. `AccountType` 是 enum＋`enum_dispatch`（新增 **Wallet**）；兩個 runner.rs（common=sender 側、live=消費側）。

### 行為陷阱（系列一）

7. msgbus **typed 與 Any 雙軌分離，混用靜默丿訊息**；`*` 是字元級萬用（非 segment 級）。
8. `ExecutionClient` 命令方法是 **default no-op**（漏實作只留 log）；OrderDenied vs OrderRejected vs in-flight 的語彙三分。
9. event-store replay 需 `load_state=true`；replay 分支 `run()`/`start()` 各一份；fail-stop 停止記錄不停交易；correlation headers propagation 未完成（captured run 多為空）。
10. Redis cache 寫入 buffered（`dispose()` 才 flush）；market data 進 backing 預設關。
11. Rust actor 無 ID 統一註冊為 "DataActor"；`subscribe_bars` 用 `.standard()` topic（自訂 bar type 收不到的常見原因）。
12. Position 內部 f64（docs 明言無 exact-decimal 保證）；Money 邊界才是 fixed-point。

### 系列二補充

13. **Reconciliation**：v2 沒有 `OrderReconciled` 事件型別（標準事件＋`reconciliation=true` 旗標）；startup 批次編排在 `ExecutionManager`（刻意繞過 engine per-report 入口）；external order 三態歸屬（claim / EXTERNAL+VENUE / EXTERNAL+RECONCILIATION）。
14. **Emulator**：與 MatchingEngine **共用同一顆 `OrderMatchingCore`**（重用非平行）；兩套觸發兩套事件（`OrderEmulated/Released` vs venue 的 `OrderTriggered`）；v1 的 Python `OrderEmulator` 類消失（config 形同佔位、kernel 未消費）；emulated 路徑繞過 RiskEngine。
15. **Order book**：L2「每檔一單」＝deterministic AHash 把價格壓成 order_id（不是另寫結構）；`apply_delta`/`unchecked` 並存是 FFI 的 Ustr interning 陷阱；回測兩本書並行（cache 書 vs matching engine 自帶書）。
16. **Instruments**：`SyntheticInstrument` 不在 `InstrumentAny` enum 內（判定靠 `venue == SYNTH`）；continuous futures 在 v2 **不是 instrument 型別**（params 驅動的 bar 資料工程）；**Python 層沒有 InstrumentAny**（enum 在邊界拆成 18 個具體 class）。
17. **Value types**：兩種 rounding 並存（f64 邊界 half-away-from-zero、Decimal 邊界 banker's）；spurious-bits 驗證在 `from_raw` 家族被註解掉（`TODO: Enforce ... in v2`）；precision 只控制顯示不參與相等（只比 raw）；docs value_types.md 範例仍是 v1 路徑（doc drift）。
18. **Bar 聚合**：`BarType` 從 v1 struct 變 v2 **enum**（Composite `@` 語法一等變體）；聚合器 priority 5（built-in 10 與 user 0 之間——策略看到 tick 前聚合器已消化）；historical 聚合每聚合器一顆獨立 TestClock；亂序 tick 靜默丟棄、空窗以 last_close 造平盤 bar。
19. **Risk**：節流是**滑動視窗非 token bucket**（超限 drop 並 deny）；`set_trading_state` **無 production 呼叫者**（Rust 手動剎車、Python 未暴露）；modify 超限 reason 是 hard-coded 字串（與標準化 code 宣稱有缺口）；cancel/query 完全不經 risk；帳戶缺失不是全面 deny（回測寬容）。
20. **Networking**：兩套限流勿混（network GCRA **等待式** vs common Throttler **drop 式**）；HTTP client 不自動 retry（RetryManager 是獨立 stateless 積木）；**WS send 成功≠送達**（epoch 綁定版失敗不 replay——下單路徑嚴禁盲目重試）；v1 的 Python network 模組全滅（只剩 `TransportBackend` 一個 enum stub）。
21. **Serialization**：三格式分工（Arrow=持久化軸、capnp/SBE=線格式軸）；**SBE 是手寫 codec**（非 schema 生成）；Arrow 的 precision 走 per-batch metadata（**wrangler 建構要帶對、讀檔不自適應**）；`system_capnp` 已生成未接線；**encoding 隨訊息旅行**（Redis stream 欄位）。
22. **Reports**：34 個統計模組**只預設註冊 20 個**（MaxDrawdown 是 opt-in——tearsheet 的 drawdown 圖其實是 Python pandas 現算）；`Portfolio::statistics()` 每次重算；CanonicalBacktestResult 三板斧（identity 正規化＋無序排序＋**f64 位元級 hex 編碼**）＋BLAKE3 digest。
23. **Configuration**：三條構造路徑驗證保證不同（builder/py_new 有 validate、**struct literal 完全不驗**）；Default 與 `builder().build()` 系統性分歧（bybit polling：default=60s、builder=停用）；`**_kwargs` 吸收 subclass 欄位僅三人名單（DataActor/Strategy/ExecutionAlgorithm config）。
24. **DST**：seed 有兩個層次（madsim runtime seed 由 env 控制 vs event_store `RunIdentity.seed` 寫進 `RunManifest` 持久化）；**雙開關靜默 fallback**（`simulation` feature＋`RUSTFLAGS=--cfg madsim` 只設一個直接落回真 tokio）；madsim 只換 4 個 tokio 子模組（time/task/runtime/signal），網路模擬是另一個 feature（turmoil）；Python/FFI 明確 out of scope；repo 誠實揭露不做 end-to-end same-seed diff。

### 系列三補充（25-30）

25. **Options/Greeks**：檔名分工陷阱——venue 的 `OptionGreeks` 在 `option_chain.rs`、本地計算型別在 `greeks.rs`；`StrikeRange` 的 Delta 是兩層解析（model 層只 fallback ATM±5、aggregator 才真正用 Greeks 解）；OptionSpread/BinaryOption 進不了 chain 檔案；Python 建構子把巢狀 greeks 攤平成五個 float。
26. **Logging**：核心 struct 就叫 `Logger`（無 `NautilusLogger`）；高效能手法是 **producer 端過濾**（進 channel 前就丟）＋MPSC＋thread-local intern；`NAUTILUS_LOG` 與 `RUST_LOG` 是兩套獨立系統（後者走 tracing bridge 不進 Nautilus log 檔）；ERROR 只走 stderr；Rust 巨集的 component 是 `module_path!()`、Python 元件是 actor_id。
27. **Events**：v1 `PositionUpdated` 拆成 `PositionChanged`（進 handler）與 `PositionAdjusted`（**不進 strategy handler**，只能從 `position.adjustments()` 查）；**`OrderEventAny` 不出 Rust**（Python 面是 28 個離散 class）；FillVoid 修正**不是反向 fill**——用 `causation_id` 從 replay 歷史重建；batch 事件（accepted_batch 等）不在 enum 裡。
28. **Custom data**：本質是**以 `type_name` 為 identity key 的動態型別系統**（topic/catalog 路徑/codec 全靠字串 key，引擎零硬編碼）；兩條註冊路（Python `register_custom_data_class` vs Rust `#[custom_data]`）收斂到同一組 registries；`subscribe_data(client_id=None)` **只掛主題不送命令**；Streaming Feather 不支援 custom data；wrapper 的 type_name 用 `Box::leak` intern 是刻意設計。
29. **Clock**：**沒有 `stop_timer`**（API 是 `cancel_timer`）；Clock **無時區參數**（一切 UTC UNIX ns，時區語意屬 bar/aggregation 層）；**Python 面無 TestClock/LiveClock 之分**（單一 `Clock` class、`new_test()` 建 TestClock）；LiveClock 的時間來源是全域 `AtomicTime` 單例（CAS 保證全進程嚴格遞增）；backtest heap 的 tie-break 用 monotonic sequence 而非隨機 UUID（可重現）。
30. **純 Rust**：docs capability matrix 明列 Rust 缺三項（Controller/Tearsheets/config serialization）；**testkit 的 tester 就是普通 strategy**（同一個 `nautilus_strategy!` 巨集造的）；cfg 不對稱被轉成 **fail-loud runtime 錯誤**（如純 Rust build 遇 controller config 直接 bail）；`nautilus_strategy!` 在 crates/trading 的 macros.rs（不在 common）；crates 已發佈 crates.io——外部專案不需 build 整個 repo。

## 縫點觀察（Python↔Rust 薄層設計，供 mosaic 跨語言規劃回饋）

- **三層縫結構穩定重複**：`.pyi` stub ↔ PyO3 wrapper（`pyclass(name=...)` 改名曝光）↔ Rust 真身。wrapper newtype 隔離 PyO3 型別污染，Rust 命名不洩漏。
- **縫的生成是單向的**（Rust→Python），治理靠「禁手改生成物＋CI drift gate」——生成鏈的權威性是治理問題。
- **縫型光譜**（系列二擴充）：①回呼縫（weakref `dispatch_on_*`）；②資料縫（`wrap_python_indicator`）；③缺席縫（event_store 無綁定——API surface 演化中）；④**反向縫**（Rust engine 呼回 Python `ReportProvider`——雙向跨界在同一組方法上）；⑤**斷裂縫**（network crate 的 Python 面只剩一個 enum——v1 Python 模組整層淘汰的極端案例）。
- **縫的語義不對稱**：Python 無法表達 Rust 的 `None`（bybit `.or()` fallback——Python `None` 永遠解析成 default，只有 Rust builder 能真正停用）；命名＋型別雙斷層（`max_order_submit_rate: str` ↔ `max_order_submit: RateLimit`）全靠 hand-written 綁定層轉換，stub 生成器不管這層。
- **enum 在邊界被拆解是系統性模式**：Python 面沒有 `OrderEventAny`（28 個離散 class）、沒有 `InstrumentAny`（18 個具體 class）、沒有 TestClock/LiveClock 之分（單一 `Clock`）——closed enum 是 Rust 內部多型機制；**PyClock 是反向操作**（合併兩實作成單一 class 以消除重複 glue）——縫的形狀可在「攤平/合併/收窄」三個方向任選。
- **混合 namespace**：`analysis/__init__.pyi` 同檔含 pyo3 生成的 stub 與純 Python 模組的 re-export——契約靠這份檔案對齊兩個世界。
- **測試↔生產也是一種縫**：DST facade（`cfg` 編譯期替換零 runtime dispatch）、turmoil net swap——mosaic 未來做 deterministic replay 可直接借鑑此模式。
- **成本重心在生成後工程**（`generate_stubs.py` ~3200 行的後處理管線）而非 pyo3 綁定本身；`_fixup.py` 的 `__module__` 重指（pickle）與 `sys.modules` 別名是必要 runtime 修補。
