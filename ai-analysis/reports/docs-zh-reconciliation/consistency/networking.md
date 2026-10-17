# 文檔品質檢查報告 — networking.md

**檔案**: `ai-analysis/docs-zh/concepts/networking.md`（449 行，working tree 未 commit 版本；工單記 437 行，計數過時非文檔缺陷）
**基準**: EN `docs/concepts/networking.md`（633 行）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2a 對帳後複驗
**整體評分**: **94/100**

## 機械驗證證據

| 檢查 | 命令 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object docs/concepts/networking.md` | `b43b4e9abdaa823df2c72792f36e70aa9747c0dd` ＝ 檔頭記錄 blob → **對齊新鮮** |
| 對齊 commit | `git cat-file -t 55c0e82053` | `commit`（Release Rust crates 0.66.0…）→ 存在 |
| 引用路徑 | 逐一 `[ -e ]` 10 個 repo 相對路徑 | 全部 OK（glossary、README、adapters、dst、4 個 crate 源碼連結、BENCHMARKS.md、proptest-regressions） |
| 跨檔錨點 | `rg '^#{1,6}'` 於目標檔 | `#http-transport-comparison`（BENCHMARKS.md:124）、`#http2-flow-control-windows`（:236）、`#simulated-http-and-websocket-transport`（dst.md:250）全存在 |
| mermaid | 抽取 ```mermaid 區塊逐塊比對 | zh=5 en=5，**5/5 位元組級相同** |
| 表格數字 | cell 級 diff（含符號/單位值） | 7 張表數值格全相同，差異僅中譯標籤格 |

## 檢查結果

### 1. 自洽性 ⚠️

術語高度統一：活性（liveness）、節流（throttling）、處理器（handler）、回呼（callback）、回送（loopback）、抖動（jitter）、競爭（race）、閘門（gate）、所有權（ownership）、定界（framing）、後盾（backstop）全頁逐次括注一致。數字跨節一致：16/32 MiB 視窗（L76/L110/L131 三處）、心跳三間隔預設（L211/L215/L334）、10 秒穩定門檻（L217/L344）、`writer_capacity` 1,024（L273/L398）、重連節流 3 次/2 分鐘/1 秒下限（L239/L241/L344）。

兩處括注缺口：（proxy）標題未括注（見 🟡-2）、環境（ambient）兩處未括注（見 🟢-1）。

### 2. 矛盾性 ✅

**三處語義反轉複驗全部乾淨**（對照 `git show HEAD:` 舊版逐項確認舊語義已消失）：

| 反轉 | 舊語義（HEAD 版） | 新語義（現版） | 殘留 |
| --- | --- | --- | --- |
| 重試 | 「client 會回報傳輸與逾時失敗，但**不會自動重試**請求」（舊 L54） | 傳輸重試涵蓋兩案例：重用連線上傳輸前取消、`GOAWAY(NO_ERROR)`/`REFUSED_STREAM` 允許重試兩次；其他傳輸失敗與狀態碼不觸發（L57-62） | 無 — 全頁 12 處「重試」逐一複核，語義全部相容 |
| redaction | 「可使用**去識別化（redacted）的請求路徑，將 URL 從傳輸錯誤與日誌中移除**」（舊 L60） | 預設**附加**請求源點（scheme/host/port）至診斷訊息；`redact_url(true)` 才**省略**源點；下層訊息不變（L80） | 無 — 「去識別化」僅存於 L80（新語義本身）與 L424（測試覆蓋面） |
| 心跳 | 「它**不隱含任何回應期限**。處理器模式**可再加上**心跳逾時」（舊 L123）；TCP 段僅有閒置逾時（舊 L228） | 配置心跳**同時武裝回應期限**，未設定 `heartbeat_timeout_secs` 推導為三間隔；無心跳則無預設；零值被拒（L211/L215/L334） | 無 — 全頁 13 處「心跳」複核，與 TCP options 的「心跳逾時通常先觸發」（L414）相容 |

其餘無矛盾：狀態錯誤＝正常 `HttpResponse` 與「不觸發重試＋adapter 自決」（L62）及導讀（L9）三方一致；三層 keepalive（HTTP/2 PING 30s L74、HTTP client TCP keepalive 15/15/3 L402、WS/TCP 20/10/3 L407）各自陳述無混淆（與 EN 同構）。

### 3. 順序（對照 EN）⚠️

章節結構與 EN 完全同序（26 個標題逐一對位；ZH 的 導讀/正文/譯註 為 corpus 包裹層）。段落順序一處偏差：

- **🟡-1**：重試段落塊（ZH L57-62）位於「速率限制與請求」節尾；EN 同塊（L72-80）位於 "### Proxy routing" 節尾（EN L59 開節、L82 下一節）。git diff 證實此排版承自 W2a 前舊版——W2a 在其後**新增**「代理路由」節，EN 則是把 Proxy routing 插在速率限制與重試塊之間（上游章節歸屬本身可疑）。ZH 歸屬（重試屬「請求」語義）拓撲上更合理，但**未在譯註記錄此偏差**。

### 4. 自包含 ✅

檔頭 blob 與當前 EN hash-object 相等（fresh）；對齊 commit 存在。10 個 repo 相對連結全存在；3 個跨檔錨點全存在。`developer_guide/adapters` 純文字指標（L9/L443）解析為既有檔案。譯註 L445 已記錄同頁錨點改指 EN 路徑的理由。讀者無需額外資訊可理解。

### 5. 內容精準度 ✅

- **API 符號逐字**：`use_system_proxy`、`proxy_url`、`NO_PROXY`、`NAUTILUS_HTTP2_ADAPTIVE_WINDOW`、`redact_url(true)`、`get_stream`、`heartbeat_timeout_secs`、`max_message_size_bytes`/`max_frame_size_bytes`、`writer_capacity`、`writer_tx`、`send_bytes`、`request_reconnect()`、`AuthTracker`、`SubscriptionState`、`WebSocketReconnectHandle`/`SocketReconnectHandle`、`SocketStateSink`、`ConnectionMode`、`SendError::BufferFull`、`MessageTooLarge`/`FrameTooLarge`、`HttpResponse(Stream)`/`HttpClientError`、`RetryManager`、`WsTransport`、`Connected`/`Disconnected`/`Unsupported`、`TCP_NODELAY`/`TCP_USER_TIMEOUT`/`TCP_KEEPCNT` 等全與 EN 逐字相同。
- **基準數字表**（工單重點 3）：HTTP 表 16 值（4 列×4 數值欄）、流量控制表 7×4=28 值、WebSocket 表 10 值（5×2）——cell 級機械 diff 與 EN 完全相同（差異僅中譯標籤格）。正文引用與表一致：616/207 ms（L113 ↔ 表 L120）、3.6–5.0%／-2.6%~+0.2%／1.8%（L99）、73–82%／18/13/250%（L289）、20/100/250 ms RTT（L129）、2 MiB≈20 MiB/s／16 MiB≈160 MiB/s（L133）。
- **mermaid**（工單重點 4）：5/5 位元組級相同（HTTP flowchart、WS flowchart、stateDiagram、TCP flowchart、sequenceDiagram），語法完整、節點標籤依慣例保留英文。
- 預設值逐字核對：GCRA、32 閒置連線/60s、100 MiB、64 MiB/16 MiB 入站上限、125 位元組、10 MiB 未終結幀、5 次/10 秒初始連線、300 條/5 分鐘（Binance）、3 條/秒（OKX）、~15 分鐘→~1 分鐘（核心偵測）皆與 EN 相同。

### 6. Signal/Noise Ratio ✅

導讀與譯註為 high signal：mosaic/Shioaji 消費點與 ambient proxy 部署警示（L9/L448）、基準表手動再同步義務（L444）、frame/定界雙語境決策理由（L443）、錨點改寫理由（L445）、glossary 分類對齊聲明（L447）。無 low-noise bloat：無 >5 行程式碼範例（僅 2 行 cargo 命令）、無 EN 之外的 API 簽名傾倒。基準表為 EN 設計的 spec 承載內容，非冗餘。

### 8 個新節銜接（工單重點 2）

代理路由（總表 L17、測試 L424、SOCKS 警告 L195、CONNECT 跳 L402、譯註 L448 五處互指）、流量控制視窗（L76 正向連結＋L133 回指 BENCHMARKS.md）、入站大小上限（導讀「有界讀取」L9/L13 承接）、重連節流（TCP 節 L344 明示「同樣的節流」）、TCP socket 選項（與心跳逾時關係 L414、與 HTTP client 差異 L402）、HTTP/後端效能基準（量測方法與局限聲明齊全）——與既有節銜接完整，無孤立新節。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | 順序（偏差未記錄） | L57-62 vs EN L72-80 | 重試段落塊歸屬「速率限制與請求」節尾；EN 歸屬 "Proxy routing" 節尾。承自 W2a 前排版、拓撲上更合理，但譯註未記錄，後續對帳可能誤判為 drift |
| 🟡 | 自洽（B-class 括注） | L64 | 節標題「代理路由」缺（proxy）括注——本文正文每處均括注，且同頁標題先例（L209/L237）與 corpus 慣例（synthetics「求值（hot path）」等）均於標題括注 |
| 🟢 | 自洽（括注） | L70（×2） | 「環境查找」未括注（ambient）；L66 與 L448 均作「環境（ambient）」 |
| 🟢 | 精準（譯詞） | L80 | "URL context" 譯「URL 背景」，通行譯法為「上下文」；可讀但非慣例 |
| 🟢 | 精準（連結常態化） | L428 | proptest 連結改 crates.io（EN 為 github.com/proptest-rs/proptest）；與本頁 turmoil 連結一致化的合理偏差，譯註未記錄 |

## 改善建議

1. （🟡-1）於譯註補一行：重試段落塊刻意置於「速率限制與請求」節尾（EN 將其留在 Proxy routing 節內），並註明理由——避免後續對帳誤修；或改回 EN 位置二擇一。
2. （🟡-2）標題改「代理（proxy）路由」，與正文及 corpus 標題慣例對齊。
3. （🟢）L70 兩處補（ambient）括注；L80 「URL 背景」改「URL 上下文」（可選）；L428 連結常態化補進譯註 L447 的用語條（可選）。

## 複核聲明

本次為 READ-ONLY 檢查（僅寫入本報告）；未修改目標文檔、未 commit。EN blob 驗證為當前值，若上游 `docs/concepts/networking.md` 後續變動，本報告的新鮮度結論即失效。
