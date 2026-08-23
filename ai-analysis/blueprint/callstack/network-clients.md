# Network clients 限流與重試語意（mech-6）

> **讀者**：排查「HTTP/WS 失敗怎麼處理」「為什麼請求沒重試」「send 回 Ok 但 venue 沒收到」，或評估改 `crates/network` 誰受影響的人。
> **定位**：callstack-plan mech-6——network client 層的限流／重試語意，特別是「下單路徑嚴禁盲目重試」的機制根據（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[.tours/README.md](../../../.tours/README.md) Findings #20（本鏈即其機制展開）、[risk-engine.md](risk-engine.md)（common Throttler 的下單端消費）、[crates/AGENTS.md](../../../crates/AGENTS.md)。

## 1. 入口總表

| 入口 | 形態 | 主要消費端（影響域） |
|---|---|---|
| `HttpClient::new*`（crates/network/src/http/client.rs:64/:94/:120） | HTTP client（reqwest） | bybit／okx／coinbase／kraken（spot+futures）／bitmex／lighter／deribit／derive／architect_ax／polymarket 等 adapter 的 HTTP 層 |
| `WebSocketClient::connect*`（websocket/client.rs:2430/:2550/:2582） | WS client（handler／stream 雙模式） | binance／bybit／okx／coinbase／deribit／derive／dydx／hyperliquid／kraken／lighter／polymarket／bitmex／architect_ax 等資料＋執行 WS |
| `SocketClient`（socket/client.rs:938） | TCP suffix-framed client | coinbase／binance（spot）／derive／polymarket |
| `RetryManager`（retry.rs:126） | **獨立 stateless 積木**——client 不內建 | 同上多數 adapter 的 http client／ws handler 自行接線（如 bybit client.rs:239 建、:565 呼叫） |
| `RateLimiter`（ratelimiter/mod.rs:142） | GCRA 限流——**等待式** | HttpClient／WebSocketClient 建構時注入（可跨 client 共享同一顆） |
| `nautilus_trader.network` Python 模組 | **只剩 `TransportBackend` 一個 enum stub**（python/mod.rs:31） | v1 的 Python network 模組全滅——Python 面無 client 可用 |

**環境警語**：
- ⚠ 「為什麼請求沒重試」＝**設計**：`HttpClient` 內部零 retry 迴圈（見場景 1），重試是 adapter 用 `RetryManager` 顯式包上去的（見場景 6）。
- ⚠ 「send 回 Ok 但 venue 沒收到」＝WS 語意：`send_text` 的 Ok 只代表**寫入 channel 入隊**，不等於送達（client.rs:2983 doc 明言）；重連中 writer 可能 drop。epoch 綁定版失敗**絕不自動 replay**——下單路徑嚴禁盲目重送。
- ⚠ 兩套限流勿混：network `RateLimiter` 是 **GCRA 等待式**（請求排隊等 quota）；common `Throttler` 是 **drop／buffer 式**（超量直接丟或暫存，risk engine 拿它拒單——見 §3）。
- ⚠ Sockudo backend＋`proxy_url` 會 warn 後**靜默 fallback** 走 Tungstenite（client.rs:613-618）——config 以為走 sockudo 實際不是。

## 2. 主 call stack

### 場景 1：HTTP 請求鏈（GCRA 等待式限流 → reqwest 單次執行——無 retry）

```
HttpClient::request() crates/network/src/http/client.rs:199  # 公開請求入口（get/post/patch/delete 全收斂於此）
└── request_with_ustr_keys() crates/network/src/http/client.rs:275  # String keys→Ustr 後的實體路徑
    ├── await_rate_limits() crates/network/src/http/client.rs:292  # 等待式限流：逐一 await 所有共享 limiter 的 keys
    │   └── await_keys_ready() crates/network/src/ratelimiter/mod.rs:262  # 0-2 keys fast path；>2 併發等待
    │       └── until_key_ready() crates/network/src/ratelimiter/mod.rs:245  # check→NotUntil→sleep(wait_time) 迴圈
    │           ├── check_key() crates/network/src/ratelimiter/mod.rs:235  # keyed GCRA 優先，無 key quota 落 default GCRA
    │           │   └── test_and_update() crates/network/src/ratelimiter/gcra.rs:126  # GCRA TAT 比較：t0<earliest 拒絕，否則前進 TAT
    │           │       └── measure_and_replace() crates/network/src/ratelimiter/mod.rs:116  # state store 原子更新（CAS 重試）
    │           └── wait_time_from() crates/network/src/ratelimiter/gcra.rs:77  # 拒絕時計算最早可送時間（等待的長度）
    └── send_request() crates/network/src/http/client.rs:402  # 進 InnerHttpClient（URL redaction wrapper 在 :429 轉發）
        └── send_request_internal() crates/network/src/http/client.rs:479  # reqwest 組裝＋execute——單次執行，無 retry 迴圈
            └── to_response_internal() crates/network/src/http/client.rs:562  # reqwest Response→HttpResponse（只保留配置的 header keys）
                └── read_body_capped() crates/network/src/http/client.rs:609  # 100 MiB 上限流式讀 body（Content-Length 超額先擋）
```

### 場景 2：WS 連線建立（handler mode——adapter 共享 limiter 版入口）

```
WebSocketClient::connect_with_rate_limiter() crates/network/src/websocket/client.rs:2550  # 注入外部 Arc<RateLimiter>——data/execution 共享單一 quota 桶
└── connect_with_handler() crates/network/src/websocket/client.rs:2645  # 共用建立路徑：inner 建好後 spawn controller
    ├── connect_url_with_handler() crates/network/src/websocket/client.rs:419  # config 驗證（零值即 InvalidInput）＋ExponentialBackoff 建構＋首連（dial 有界）
    │   ├── connect_with_server() crates/network/src/websocket/client.rs:604  # backend 分派（Tungstenite/Sockudo）；proxy 只支援 HTTP CONNECT
    │   ├── spawn_message_handler_task() crates/network/src/websocket/client.rs:1249  # reader 迴圈：訊息以 connection_epoch 餵 handler；idle/heartbeat 逾時即斷
    │   └── spawn_write_task() crates/network/src/websocket/client.rs:1535  # writer 迴圈：WriterCommand 分派＋replay buffer＋寫入 5s 逾時
    └── spawn_controller_task() crates/network/src/websocket/client.rs:3158  # 生命週期編排：死連偵測→重連→backoff→max attempts（見場景 3）
```

### 場景 3：WS 斷線重連與 replay buffer（controller 編排 × writer 重放）

```
spawn_controller_task() crates/network/src/websocket/client.rs:3158  # controller 主迴圈：Active 但 !is_alive → 轉 Reconnect
├── request_reconnect() crates/network/src/mode.rs:95  # CAS Active→Reconnect——teardown 競態時不復活 client
├── next_duration() crates/network/src/backoff.rs:97  # 指數退避＋jitter；immediate-first 讓首次重連零延遲
└── reconnect_with_outcome() crates/network/src/websocket/client.rs:1094  # 重連主體：三個 abort 點都在 disconnect 競態檢查
    ├── connect_with_server() crates/network/src/websocket/client.rs:604  # 建新連線（reconnect_timeout 有界；writer 經 Update 指令換 socket、epoch+1）
    └── complete_reconnect_with_sink() crates/network/src/mode.rs:197  # CAS Reconnect→Active；成功後 handler 收 RECONNECTED sentinel（帶新 epoch）
spawn_write_task() crates/network/src/websocket/client.rs:1535  # writer 側的兩個重放關鍵分支
├── buffer_for_replay() crates/network/src/websocket/client.rs:1417  # Reconnect 期間 Send 進 buffer（control frame 一律丟——Pong 屬於原連線）
└── drain_reconnect_buffer() crates/network/src/websocket/client.rs:1434  # Active 後重放：auth gate——Authenticated 放行／Failed 全棄／未定等待
```

### 場景 4：WS send 雙語意（普通版會 replay；epoch 綁定版絕不 replay）

```
WebSocketClient::send_text() crates/network/src/websocket/client.rs:2991  # 普通版：Ok＝入隊≠送達；重連中進 replay buffer 由新連線重放
├── check_not_terminal() crates/network/src/websocket/client.rs:2833  # Disconnect/Closed 單次 atomic load 快速失敗（SendError::Closed）
├── await_rate_limit_or_closed() crates/network/src/websocket/client.rs:2841  # GCRA 限流等待與終態中止 select 競速（100ms 輪詢 fallback）
│   └── await_keys_ready() crates/network/src/ratelimiter/mod.rs:262  # 與 HTTP 同一顆等待式 limiter 積木
└── wait_for_active() crates/network/src/websocket/client.rs:2871  # 等 Reconnect→Active；逾時=SendError::Timeout（沒開始寫）
WebSocketClient::send_text_on_connection() crates/network/src/websocket/client.rs:3020  # epoch 綁定版：ownership-bound——失敗回報 caller、永不 replay（oneshot 收 writer 執行結果）
└── spawn_write_task() crates/network/src/websocket/client.rs:1535  # SendOnConnection 分支（:1733 起）：epoch 不符→ConnectionChanged；寫入 5s 逾時→WriteTimeout（送達未定）
```

### 場景 5：TLS 邊界（socket client 的 rustls 包裹與 certs dir 載入）

```
tcp_tls() crates/network/src/tls.rs:33  # socket client TLS 包裹入口（socket/client.rs:347 消費）；WS tungstenite 路徑的 TLS 在其 connector 內
└── wrap_stream() crates/network/src/tls.rs:48  # Mode::Plain 直通；Mode::Tls→rustls TlsConnector 握手（ServerName 驗證）
create_tls_config_from_certs_dir() crates/network/src/tls.rs:87  # certs 目錄→rustls ClientConfig：webpki roots＋排序後首把 private key＋可選 client auth
└── load_private_key() crates/network/src/tls.rs:186  # PEM key 載入（combined PEM 同檔含 cert 會繼續往下掃）
```

### 場景 6：RetryManager 積木與 adapter 顯式接線（以 bybit／derive 為例）

```
RetryManager::execute_with_retry_with_cancel() crates/network/src/retry.rs:469  # adapter 最常用 wrapper：可取消（斷線即停）
└── execute_with_retry_inner() crates/network/src/retry.rs:170  # 取消點三處：attempt 前／執行中 select／退避 sleep 中
    └── execute_with_retry_inner_delay() crates/network/src/retry.rs:193  # 核心 loop：per-attempt timeout→should_retry→max_retries→backoff→max_elapsed 預算
        └── next_duration() crates/network/src/backoff.rs:97  # 與 WS reconnect 同一顆 ExponentialBackoff 積木（jitter 用 rand——dst-ok 註解明示）
send_request() crates/adapters/bybit/src/http/client.rs:429  # HTTP 消費端範式：閉包包 HttpClient 呼叫＋should_retry 只認網路錯/429/5xx（:545）
dispatch_request() crates/adapters/derive/src/websocket/handler.rs:289  # WS 消費端範式：epoch 不符即回錯不送（:315），private/ 另查 auth epoch
```

（`should_retry` 是閉包不是函式符號——bybit client.rs:545-551 只對 `NetworkError`／429／≥500 重試，其餘（含 venue 邏輯錯）直接把原錯誤還給 caller；`RetryError::Canceled` 在 bybit 映射為「斷線中」語意。）

## 3. 分層敘事

- **HTTP 層（無 retry）**：`HttpClient` 是薄殼——限流等待（`await_rate_limits`）＋reqwest 單次執行＋回應裝配。整條路徑沒有任何 retry 迴圈；逾時（`timeout_secs`）、連線失敗、4xx/5xx 都只是**一次**的結果。回應 side 的防護：只保留建構時指定的 response header keys、body 超過 100 MiB 在串流中途拒絕（不是讀完再檢查）。URL 可攜帶憑證的端點走 `request_with_url_redacted`（client.rs:223）——錯誤與 trace log 剝除 URL。
- **限流層（GCRA 等待式）**：`RateLimiter` 是 governor 衍生的 keyed GCRA——每個 key 一份 TAT（theoretical arrival time）狀態，`DashMap`＋`AtomicU64` CAS 維護。核心語意是**等待**：`until_key_ready` 拿到 `NotUntil` 後睡 `wait_time_from` 再試，直到通過才放行——請求不會被丟掉，只會延遲。多 limiter 共享（`new_with_rate_limiters`）讓 per-IP 與 per-account quota 同時約束一個請求。`Quota` 建構子（per_second/per_minute/per_hour/with_period＋allow_burst）決定 burst 容量。
- **對照：common Throttler（drop／buffer 式）**：`crates/common/src/throttler.rs:124` 的 `Throttler` 超量時**丟訊息**（drop mode 有 `output_drop` callback）或**暫存**（buffer mode 靠 msgbus timer callback 瀝乾）——絕不異步等待 caller。它的下單端消費者是 risk engine（engine/mod.rs:102 `throttled_submit`，`Some(failure_handler)`＝超量直接走拒單處理）。**同一個「限流」字眼，network 是排隊、common 是拒絕——接錯顆語意全反**。
- **WS 生命週期層**：狀態機 `ConnectionMode`（Active/Reconnect/Disconnect/Closed，AtomicU8）是所有 task 的協調點，轉移全走 CAS（`request_reconnect` 只從 Active、`complete_reconnect` 只從 Reconnect、`request_disconnect` 保留終態 Closed）。handler mode 三 task 分工：read（餵 handler＋idle/heartbeat 逾時偵測）、write（WriterCommand 分派＋replay buffer）、controller（死連偵測＋重連編排＋`RECONNECT_STABILITY_THRESHOLD` 10 秒穩定即重置 backoff）。stream mode（`connect_stream`）把 reader 還給 caller——**自動重連關閉**，斷線直接 Closed，caller 自行重建。
- **WS send 語意層（下單路徑的關鍵）**：普通 `send_text`/`send_bytes` 的 Ok＝**入隊成功**；重連期間 writer 把非 control frame 收進 replay buffer、新連線 Active 後重放（auth gate：已驗放行／失敗全棄／未驗等待）。epoch 綁定版 `send_text_on_connection` 是為**非 idempotent 操作**設計：writer 發現 epoch 已換直接回 `SendError::ConnectionChanged`；寫入開始後 5 秒（`WRITE_TIMEOUT_SECS`）未完成回 `SendError::WriteTimeout`——**送達未定**（error.rs:39 明言 "must not be resent blindly"）。兩種錯都**不進 replay buffer**：caller 拿到確定的失敗再決策（查單補償），不是盲目重發。
- **Retry 積木層**：`RetryManager<E>` 是 stateless、thread-safe 的外掛迴圈——`RetryConfig`（max_retries／backoff／per-attempt timeout／max_elapsed 總預算）＋三個注入點（operation 閉包／`should_retry` 述語／`create_error` 映射）。它對操作內容零知識：要不要重試完全由 adapter 的 `should_retry` 決定（bybit 只認網路錯/429/5xx）。取消（CancellationToken）三點檢查，取消時**丟棄 in-flight future**——retry.rs:162-164 doc 明言非 idempotent 操作的後果未知。現成 preset：`create_http_retry_manager`（retry.rs:503，60s/3min 預算）與 `create_websocket_retry_manager`（retry.rs:522，immediate-first）。
- **TLS 層**：WS 走 tokio-tungstenite 的 rustls（webpki roots）；socket client 顯式走 `tcp_tls`／`create_tls_config_from_certs_dir`（certs 目錄排序載入，deterministic 選 key）。HTTP 走 reqwest 自帶 TLS。三方**不共用**同一個 TLS 初始化路徑——改 TLS policy 要三處各自確認。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| HashMap params → query string | doseq 編碼；既有 query 用 `&` 接、fragment 前插入 | crates/network/src/http/client.rs:673 |
| `Vec<String>` keys → `Vec<Ustr>` | intern 後才進 limiter | crates/network/src/http/client.rs:209 |
| reqwest Response → `HttpResponse` | 只萃取建構時登記的 header keys；status 包 `HttpStatus` | crates/network/src/http/client.rs:562 |
| `reqwest::Error` → `HttpClientError` | redact 模式剝除 URL（憑證不落地） | crates/network/src/http/client.rs:644 |
| GCRA TAT → 等待時長 | `NotUntil::wait_time_from` 給 sleep 長度 | crates/network/src/ratelimiter/gcra.rs:77 |
| String/Vec<u8> → `WriterCommand` | send 語意選擇點：`Send`（可 replay）vs `SendOnConnection`（epoch 綁定） | crates/network/src/websocket/client.rs:2999/:3037 |
| epoch u64 → 失敗分類 | writer 比對 `connection_epoch`：不符=ConnectionChanged；寫逾時=WriteTimeout（送達未定） | crates/network/src/websocket/client.rs:1738-1773 |
| certs dir PEM → rustls `ClientConfig` | webpki roots＋排序首把 key＋可選雙向 auth | crates/network/src/tls.rs:87 |
| 錯誤分類 | `is_connection_drop_io_error`：BrokenPipe/Reset/Aborted/TimedOut/Eof 才算連線死（觸發重連）；InvalidInput 等不觸發 | crates/network/src/error.rs:102 |

## 5. 不變量與陷阱

- 🟡 **HTTP client 零自動 retry**（http/client.rs 全文無 retry 迴圈）：預期「client 會幫我重試」的人會看到錯誤直通。這是設計——`RetryManager` 是獨立積木，需 adapter 顯式接線（bybit client.rs:239/:565 是範式）。好處：should_retry 語意由各 venue adapter 自訂，不會在下單路徑埋下盲目重試。
- 🟡 **WS send 的 Ok ≠ 送達**（client.rs:2983-2985 doc）：入隊後 writer 可能因斷線 drop、可能排隊等重連。把 `send_text` 的 Ok 當「venue 已收到」是經典誤讀——送達回確認只有等 venue 的回應訊息。
- 🟡 **普通 send 會自動 replay——非 idempotent 操作勿用**：重連期間 `Send` 指令進 buffer、新連線上重放（buffer_for_replay client.rs:1417）。對下單類操作，重放＝可能在 venue 換了 session 後再送一次（auth gate 只擋 auth 失敗，不擋「重複下單」）。**下單路徑用 `send_text_on_connection`**（epoch 綁定、失敗回報不重放）——這是「嚴禁盲目重試」的機制落點。
- 🟡 **`WriteTimeout` 與 `Timeout` 是兩種不同意義**（error.rs:33-40）：`Timeout`＝等 Active 等到逾時、**根本沒開始寫**；`WriteTimeout`＝寫入中逾時、**送達未定**（venue 可能收到也可能沒收到）。後者 doc 明言不可當普通 retry 處理——正確動作是查單補償（request-and-confirm），不是重發。
- 🟡 **Sockudo＋proxy 靜默 fallback**（client.rs:613-618）：sockudo 尚不支援 proxy tunnel，帶 `proxy_url` 時 warn 一行後改走 Tungstenite——行為正確但「config 說 A 實走 B」對排查者是隱形分支。SOCKS scheme 的 WS proxy 同樣 warn 後直連（client.rs:677-683）。
- 🟡 **stream mode 無自動重連**（connect_stream client.rs:2299 doc）：reader 在 caller 手上無法替換，斷線即 Closed。從 handler mode 範例改成 stream mode 時，重連責任整個搬到 caller——`reconnect_*` config 欄位被靜默忽略。
- 🟢 **epoch 機制把「哪條連線」變成顯式契約**：每次重連 writer `fetch_add` epoch（client.rs:1670）；進站訊息與 `RECONNECTED` sentinel（lib.rs:113 `__RECONNECTED__`）都帶 epoch；出站可綁定 epoch（SendOnConnection）。消費端範式：derive handler 在 epoch 不符時直接回錯不送（handler.rs:315-322），private/ 操作另驗 auth epoch——「session 已換」不靠猜。
- 🟢 **GCRA 等待式不丟請求**：`until_key_ready` 睡到 quota 恢復才放行（mod.rs:245-256）——誤接到「以為會拒絕」的路徑時，行為是延遲而非失敗。要「超量即拒」的語意是 common `Throttler` 的 drop mode（risk engine 拒單用），兩者不可互換。
- 🟢 **重連編排的競態安全**：`request_reconnect` 只從 Active CAS（mode.rs:95）——writer 偵測死連不會復活正在 teardown 的 client；`complete_reconnect` 敗給 disconnect 時回 Aborted 丟棄新連線（mode.rs:172-194）。重連途中 `Update` writer swap 用 oneshot 同步、epoch 在 swap 內原子遞增。
- 🟢 **replay buffer 的 auth gate**（client.rs:1498-1509）：`Authenticated` 才放行重放、`Failed` 全棄（warn 帶則數）、未定則等待——避免把未驗 session 的訊息打上陌生連線。control frame（Ping/Pong/Close）一律不重放——它們屬於原連線（buffer_for_replay client.rs:1412-1416 註解）。
- 🟢 **有界性無所不在**：dial 有 `reconnect_timeout`（預設 10s——server 收 TCP 不 upgrade 不會 hang）、寫入有 `WRITE_TIMEOUT_SECS` 5s、graceful shutdown 5s、HTTP body 100 MiB 串流截斷、retry 有 `max_elapsed_ms` 總預算。排查 hang 時先對這五個界。
- 🟢 **Python 面只剩 `TransportBackend` enum**（python/mod.rs:31-33）：v1 的 `nautilus_trader.network` HTTP/WS client 模組在 v2 全滅——Python 側只剩選 backend 的 enum stub，client 行為全部在 Rust 層。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| HTTP | `HttpClient`／`InnerHttpClient` | crates/network/src/http/client.rs:52／:390 |
| HTTP | `request`／`request_with_ustr_keys`／`request_with_url_redacted`／`request_with_params` | crates/network/src/http/client.rs:199／:275／:223／:251 |
| HTTP | `await_rate_limits`／`send_request`／`send_request_internal`／`read_body_capped`／`encode_url_params` | crates/network/src/http/client.rs:292／:402／:479／:609／:673 |
| WS | `WebSocketClient`／`WebSocketClientInner` | crates/network/src/websocket/client.rs:1991／:217 |
| WS | `connect`／`connect_stream`／`connect_with_rate_limiter`／`connect_with_rate_limiter_and_epoch_handler` | crates/network/src/websocket/client.rs:2430／:2314／:2550／:2582 |
| WS | `connect_with_handler`／`connect_url_with_handler`／`connect_with_server` | crates/network/src/websocket/client.rs:2645／:419／:604 |
| WS | `send_text`／`send_text_on_connection`／`send_bytes`／`send_pong`／`send_close_message` | crates/network/src/websocket/client.rs:2991／:3020／:3130／:3065／:3149 |
| WS | `check_not_terminal`／`await_rate_limit_or_closed`／`wait_for_active`／`disconnect` | crates/network/src/websocket/client.rs:2833／:2841／:2871／:2944 |
| WS | `reconnect_with_outcome`／`buffer_for_replay`／`drain_reconnect_buffer`／`spawn_write_task`／`spawn_controller_task`／`spawn_message_handler_task` | crates/network/src/websocket/client.rs:1094／:1417／:1434／:1535／:3158／:1249 |
| WS config | `WebSocketConfig`／`TransportBackend` | crates/network/src/websocket/config.rs:106／:68 |
| WS sentinel | `RECONNECTED`（`__RECONNECTED__`） | crates/network/src/lib.rs:113 |
| 狀態機 | `ConnectionMode`／`request_reconnect`／`request_disconnect`／`complete_reconnect_with_sink` | crates/network/src/mode.rs:48／:95／:164／:197 |
| 限流 | `RateLimiter`／`new_with_quota`／`check_key`／`until_key_ready`／`await_keys_ready` | crates/network/src/ratelimiter/mod.rs:142／:172／:235／:245／:262 |
| 限流 | `Gcra`／`test_and_update`／`NotUntil::wait_time_from`／`Quota`（`per_second` 等） | crates/network/src/ratelimiter/gcra.rs:97／:126／:77；quota.rs:43 |
| 重試 | `RetryManager`／`RetryConfig`／`RetryError`／`execute_with_retry*` 系列／`create_http_retry_manager`／`create_websocket_retry_manager` | crates/network/src/retry.rs:126／:28／:71／:416 起／:503／:522 |
| 退避 | `ExponentialBackoff`／`next_duration`／`RECONNECT_STABILITY_THRESHOLD` | crates/network/src/backoff.rs:33／:97／:30 |
| 錯誤 | `SendError`（`WriteTimeout`／`ConnectionChanged` 語意）／`is_connection_drop_io_error` | crates/network/src/error.rs:24／:102 |
| TLS | `tcp_tls`／`wrap_stream`／`create_tls_config_from_certs_dir` | crates/network/src/tls.rs:33／:48／:87 |
| TCP | `SocketClient` | crates/network/src/socket/client.rs:938 |
| Python 面 | `network` module（僅註冊 `TransportBackend`） | crates/network/src/python/mod.rs:31 |
| 消費端範式 | bybit `send_request`（retry 接線）／derive `dispatch_request`（epoch 門檻） | crates/adapters/bybit/src/http/client.rs:429；crates/adapters/derive/src/websocket/handler.rs:289 |
| 對照組 | common `Throttler`（drop/buffer 式；risk engine `throttled_submit`） | crates/common/src/throttler.rs:124；crates/risk/src/engine/mod.rs:102 |
