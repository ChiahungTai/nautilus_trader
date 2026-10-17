# 網路（Networking）

> 原文：[docs/concepts/networking.md](../../../docs/concepts/networking.md) · 最後對齊 `55c0e82053`
> EN blob: `b43b4e9abdaa823df2c72792f36e70aa9747c0dd`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 `nautilus-network` crate 的使用者視角導覽：HTTP、WebSocket 與原始 TCP 三種共享 client，如何在底層 Rust 傳輸之上統一提供速率限制、連線重用、活性（liveness）檢查、重連控制、重放協調與有界讀取。對自建 adapter（如未來的 Shioaji adapter 將走 HTTP／SSE——mosaic 專案的消費點）而言，這是 venue client 之下的傳輸邊界：重試、退避與重連語義都在此定調，adapter 只需決定「哪些 venue 錯誤可安全重試」。互補頁：[adapters](../../../docs/concepts/adapters.md)（venue client 如何將傳輸轉為 Nautilus 領域訊息）與 developer_guide/adapters（網路 client 的整合規範）。

## 正文

NautilusTrader adapter 使用共享的 `nautilus-network` client 來處理 HTTP 請求/回應（request/response）API、WebSocket 串流，以及以後綴定界的 TCP 協定。這些 client 在底層 Rust 傳輸之上加入交易系統層級的政策：速率限制、連線重用、活性（liveness）檢查、重連控制、重放協調與有界讀取。

| Client         | 底層傳輸                            | 適用情境                               | 附加政策                                                                                          |
| -------------- | ----------------------------------- | ------------------------------------- | ------------------------------------------------------------------------------------------------- |
| HTTP           | Hyper                               | 有限的請求/回應（request/response）操作 | 分層配額、連線池化、keepalive、逾時、代理（proxy）路由與有界主體                                  |
| WebSocket      | `tokio-tungstenite` 或 `sockudo-ws`  | 長生命週期的幀串流                    | 執行時後端選擇、配額、心跳、活性（liveness）檢查、重連與 session fence                            |
| 原始 TCP socket | Tokio 與 `rustls`                   | 以後綴定界的位元組串流                | 定界（framing）、初始重試、心跳、活性（liveness）檢查、重連與有序重放                              |

[Adapters 指南](../../../docs/concepts/adapters.md)說明 venue client 如何將這些傳輸轉換為 Nautilus 領域訊息。本頁涵蓋該邊界之下的共享傳輸行為。

## HTTP client

[`HttpClient`](../../../crates/network/src/http/client.rs) 包裝一個可重用的 Hyper client，以及一或多個共享速率限制器。一個請求會先等待所有適用的配額，內部 client 才建立並執行它。

```mermaid
flowchart LR
    adapter[Adapter HTTP client]

    subgraph network[nautilus-network]
        client[HttpClient]
        limiter[RateLimiter]
        inner[InnerHttpClient]
    end

    hyper["Hyper client<br/>pool and keepalive"]
    endpoint[HTTP endpoint]

    adapter --> client
    client -->|await quotas| limiter
    client -->|execute| inner
    inner <--> hyper
    hyper <--> endpoint
```

外層 client 套用配額政策。可重用的內部 client 擁有連線與回應政策。

Rust API 暴露 `http::Method`、`http::StatusCode` 與 `url::Url`。請求回傳 `HttpResponse` 或 `HttpResponseStream`，失敗回傳 `HttpClientError`。

### 速率限制與請求

速率限制器採用通用單元速率演算法（generic cell rate algorithm，GCRA），附帶一個預設配額與可選的逐鍵覆寫。一個請求可攜帶多個鍵（例如一個端點加一個委託（order）範圍），並同時等待全部。多個限制器讓單一請求消耗彼此獨立的預算，例如 per-IP 與 per-account 限制。跨 HTTP client 共享這些限制器的 `Arc` 值，可讓預算成為行程層級共享，而不是每條連線各有一份額度。

client 接受預設與逐請求的標頭、允許重複取值的查詢參數、原始請求主體，以及 `GET`、`POST`、`PUT`、`PATCH` 與 `DELETE` 方法。client 層級的逾時套用於所有請求，除非某個請求自帶逾時。

**HTTP 狀態錯誤仍是正常的 `HttpResponse` 值**，讓各 adapter 能自行詮釋 venue 的回應主體與重試規則。傳輸重試涵蓋：

- 在重用連線上、於傳輸開始前被取消的請求。
- 遠端 HTTP/2 `GOAWAY(NO_ERROR)` 或 `REFUSED_STREAM` 錯誤，允許重試兩次。

其他傳輸失敗與 HTTP 狀態碼不會觸發重試。adapter 可以用另一個獨立的 [`RetryManager`](../../../crates/network/src/retry.rs) 包裝可重試的操作，但哪些 venue 錯誤與操作可以安全重試，必須由 adapter 自行決定。

### 代理路由（proxy）

預設上，client 會遵循環境（ambient）代理（proxy）配置。在 `use_system_proxy` 維持預設 `true` 且未明確設定 `proxy_url` 時，請求使用 `HTTP_PROXY`、`HTTPS_PROXY` 或 `ALL_PROXY`（含小寫變體）所指名的代理（proxy）。被 `NO_PROXY` 命中的目的地會繞過該代理（proxy）。

這項預設刻意信任行程環境：控制該環境的行為者，就能選擇那個觀察所有明文 HTTP 流量、以及承載 HTTPS 之 `CONNECT` 通道的代理（proxy）。

可選的明確 `proxy_url` 同時套用於 HTTP 與 HTTPS 流量，且永遠優先於環境查找。傳入 `use_system_proxy(false)` 會停用環境查找，因此只有在 `proxy_url` 未設定時，請求才會直接連線。

### 連線重用與回應邊界

每個正式環境（production）的 `HttpClient` 啟用 `TCP_NODELAY`、每個 host 最多保留 32 條閒置連線，並將閒置連線保留至多 60 秒。HTTP/2 連線即使在閒置時也每 30 秒送出 keepalive 探測。重用 client 可保留連線池，避免每個請求都重新進行一次 TCP 與 TLS 交握。

HTTP/2 連線採固定流量控制視窗（flow-control window）：每 stream 16 MiB、每連線 32 MiB。因此，在 client 確認任何位元組之前，server 最多可送出 16 MiB 的回應內容。在建置 client 前設定 `NAUTILUS_HTTP2_ADAPTIVE_WINDOW=true` 可改選 Hyper 的自適應視窗；值為 `false` 或變數未設定時維持固定視窗，任何其他值會使 client 建置失敗。[流量控制視窗](../../../docs/concepts/networking.md#flow-control-windows)一節說明這些尺寸的選定理由。

緩衝式回應包含狀態碼、建立 client 時選定的標頭名稱（僅此清單），以及原始的主體位元組。宣告大小超過 100 MiB 的主體會在讀取之前被拒。對分塊（chunked）或無界的回應，一旦累積位元組將跨越相同上限就立即停止。

client 只會把請求源點（scheme、host 與 port）加進傳輸錯誤與回應串流的診斷訊息；userinfo、路徑、查詢字串與片段都不進入這個 URL 背景。設定 `HttpClient::builder().redact_url(true)` 可省略附加的源點。來自下層的請求與診斷訊息不變；TLS 憑證錯誤與相依套件日誌仍可能包含 hostname。

`HttpClient::get_stream` 回傳狀態與主體分塊（chunk），不會累積完整回應，也不套用緩衝大小上限。單一絕對期限涵蓋標頭與整個主體，包括處理各分塊（chunk）所耗的時間。此路徑不提供速率限制鍵，因此不消耗任何配額。丟棄未完成的回應會釋放該次交換（exchange），[在模擬環境下](../../../docs/concepts/dst.md#simulated-http-and-websocket-transport)也包括其持有的連線 task。資料集下載走這條路徑，先串流到暫存檔再重新命名。下載對回應標頭與每次主體讀取分別配置逾時，使持續有進度的傳輸可以超過該時長。

### HTTP 傳輸效能基準

[HTTP 效能比較](../../../crates/network/benches/BENCHMARKS.md#http-transport-comparison)量測於 2026-09-09，在 AMD Ryzen Threadripper 9980X 上比較先前的 Reqwest 0.13.4 client 與直接的 Hyper 實作。兩者運行於同一個 `bench-lto` binary，採 fat LTO 與單一 codegen unit。CPU governor 為 `performance`、ASLR 逐行程停用，client 與 server 執行緒釘選於不同的實體核心。採納的 session 內沒有取樣到 Cargo 或編譯器活動。

五個獨立 session 對每個工作負載提供 60 組成對樣本。下表 64 KiB 案例摘要了並行數 1 與 16 的 GET 與 POST；完整報告另含 1 KiB 與 1 MiB 回應、p99 值、不確定區間與資源量測。

| 64 KiB 工作負載    | Reqwest req/s | Hyper req/s | 成對吞吐量變化 | 成對 p99 變化 |
| ------------------ | ------------- | ----------- | -------------- | ------------- |
| GET，並行 1        | 29,516        | 30,645      | +3.6%          | -3.1%         |
| POST，並行 1       | 27,054        | 28,223      | +4.1%          | -3.4%         |
| GET，並行 16       | 55,870        | 55,460      | -0.5%          | +0.4%         |
| POST，並行 16      | 47,779        | 47,631      | -0.3%          | +0.2%         |

吞吐量欄位為樣本摘要的中位數；變化欄為同輪成對比值的中位數。吞吐量變化為正、且 p99 變化為負者，表示 Hyper 較優。

1 KiB 與 64 KiB 回應的串行吞吐量提升 3.6% 至 5.0%；並行案例介於 -2.6% 到 +0.2%，且 1 KiB 並行 POST 案例的成對 p99 增加 1.8%。這些結果支持「串行有小幅改善、部分並行工作負載有效能回歸」的結論。

此基準在回送（loopback）HTTP/1.1 上執行完整請求，並驗證回應主體、狀態、標頭與連線重用。它排除 TLS、HTTP/2、代理（proxy）、WAN 延遲與 adapter 解析，因此結果並不確立全面性的生產環境加速。

### 流量控制視窗

HTTP/2 流量控制限制 server 在 client 確認之前可送出的回應資料量。每個來回最多交付一個視窗，因此在長路徑上，決定下載速度的是視窗而非鏈路。Hyper 提供兩種模式：

- 自適應視窗從 65,535 位元組起跳，隨 PING 探測量測頻寬延遲積而成長至 16 MiB，並以 SETTINGS 幀調高視窗。
- 固定視窗保持不變。Hyper 的預設為每 stream 2 MiB、每連線 5 MiB。

`HttpClient` 使用每 stream 16 MiB、每連線 32 MiB 的固定視窗。自適應視窗曾造成兩個問題：

- Cloudflare 重設：Cloudflare 前置於 `api.tardis.dev`，該端點供應 284 MB 未壓縮的 Deribit 金融商品（instrument）清單。使用自適應視窗時，21 次下載中有 13 次在主體中途被重設；使用 2、8 或 16 MiB 固定視窗的 49 次下載全部完成。證據指向自適應成長的探測與 SETTINGS 流量是觸發因子，而非視窗大小。
- 新連線緩慢：每個大於 65,535 位元組的主體在視窗成長期間都需要額外來回。在 100 ms RTT 下，新連線上的 1 MiB 回應自適應視窗需時 616 ms，固定視窗需時 207 ms。

Hyper 的固定預設避開了兩個問題，但每個來回最多交付 2 MiB，大主體因此變慢。一個本地基準在回送（loopback）上經 TLS 比較各設定，並以中繼器加入來回延遲。下表為 100 ms RTT 的案例，單位是中位數毫秒：

| 主體   | 連線   | 自適應 | 固定 2 MiB | 固定 8 MiB | 固定 16 MiB |
| ------ | ------ | ------ | ---------- | ---------- | ----------- |
| 64 KiB | 新建   | 308    | 206        | 206        | 206         |
| 1 MiB  | 新建   | 616    | 207        | 207        | 207         |
| 4 MiB  | 新建   | 875    | 413        | 209        | 208         |
| 16 MiB | 新建   | 1,185  | 1,037      | 416        | 211         |
| 1 MiB  | 已暖機 | 154    | 103        | 104        | 103         |
| 4 MiB  | 已暖機 | 105    | 310        | 105        | 105         |
| 16 MiB | 已暖機 | 212    | 935        | 315        | 108         |

已暖機（warm）連線先前已服務過三次同尺寸請求，讓自適應視窗有時間成長。16 MiB 的 stream 視窗等於自適應上限，因此回應從第一個來回就取得該容量，且沒有探測流量。

測試涵蓋 20、100 與 250 ms RTT、32 KiB 到 16 MiB 的主體、以及新建與已暖機連線。固定 16 MiB 在 1 ms 內追平或勝過自適應與 Hyper 預設中較快者；固定 8 MiB 對 16 MiB 主體需要兩到三倍時間。32 MiB 的連線視窗讓同一連線上的兩個大回應各自用滿一個 stream 視窗。

在流量控制施加背壓之前，讀取緩慢的呼叫端每 stream 最多可收到 16 MiB、每連線最多 32 MiB；自適應視窗對兩者各至多 16 MiB。

回送（loopback）頻寬實際上無限，因此該基準會高估大主體的增益。在真實鏈路上，只有當視窗小於頻寬乘以 RTT 時，視窗才限制吞吐量。在 100 ms RTT 下，2 MiB 大約允許 20 MiB/s，16 MiB 大約 160 MiB/s。[HTTP/2 流量控制基準](../../../crates/network/benches/BENCHMARKS.md#http2-flow-control-windows)有完整表格、方法與 Cloudflare 執行記錄。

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

| 模式             | Reader 所有權（ownership） | 自動重連               | 活性（liveness）行為                            |
| --------------- | ------------------------- | ---------------------- | ----------------------------------------------- |
| 處理器（handler） | 內部回呼（callback）task   | 指數退避與抖動（jitter） | 心跳與應用資料閒置逾時                          |
| 串流             | 呼叫端持有的 reader        | 停用                   | 呼叫端回報失敗並自行替換 client                 |

處理器（handler）模式是長生命週期 adapter 連線的常見選擇。串流模式適合需要直接對串流施加背壓、或自帶協定專屬重連序列的 adapter。

### 傳輸後端

`WsTransport` 抽象將文字、二進位、Ping、Pong 與 Close 幀連同傳輸錯誤一併標準化。`WebSocketConfig.backend` 在執行時選擇任一後端：

| 後端                                                         | 可用性                        | Upgrade 標頭                       | 代理（proxy）行為                |
| ------------------------------------------------------------ | ----------------------------- | ---------------------------------- | -------------------------------- |
| [`tokio-tungstenite`](https://crates.io/crates/tokio-tungstenite) | 永遠編譯                     | 經由 WebSocket 交握傳遞            | HTTP 與 HTTPS `CONNECT` 通道     |
| [`sockudo-ws`](https://crates.io/crates/sockudo-ws)               | 開啟 `transport-sockudo` feature 時為預設 | 經由本地 HTTP/1.1 交握傳遞         | HTTP 與 HTTPS `CONNECT` 通道     |

停用預設 Cargo feature 會移除 `sockudo-ws`，使 Tungstenite 成為預設。兩個後端對 `wss://` 連線都使用 `rustls`，並在 Nautilus 自行建立 TCP 串流的路徑上設定 `TCP_NODELAY`。

:::warning
可識別的 SOCKS 代理（proxy）URL 會記錄警告並**直接連線**，因為 WebSocket 的 SOCKS 通道尚未實作。畸形的代理（proxy）URL 與其他不支援的協定會回傳錯誤。
:::

### 入站大小上限

`WebSocketConfig.max_message_size_bytes` 與 `WebSocketConfig.max_frame_size_bytes` 為單一連線限制入站訊息與幀 payload 的大小。保持未設定，即沿用各後端目前的預設配置：**每訊息 64 MiB、每幀 16 MiB**。

幀上限約束單一入站幀的記憶體。兩個後端都是在該幀 payload 讀取之後才套用訊息上限，因此較低的訊息上限並不會縮小緩衝區。零值會在 builder 上、以及處理器（handler）與串流兩條連線路徑上被拒。

超過訊息上限且仍在幀上限內的訊息，會以 `MessageTooLarge` 使讀取失敗。幀上限與單一幀行為依後端而異：

- **Sockudo**：超過幀上限的幀先以 `FrameTooLarge` 失敗。Sockudo 對分片訊息套用訊息上限，而對已完成的單一幀訊息，僅在設定了 `max_message_size_bytes` 時才套用。其小幀解析器在整個幀（不超過 125 位元組）已進入緩衝時會跳過幀上限，因此該情況並非可靠的拒絕。
- **Tungstenite**：每一次幀超限都以 `MessageTooLarge` 回報。

### 活性（liveness）與恢復

配置的心跳會以固定間隔送出 RFC 6455 Ping 或 venue 專屬的文字訊息。配置心跳同時會武裝一個回應期限：client 預期對端回答，因此未設定的 `heartbeat_timeout_secs` 預設為三個間隔。設定該欄位可選擇不同的窗口。沒有心跳的傳輸不會有預設值，因為沒有機制能保證讓窗口保持開啟所需的入站幀。

**心跳逾時**在每個入站幀（包括 Ping 與 Pong）上重置，因此能偵測完全停止發送的對端。另一個獨立的**閒置逾時**只在文字或二進位應用資料上重置，因此控制流量無法掩蓋一條已沉默的市場資料串流。venue 若以文字 payload 回應 keepalive，該回應會與真實資料一樣刷新閒置逾時。因此這個窗口只有在低於心跳間隔時才有意義。

逾時未設定即關閉該項偵測；唯一的例外是：在已配置心跳的前提下，未設定的 `heartbeat_timeout_secs` 仍推導為三個間隔。零值逾時會被拒。暴露非可選整數的 adapter 應把零映射為未設定，而不是直接傳入。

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

writer 會在 controller 啟動其 reader 並發布重連通知之前，先安裝替換 sink。連線世代（epoch）隨每次 sink 替換前進。reader 端的 fence 會丟棄來自退役 session 的幀，而具世代感知的處理器（handler）與傳送，讓 adapter 能把工作綁定到產生它的那條傳輸。可變動的重連標頭可套用到之後的交握，而不干擾活躍中的連線。

adapter 可註冊 `AuthTracker`，讓斷線使認證失效。也可以讓重連緩衝以該 tracker 為閘門（gate），使訊息等待新 session 完成認證，並在認證失敗時丟棄剩餘緩衝。`SubscriptionState` 則另行記錄已確認、待訂閱與待退訂的意圖，供 adapter 驅動的重新訂閱；它本身絕不送出協定訊息。

### 重連節流（throttling）

一旦在滾動的兩分鐘窗口內發生三次重連嘗試，之後每次嘗試至少等待一秒，與配置的退避無關。此窗口純以時間計算。存續超過穩定性門檻的替換連線仍會重置退避與嘗試計數，且這不影響該下限。窗口內的嘗試降到三次以下後，節流（throttling）會自行解除。

venue 對每個 IP 的新連線設有速率限制（Binance 每五分鐘允許 300 條連線，OKX 每秒三條）。因此，未節流（throttling）的重連循環可能把一次暫時斷線放大成 IP 層級的限流或封禁，波及該位址後面的每個 client。任何窗口內的前三次嘗試不會產生額外的節流（throttling）延遲，配置的退避仍然套用。單次斷線仍可觸發立即的第一次重連。

### 狀態回報與顯式重連

配置了 `SocketStateSink` 的 client 會發布有序的 `Connected` 與 `Disconnected` 可用性邊（availability edge）：

1. 初始連線成功會發布 `Connected`。
1. 傳輸流失或被接受的重連請求會發布 `Disconnected`。
1. 成功的替換會發布 `Connected`。

初始連線失敗、個別重試嘗試、重試耗盡、刻意斷線與 client 被丟棄都不會新增事件。該 sink 描述的是傳輸可用性，而非所有內部 `ConnectionMode` 轉移。

其回呼（callback）同步執行並將各邊序列化，因此必須迅速回傳，且不得透過同一個 sink 再請求其他轉移。

`request_reconnect()` 以原子方式要求處理器（handler）模式的 controller 替換其活躍傳輸。可複製的 `WebSocketReconnectHandle` 讓 adapter task 在不持有 client 的情況下擁有相同能力，並區分已接受、已在重連、正在關閉、已關閉與不支援的請求。被接受的請求會使已註冊的認證狀態失效，並在替換連線生效之前發布 `Disconnected`。串流模式回報 `Unsupported`，因為其 reader 由呼叫端持有。

### 傳送語義

應用層的文字與二進位傳送會先等待其速率限制鍵與一條活躍連線。普通的傳送方法在幀入列後即回傳，因此**成功不證明已送達**。

writer 對重連期間或寫入失敗後緩衝的應用訊息保持 FIFO 順序，並在替換連線上重放它們。控制幀屬於它當初發出的那條連線，因此失敗的 Ping、Pong 或 Close 會被丟棄而不是重放。

這個記憶體內緩衝提供的是重連連續性，而非持久（durable）或恰好一次（exactly-once）的交付。

所有權（ownership）綁定的文字傳送接受一個預期的連線世代，並等待 writer 的結果。所有權（ownership）變更時即失敗，且絕不在另一條連線上重放。連線綁定的 Pong 傳送使用相同的世代檢查，因此回應不可能洩漏到「收到其 Ping 的那條連線」以外的連線上。

:::warning
若綁定的寫入在開始後逾時，**交付結果即為未定**，呼叫端不得盲目重試。
:::

### Writer 容量

`WebSocketConfig::writer_capacity` 限制普通訊息在 writer 佇列、在途（in-flight）寫入與重連緩衝的合計量，預設為 1,024 則訊息。

所有權（ownership）綁定傳送、keepalive 與控制幀共享另一個同大小的額度，使重放填滿普通額度時認證仍能進行。額度滿時，會在入列前以 `SendError::BufferFull` 拒絕新的傳送。這些上限限制的是**訊息數，而非 payload 位元組數**。

### 後端效能基準

[WebSocket 效能基準](../../../crates/network/benches/BENCHMARKS.md)量測於 2026-07-29。以下 512 B 結果，是在同一台 AMD Ryzen Threadripper 9980X 主機上三次連續執行的中位數：

| 指標                              | `tokio-tungstenite 0.30.0` | `sockudo-ws 2.0.1`       |
| --------------------------------- | -------------------------: | -----------------------: |
| 往返文字延遲，p99                 | 3.305 us                   | 0.651 us                 |
| 單向二進位叢發（burst）延遲，p99  | 17.647 us                  | 15.053 us                |
| 文字接收吞吐量                    | 7.187 million messages/s   | 8.504 million messages/s |
| 文字傳送吞吐量                    | 6.400 million messages/s   | 7.207 million messages/s |
| 文字往返吞吐量                    | 0.530 million messages/s   | 1.852 million messages/s |

在量測的 64 B、512 B 與 4,096 B payload 中，`sockudo-ws 2.0.1` 將往返 p99 延遲降低了 73% 至 82%。在 512 B 時，它多處理了 18% 的接收、13% 的傳送與 250% 的往返。

這些是在既已建立、未壓縮的 1 MiB 記憶體內 Tokio 雙工串流上進行的後端幀傳輸微基準測試。它們排除 DNS、TCP 連線建立、TLS、HTTP upgrade、核心網路 I/O、外部延遲、keepalive 流量，以及重連中的 client 生命週期。這些 WebSocket 量測不涵蓋 HTTP 或原始 TCP client，其絕對值只應在同一台機器上互相比較。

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

writer 擁有定界與重放順序。adapter 收到的是已剝除配置後綴的完整訊息。

### 定界與活性（liveness）

後綴至少須包含一個位元組，且雙向都適用。reader 會跨多次讀取保留不完整的幀，並在叫用回呼（callback）之前剝除後綴。session 保持活躍期間，它按到達順序發出完整訊息。若一個未終結的幀增長超過 10 MiB，reader 會停止並由 controller 重連，而不是放任記憶體無限制增長。

可選的心跳 task 以固定間隔送出配置的位元組 payload；writer 對它附加與應用訊息相同的後綴。原始 socket 沒有 Ping 幀，因此 payload 為必填。

`heartbeat_timeout_secs` 在窗口期間沒有任何位元組到達時停止 reader。未設定時，若已配置心跳則預設為三個間隔，否則不啟用偵測。零值逾時會被拒。

socket 啟用 `TCP_NODELAY`，避免小協定訊息遭遇 Nagle 延遲。

### 連線與 TLS 政策

client 接受 `host:port` 或 URL 輸入，並支援明文或 TLS 模式。TLS 使用標準的 Web PKI 信任根（trust root）。憑證目錄可以加入額外受信任的根，且當它包含相符的憑證與私鑰時，可為雙向 TLS（mutual TLS）提供客戶端身分。

初始連線建立預設最多嘗試五次，每次上限 10 秒並採指數退避。

連線建立之後，傳輸流失改用可配置的重連逾時、指數退避、有界抖動（jitter），預設無限次嘗試。與 WebSocket client 相同，10 秒的穩定運行時間會重置重連週期；一旦重連開始震盪（flap），同樣的重連節流（throttling）也會約束其嘗試頻率。可選的狀態 sink 會回報語義上的連線流失與恢復。

### 狀態回報與顯式重連

可選的 `SocketStateSink` 與 WebSocket client 有相同的可用性合約。它在初始連線成功後發布 `Connected`，活躍傳輸進入重連時發布 `Disconnected`，恢復後發布 `Connected`。它省略初始失敗、個別嘗試、重試耗盡、刻意斷線與丟棄。其同步回呼（callback）必須迅速回傳，且不得透過同一個 sink 再請求其他轉移。

`request_reconnect()` 以原子方式要求 controller 替換活躍的明文或 TLS 傳輸。可複製的 `SocketReconnectHandle` 讓 adapter task 在不持有 client 的情況下提出該請求，並回報請求是否被接受；若 client 已在重連、正在關閉或已關閉，請求會被拒。被接受的請求會在喚醒 controller 之前發布 `Disconnected`；正常的重連重放與緩衝順序隨後套用到替換連線上。

### 重放與交付邊界

重連期間，writer 以 FIFO 順序緩衝應用訊息。恢復依以下順序進行：

1. 安裝替換 writer 之後，可以先送出 adapter 提供的協定重放訊息（例如登入或 session 建立序列）。
1. writer 排空緩衝的應用訊息。
1. 替換 reader 只在排空成功之後才啟動。

重連後的回呼（callback）則在 writer、緩衝與 reader 都就緒後執行。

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

:::warning
`send_bytes` 在訊息進入 writer channel 時回傳，而非對端收到時；併發的斷線仍可能阻止送達。重連重放與緩衝都屬於行程記憶體，因此需要持久（durable）或恰好一次（exactly-once）交付的協定，必須在 socket client 之上自行保證這些性質。
:::

### Writer 容量

`SocketConfig::writer_capacity` 限制佇列中、在途（in-flight）與重放訊息的合計數量，預設為 1,024。額度滿時，writer 會以 `SendError::BufferFull` 拒絕新的傳送，包括經由 `SocketClient::writer_tx` 的傳送。被接受的訊息保有其重放政策。此上限限制的是訊息數，而非 payload 位元組數。

## TCP socket 選項

WebSocket 與原始 TCP socket client 對每條對外連線套用相同的選項，包括前往 HTTP `CONNECT` 代理（proxy）的那一跳。HTTP client 使用另一個帶 `TCP_NODELAY` 的獨立 Hyper 連接器；其 keepalive 在閒置 15 秒後啟動、探測間隔 15 秒、重試三次，並在 Linux、Android 與 Fuchsia 上使用 30 秒的 `TCP_USER_TIMEOUT`。下表適用於 WebSocket 與原始 TCP client。

| 選項              | 值                              | 偵測或防止                                        |
| ----------------- | ------------------------------- | ------------------------------------------------- |
| `TCP_NODELAY`     | 啟用                            | Nagle 把小幀延遲在一個未確認的幀之後              |
| Keepalive         | 閒置 20 秒、間隔 10 秒、3 次探測 | 沒有關閉連線就消失的閒置對端                      |
| `TCP_USER_TIMEOUT` | 1 分鐘，僅 Linux                | 永遠未被確認的對外資料                            |

這些選項捕捉「停止遞送卻未關閉」的連線。NAT 或負載平衡器在丟棄狀態、既不送 `FIN` 也不送 `RST` 時，就會產生這種情況。寫入會持續成功進入傳送緩衝，並對對端永遠收不到的訊息回傳 `Ok`。核心預設大約要 15 分鐘才能偵測這種失效；這些設定把偵測縮短到大約一分鐘。

`TCP_USER_TIMEOUT` 的大小刻意超過 keepalive 探測預算。在 Linux 上它還會覆蓋 `TCP_KEEPCNT`，因此在該平台上偵測取決於逾時而非探測次數；探測次數的判準則適用於 macOS 與 Windows。

把這些選項視為後盾（backstop）。心跳逾時通常先觸發；與心跳逾時不同的是，這些選項無需配置，且仍能約束 reader task 已停止前進的連線。socket 若拒絕某個選項仍可使用，因此失敗只記錄日誌、連線照常進行。

## 測試

network crate 將演算法檢查與作業系統 I/O、模擬失敗拓撲分離。這讓失敗保持局部：狀態機不變量（invariant）應該在沒有 socket 的情況下失敗、wire 行為應該對一個小型回送（loopback）對端失敗，而重連競爭（race）應該在一個可重現的網路排程下失敗。

### 單元與元件測試

實作旁的測試涵蓋配置驗證、狀態轉移、速率限制、退避、重試預算、定界、傳輸轉換、認證、訂閱狀態與重連緩衝政策。純邏輯使用假時鐘與直接狀態模型。async task 測試使用暫停的 Tokio 時間、記憶體內雙工串流、注入的傳輸，或暫時的回送（loopback）伺服器，因此能在沒有外部服務的情況下，鍛鍊真實的 reader、writer、心跳與 controller task。

各 client 套件接著測試自身的協定邊界。HTTP 測試涵蓋請求序列化、回應標頭與主體上限、逾時、代理（proxy）行為與 URL 去識別化（redaction）。WebSocket 與原始 TCP 測試涵蓋併發傳送、活性（liveness）逾時、定界、連線世代、狀態 sink、顯式重連、重放順序與關閉競爭（race）。共享的 TLS 測試涵蓋憑證載入與一次完整的雙向 TLS（mutual TLS）交握。另一個獨立的回送（loopback）整合套件，鍛鍊明文 `ws://` 上游的 WebSocket HTTP `CONNECT` 代理（proxy）路徑。

### 屬性測試（property test）

[`proptest`](https://crates.io/crates/proptest) 產生值與操作軌跡，涵蓋範例難以窮舉的不變量（invariant）。這些套件將 GCRA 決策與參考模型比對、檢查退避與重試邊界、讓傳輸訊息在兩個 WebSocket 後端間往返，並鍛鍊認證、訂閱與重連緩衝狀態機。選定的套件會將最小化後的失敗保存在 `crates/network/proptest-regressions`，使發現的案例成為永久的回歸測試。

### 確定性網路模擬

[`turmoil`](https://crates.io/crates/turmoil) 測試透過 crate 的 `net` 接縫（seam），將生產用的原始 TCP 與 WebSocket client 對著模擬 TCP 型別編譯。固定的種子讓失敗可重現。壓力執行會改變 task 順序與訊息延遲，場景則注入連線中斷、分區與修復、停滯的對端、交握失敗，以及退避或恢復期間的斷線。斷言涵蓋最終狀態、嘗試上限、心跳行為、訊息順序、認證閘門（gating）與乾淨關閉。獨立的套件則在同一套模擬協定上，分別鍛鍊 Tungstenite 與 Sockudo 後端。

預設測試保留真實的 Tokio 回送（loopback）網路，並排除僅供模擬的套件。啟用 `turmoil` feature 會替換 TCP 層並納入那些套件：

```bash
cargo nextest run -p nautilus-network
cargo nextest run -p nautilus-network --features turmoil
```

## 譯註

- **frame 雙語境**：WebSocket 的 protocol frame 譯「幀」（與 developer_guide/adapters 譯文既有用法一致）；原始 TCP 的 message framing（後綴定界）譯「定界（framing）」。兩者是不同層次的概念，刻意不作同一譯名。
- **效能基準的數字**（HTTP 比較表量測日期 2026-09-09 與四列數據、流量控制視窗兩表、WebSocket 表量測日期 2026-07-29 與五列數據）錨定檔頭的對齊 commit；上游重跑 `BENCHMARKS.md` 後需人工再同步本頁表格。
- 原文同頁錨點 `[Flow-control windows](#flow-control-windows)` 已改指原文路徑＋錨點（譯文標題為中文、GitHub 式錨點不匹配；同 logging/event_sourcing 頁慣例）。
- 原文三處強調式 callout 已由 blockquote 改為 `:::warning` admonition（上游 a3115fa836 重構），譯文隨之改用 corpus 慣例的 admonition 形式，不再保留英文原文引文。
- **重試段落的節位差異**：傳輸重試段（「HTTP 狀態錯誤仍是正常的 `HttpResponse` 值」起至 `RetryManager` 句尾）在譯文位於「速率限制與請求」節尾；EN 原文同段位於 Proxy routing 節尾。此排版承襲 W2a 前譯文——W2a 於其後新增「代理路由（proxy）」節，EN 則將 Proxy routing 插在速率限制與重試塊之間（上游章節歸屬本身可疑）；譯文保留重試屬「請求」語義的節位選擇，特此記錄。
- 用語與 developer_guide/adapters 譯文對齊：重連／心跳／退避／認證／配額採自然化中譯（不括注）；節流（throttling）依 glossary B 類逐次括注；`AuthTracker`、`SubscriptionState`、`request_reconnect`、`writer_capacity` 等 crate 符號依機械規則保留原文。
- mosaic 消費點：Shioaji（SJ）adapter 預定走 HTTP（REST＋SSE），本頁 HTTP client 的配額分層、連線池化與 `RetryManager` 邊界即其傳輸底盤（注意環境（ambient）代理（proxy）預設會讀取部署環境的 `HTTP_PROXY` 等變數）；SSE 長串流若採用，WebSocket client 的活性（liveness）與重連語義是最近的參照模型。
- 本頁為純 Rust 文檔，無 Python 範例，經查無 `nautilus_trader.(model|common).` 的 v1 殘留。
