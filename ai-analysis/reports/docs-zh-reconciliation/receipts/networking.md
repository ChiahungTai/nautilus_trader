# Receipt: concepts/networking.md 對帳（W2a 批次二）

- ZH 頁：`ai-analysis/docs-zh/concepts/networking.md`
- EN 頁：`docs/concepts/networking.md`
- 對齊基準：`6eb86259e5` → `55c0e82053`（EN blob `b43b4e9abdaa823df2c72792f36e70aa9747c0dd`）
- diff 規模：367+ / 145−（8 hunks；15 commits——含 reqwest→Hyper 傳輸替換、builders 取代建構子、dead-peer/TCP 選項、重連節流、入站大小上限、writer 容量邊界）
- 分類統計（以 EN 節為單位，節級就高）：**C 類 10 節／B 類 8 節／A 類 6 節**（共 24 節；B 類全部為新節全文翻譯）
- 風險等級：高（v2 網路層核心概念頁；API/參數/預設值/數值基準密集，C 類從寧認定）

## 逐節分類與處置

| EN 節 | 分類 | 處置 |
|---|---|---|
| 引言＋client 總表 | C | 表格 HTTP 列底層傳輸 `reqwest`→Hyper；全表重核（見要點 1） |
| H2 HTTP client | C | 重譯：Hyper client 包裝、mermaid hyper 節點、新增 Rust API 段（`http::Method` 等）（見要點 1） |
| H3 Rate limiting and requests | C | 重譯：proxy 句移出、**重試語義反轉**——舊「不自動重試」→ 新「傳輸重試涵蓋兩類」（見要點 2） |
| H3 Proxy routing | B | **全新節**翻譯（ambient proxy／`use_system_proxy`／`NO_PROXY`） |
| H3 Connection reuse and response bounds | C | 重譯：production 限定詞、固定流量控制視窗＋env var、redaction 語義反轉、`get_stream` 新段（見要點 3） |
| H3 HTTP transport benchmarks | B | **全新節**翻譯（2026-09-09 比較表四列數據逐字核對） |
| H3 Flow-control windows | B | **全新節**翻譯（65,535/2/5/8/16/32 MiB、284 MB、13 of 21、49 downloads、7 列延遲表逐字核對） |
| H2 WebSocket client 引言＋圖 | A | EN 僅連字號正規化；ZH 既有譯文保留 |
| H3 Connection modes | A | 同上；表格「擁有權」統一為 glossary B 詞形「所有權（ownership）」 |
| H3 Transport backends | C | 重譯：sockudo 代理 cell「退回 Tungstenite」→「HTTP 與 HTTPS CONNECT 通道」、連結改 crates.io、SOCKS 段升級 `:::warning`（見要點 4） |
| H3 Inbound size limits | B | **全新節**翻譯（64 MiB/16 MiB 預設、125 位元組小幀、後端差異） |
| H3 Liveness and recovery | C | 重譯：**心跳語義變更**——舊「不隱含回應期限」→ 新「配置心跳即武裝期限，未設 `heartbeat_timeout_secs` 預設三個間隔」（見要點 5） |
| H3 Reconnect throttling | B | **全新節**翻譯（3 次/滾動兩分鐘/至少 1 秒；Binance 300/5min、OKX 3/s） |
| H3 State reporting and explicit reconnect（WS） | C | 重譯：「接受 sink 的建構子」→「配置了 sink 的 client」（builders 變更）；條列化 |
| H3 Send semantics | A | 語義不變；重組段落＋blockquote→`:::warning`（EN a3115fa836 重構） |
| H3 Writer capacity（WS） | B | **全新節**翻譯（`writer_capacity` 預設 1,024、雙額度、`SendError::BufferFull`） |
| H3 Backend benchmarks | C | 重譯首尾句：「最新入庫的網路效能基準」→「WebSocket 效能基準」；尾句改「這些 WebSocket 量測不涵蓋…」（BENCHMARKS.md 已含 HTTP 結果——跨節相依敘述）；五列數據不變 |
| H2 Raw TCP socket client 引言＋圖 | A | EN 僅句構調整；ZH 既有譯文保留 |
| H3 Framing and liveness | C | 重譯：**「閒置逾時」→ `heartbeat_timeout_secs`**（三間隔預設/零值拒絕）；payload 必填新句（見要點 6） |
| H3 Connection and TLS policy | C | 補入重連節流（throttling）套用句 |
| H3 State reporting and explicit reconnect（TCP） | A | 句構重排、語義等值；ZH 既有譯文保留 |
| H3 Replay and delivery boundaries | A | 條列化＋`:::warning`；語義不變 |
| H3 Writer capacity（TCP） | B | **全新節**翻譯（含 `writer_tx` 拒絕路徑） |
| H2 TCP socket options | B | **全新節**翻譯（HTTP client keepalive 15s/15s/3、30s `TCP_USER_TIMEOUT`；WS/TCP 表 20s/10s/3、1 分鐘 Linux；見要點 7） |
| H2 Testing＋三小節 | A | 語義不變；`proptest`/`turmoil` 連結改 crates.io |

ZH overlay 節（非 EN 鏡像）：導讀內容仍準確（未提 reqwest）不動；譯註更新——基準錨定註擴為三表、新增同頁錨點慣例註、新增 blockquote→admonition 遷移註、mosaic 註補 ambient proxy 提醒、glossary B 詞形註補節流（throttling）。

## C 類重譯要點（每節最易錯三件事與處理）

1. **引言表＋HTTP client（reqwest→Hyper）**：① 表格 cell 從 `reqwest`（code span）改為 Hyper（EN 新版無 code span）——逐 cell 對齐格式；② mermaid 圖 `reqwest::Client` 節點改 `Hyper client`，其餘 5 圖機械比對＝byte-identical；③ 新增 Rust API 段三個型別（`http::Method`／`http::StatusCode`／`url::Url`）與三個回傳/錯誤型別逐字保留 code span。
2. **速率限制與請求（重試語義反轉）**：① 舊版「client 不會自動重試請求」在新版為**錯誤宣稱**——傳輸重試現在涵蓋「重用連線上傳輸前被取消的請求」與「HTTP/2 `GOAWAY(NO_ERROR)`/`REFUSED_STREAM`（兩次）」，其餘仍不重試；範圍限定詞逐字對齊；② 「HTTP status errors stay normal `HttpResponse`」加粗保留；③ `RetryManager` 邊界句（adapter 自行決定可安全重試項）語義不變但位置後移，隨新語境重排。
3. **連線重用與回應邊界**：① **redaction 語義反轉**——舊「redacted 路徑把 URL 從錯誤與日誌移除」→ 新「預設附加源點（scheme/host/port）、`redact_url(true)` 才省略；下層訊息不變、TLS 錯誤仍可能含 hostname」——沿用舊句會宣稱錯誤的隱私保證，整段重譯；② 流量控制視窗：**適應式→固定**（16 MiB/stream、32 MiB/connection）、`NAUTILUS_HTTP2_ADAPTIVE_WINDOW` 三態（true/false/未設/其他值建置失敗）逐字核對；③ `get_stream` 新段：無速率限制鍵、單一絕對期限含處理時間、dst.md 模擬連結、下載雙逾時語義。
4. **傳輸後端**：① sockudo 代理 cell 語義變更——「配置代理時退回 Tungstenite」→「HTTP 與 HTTPS `CONNECT` 通道」（sockudo 已支援 CONNECT 隧道）；② 兩個後端連結 github.com→crates.io（含測試節 proptest/turmoil 共四個）；③ SOCKS 段升級 `:::warning` 且「connects directly」加粗——譯文保留「**直接連線**」強調。
5. **活性與恢復（心跳語義變更）**：① 舊「It does not imply a response deadline」為**已移除宣稱**——新版配置心跳即武裝回應期限、未設 `heartbeat_timeout_secs` 預設三個間隔、無心跳則無預設（因果：無保證入站幀的機制）；② 新增推論句「venue 以文字 payload 回應 keepalive 會等同真實資料刷新閒置逾時→窗口僅在低於心跳間隔時有意義」；③ 零值逾時被拒＋「暴露非可選整數的 adapter 應把零映射為未設定」——映射方向（zero→unset）逐字核對。
6. **定界與活性（TCP）**：① 偵測機制改名合併——舊「閒置逾時（idle timeout）」→ 新 `heartbeat_timeout_secs`（無位元組到達即停 reader），且繼承三間隔預設/零值拒絕語義；② 新增「原始 socket 沒有 Ping 幀，因此 payload 為必填」——與 WebSocket 心跳（可選 Ping）的差異點；③ 10 MiB 未終結幀上限、`TCP_NODELAY`/Nagle 句不變——沿用既有譯文。
7. **TCP socket options（新節）**：① 三組數值不可互換——HTTP client（keepalive 15s 閒置/15s 間隔/3 次；`TCP_USER_TIMEOUT` 30s，Linux/Android/Fuchsia）vs WS/TCP 表（20s/10s/3 次；1 分鐘僅 Linux）——表格僅適用後者，正文明寫「下表適用於 WebSocket 與原始 TCP client」；② 偵測機制鏈：NAT/LB 丟狀態（無 FIN/RST）→ 寫入回 `Ok` 的假成功 → 核心約 15 分鐘 vs 本設定約 1 分鐘；③ Linux 上 `TCP_USER_TIMEOUT` 覆蓋 `TCP_KEEPCNT`（偵測隨逾時）、探測次數判準適用 macOS/Windows——平台歸屬逐字核對；「後盾（backstop）」定位句＝心跳逾時先觸發、無需配置、仍約束停滯 reader。

## 新術語待辦（glossary 補錄＝主 session 統一辦理）

- 流量控制視窗（flow-control window）——首現括注
- 環境（ambient）proxy 配置——首現括注（與既有 B 詞「環境性非確定性」同 ambient 語幹，未自行擴充 B 表）
- 震盪（flap/flapping）——首現括注（重連語境）
- 後盾（backstop）——首現括注
- 連接器（connector）——Hyper connector 語境自然化未括注（近似日常技術名詞，待 glossary 裁決）

既有待辦繼承：`AuthTracker`／`SubscriptionState` 等 crate 符號保留原文（機械規則，非 glossary 詞）。

## 待分流清單

無——EN 內容無跨頁搬移（w0-mapping 無本頁拆走節；diff 全部為就地改寫/擴充）。

## 未涵蓋變更聲明

**零**——diff 8 個 hunk 全數落入上表 24 節；EN 新增 8 節已建（代理路由、HTTP 傳輸效能基準、流量控制視窗、入站大小上限、重連節流、Writer 容量×2、TCP socket 選項），EN 節結構與 ZH 節結構一一映射。

## 驗證證據（命令＋exit code＋節錄）

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1739 link(s) all resolve
exit 0

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 6 bare B-term occurrence(s):   ← 首跑；其中 1 筆在本頁（流量控制視窗節「回送頻寬…」漏括注），已修
exit 1（首跑）→ 修後復跑：

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 3 bare B-term occurrence(s):
  developer_guide/adapters.md: 「所有權」（ownership）… 1 筆
  developer_guide/adapters.md: 「閘門」（gate）… 2 筆
exit 1（本頁 rg 計數＝0；3 筆全位於 developer_guide/adapters.md）
```

- 本頁 0 findings 硬要求：成立（修後復跑輸出無 networking.md 行）。
- 剩餘 3 筆歸因：`developer_guide/adapters.md`——本單未觸及（git status 見並行變更聲明）；屬他頁預存/並行態。
- 收尾再跑（最終樹）：`link_check` exit 0（1746 links all resolve，連結數隨並行 worker 新增內容成長仍全綠）；`term_gate` exit 1（14 筆，全位於 `developer_guide/adapters.md`——並行編輯進行中，計數 3→14 隨其暫存內容增加；`networking.md` 0 筆不變）。
- 未跑 `--drift --en-ref`（dirty tree fail-closed 設計行為；commit 後由主 session 統一驗）。

輔助機械核對（非 gate，擇要）：
- 數字/token 逐字核對：HTTP 比較表 16 個數值、流量控制表 7 列×4 欄、WebSocket 表 10 個數值、73%/82%/250%/18%/13%、所有 API/參數/預設值 token（`proxy_url` en=3/zh=3、`use_system_proxy` 2/2、`heartbeat_timeout_secs` 3/3、`writer_capacity` 3/3、`SocketStateSink` 4/4、`SendError::BufferFull` 2/2 等）——全數一致；`request_reconnect`/`AuthTracker`/`SubscriptionState` zh 多出之計數位於譯註 overlay（刻意提及）。
- mermaid 5 圖 EN↔ZH norm-line 比對：5/5 IDENTICAL。
- 舊語義殘留掃描（`自適應流量控制視窗`／`不會自動重試`／`退回 Tungstenite`／`redacted 的請求路徑`／舊 TCP 閒置逾時句式）：0 命中；`reqwest` 僅存於基準比較語境（EN 同）。

## 並行變更聲明

工作期間（兩次 term_gate 執行之間）corpus 有其他檔案被並行修改：`concepts/data/index.md`、`developer_guide/adapters.md`、`developer_guide/rust.md`、`developer_guide/spec_exec_testing.md`（git status 實證；term_gate 計數 6→3 的差異即 `developer_guide/rust.md` 的 findings 被並行修正）。本單僅修改 `ai-analysis/docs-zh/concepts/networking.md`＋本 receipt；gate 計數差異已歸因＝非本頁。

## 殘留與待辦

- 檔頭已寫入：最後對齊 `55c0e82053`＋`EN blob: b43b4e9abdaa823df2c72792f36e70aa9747c0dd`。
- 效能基準三表（HTTP 比較 2026-09-09、流量控制、WebSocket 2026-07-29）數字錨定本 commit；上游重跑 `BENCHMARKS.md` 需人工同步（譯註已載明）。
- consistency 六維單檔檢查（gate 第 7 項）與 C 類節獨立對照（EP R5）屬主 session/reviewer 流程，未在本單執行。
