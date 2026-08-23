# adapter tester 聯試入口（ops-6）

> **讀者**：adapter 即時聯試失敗——`data_tester.py`／`exec_tester.py` 跑不起來、連不上、沒資料、沒下單——需要統一入口排查的人。
> **定位**：callstack-plan ops-6——examples/live/\<adapter\>/ 統一命名 tester 的消費面入口（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[livenode-startup.md](livenode-startup.md)（ops-2 builder／run 深鏈）、[network-clients.md](network-clients.md)（adapter client HTTP/WS 內部）、[docs/developer_guide/spec_data_testing.md](../../../docs/developer_guide/spec_data_testing.md)（DataTester 官方 spec）、[examples/AGENTS.md](../../../examples/AGENTS.md)（統一命名）、.tours `adapter-integration.tour`／`reconciliation.tour`。

## 1. 入口總表（examples/live/ 19 個 adapter 機械掃描）

統一命名 `data_tester.py`＝訂閱驗證（掛 DataTester actor）、`exec_tester.py`＝下單驗證（掛 ExecTester strategy）。兩者皆 `uv run python examples/live/<adapter>/<tester>.py` 直跑。代表深挖＝binance；差異欄＝相對 binance 基準參數面（基準：data `--trader-id/--instrument/--book-interval-ms/--run`；exec 加 `--account-id/--quantity/--tob-offset-ticks/--live-orders/--limit-sells`）。

| adapter | data | exec | 參數面差異（實讀各檔 parse_args） |
|---|---|---|---|
| binance | ✓ | ✓ | 基準 |
| architect_ax | ✓ | ✓ | 無 `--book-interval-ms`（data） |
| betfair | ✓ | ✓ | `--account-currency/--market-id/--stream-conflate-ms`；exec 無 `--tob-offset-ticks` |
| bitmex | ✓ | ✓ | 無 `--book-interval-ms`（data） |
| bybit | ✓ | ✓ | 無 `--book-interval-ms`（data） |
| coinbase | ✓ | ✓ | `--coinbase-environment/--account-type/--retail-portfolio-id` |
| deribit | ✓ | ✓ | 無 `--book-interval-ms`（data） |
| derive | ✓ | ✓ | `--derive-environment/--currency/--max-fee-per-contract` |
| dydx | ✓ | ✓ | 同基準 |
| hyperliquid | ✓ | ✓ | 無 `--book-interval-ms`（data） |
| interactive_brokers | ✓ | ✓ | `--host/--port/--client-id`（TWS/Gateway 連線）；exec 加 `--ib-account-id` |
| kraken | ✓ | ✓ | 無 `--book-interval-ms`（data） |
| lighter | ✓ | ✓ | `--lighter-environment`；exec 無 `--tob-offset-ticks/--limit-sells` |
| okx | ✓ | ✓ | `--okx-environment`(live/demo，預設 demo)/`--load-spreads/--subscribe-mark-prices/--subscribe-index-prices` |
| polymarket | ✓ | ✓ | `--event-slug`；exec 憑證走 CLI `--api-key/--passphrase/--funder` |
| blockchain | ✓ | — | `--http-rpc-url/--wss-rpc-url`（無 --instrument） |
| databento | ✓ | — | `--api-key/--publishers-filepath`（API key CLI 直傳） |
| tardis | ✓ | — | `--tardis-ws-url`（回放 ws） |
| sandbox | — | ✓ | `--venue/--currency/--starting-balance`；掛 **SimulatedExecClient**（`add_simulated_exec_client`，examples/live/sandbox/exec_tester.py:63）——不連真 venue |

**環境警語**：
- ⚠ 需先 `make build`（maturin develop，Makefile:310）或 pip 安裝——否則任何 `from nautilus_trader...` 在 `_libnautilus` import 層就失敗。
- ⚠ **`--run` 缺省只建 node 不連線**——印 `Built ... tester node. Pass --run to connect.` 即正常（examples/live/binance/data_tester.py:76）。
- ⚠ **exec_tester 沒 `--live-orders` 就不會下單**（見 §6 dry_run 陷阱）；credential 缺省走 env（binance＝`BINANCE_API_KEY`/`BINANCE_API_SECRET`，見場景 1 credential 幀）。
- ⚠ **adapter 前綴舊腳本是 v1 API**（如 `binance_spot_exec_tester.py` 共 23 檔）——import `nautilus_trader.live.node.TradingNode`／`nautilus_trader.test_kit.*`（v2 已無此二模組）當場 ModuleNotFoundError；排查時认明**無前綴**的 `data_tester.py`／`exec_tester.py` 才是 v2 入口。

## 2. 主 call stack

### 場景 1：tester 啟動鏈（main→argparse→builder→build→掛 tester actor）

```
main examples/live/binance/data_tester.py:43  # v2 tester 標準形：argparse→builder→build→掛 DataTester
├── parse_args() examples/live/binance/data_tester.py:79  # --trader-id/--instrument/--book-interval-ms/--run
├── py_builder() crates/live/src/python/node.rs:114  # 跨縫點①：Python LiveNode.builder()→LiveNodeBuilderPy
├── py_add_data_client() crates/live/src/python/node.rs:1442  # 跨縫點②：factory/config 經 pyo3 registry 裝箱；client 名預設 factory.name
├── py_build() crates/live/src/python/node.rs:1583  # 消費 builder→LiveNode；重複 build 報 "Builder already consumed"
│   └── LiveNodeBuilder::build() crates/live/src/node/builder.rs:556  # 建構總入口（深鏈見 ops-2 場景 2）：kernel＋factory create＋engine 註冊
│       ├── NautilusKernel::new_with_dependencies() crates/system/src/kernel.rs:239  # kernel 組裝（msgbus/cache/四引擎）
│       ├── DataClientFactory::create() crates/adapters/binance/src/factories.rs:69  # adapter 邊界：config downcast＋validate→Spot/Futures 分流
│       │   └── BinanceSpotDataClient::new() crates/adapters/binance/src/spot/data.rs:242  # venue data client 真身（HTTP/WS 內部見 network-clients 鏈）
│       │       └── resolve_credentials() crates/adapters/binance/src/common/credential.rs:51  # config→env→deprecated 三級；缺失報環境變數名
│       ├── ExecutionClientFactory::create() crates/adapters/binance/src/factories.rs:144  # exec_tester 走此枝（credential 同鏈：spot/execution.rs:154）
│       └── LiveExecutionClient::new() crates/live/src/execution/client.rs:71  # 包 adapter client；client_id/account_id/oms_type 在此快取
└── py_add_builtin_actor() crates/live/src/python/node.rs:979  # 跨縫點③："DataTester" 字串→register 查表（cfg feature examples）
    └── register_data_tester() crates/live/src/python/node.rs:1143  # config extract→node.add_actor(DataTester::new)
```

（exec_tester 同構，差異：多 `py_with_reconciliation`（crates/live/src/python/node.rs:1278）、`py_with_risk_engine_config`（:1401，tester 設 bypass=True）、`py_add_exec_client`（:1493）、掛 actor 改 `py_add_builtin_strategy`（:993）→`register_exec_tester`（:1115）。）

### 場景 2：node.run() 連線與對帳啟動（--run 之後）

```
py_run() crates/live/src/python/node.rs:226  # node.run()：改裝 Python SIGINT handler→handle.stop()；detach GIL 進 Rust runtime
└── LiveNode::run() crates/live/src/node/mod.rs:912  # 啟動編排（深鏈見 ops-2 場景 3）；重入／runner 已消費皆 bail
    ├── prepare_cache() crates/live/src/node/mod.rs:1778  # cache backing 安裝＋load/flush 分岔
    ├── NautilusKernel::start_async() crates/system/src/kernel.rs:740  # 四引擎 start
    ├── connect_data_phase() crates/live/src/node/mod.rs:1937  # 階段一：data clients 連線——逾時訊息 "Data client connection timed out"
    ├── connect_exec_phase() crates/live/src/node/mod.rs:1960  # 階段二：exec clients 連線（instruments 已沉澱進 cache）
    ├── perform_startup_reconciliation() crates/live/src/node/mod.rs:764  # 啟動對帳；reconciliation=False→跳過僅 initialize_wallet_orders
    │   ├── ExecutionEngine::generate_mass_status() crates/execution/src/engine/mod.rs:459  # 向 client 要求全量狀態（lookback mins＋逾時保護）
    │   └── reconcile_execution_mass_status() crates/live/src/execution/manager.rs:513  # 差異→事件＋external orders 註冊（三態）
    ├── NautilusKernel::start_trader() crates/system/src/kernel.rs:752  # trader start——tester 的 on_start 在此之後才觸發
    └── finish_startup_trader() crates/live/src/node/mod.rs:1999  # CAS 進 Running，進入主事件迴圈
```

### 場景 3：data_tester 訂閱驗證鏈（subscribe→收到資料→列印）

```
DataTester::on_start() crates/testkit/src/testers/data/actor.rs:62  # start_trader 後觸發：逐 instrument 依 config 旗標訂閱/請求
├── subscribe_book_at_interval() crates/common/src/actor/data_actor.rs:4228  # binance data_tester 主訂閱（book_interval_ms 週期書本）
├── subscribe_trades() crates/common/src/actor/data_actor.rs:4260  # databento 型腳本用（subscribe_trades=True）
├── request_instruments() crates/common/src/actor/data_actor.rs:5040  # request_instruments 旗標：venue 商品定義全量拉取
├── DataTester::on_book() crates/testkit/src/testers/data/actor.rs:381  # 驗證點：收到書本→log_data 才 pprint（data engine 分派，非 on_start 呼叫）
├── DataTester::on_quote() crates/testkit/src/testers/data/actor.rs:417  # 驗證點：報價列印——沒輸出先查腳本 kwargs（config 預設全 false）
└── DataTester::on_historical_trades() crates/testkit/src/testers/data/actor.rs:480  # request_* 回應：印前 5 筆＋總數
```

### 場景 4：exec_tester 下單驗證鏈（instrument 初始化→下單→送達 risk 前線）

```
ExecTester::on_start() crates/testkit/src/testers/exec/strategy.rs:88  # cache 查 instrument：有→直接初始化；無→訂閱等定義
├── ExecTester::on_instrument() crates/testkit/src/testers/exec/strategy.rs:118  # 收到商品定義→初始化（adapter 資料→策略狀態的接點）
│   └── initialize_with_instrument() crates/testkit/src/testers/exec/strategy.rs:293  # 訂行情＋open_position 排程（首報價未到先 pending）
│       └── open_position() crates/testkit/src/testers/exec/strategy.rs:1483  # market 單建立＋送出（--live-orders 才設量）
│           └── submit_order_apply_params() crates/testkit/src/testers/exec/strategy.rs:461  # 統一送單入口（掛 order_params）
├── ExecTester::on_quote() crates/testkit/src/testers/exec/strategy.rs:181  # 首報價→補送 pending 倉單；每報價→維護限價單
│   ├── submit_pending_open_position() crates/testkit/src/testers/exec/strategy.rs:383  # open_position_on_first_quote 補送
│   └── maintain_orders() crates/testkit/src/testers/exec/strategy.rs:471  # dry_run 直接 return——--run 沒 --live-orders 不會下單
│       └── submit_limit_order() crates/testkit/src/testers/exec/strategy.rs:1059  # post-only 限價單；tob_offset_ticks 定價
└── Strategy::submit_order() crates/trading/src/strategy/mod.rs:143  # 終點：cache.add_order→SubmitOrder cmd→risk engine（tester 已 bypass）
```

## 3. 分層敘事

- **Python 殼層（examples/live/\<adapter\>/）**：tester 腳本是薄編排——argparse 參數填兩個 config（adapter client config＋tester config），三個跨縫點把控制權交 Rust：①`LiveNode.builder()`（py_builder）②`add_data_client`／`add_exec_client`（factory 經 `get_global_pyo3_registry` 裝箱成 `Box<dyn trait>`——py_add_data_client 內 extract_factory／extract_config）③`add_builtin_actor`（**type name 字串查表**）。`nautilus_trader.live`／`nautilus_trader.testkit` 本身只有 20 行 `import *` 殼（python/nautilus_trader/live/__init__.py:17）。
- **factory 層（crates/adapters/\<venue\>/）**：每個 adapter 的 `DataClientFactory::create`／`ExecutionClientFactory::create` 是自己的小分派器：config downcast（型別不合當場 anyhow 錯）→ `validate()` → product/environment 分流建 client。**tester 跑不起來的錯誤多數在這層噴**（憑證缺、product type 不支援）。
- **builder 層（crates/live）**：`LiveNodeBuilder::build` 先建 kernel 再逐 factory `create` 並註冊進 engines（builder.rs:611-693 兩個迴圈）；data client 包 `DataClientAdapter`、exec client 包 `LiveExecutionClient`。深鏈（validate_runtime_support／OMS 型別／DataClientAdapter）在 ops-2 場景 2，不重複。
- **連線對帳層**：`run()` 兩階段連線是**data 先、exec 後**的順序依賴（mod.rs:994-1045 註解明言 instruments 須先沉澱進 cache）——data 連線失敗時 exec 根本不會嘗試，症狀表現為 exec client「無反應」而非 exec 錯誤。對帳：exec_tester 的 `with_reconciliation(args.run)` 決定 `perform_startup_reconciliation` 走 mass status 全鏈或跳過；`external_order_claims=[instrument_id]`（exec_tester.py:94）決定對帳發現的 external orders 歸 ExecTester 認領（三態處理見 .tours reconciliation.tour）。
- **tester actor 層（crates/testkit）**：DataTester 是純 DataActor——on_start 依旗標發訂閱、handler 依 `log_data` 列印，**預設所有 subscribe_* 旗標 false、log_data true**（config.rs:199-228），訂什麼全由腳本 kwargs 決定。ExecTester 是完整 Strategy 狀態機（pending 倉單／限價維護／cancel-replace），下單終點 `Strategy::submit_order` 照常走 SubmitOrder command 鏈——只是 tester 把 risk engine bypass 了。
- **跨縫點標明**：Python 幀只有場景 1 的 `main`／`parse_args`；`LiveNode`／config／tester actor 全是 PyO3 真身在 crates/（`.pyi` 僅合約層，不入錨）。SIGINT 由 py_run 改裝 Python signal handler（python/node.rs:235-253）——Ctrl+C 走 handle.stop() 的 graceful 鏈，不是硬中斷。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| CLI 字串→InstrumentId | `InstrumentId.from_str`（venue 後綴必須） | examples/live/binance/data_tester.py:45 |
| CLI 字串→Quantity | `Quantity.from_str`（下單量，精確十進位） | examples/live/binance/exec_tester.py:59 |
| Python kwargs→DataTesterConfig | PyO3 `extract::<DataTesterConfig>()`（欄位缺漏在此報） | crates/live/src/python/node.rs:1144 |
| Py factory/config→Box<dyn trait> | registry `extract_factory`／`extract_config` | crates/live/src/python/node.rs:1455 |
| factory.name→client 名→ClientId | 未傳 name 時取 factory.name（BINANCE）→`ClientId::from` | crates/live/src/python/node.rs:1463＋crates/adapters/binance/src/factories.rs:86 |
| config downcast | `as_any().downcast_ref` 失敗→anyhow 附期望/實際型別 | crates/adapters/binance/src/factories.rs:76 |
| 憑證三級解析 | config 值→環境變數（env 按環境分流）→deprecated `*_ED25519_*` 遷移錯誤 | crates/adapters/binance/src/common/credential.rs:97 |

## 5. 不變量與陷阱

- 🟡 **exec_tester 永遠 bypass risk engine**（examples/live/binance/exec_tester.py:64 `LiveRiskEngineConfig(bypass=True)`）——tester 驗證的是 venue 連通與 order flow，不是風控；照抄成生產模板會失去 pre-trade 防線。
- 🟡 **`--run` 沒 `--live-orders`＝不下單**：`open_position_on_start_qty=None`（exec_tester.py:98）＋`dry_run=not args.live_orders`（:108）→ `maintain_orders` 開頭 return（strategy.rs:472）。症狀是「連上了、有報價、但沒訂單」——這是設計不是 bug；反過來誤以為在測單其實只測了訂閱＋對帳。
- 🟡 **DataTesterConfig 訂閱旗標預設全 false**（config.rs:199-216）——「跑起來但沒資料」先查腳本 kwargs 開了哪些訂閱，config 端沒有任何預設訂閱。
- 🟡 **credential 雙面性**：不帶 `--run` 時 exec_tester 塞 smoke 假 key（exec_tester.py:50-51、81-82）——build 成功**不代表**憑證有效；帶 `--run` 後 api_key=None 才落到 env 解析，缺了在 factory 層報（錯誤訊息含環境變數名，credential.rs:100）。
- 🟡 **legacy 前綴腳本是 v1 遺骸**（23 檔：binance×6、hyperliquid×3、bitmex/bybit/deribit/dydx/kraken/okx×2、databento/tardis×1）——import 即 ModuleNotFoundError（`nautilus_trader.live.node`／`test_kit` 模組已不存在），錯誤訊息易誤導成安裝壞了。
- 🟢 **builtin 名字 fail-loud**：`add_builtin_actor("TypoName", ...)` 立即 TypeError 附 "Unsupported built-in actor type"（python/node.rs:980-982）——名字是字串查表不是繼承，打錯不會靜默。
- 🟢 **`examples` feature 對 Python wheel 恒開**（crates/pyo3/Cargo.toml:117-121 對 nautilus-live 固定帶 examples feature）——`add_builtin_actor` 不會因 build 變體消失（對照 ops-4 nautilus-cli 的 defi feature 靜默縮減陷阱，這裡沒有同款問題）。
- 🟢 **deprecated env 偵測給遷移指示**（credential.rs:90-105）：futures 軟除級（warn＋fallback）、spot 硬錯——不是靜默忽略舊變數。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| tester 入口 | `main`／`parse_args`（data） | examples/live/binance/data_tester.py:43／:79 |
| tester 入口 | `main`／`parse_args`（exec） | examples/live/binance/exec_tester.py:54／:119 |
| PyO3 殼 | `py_builder`／`py_run`／`py_stop` | crates/live/src/python/node.rs:114／:226／:273 |
| PyO3 builder | `py_add_data_client`／`py_add_exec_client`／`py_add_simulated_exec_client`／`py_build` | crates/live/src/python/node.rs:1442／:1493／:1541／:1583 |
| PyO3 builder | `py_with_reconciliation`／`py_with_risk_engine_config` | crates/live/src/python/node.rs:1278／:1401 |
| builtin 掛載 | `py_add_builtin_actor`／`py_add_builtin_strategy`／`builtin_actor_register`／`builtin_strategy_register` | crates/live/src/python/node.rs:979／:993／:1072／:1081 |
| builtin 掛載 | `register_data_tester`／`register_exec_tester` | crates/live/src/python/node.rs:1143／:1115 |
| node 建構 | `LiveNode::builder`／`LiveNodeBuilder::build`／`LiveNode::add_actor`／`LiveNode::add_strategy` | crates/live/src/node/mod.rs:215／crates/live/src/node/builder.rs:556／mod.rs:2484／:2540 |
| node 建構 | `NautilusKernel::new_with_dependencies` | crates/system/src/kernel.rs:239 |
| 啟動序列 | `LiveNode::run`／`prepare_cache`／`connect_data_phase`／`connect_exec_phase` | crates/live/src/node/mod.rs:912／:1778／:1937／:1960 |
| 啟動序列 | `perform_startup_reconciliation`／`finish_startup_trader` | crates/live/src/node/mod.rs:764／:1999 |
| 對帳 | `ExecutionEngine::generate_mass_status`／`reconcile_execution_mass_status` | crates/execution/src/engine/mod.rs:459／crates/live/src/execution/manager.rs:513 |
| adapter factory | `BinanceDataClientFactory::create`／`name`／`BinanceExecutionClientFactory::create` | crates/adapters/binance/src/factories.rs:69／:108／:144 |
| adapter client | `BinanceSpotDataClient::new`／`resolve_credentials`／`LiveExecutionClient::new` | crates/adapters/binance/src/spot/data.rs:242／crates/adapters/binance/src/common/credential.rs:51／crates/live/src/execution/client.rs:71 |
| data tester | `DataTester::on_start`／`on_book`／`on_quote`／`on_historical_trades`／`DataTesterConfig` | crates/testkit/src/testers/data/actor.rs:62／:381／:417／:480／crates/testkit/src/testers/data/config.rs:48 |
| data tester | `subscribe_book_at_interval`／`subscribe_trades`／`subscribe_quotes`／`request_instruments` | crates/common/src/actor/data_actor.rs:4228／:4260／:4085／:5040 |
| exec tester | `ExecTester::on_start`／`on_instrument`／`initialize_with_instrument`／`on_quote` | crates/testkit/src/testers/exec/strategy.rs:88／:118／:293／:181 |
| exec tester | `open_position`／`maintain_orders`／`submit_limit_order`／`submit_order_apply_params`／`ExecTesterConfig` | crates/testkit/src/testers/exec/strategy.rs:1483／:471／:1059／:461／crates/testkit/src/testers/exec/config.rs:47 |
| 下單終點 | `Strategy::submit_order` | crates/trading/src/strategy/mod.rs:143 |
