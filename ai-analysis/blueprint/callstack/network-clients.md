# Network clients 限流與重試語意（mech-6）

> **讀者**：排查「HTTP/WS 失敗怎麼處理」「為什麼請求沒重試」「send 回 Ok 但 venue 沒收到」，或評估改 `crates/network` 誰受影響的人。
> **定位**：callstack-plan mech-6——network client 層的限流／重試語意，特別是「下單路徑嚴禁盲目重試」的機制根據（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[.tours/README.md](../../../.tours/README.md) Findings #20（本鏈即其機制展開）、[risk-engine.md](risk-engine.md)（common Throttler 的下單端消費）、[crates/AGENTS.md](../../../crates/AGENTS.md)。

## 1. 入口總表

| 入口 | 形態 | 主要消費端（影響域） |
|---|---|---|
| `HttpClient::builder()`（crates/network/src/http/client.rs:123） | HTTP client（自家 transport——`crates/network/src/http/transport.rs`；URL redaction 走 builder `redact_url` 選項） | bybit／okx／coinbase／kraken（spot+futures）／bitmex／lighter／deribit／derive／architect_ax／polymarket 等 adapter 的 HTTP 層 |
| `WebSocketClient::builder／epoch_builder／stream_builder`（websocket/client.rs:2979/:3041/:2849） | WS client（handler／epoch-handler／stream 三入口——bon builder，可注入共享 `rate_limiter`） | binance／bybit／okx／coinbase／deribit／derive／dydx／hyperliquid／kraken／lighter／polymarket／bitmex／architect_ax 等資料＋執行 WS |
| `SocketClient`（socket/client.rs:1013） | TCP suffix-framed client | coinbase／binance（spot）／derive／polymarket |
| `RetryManager`（retry.rs:126） | **獨立 stateless 積木**——client 不內建 | 同上多數 adapter 的 http client／ws handler 自行接線（如 bybit client.rs:283 建、:667 `invocation` 呼叫） |
| `RateLimiter`（ratelimiter/mod.rs:154） | GCRA 限流——**等待式** | HttpClient／WebSocketClient 建構時注入（可跨 client 共享同一顆） |
| `nautilus_trader.network` Python 模組 | **只剩 `TransportBackend` 一個 enum stub**（python/mod.rs:32） | v1 的 Python network 模組全滅——Python 面無 client 可用 |

**環境警語**：
- ⚠ 「為什麼請求沒重試」＝**設計**：`HttpClient` 內部零 retry 迴圈（見場景 1），重試是 adapter 用 `RetryManager` 顯式包上去的（見場景 6）。
- ⚠ 「send 回 Ok 但 venue 沒收到」＝WS 語意：`send_text` 的 Ok 只代表**寫入 channel 入隊**，不等於送達（client.rs:2983 doc 明言）；重連中 writer 可能 drop。epoch 綁定版失敗**絕不自動 replay**——下單路徑嚴禁盲目重送。
- ⚠ 兩套限流勿混：network `RateLimiter` 是 **GCRA 等待式**（請求排隊等 quota）；common `Throttler` 是 **drop／buffer 式**（超量直接丟或暫存，risk engine 拿它拒單——見 §3）。
- ⚠ WS proxy 只支援 HTTP CONNECT：其他 scheme（如 socks5）在 Tungstenite 與 Sockudo 兩 backend 都是 warn 一行後**直連**（client.rs:711-719／:887-895）——config 以為走 proxy 實際沒走。Sockudo＋HTTP CONNECT proxy 已支援 tunnel（connect_sockudo_via_proxy client.rs:880）。

## 2. 主 call stack

### 場景 1：HTTP 請求鏈（GCRA 等待式限流 → 自家 transport 單次執行——無 retry）

```
HttpClient::request() crates/network/src/http/client.rs:263  # 公開請求入口（get/post/patch/delete/request_with_params 全收斂於此）
└── request_with_ustr_keys() crates/network/src/http/client.rs:365  # String keys→Ustr 後的實體路徑
    ├── await_rate_limits() crates/network/src/http/client.rs:382  # 等待式限流：批次等待所有共享 limiter 的 keys
    │   └── await_limiters_ready() crates/network/src/ratelimiter/mod.rs:352  # limiter 指標排序去重；decision_lock 下跨顆批次決策——全數通過才放行
    │       ├── plan_keys() crates/network/src/ratelimiter/mod.rs:302  # 逐 key GCRA test 規劃 TAT；任一拒絕→彙整最長等待
    │       │   └── wait_time_from() crates/network/src/ratelimiter/gcra.rs:77  # 拒絕時計算最早可送時間（等待的長度）
    │       └── commit_keys() crates/network/src/ratelimiter/mod.rs:341  # 規劃全過才一次寫回 TAT——部分通過不落帳
    └── send_request() crates/network/src/http/client.rs:498  # 進 InnerHttpClient（body 包 RequestBody 後轉發）
        └── send_request_with_body() crates/network/src/http/client.rs:538  # params 編碼入 URL（encode_url_params :826）後進內部實作
            └── send_request_internal() crates/network/src/http/client.rs:592  # 串流取得回應後收斂讀取——單次執行，無 retry 迴圈
                ├── send_stream_internal() crates/network/src/http/client.rs:610  # URL/header 組裝＋transport 執行（deadline 有界；redact 模式剝 origin）
                └── consume_response() crates/network/src/http/client.rs:729  # 回應裝配：只萃取建構時登記的 header keys；body 超過 max_response_bytes（預設 100 MiB，:67）串流中途拒絕
                    └── read_chunk() crates/network/src/http/stream.rs:59  # 逐 frame 讀 body（跳過 trailers；deadline 到即 TimeoutError）
```

### 場景 2：WS 連線建立（handler mode——adapter 共享 limiter 版入口）

```
WebSocketClient::builder() crates/network/src/websocket/client.rs:2979  # handler mode 入口（bon builder）：可注入外部 rate_limiter——data/execution 共享單一 quota 桶；另可掛 connection_rate_limiter／initial_connect_retry_policy／cancellation_token
└── connect_with_handler_scoped() crates/network/src/websocket/client.rs:3136  # 共用建立路徑：inner 建好後 spawn controller
    ├── connect_url_with_handler() crates/network/src/websocket/client.rs:360  # config 驗證（零值即 InvalidInput）＋ExponentialBackoff 建構＋首連（dial 有界）
    │   ├── connect_with_server() crates/network/src/websocket/client.rs:601  # backend 分派（Tungstenite/Sockudo）；proxy 只支援 HTTP CONNECT
    │   ├── spawn_message_handler_task() crates/network/src/websocket/client.rs:1638  # reader 迴圈：訊息以 connection_epoch 餵 handler；idle/heartbeat 逾時即斷
    │   └── spawn_write_task() crates/network/src/websocket/client.rs:1959  # writer 迴圈：WriterCommand 分派＋replay buffer＋寫入 5s 逾時
    └── spawn_controller_task() crates/network/src/websocket/client.rs:3647  # 生命週期編排：死連偵測→重連→backoff→max attempts（見場景 3）
```

### 場景 3：WS 斷線重連與 replay buffer（controller 編排 × writer 重放）

```
spawn_controller_task() crates/network/src/websocket/client.rs:3647  # controller 主迴圈：Active 但 !is_alive → 轉 Reconnect
├── request_reconnect() crates/network/src/mode.rs:95  # CAS Active→Reconnect——teardown 競態時不復活 client
├── next_duration() crates/network/src/backoff.rs:159  # 指數退避＋jitter；immediate-first 讓首次重連零延遲
└── reconnect_with_outcome() crates/network/src/websocket/client.rs:1468  # 重連主體：三個 abort 點都在 disconnect 競態檢查
    ├── connect_with_server() crates/network/src/websocket/client.rs:601  # 建新連線（reconnect_timeout 有界；writer 經 Update 指令換 socket、epoch+1）
    └── complete_reconnect_with_sink() crates/network/src/mode.rs:197  # CAS Reconnect→Active；成功後 handler 收 RECONNECTED sentinel（帶新 epoch）
spawn_write_task() crates/network/src/websocket/client.rs:1959  # writer 側的兩個重放關鍵分支
├── buffer_for_replay() crates/network/src/websocket/client.rs:1836  # Reconnect 期間 Send 進 buffer（連同 semaphore permit——writer_capacity 背壓）；control frame 一律丟——Pong 屬於原連線
└── drain_reconnect_buffer() crates/network/src/websocket/client.rs:1857  # Active 後重放：auth gate——Authenticated 放行／Failed 全棄／未定等待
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
tcp_tls() crates/network/src/tls.rs:54  # socket client TLS 包裹入口（socket/client.rs 消費）；WS tungstenite 路徑的 TLS 在其 connector 內
└── wrap_stream() crates/network/src/tls.rs:69  # Mode::Plain 直通；Mode::Tls→rustls TlsConnector 握手（ServerName 驗證）
create_tls_config_from_certs_dir() crates/network/src/tls.rs:108  # certs 目錄→rustls ClientConfig：webpki roots＋排序後（list_files :204）首把 private key＋可選 client auth
└── load_private_key() crates/network/src/tls.rs:221  # PEM key 載入（PKCS8→PKCS1→SEC1 依序嘗試；無 key 回 None；malformed PEM block 跳過但 I/O 錯誤傳播）
```

### 場景 6：RetryManager 積木與 adapter 顯式接線（以 bybit／derive 為例）

```
RetryManager::invocation() crates/network/src/retry.rs:186  # bon builder 入口（finish_fn=execute）：operation／should_retry／create_error 必填；retry_delay（error 衍生最小延遲，如 Retry-After）／cancellation_token 可選
└── execute_retry_loop() crates/network/src/retry.rs:210  # 核心 loop（前版 inner＋inner_delay 兩層合一）：取消點三處（attempt 前／執行中 select／退避 sleep 中）；per-attempt timeout→should_retry→max_retries→backoff→max_elapsed 預算
    └── next_duration() crates/network/src/backoff.rs:159  # 與 WS reconnect 同一顆 ExponentialBackoff 積木（jitter 用 rand——dst-ok 註解明示）
send_request() crates/adapters/bybit/src/http/client.rs:532  # HTTP 消費端範式：閉包包 HttpClient 呼叫；接線＝invocation(...).cancellation_token(&token).execute()（:667）
dispatch_request() crates/adapters/derive/src/websocket/handler.rs:362  # WS 消費端範式：epoch 不符即回錯不送，private/ 另查 auth epoch
```

（`should_retry` 述語已具名化——bybit 的 `should_retry_http`（crates/adapters/bybit/src/common/retry.rs:20）只對 `NetworkError`／可重試 status／≥600／venue error code 10006 重試，其餘（含 JSON／驗證／venue 邏輯錯）直接把原錯誤還給 caller；`RetryError::Canceled` 在 bybit 映射為「斷線中」語意。）

## 3. 分層敘事

- **HTTP 層（無 retry）**：`HttpClient` 是薄殼——限流等待（`await_rate_limits`→`await_limiters_ready` 跨顆批次）＋自家 transport（`crates/network/src/http/transport.rs`，redirect policy 內建）單次執行＋回應裝配（`consume_response`）。整條路徑沒有任何 retry 迴圈；逾時（`timeout_secs`＝覆蓋 response headers＋整個 body 的絕對 deadline）、連線失敗、4xx/5xx 都只是**一次**的結果。回應 side 的防護：只保留建構時指定的 response header keys、body 超過 `max_response_bytes`（預設 100 MiB，client.rs:67）在串流中途拒絕（不是讀完再檢查）。憑證防漏改走 builder `redact_url` 選項——錯誤與 trace log 剝除 URL origin。
- **限流層（GCRA 等待式）**：`RateLimiter` 是 governor 衍生的 keyed GCRA——每個 key 一份 TAT（theoretical arrival time）狀態，`DashMap`＋`AtomicU64` CAS 維護。核心語意是**等待**：`until_key_ready` 拿到 `NotUntil` 後睡 `wait_time_from` 再試，直到通過才放行——請求不會被丟掉，只會延遲。多 limiter 共享（`new_with_rate_limiters`）讓 per-IP 與 per-account quota 同時約束一個請求。`Quota` 建構子（per_second/per_minute/per_hour/with_period＋allow_burst）決定 burst 容量。
- **對照：common Throttler（drop／buffer 式）**：`crates/common/src/throttler.rs:124` 的 `Throttler` 超量時**丟訊息**（drop mode 有 `output_drop` callback）或**暫存**（buffer mode 靠 msgbus timer callback 瀝乾）——絕不異步等待 caller。它的下單端消費者是 risk engine（engine/mod.rs:102 `throttled_submit`，`Some(failure_handler)`＝超量直接走拒單處理）。**同一個「限流」字眼，network 是排隊、common 是拒絕——接錯顆語意全反**。
- **WS 生命週期層**：狀態機 `ConnectionMode`（Active/Reconnect/Disconnect/Closed，AtomicU8）是所有 task 的協調點，轉移全走 CAS（`request_reconnect` 只從 Active、`complete_reconnect` 只從 Reconnect、`request_disconnect` 保留終態 Closed）。handler mode 三 task 分工：read（餵 handler＋idle/heartbeat 逾時偵測）、write（WriterCommand 分派＋replay buffer）、controller（死連偵測＋重連編排＋`RECONNECT_STABILITY_THRESHOLD` 10 秒穩定即重置 backoff）。stream mode（`connect_stream`）把 reader 還給 caller——**自動重連關閉**，斷線直接 Closed，caller 自行重建。
- **WS send 語意層（下單路徑的關鍵）**：普通 `send_text`/`send_bytes` 的 Ok＝**入隊成功**；重連期間 writer 把非 control frame 收進 replay buffer、新連線 Active 後重放（auth gate：已驗放行／失敗全棄／未驗等待）。epoch 綁定版 `send_text_on_connection` 是為**非 idempotent 操作**設計：writer 發現 epoch 已換直接回 `SendError::ConnectionChanged`；寫入開始後 5 秒（`WRITE_TIMEOUT_SECS`）未完成回 `SendError::WriteTimeout`——**送達未定**（error.rs:39 明言 "must not be resent blindly"）。兩種錯都**不進 replay buffer**：caller 拿到確定的失敗再決策（查單補償），不是盲目重發。
- **Retry 積木層**：`RetryManager<E>` 是 stateless、thread-safe 的外掛迴圈——`RetryConfig`（max_retries／backoff／per-attempt timeout／max_elapsed 總預算）＋`invocation` builder 三個必填注入點（operation 閉包／`should_retry` 述語／`create_error` 映射）與兩個可選點（`retry_delay`：error 衍生最小延遲，如 venue Retry-After；`cancellation_token`）。它對操作內容零知識：要不要重試完全由 adapter 的 `should_retry` 決定（bybit 的 `should_retry_http` 見場景 6）。取消（CancellationToken）三點檢查，取消時**丟棄 in-flight future**——retry.rs:168-170 doc 明言非 idempotent 操作的後果未知。現成 preset：`create_default_retry_manager`（retry.rs:430）、`create_http_retry_manager`（retry.rs:439，60s/3min 預算）與 `create_websocket_retry_manager`（retry.rs:458，immediate-first）。
- **TLS 層**：WS 走 tokio-tungstenite 的 rustls（webpki roots）；socket client 顯式走 `tcp_tls`／`create_tls_config_from_certs_dir`（certs 目錄排序載入，deterministic 選 key）。HTTP 走 reqwest 自帶 TLS。三方**不共用**同一個 TLS 初始化路徑——改 TLS policy 要三處各自確認。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| HashMap params → query string | doseq 編碼；既有 query 用 `&` 接、fragment 前插入 | crates/network/src/http/client.rs:826 |
| `Vec<String>` keys → `Vec<Ustr>` | intern 後才進 limiter | crates/network/src/http/client.rs:273 |
| `http::Response<B>` → `HttpResponse` | `consume_response` 只萃取建構時登記的 header keys；status 包 `HttpStatus` | crates/network/src/http/client.rs:729 |
| transport／body error → `HttpClientError` | `response_error` 帶 origin；redact 模式剝除 URL（憑證不落地） | crates/network/src/http/stream.rs:93 |
| GCRA TAT → 等待時長 | `NotUntil::wait_time_from` 給 sleep 長度 | crates/network/src/ratelimiter/gcra.rs:77 |
| String/Vec<u8> → `WriterCommand` | send 語意選擇點：`Send`（可 replay）vs `SendOnConnection`（epoch 綁定） | crates/network/src/websocket/client.rs:3496/:3532 |
| epoch u64 → 失敗分類 | writer 比對 `connection_epoch`：不符=ConnectionChanged；寫逾時=WriteTimeout（送達未定） | crates/network/src/websocket/client.rs:1738-1773 |
| certs dir PEM → rustls `ClientConfig` | webpki roots＋排序首把 key＋可選雙向 auth | crates/network/src/tls.rs:87 |
| 錯誤分類 | `is_connection_drop_io_error`：BrokenPipe/Reset/Aborted/TimedOut/Eof 才算連線死（觸發重連）；InvalidInput 等不觸發 | crates/network/src/error.rs:102 |

## 5. 不變量與陷阱

- 🟡 **HTTP client 零自動 retry**（http/client.rs 全文無 retry 迴圈）：預期「client 會幫我重試」的人會看到錯誤直通。這是設計——`RetryManager` 是獨立積木，需 adapter 顯式接線（bybit client.rs:283 建／:667 `invocation` 呼叫是範式）。好處：should_retry 語意由各 venue adapter 自訂，不會在下單路徑埋下盲目重試。
- 🟡 **WS send 的 Ok ≠ 送達**（client.rs:40-48 模組 doc）：入隊後 writer 可能因斷線 drop、可能排隊等重連。把 `send_text` 的 Ok 當「venue 已收到」是經典誤讀——送達回確認只有等 venue 的回應訊息。
- 🟡 **普通 send 會自動 replay——非 idempotent 操作勿用**：重連期間 `Send` 指令進 buffer、新連線上重放（buffer_for_replay client.rs:1836）。對下單類操作，重放＝可能在 venue 換了 session 後再送一次（auth gate 只擋 auth 失敗，不擋「重複下單」）。**下單路徑用 `send_text_on_connection`**（epoch 綁定、失敗回報不重放）——這是「嚴禁盲目重試」的機制落點。
- 🟡 **`WriteTimeout` 與 `Timeout` 是兩種不同意義**（error.rs:33-40）：`Timeout`＝等 Active 等到逾時、**根本沒開始寫**；`WriteTimeout`＝寫入中逾時、**送達未定**（venue 可能收到也可能沒收到）。後者 doc 明言不可當普通 retry 處理——正確動作是查單補償（request-and-confirm），不是重發。
- 🟡 **不支援的 WS proxy scheme warn 後直連**（tungstenite client.rs:711-719／sockudo :887-895）：非 HTTP CONNECT 的 scheme（如 socks5）warn 一行後不經 proxy 直連——「config 說走 proxy 實際沒走」對排查者是隱形分支（Sockudo＋HTTP CONNECT tunnel 已支援，connect_sockudo_via_proxy client.rs:880）。
- 🟡 **stream mode 無自動重連**（stream_builder client.rs:2849，doc :2858-2860 明言 reconnect_* 欄位忽略）：reader 在 caller 手上無法替換，斷線即 Closed。從 handler mode 範例改成 stream mode 時，重連責任整個搬到 caller——`reconnect_*` config 欄位被靜默忽略。
- 🟢 **epoch 機制把「哪條連線」變成顯式契約**：每次重連 writer `fetch_add` epoch（client.rs:2095）；進站訊息與 `RECONNECTED` sentinel（lib.rs:126 `__RECONNECTED__`）都帶 epoch；出站可綁定 epoch（SendOnConnection）。消費端範式：derive handler 在 epoch 不符時直接回錯不送（handler.rs），private/ 操作另驗 auth epoch——「session 已換」不靠猜。
- 🟢 **GCRA 等待式不丟請求**：HTTP 路徑 `await_limiters_ready` 睡到全部 limiter 的 quota 恢復才放行（mod.rs:352）、WS send 路徑 `until_key_ready` 同語意（mod.rs:261）——誤接到「以為會拒絕」的路徑時，行為是延遲而非失敗。要「超量即拒」的語意是 common `Throttler` 的 drop mode（risk engine 拒單用），兩者不可互換。
- 🟢 **重連編排的競態安全**：`request_reconnect` 只從 Active CAS（mode.rs:95）——writer 偵測死連不會復活正在 teardown 的 client；`complete_reconnect` 敗給 disconnect 時回 Aborted 丟棄新連線（mode.rs:180-202）。重連途中 `Update` writer swap 用 oneshot 同步、epoch 在 swap 內原子遞增。
- 🟢 **replay buffer 的 auth gate**（drain_reconnect_buffer client.rs:1857 起）：`Authenticated` 才放行重放、`Failed` 全棄（warn 帶則數）、未定則等待——避免把未驗 session 的訊息打上陌生連線。control frame（Ping/Pong/Close）一律不重放——它們屬於原連線（buffer_for_replay client.rs:1827-1835 doc）。
- 🟢 **有界性無所不在**：dial 有 `reconnect_timeout`（預設 10s——server 收 TCP 不 upgrade 不會 hang）、寫入有 `WRITE_TIMEOUT_SECS` 5s（client.rs:139）、graceful shutdown 5s、HTTP body 100 MiB 串流截斷、retry 有 `max_elapsed_ms` 總預算、writer 待寫訊息有 `writer_capacity` 上限（滿載 send 回 `SendError::BufferFull`，client.rs:40-48）。排查 hang 時先對這幾個界。
- 🟢 **Python 面只剩 `TransportBackend` enum**（python/mod.rs:32）：v1 的 `nautilus_trader.network` HTTP/WS client 模組在 v2 全滅——Python 側只剩選 backend 的 enum stub，client 行為全部在 Rust 層。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| HTTP | `HttpClient`／`InnerHttpClient`／`HttpClient::builder` | crates/network/src/http/client.rs:96／:478／:123 |
| HTTP | `request`／`request_with_ustr_keys`／`request_with_secret_body`／`request_with_params`／`get_stream` | crates/network/src/http/client.rs:263／:365／:289／:316／:345 |
| HTTP | `await_rate_limits`／`send_request`／`send_request_internal`／`consume_response`／`encode_url_params` | crates/network/src/http/client.rs:382／:498／:592／:729／:826 |
| WS | `WebSocketClient`／`WebSocketClientInner` | crates/network/src/websocket/client.rs:2466／:170 |
| WS | `stream_builder`／`builder`／`epoch_builder`（bon builder 三入口） | crates/network/src/websocket/client.rs:2849／:2979／:3041 |
| WS | `connect_with_handler_scoped`／`connect_url_with_handler`／`connect_with_server` | crates/network/src/websocket/client.rs:3136／:360／:601 |
| WS | `send_text`／`send_text_on_connection`／`send_bytes`／`send_pong`／`send_pong_on_connection`／`send_close_message` | crates/network/src/websocket/client.rs:3487／:3515／:3623／:3560／:3589／:3640 |
| WS | `check_not_terminal`／`await_rate_limit_or_closed`／`wait_for_active`／`disconnect` | crates/network/src/websocket/client.rs:3329／:3337／:3367／:3440 |
| WS | `reconnect_with_outcome`／`buffer_for_replay`／`drain_reconnect_buffer`／`spawn_write_task`／`spawn_controller_task`／`spawn_message_handler_task` | crates/network/src/websocket/client.rs:1468／:1836／:1857／:1959／:3647／:1638 |
| WS config | `WebSocketConfig`／`TransportBackend` | crates/network/src/websocket/config.rs:106／:68 |
| WS sentinel | `RECONNECTED`（`__RECONNECTED__`） | crates/network/src/lib.rs:126 |
| 狀態機 | `ConnectionMode`／`request_reconnect`／`request_disconnect`／`complete_reconnect_with_sink` | crates/network/src/mode.rs:48／:95／:164／:197 |
| 限流 | `RateLimiter`／`new_with_quota`／`check_key`／`until_key_ready`／`await_keys_ready`／`await_limiters_ready`／`plan_keys`／`commit_keys` | crates/network/src/ratelimiter/mod.rs:154／:185／:249／:261／:277／:352／:302／:341 |
| 限流 | `Gcra`／`test_and_update`／`NotUntil::wait_time_from`／`Quota`（`per_second` 等） | crates/network/src/ratelimiter/gcra.rs:96／:125／:77；quota.rs:43 |
| 重試 | `RetryManager`／`RetryConfig`／`RetryError`／`invocation`／`execute_retry_loop`／`create_default_retry_manager`／`create_http_retry_manager`／`create_websocket_retry_manager` | crates/network/src/retry.rs:126／:28／:71／:186／:210／:430／:439／:458 |
| 退避 | `ExponentialBackoff`／`next_duration`／`RECONNECT_STABILITY_THRESHOLD` | crates/network/src/backoff.rs:95／:159／:33 |
| 錯誤 | `SendError`（`WriteTimeout`／`ConnectionChanged`／`BufferFull` 語意）／`is_connection_drop_io_error` | crates/network/src/error.rs:24／:105 |
| TLS | `tcp_tls`／`wrap_stream`／`create_tls_config_from_certs_dir`／`load_private_key` | crates/network/src/tls.rs:54／:69／:108／:221 |
| TCP | `SocketClient` | crates/network/src/socket/client.rs:1013 |
| Python 面 | `network` module（僅註冊 `TransportBackend`） | crates/network/src/python/mod.rs:32 |
| 消費端範式 | bybit `send_request`（retry 接線）／derive `dispatch_request`（epoch 門檻） | crates/adapters/bybit/src/http/client.rs:532；crates/adapters/derive/src/websocket/handler.rs:362 |
| 對照組 | common `Throttler`（drop/buffer 式；risk engine `throttler_submit`） | crates/common/src/throttler.rs:74；crates/risk/src/engine/mod.rs:81 |
