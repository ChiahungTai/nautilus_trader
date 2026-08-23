# Cache 狀態落地機制（mech-5）

> **讀者**：排查「狀態為什麼沒存下來／重啟後 cache 是空的」、或評估「改 cache 模組誰受影響」的人。
> **定位**：callstack-plan mech-5——crates/common cache 的狀態讀寫與落地時機（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[docs/AGENTS.md](../../../docs/AGENTS.md)（三行契約：event store 是 durable authority、cache 是 write-through projection）、[.tours/README.md](../../../.tours/README.md) Findings #9/#10（replay 需 load_state；Redis 寫入非同步）、[docs/concepts/event_sourcing.md](../../../docs/concepts/event_sourcing.md)、[livenode-startup.md](livenode-startup.md)（prepare_cache 所在的完整啟動鏈）。

## 1. 入口總表

| 入口 | 形態 | 觸發 |
|---|---|---|
| `ExecutionEngine::handle_event` | 寫（訂單事件） | venue/emulator 事件進 engine→`Cache::update_order`（場景 1） |
| `ExecutionEngine::add_order_from_init` | 寫（新訂單） | 下單命令→`Cache::add_order`（場景 1 附註） |
| `DataEngine::handle_quote/handle_trade/handle_bar` | 寫（市場資料） | data client 事件→`Cache::add_quote` 等（場景 2） |
| `LiveNode::run` → `prepare_cache` | 安裝＋回填 | live 啟動：factory 建 backing→flush_on_start/load_cache 分岔（場景 4） |
| `NautilusKernel::start_trader` → `Trader::load_state` | 讀回（組件狀態） | `load_state=true` 時還原 actor/strategy state（場景 4） |
| `NautilusKernel::dispose` | 收尾落地 | stop→save state→`Cache::dispose`→`database.close()`（場景 5） |
| `NautilusKernel::start` → `restore_parent_cache` | 替代回填 | event-store replay 路徑（需 `load_state=true`，場景 6） |
| `CacheApi`（actor/strategy 面） | 讀 | 元件程式碼查 order/quote/instrument——owned snapshot 或 borrow |

**環境警語**：
- ⚠ **持久化真相源是 event store，不是 cache backing**（docs/AGENTS.md 三行契約）——cache backing（Redis/Postgres）是投影；「崩潰後 cache 狀態缺」若來自寫入尚在 channel 未落地，屬預期不是 bug。
- ⚠ Redis 寫入經 unbounded channel 送背景 task——**呼叫返回 OK ≠ Redis 已落地**；進程 abort 時 in-flight 命令全丟（見 §5/§6）。
- ⚠ `save_market_data=true` 搭 **Redis backing 每筆市場資料都 bail**（不支援）；搭 Postgres 才真的寫（見場景 2）。
- ⚠ Redis backing 要求 Redis 6.2+（redis/cache.rs:123 doc）。
- ⚠ Postgres backing 連線時檢查 schema 版本——`avg_px/slippage` 非 `numeric` 直接報錯要求 `nautilus database init`（sql/cache.rs:299 `check_schema_migrated`）。

**config 開關面**（`CacheConfig`，crates/common/src/cache/config.rs:36）：`encoding`（Json/MsgPack；SBE/Capnp 對 Redis payload 直接 bail）、`buffer_interval_ms`（None=每命令即時 drain、>0 才累積緩衝）、`flush_on_start`、`save_market_data`、`persist_account_events`、`tick_capacity/bar_capacity`（deque 上限）、`drop_instruments_on_reset`、`use_trader_prefix/use_instance_id`（Redis key 命名）。

## 2. 主 call stack

### 場景 1：訂單事件寫入主路（snapshot-apply-swap＋write-through）

```
handle_event_with_position_application crates/execution/src/engine/mod.rs:2479  # 事件主邏輯：client/venue ID 解析＋leg-fill 特例
└── update_cached_order crates/execution/src/engine/mod.rs:3143  # 呼叫 cache 更新＋封閉單狀態機錯誤容忍
    └── Cache::update_order() crates/common/src/cache/mod.rs:4991  # snapshot-apply-swap：clone→apply→swap 回 canonical cell（:5014-5024）
        ├── OrderAny::apply() crates/model/src/orders/mod.rs:806  # 事件狀態機轉移——fail 時快照作廢、正本不動
        └── Cache::refresh_order() crates/common/src/cache/mod.rs:5033  # 全二級索引刷新＋write-through DB
            ├── Cache::add_venue_order_id() crates/common/src/cache/mod.rs:4423  # venue↔client 反查索引＋DB index（ownership 衝突回 Err）
            └── RedisCacheDatabaseAdapter::update_order() crates/infrastructure/src/redis/cache.rs:1808  # 落地邊界——展開於場景 3
```

（入口 `ExecutionEngine::handle_event`（engine/mod.rs:2475）是兩行 forwarder。新訂單路徑同構：`add_order_from_init`（engine/mod.rs:2299）→ `Cache::add_order`（mod.rs:4494）——記憶體先建滿索引，`database.add_order`（redis :1623）以 `replace_list`（DEL＋RPUSH Initialized 事件）落地；order snapshot 持久化是註解掉的 TODO（mod.rs:4604-4607）。查詢面：actor 走 `CacheApi::order`（mod.rs:402）→ `Cache::order_owned`（:6215）拿 owned snapshot；Rust 原生碼偏好 `Cache::order_ref`（:6151，`OrderRef` 綁 borrow scope）、`Cache::quote`（:7451，deque front）。）

### 場景 2：市場資料寫入（add 家族與 save_market_data gate）

```
DataEngine::handle_quote() crates/data/src/engine/mod.rs:2537  # quote 入口：cache 寫→synthetic 衍生→msgbus 發布
└── Cache::add_quote() crates/common/src/cache/mod.rs:4123  # save_market_data gate→記憶體 BoundedVecDeque push_front（capacity 截斷）
    ├── RedisCacheDatabaseAdapter::add_quote() crates/infrastructure/src/redis/cache.rs:1710  # Redis backing：一律 bail「not supported」
    └── PostgresCacheDatabase::add_quote() crates/infrastructure/src/sql/cache.rs:898  # Postgres backing：AddQuote 查詢入 channel（支援）
```

（`handle_trade`（engine/mod.rs:2551）/`handle_bar`（:2698）同構；DataEngine 對 add 失敗只 `log_error_on_cache_insert` 續行——Redis＋save_market_data=true 的組合是「開了開關但永遠沒存」的 log-error-not-crash。）

### 場景 3：Redis backing 寫入鏈（buffered 語意與 flush 時點）

```
RedisCacheDatabaseAdapter::update_order() crates/infrastructure/src/redis/cache.rs:1808  # trait 進入點：序列化→UpdateOrder 命令
├── DatabaseQueries::serialize_payload() crates/infrastructure/src/redis/queries.rs:77  # JSON/MsgPack 序列化（時間戳轉換；SBE/Capnp bail）
└── process_commands crates/infrastructure/src/redis/cache.rs:651  # 背景 WRITE task（channel 對岸）：buffer＋flush_timer select 迴圈
    ├── handle_command crates/infrastructure/src/redis/cache.rs:710  # buffer_interval=0 即時 drain；Close/Flush 是僅有的同步回覆分支
    ├── drain_buffer crates/infrastructure/src/redis/cache.rs:771  # 命令→atomic pipeline 組裝（Insert/Update/Delete/ReplaceList）
    │   ├── insert crates/infrastructure/src/redis/cache.rs:935  # collection 分派→SET/SADD/HSET/RPUSH（:975-:989）
    │   └── update_order_event_log crates/infrastructure/src/redis/cache.rs:887  # UpdateOrder 專路：LRANGE 全歷史→重建→索引更新（非 pipeline）
    └── flush_pending_pipeline crates/infrastructure/src/redis/cache.rs:869  # pipeline.query_async——真正打 Redis 的那一行
```

（channel 邊界：adapter 方法只 `tx.send(DatabaseCommand)` 即返回（:1817-1820；`RedisCacheDatabase::insert` :490）——寫入非同步、fire-and-forget。`buffer_interval_ms=None`（預設）時 `handle_command` 每命令立即 `drain_buffer`（:748-750），不累積；`>0` 才進 VecDeque 等定時器。Postgres backing 同構：`process_commands`（sql/cache.rs:244）但 buffer_interval 硬編碼 0（:255-256 TODO）。）

### 場景 4：啟動回填（load_state 從 backing 重建）

```
LiveNode::run() crates/live/src/node/mod.rs:912  # live 啟動序列——cache 準備在 kernel start 之前
├── prepare_cache crates/live/src/node/mod.rs:1778  # backing 安裝＋flush_on_start/load_cache 兩分岔
│   ├── install_cache_database crates/live/src/node/mod.rs:1812  # factory.create 進 async runtime 才開連線；成功才清 factory（可重試）
│   │   └── RedisCacheConfig::create() crates/infrastructure/src/redis/cache.rs:1287  # CacheDatabaseFactory impl：READ conn＋spawn 背景 task
│   ├── Cache::flush_db() crates/common/src/cache/mod.rs:3941  # flush_on_start=true 分支——清 backing 後直接返回（不載入）
│   │   └── RedisCacheDatabase::flushdb_sync() crates/infrastructure/src/redis/cache.rs:413  # Flush 命令→drain buffer＋FLUSHDB→阻塞等回覆
│   └── ExecutionEngine::load_cache() crates/execution/src/engine/mod.rs:991  # exec_engine.load_cache=true 分支
│       ├── Cache::cache_general() crates/common/src/cache/mod.rs:2306  # db.load()→general entries 重建
│       ├── Cache::cache_all() crates/common/src/cache/mod.rs:2324  # db.load_all()→五核心 map＋order/position/client index
│       │   └── RedisCacheDatabaseAdapter::load_all() crates/infrastructure/src/redis/cache.rs:1310  # try_join! 並行載入八集合（READ conn）
│       ├── Cache::build_index() crates/common/src/cache/mod.rs:2518  # 從載入物件重建全部二級索引
│       └── Cache::check_integrity() crates/common/src/cache/mod.rs:2881  # 一致性驗證——發現錯誤記 log 不 abort
└── NautilusKernel::start_trader() crates/system/src/kernel.rs:752  # 啟動後段：無 backing 時 load/save 警告（:758）
    └── Trader::load_state() crates/system/src/trader.rs:1848  # 註冊序遍歷 actor/strategy——空狀態跳過 callback
        └── Cache::load_actor_state() crates/common/src/cache/mod.rs:2767  # database.load_actor→decode 還原 bytes map
            └── RedisCacheDatabaseAdapter::load_actor() crates/infrastructure/src/redis/cache.rs:1541  # READ conn 直讀＋deserialize_payload
```

### 場景 5：收尾落地（dispose 鏈——buffer 的最後 flush 點）

```
NautilusKernel::dispose() crates/system/src/kernel.rs:925  # 收尾總入口：stop→save→依序 dispose 引擎與 cache（:977）
├── save_trader_state crates/system/src/kernel.rs:870  # state_save_armed 一次性消費（mem::take）
│   └── Trader::save_state() crates/system/src/trader.rs:1901  # 註冊序遍歷 save callback——錯誤彙總不短路
│       └── Cache::update_actor_state() crates/common/src/cache/mod.rs:2801  # encode bytes map→database.update_actor
│           └── RedisCacheDatabaseAdapter::update_actor() crates/infrastructure/src/redis/cache.rs:1783  # key=actors:<id>:state
│               └── RedisCacheDatabaseAdapter::update_state() crates/infrastructure/src/redis/cache.rs:1275  # map 序列化→insert 命令入 channel
└── Cache::dispose() crates/common/src/cache/mod.rs:3928  # reset 記憶體→database.close()
    └── RedisCacheDatabaseAdapter::close() crates/infrastructure/src/redis/cache.rs:1301  # trait 轉接
        └── RedisCacheDatabase::close() crates/infrastructure/src/redis/cache.rs:371  # 送 Close 命令→blocking_recv 等背景 task 結束
            └── handle_command crates/infrastructure/src/redis/cache.rs:710  # Close 分支：drain 殘餘 buffer 後 break——最後的 flush 點
```

### 場景 6：event-store 回放回填（durable authority 對照組）

```
NautilusKernel::start() crates/system/src/kernel.rs:651  # load_state=true 且 event store 在場：先還原再 open 新 run
└── EventStoreLifecycle::restore_parent_cache() crates/event_store/src/kernel.rs:613  # replay_from_run_id／parent_run_id 二源擇一
    └── restore_cache_from_sealed_run crates/event_store/src/replay.rs:921  # 開 sealed run→驗 snapshot anchor
        └── restore_cache_snapshot_and_replay_tail crates/event_store/src/replay.rs:752  # snapshot blob 還原＋tail 事件重放進 cache
            └── restore_cache_snapshot_blob crates/event_store/src/replay.rs:1200  # blob decode＋雜湊驗證後套進 Cache
```

（kernel 面 trait seam 是 `KernelEventStore::restore_parent_cache`（crates/system/src/event_store.rs:77），實作轉接在 crates/event_store/src/kernel.rs:1340；replay 分枝會短路整個 engines/clients/trader 啟動（kernel.rs:689-696）。）

## 3. 分層敘事

- **記憶體層（真相的單一寫入點）**：`Cache`（mod.rs:2166）持有全部 domain map＋`CacheIndex`；orders/positions/accounts 是 `SharedCell`（RefCell 語意），其余是 plain map 或 `BoundedVecDeque`。訂單更新的 **snapshot-apply-swap 協議**（mod.rs:5011-5024 註解明言）：先 clone cell 內容成快照、`OrderAny::apply` 套事件、成功才 `*cell.borrow_mut() = snapshot` 換回——apply 失敗（非法狀態轉移）時 canonical 正本不動，後續 `refresh_order` 才刷新 open/closed/inflight/emulated 等 index 並 write-through DB。swap 的單位是整顆 order，不是欄位。
- **engine 層（誰寫 cache）**：ExecutionEngine 是訂單/倉位/帳戶狀態的唯一寫入者（`handle_event` 家族→`update_order`/`update_position`；`update_position` 內部同樣先套用再 `database.update_position`，mod.rs:5129）；DataEngine 是市場資料寫入者（`handle_quote` 等→`add_*`→deque）。元件（actor/strategy）拿到的是 `CacheView`/`CacheApi`——讀取面（owned snapshot 或 lifetime borrow），寫入面被 `&mut Cache` 收在引擎側。
- **adapter trait 層**：`CacheDatabaseAdapter`（database.rs:77）是 cache 與 backing 的唯一介面——`add_*/update_*/load_*/close/flush/snapshot_*` 全家。cache 端所有寫入都過 `if let Some(database) = &mut self.database` gate；market data 家族多一層 `config.save_market_data` gate（mod.rs:4125）。無 backing 時這些分支整個跳過——記憶體行為不變。
- **Redis backing 層（雙連線＋背景寫 task）**：`RedisCacheDatabase::new`（redis/cache.rs:326）建 READ 連線（同步查詢用）＋unbounded channel＋spawn `process_commands` 在 Nautilus runtime。所有寫操作只 `tx.send` 即返回——**寫入是非同步的**。`buffer_interval_ms` 決定累積語意：0（預設 None）＝每命令立即 `drain_buffer`；>0＝進 VecDeque 等 timer。`UpdateOrder` 是特路：不走 pipeline，先 LRANGE 讀回該訂單全部歷史事件、重建 `OrderAny`、再更新索引（`update_order_event_log` :887）。
- **flush 時點全表**：①`Close` 命令（dispose 鏈，drain 殘餘 buffer 後收 task）②`Flush` 命令（`flushdb_sync`——drain＋FLUSHDB＋阻塞回覆）③timer（僅 buffer_interval>0）④即時（buffer_interval=0 的每命令）。**crash 不在其中**——進程 abort 時 channel 內與 buffer 內的命令直接消失，這就是「返回 OK 但重啟後沒有」的窗口。
- **啟動回填層**：live 啟動時 `prepare_cache` 先 `install_cache_database`（刻意延到 async runtime 內開連線；成功才清 factory——啟動失敗重跑不會靜默失去 backing）。三個 config 決定行為：`flush_on_start`＝清 backing 並短路（不載入）；`exec_engine.load_cache`＝從 backing 重建（general→五核心 map→索引→integrity 檢查）；kernel `load_state`＝還原 actor/strategy 組件狀態（bytes map→decode→component callback）。三者獨立——flush_on_start 開著時 load_cache 分支根本不會執行（node/mod.rs:1786-1794）。
- **event-store 對照層**：replay 路徑完全不碰 backing DB——`restore_parent_cache` 從 sealed run 的 snapshot blob＋tail 事件直接重建記憶體 cache（replay.rs:752）。對照三行契約：**event store 才是 durable authority**；Redis/Postgres backing 是給「跨重啟的熱狀態投影」與運維查詢用，不是恢復保證。replay 需 `load_state=true` 且會短路正常啟動（kernel.rs:664-696）。
- **Postgres backing 差異**：同構的 channel＋背景 task＋buffer（sql/cache.rs:244），但 buffer_interval 硬編碼 0（TODO 待 expose config）；支援 market data 寫入（add_quote 等）；`add_order_book` 是 `todo!()`（:893）——save_market_data＋order book＋Postgres 會 panic；連線時 fail-fast 檢 schema 的 numeric 精度（:299）。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| OrderEventAny→bytes | serde JSON 值→Json/MsgPack 編碼（時間戳 iso 轉換；SBE/Capnp bail） | crates/infrastructure/src/redis/queries.rs:77（呼叫點 redis/cache.rs:1811） |
| AccountState→bytes | account.last_event 序列化（無事件即 Err） | crates/infrastructure/src/redis/cache.rs:1228 |
| Position→bytes | position.last_event（OrderFilled）序列化 | crates/infrastructure/src/redis/cache.rs:1241 |
| actor/strategy state→bytes | `IndexMap<String,Vec<u8>>`→`AHashMap<String,Bytes>`→serde map | crates/common/src/cache/mod.rs:2835＋redis/cache.rs:1275 |
| bytes→Redis ops | collection 前綴分派→SET/SADD/HSET/RPUSH/DEL（atomic pipeline） | crates/infrastructure/src/redis/cache.rs:935-994 |
| Redis list→OrderAny | LRANGE 全歷史→逐事件 deserialize→`from_events` 重建→索引 pipeline | crates/infrastructure/src/redis/cache.rs:887 |
| bytes→domain（讀回） | deserialize_payload→serde_json::from_value 型別落位 | crates/infrastructure/src/redis/queries.rs:108 |
| backing→記憶體 | CacheMap→SharedCell 包裝（accounts/orders/positions）＋index 重建 | crates/common/src/cache/mod.rs:2324-2358 |
| event-store blob→cache | snapshot blob decode＋雜湊驗證＋tail 重放 | crates/event_store/src/replay.rs:1200、:752 |

## 5. 不變量與陷阱

- 🟡 **「dispose 才 flush」是不精確的簡稱——精確語意是三段**（Findings #10 校正）：①寫入永遠非同步（unbounded channel fire-and-forget，返回 OK ≠ 落地）；②累積緩衝只在 `buffer_interval_ms>0`（預設 None=每命令即時 drain，但仍在背景 task）；③dispose 的 Close 命令 drain 殘餘 buffer 並**阻塞等 task 結束**（redis/cache.rs:371-395）——是唯一保證「回來時已落地」的路徑。crash 在任何時點都丟 in-flight。
- 🟡 **Redis＋`save_market_data=true`＝每筆市場資料 bail**（redis/cache.rs:1710-1724 五個方法全 bail）——DataEngine 只 log error 續行（data/src/engine/mod.rs:2538-2540）：不是 crash、不是存了，是「永遠沒存」。要存市場資料只能 Postgres backing。
- 🟡 **`update_order_event_log` 每事件 LRANGE 全歷史讀回重建**（redis/cache.rs:896-930）——寫入複雜度隨事件數線性成長，整個 session 的訂單寫入是 O(events²) 級累積；長 session 慢日誌出現在 Redis 端不是 cache 端。
- 🟡 **order snapshot 持久化未接線**——`add_order`/`refresh_order` 的 `snapshot_orders` 分支是註解掉的 TODO（mod.rs:4604-4607、:5105-5108）；Redis 保存的是 append-only 事件列表（靠 `update_order_event_log` 讀回重建），不是快照。position snapshot 有接（fill_voids 路徑走 `add_position_snapshot`，redis/cache.rs:1830）。
- 🟡 **`flush_on_start` 短路 `load_cache`**（node/mod.rs:1786-1794）——flush 之後直接 `return Ok(())`，exec_engine.load_cache 分支不執行。兩旗標同開時行為是「清空不載入」，不是「清空再載入」。
- 🟡 **`persist_account_events` 無 Rust 消費端**——rg 全 crates 僅 config 定義與 Python getter（crates/common/src/python/cache.rs:1399）；Rust 寫路徑的 `update_account` 無此 gate。設了它在 Rust 路徑不行為。
- 🟡 **Postgres `add_order_book` 是 `todo!()`**（sql/cache.rs:893）——save_market_data＋order book＋Postgres 組合直接 panic。
- 🟢 **snapshot-apply-swap 的失敗原子性**（mod.rs:5011-5024）：apply 失敗時 canonical cell 不動、索引不刷、DB 不寫——記憶體與落地不會出現「半套用」狀態。
- 🟢 **無 backing 時優雅 no-op**：`load_state`/`save_state` 開頭 `has_backing` gate（trader.rs:1857/:1910）＋kernel 警告（kernel.rs:758-761）——不會誤觸 callback。
- 🟢 **install_cache_database 成功才清 factory**（node/mod.rs:1819-1826）——啟動失敗可重試，不會靜默變成無 backing 運行。
- 🟢 **Postgres schema fail-fast**（sql/cache.rs:294-322 註解明言動機）：numeric 精度 mismatch 直接報錯——杜絕「寫入靜默截斷、讀取退化 None」雙向靜默。
- 🟢 **drain_buffer 原子 pipeline**（redis/cache.rs:777-778 `pipe.atomic()`）——同一批命令 MULTI/EXEC 落地，部分套用窗口最小化。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| cache 核心 | `Cache`（struct）／`Cache::new`／`set_database`／`has_backing` | crates/common/src/cache/mod.rs:2166／:2245／:2293／:2756 |
| 寫入（update 家族） | `Cache::update_order`／`refresh_order`／`update_position`／`update_account_state` | crates/common/src/cache/mod.rs:4991／:5033／:5129／:4948 |
| 寫入（add 家族） | `Cache::add_order`／`add_position`／`add_quote`／`add_instrument`／`add_account` | crates/common/src/cache/mod.rs:4494／:4761／:4123／:4361／:4400 |
| 讀取面 | `CacheApi::order`／`Cache::order_owned`／`Cache::order_ref`／`Cache::quote`／`Cache::instrument` | crates/common/src/cache/mod.rs:402／:6215／:6151／:7451／:7825 |
| 組件狀態 | `Cache::update_actor_state`／`load_actor_state`／`update_strategy_state`／`load_strategy_state` | crates/common/src/cache/mod.rs:2801／:2767／:2817／:2785 |
| 生命週期 | `Cache::reset`／`dispose`／`flush_db`／`cache_general`／`cache_all`／`build_index`／`check_integrity` | crates/common/src/cache/mod.rs:3884／:3928／:3941／:2306／:2324／:2518／:2881 |
| adapter trait | `CacheDatabaseAdapter`／`CacheDatabaseFactory`／`CacheMap` | crates/common/src/cache/database.rs:77／:62／:46 |
| config | `CacheConfig` | crates/common/src/cache/config.rs:36 |
| Redis backing | `RedisCacheDatabase::new`／`close`／`flushdb_sync`／`insert` | crates/infrastructure/src/redis/cache.rs:326／:371／:413／:490 |
| Redis 背景 task | `process_commands`／`handle_command`／`drain_buffer`／`flush_pending_pipeline`／`update_order_event_log` | crates/infrastructure/src/redis/cache.rs:651／:710／:771／:869／:887 |
| Redis adapter | `RedisCacheDatabaseAdapter`（create/close/flush/load_all/update_order/update_actor/load_actor） | crates/infrastructure/src/redis/cache.rs:1202／:1287／:1301／:1306／:1310／:1808／:1783／:1541 |
| Redis 序列化 | `DatabaseQueries::serialize_payload`／`deserialize_payload` | crates/infrastructure/src/redis/queries.rs:77／:108 |
| SQL backing | `PostgresCacheConfig::create`／`PostgresCacheDatabase::connect`／`process_commands`／`add_quote`／`check_schema_migrated` | crates/infrastructure/src/sql/cache.rs:157／:221／:244／:898／:299 |
| 寫入者（exec） | `ExecutionEngine::handle_event`／`handle_event_with_position_application`／`update_cached_order`／`add_order_from_init`／`load_cache` | crates/execution/src/engine/mod.rs:2475／:2479／:3143／:2299／:991 |
| 寫入者（data） | `DataEngine::handle_quote`／`handle_trade`／`handle_bar` | crates/data/src/engine/mod.rs:2537／:2551／:2698 |
| kernel | `NautilusKernel::start`／`start_trader`／`save_trader_state`／`dispose`／`initialize_cache` | crates/system/src/kernel.rs:651／:752／:870／:925／:414 |
| trader | `Trader::load_state`／`Trader::save_state` | crates/system/src/trader.rs:1848／:1901 |
| live node | `LiveNode::run`／`prepare_cache`／`install_cache_database` | crates/live/src/node/mod.rs:912／:1778／:1812 |
| event store | `KernelEventStore::restore_parent_cache`（trait）／`EventStoreLifecycle::restore_parent_cache`／`restore_cache_from_sealed_run`／`restore_cache_snapshot_and_replay_tail` | crates/system/src/event_store.rs:77／crates/event_store/src/kernel.rs:613／crates/event_store/src/replay.rs:921／:752 |
