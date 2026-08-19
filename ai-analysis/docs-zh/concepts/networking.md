# 網路（Networking）

> 原文：[docs/concepts/networking.md](../../../docs/concepts/networking.md) · 最後對齊 `6eb86259e5`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 `nautilus-network` crate 的使用者視角導覽：HTTP、WebSocket 與原始 TCP 三種共享 client，如何在底層 Rust 傳輸之上統一提供速率限制、連線重用、活性（liveness）檢查、重連控制、重放協調與有界讀取。對自建 adapter（如未來的 Shioaji adapter 將走 HTTP／SSE——mosaic 專案的消費點）而言，這是 venue client 之下的傳輸邊界：重試、退避與重連語義都在此定調，adapter 只需決定「哪些 venue 錯誤可安全重試」。互補頁：[adapters](../../../docs/concepts/adapters.md)（venue client 如何將傳輸轉為 Nautilus 領域訊息）與 developer_guide/adapters（網路 client 的整合規範）。

## 正文

NautilusTrader adapter 使用共享的 `nautilus-network` client 來處理 HTTP 請求/回應（request/response）API、WebSocket 串流，以及以後綴定界的 TCP 協定。這些 client 在底層 Rust 傳輸之上加入交易系統層級的政策：速率限制、連線重用、活性（liveness）檢查、重連控制、重放協調與有界讀取。

| Client         | 底層傳輸                             | 適用情境                               | 附加政策                                                                                          |
| -------------- | ------------------------------------ | ------------------------------------- | ------------------------------------------------------------------------------------------------- |
| HTTP           | `reqwest`                            | 有限的請求/回應（request/response）操作 | 分層配額、連線池化、keepalive、逾時、代理（proxy）路由與有界主體                                  |
| WebSocket      | `tokio-tungstenite` 或 `sockudo-ws`  | 長生命週期的幀串流                    | 執行時後端選擇、配額、心跳、活性（liveness）檢查、重連與 session fence                            |
| 原始 TCP socket | Tokio 與 `rustls`                   | 以後綴定界的位元組串流                | 定界（framing）、初始重試、心跳、活性（liveness）檢查、重連與有序重放                              |

[Adapters 指南](../../../docs/concepts/adapters.md)說明 venue client 如何將這些傳輸轉換為 Nautilus 領域訊息。本頁涵蓋該邊界之下的共享傳輸行為。

## HTTP client

[`HttpClient`](../../../crates/network/src/http/client.rs) 包裝一個可重用的 `reqwest::Client`，以及一或多個共享速率限制器。一個請求會先等待所有適用的配額，內部 client 才建立並執行它。

```mermaid
flowchart LR
    adapter[Adapter HTTP client]

    subgraph network[nautilus-network]
        client[HttpClient]
        limiter[RateLimiter]
        inner[InnerHttpClient]
    end

    reqwest["reqwest::Client<br/>pool and keepalive"]
    endpoint[HTTP endpoint]

    adapter --> client
    client -->|await quotas| limiter
    client -->|execute| inner
    inner <--> reqwest
    reqwest <--> endpoint
```

外層 client 套用配額政策；可重用的內部 client 擁有連線與回應政策。

### 速率限制與請求

速率限制器採用通用單元速率演算法（generic cell rate algorithm，GCRA），附帶一個預設配額與可選的逐鍵覆寫。一個請求可攜帶多個鍵（例如一個端點加一個委託（order）範圍），並同時等待全部。多個限制器讓單一請求消耗彼此獨立的預算，例如 per-IP 與 per-account 限制。跨 HTTP client 共享這些限制器的 `Arc` 值，可讓預算成為行程層級共享，而不是每條連線各有一份額度。

client 接受預設與逐請求的標頭、允許重複取值的查詢參數、原始請求主體，以及 `GET`、`POST`、`PUT`、`PATCH` 與 `DELETE` 方法。client 層級的逾時套用於所有請求，除非某個請求自帶逾時。可選的代理（proxy）同時套用於 HTTP 與 HTTPS 流量。

HTTP 狀態錯誤仍是正常的 `HttpResponse` 值，讓各 adapter 能自行詮釋 venue 的回應主體與重試規則。client 會回報傳輸與逾時失敗，但不會自動重試請求。adapter 可以用另一個獨立的 [`RetryManager`](../../../crates/network/src/retry.rs) 包裝可重試的操作，但哪些 venue 錯誤與操作可以安全重試，必須由 adapter 自行決定。

### 連線重用與回應邊界

每個 client 啟用 `TCP_NODELAY`、每個 host 最多保留 32 條閒置連線，並將閒置連線保留至多 60 秒。HTTP/2 連線即使在閒置時也每 30 秒送出 keepalive 探測，並使用自適應流量控制視窗。重用 client 可保留連線池，避免每個請求都重新進行一次 TCP 與 TLS 交握。

回應包含狀態碼、建立 client 時選定的標頭名稱（僅此清單），以及原始的主體位元組。宣告大小超過 100 MiB 的主體會在讀取之前被拒。對分塊（chunked）或無界的回應，一旦累積位元組將跨越相同上限就立即停止。路徑或查詢字串可能包含憑證的端點，可使用去識別化（redacted）的請求路徑，將 URL 從傳輸錯誤與日誌中移除。

## WebSocket client

[`WebSocketClient`](../../../crates/network/src/websocket/client.rs) 將連線生命週期與幀傳輸分離。controller 擁有重連與關閉的狀態轉移，一個 writer 序列化所有 sink 存取，而處理器（handler）模式將每條連線指派給一個 reader task。可選的心跳 task 透過同一個 writer 送出活性（liveness）流量。

```mermaid
flowchart LR
    adapter[Adapter]

    subgraph client[WebSocketClient]
        limiter[RateLimiter]
        controller[Controller]
        reconnect[Reconnect handle]
        reader[Reader task]
        writer[Writer task]
        heartbeat[Heartbeat task]
        state[SocketStateSink]
    end

    transport["WsTransport<br/>Message and TransportError"]
    tungstenite[tokio-tungstenite]
    sockudo[sockudo-ws]
    endpoint[WebSocket endpoint]

    adapter -->|send| limiter --> writer
    adapter -->|request reconnect| reconnect --> controller
    reader -->|messages| adapter
    controller -->|availability edges| state --> adapter
    controller -->|replace| reader
    controller -->|replace| writer
    heartbeat --> writer
    writer <--> transport --> reader
    transport -. runtime backend .-> tungstenite
    transport -. runtime backend .-> sockudo
    tungstenite <--> endpoint
    sockudo <--> endpoint
```

生命週期 task 使用單一的中立傳輸介面，因此 adapter 不依賴任何具體的 WebSocket 程式庫。

### 連線模式

| 模式             | Reader 擁有權（ownership） | 自動重連               | 活性（liveness）行為                            |
| --------------- | ------------------------- | ---------------------- | ----------------------------------------------- |
| 處理器（handler） | 內部回呼（callback）task   | 指數退避與抖動（jitter） | 心跳與應用資料閒置逾時                          |
| 串流             | 呼叫端持有的 reader        | 停用                   | 呼叫端回報失敗並自行替換 client                 |

處理器（handler）模式是長生命週期 adapter 連線的常見選擇。串流模式適合需要直接對串流施加背壓、或自帶協定專屬重連序列的 adapter。

### 傳輸後端

`WsTransport` 抽象將文字、二進位、Ping、Pong 與 Close 幀連同傳輸錯誤一併標準化。`WebSocketConfig.backend` 在執行時選擇任一後端：

| 後端                                                                 | 可用性                        | Upgrade 標頭                       | 代理（proxy）行為                                     |
| -------------------------------------------------------------------- | ----------------------------- | ---------------------------------- | ----------------------------------------------------- |
| [`tokio-tungstenite`](https://github.com/snapview/tokio-tungstenite) | 永遠編譯                     | 經由 WebSocket 交握傳遞            | HTTP 與 HTTPS `CONNECT` 通道                          |
| [`sockudo-ws`](https://github.com/sockudo/sockudo-ws)                | 開啟 `transport-sockudo` feature 時為預設 | 經由本地 HTTP/1.1 交握傳遞         | 配置了代理（proxy）時退回 Tungstenite                 |

停用預設 Cargo feature 會移除 `sockudo-ws`，使 Tungstenite 成為預設。可識別的 SOCKS 代理（proxy）URL 會記錄警告並直接連線，因為 WebSocket 的 SOCKS 通道尚未實作。畸形的代理（proxy）URL 與其他不支援的協定會回傳錯誤。兩個後端對 `wss://` 連線都使用 `rustls`，並在 Nautilus 自行建立 TCP 串流的路徑上設定 `TCP_NODELAY`。

### 活性（liveness）與恢復

配置的心跳會以固定間隔送出 RFC 6455 Ping 或 venue 專屬的文字訊息。它不隱含任何回應期限。處理器（handler）模式可再加上心跳逾時，在每個入站幀（包括 Ping 與 Pong）上重置。另一個獨立的閒置逾時只在文字或二進位應用資料上重置，因此控制流量無法掩蓋一條已沉默的市場資料串流。

讀取失敗、寫入失敗、Close 幀、心跳逾時、閒置逾時或明確的重連請求，會將處理器（handler）模式的 client 移入重連狀態。重連採指數退避加上有界抖動（jitter），預設允許無限次嘗試。保持活躍至少 10 秒的替換連線會重置嘗試計數與退避。若有配置上限，連續失敗或短命的嘗試達到該次數後會關閉 client。

```mermaid
stateDiagram-v2
    [*] --> Active: initial connection succeeds
    Active --> Reconnecting: I/O failure, Close, timeout, or explicit request
    Reconnecting --> Active: replacement succeeds
    Reconnecting --> Reconnecting: attempt fails
    Reconnecting --> Closed: configured attempt limit reached
    Active --> Disconnecting: deliberate disconnect
    Reconnecting --> Disconnecting: deliberate disconnect
    Disconnecting --> Closed: shutdown completes
```

處理器（handler）模式在進入 `Reconnecting` 時發布 `Disconnected`，在恢復時發布 `Connected`；個別嘗試與刻意斷線不會新增狀態 sink 邊。

writer 會在 controller 啟動其 reader 並發布重連通知之前，先安裝替換 sink。連線世代（epoch）隨每次 sink 替換前進。reader 端的 fence 會丟棄來自退役 session 的幀，而具世代感知的處理器（handler）與傳送，讓 adapter 能把工作綁定到產生它的那條傳輸。可變動的重連標頭會套用到之後的交握，而不干擾活躍中的連線。

adapter 可註冊 `AuthTracker`，讓斷線使認證失效。也可以讓重連緩衝以該 tracker 為閘門（gate），使訊息等待新 session 完成認證，並在認證失敗時丟棄剩餘緩衝。`SubscriptionState` 則另行記錄已確認、待訂閱與待退訂的意圖，供 adapter 驅動的重新訂閱；它本身絕不送出協定訊息。

### 狀態回報與顯式重連

接受 `SocketStateSink` 的建構子會發布有序的 `Connected` 與 `Disconnected` 可用性邊（availability edge）。初始連線成功會發布 `Connected`；傳輸流失或被接受的重連請求會發布 `Disconnected`；成功的替換會發布 `Connected`。初始連線失敗、個別重試嘗試、重試耗盡、刻意斷線與 client 被丟棄都不會新增事件。

> The sink therefore describes transport availability, not every internal `ConnectionMode` transition.

因此該 sink 描述的是傳輸可用性，而非每個內部 `ConnectionMode` 轉移。其回呼（callback）同步執行並將各邊序列化，因此必須迅速回傳，且不得透過同一個 sink 再請求其他轉移。

`request_reconnect()` 以原子方式要求處理器（handler）模式的 controller 替換其活躍傳輸。可複製的 `WebSocketReconnectHandle`讓 adapter task 在不持有 client 的情況下擁有相同能力，並區分已接受、已在重連、正在關閉、已關閉與不支援的請求。被接受的請求會使已註冊的認證狀態失效，並在替換連線生效之前發布 `Disconnected`。串流模式回報 `Unsupported`，因為其 reader 由呼叫端持有。

### 傳送語義

應用層的文字與二進位傳送會先等待其速率限制鍵與一條活躍連線。普通的傳送方法在幀入列後即回傳，因此成功不證明已送達。

> The ordinary send methods return after enqueueing the frame, so success does not prove delivery.

writer 對重連期間或寫入失敗後緩衝的應用訊息保持 FIFO 順序，並在替換連線上重放它們。控制幀屬於它當初發出的那條連線，因此失敗的 Ping、Pong 或 Close 會被丟棄而不是重放。

> This in‑memory buffer provides reconnect continuity, not durable or exactly‑once delivery.

這個記憶體內緩衝提供的是重連連續性，而非持久（durable）或恰好一次（exactly-once）的交付。

所有權（ownership）綁定的文字傳送接受一個預期的連線世代，並等待 writer 的結果。所有權（ownership）變更時即失敗，且絕不在另一條連線上重放。

> If a bound write times out after it starts, delivery is undetermined and the caller must not retry blindly.

若綁定的寫入在開始後逾時，交付結果即為未定，呼叫端不得盲目重試。連線綁定的 Pong 傳送使用相同的世代檢查，因此回應不可能洩漏到「收到其 Ping 的那條連線」以外的連線上。

### 後端效能基準

[最新入庫的網路效能基準](../../../crates/network/benches/BENCHMARKS.md)量測於 2026-07-29。以下 512 B 結果，是在同一台 AMD Ryzen Threadripper 9980X 主機上三次連續執行的中位數：

| 指標                              | `tokio-tungstenite 0.30.0` | `sockudo-ws 2.0.1`       |
| --------------------------------- | -------------------------: | -----------------------: |
| 往返文字延遲，p99                 | 3.305 us                   | 0.651 us                 |
| 單向二進位叢發（burst）延遲，p99  | 17.647 us                  | 15.053 us                |
| 文字接收吞吐量                    | 7.187 million messages/s   | 8.504 million messages/s |
| 文字傳送吞吐量                    | 6.400 million messages/s   | 7.207 million messages/s |
| 文字往返吞吐量                    | 0.530 million messages/s   | 1.852 million messages/s |

在量測的 64 B、512 B 與 4,096 B payload 中，`sockudo-ws 2.0.1` 將往返 p99 延遲降低了 73% 至 82%。在 512 B 時，它多處理了 18% 的接收、13% 的傳送與 250% 的往返。

這些是在既已建立、未壓縮的 1 MiB 記憶體內 Tokio 雙工串流上進行的後端幀傳輸微基準測試。它們排除 DNS、TCP 連線建立、TLS、HTTP upgrade、核心網路 I/O、外部延遲、keepalive 流量，以及重連中的 client 生命週期。該報告未發布 HTTP 或原始 TCP client 的結果，其絕對值只應在同一台機器上互相比較。

## 原始 TCP socket client

[`SocketClient`](../../../crates/network/src/socket/client.rs) 支援明文與 TLS 位元組串流，供以固定後綴界定訊息邊界的協定使用。controller 協調連線，一個 reader 拆分入站幀，一個 writer 附加後綴並序列化併發傳送。

```mermaid
flowchart LR
    adapter[Adapter]

    subgraph client[SocketClient]
        controller[Controller]
        reconnect[Reconnect handle]
        reader["Reader task<br/>split and strip suffix"]
        writer["Writer task<br/>append suffix"]
        heartbeat[Heartbeat task]
        state[SocketStateSink]
    end

    replay[Reconnect replay]
    stream[Plain or TLS TCP stream]
    endpoint[TCP endpoint]

    adapter -->|send| writer
    adapter -->|request reconnect| reconnect --> controller
    reader -->|complete message| adapter
    controller -->|availability edges| state --> adapter
    controller -->|replace| reader
    controller -->|replace| writer
    heartbeat --> writer
    replay -->|before buffered sends| writer
    writer <--> stream --> reader
    stream <--> endpoint
```

writer 擁有定界與重放順序；adapter 收到的是已剝除配置後綴的完整訊息。

### 定界與活性（liveness）

後綴至少須包含一個位元組，且雙向都適用。reader 會跨多次讀取保留不完整的幀，並在叫用回呼（callback）之前剝除後綴。session 保持活躍期間，它按到達順序發出完整訊息。若一個未終結的幀增長超過 10 MiB，reader 會停止並由 controller 重連，而不是放任記憶體無限制增長。

可選的心跳 task 以固定間隔送出配置的位元組 payload；writer 對它附加與應用訊息相同的後綴。閒置逾時則在配置期間內沒有任何位元組到達時停止 reader。socket 啟用 `TCP_NODELAY`，避免小協定訊息遭遇 Nagle 延遲。

### 連線與 TLS 政策

client 接受 `host:port` 或 URL 輸入，並支援明文或 TLS 模式。TLS 使用標準的 Web PKI 信任根（trust root）。憑證目錄可以加入額外受信任的根，且當它包含相符的憑證與私鑰時，可為雙向 TLS（mutual TLS）提供客戶端身分。

初始連線建立預設最多嘗試五次，每次上限 10 秒並採指數退避。連線建立之後，傳輸流失改用可配置的重連逾時、指數退避、有界抖動（jitter），預設無限次嘗試。與 WebSocket client 相同，10 秒的穩定運行時間會重置重連週期。可選的狀態 sink 會回報語義上的連線流失與恢復。

### 狀態回報與顯式重連

可選的 `SocketStateSink` 與 WebSocket client 有相同的可用性合約。它在初始連線成功後發布 `Connected`，活躍傳輸進入重連時發布 `Disconnected`，恢復後發布 `Connected`。它省略初始失敗、個別嘗試、重試耗盡、刻意斷線與丟棄。其同步回呼（callback）必須迅速回傳，且不得透過同一個 sink 再請求其他轉移。

`request_reconnect()` 以原子方式要求 controller 替換活躍的明文或 TLS 傳輸。可複製的 `SocketReconnectHandle` 讓 adapter task 在不持有 client 的情況下提出該請求，並回報請求被接受、或因 client 已在重連、正在關閉或已關閉而被拒。被接受的請求會在喚醒 controller 之前發布 `Disconnected`；正常的重連重放與緩衝順序隨後套用到替換連線上。

### 重放與交付邊界

重連期間，writer 以 FIFO 順序緩衝應用訊息。安裝替換 writer 之後，它可以先送出 adapter 提供的協定重放訊息（例如登入或 session 建立序列），再排空緩衝的應用訊息。替換的 reader 只在排空成功之後才啟動。重連後的回呼（callback）則在 writer、緩衝與 reader 都就緒後執行。

```mermaid
sequenceDiagram
    participant C as Controller
    participant W as Writer task
    participant P as Replacement peer
    participant R as Reader task
    participant A as Adapter

    C->>C: Establish replacement connection
    C->>W: Install writer and optional replay batch
    opt replay is configured
        W->>P: Send protocol replay
    end
    W->>P: Drain buffered sends in FIFO order
    alt drain succeeds
        W-->>C: Confirm completion
        C->>R: Retire previous reader
        C->>C: Enter Active and publish Connected
        C->>R: Start replacement reader
        opt callback is configured
            C-->>A: Run post-reconnection callback
        end
    else send fails or times out
        W-->>C: Report failure
        C->>C: Keep reconnecting and retry
    end
```

原始 TCP 的替換連線，只在可選的協定重放與緩衝的應用訊息都成功排空之後才成為活躍；reader 與重連後回呼（callback）在其後才啟動。

> `send_bytes` returns when the message enters the writer channel, not when the peer receives it.
> Reconnect replay and buffering are process memory, so protocols that require durable or
> exactly‑once delivery must enforce those guarantees above the socket client.

`send_bytes` 在訊息進入 writer channel 時回傳，而非對端收到時；併發的斷線仍可能阻止送達。重連重放與緩衝都屬於行程記憶體，因此需要持久（durable）或恰好一次（exactly-once）交付的協定，必須在 socket client 之上自行保證這些性質。

## 測試

network crate 將演算法檢查與作業系統 I/O、模擬失敗拓撲分離。這讓失敗保持局部：狀態機不變量（invariant）應該在沒有 socket 的情況下失敗、wire 行為應該對一個小型回送（loopback）對端失敗，而重連競爭（race）應該在一個可重現的網路排程下失敗。

### 單元與元件測試

實作旁的測試涵蓋配置驗證、狀態轉移、速率限制、退避、重試預算、定界、傳輸轉換、認證、訂閱狀態與重連緩衝政策。純邏輯使用假時鐘與直接狀態模型。async task 測試使用暫停的 Tokio 時間、記憶體內雙工串流、注入的傳輸，或暫時的回送（loopback）伺服器，因此能在沒有外部服務的情況下，鍛鍊真實的 reader、writer、心跳與 controller task。

各 client 套件接著測試自身的協定邊界。HTTP 測試涵蓋請求序列化、回應標頭與主體上限、逾時、代理（proxy）行為與 URL 去識別化（redaction）。WebSocket 與原始 TCP 測試涵蓋併發傳送、活性（liveness）逾時、定界、連線世代、狀態 sink、顯式重連、重放順序與關閉競爭（race）。共享的 TLS 測試涵蓋憑證載入與一次完整的雙向 TLS（mutual TLS）交握。另一個獨立的回送（loopback）整合套件，鍛鍊明文 `ws://` 上游的 WebSocket HTTP `CONNECT` 代理（proxy）路徑。

### 屬性測試（property test）

[`proptest`](https://github.com/proptest-rs/proptest) 產生值與操作軌跡，涵蓋範例難以窮舉的不變量（invariant）。這些套件將 GCRA 決策與參考模型比對、檢查退避與重試邊界、讓傳輸訊息在兩個 WebSocket 後端間往返，並鍛鍊認證、訂閱與重連緩衝狀態機。選定的套件會將最小化後的失敗保存在 `crates/network/proptest-regressions`，使發現的案例成為永久的回歸測試。

### 確定性網路模擬

[`turmoil`](https://github.com/tokio-rs/turmoil) 測試透過 crate 的 `net` 接縫（seam），將生產用的原始 TCP 與 WebSocket client 對著模擬 TCP 型別編譯。固定的種子讓失敗可重現。壓力執行會改變 task 順序與訊息延遲，場景則注入連線中斷、分區與修復、停滯的對端、交握失敗，以及退避或恢復期間的斷線。斷言涵蓋最終狀態、嘗試上限、心跳行為、訊息順序、認證閘門（gating）與乾淨關閉。獨立的套件則在同一套模擬協定上，分別鍛鍊 Tungstenite 與 Sockudo 後端。

預設測試保留真實的 Tokio 回送（loopback）網路，並排除僅供模擬的套件。啟用 `turmoil` feature 會替換 TCP 層並納入那些套件：

```bash
cargo nextest run -p nautilus-network
cargo nextest run -p nautilus-network --features turmoil
```

## 譯註

- **frame 雙語境**：WebSocket 的 protocol frame 譯「幀」（與 developer_guide/adapters 譯文既有用法一致）；原始 TCP 的 message framing（後綴定界）譯「定界（framing）」。兩者是不同層次的概念，刻意不作同一譯名。
- **後端效能基準的數字**（量測日期、版本號與五列數據）錨定檔頭的對齊 commit；上游重跑 `BENCHMARKS.md` 後需人工再同步本頁表格。
- 用語與 developer_guide/adapters 譯文對齊：重連／心跳／退避／認證／配額採自然化中譯（不括注），`AuthTracker`、`SubscriptionState`、`request_reconnect` 等 crate 符號依機械規則保留原文。
- mosaic 消費點：Shioaji（SJ）adapter 預定走 HTTP（REST＋SSE），本頁 HTTP client 的配額分層、連線池化與 `RetryManager` 邊界即其傳輸底盤；SSE 長串流若採用，WebSocket client 的活性（liveness）與重連語義是最近的參照模型。
- 本頁為純 Rust 文檔，無 Python 範例，經查無 `nautilus_trader.(model|common).` 的 v1 殘留。
