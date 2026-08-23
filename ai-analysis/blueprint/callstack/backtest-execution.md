# Backtest 執行鏈（ops-3）

> **讀者**：回測跑不起來／結果異常時，需要沿執行鏈定位「卡在哪一層」的人。
> **定位**：callstack-plan ops-3——BacktestNode／BacktestEngine 的建構、歷史資料驅動迴圈、結果收尾（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[crates/AGENTS.md](../../../crates/AGENTS.md)（L7 backtest 層）、[docs/concepts/backtesting](../../../docs/concepts/backtesting/index.md)（概念面）、[.tours/README.md](../../../.tours/README.md) finding 2／18（本檔已實讀驗證）。

## 1. 入口總表

| 入口 | 形態 | 觸發 |
|---|---|---|
| `BacktestNode(configs).run()`（Python） | 高階編排 | catalog 驅動批次回測：venue／data／engine 全由 `BacktestRunConfig` 描述 |
| `BacktestEngine(config).run()`（Python） | 低階手動 | 互動式回測：手動 `add_venue`／`add_instrument`／`add_data`／`add_strategy` |
| `BacktestNode::run()`／`BacktestEngine::run()`（Rust） | library API | 純 Rust 消費端（tests／native 策略），無 PyO3 |

Python 面是薄殼：`python/nautilus_trader/backtest/__init__.py:17` 從 `_libnautilus.backtest` re-export；方法本體在 PyO3 綁定層（`crates/backtest/src/python/node.rs`／`python/engine.rs`）直接轉呼叫 Rust core。

**環境警語**：
- ⚠ **「live 正常、只在 backtest 壞」先比對兩替換點**：backtest 與 live 共用同一顆 `NautilusKernel`（crates/system），被替換的只有 ① clock（`TestClock`↔`LiveClock`，經 `ClockFactory::for_environment`）與 ② venue client（`SimulatedExchange`↔真實 adapter），加上 ③ 驅動迴圈（`run_impl` 以歷史資料推進，live 由事件驅動）。這三點之外的行為差異不是「backtest 特有 bug」。
- ⚠ 資料時區／catalog 內容問題在 **persistence 層**（catalog query／parquet session），不在本鏈——本鏈只做「catalog 給什麼就照 ts_init 順序重放」。查資料正確性走 persistence 鏈，斷鏈邊界在 `dispatch_query`（node.rs:560）。
- ⚠ `BacktestNode` 限**單一 run config**（thread-local MessageBus 限制，node.rs:330）——多 config 建構即 bail，平行回測須多執行緒／多進程。

## 2. 主 call stack

### 場景 1：BacktestNode／Engine 建構（config→kernel→venue／instrument 注入）

```
BacktestNode::py_new() crates/backtest/src/python/node.rs:57  # Python `BacktestNode(configs)` 進入點（PyO3）
└── BacktestNode::new() crates/backtest/src/node.rs:70  # 空 configs 防護＋一致性驗證
    └── validate_configs() crates/backtest/src/node.rs:327  # 單 config 限制／重複 ID／venue 對映／L2-L3 需 book data／start<=end
BacktestNode::build() crates/backtest/src/node.rs:96  # 逐 config 建 engine（raise_exception=false 時失敗僅 log skip）
└── build_engine() crates/backtest/src/node.rs:218  # venue config→SimulatedVenueConfig；data config→catalog instrument 載入
    ├── BacktestEngine::new() crates/backtest/src/engine.rs:142  # 強制 drop_instruments_on_reset=false＋建 NautilusKernel
    │   └── NautilusKernel::new() crates/system/src/kernel.rs:186  # kernel 組裝（cache／data-risk-exec 三引擎／trader）
    │       └── ClockFactory::for_environment() crates/system/src/clock_factory.rs:60  # Environment::Backtest→TestClock（live 替換點）
    ├── BacktestEngine::add_venue() crates/backtest/src/engine.rs:275  # venue 註冊（重複 bail）；exchange＋exec client 接線
    │   ├── SimulatedExchange::new() crates/backtest/src/exchange.rs:193  # 模擬交易所本體（掛 kernel cache／clock）
    │   └── BacktestExecutionClient::new() crates/backtest/src/execution_client.rs:81  # exec_engine↔exchange 橋接（註冊進 exec engine）
    ├── create_catalog() crates/backtest/src/node.rs:538  # catalog URI（fs protocol 前綴）→ParquetDataCatalog
    └── BacktestEngine::add_instrument() crates/backtest/src/engine.rs:360  # exchange 內 matching engine 建立＋market data client
```

### 場景 2：oneshot 資料驅動主迴圈（catalog 全量→TestClock 推進→撮合）

```
BacktestNode::py_run() crates/backtest/src/python/node.rs:98  # Python `node.run()` 進入點（PyO3）
└── BacktestNode::run() crates/backtest/src/node.rs:147  # auto-build→逐 config 執行→收集 BacktestResult
    └── run_oneshot() crates/backtest/src/node.rs:401  # chunk_size=None 全量路徑：載入→sort→engine.run
        ├── load_data() crates/backtest/src/node.rs:550  # catalog query 全量物化為 Vec<Data>
        │   └── dispatch_query() crates/backtest/src/node.rs:560  # NautilusDataType→query::<T>；時間窗取交集（max start／min end）
        ├── BacktestEngine::add_data() crates/backtest/src/engine.rs:424  # has_data 追蹤＋時間界擴展＋注入 iterator（validate=false）
        │   └── BacktestDataIterator::add_data() crates/backtest/src/data_iterator.rs:119  # 多資料流 merge-heap（ts_init 序）
        └── BacktestEngine::run() crates/backtest/src/engine.rs:664  # funding error gate；非 streaming 即收尾
            └── BacktestEngine::run_impl() crates/backtest/src/engine.rs:693  # 主迴圈本體（iteration=0 首輪初始化＋kernel.start）
                ├── BacktestEngine::advance_time_impl() crates/backtest/src/engine.rs:1417  # 跨 tick 時鐘推進→timer 事件結算
                │   ├── TimeEventAccumulator::advance_clock() crates/backtest/src/accumulator.rs:96  # clock 事件入 heap（tie-break: sequence）
                │   │   └── TestClock::advance_time() crates/common/src/clock.rs:898  # timer queue 觸發（時間非遞減 assert）
                │   └── BacktestEngine::run_timer_handlers_at() crates/backtest/src/engine.rs:1551  # 同 ts handler 連發＋drain 命令佇列
                ├── BacktestEngine::route_data_to_exchange() crates/backtest/src/engine.rs:1364  # 依 venue 分派；MarkPrice/IndexPrice/Custom 不進撮合
                │   └── SimulatedExchange::process_quote_tick() crates/backtest/src/exchange.rs:868  # 惰性建 matching engine→餵撮合
                │       └── MatchingEngine::process_quote_tick() crates/execution/src/matching_engine/mod.rs:1516  # 撮合真身（crates/execution 非 backtest crate）
                ├── DataEngine::process_data() crates/data/src/engine/mod.rs:1755  # cache 寫入＋msgbus publish→策略訂閱回調
                ├── BacktestEngine::settle_venues() crates/backtest/src/engine.rs:1783  # drain→exchange.process→iterate_matching（收斂迴圈）
                │   ├── SimulatedExchange::process() crates/backtest/src/exchange.rs:1453  # inflight（latency model）／message queue 命令結算
                │   └── SimulatedExchange::iterate_matching_engines() crates/backtest/src/exchange.rs:663  # 逐 instrument 撮合迭代
                │       └── MatchingEngine::iterate() crates/execution/src/matching_engine/mod.rs:3641  # bid/ask 撮合＋fill 事件生成
                └── BacktestEngine::finalize_timestamp() crates/backtest/src/engine.rs:1578  # 同 ts 收斂：settle→timer→funding→modules→liquidation
```

### 場景 3：streaming chunk 模式（chunk_size 設定時）

```
run_streaming() crates/backtest/src/node.rs:420  # chunk_size=Some 路徑：單 config 串流／多 config 合併
├── dispatch_query() crates/backtest/src/node.rs:560  # 單 config：QueryResult 串流迭代（不物化全量）
├── load_and_merge_data() crates/backtest/src/node.rs:523  # 多 config：全載＋跨型別 merge-sort
└── stream_chunks() crates/backtest/src/node.rs:452  # chunk 迴圈：run(streaming=true)→clear_data→下一批
    ├── take_aligned_chunk() crates/backtest/src/node.rs:497  # chunk_size 取量＋同 ts 邊界擴展（timer flush 正確性）
    └── BacktestEngine::run() crates/backtest/src/engine.rs:664  # streaming=true 不收尾；shutdown 請求即止（不進下一 chunk）
```

### 場景 4：收尾與結果（end_with_result→get_result→CanonicalBacktestResult）

```
BacktestEngine::end_with_result() crates/backtest/src/engine.rs:919  # 尾段 timer flush→stop trader→settle→save state→停三引擎
├── BacktestEngine::flush_accumulator_events() crates/backtest/src/engine.rs:1473  # 尾部 timer 結算（shutdown 時 cap 在 last_ns）
├── NautilusKernel::stop_trader() crates/system/src/kernel.rs:797  # trader 停止（on_stop 殘留命令隨後 settle）
├── BacktestEngine::settle_venues() crates/backtest/src/engine.rs:1783  # 推進至 inflight 最遠時刻＋殘留命令結算
└── NautilusKernel::save_trader_state() crates/system/src/kernel.rs:870  # trader 狀態持久化（save_state 配置時才有 IO）
BacktestEngine::get_result() crates/backtest/src/engine.rs:1106  # cache/orders/portfolio 統計→BacktestResult（node.run 逐 config 收集）
└── BacktestEngine::build_result_summary() crates/backtest/src/engine.rs:1262  # orders/positions/account 餘額文字摘要
BacktestEngine::get_canonical_result() crates/backtest/src/engine.rs:1170  # 版本化確定性投影（排除 host/隨機 ID/wall-clock 噪音）
```

## 3. 分層敘事

- **Node 層（編排）**：`BacktestNode` 只做 config→engine 的編排與 catalog 取數；撮合／時間推進零實作。建構期 `validate_configs` 擋四類配置錯（node.rs:330-396）；`build`／`run` 失敗在 `raise_exception=false` 時走 **log-and-skip**（node.rs:106-109、165-173）——症狀是「結果 Vec 少一筆／該 config 沒跑」而非 crash，先翻 log 的 `Error building/running backtest` 行。
- **Engine 主迴圈（`run_impl` 三段）**：① 首輪 `iteration==0` 初始化（時鐘歸位→exchange 帳戶初始化→`kernel.start`→`start_trader`→drain 訂閱命令，engine.rs:743-790）——策略 `on_start` 的訂閱在此落位，漏了這步 historical 聚合會掉第一根 tick；② 主迴圈按 `ts_init` 逐筆：advance→route→process→settle→finalize（engine.rs:814-877）；③ 尾段結算（殘留命令＋timer flush 到 `end_ns`）。
- **時間層**：所有 component clock（kernel＋trader 元件，含 historical bar 聚合器各自獨立的 TestClock）由 `collect_all_clocks`（engine.rs:1770）集合推進；`advance_clock_on_accumulator` 對每顆 clock downcast `TestClock`，**非 TestClock 直接 expect 崩潰**（engine.rs:1894-1897）。timer 事件經 `TimeEventAccumulator` heap 化，tie-break 用 monotonic sequence 取代隨機 UUID（accumulator.rs:39-51）——同 tick 事件序可重現。logging clock 切 static mode 讓 log 時間戳落在回測時間軸（engine.rs:768-769）。
- **撮合層**：`SimulatedExchange` 是 backtest 側的殼——order book 狀態與撮合真身在 `crates/execution` 的 `MatchingEngine`（backtest crate 對撮合零實作；.tours finding 2 實讀成立）。資料流雙寫：`route_data_to_exchange` 餵撮合（engine.rs:858），`DataEngine::process_data` 走 cache→msgbus→策略（engine.rs:859）——**兩路獨立**，策略沒收到資料≠撮合沒收到。
- **錯誤路徑**：config 期錯誤全 anyhow bail（可讀訊息）；runtime 期三種風格並存——ensure/bail（`start>end`、data 未 sort、venue 未註冊，engine.rs:733／:700／:393）、**panic**（exchange 收到無 instrument 的資料，exchange.rs:882-886；`SimulatedExchange::send` 收到不支援的命令型別，exchange.rs:749）、以及 funding 結算失敗的**延遲爆**（存進 `funding_error`，下一次 `run()` 或 `end_with_result` 才 bail，engine.rs:671-673／:920）。
- **IO 副作用**：catalog 讀取（persistence 層）；`save_trader_state`（`save_state=true` 時）；log 檔（`bypass_logging=false` 時）。回測本身無網路／無外部 venue 寫入。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| catalog URI→ParquetDataCatalog | `protocol://path` 組裝＋storage options 傳遞 | crates/backtest/src/node.rs:538 |
| NautilusDataType→具型 query | enum 分派到 `query::<QuoteTick/TradeTick/Bar/...>`（11 型） | crates/backtest/src/node.rs:574 |
| run 窗∩data 窗 | `max_opt`（start）／`min_opt`（end）取交集 | crates/backtest/src/node.rs:569 |
| BacktestVenueConfig→SimulatedVenueConfig | 逐欄 builder 轉換（30+ 欄位） | crates/backtest/src/node.rs:246 |
| starting_balances 字串→Money | `str::parse::<Money>`（失敗即 bail） | crates/backtest/src/node.rs:223 |
| Data enum→exchange 分派 | per-variant `process_*`（venue 對映；Mark/Index/Custom/Defi 豁免） | crates/backtest/src/engine.rs:1381 |

## 5. 不變量與陷阱

- 🟡 **缺 instrument 的資料在撮合層 panic 非 bail**（exchange.rs:880-886）：`process_quote_tick` 找不到 matching engine 且 cache 無 instrument 時直接 `panic!`。node 路徑 `add_data(validate=false)`（engine.rs:408）不會事前擋；run 期 depth check 只涵蓋 L2/L3 book_type 缺 book data（engine.rs:706-728），**L1 quotes 缺 instrument 會一路走到 panic**——「panic 在 MatchingEngine」先查 instrument 是否入場（build_engine 的 catalog query 是否載到）。
- 🟡 **單 config 限制**（node.rs:328-334）：kernel MessageBus 是 thread-local 單例——`BacktestNode` 傳多個 config 直接 bail；平行回測須每執行緒一顆 node。手動 `BacktestEngine` 路徑同理：同執行緒建第二顆 engine 會撞 thread-local 狀態。
- 🟡 **raise_exception=false 的靜默 skip**（node.rs:106-109、165-173）：build／run 失敗只 log，成功返回不保證每個 config 有 engine／結果。「回測結果比預期少一筆」先查 error log，不是資料問題。
- 🟡 **funding 結算失敗延遲爆**（engine.rs:671-679、920）：失敗存 `funding_error` 後 `abort_run` 停機，但錯誤要等下一次 `run()`／`end_with_result()` 才抛——「第一次 run 好好的、第二次莫名 bail」是此設計的症狀。
- 🟡 **時鐘倒退即崩潰**：`TestClock::advance_time` assert `to >= from`（clock.rs:903-906）——自訂 actor 在 handler 內排過去時間的 alert 會直接崩（crash-only，不留靜默漂移）。
- 🟢 **撮合與 live 同源**：`MatchingEngine`／`OrderMatchingCore` 在 crates/execution，backtest 只替換 clock／client／驅動迴圈——撮合行為差異優先懷疑資料與 venue config（fill/latency model），而非「backtest 撮合是另一套」。
- 🟢 **同 tick 事件序可重現**：accumulator tie-break 用遞增 sequence（accumulator.rs:39-51），非隨機 event ID——同輸入回測的事件序確定性有結構保證。
- 🟢 **streaming chunk 對齊同 ts 邊界**（node.rs:497-521＋測試 node.rs:691-701）：同 timestamp 的事件不跨 chunk 切開，否則 timer 提前 finalize 產生合成事件——改 chunk_size 不改結果是此設計的驗收線。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| Python 殼 | `BacktestNode` re-export | python/nautilus_trader/backtest/__init__.py:17 |
| PyO3 門面 | `BacktestNode::py_new()`／`py_build()`／`py_run()` | crates/backtest/src/python/node.rs:57／:80／:98 |
| PyO3 門面 | `PyBacktestEngine`（`py_new`／`py_run`／`py_get_result`） | crates/backtest/src/python/engine.rs:94／:120／:565／:602 |
| node 編排 | `BacktestNode::new()`／`build()`／`run()` | crates/backtest/src/node.rs:70／:96／:147 |
| node 編排 | `validate_configs`／`build_engine`／`create_catalog`／`load_data`／`dispatch_query` | crates/backtest/src/node.rs:327／:218／:538／:550／:560 |
| node 串流 | `run_oneshot`／`run_streaming`／`stream_chunks`／`take_aligned_chunk`／`load_and_merge_data` | crates/backtest/src/node.rs:401／:420／:452／:497／:523 |
| engine | `BacktestEngine::new()`／`add_venue()`／`add_instrument()`／`add_data()` | crates/backtest/src/engine.rs:142／:275／:360／:424 |
| engine 迴圈 | `run()`／`run_impl()`／`route_data_to_exchange()`／`advance_time_impl()`／`finalize_timestamp()` | crates/backtest/src/engine.rs:664／:693／:1364／:1417／:1578 |
| engine 時間 | `flush_accumulator_events()`／`process_next_timer()`／`run_timer_handlers_at()`／`collect_all_clocks()`／`set_all_clocks_time()` | crates/backtest/src/engine.rs:1473／:1520／:1551／:1770／:1901 |
| engine 結算 | `settle_venues()`／`drain_command_queues()`／`settle_funding_rates()`／`run_venue_modules()` | crates/backtest/src/engine.rs:1783／:1867／:1610／:1828 |
| engine 收尾 | `end()`／`end_with_result()`／`abort_run()`／`get_result()`／`get_canonical_result()`／`build_result_summary()` | crates/backtest/src/engine.rs:908／:919／:895／:1106／:1170／:1262 |
| exchange | `SimulatedExchange::new()`／`send()`／`process()`／`iterate_matching_engines()`／`set_clock_time()` | crates/backtest/src/exchange.rs:193／:715／:1453／:663／:705 |
| exchange 餵資料 | `process_quote_tick()`／`process_trade_tick()`／`process_bar()`／`process_order_book_delta()` | crates/backtest/src/exchange.rs:868／:901／:934／:769 |
| exec client | `BacktestExecutionClient::new()`／`submit_order()`／`drain_queued_events()` | crates/backtest/src/execution_client.rs:81／:191／:127 |
| kernel | `NautilusKernel::new()`／`start_trader()`／`stop_trader()`／`save_trader_state()`／`is_shutdown_requested()` | crates/system/src/kernel.rs:186／:752／:797／:870／:555 |
| clock | `ClockFactory::for_environment()`／`TestClock::advance_time()` | crates/system/src/clock_factory.rs:60／crates/common/src/clock.rs:898 |
| 撮合真身 | `MatchingEngine::process_quote_tick()`／`iterate()` | crates/execution/src/matching_engine/mod.rs:1516／:3641 |
| 資料派發 | `DataEngine::process_data()`／historical 聚合獨立時鐘 `preprocess_historical_events` | crates/data/src/engine/mod.rs:1755／crates/data/src/aggregation.rs:2032 |
