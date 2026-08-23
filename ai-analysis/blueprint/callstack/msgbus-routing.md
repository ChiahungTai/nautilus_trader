# MessageBus 路由機制（mech-2）

> **讀者**：排查「訊息為何沒送到」（自訂 bar type 收不到、跨語言訂閱失效）、或評估「改 msgbus 誰受影響」的人。
> **定位**：callstack-plan mech-2——typed vs Any 雙軌混用靜默丟訊的機制（[plan](../callstack-plan.md)；.tours Findings #7）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[crates/AGENTS.md](../../../crates/AGENTS.md)（common＝actor/msgbus/cache 地基）、[crates/common/AGENTS.md](../../../crates/common/AGENTS.md)、[.tours/README.md](../../../.tours/README.md) Findings #7。

## 1. 入口總表

訊息走哪條軌由 **API 函式名**決定（typed `publish_quote`/`publish_bar`/... vs Any `publish_any`），同一 topic 字串在兩軌是兩個平行的世界。

| 入口 | 軌 | 觸發 |
|---|---|---|
| `publish_quote`/`publish_trade`/`publish_bar` 等 typed API | typed | DataEngine pipeline（crates/data/src/engine/mod.rs:2834/:2846/:2861）、aggregator 產出（同檔 :5426）、OrderEmulator（crates/execution/src/order_emulator/emulator.rs:2403/:2441） |
| `publish_any` | Any | Python `bus.publish()`、custom data |
| Actor `subscribe_bars`/`subscribe_quotes`（trait） | typed | 策略/actor 呼叫（crates/common/src/actor/data_actor.rs:1697） |
| DataEngine aggregator 來源訂閱 | typed（quotes/trades 帶 `BAR_AGGREGATOR_PRIORITY`） | engine/mod.rs:3278/:4948 |
| Python `bus.subscribe()` | Any | crates/common/src/python/msgbus.rs:668 |
| `send_data_command`（typed endpoint） | typed | Actor→`DataEngine.queue_execute`（data_actor.rs:3861） |
| `send_any`（Any endpoint） | Any | Python `bus.send()`、`DataEngine.process` 多型入口（engine/mod.rs:317） |

**環境警語**：
- ⚠ 排查「沒收到訊息」第一問：**publish 端與 subscribe 端是否同軌**——`subscribe_any`＋`publish_quote` 同 topic 永遠收不到，零 warning（見 §5）。
- ⚠ 自訂（composite）bar type 收不到的常見原因：actor 訂閱一律掛在 `bar_type.standard()` topic（data_actor.rs:1708）——直接以 composite 字串發佈不會遇到訂閱者。
- ⚠ `*` 是**字元級**萬用（跨 `.`），不是 segment 級——無 MQTT `#`/`+` 等價物（見場景 3）。

## 2. 主 call stack

### 場景 1：typed 訂閱鏈（Actor `subscribe_bars` → `TopicRouter`）

```
subscribe_bars crates/common/src/actor/data_actor.rs:1697  # DataActor trait 入口（策略/actor 呼叫）
├── BarType::standard crates/model/src/data/bar.rs:725  # Composite→Standard 萃取；aggregator 以 standard type 發佈
├── get_bars_topic crates/common/src/msgbus/switchboard.rs:649  # topic 真相源 wrapper：data.bars.{bar_type}
├── TypedHandler::from crates/common/src/actor/data_actor.rs:1710  # 建立送達閉包：actor.handle_bar(bar)＝最終送達點
└── DataActorCore::subscribe_bars crates/common/src/actor/data_actor.rs:4286  # 雙動作：本地訂閱＋發 SubscribeBars command
    ├── add_bar_subscription crates/common/src/actor/data_actor.rs:3121  # duplicate 訂閱 warn 擋下；否則掛入 msgbus
    │   └── subscribe_bars crates/common/src/msgbus/api.rs:358  # typed API——路由進 router_bars
    │       └── TopicRouter::subscribe() crates/common/src/msgbus/typed_router.rs:177  # 去重→排序→清 topic cache
    │           └── TypedSubscription::new() crates/common/src/msgbus/typed_router.rs:55  # identity＝pattern×handler_id（priority 不參與）
    └── send_data_cmd crates/common/src/actor/data_actor.rs:3855  # 點對點 DataCommand → DataEngine（見場景 5）
```

### 場景 2：typed 發佈送達鏈（DataEngine `publish_bar` → handler 送達）

```
process_engine_bar crates/data/src/engine/mod.rs:5405  # bar 序列驗證＋cache 寫入＋發佈共用路徑
├── is_standard crates/model/src/data/bar.rs:695  # debug_assert 用（release 不炸）——bars 必以 standard type 發佈
├── get_bars_topic crates/common/src/msgbus/switchboard.rs:649  # data.bars.{bar_type}——與訂閱側同一 topic 源
└── publish_bar crates/common/src/msgbus/api.rs:1084  # typed 發佈 API（external egress 在 fanout 後）
    └── publish_typed crates/common/src/msgbus/api.rs:1303  # 共用 fanout：tap→TLS buffer→borrow scope 外 dispatch
        └── TopicRouter::fill_matching_handlers crates/common/src/msgbus/typed_router.rs:333  # cache 命中即用；miss 全訂閱比對
            ├── is_matching_backtracking crates/common/src/msgbus/matching.rs:28  # pattern 比對（場景 3 展開）
            └── TypedHandler::handle() crates/common/src/msgbus/typed_handler.rs:73  # Rc<dyn Handler<T>>——&Bar 直達閉包（場景 1 送達點）
```

（`publish_typed` 是全部 typed `publish_*` 共用的 fanout 核——TLS buffer 先取走再 dispatch，支援 re-entrant publish；`handle_bar_pipeline` engine/mod.rs:2849 是 pipeline 變體，多包一層 pipeline topic。）

### 場景 3：Any 軌 topic 訂閱與萬用比對（`*` 字元級）

```
subscribe_any crates/common/src/msgbus/api.rs:243  # Any 軌訂閱（Python／custom 資料走此）
├── Subscription::new() crates/common/src/msgbus/core.rs:156  # identity＝pattern×handler_id；priority 另存
└── is_matching_backtracking crates/common/src/msgbus/matching.rs:28  # late 訂閱：掃既有 topic cache backfill
publish_any crates/common/src/msgbus/api.rs:948  # Any 軌發佈：fanout Any handlers＋CustomData egress
└── fill_matching_any_handlers crates/common/src/msgbus/core.rs:768  # topics cache 命中或全比對
    └── find_topic_matches crates/common/src/msgbus/core.rs:738  # 逐 subscription 比對 topic×pattern
        └── is_matching crates/common/src/msgbus/matching.rs:35  # 無萬用 fast path＝逐字相等
            └── is_matching_greedy crates/common/src/msgbus/matching.rs:47  # two-pointer＋回溯：* ＝ 0+ 任意字元（跨 .）；? ＝ 恰 1 字元
```

### 場景 4：Any 軌分離與 Python 邊界（雙軌混用靜默丟的分岔點）

```
PyMessageBus::py_subscribe() crates/common/src/python/msgbus.rs:668  # Python bus.subscribe() → Any 軌（非 typed router）
├── PyCallableHandler::new() crates/common/src/python/msgbus.rs:317  # Python callable 包裝；id＝repr(callable)
└── subscribe_any crates/common/src/msgbus/api.rs:243  # 落點＝subscriptions/topics（Any 軌資料結構）
PyMessageBus::py_publish() crates/common/src/python/msgbus.rs:694  # Python bus.publish() → Any 軌
├── MStr::<Topic>::topic() crates/common/src/msgbus/mstr.rs:137  # topic 驗證：萬用字元直接 Err
├── PyMessage crates/common/src/python/msgbus.rs:285  # Py<PyAny> 包裝——Any 軌的 Python 載體型別
└── publish_any crates/common/src/msgbus/api.rs:948  # 只掃 topics map；typed router 不在此路徑
    └── PyCallableHandler::handle() crates/common/src/python/msgbus.rs:329  # downcast 非 PyMessage→log error＋訊息丟棄
publish_quote crates/common/src/msgbus/api.rs:1060  # typed 軌對照組：走 router_quotes——永不查 topics map
```

### 場景 5：point-to-point endpoint 管道（typed vs Any endpoint）

```
register_msgbus_handlers crates/data/src/engine/mod.rs:293  # DataEngine 啟動註冊全部 endpoints
├── register_data_command_endpoint crates/common/src/msgbus/api.rs:163  # typed endpoint（ownership）——endpoints_data_commands
│   └── IntoEndpointMap::register() crates/common/src/msgbus/typed_endpoints.rs:179  # 同名 endpoint 覆蓋舊 handler（無 warning）
├── data_engine_queue_execute() crates/common/src/msgbus/switchboard.rs:121  # 靜態 endpoint 名 DataEngine.queue_execute（落點）
└── register_any crates/common/src/msgbus/api.rs:75  # Any endpoint：DataEngine.process 多型入口
send_data_command crates/common/src/msgbus/api.rs:1464  # 訂閱/請求 command 的點對點送達
├── send_endpoint_owned_counted crates/common/src/msgbus/api.rs:1557  # 查 map→tap→handler.handle；缺 endpoint 僅 log error
└── send_any crates/common/src/msgbus/api.rs:1331  # Any 軌對照組：送達前不做任何型別檢查
```

## 3. 分層敘事

- **typed 訂閱層**：actor 呼叫 `subscribe_bars`（trait）→ topic 取 `bar_type.standard()`（Composite 萃取出 standard 規格，data_actor.rs:1707 註解明言「Aggregators publish emitted bars under the standard type」）→ `TopicRouter::subscribe` 入列。去重 key＝pattern×handler_id——同一 handler 重複訂閱被 debug log 擋下，priority 不影響 identity。
- **typed 發佈層**：`process_engine_bar` 是 engine 收 bar 與 aggregator 產出共用的落點——先驗序列、寫 cache、再 `publish_bar`。`publish_typed`（api.rs:1303）為全部 typed publish 共用：tap 先行（durable record 先於任何 handler 副作用）→ 從 TLS buffer 取出 handlers → **borrow scope 結束後才 dispatch**（handler 內可 re-entrant publish，不會 RefCell double-borrow）。`TopicRouter::fill_matching_handlers` 靠 topic_cache（IndexMap topic→訂閱 index）避開重複比對；任何 subscribe/unsubscribe 都清整個 cache。
- **Any 軌層**：`subscriptions`（set）＋`topics`（IndexMap cache）。`publish_any` 走 `fill_matching_any_handlers`——cache miss 時 `find_topic_matches` 全掃＋`delivery_order` 排序（priority 降→pattern 升→handler_id 升，core.rs:169-175）。late 訂閱（`subscribe_any`）會 backfill 進**已 cache** 的 topics（api.rs:263-269）——topic cache 是訂閱名單快取，不是訊息 backlog。
- **靜默丟訊的確切分岔點**（兩處）：
  1. **軌別分岔（最常見）**——`publish_quote` 只呼叫 `router_quotes.fill_matching_handlers`（api.rs:1060-1066），`publish_any` 只呼叫 `fill_matching_any_handlers`（api.rs:957）。typed handler 存在 `router_*` 欄位（core.rs:241-259），Any handler 存在 `topics` map（core.rs:238）——**兩組資料結構零交集**。`subscribe_any("data.quotes.BINANCE.BTCUSDT")` ＋ `publish_quote` 同 topic ⇒ 永遠不相遇，無 runtime 檢查、無 log。core.rs:65-72 設計決策明文：「Publishers and subscribers must use matching APIs. Mixing them causes silent message loss.」
  2. **型別分岔（Any 軌內）**——`DowncastingHandler::handle` downcast 失敗（typed_handler.rs:191-200）、`PyCallableHandler::handle` 收到非 `PyMessage`（python/msgbus.rs:336-341）：log::error 後該訊息對該 handler 丟棄，不炸、不重試。
- **endpoint 層**：typed endpoint 按 type 分 map（`EndpointMap<T>` 借用／`IntoEndpointMap<T>` ownership——commands/reports 走 ownership 零拷貝）；Any endpoint 單一 `endpoints` map。send 缺 endpoint 一律 log::error 返回（api.rs:1347/:1540/:1585）——endpoint 名打錯＝訊息消失在 log 裡。
- **Python 邊界**：`PyMessageBus` 是 Rust thread-local bus 的薄殼——`subscribe`/`publish`/`send` 全部落 Any 軌，Python 物件以 `PyMessage` 包裝通行。Python 想收 typed 軌資料（quotes/bars）必須靠 Rust 端註冊 typed handler 轉發，直接 `bus.subscribe("data.bars...")` 收不到 typed 發佈（軌別分岔）。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| Topic → Pattern | `MStr<Topic>` → `MStr<Pattern>` 無痛轉換（反向不存在——topic 禁萬用） | crates/common/src/msgbus/mstr.rs:122 |
| topic 字串 → `MStr<Topic>` | 空白/萬用驗證——`data.*` 返 Err；`From<&str>` 隱式轉換遇萬用**直接 panic** | crates/common/src/msgbus/mstr.rs:137／:166 |
| `MStr` → bytes | `as_bytes` 進字元級 matcher——無 segment 切分 | crates/common/src/msgbus/matching.rs:29 |
| Composite BarType → topic | `.standard()` 萃取 → `data.bars.{bar_type}` 格式化 | crates/model/src/data/bar.rs:725＋crates/common/src/msgbus/switchboard.rs:397 |
| Python 物件 → Any 軌載體 | `PyMessage(Py<PyAny>)` 包裝——Rust 端 handler 只認此型別 | crates/common/src/python/msgbus.rs:285 |
| Python callable → handler | `PyCallableHandler`（id＝repr）；downcast 失敗 log error 丟棄 | crates/common/src/python/msgbus.rs:299／:329 |
| typed 訊息 → tap 觀測 | `dispatch_tap_publish(&dyn Any)` 先於 handler dispatch | crates/common/src/msgbus/mod.rs:266 |

## 5. 不變量與陷阱

- 🟡 **雙軌分離＝靜默丟訊（本鏈核心）**（core.rs:65-72 明文）：typed publish 只掃 `router_*`、Any publish 只掃 `topics`——跨軌 publish/subscribe 對永不相遇，零 warning。core.rs 模組文件同時給出效能動機（typed dispatch ~10x 快）——雙軌是取捨不是遺漏，防護靠使用者紀律。
- 🟡 **`*` 字元級萬用非 segment 級**（matching.rs:47 greedy 演算法）：`*` 匹配 0+ **任意字元含 `.`**——`data.quotes*` match `data.quotes.BINANCE`（matching.rs:92 test）、`data.*.BINANCE.*` 的 `*` 可吞多個 segment；`?` 恰一字元（`ETH???` 不 match `ETHUSDT`，matching.rs:96）。寫 pattern 時不能套 MQTT 直覺。
- 🟡 **Topic 帶萬用的 Err/panic 分岔**：`MStr::<Topic>::topic("data.*")` 返 Err（mstr.rs:26/:137）；但 `From<&str> for MStr<Topic>` 走 `.expect(FAILED)`（mstr.rs:166）——API 簽名收 `MStr<Topic>` 的函式收到含萬用字串時 panic 而非錯誤返回。
- 🟡 **缺 endpoint／downcast 失敗全部 log 不炸**：`send_any`（api.rs:1347）、`send_endpoint_ref`/`owned`（api.rs:1540/:1585）、`PyCallableHandler`（python/msgbus.rs:336）、`DowncastingHandler`（typed_handler.rs:194）——log::error 後丟訊息；log filter 把 error 濾掉時＝完全靜默。與 system 層 fail-loud 慣例（bail/panic）對比鮮明。
- 🟡 **同名 endpoint 重複註冊＝靜默覆蓋**：`EndpointMap::register` doc 明言「will be replaced」（typed_endpoints.rs:78-80）；`register_any` 是 IndexMap insert 同樣覆蓋（api.rs:75-84）——後註冊者贏，無 warning。
- 🟢 **topic 命名真相源集中在 switchboard**：`define_switchboard!` 表（switchboard.rs:363-430）宣告全部內建 topic 格式（`data.quotes.{venue}.{symbol}`、`data.bars.{bar_type}`、`data.book.deltas.{venue}.{symbol}`...）＋ `define_wrappers!`（:626）產生 free accessor——自訂拼接 topic 字串＝與真相源 drift 的溫床；訂閱側 pattern 務必對 switchboard 產出的格式寫。
- 🟢 **bars 一律以 standard type 發佈/訂閱**：actor 訂閱掛 `.standard()` topic（data_actor.rs:1708）；engine 側 `process_engine_bar` 以 `debug_assert!(bar.bar_type.is_standard(), "bars must be published and cached under the standard bar type")` 釘住（engine/mod.rs:5411-5413）——composite bar type「收不到」的根因與防護點。
- 🟢 **訂閱 identity 保護**：`Subscription` 與 `TypedSubscription` 的 equality 都是 pattern×handler_id（core.rs:178-182、typed_router.rs:84-88）——priority 不參與 identity，重複訂閱被擋（Any 軌 warn、typed 軌 debug）。
- 🟢 **topic cache 失效紀律**：typed subscribe/unsubscribe/remove_handler 一律清整個 cache（typed_router.rs:195/:215/:233——index 位移不能局部修）；Any 訂閱 backfill 進既有 cache topics（api.rs:263-269）——late subscriber 立即收到後續發佈。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| bus 核心 | `MessageBus`（struct：`topics`/`router_*`/`endpoints`/`routers_typed`） | crates/common/src/msgbus/core.rs:227 |
| bus 核心 | `get_message_bus`／`set_message_bus`（thread-local） | crates/common/src/msgbus/mod.rs:209／:199 |
| typed API | `subscribe_quotes`／`subscribe_bars`／`publish_quote`／`publish_bar` | crates/common/src/msgbus/api.rs:334／:358／:1060／:1084 |
| typed 核心 | `publish_typed`（共用 fanout） | crates/common/src/msgbus/api.rs:1303 |
| typed 路由 | `TopicRouter::subscribe`／`fill_matching_handlers`／`publish` | crates/common/src/msgbus/typed_router.rs:177／:333／:275 |
| typed 訂閱 | `TypedSubscription::new`（identity） | crates/common/src/msgbus/typed_router.rs:55 |
| Any API | `subscribe_any`／`publish_any`／`try_publish_any` | crates/common/src/msgbus/api.rs:243／:948／:982 |
| Any 核心 | `Subscription::new`／`find_topic_matches`／`fill_matching_any_handlers` | crates/common/src/msgbus/core.rs:156／:738／:768 |
| 比對 | `is_matching_backtracking`／`is_matching`／`is_matching_greedy` | crates/common/src/msgbus/matching.rs:28／:35／:47 |
| handler | `Handler`（trait）／`TypedHandler`／`ShareableMessageHandler`／`DowncastingHandler` | crates/common/src/msgbus/typed_handler.rs:30／:58／:134／:190 |
| endpoint | `register_any`／`send_any`／`register_data_command_endpoint`／`send_data_command` | crates/common/src/msgbus/api.rs:75／:1331／:163／:1464 |
| endpoint map | `EndpointMap::register`／`IntoEndpointMap::register`／`send_endpoint_owned_counted` | crates/common/src/msgbus/typed_endpoints.rs:80／:179＋api.rs:1557 |
| topic 型別 | `MStr<Pattern|Topic|Endpoint>`／`check_no_wildcards` | crates/common/src/msgbus/mstr.rs:53／:26 |
| topic 源 | `get_bars_topic`（free wrapper）／`define_switchboard!` 表／`data_engine_queue_execute` | crates/common/src/msgbus/switchboard.rs:649／:363／:122 |
| engine 側 | `register_msgbus_handlers`／`handle_bar_pipeline`／`process_engine_bar` | crates/data/src/engine/mod.rs:293／:2849／:5405 |
| actor 側 | `subscribe_bars`（trait）／`add_bar_subscription`／`send_data_cmd` | crates/common/src/actor/data_actor.rs:1697／:3121／:3855 |
| model | `BarType::standard`／`is_standard` | crates/model/src/data/bar.rs:725／:695 |
| Python 邊界 | `PyMessageBus::py_subscribe`／`py_publish`／`PyCallableHandler`／`PyMessage` | crates/common/src/python/msgbus.rs:668／:694／:299／:285 |
