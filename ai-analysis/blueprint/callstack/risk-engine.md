# RiskEngine 擋單全鏈（mech-1）

> **讀者**：排查「為什麼單被擋／被節流」、或評估「改 risk 誰受影響」的人。
> **定位**：callstack-plan mech-1——下單被擋/被節流的完整判定鏈（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[.tours/README.md Findings #19](../../../.tours/README.md)、[docs/concepts/architecture.md](../../../docs/concepts/architecture.md)（RiskEngine 簡述）、[nautilus-cli.md](nautilus-cli.md)（同格式姊妹篇——ops-4）。

## 1. 入口總表

RiskEngine 是 msgbus endpoint 背後的服務（不是直接函式呼叫）：所有入口最終都匯入
`RiskEngine.queue_execute`（switchboard.rs:207）→ `RiskEngine.execute`（engine/mod.rs:406）。

| 入口 | 形態 | 觸發 |
|---|---|---|
| `Strategy::submit_order`／`submit_order_list`（send_risk_command :2233） | 策略下單 | submit 命令進 risk 檢查 |
| `Strategy::modify_order`／`modify_orders`（:469／:619） | 策略改單 | modify 命令進 risk＋節流 |
| ExecAlgorithm spawn（algorithm/mod.rs:732→:790；twap.rs:1067 等） | 演算法子單 | exec algorithm 拆出的子單**照走 risk** |
| `OrderManagerAction::SubmitToRisk`（emulator.rs:512） | 死路 | 無 production producer（見 §5） |
| `RiskEngine::new`（kernel.rs:292） | 系統裝配 | NautilusKernel 建構時具現化（config：bypass／max_order_submit／max_order_modify／max_notional_per_order，engine/config.rs:49-57） |

**環境警語**：
- ⚠ **emulated orders 全程繞過 RiskEngine**：`emulation_trigger ≠ NoTrigger` 的單直送 OrderEmulator（strategy/mod.rs:209-210），釋放時刻也直達 exec（emulator.rs:1412/:1547）——max_notional／balance／TradingState 全不查。排查「沒被擋」先確認不是 emulated 單。
- ⚠ **cancel／query 完全不經 risk**：strategy 端 `cancel_order`/`cancel_orders`/`cancel_all_orders`/`query_order`/`query_account` 全走 `send_exec_command`（:685/:794/:1059/:1280/:1240）直達 ExecEngine。
- ⚠ **bypass=true 跳過一切**：`handle_submit_order`/`handle_modify_order`/`handle_batch_modify_orders` 開頭早退（:581/:742/:755）直送 exec——config 顯式開關，排查先看這格。
- ⚠ **節流是滑動視窗非 token bucket**：超限即 drop＋deny，不排隊（risk 端 throttler 帶 failure_handler；見場景 2）。

## 2. 主 call stack

### 場景 1：submit 命令檢查全鏈（deny／accept 完整判定）

```
py_submit_order crates/trading/src/python/strategy.rs:1852  # pyo3 跨縫入口（Py<PyAny>→OrderAny :1858）
└── submit_order crates/trading/src/strategy/mod.rs:143  # INITIALIZED 檢查 :159；cache add :189；三岔 routing :209-215
    └── send_risk_command crates/trading/src/strategy/mod.rs:2233  # → RiskEngine.queue_execute（switchboard.rs:207）
        └── execute crates/risk/src/engine/mod.rs:406  # 唯一命令入口；command_count++
            └── handle_command crates/risk/src/engine/mod.rs:557  # TradingCommand 分派；QueryAccount 直通 :571
                └── handle_submit_order crates/risk/src/engine/mod.rs:580  # bypass 早退 :581；reduce-only :598；instrument :631
                    ├── check_order crates/risk/src/engine/mod.rs:931  # 結構檢查：價量精度＋GTD 到期 :938
                    │   ├── check_order_price crates/risk/src/engine/mod.rs:959  # price／trigger_price 兩欄
                    │   │   └── check_price crates/risk/src/engine/mod.rs:1973  # 精度超限 :1980／非正價 :1989
                    │   └── check_order_quantity crates/risk/src/engine/mod.rs:984
                    │       └── check_quantity crates/risk/src/engine/mod.rs:1999  # max/min :2023/:2033；quote-qty 跳過 :2018
                    ├── check_orders_risk crates/risk/src/engine/mod.rs:999  # 按 account_id 分組 :1000
                    │   └── check_orders_risk_for_account crates/risk/src/engine/mod.rs:1021  # deny 密集區：notional／margin／balance
                    │       ├── market_order_price crates/risk/src/engine/mod.rs:1857  # 市價單價格三級 fallback（ask/bid→last→bar）
                    │       └── check_cash_sell_balance crates/risk/src/engine/mod.rs:1900  # 無 base-currency 帳戶的賣出檢查
                    └── execution_gateway crates/risk/src/engine/mod.rs:2140  # TradingState 三態閘門（詳場景 3）
                        ├── deny_order crates/risk/src/engine/mod.rs:2075  # 共用 deny 匯點→OrderDenied→ExecEngine.process :2108
                        └── send crates/common/src/throttler.rs:501  # ORDER_SUBMIT_THROTTLER 滑動視窗
                            ├── send_msg crates/common/src/throttler.rs:413  # 窗內：success_handler（:224）→ExecEngine.queue_execute
                            │   └── execute crates/execution/src/engine/mod.rs:1812  # accept 終點（ExecEngine 收單）
                            └── limit_msg crates/common/src/throttler.rs:472  # 超窗 drop→failure_handler（:231）
                                └── create_order_denied crates/risk/src/engine/mod.rs:365  # OrderDenied（RateLimitExceeded）
```

（`handle_submit_order_list` :654 是多單變體：per-order 檢查用各自 instrument，累積檢查用代表性 instrument，最後同入 `execution_gateway` :738。）

### 場景 2：modify 節流（滑動視窗 drop→拒絕）

```
modify_order crates/trading/src/strategy/mod.rs:373  # strategy 改單入口（ModifyOrder 命令建構→risk :469）
└── send_risk_command crates/trading/src/strategy/mod.rs:2233  # → RiskEngine.queue_execute
    └── execute crates/risk/src/engine/mod.rs:406  # 命令入口
        └── handle_modify_order crates/risk/src/engine/mod.rs:741  # bypass 早退 :742；先驗證後節流
            ├── validate_modify_order crates/risk/src/engine/mod.rs:830  # 存在 :836／closed :844／PendingCancel :853／TradingState :904
            │   ├── check_price crates/risk/src/engine/mod.rs:1973  # 與 submit 共用同一檢查
            │   ├── check_quantity crates/risk/src/engine/mod.rs:1999
            │   └── reject_modify_order crates/risk/src/engine/mod.rs:2120  # OrderModifyRejected→ExecEngine.process :2136
            └── send crates/common/src/throttler.rs:501  # ORDER_MODIFY_THROTTLER（裝配 :298 create_modify_order_throttler）
                ├── delta_next crates/common/src/throttler.rs:247  # 滑動視窗核心：第 limit 筆距今的剩餘窗口
                ├── send_msg crates/common/src/throttler.rs:413  # 窗內 accept：success_handler（:303）→ExecEngine.queue_execute
                └── limit_msg crates/common/src/throttler.rs:472  # 超窗 drop（:487）→failure_handler
                    └── create_modify_rejected crates/risk/src/engine/mod.rs:383  # reason 硬編碼 "Exceeded MAX_ORDER_MODIFY_RATE"（:314）
```

（batch 變體 `handle_batch_modify_orders` :754：逐子單 `validate_modify_order`，整批改用 `try_reserve`（throttler.rs:433，內部 `count_in_window` :301）**全有或全無**預約窗口——任一子單失敗或窗口不足，整批以 :796／:816 的 reason 拒絕。）

### 場景 3：TradingState 暫停/恢復語意（兩側閘門）

```
handle_command crates/risk/src/engine/mod.rs:557  # submit 與 modify 兩路各自進入對應閘門
├── handle_submit_order crates/risk/src/engine/mod.rs:580  # submit 側：全部檢查通過後進閘門 :651
│   └── execution_gateway crates/risk/src/engine/mod.rs:2140  # Halted deny :2142／Reducing 方向 :2164／Active 放行 :2219
│       ├── deny_order crates/risk/src/engine/mod.rs:2075  # TradingHalted :2152／TradingStateReducing :2179
│       └── send crates/common/src/throttler.rs:501  # Reducing 減倉向與 Active 都照常過節流器
└── handle_modify_order crates/risk/src/engine/mod.rs:741  # modify 側：閘門在驗證函式內
    └── validate_modify_order crates/risk/src/engine/mod.rs:830  # Halted :905 全擋／Reducing :909 檔會增加曝險的量增
        └── reject_modify_order crates/risk/src/engine/mod.rs:2120  # 兩態拒絕都走 OrderModifyRejected
```

（狀態切換本身：`set_trading_state` :432 是 `TradingState` 的唯一寫入點——同值 no-op warn :433，切換即發 `TradingStateChanged` 到 `events.risk` topic :447（事件結構 common/src/messages/system/trading.rs:34，附 `config_as_map` :534 的限制快照）；`reset` :471 回 `Active` :475。enum 語意見 model/src/enums.rs:1902：Active=正常／Halted=全停／Reducing=只允許減倉。）

### 場景 4：繞徑對照——誰不經 risk（排查「沒被擋」先看這裡）

```
submit_order crates/trading/src/strategy/mod.rs:143  # routing 三岔在 :209-215（emulation→algo→risk）
├── send_emulator_command crates/trading/src/strategy/mod.rs:2219  # emulation_trigger≠NoTrigger→order_emulator_execute（switchboard.rs:219）
│   └── execute crates/execution/src/order_emulator/emulator.rs:486  # emulator 收單（endpoint 註冊 :111/:127）
│       └── handle_submit_order crates/execution/src/order_emulator/emulator.rs:544  # 訂單入 matching core 本地模擬（非同步）
│           └── fill_limit_order crates/execution/src/order_emulator/emulator.rs:1256  # 行情驅動釋放（iterate_orders :1059→trigger :1225）
│               └── send_exec_command crates/execution/src/order_emulator/emulator.rs:1779  # 釋出直達 ExecEngine :1412／:1547——全程零 risk 檢查
├── send_algo_command crates/trading/src/strategy/mod.rs:2225  # exec_algorithm→"<algo>.execute" endpoint；主單不經 risk
│   └── submit_order crates/trading/src/algorithm/mod.rs:732  # algo spawn 的子單回送 risk（risk_engine_queue_execute :790）
└── cancel_order crates/trading/src/strategy/mod.rs:628  # cancel 家族（cancel_all/query 同型 :704/:948/:1252）
    └── send_exec_command crates/trading/src/strategy/mod.rs:2239  # 直達 ExecEngine.queue_execute——不經 risk
```

## 3. 分層敘事

- **Python 薄殼層**：`py_submit_order`（python/strategy.rs:1852）只做 `Py<PyAny>`→`OrderAny` 轉換後直轉 Rust `Strategy::submit_order`——v2 的 risk 判定全在 Rust，Python 側無任何擋單邏輯。
- **Strategy 層**：`submit_order`（strategy/mod.rs:143）先擋非 INITIALIZED（:159）與 market-exit 中的非減倉單（:173），cache add 後在 :209-215 做**三岔 routing**：emulation→emulator／exec_algorithm→algo／其餘→risk。`modify_order`（:373）與 `modify_orders`（:482）走 risk；`cancel`／`query` 家族全走 `send_exec_command`（:2239）。
- **msgbus 層**：兩個 risk endpoint——`risk_engine_execute`（直達）與 `risk_engine_queue_execute`（防重入佇列）。queue 版的 handler（engine/mod.rs:166-179）在 live 模式經 `TradingCommandSender`（runner.rs:676）延到下一輪事件迴圈：strategy 在 `on_order_filled` 內 submit 時，同步 deny 打回仍持有 `RefCell` borrow 的 strategy 會 panic，佇列化是解法（註解 :158-165 明言此設計）。
- **RiskEngine 檢查層**（單張 submit 依序）：①結構檢查 `check_order`（價量精度、GTD 到期）→ ②帳戶風險 `check_orders_risk`（按帳戶分組；notional 上下限、max_notional_per_order、margin 初保證金逐筆＋累積、cash/betting 餘額、賣出現貨持有量）→ ③狀態閘門 `execution_gateway`。任一步失敗即 `deny_order`（:2075，共用匯點）發 `OrderDenied` 到 `ExecEngine.process`。**帳戶缺失時（:1080-1096）只有市價單無價才擋，其餘放行**——回測寬容設計。
- **Throttler 層**：滑動視窗（`delta_next` :247／`count_in_window` :301 以 `now−interval_ns` 為窗界，非固定桶）。risk 端兩顆 throttler 都帶 failure_handler → 超限 **drop＋deny**，不排隊不補發。success 路徑送 `ExecEngine.queue_execute`，accept 終點是 `ExecutionEngine::execute`（engine/mod.rs:1812）。
- **事件回報層**：deny 的回程是事件不是返回值——`OrderDenied`／`OrderModifyRejected` 經 `ExecEngine.process`（switchboard.rs:187）回來訂單生命週期；strategy 收到的是 `on_order_denied`，不是 submit 的 exception。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| Python order 物件→`OrderAny` | `pyobject_to_order_any` 跨縫轉換 | crates/trading/src/python/strategy.rs:1858 |
| `OrderAny`→`SubmitOrder` 命令 | 訂單＋IDs＋params 組命令 | crates/trading/src/strategy/mod.rs:194 |
| `TradingCommand`→endpoint 派發 | 型別化命令進 msgbus（queue endpoint 可再包 `TradingCommandMessage`） | crates/common/src/msgbus/api.rs:1454；crates/risk/src/engine/mod.rs:170 |
| `RateLimit` config→`Throttler` | 兩個 failure/success handler 閉包隨建構注入 | crates/risk/src/engine/mod.rs:219/:298 |
| `OrderAny`＋reason→`OrderDenied` 事件 | deny 匯點（補寫 cache :2087） | crates/risk/src/engine/mod.rs:2097 |
| `OrderAny`＋reason→`OrderModifyRejected` 事件 | modify 拒絕兩個生成點 | crates/risk/src/engine/mod.rs:383/:2122 |
| `TradingState`→`TradingStateChanged` 事件 | 切換即廣播到 `events.risk`（附 config 快照） | crates/risk/src/engine/mod.rs:444 |

## 5. 不變量與陷阱

- 🟡 **modify 超限 reason 是 hard-coded 字串**（engine/mod.rs:314、batch :816 的 `"Exceeded MAX_ORDER_MODIFY_RATE"`）：submit 側已用 `OrderDeniedReason::RateLimitExceeded`（model/src/events/order/denied_reason.rs:69 的標準化 enum），modify 側仍是游離字串——下游無法靠 reason code 程式化判別 modify 節流。
- 🟡 **emulator 釋出路徑完全繞過 risk**（emulator.rs:1412/:1547 直達 exec）：`OrderManagerAction::SubmitToRisk`（:512）與 emulator 的 `send_risk_command`（:1773）存在但**無 production producer**——釋出單的 notional／餘額／TradingState 檢查全缺席。code reader 看到兩個 risk 送達點別誤判已接線。
- 🟡 **`set_trading_state` 無 production caller**（engine/mod.rs:432）：TradingState 剎車目前只能 Rust 端手動呼叫；`python/` 全目錄無寫入路徑——「為什麼 Halated 不生效」先確認根本沒人切換過狀態。
- 🟡 **帳戶缺失非全面 deny**（engine/mod.rs:1080-1096）：venue 無 account 時只有「市價單且無價」擋下，其餘**放行**。回測合理（無帳戶模型），live 若 venue account 尚未初始化會**靜默跳過餘額檢查**。
- 🟡 **modify 節流 failure log 文案錯植**（engine/mod.rs:315-319）：訊息寫 `"SubmitOrder for ... DENIED"`——實際被擋的是 ModifyOrder，log 檢索會誤導。
- 🟡 **Cancel 家族誤送 risk 只 error log**（engine/mod.rs:574-576）：`handle_command` 對不支援的命令 `log::error` 後**靜默丟失**（不 deny 不轉發）——手動把 CancelOrder 導向 risk endpoint 會無聲消失。
- 🟢 **滑動視窗精確語意**（throttler.rs:301-319）：窗口是「最近 interval_ns 內送達數」，恢復由窗口滑動決定——改限流 config 的影響是即時的，不需重置。
- 🟢 **batch try_reserve 全有或全無**（throttler.rs:433-469）：無部分預約、無半送狀態；整批拒絕理由一致。
- 🟢 **deny_order 只對 INITIALIZED 狀態發事件**（engine/mod.rs:2082）：防對已釋出／已成交單重複 deny；submit throttler 的 failure_handler 同型過濾（:265）。
- 🟢 **reduce-only 可低於 venue 最小 notional**（engine/mod.rs:1474）：允許減倉殘餘位置——「小於最小單被擋」先看是否非 reduce-only。
- 🟢 **queue endpoint 防重入**（engine/mod.rs:158-179）：live 下 `TradingCommandSender` 佇列化是 RefCell 重入 panic 的結構性解法；無 sender（回測）退化直接派發。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| python 縫 | `py_submit_order`／`py_submit_order_list` | crates/trading/src/python/strategy.rs:1852/:1873 |
| strategy | `submit_order`／`submit_order_list`／`modify_order`／`modify_orders`／`cancel_order` | crates/trading/src/strategy/mod.rs:143/:227/:373/:482/:628 |
| strategy | `send_risk_command`／`send_exec_command`／`send_emulator_command`／`send_algo_command` | crates/trading/src/strategy/mod.rs:2233/:2239/:2219/:2225 |
| algo | `submit_order`（spawn 子單回 risk） | crates/trading/src/algorithm/mod.rs:732 |
| risk 入口 | `execute`／`process`／`register_msgbus_handlers` | crates/risk/src/engine/mod.rs:406/:418/:145 |
| risk 分派 | `handle_command`／`handle_submit_order`／`handle_submit_order_list`／`handle_modify_order`／`handle_batch_modify_orders` | crates/risk/src/engine/mod.rs:557/:580/:654/:741/:754 |
| risk 檢查 | `validate_modify_order`／`check_order`／`check_order_price`／`check_order_quantity`／`check_orders_risk`／`check_orders_risk_for_account` | crates/risk/src/engine/mod.rs:830/:931/:959/:984/:999/:1021 |
| risk 檢查 | `market_order_price`／`check_cash_sell_balance`／`check_price`／`check_quantity` | crates/risk/src/engine/mod.rs:1857/:1900/:1973/:1999 |
| risk 閘門 | `execution_gateway`／`set_trading_state`／`reset`／`config_as_map` | crates/risk/src/engine/mod.rs:2140/:432/:471/:534 |
| risk 拒絕 | `deny_command`／`deny_order`／`deny_order_list`／`reject_modify_order`／`create_order_denied`／`create_modify_rejected` | crates/risk/src/engine/mod.rs:2045/:2075/:2112/:2120/:365/:383 |
| risk 節流裝配 | `create_submit_throttler`／`create_modify_order_throttler` | crates/risk/src/engine/mod.rs:219/:298 |
| throttler | `send`／`send_msg`／`limit_msg`／`try_reserve`／`delta_next`／`count_in_window` | crates/common/src/throttler.rs:501/:413/:472/:433/:247/:301 |
| msgbus | `send_trading_command`／`try_get_trading_cmd_sender` | crates/common/src/msgbus/api.rs:1454；crates/common/src/runner.rs:676 |
| msgbus | switchboard：`risk_engine_execute`／`risk_engine_queue_execute`／`exec_engine_queue_execute`／`exec_engine_process`／`order_emulator_execute` | crates/common/src/msgbus/switchboard.rs:200/:207/:181/:187/:219 |
| emulator | `execute`／`handle_submit_order`／`fill_limit_order`／`fill_market_order`／`dispatch_manager_action`／`send_exec_command` | crates/execution/src/order_emulator/emulator.rs:486/:544/:1256/:1420/:508/:1779 |
| exec engine | `execute`／`handle_submit_order`／`register_msgbus_handlers` | crates/execution/src/engine/mod.rs:1812/:2074/:174 |
| 系統 | `RiskEngine::new`（kernel 裝配） | crates/system/src/kernel.rs:292 |
| model | `TradingState`（Active=1／Halted=2／Reducing=3）／`OrderDeniedReason` | crates/model/src/enums.rs:1902；crates/model/src/events/order/denied_reason.rs:69 |
| config | `RiskEngineConfig`（bypass/max_order_submit/max_order_modify/max_notional_per_order/debug） | crates/risk/src/engine/config.rs:47-57 |
