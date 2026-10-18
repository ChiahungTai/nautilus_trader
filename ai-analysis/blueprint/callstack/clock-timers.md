# Clock／Timer 時間機制（mech-8）

> **讀者**：排查「timer 沒觸發／時間行為怪（回撥、補發、排序不穩）」、或評估「改 clock 模組誰受影響」的人。
> **定位**：callstack-plan mech-8——時間語義與 timer 生命週期（[plan](../callstack-plan.md)；交叉引用 [.tours/README.md](../../../.tours/README.md) Findings #29——本文以實讀校正其粒度）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[crates/AGENTS.md](../../../crates/AGENTS.md)（common=共用心臟）；concepts 無 clock 專章（本鏈即唯一文檔）。

## 1. 入口總表

**誰消費 clock**（改 `Clock` trait／`VirtualClock`／`LiveClock` 的影響域）：

| 消費者 | 位置 | 用法 |
|---|---|---|
| NautilusKernel | crates/system/src/kernel.rs:385-386 | 建構 primary clock（Environment 分派） |
| BacktestEngine | crates/backtest/src/engine.rs:1673 | 每筆數據 `advance_time_impl` 推進全部 clock |
| DataEngine | crates/data/src/engine/book.rs:614／futures.rs:832 | `set_timer_ns`（內部維護任務）／`set_time_alert_ns` |
| BarAggregator | crates/data/src/aggregation.rs:1609 | bar 收盤 timer／alert（**allow_past=true 消費者**） |
| Throttler | crates/common/src/throttler.rs:180 | `set_timer_after`：cancel_timer → set alert 的復用模式 |
| Rust Actor | crates/common/src/actor/data_actor.rs:774 | `clock()` → `ClockApi`（用戶面 API） |
| Python Actor | crates/common/src/python/actor.rs:1378 | `Actor.clock` property（未註冊即取→`PyRuntimeError`） |
| Python 直建 | crates/common/src/python/clock.rs:57 | `Clock.new_test()`（測試腳本直建 VirtualClock） |

**誰建 VirtualClock／LiveClock**：一律經 `ClockFactory::for_environment`（crates/system/src/clock_factory.rs:60）——Backtest→`VirtualClock::new`（:62）；Live／Sandbox→`LiveClock::default`（:83，sender 取 thread-local `try_get_time_event_sender`，crates/common/src/runner.rs:537）。primary clock 惰性共享（OnceCell，:69-71）；組件 clock 每顆 fresh（callback 註冊互相隔離，:75-77）。

**環境警語**：
- ⚠ 「時間倒退」在 `VirtualClock::advance_time` 是 **assert 崩潰**（crates/common/src/clock/virtual.rs:85-88）——不是錯誤返回；但 `Clock.set_time`（Python 面可用）走 `AtomicTime::set_time` **無單調檢查**（見 §5 第一條）。
- ⚠ 時區換算不在 clock 層——`Clock` 無時區參數，一切 UTC UNIX ns；時區語意屬 bar/aggregation 層（`get_time_bar_start` 等，crates/data/src/aggregation.rs）。
- ⚠ VirtualClock 是 thread-affine（crates/common/src/clock/virtual.rs:44-46 文檔）；LiveClock 持 thread-local runtime state（crates/common/src/live/clock.rs:44）——都不跨執行緒搬。

## 2. 主 call stack

### 場景 1：kernel 建構 clock（誰建 VirtualClock／LiveClock）

```
new_with_dependencies() crates/system/src/kernel.rs:360  # kernel 建構主入口（config.environment() 決定 clock 來源）
└── ClockFactory::for_environment() crates/system/src/clock_factory.rs:60  # Backtest→VirtualClock；Live／Sandbox→LiveClock
    ├── ClockFactory::clock() crates/system/src/clock_factory.rs:69  # primary clock（OnceCell 惰性、kernel 共享）
    └── ClockFactory::create_component_clock() crates/system/src/clock_factory.rs:75  # 每組件 fresh clock（callback 註冊隔離）
```

### 場景 2：backtest 推進——VirtualClock 事件產出與執行

```
advance_time_impl() crates/backtest/src/engine.rs:1673  # 每筆數據推進所有 clock；處理 ts_event < ts_now 的事件
├── advance_clock_on_accumulator() crates/backtest/src/engine.rs:2205  # engine 側包裝（`Self::` 關聯函式下穿）
│   └── advance_clock() crates/backtest/src/accumulator.rs:96  # advance_time＋match_handlers＋push 進 heap
│       ├── advance_time() crates/common/src/clock/virtual.rs:80  # assert 時間不可倒退（:85）→ pop timer_queue → sort(ts_event,name)
│       │   └── advance_timer_from_entry() crates/common/src/clock/virtual.rs:164  # 驗 entry 仍有效 → VirtualTimer 迭代 → 重排下次
│       │       └── next() crates/common/src/timer.rs:508  # 產 TimeEvent（UUID4::new）＋stop_time 邊界到期判定
│       └── match_handlers() crates/common/src/clock/virtual.rs:146  # event→callback 配對（無 named 用 default）
│           └── get_handler() crates/common/src/clock/mod.rs:373  # CallbackRegistry 查 named／default callback
├── pop_next_at_or_before() crates/backtest/src/accumulator.rs:120  # heap 取下一個 ≤ ts 的事件（tie-break 見場景 3）
└── run_timer_handlers_at() crates/backtest/src/engine.rs:1805  # 同 ts_event 逐個執行；先設 clock 再跑 callback
    ├── set_all_clocks_time() crates/backtest/src/engine.rs:2219  # 所有 clock 設到 ts_event（callback 看到事件時間）
    └── run() crates/common/src/timer.rs:361  # TimeEventHandler 執行：msgbus tap dispatch → callback.call
```

（收尾變體 `flush_accumulator_events` engine.rs:1726 處理 `<= ts_now` 的事件——與本場景 `<` 邊界不同；`run_timer_handlers_at` 內同步 logging clock：`logging_clock_set_static_time` crates/common/src/logging/mod.rs:210。）

### 場景 3：tie-break——兩層排序鍵（回測決定性）

```
push() crates/backtest/src/accumulator.rs:85  # push 時配發 monotonic sequence（next_sequence 嚴格遞增）
└── cmp_key() crates/backtest/src/accumulator.rs:44  # backtest heap 鍵：ts_event→name→ts_init→sequence（註解明言取代隨機 event_id）
scheduled_event() crates/common/src/clock/virtual.rs:198  # VirtualClock timer_queue 入堆幀（每次排程配新 UUID4）
└── cmp() crates/common/src/timer.rs:183  # clock 層 heap 鍵：ts_event→name→ts_init→event_id 字串（max-heap 反序）
```

### 場景 4：LiveClock 時間來源——全域 AtomicTime 單例 CAS

```
timestamp_ns() crates/common/src/live/clock.rs:137  # LiveClock 讀時——deref 到 &'static AtomicTime（單例）
└── get_time_ns() crates/core/src/time.rs:198  # 模式分派：realtime→time_since_epoch；static→Acquire load
    └── time_since_epoch() crates/core/src/time.rs:325  # CAS 迴圈 max(now,last+1)：跨線程嚴格遞增、系統回撥免疫
        └── nanos_since_unix_epoch() crates/core/src/time.rs:134  # SystemTime::now()（madsim 攔截縫：wall_clock_now :108）
get_atomic_clock_realtime() crates/core/src/time.rs:65  # 全域 realtime 單例取用（ATOMIC_CLOCK_REALTIME OnceLock :53）
```

### 場景 5：live timer 生命週期（set_timer→tokio task→cancel_timer）

```
set_timer_ns() crates/common/src/live/clock.rs:236  # LiveClock 排程入口（callback 註冊＋同名取代＋LazyClear expired）
├── validate_and_prepare_timer() crates/common/src/clock/mod.rs:440  # 名稱／interval>0／start=0→now／stop 邊界驗證
├── replace_existing_timer() crates/common/src/clock/mod.rs:524  # 同名 timer 先 cancel——名稱即 identity
└── start() crates/common/src/live/timer.rs:205  # 過去時間調整→floor 至 μs→get_runtime().spawn 非同步 task（:391）
cancel_timer() crates/common/src/live/clock.rs:303  # API 是 cancel_timer（沒有 stop_timer）→ LiveTimer::cancel abort task
```

### 場景 6：bar aggregator 註冊 timer（allow_past 消費者）

```
start_timer_internal() crates/data/src/aggregation.rs:1609  # aggregator 對 clock 排程 bar 收盤（allow_past=Some(true) :1667）
├── set_timer_ns() crates/common/src/clock/virtual.rs:341  # VirtualClock impl（backtest 路徑；live 動態分派 LiveClock 同名）
│   └── insert_timer() crates/common/src/clock/virtual.rs:158  # 入 timers map＋timer_queue（scheduled_event 幀）
└── set_time_alert_ns() crates/common/src/clock/virtual.rs:303  # Month／Year 無固定 interval——逐次 alert（aggregation.rs:1776）
```

### 場景 7：Python 邊界——單一 Clock class

```
py_clock() crates/common/src/python/actor.rs:1378  # Actor.clock property→PyClock（未註冊即取→PyRuntimeError）
├── py_new_test() crates/common/src/python/clock.rs:57  # Clock.new_test()→VirtualClock（Python 面無 VirtualClock／LiveClock 之分）
├── set_timer_ns() crates/common/src/clock/api.rs:297  # Rust actor 的 ClockApi 面：borrow_mut().set_timer_ns 透傳
├── py_set_time() crates/common/src/python/clock.rs:92  # Clock.set_time：僅 VirtualClock（downcast 逃逸 :94）；raw set 不觸發事件
└── py_cancel_timer() crates/common/src/python/clock.rs:340  # Clock.cancel_timer——透傳 inner clock（同名 cancel 取代）
```

## 3. 分層敘事

- **trait 層**（crates/common/src/clock/mod.rs）：`Clock` trait（:50）定義讀時（`timestamp_ns` 等四型）＋timer 生命週期（`set_time_alert_ns`/`set_timer_ns`/`next_time_ns`/`cancel_timer`/`cancel_timers`/`reset`）。`set_timer`（:182）與 `set_time_alert`（:112）是帶 `Timestamp` 的便利預設 impl——轉 ns 後落 `_ns` 變體。**取消 API 一律 `cancel_timer`，全 codebase 無 `stop_timer`**。
- **backtest 層**：engine 不直接碰 timer——資料驅動 `advance_time_impl`（engine.rs:1673）：先 `accumulator.advance_clock` 把所有 clock 推到 `ts_now`（不 set time），再逐事件 `run_timer_handlers_at`（執行前 `set_all_clocks_time` 讓 callback 讀到事件時間）。VirtualClock 的時間**只在事件邊界跳**，兩事件之間靜止。
- **live 層**：`LiveClock`（crates/common/src/live/clock.rs:44）時間來源是**全域 `&'static AtomicTime` 單例**（`get_atomic_clock_realtime`，core/time.rs:65）——CAS 保證全進程嚴格遞增；timer 是 `LiveTimer`（live/timer.rs:85）——`start()` 在 tokio runtime spawn 非同步 task，`dst::time::interval_at` 逐 tick 發 `TimeEventMessage` 經 thread-local `TimeEventSender`（runner.rs:512）送到 owner 執行緒 dispatch。
- **accumulator 層**（crates/backtest/src/accumulator.rs）：backtest 特有的第二層 heap——`push` 配發 monotonic `sequence`，`cmp_key` 的最終 tie-break 是 sequence 而非隨機 UUID（:39/:49 註解明言 "Replaces the handler's random event ID"）——**回測可重現的排序保證在這層，不在 clock 層**。
- **Python 層**：單一 `Clock` class（`PyClock`，python/clock.rs:50）包 `Rc<RefCell<dyn Clock>>`——Python 面看不見 VirtualClock/LiveClock 分別，`new_test()`/:57 建 VirtualClock、`new_live()`/:371 建 LiveClock。Python Actor 的 TimeEvent 路由：註冊時掛 default handler 包住 `on_time_event`（python/actor.rs:963）。
- **第三顆全域 clock**：logging 子系統有自己的 static `AtomicTime`（`ATOMIC_CLOCK_STATIC` core/time.rs:59）；backtest 在每個 timer 事件邊界同步它（engine.rs:1824）——log 的 `ts_init` 與 backtest 虛擬時間對齊。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| jiff `Timestamp`→UNIX ns | `try_datetime_to_unix_nanos`（不可轉換→錯誤） | crates/common/src/clock/mod.rs:195-196／:121 |
| alert 時間在過去 | allow_past=true→warn＋調成 now 立即發火；false→bail | crates/common/src/clock/mod.rs:408-420 |
| `start_time_ns==0` | 視為「未指定」→以 `ts_now` 起算 | crates/common/src/clock/mod.rs:455（doc :428-430） |
| interval=0 | coerce 成 `NonZeroU64::MIN`（=1ns）不報錯 | crates/common/src/timer.rs:40 |
| live 首發時間 | floor 至最近 μs（timer 精度邊界） | crates/common/src/live/timer.rs:527-547 |
| live spawn 延遲 | `timer_start_delay`＝next−now 飽和差（原 `TIMER_STARTUP_OVERHEAD` 補償已移除） | crates/common/src/live/timer.rs:549-551 |
| ns→μs/ms/s | 整除換算（`get_time` 有 f64 精度損失標註） | crates/core/src/time.rs:214／:221-227 |
| 事件批次排序 | `(ts_event, name)` 双鍵 sort（advance_time 輸出序） | crates/common/src/clock/virtual.rs:129-133 |

## 5. 不變量與陷阱

- 🟡 **「時間不可倒退」有兩套語義**：`advance_time` 是 assert 崩潰（clock/virtual.rs:85-88——`to_time_ns < from_time_ns` 即 panic）；但 `AtomicTime::set_time`（core/time.rs:249）只 assert 非 realtime 模式、**無單調檢查**——Python `Clock.set_time(更早)` 會靜默回撥，之後 `advance_time` 對「回撥後的 from」比較照樣通過。回測中時間回撥的真正防線是引擎按數據 `ts_init` 單調餵入，不是 clock 自身。
- 🟡 **`allow_past` 預設 `true`**（clock/mod.rs:405／:474）：alert 過去→warn＋調 now 立即發火；timer 帶過去 start_time→照舊排程，backtest 單次 `advance_time` 會**補發全部中間事件**（≥1M 事件才 warn，clock/virtual.rs:119-127）。要嚴格拒絕過去須顯式傳 `Some(false)`——aggregator 是刻意的 `Some(true)` 消費者（aggregation.rs:1667）。
- 🟡 **名稱即 identity**：同名 `set_timer`/`set_time_alert` 取代既有 timer（clock/mod.rs:524 `replace_existing_timer`；live 側 `start()` abort 舊 task，live/timer.rs:233-236）。不同組件想共存須命名空間化 timer 名（如 aggregator 的 `timer_name` 帶 bar spec）。
- 🟡 **live cancel 不是即時斷流**：`cancel_timer` abort task，但**已入隊的 fire 仍會 dispatch**（live/timer.rs:195 文檔明言；測試 :1098/:1153 釘住此行為）。且 `LiveClock` expired 條目**惰性清理**——map 條目留著，`timer_exists`/`timer_count` 等 introspection 過濾（live/clock.rs:65 `clear_expired_timers` 只在下次 set/cancel 觸發）。
- 🟢 **回測決定性的正確位置**：clock 層 heap（`ScheduledTimeEvent::cmp` timer.rs:182-190）最終 tie-break 是**隨機 UUID 字串**；決定性來自 backtest accumulator 以 push 順序 monotonic sequence 取代它（accumulator.rs:38-50）。Findings #29「backtest heap tie-break 用 monotonic sequence」屬實但**在 accumulator 層非 clock 層**——改 `ScheduledTimeEvent` 排序不影響回測事件序，改 `cmp_key` 才會。
- 🟢 **LiveClock 時間單例語義**：全進程共用一顆 realtime `AtomicTime`（OnceLock，core/time.rs:53）——CAS 迴圈 `max(now, last+1)`（:325-364）保證跨線程嚴格遞增（最小步進 1ns）且系統時鐘回撥不後退；`VirtualClock` 每顆自帶 static-mode `AtomicTime`（clock/virtual.rs:60）與單例**不互通**——live/backtest 混跑時兩套時間源並存。
- 🟢 **時區不在 clock 層**：`Clock` 無時區參數，讀時一律 UTC UNIX ns（`utc_now` 回 jiff UTC `Timestamp`）；時區換算/bar 對齊（週期起算、DST）全在 aggregation 層（`get_time_bar_start`／`add_n_months`，crates/data/src/aggregation.rs）。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| trait | `Clock`（`set_timer`/`set_timer_ns`/`cancel_timer`/`cancel_timers`/`reset`） | crates/common/src/clock/mod.rs:50／:182／:239／:292／:295／:300 |
| struct | `ClockApi`（用戶面 facade） | crates/common/src/clock/api.rs:44 |
| virtual | `VirtualClock::new`／`advance_time`／`match_handlers` | crates/common/src/clock/virtual.rs:58／:80／:146 |
| virtual | `VirtualClock::set_timer_ns`／`set_time_alert_ns`／`cancel_timer`／`reset` | crates/common/src/clock/virtual.rs:341／:303／:408／:426 |
| virtual 內部 | `advance_timer_from_entry`／`insert_timer`／`scheduled_event`／`compact_timer_queue` | crates/common/src/clock/virtual.rs:164／:158／:198／:194 |
| 驗證 | `validate_and_prepare_timer`／`validate_and_prepare_time_alert`／`replace_existing_timer` | crates/common/src/clock/mod.rs:440／:396／:524 |
| callback | `CallbackRegistry::get_handler`／`register_default_handler` | crates/common/src/clock/mod.rs:373／:338 |
| timer 型 | `VirtualTimer::new`／`advance`／`next`／`cancel` | crates/common/src/timer.rs:431／:479／:508／:490 |
| timer 型 | `TimeEvent`／`ScheduledTimeEvent::cmp`／`TimeEventHandler::run`／`create_valid_interval` | crates/common/src/timer.rs:112／:183／:361／:40 |
| live | `LiveClock::new`／`timestamp_ns`／`set_timer_ns`／`cancel_timer`／`cancel_timers`／`reset` | crates/common/src/live/clock.rs:55／:137／:236／:303／:310／:318 |
| live | `LiveTimer::new`／`start`／`cancel`／`normalize_start_time_ns`／`timer_start_delay` | crates/common/src/live/timer.rs:114／:205／:400／:527／:549 |
| live 送達 | `TimeEventSender`／`try_get_time_event_sender`／`TimeEventMessage::dispatch` | crates/common/src/runner.rs:512／:537／:335 |
| core | `AtomicTime::get_time_ns`／`set_time`／`increment_time`／`time_since_epoch`／`make_realtime`／`make_static` | crates/core/src/time.rs:198／:249／:280／:325／:381／:401 |
| core | `get_atomic_clock_realtime`／`get_atomic_clock_static`／`nanos_since_unix_epoch` | crates/core/src/time.rs:65／:73／:134 |
| accumulator | `TimeEventAccumulator::advance_clock`／`push`／`cmp_key`／`pop_next_at_or_before` | crates/backtest/src/accumulator.rs:96／:85／:44／:120 |
| backtest | `advance_time_impl`／`run_timer_handlers_at`／`advance_clock_on_accumulator`／`set_all_clocks_time` | crates/backtest/src/engine.rs:1673／:1805／:2205／:2219 |
| system | `ClockFactory::for_environment`／`clock`／`create_component_clock` | crates/system/src/clock_factory.rs:60／:69／:75 |
| python | `PyClock`（`Clock`）／`py_new_test`／`py_set_time`／`py_cancel_timer`／`new_live` | crates/common/src/python/clock.rs:50／:57／:92／:340／:371 |
| python | `py_clock`（Actor.clock）／default handler 接 `on_time_event` | crates/common/src/python/actor.rs:1378／:963 |
| 消費端 | `start_timer_internal`（aggregator）／`set_timer_after`（throttler） | crates/data/src/aggregation.rs:1609／crates/common/src/throttler.rs:180 |
