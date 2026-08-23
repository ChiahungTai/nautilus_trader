# LiveNode 啟動與停止（ops-2）

> **讀者**：live 節點起不來／啟動中途卡住／停止收尾異常時，需要沿程式碼鏈排查的人。
> **定位**：callstack-plan ops-2——LiveNodeBuilder → LiveNode → run loop 的啟動鏈與狀態機（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[.tours/README.md](../../../.tours/README.md) Findings #1/#2/#3/#6/#9（v1 TradingNode→v2 LiveNode、kernel 共用、factory trait、雙 runner）、[docs/concepts/live.md](../../../docs/concepts/live.md)（使用面）、[docs/how_to/configure_live_trading.md](../../../docs/how_to/configure_live_trading.md)、[crates/AGENTS.md](../../../crates/AGENTS.md)。

## 1. 入口總表

| 入口 | 形態 | 觸發 |
|---|---|---|
| `LiveNode.builder(name, trader_id, env)`（Python） | fluent builder | 主要路徑：factory 註冊 clients→build→run（betfair data_tester 範例見場景 1） |
| `LiveNode.build(name, config)`（Python/Rust 共用） | config 直建 | 預組態捷徑——**不接 adapter clients**、不能裝 event store |
| `LiveNode::builder(trader_id, env)`（純 Rust） | fluent builder | 純 Rust 面同款（examples/tutorials/src/bin/lighter_nvda_composite_mm.rs:128） |
| `node.run()` | 自持事件迴圈 | 訊號處理＋維護任務＋自動 shutdown 全包（live 主模式） |
| `node.start()` ＋ `node.poll()` | 手動生命週期 | host loop 整合：start 連線對帳但不進迴圈，poll 分批消費 queue |
| `node.stop()` / `node.dispose()` | 停止／釋放 | 手動模式配對；run 模式由訊號自動走停止鏈（dispose 仍需明確呼叫） |

**環境警語**：
- ⚠ **live 與 backtest 共用同一顆 `NautilusKernel`**（crates/system）——被替換的只有 clock、clients、驅動迴圈三件。「只在 live 壞」的問題先比對這三個替換點，kernel 本體邏輯兩邊同源。
- ⚠ `Environment::Backtest` 在建構當下即 bail（crates/live/src/node/config.rs:65 `validate_live_environment`）——不會進到 run。
- ⚠ Rust live runtime **未支援**的 config 欄位：`streaming`、`emulator`、`loop_debug`、非預設 `qsize` 等——`build()` 直接報錯而非靜默忽略（crates/live/src/node/config.rs:843 `validate_runtime_support`）。
- ⚠ `event_store` 設了但沒 `with_event_store(...)` 注入 factory → bail（crates/live/src/node/builder.rs:565）；`LiveNode::build` config 直建路徑**根本不能**裝 event store（crates/live/src/node/mod.rs:237）。
- ⚠ external msgbus `factory` 與注入式 `egress`/`ingress` 互斥（crates/live/src/node/builder.rs:572）；`controller` 需 python feature（crates/live/src/node/builder.rs:594）；`plugins` 目前一律 bail——host-side 支援未落地（crates/live/src/node/mod.rs:293）。
- ⚠ `run()` 不可重入——第二次呼叫因 runner 已消費直接 bail（crates/live/src/node/mod.rs:917）。

## 2. 主 call stack

### 場景 1：Python 消費端起一顆 live node（PyO3 shell 鏈）

```
main examples/live/betfair/data_tester.py:41  # Python 消費端範例：argparse→builder→add client→run
├── py_builder crates/live/src/python/node.rs:114  # LiveNode.builder(name, trader_id, env)→LiveNodeBuilderPy（比 Rust 簽名多 name 首參）
│   └── py_add_data_client crates/live/src/python/node.rs:1442  # registry 把 Py factory/config 解成 Box<dyn> trait 物件
├── py_build crates/live/src/python/node.rs:1583  # LiveNodeBuilderPy.build 消費 builder→LiveNode
└── py_run crates/live/src/python/node.rs:226  # node.run()：改裝 Python SIGINT handler→handle.stop()
    └── run_live_node_detached crates/live/src/python/node.rs:1034  # py.detach（放掉 GIL）＋get_runtime().block_on(LiveNode::run)
```

### 場景 2：builder 建構鏈（config→factory→clients 接線→OMS 型別）

```
LiveNodeBuilder::build crates/live/src/node/builder.rs:556  # 建構總入口：驗證→kernel→clients 接線→組裝
├── validate_runtime_support crates/live/src/node/config.rs:843  # Rust runtime 未支援欄位 fail-loud（多錯誗收集後一次回報）
├── AsyncRunner::new crates/live/src/runner.rs:226  # 建 7 條 unbounded channel（senders 尚未綁 TLS）
│   └── bind_senders crates/live/src/runner.rs:265  # 綁 thread-local senders——後續 client 建構依賴此 TLS
├── NautilusKernel::new_with_dependencies crates/system/src/kernel.rs:239  # 建 kernel：logging→clock→cache→msgbus→四引擎
├── install_external_msgbus_factory crates/live/src/node/builder.rs:733  # msgbus backing factory→external egress/ingress
├── DataClientAdapter::new crates/data/src/client.rs:134  # factory.create 產的 adapter client 包進統一 adapter（builder.rs:615 呼叫）
├── DataEngine::register_client crates/data/src/engine/mod.rs:445  # data client 註冊＋default/venue routing
├── LiveExecutionClient::new crates/live/src/execution/client.rs:71  # 包 adapter exec client；oms_type 在此快取（:75）＝OMS 型別決定點
├── ExecutionEngine::register_client crates/execution/src/engine/mod.rs:367  # exec client 註冊＋default/venue routing
├── ExecutionManager::new crates/live/src/execution/manager.rs:451  # 對帳 manager（builder 並注入每 client 的 position tolerance）
└── LiveNode::new_from_builder crates/live/src/node/mod.rs:186  # 組裝 LiveNode（kernel＋runner＋handle＋exec 面）
```

### 場景 3：LiveNode::run 啟動序列（到 Running 為止）

```
LiveNode::run crates/live/src/node/mod.rs:912  # 自持事件迴圈入口；二呼 bail（runner 已消費）
├── prepare_cache crates/live/src/node/mod.rs:1778  # cache backing 安裝＋flush_on_start/load_cache 分岔
│   └── install_cache_database crates/live/src/node/mod.rs:1812  # factory.create 進 async runtime 才開連線；失敗可重啟
├── NautilusKernel::start_async crates/system/src/kernel.rs:740  # →start()：event-store replay 分岔→start_engines→trader.initialize
│   └── NautilusKernel::start crates/system/src/kernel.rs:651  # replay 檢查（需 load_state=true）＋engines 啟動＋trader 初始化
│       └── start_engines crates/system/src/kernel.rs:984  # 四引擎 start（data/exec clients 由 engines 負責啟動）
├── finish_startup_replay crates/live/src/node/mod.rs:1978  # replay 路徑：跳過連線與對帳直接 CAS 進 Running
├── connect_data_phase crates/live/src/node/mod.rs:1937  # dst timeout 包 data clients 連線（instrument 事件入 channel）
│   └── connect_data_clients crates/system/src/kernel.rs:1003  # data_engine.connect()
├── AsyncRunner::flush_pending_data crates/live/src/runner.rs:310  # instruments 沉澱進 cache；events 先於 commands（訂閱早到會被拒）
├── connect_exec_phase crates/live/src/node/mod.rs:1960  # exec clients 連線＋engine 就緒等待（instruments 已在 cache）
│   ├── connect_exec_clients crates/live/src/node/mod.rs:1949  # dst timeout 包 kernel 連線
│   │   └── NautilusKernel::connect_exec_clients crates/system/src/kernel.rs:1013  # exec_engine.connect()
│   └── await_engines_connected crates/live/src/node/mod.rs:645  # 100ms 輪詢；stop/shutdown 訊號分岔
│       └── check_engines_connected crates/system/src/kernel.rs:1044  # data＋exec 兩引擎全連線判定
├── perform_startup_reconciliation crates/live/src/node/mod.rs:764  # 每客戶端 mass status 對帳；逾時 bail；portfolio 三段初始化
│   └── reconcile_execution_mass_status crates/live/src/execution/manager.rs:513  # external orders 三態處理主體（claim/EXTERNAL+VENUE/RECONCILIATION）
├── NautilusKernel::start_trader crates/system/src/kernel.rs:752  # load_state→order emulator→trader start（部分啟動即回滾＋錯誤彙總）
└── finish_startup_trader crates/live/src/node/mod.rs:1999  # 收尾：CAS 進 Running，StopRequested 即 abort
    └── try_set_running crates/live/src/node/state.rs:114  # Starting→Running CAS；STOP_REQUESTED 位元分岔
```

### 場景 4：queue 消費與事件分派（poll 手動路徑；run 迴圈等價）

```
LiveNode::poll crates/live/src/node/mod.rs:475  # run 外另一種驅動：start() 後 host loop 分批消費
└── AsyncRunner::poll_pending crates/live/src/runner.rs:521  # 七通道 snapshot 長度逐通道清空（批內公平）
    └── process_runner_event crates/live/src/node/mod.rs:583  # PendingRunnerEvent 七型分派中樞（poll/grace 共用）
        ├── AsyncRunner::handle_time_event crates/live/src/runner.rs:415  # timer callback 觸發
        ├── AsyncRunner::handle_data_command crates/live/src/runner.rs:421  # 訂閱等命令→data engine
        ├── AsyncRunner::handle_data_event crates/live/src/runner.rs:427  # 市場事件→data engine→msgbus
        ├── process_exec_event crates/live/src/node/mod.rs:1885  # exec 事件：recent-fill dedup gate＋closed order 追蹤清理
        └── process_exec_command crates/live/src/node/mod.rs:1906  # trading command 遞迴 dispatch（execute 端點先觀察）
```

（run 迴圈（crates/live/src/node/mod.rs:1371 起）是同一分派邏輯的 inline 版：`tokio::select!` biased——SIGINT/SIGTERM/stop_check_timer 三訊號臂優先於資料通道，另有 maintenance timer（六維護任務共享，100ms cadence 為間隔下限）與 report task 臂；ShuttingDown 狀態下事件照常消費並計入 residual。）

### 場景 5：run 模式停止路徑（訊號→grace→finalize）

```
initiate_shutdown crates/live/src/node/mod.rs:2188  # 三觸發收斂點（SIGINT/SIGTERM/handle.stop）：stop→grace deadline→ShuttingDown
├── NautilusKernel::stop_trader crates/system/src/kernel.rs:797  # trader.stop()——策略停止觸發撤單等殘留事件
├── finalize_stop crates/live/src/node/mod.rs:2201  # 收尾主體；三段錯誤「彙總不短路」最後一次 bail
│   ├── NautilusKernel::disconnect_clients crates/system/src/kernel.rs:1024  # data/exec 兩引擎 futures::join 斷線
│   ├── await_engines_disconnected crates/live/src/node/mod.rs:687  # 100ms 輪詢全斷線（逾時僅記錄不中斷後續）
│   └── NautilusKernel::finalize_stop crates/system/src/kernel.rs:844  # save state→stop engines→cancel timers→seal event store
├── drain_channels crates/live/src/node/mod.rs:2243  # 七通道 try_recv 清空（finalize 期間新到的事件）
└── LiveNode::dispose crates/live/src/node/mod.rs:536  # 使用者後續明確呼叫（非 run 內部）：close ingress→kernel.dispose→Stopped
    └── NautilusKernel::dispose crates/system/src/kernel.rs:925  # 殘留 trader 停止→save→trader.dispose→stop engines
```

### 場景 6：手動 stop（Python stop() 同路徑）

```
py_stop crates/live/src/python/node.rs:273  # Python stop()：未 running 直接報錯
└── stop_live_node_detached crates/live/src/python/node.rs:1050  # SendPtr 跨 detach 邊界後 block_on
    └── LiveNode::stop crates/live/src/node/mod.rs:497  # 手動停止：grace 消費→finalize（幀同場景 5）→drain；錯誤彙總
        ├── process_runner_for crates/live/src/node/mod.rs:542  # grace 期（delay_post_stop）biased select 消費殘留事件
        └── drain_runner_pending crates/live/src/node/mod.rs:573  # finalize 後剩餘 queue 再清一輪
```

## 3. 分層敘事

- **Python shell 層**：`nautilus_trader.live` 只 re-export PyO3 類（python/nautilus_trader/live/__init__.py:18 `from nautilus_trader._libnautilus.live import *`）。Python `builder`/`build`/`start`/`poll`/`run`/`stop`/`dispose` 各對應一個 `py_*` wrapper（crates/live/src/python/node.rs）。factory/config 的 Py 物件經 global registry 解成 `Box<dyn DataClientFactory>` 等 trait 物件（py_add_data_client :1442、py_add_exec_client :1493）——**註冊動作在 builder 階段就發生**，不是 run 時。`py_run` 先把 Python SIGINT handler 換成 `handle.stop()` 再 detach GIL 進 Rust 迴圈（:226-261）；`py_dispose` 會先自動 stop 再 dispose（:283）。
- **builder 層（OMS 型別）**：`LiveNodeBuilder::build` 先驗證、建 runner（senders 綁 TLS）、建 kernel，然後兩個 client 迴圈：data 側 `factory.create`（builder.rs:615）→ `DataClientAdapter::new` → `DataEngine::register_client`；exec 側 `factory.create`（builder.rs:664）→ `LiveExecutionClient::new` → `ExecutionEngine::register_client`。**OMS 型別的決定點在 adapter client 本身**（`ExecutionClient::oms_type` trait 方法，crates/common/src/clients/execution.rs:60）——即 factory 建出什麼 client 就帶什麼 OMS；`LiveExecutionClient::new` 在包裝時快取（crates/live/src/execution/client.rs:75），之後對帳與 routing 用快取值。factory trait 本體（`DataClientFactory`/`ExecutionClientFactory`/`SimulatedExecutionClientFactory`）都在 crates/common/src/factories/client.rs:47/:75/:102。
- **啟動層（兩階段連線）**：`run()` 的啟動是六階段序列——cache 準備→kernel start→**data clients 連線**→flush instruments 入 cache→**exec clients 連線**→對帳→trader start→進 Running。data 先連是刻意設計：exec client 連線時要從 cache 讀 instruments（`load_instruments_from_cache`），instrument 未沉澱就連 exec 會失敗（模組文檔 mod.rs:30-44；`flush_pending_data` 的 events-先-commands 順序註解 runner.rs:316-321）。event-store replay 是啟動的分岔短路：跳過連線與對帳直接進 Running（mod.rs:944-959；replay 需 `load_state=true`，kernel.rs:664）。
- **迴圈層**：主迴圈是單執行緒 `tokio::select!`（biased）——訊號臂永遠先檢查；七條 channel（time/system evt/cmd、exec evt/cmd、data evt/cmd）＋外部 msgbus ingress＋report task 未來＋維護 timer。六個維護任務（inflight/open/position 對帳、purge orders/positions/account events、own-books audit、fills prune）共享一個 100ms 的 `maintenance_timer`，各任務自記 `next_fire`，dispatch 只到期才跑（mod.rs:57-78 模組文檔；100ms 是維護間隔的下限）。`LiveNodeHandle` 的 metrics（`metrics_snapshot()`）可從別執行緒觀察 dispatch 統計。
- **停止層（狀態機）**：`NodeState` 五態 Idle→Starting→Running→ShuttingDown→Stopped（state.rs:29），加一個獨立 `STOP_REQUESTED` 位元（state.rs:23）——`handle.stop()`（state.rs:162）只設位元不動狀態，由迴圈的 100ms stop_check_timer 臂或 `try_set_running` 的 CAS 分岔消費。三個觸發（SIGINT、SIGTERM、handle stop）都收斂到 `initiate_shutdown`：stop trader→設 grace deadline→ShuttingDown；**grace 期間迴圈照常消費**（撤單殘留事件在此被處理並計入 residual），deadline 到期 break（mod.rs:1403-1410），之後 finalize_stop→drain_channels。
- **錯誤路徑（啟動回滾）**：啟動每一階段失敗都有對應 abort——`abort_startup`（mod.rs:2030，乾淨停止）、`abort_startup_with_error`（:2036，包住原錯誤）、`abort_after_trader_start_failure`（:2162，trader 啟動失敗的回滾＋三段錯誤彙總）、`abort_started_trader`（:2049，Running 前一刻收到 stop）。`NautilusKernel::start_trader` 內部也有部分啟動回滾（kernel.rs:772-786）。
- **IO 副作用**：cache DB 連線**延到啟動才開**（install_cache_database 註解 mod.rs:1808-1811——builder 是同步的，連線要在 async runtime 內）；`flush_on_start` 會先清空 backing（mod.rs:1792）；`load_cache=true` 從持久層載入（mod.rs:1796-1803）；event store 在 finalize_stop 才 seal（kernel.rs:858）。log 由 kernel 建構時初始化（kernel.rs:253）——「完全沒有 log 輸出」代表死在 kernel 建構之前。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| Python factory/config 物件→trait 物件 | registry 解 Py<PyAny>→`Box<dyn DataClientFactory>`/`Box<dyn ClientConfig>` | crates/live/src/python/node.rs:1442、:1493 |
| adapter client→live 包裝 | `Box<dyn ExecutionClient>`→`LiveExecutionClient`；client_id/account_id/venue/oms_type 一次快取 | crates/live/src/execution/client.rs:71 |
| data client→engine 介面 | adapter client→`DataClientAdapter`（統一 handles_* 旗標面） | crates/data/src/client.rs:134 |
| channel 訊息→分派 | 七通道訊息→`PendingRunnerEvent` enum 七型 | crates/live/src/runner.rs:521、:579 |
| Python 訊號→Rust 狀態 | SIGINT→PyCFunction→`handle.stop()` 設 AtomicU8 位元 | crates/live/src/python/node.rs:241-253、crates/live/src/node/state.rs:162 |
| config→kernel | `LiveNodeConfig`（impl `NautilusKernelConfig` trait）→引擎 configs | crates/system/src/kernel.rs:239 |

## 5. 不變量與陷阱

- 🟡 **`NautilusKernel::start` 的錯誤是 log-and-return（非 Result）**（kernel.rs:651-710）：`trader.initialize()` 失敗只 `log::error!` 後 return（kernel.rs:701-703）——呼叫端 `run()` 收不到 Err，節點會帶著未初始化 trader 繼續連線；防線要等到 `start_trader` 階段才可能炸（經 abort 回滾）。排查「啟動貌似成功但 trader 沒動」先看這三行 log。event-store 三處失敗（replay 需 load_state / restore 失敗 / open 失敗，kernel.rs:664-680）同為靜默 return，但 run() 事後以 `is_event_store_replay_configured` 檢查補抓（mod.rs:955-959）——兩種失敗的曝險程度不同。
- 🟡 **`start()` 手動模式不服務 external msgbus ingress**——只發 warn 不報錯（mod.rs:345-349）：ingress 訊息在 start+poll 模式下**不會被消費**，要 run() 才接。配了外部 msgbus 又用 start+poll 的人會以為「對面沒送」。
- 🟡 **「stop→reset→dispose」的 reset 是 backtest 專用**：`NautilusKernel::reset`（kernel.rs:903）的呼叫者全在 crates/backtest/src/engine.rs（rg 實證）——LiveNode 生命週期**沒有 reset 步驟**，收尾是 stop→dispose，且 `run()` 不可重入（mod.rs:917）。把 backtest 的「reset 再跑一次」習慣帶到 live 會落空。
- 🟡 **plugins/controller 的支援是宣告性的**：`plugins` 非空一律 bail（mod.rs:293-301，host-side 支援未落地）；`controller` 在非 python feature build 下 bail（builder.rs:594-600）。config 通過驗證≠功能存在。
- 🟢 **兩階段連線＋順序保證**：data→flush→exec 的順序有 debug_assert 釘住（mod.rs:1042-1045）；`flush_pending_data` 刻意 events 先於 commands——訂閱命令早於 instrument 到達會被 data engine 拒（runner.rs:316-321 註解）。
- 🟢 **停止收尾錯誤「彙總不短路」**：finalize_stop 把 disconnect/readiness/kernel 三段錯誤收集後一次 bail（mod.rs:2223-2240）——一段失敗不掩蓋其餘段的錯誤資訊；grace 期殘留事件計數獨立記錄。
- 🟢 **無鎖狀態機**：`LiveNodeHandle` 用單一 AtomicU8 編碼狀態＋STOP_REQUESTED 位元（state.rs:23-24、:114-127）——跨執行緒 stop 訊號零鎖、CAS 分岔明確（Entered/StopRequested/Invalid）。
- 🟢 **cache DB 失敗可重啟**：`install_cache_database` 成功後才清 factory（mod.rs:1819-1826）——啟動失敗重跑不會靜默失去 backing。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| Python shell | `py_builder`／`py_build`（node） | crates/live/src/python/node.rs:114／:103 |
| Python shell | `py_run`／`run_live_node_detached` | crates/live/src/python/node.rs:226／:1034 |
| Python shell | `py_start`／`py_poll`／`py_stop`／`py_dispose` | crates/live/src/python/node.rs:181／:200／:273／:283 |
| Python shell | `py_add_data_client`／`py_add_exec_client`／`py_add_simulated_exec_client`／`py_build`（builder） | crates/live/src/python/node.rs:1442／:1493／:1541／:1583 |
| builder | `LiveNodeBuilder::new`／`build`／`install_external_msgbus_factory` | crates/live/src/node/builder.rs:142／:556／:733 |
| builder | `add_data_client_with_routing`／`add_exec_client_with_routing`／`add_simulated_exec_client` | crates/live/src/node/builder.rs:457／:498／:526 |
| node 生命週期 | `LiveNode::builder`／`build`／`new_from_builder` | crates/live/src/node/mod.rs:215／:231／:186 |
| node 生命週期 | `LiveNode::run`／`start`／`poll`／`stop`／`dispose` | crates/live/src/node/mod.rs:912／:340／:475／:497／:536 |
| 啟動序列 | `prepare_cache`／`install_cache_database`／`connect_data_phase`／`connect_exec_phase` | crates/live/src/node/mod.rs:1778／:1812／:1937／:1960 |
| 啟動序列 | `await_engines_connected`／`perform_startup_reconciliation`／`finish_startup_trader`／`finish_startup_replay` | crates/live/src/node/mod.rs:645／:764／:1999／:1978 |
| 啟動回滾 | `abort_startup`／`abort_startup_with_error`／`abort_started_trader`／`abort_after_trader_start_failure` | crates/live/src/node/mod.rs:2030／:2036／:2049／:2162 |
| 停止 | `initiate_shutdown`／`finalize_stop`／`process_runner_for`／`drain_channels` | crates/live/src/node/mod.rs:2188／:2201／:542／:2243 |
| 狀態機 | `NodeState`／`LiveNodeHandle::stop`／`try_set_running`／`should_stop` | crates/live/src/node/state.rs:29／:162／:114／:145 |
| runner | `AsyncRunner::new`／`bind_senders`／`flush_pending_data`／`poll_pending`／`recv` | crates/live/src/runner.rs:226／:265／:310／:521／:579 |
| kernel | `new_with_dependencies`／`start`／`start_async`／`start_trader` | crates/system/src/kernel.rs:239／:651／:740／:752 |
| kernel | `stop_trader`／`stop_trader_after_start_failure`／`finalize_stop`／`reset`／`dispose` | crates/system/src/kernel.rs:797／:816／:844／:903／:925 |
| kernel | `connect_data_clients`／`connect_exec_clients`／`disconnect_clients`／`check_engines_connected` | crates/system/src/kernel.rs:1003／:1013／:1024／:1044 |
| clients/factory | `ExecutionClient::oms_type`（trait）／`LiveExecutionClient::new`（快取點） | crates/common/src/clients/execution.rs:60／crates/live/src/execution/client.rs:71 |
| factory traits | `DataClientFactory`／`ExecutionClientFactory`／`SimulatedExecutionClientFactory` | crates/common/src/factories/client.rs:47／:75／:102 |
| 對帳 | `ExecutionManager::new`／`reconcile_execution_mass_status` | crates/live/src/execution/manager.rs:451／:513 |
| config | `validate_live_environment`／`LiveNodeConfig::validate_runtime_support` | crates/live/src/node/config.rs:65／:843 |
| engines | `DataEngine::register_client`／`ExecutionEngine::register_client`／`DataClientAdapter::new` | crates/data/src/engine/mod.rs:445／crates/execution/src/engine/mod.rs:367／crates/data/src/client.rs:134 |
