# Matching Core 共用機制（mech-3）

> **讀者**：要改撮合判定（limit 成交／stop 觸發條件）或 order emulator 釋放邏輯、需要評估「改了 core 到底誰會變」的人。
> **定位**：callstack-plan mech-3——`OrderMatchingCore` 被 matching engine 與 order emulator **重用同一實作**（重用非平行：兩消費者各持實例、共用同一型別與判定函式）的影響域（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[.tours/archived/order-emulator.tour](../../../.tours/archived/order-emulator.tour)（Findings #14：兩套觸發兩套事件）、[risk-engine.md](risk-engine.md)（mech-1——非模擬路徑的另一半）、[msgbus-routing.md](msgbus-routing.md)（mech-2——endpoint 導送的底層）。

## 1. 入口總表

| 入口 | 形態 | 觸發 |
|---|---|---|
| `Strategy::submit_order`（emulation_trigger ≠ NoTrigger） | 下單分岔 | strategy/mod.rs:209 → `order_emulator_execute` endpoint → emulator 持有 |
| `Strategy::submit_order`（一般單） | 下單分岔 | strategy/mod.rs:214 → `risk_engine_queue_execute` → … → venue client |
| `SimulatedExchange::process_quote_tick` | venue 資料驅動 | msgbus quote endpoint（exchange.rs:269 註冊；backtest engine `route_data_to_exchange` 餵入） |
| `OrderEmulator::on_quote_tick`／`on_trade_tick` | emulator 資料驅動 | emulator 自行 subscribe（`subscribe_quotes_for_instrument` 發 DataCommand），tick 直寫 core |
| `NautilusKernel` 建構 | 接線 | kernel.rs:303 建 `OrderEmulatorAdapter`、:311 註冊 msgbus handlers（無條件——非 opt-in） |

**環境警語**：
- ⚠ **「共用」的精確語義**：`OrderMatchingEngine` 持單一 `core` 欄位（mod.rs:103，每 instrument 一顆 engine）；`OrderEmulator` 持 `AHashMap<InstrumentId, OrderMatchingCore>`（emulator.rs:63，每 trigger instrument 一顆）。共用的是**同一型別＋同一判定函式**，不是同一實例——改 `match_order` 家族＝兩消費者行為同步變。
- ⚠ 兩路 core 的 bid/ask 來源不同：engine 由 order book 回推（iterate 時 mod.rs:3651-3657）；emulator 由 tick 直寫（emulator.rs:1026-1027），且只訂 trades 時 `bid = ask = trade price`（emulator.rs:1045-1048）。
- ⚠ emulator 釋放走 `exec_engine_queue_execute`（emulator.rs:1412／:1547）**繞過 RiskEngine**——見 §6。
- ⚠ Python 側 v1 的 `OrderEmulator` 類已消失：只剩 `OrderEmulatorConfig` stub（python/nautilus_trader/execution/__init__.pyi），kernel.rs 全檔無此 config 消費點——Rust kernel 無條件建 emulator，config 形同佔位。

## 2. 主 call stack

### 場景 1：matching engine 撮合路徑（QuoteTick 驅動 → venue 成交）

```
SimulatedExchange::process_quote_tick crates/backtest/src/exchange.rs:868  # venue 資料入口；modules pre_process 後分派至各 instrument 的 matching engine
└── OrderMatchingEngine::process_quote_tick crates/execution/src/matching_engine/mod.rs:1516  # 精度檢查→L1 book 更新→驅動 iterate
    └── OrderMatchingEngine::iterate crates/execution/src/matching_engine/mod.rs:3641  # 撮合主循環：book bid/ask 回寫 core；bids 先 asks 後（OCO/OUO 跨 side 順序）
        ├── OrderMatchingCore::set_bid_raw crates/execution/src/matching_core.rs:396  # market snapshot 寫入 core（ask 走 set_ask_raw :401；last 走 set_last_raw :391）
        ├── OrderMatchingCore::iterate_bids crates/execution/src/matching_core.rs:539  # limits 最優先→stops 最近觸發→pending 跳過；逐單判定 yield MatchAction
        │   └── OrderMatchingCore::match_order crates/execution/src/matching_core.rs:562  # stop/limit/無價單三分派；兩消費者共用的判定核心
        │       ├── OrderMatchingCore::match_limit_order crates/execution/src/matching_core.rs:572  # limit 判定→FillLimit
        │       │   └── OrderMatchingCore::is_limit_fillable crates/execution/src/matching_core.rs:689  # cross 判定（is_limit_matched :612）或 inside-spread 模式
        │       └── OrderMatchingCore::match_stop_order crates/execution/src/matching_core.rs:582  # 未激活先擋；IF_TOUCHED 走 touch 語義（反向）其餘走 stop 語義
        │           └── OrderMatchingCore::market_price_for_trigger crates/execution/src/matching_core.rs:661  # trigger_type 選參考價：LastPrice→last、預設→對側 quote
        ├── OrderMatchingEngine::fill_limit_order crates/execution/src/matching_engine/mod.rs:4316  # 消費 FillLimit——fill model 檢查後 venue 直接成交
        │   └── OrderMatchingEngine::fill_order crates/execution/src/matching_engine/mod.rs:4850  # 產生 OrderFilled（generate_order_filled :6191）；全成交後 delete_core_order（:4922）
        ├── OrderMatchingEngine::trigger_stop_order crates/execution/src/matching_engine/mod.rs:5735  # 消費 TriggerStop——venue 觸發語義（就地轉成交）
        │   └── OrderMatchingEngine::trigger_limit_style_stop_order crates/execution/src/matching_engine/mod.rs:5772  # 發 OrderTriggered（create_order_triggered :6157）後轉 fill_limit
        └── OrderMatchingCore::iterate_asks crates/execution/src/matching_core.rs:551  # ask 側同構（stops 反向：最近觸發＝最高 trigger 先）
```

### 場景 2：emulator 觸發路徑（QuoteTick 驅動 → 釋放訂單）

```
OrderEmulator::on_quote_tick crates/execution/src/order_emulator/emulator.rs:1021  # emulator 訂閱的 quote 直寫 core（無 venue book 中介）
├── OrderMatchingCore::set_bid_raw crates/execution/src/matching_core.rs:396  # tick 直寫（ask 走 set_ask_raw :401）——與場景 1 的 book 回推來源不同
└── OrderEmulator::iterate_orders crates/execution/src/order_emulator/emulator.rs:1059  # bids 先 asks 後＋trailing stop 重算
    ├── OrderMatchingCore::iterate_bids crates/execution/src/matching_core.rs:539  # 與場景 1 同一顆 core 型別、同一判定——改這裡兩消費者同時變
    │   └── OrderMatchingCore::match_order crates/execution/src/matching_core.rs:562  # 共用判定函式（mech-3 影響域的單點）
    ├── OrderEmulator::dispatch_match_action crates/execution/src/order_emulator/emulator.rs:1118  # emulator 版消費者：不成交——改釋放
    │   ├── OrderEmulator::fill_limit_order crates/execution/src/order_emulator/emulator.rs:1256  # FillLimit 消費——驗市價→出 core→轉正→釋放（不產生 OrderFilled）
    │   │   ├── OrderEmulator::validate_release crates/execution/src/order_emulator/emulator.rs:1200  # 無市價→return 留 core 等下一 tick 重試
    │   │   ├── OrderMatchingCore::delete_order crates/execution/src/matching_core.rs:492  # 出簿（NotFound 只 debug log——釋放冪等）
    │   │   ├── OrderReleased::new crates/execution/src/order_emulator/emulator.rs:1378  # 釋放事件（released_price 記入）
    │   │   └── OrderEmulator::send_exec_command crates/execution/src/order_emulator/emulator.rs:1779  # 送 exec_engine_queue_execute——繞過 RiskEngine（§6）
    │   └── OrderEmulator::trigger_stop_order crates/execution/src/order_emulator/emulator.rs:1225  # TriggerStop 消費——stop 觸發也走釋放非 venue 觸發
    │       └── OrderEmulator::fill_market_order crates/execution/src/order_emulator/emulator.rs:1420  # market 類：轉正 MarketOrder（:1467）後同樣 OrderReleased（:1517）＋釋放
    ├── OrderMatchingCore::iterate_asks crates/execution/src/matching_core.rs:551  # ask 側同構
    └── OrderEmulator::update_trailing_stop_order crates/execution/src/order_emulator/emulator.rs:1552  # 兩側掃完後重算 trailing trigger（讀 core.bid/ask/last）
```

### 場景 3：submit 入口分岔（emulation_trigger 決定兩條路）

```
Strategy::submit_order crates/trading/src/strategy/mod.rs:143  # 策略下單：cache add→publish Initialized→組 SubmitOrder command
├── send_emulator_command crates/trading/src/strategy/mod.rs:2219  # 分岔點在 :209——emulation_trigger ≠ NoTrigger 進 emulator（跳過 RiskEngine）
│   └── OrderEmulator::execute crates/execution/src/order_emulator/emulator.rs:486  # order_emulator_execute endpoint 的 msgbus handler 進口
│       └── OrderEmulator::handle_submit_order crates/execution/src/order_emulator/emulator.rs:544  # trigger 合法性→取/建 core→進 core 前先試撮
│           ├── OrderEmulator::create_matching_core crates/execution/src/order_emulator/emulator.rs:529  # 首見 trigger instrument 建 core（OrderMatchingCore::new :534；支援 synthetic）
│           ├── OrderMatchingCore::match_order crates/execution/src/matching_core.rs:562  # 立即 marketable 檢查（進 core 前先問一次）
│           ├── OrderMatchingCore::add_order crates/execution/src/matching_core.rs:454  # 持有進 core（不 dedup——見 §6）
│           └── OrderEmulated::new crates/execution/src/order_emulator/emulator.rs:706  # OrderEmulated 事件；order status==Initialized 才發
└── send_risk_command crates/trading/src/strategy/mod.rs:2233  # 非模擬路：先過 RiskEngine→ExecutionEngine→venue client（中間層屬 mech-1 鏈）
    └── SimulatedExchange::send crates/backtest/src/exchange.rs:715  # backtest venue 路徑終點（latency model 開啟時進 inflight queue 延遲處理）
        └── SimulatedExchange::process_trading_command crates/backtest/src/exchange.rs:1653  # SubmitOrder→依 instrument 分派 matching engine
            └── OrderMatchingEngine::process_order crates/execution/src/matching_engine/mod.rs:2657  # 驗證（market status／contingency／reduce-only）→:2909 型別分派
                └── OrderMatchingEngine::accept_order crates/execution/src/matching_engine/mod.rs:5428  # 發 OrderAccepted（:6035）→組 RestingOrder 進 core
                    └── OrderMatchingCore::add_order crates/execution/src/matching_core.rs:454  # 兩路徑終點：同一顆 core 的同一個 add_order
```

### 場景 4：訂單生命週期事件流（core 進出簿 × 兩消費者事件族）

```
OrderMatchingCore::add_order crates/execution/src/matching_core.rs:454  # 進簿唯一入口：stop→stop book（key=trigger）、limit→limit book（key=limit）、無價→pending
├── OrderMatchingEngine::accept_order crates/execution/src/matching_engine/mod.rs:5428  # [venue] OrderAccepted→matching_core_entry（:5486）→core.add_order（:5466）
├── OrderEmulator::handle_submit_order crates/execution/src/order_emulator/emulator.rs:544  # [emulated] OrderEmulated（:706）→core.add_order（:702）；未激活單 trigger/limit 皆 None
├── OrderMatchingCore::iterate_bids crates/execution/src/matching_core.rs:539  # resting 期間：每 tick 觸發/成交判定（兩消費者各自的驅動循環呼叫）
│   ├── OrderMatchingEngine::fill_order crates/execution/src/matching_engine/mod.rs:4850  # [venue] MatchAction 消費：OrderFilled→delete_core_order（:4922）
│   ├── OrderMatchingEngine::trigger_limit_style_stop_order crates/execution/src/matching_engine/mod.rs:5772  # [venue] OrderTriggered（:6159）→就地轉 fill（訂單不出系統）
│   └── OrderEmulator::fill_limit_order crates/execution/src/order_emulator/emulator.rs:1256  # [emulated] OrderReleased（:1378）→訂單出 emulator 轉 venue 路徑
└── OrderMatchingCore::delete_order crates/execution/src/matching_core.rs:492  # 出簿唯一通道：engine 包 delete_core_order（mod.rs:5473）；emulator 釋放/cancel/on_event 都直呼
```

（emulator 本地取消路徑：`cancel_order` emulator.rs:1125 → `delete_order` :1136 → `OrderCanceled` :1149——訂單從未到過 venue，直接在本地終結。）

## 3. 分層敘事

- **接線層**：`NautilusKernel` 無條件建 `OrderEmulatorAdapter`（kernel.rs:303）並註冊 `order_emulator_execute` endpoint（:311；emulator.rs:126-129 註冊 handler）。backtest 側 `SimulatedExchange::add_instrument`（exchange.rs:380）為每 instrument 建 `OrderMatchingEngine`（:425）——engine core 與 venue 同生命週期；emulator core 與 trigger instrument 綁定、lazy 建立（handle_submit_order :587-629），且支援 `trigger_instrument_id` 跨標的（含 synthetic）——訂單可用 B 標的的行情觸發 A 標的的單。
- **分岔層**：同款 emulation_trigger 分岔存在**兩處**——strategy 提交時（strategy/mod.rs:209）與 OrderManager 釋放 OTO children 時（manager.rs:162-177 `create_new_submit_order`：emulated→`SubmitToEmulator`、一般→`SubmitToRisk`）。改分岔條件兩處都要對齊。
- **core 層**：四本書（bid/ask × limit/stop `BTreeMap<Price, OrderBucket>`）＋pending `SmallVec`＋`AHashMap` 點查索引（matching_core.rs:256-262）。價格時間優先由 BTreeMap 結構免排序保證；同價 FIFO 由插入序保證。`MatchAction` 只有兩種（FillLimit/TriggerStop :122-125）——core 只說「該動了」，**怎麼動由消費者定義**。
- **判定層**：`match_order`（:562）是兩消費者共用的唯一判定點。stop 語義（BUY: ask ≥ trigger）與 touch 語義（BUY: ask ≤ trigger）方向相反（:634-637 vs :655-658）；`market_price_for_trigger`（:661）按 trigger_type 選參考價。emulator 的 `handle_submit_order` 對未激活單（activation price 未觸）刻意把 trigger/limit 都塞 None（:653-664）——訂單進 pending、iterate 跳過，直到激活事件改寫。
- **消費層（兩路徑分岔點對照）**：**共用**——core 資料結構、進出簿（add/delete）、判定（match_order 家族）、驅動序（bids 先 asks 後，兩邊註解同源：OCO/OUO 跨 side contingencies）。**各自包**——engine 消費 MatchAction＝venue 語義（FillLimit→`OrderFilled` 真成交、TriggerStop→`OrderTriggered` 就地轉 fill）；emulator 消費同一 MatchAction＝本地語義（兩者都→`OrderReleased` 轉正後送真 venue）。事件族因此兩套：venue 側 Submitted/Rejected/Accepted/Triggered/Filled（mod.rs:5977/:5998/:6035/:6159/:6213）；emulated 側 Emulated/Released/Canceled（emulator.rs:706/:1378/:1149）。
- **錯誤路徑**：emulator 釋放前無市價→靜默留 core 重試（validate_release :1211-1217 warn＋return）；trigger type 不支援→取消退回（:570-578）；engine 側驗證失敗→OrderRejected（:2882）。market 類釋放時 command 已被 pop 後才 panic（:1454-1457 `expect`）——與 limit 版的溫和 return（:1295-1301）風格不一致。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| OrderAny→RestingOrder（venue） | triggered 的 limit-style stop 剝掉 trigger 改走 limit 路由；trigger_type 保留 | crates/execution/src/matching_engine/mod.rs:5486 |
| OrderAny→RestingOrder（emulated） | 未激活單 trigger/limit 塞 None→進 pending；激活才帶價 | crates/execution/src/order_emulator/emulator.rs:653 |
| PassiveOrderAny→RestingOrder | From impl：stop 家族帶 trigger、limit 家族帶 limit；trailing 帶 is_activated | crates/execution/src/matching_core.rs:201 |
| emulated 釋放→LimitOrder 轉正 | emulation_trigger 塗 NoTrigger＋事件歷史逆序搬進新單（保時間序） | crates/execution/src/order_emulator/emulator.rs:1311 |
| emulated 釋放→MarketOrder 轉正 | 同上（market 版） | crates/execution/src/order_emulator/emulator.rs:1467 |
| MatchAction→事件（venue） | FillLimit→OrderFilled；TriggerStop→OrderTriggered→fill | crates/execution/src/matching_engine/mod.rs:4850／:6157 |
| MatchAction→事件（emulated） | FillLimit/TriggerStop 都→OrderReleased（帶 released_price） | crates/execution/src/order_emulator/emulator.rs:1378 |
| QuoteTick→core.bid/ask | venue：經 order book 回推；emulated：tick 直寫；trades-only 時 bid=ask=trade price | crates/execution/src/matching_engine/mod.rs:3651／crates/execution/src/order_emulator/emulator.rs:1026／:1045 |

## 5. 不變量與陷阱

- 🟡 **emulator 釋放繞過 RiskEngine**（emulator.rs:1412／:1547）：`send_exec_command` 直送 `exec_engine_queue_execute`（switchboard.rs:181），對照正常路 `send_risk_command`→`risk_engine_queue_execute`（strategy/mod.rs:2233-2237；switchboard.rs:207）。`OrderReleased` 事後有送 `risk_engine_process`（emulator.rs:1399/:1534）——那是**事件通知非審批**。注意 `OrderManagerAction::SubmitToRisk`（manager.rs:175）確實存在——OTO children 重提交走 risk；但被模擬訂單本身的觸發釋放走 exec。影響：emulated 單繞過 pre-trade 風控檢查（orders/position/notional limits），依賴 venue 端或 emulator 無限額的事實。
- 🟡 **`add_order` 不 dedup**（matching_core.rs:71-74、454-459）：同一 client_order_id 重複 add 會放兩個 entries 且**都會成交**。防線只有 `debug_assert!`——**release build 靜默雙重成交**。兩消費者的 caller 都自負唯一性（engine 靠 process_order :2659 冪等擋；emulator 靠 released 後 pop command 擋）。
- 🟡 **modify 必丟 queue position**（matching_core.rs:45-53 module docs）：core 無 in-place modify API，一律 delete+add 落到 level 尾——quantity-only modify 也丟排隊位置，與部分真實 venue 行為不符（已知取捨，非 bug）。
- 🟡 **limits-then-stops 發射順序未定義**（matching_core.rs:55-67）：同 side 同時有 matchable limits 與 stops 時，snapshot 迭代無法重構價格路徑時序——多級 gap 場景的交錯序應視為 undefined，依賴此序的測試是脆弱的。
- 🟡 **兩處 submit 分岔要同步**：strategy/mod.rs:209 與 order_manager/manager.rs:162 對 emulation_trigger 的判斷重複實作——改條件漏一處會產生路由分裂。
- 🟢 **重用非平行的影響域保證**：兩消費者共用 `match_order` 家族唯一實作——改觸發判定沒有「只改一邊」的可能；反之想讓 emulator 與 venue 判定分歧（如本地觸發較寬）目前**無參數可調**，必須動 core 或在消費層過濾。
- 🟢 **點查索引不影響確定性**（matching_core.rs:85-90）：`AHashMap` 只做點查不迭代，隨機 seed 不改變撮合序——回測可重現性不受 hash 影響。
- 🟢 **`delete_order` 對索引腐敗 fail-loud、對 NotFound 冪等**（matching_core.rs:493-510）：index 指向的 bucket/slot 消失即 `expect` panic；訂單不存在回 `Err(NotFound)` 讓 emulator 釋放重試安全（只 debug log :1305）。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| core 資料 | `OrderMatchingCore`／`RestingOrder`／`MatchAction` | crates/execution/src/matching_core.rs:244／:129／:122 |
| core 生命週期 | `new`／`add_order`／`delete_order`／`reset` | crates/execution/src/matching_core.rs:268／:454／:492／:411 |
| core 判定 | `iterate_bids`／`iterate_asks`／`match_order`／`match_stop_order` | crates/execution/src/matching_core.rs:539／:551／:562／:582 |
| core 觸發原語 | `is_limit_matched`／`is_stop_matched`／`is_touch_triggered`／`is_limit_fillable`／`market_price_for_trigger` | crates/execution/src/matching_core.rs:612／:622／:643／:689／:661 |
| core 市價寫入 | `set_bid_raw`／`set_ask_raw`／`set_last_raw` | crates/execution/src/matching_core.rs:396／:401／:391 |
| engine 入口 | `OrderMatchingEngine::new`（core 建於 :172）／`process_order`／`iterate` | crates/execution/src/matching_engine/mod.rs:159／:2657／:3641 |
| engine 資料 | `process_quote_tick`／`process_trade_tick` | crates/execution/src/matching_engine/mod.rs:1516／:2057 |
| engine 消費 | `accept_order`／`fill_limit_order`／`fill_market_order`／`trigger_stop_order`／`delete_core_order`／`matching_core_entry` | crates/execution/src/matching_engine/mod.rs:5428／:4316／:4163／:5735／:5473／:5486 |
| engine 事件 | `create_order_triggered`／`generate_order_filled`（Submitted/Rejected/Accepted 建構 :5977/:5998/:6035） | crates/execution/src/matching_engine/mod.rs:6157／:6191 |
| venue 外殼 | `SimulatedExchange::add_instrument`／`send`／`process_trading_command`／`process_quote_tick`／`iterate_matching_engines` | crates/backtest/src/exchange.rs:380／:715／:1653／:868／:663 |
| emulator 入口 | `OrderEmulator::new`／`register_msgbus_handlers`／`execute`／`handle_submit_order` | crates/execution/src/order_emulator/emulator.rs:88／:110／:486／:544 |
| emulator core | `create_matching_core`／`get_matching_core` | crates/execution/src/order_emulator/emulator.rs:529／:256 |
| emulator 驅動 | `on_quote_tick`／`on_trade_tick`／`on_order_book_deltas`／`iterate_orders`／`dispatch_match_action` | crates/execution/src/order_emulator/emulator.rs:1021／:1038／:989／:1059／:1118 |
| emulator 釋放 | `trigger_stop_order`／`fill_limit_order`／`fill_market_order`／`validate_release`／`cancel_order` | crates/execution/src/order_emulator/emulator.rs:1225／:1256／:1420／:1200／:1125 |
| emulator 事件/路由 | `OrderEmulated::new`／`OrderReleased::new`／`send_exec_command`／`send_risk_command`／`send_risk_event` | crates/execution/src/order_emulator/emulator.rs:706／:1378／:1779／:1773／:1785 |
| 分岔 | `Strategy::submit_order`（fork :209）／`send_emulator_command`／`send_risk_command` | crates/trading/src/strategy/mod.rs:143／:2219／:2233 |
| OTO 分派 | `OrderManagerAction`／`create_new_submit_order`／`handle_event` | crates/execution/src/order_manager/mod.rs:27／crates/execution/src/order_manager/manager.rs:129／:192 |
| msgbus endpoint | `order_emulator_execute`／`risk_engine_queue_execute`／`exec_engine_queue_execute` | crates/common/src/msgbus/switchboard.rs:219／:207／:181 |
| 接線 | `NautilusKernel`（emulator adapter :303／handlers :311） | crates/system/src/kernel.rs:303 |
