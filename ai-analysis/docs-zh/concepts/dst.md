# 確定性模擬測試（DST）

> 原文：[docs/concepts/dst.md](../../../docs/concepts/dst.md) · 最後對齊 `55c0e82053` · EN blob: `cd4d2b949a020a0fe43b0c5c65445b0de770ebe3`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

<!-- 原文標題保持 "DST"；較長的標題在左側導覽中渲染不佳。 -->

## 導讀

DST（deterministic simulation testing，確定性模擬測試）在種子控制的 runtime 下執行 NautilusTrader：同一組種子、binary、配置與平台，必須產生位元級一致的可觀察行為。本頁是這份確定性合約的權威文件——先定義可重現保證與其成立的必要條件（含 [adapter DST 合約](../../../docs/concepts/dst.md#adapter-dst-contract)），再逐項說明原始碼中的接縫（seam）與靜態強制（Clippy 政策加上 `check-dst-conventions` 的七條規則）如何支撐合約，並界定[模擬的 HTTP 與 WebSocket 傳輸](../../../docs/concepts/dst.md#simulated-http-and-websocket-transport)邊界，最後明確劃出確定性終止的邊界：Python 與 FFI、跨平台、未替換的相依、傳輸範圍限制、訊號與 adapter。DST 是 Rust 原生測試層，與單元、整合、屬性與驗收測試互補而非取代。已譯的 [developer_guide/testing.md](../../../docs/developer_guide/testing.md)「DST 準備（DST readiness）」節是本合約的上游使用側視角，適合先讀。

## 正文

確定性模擬測試在種子控制的 runtime 下執行 NautilusTrader。本指南定義：

- 種子控制執行的可重現保證。
- 這些保證所需的條件。
- 強制此合約的原始碼接縫（seam）與檢查。
- 確定性執行終止的路徑。

每項宣稱都附原始碼位置，讓使用者與稽核者能對照程式碼檢驗合約。

:::note
依賴 NautilusTrader 確定性的下游 harness，消費的是其釘選 NautilusTrader commit 當下版本的本文件。對本文件的變更，對這些消費者而言就是合約變更，應以合約變更的方式審查。
:::

## DST 是什麼

DST 控制併發系統中的非確定性來源。在以下定義的合約內，單一種子決定 task 排程、計時器觸發與隨機值。相同種子、binary、配置與平台的兩次執行，會產生完全相同的可觀察行為。記下失敗的種子，即可重放同一場執行。

> Two runs with the same seed, binary, configuration, and platform produce identical observable
> behavior. Record a failing seed to replay the same execution.

傳統的 async runtime 從周遭行程狀態取得排程決策，包括：

- task 喚醒順序。
- 計時器解析度。
- OS 執行緒排程。
- 隨機化的 hash 種子。

傳統 test harness 不控制這些來源，因此一次出現在 CI 中的競爭情況（race condition）可能難以重現。DST 以種子化的偽隨機序列取代它們。不同的種子探索不同的交錯；同一個種子選中同一個交錯。

[FoundationDB](https://apple.github.io/foundationdb/testing.html) 使用此模式測試生產級分散式資料庫。在 Rust 生態系中，[madsim](https://crates.io/crates/madsim) 攔截 `tokio` 原語以提供確定性排程器。

DST 針對的併發缺陷包括：

- channel 喚醒順序。
- 關閉期間的排空競爭。
- 啟動順序。
- 對帳（reconciliation）順序。
- 恢復路徑正確性。

其他測試層無法窮舉覆蓋這些交錯。確定性排程器能跨種子探索它們，並重放失敗的排程。

## 目標

| 目標 | 要求 |
| ---- | ---- |
| 種子可重現的執行 | 範圍內的 runtime 對相同種子與輸入產生相同可觀察行為。 |
| 明確的範圍 | 對真實時間、未種子化隨機性或其他非確定性的每次回退，都有文件記載。 |
| 原始碼內強制 | 靜態檢查在 DST 路徑上拒絕禁用模式，先於仰賴審查者的注意力。 |
| 最小必要攔截 | 時間、task 排程與隨機性只在合約需要之處，經由確定性來源路由。 |

## 做法

實作有兩層。第一層以 `madsim` 取代選定的 `tokio` 原語。第二層控制這些原語之外的非確定性來源。

### 第一層：runtime 替換

在 `nautilus-common` 的 `simulation` Cargo feature 下，四個門面（facade）子模組在設定 `RUSTFLAGS="--cfg madsim"` 時選擇模擬行為：

| 子模組 | 涵蓋 | 一般建置 | 模擬建置 | 採用狀態 |
| ------ | ---- | -------- | -------- | -------- |
| `time` | 計時器、interval 與單調 `Instant`。 | `tokio` | `madsim` | 完成。 |
| `task` | spawn 與 join async task。 | `tokio` | `madsim` | 完成。 |
| `runtime` | runtime builder 與 handle。 | `tokio` | `madsim` | 完成。 |
| `signal` | 如 `ctrl_c` 與 `SIGTERM` 的行程訊號。 | `tokio` 或 OS | `ctrl_c` 用 `madsim`；`terminate` 用永不完成的 future | 部分。見[訊號處理](../../../docs/concepts/dst.md#signal-handling)。 |

這些重新匯出位於 `nautilus_common::live::dst`。`time`、`task` 與 `runtime` 的 DST 路徑呼叫點從此模組 import。一般建置把這些 import 解析到 `tokio`；帶 `cfg(madsim)` 的 `simulation` 則解析到 `madsim`。

`sync`、`io`、`fs` 與 `net` 子模組，加上 `select!` 巨集（macro），繼續使用真實 `tokio`。network crate 另為明文 HTTP 與 Tungstenite WebSocket 連線供應一條獨立的[傳輸邊界](../../../docs/concepts/dst.md#simulated-http-and-websocket-transport)；它不在相依內部替換 Tokio。

### 第二層：非確定性替換

替換後 runtime 之外的非確定性，需要明確的接縫（seam）。

#### 掛鐘（wall-clock）時間

掛鐘（wall-clock）讀取經由 `nautilus_core::time::duration_since_unix_epoch` 路由。模擬下，接縫（seam）呼叫 `madsim::time::TimeHandle::try_current()`，為委託（order）與成交（fill）時間戳保留 Unix 紀元語意。

普通的 `#[rstest]` 主體在 madsim runtime 之外執行。在此情境下，接縫（seam）回退到 `SystemTime::now()`，與一般建置使用相同的真實 syscall。模擬下的 production 路徑在 madsim runtime 內執行，接收虛擬時間。

#### 單調時間

單調讀取經由 `nautilus_common::live::dst::time::Instant` 路由。一般建置把此型別解析到 `tokio::time::Instant`，保留與 `#[tokio::test(start_paused = true)]` 的相容性。模擬建置把它解析到 `madsim::time::Instant`。

#### 網路本地單調時間

網路程式碼經由 `nautilus_network::dst::time` 路由單調讀取。`nautilus-network` 在相依圖中位於 `nautilus-common` 之下，因此提供一個行為相同的本地重新匯出模組。

#### 迭代順序

可觀察的迭代順序使用 `IndexMap`、`IndexSet` 或明確排序，而不是依賴 `AHashMap` 或 `AHashSet`。`AHash` 會為每個行程隨機化其 hasher。當迭代控制事件發布、或控制從種子化 `FillModel` 的抽取序列時，必須有穩定順序。

#### select 輪詢順序

DST 路徑上每個 production `tokio::select!` 呼叫點都以 `biased;` 開頭。沒有它，未被攔截的 RNG 會選擇分支輪詢順序。

## 確定性合約

在以下條件下，同一平台上由 `(seed, binary hash, configuration hash)` 識別的一次執行，會產生位元級一致的：

- async task 的排程順序。
- 計時器觸發（虛擬單調與虛擬掛鐘（wall-clock））。
- 來自 `madsim::rand` 的 RNG 輸出。
- `tokio::sync` channel 上的遞送順序。

> Under the conditions below, a run identified by `(seed, binary hash, configuration hash)` on the
> same platform produces bitwise-identical: scheduling order of async tasks, timer firings
> (virtual monotonic and virtual wall-clock), RNG output from `madsim::rand`, and delivery order on
> `tokio::sync` channels.

### 必要條件

合約**只有在以下每一列都滿足時**成立：

| 非確定性來源 | 必要條件 | 繞過時的失效 |
| ----------- | -------- | ------------ |
| 建置選擇 | 啟用 `simulation` feature 並設定 `RUSTFLAGS="--cfg madsim"`。 | 只設其中之一會無錯誤地回退到真實 `tokio`。此 cfg 也會啟用 madsim 對 `clock_gettime` 與 `getrandom` 的 libc 攔截。 |
| `tokio::select!` | 在 DST 路徑上每個 production 區塊的第一行放 `biased;`。 | 未被攔截的 RNG 選擇輪詢順序。 |
| 單調時間 | 使用 `nautilus_common::live::dst::time` 或 `nautilus_network::dst::time`。 | 直接的 `std::time::Instant::now` 讀取主機時鐘。 |
| 掛鐘（wall-clock）時間 | 使用 `nautilus_core::time::duration_since_unix_epoch`。 | 直接時鐘讀取繞過虛擬時間。 |
| 隨機性 | 使用 `madsim::rand`。 | `rand::thread_rng`、`rand::rng()`、`fastrand`、`getrandom` 與 `OsRng` 未被攔截。 |
| 迭代順序 | 使用 `IndexMap`、`IndexSet`，或在使用點排序。 | 隨機化 hash 迭代改變可觀察順序。 |
| 本地 task | 模擬下將 `tokio::task::LocalSet` 以 cfg 閘排除。 | `madsim` 沒有 `LocalSet`；改用不帶它的 `spawn_local`。 |
| 阻塞 task | 將 `tokio::task::spawn_blocking` 以 cfg 閘排除或移除。 | 阻塞呼叫逃離確定性排程器。 |

### Adapter DST 合約

一個 adapter 唯有在以下每項要求都對每條**宣示路徑（claimed path）**成立時，才是 DST 相容。[adapter 開發者指南](../../../docs/developer_guide/adapters.md#deterministic-simulation)指出參考實作並說明維護中 adapter 的要求；本節說明合約本身。

| 要求 | 規則 |
| ---- | ---- |
| 建置邊界 | 曝露並傳播 `simulation` feature。宣示路徑在 `cfg(madsim)` 下建置並執行，且無僅供測試的 production 行為。 |
| 靜態閘門（gate） | `check-dst-conventions` 涵蓋每個宣示路徑的 production 檔案，或有一份記錄在案的排除理由。 |
| 確定性輸入 | 掛鐘（wall-clock）時間、單調時間、計時器、隨機性與產生的識別碼，來自 `nautilus_common::live::dst` 門面（facade）、`nautilus_core::time` 掛鐘（wall-clock）接縫（seam），或注入的已宣示輸入。認證輸入來自確定性來源。 |
| 非同步控制 | task、計時器與 runtime 控制經過 DST 門面（facade）；每個 production `select!` 帶 `biased;`；連線、重連、重試、退訂與關閉皆具確定性。 |
| wire 身分 | 在每個 wire 與領域發布邊界使用有序集合或明確排序。重試與重連保留協定識別碼，並從相同的已宣示輸入重現逐位元組相同的請求。結果不明時使用共享的指令失敗分類（command-failure taxonomy）。 |
| 受控傳輸 | 每個宣示路徑端點透過受支援的 production 配置，指向一個受控的本機對端。沒有寫死的 venue 主機、憑證或 live venue 狀態。私有路徑允許固定的合成憑證。 |
| 跨新程序證明（fresh-process proof） | 相同種子、配置與對端腳本，跨新程序產生相同的 wire 記錄（transcript）與領域輸出。至少拒絕一個校準突變（mutation）。上游釘住訂閱位元組與 wire 欄位；完整比較位於下游。 |

adapter 未宣示的能力，在有一個切片證明它之前，保持在合約之外。切片會擴大已證明的集合，而閘門（gate）防止回歸。

## 靜態強制

靜態強制有兩層：

| 層 | 強制內容 |
| - | -------- |
| Clippy 政策 | `clippy.toml` 與 `[workspace.lints.clippy]` 拒絕直接的 `getrandom::{fill,u32,u64}` 呼叫與 `tokio::task::LocalSet`。 |
| `check-dst-conventions` | pre-commit hook 套用具路徑感知與 cfg 感知的結構檢查，是 Clippy 無法乾淨表達的。 |

hook 位於 `.pre-commit-hooks/check_dst_conventions.sh`，在標準 pre-commit 套件與 CI 中執行。其範圍依規則而異：

- **規則 1 至 4 與 6**：17 個範圍內 workspace crate，加上 hook `ADAPTER_PATHS` 清單中已稽核的 adapter 檔案。
- **規則 5**：其兩個已稽核檔案。
- **規則 7**：madsim 建置路徑上的九個 crate、前述 adapter 檔案，以及 `crates/network/src/websocket/client.rs`。

| 規則 | 拒絕 | 範圍或例外 |
| ---- | ---- | ---------- |
| 1 | 原始的 `std::time::Instant::now()`、`SystemTime::now()`、`jiff::Timestamp::now()` 與 `jiff::Zoned::now()` 讀取，包括 import 的裸形式。 | 允許掛鐘（wall-clock）接縫（seam）、已稽核的日誌或進度計時，以及標記行。 |
| 2 | 原始的 `rand::thread_rng`、`rand::rng()`、`fastrand::`、`getrandom::`、`OsRng` 與 `Uuid::new_v4()` 用法。 | 允許 cfg 閘控與標記行。 |
| 3 | 前三行內沒有 `biased;` 的 production `tokio::select!` 區塊。 | 排除測試與標記行。 |
| 4 | `std::thread::spawn`、`std::thread::Builder::new` 與 `tokio::task::spawn_blocking`。 | 允許僅測試、非 madsim，以及標記的呼叫點。 |
| 5 | 對帳（reconciliation）管理器與撮合引擎（matching engine）中的 `AHashMap` 或 `AHashSet`。 | 涵蓋兩個已稽核檔案；其餘檔案集在稽核前保持在此靜態規則之外。 |
| 6 | 直接的 `tokio::net::TcpStream::connect` 與 `tokio::net::TcpListener::bind` 呼叫。 | 呼叫端必須使用 `nautilus_network::net`，它在 `turmoil` feature 下替換為 `turmoil::net`。 |
| 7 | madsim 建置路徑上 production 程式碼中的原始 `tokio::{time,task,runtime,signal}` 路徑。 | 允許門面（facade）、行程級真實 Tokio runtime、測試基礎設施、cfg 閘控呼叫點與標記行。 |

受支援的 Madsim HTTP 與 WebSocket 路徑使用 `nautilus_network::dst::net`：它選擇模擬的位元組串流，並在一般建置重新匯出 `nautilus_network::net`。

hook 支援兩種例外形式：

- 對特定行的行內 `// dst-ok` 標記，通常伴隨簡短理由（例如不影響狀態、僅用於日誌的掛鐘（wall-clock）計時）。
- hook 腳本本身中的一個小型檔案級允許清單，收錄 codebase 稽核中分類為「保持原樣」的呼叫點（cache 模組中的日誌計時、日誌橋接與寫入器中的日誌記錄時間戳、DeFi 模組中的進度回報）。

hook 排除：

- `tests/`、`python/` 與 `ffi/` 目錄下的檔案。
- 名為 `tests.rs`、`*_test.rs` 或 `*_tests.rs` 的檔案。
- 行內 `#[cfg(test)]` 模組內的行。

這些路徑不屬於 production DST 合約。

### 範圍內的 crate

`nautilus-live` 的遞移閉包含 16 個範圍內 crate：

- `analysis`
- `common`
- `core`
- `cryptography`
- `data`
- `execution`
- `indicators`
- `live`
- `model`
- `network`
- `persistence`
- `portfolio`
- `risk`
- `serialization`
- `system`
- `trading`

hook 也涵蓋 `backtest`，總數來到 17 個 crate。

Adapter crate 與基礎設施 crate（Redis、Postgres）不在範圍內——除非在該 adapter 的整合指南記錄了已稽核切片。已稽核切片會指名靜態閘門（gate）涵蓋的 DST 路徑檔案與其餘部分的排除理由，也會指名該 adapter `dst` 測試所證明的 runtime 切片。

:::warning
單靠靜態涵蓋並不能建立 runtime 適用性：被涵蓋的檔案也可能服務於已證明 runtime 切片之外的路徑。
:::

## 模擬的 HTTP 與 WebSocket 傳輸

在 `simulation` 與 `cfg(madsim)` 下，`nautilus-network` 透過 Madsim 位元組串流執行明文 HTTP/1.1 請求與 Tungstenite WebSocket 連線。

- **HTTP**：production 與模擬路徑共用請求預設值、URL 與查詢編碼，以及回應驗證。共用的回應驗證包括緩衝主體上限，以及涵蓋主體讀取的期限。`crates/network/src/http/simulation.rs` 的模擬分支以 Hyper 進行 HTTP/1.1 交換，並擁有自己的 Madsim 連線 task。
- **WebSocket**：流量使用 Tungstenite codec；`crates/network/src/dst.rs` 把其擁有的 task 與傳輸串流路由到 Madsim。

一般建置使用池化的 Hyper HTTP 連線與 Tokio task。

配置受控的 `http://` 與 `ws://` 端點，並選擇 `TransportBackend::Tungstenite`。模擬會在開啟連線前拒絕 HTTPS/WSS、明確代理（proxy）與 Sockudo。Sockudo 的內部計時器需要 Tokio runtime。環境的 HTTP 代理設定不影響模擬交換。

重定向（redirect）行為取決於 `HttpRedirectPolicy`：

- `Follow`（預設）：帶 `Location` 的重定向回應會回傳錯誤，而非跟隨它。
- `Reject`：把重定向回應回傳給呼叫端。

此模型涵蓋 HTTP 請求位元組、WebSocket 訊息 payload 與領域事件。它不保證可重現的 WebSocket 交握金鑰或幀遮罩、TLS 記錄、OS TCP 排程、部分寫入、socket 選項，或 TCP 半關閉（half-close）。

在 `crates/network/src/dst/stream.rs` 中，串流關閉會沖刷（flush）位元組；丟棄串流則關閉連線。將 `simulation`、`cfg(madsim)` 與 `turmoil` 組合是編譯錯誤——請在分開的建置中執行兩個模擬器。

模擬會依名稱排序請求標頭，以產生可重現的 HTTP 位元組；此規範順序不保證與 live 請求標頭順序逐位元組相同。每個 HTTP 請求都開啟一條新連線，連線池化與 keep-alive 重用不在模型內。

網路測試涵蓋傳輸行為，但不為任何 adapter、產品或通道建立端到端的一致性驗證。

## 網路種子 soak

[Turmoil](https://crates.io/crates/turmoil) 在種子化排程器下模擬網路。`nautilus-network` 傳輸測試用它觸及 madsim runtime 替換之外的連結與重連順序。

### 固定種子的夜間測試

夜間套件對以下情境執行可重現場景：

- 初始連線。
- 重連。
- 網路分區。
- 重連期間關閉。
- 退避期間關閉。
- 重複的伺服器斷線，附精確訊息順序斷言。

### 重連種子 soak

一個標記為 ignore 的重連測試持續掃描 Turmoil 種子，直到被停止或達到配置上限。對每個種子，soak 先執行 Tungstenite WebSocket 後端；之後在啟用 `transport-sockudo` feature 時執行 Sockudo，讓兩個後端有相同的排程搜索路徑。

| 變數 | 預設 | 效果 |
| ---- | ---- | ---- |
| `NAUTILUS_TURMOIL_SOAK_START` | `0` | 選擇第一個種子，允許掃描續跑。 |
| `NAUTILUS_TURMOIL_SOAK_COUNT` | 無上限 | 在指定種子數後停止。 |
| `NAUTILUS_TURMOIL_SOAK_PROGRESS_INTERVAL` | `100` | 每個後端每掃過這麼多種子後記錄一次進度。 |

### 執行 soak

以下命令執行連續 soak：

```bash
scripts/soak-network-turmoil.sh
```

以下命令執行有界 soak：

```bash
env NAUTILUS_TURMOIL_SOAK_COUNT=100 scripts/soak-network-turmoil.sh
```

每個種子啟用隨機節點順序與 1 ms 至 25 ms 的連結延遲。場景反覆斷掉伺服器、讓客戶端循環經歷重連狀態，並斷言精確的應用層訊息順序。

soak 不啟用 Turmoil `fail_rate`。對 TCP，沒有重傳模型的封包遺失，會在保序測試中高估客戶端遞送合約。

### 平台覆蓋

Turmoil 測試使用模擬網路，且未以 cfg 閘限在 Linux，因此種子掃描也在 macOS 上執行。若干真實 localhost socket 與 WebSocket 單元測試為了 CI 穩定性使用 `target_os = "linux"`。因此 macOS 上的執行不會動到該主機 TCP 覆蓋。只有在 Linux CI 或 Linux 工作站上跑過一輪之後，才將完整網路測試集視為已覆蓋。

## 實作備註

以下各節把每個確定性接縫（seam）映射到其原始碼、目的與例外。

### 迭代順序接縫（seam）

當迭代在 DST 路徑上可觀察時，production 呼叫點使用有序集合或明確排序。

#### 撮合引擎（matching engine）

`crates/execution/src/matching_engine/mod.rs` 使用十一個有序集合：

- `execution_bar_types`
- `execution_bar_deltas`
- `account_ids`
- `cached_filled_qty`
- `post_match_order_ids`
- `bid_consumption`
- `ask_consumption`
- `queue_pending`
- `queue_ahead_orders`
- `queue_ahead_total`
- `queue_excess`

從 `queue_pending`、`queue_ahead_orders` 與 `queue_ahead_total` 的移除使用 `.shift_remove()`，讓刪除一個條目不會重排其餘條目。

#### 對帳（reconciliation）管理器

規則 5 涵蓋 `crates/live/src/execution/manager.rs`。`ReconciliationResult` 中的 `orders` 與 `fills` 映射，在 `crates/execution/src/reconciliation/types.rs` 使用 `IndexMap`。

#### 帳戶餘額

帳戶 trait 從以下方法回傳 `IndexMap`：

- `balances`
- `balances_total`
- `balances_free`
- `balances_locked`
- `starting_balances`

`BaseAccount` 與 `MarginAccount` 上的餘額與保證金儲存也使用 `IndexMap`。`commissions` 與 `leverages` 欄位保持 `AHashMap`。

#### 部位（position）手續費

`crates/model/src/position.rs` 中的 `Position::commissions` 使用 `IndexMap`。部位（position）快照在 `crates/model/src/events/position/snapshot.rs` 透過 `.values()` 消費該映射，使其順序可觀察。

#### Portfolio 聚合

`crates/portfolio/src/portfolio.rs` 以 `IndexMap` 儲存 `unrealized_pnls`、`realized_pnls` 與 `net_positions`。`accumulate_mark_values` 建構 `IndexMap<Currency, Decimal>`。

#### 資料引擎（data engine）

`crates/data/src/engine/` 對 `book_snapshot_counts`、`bar_aggregators` 與 `BookSnapshotInfos` 使用有序儲存。迭代式移除使用 `.shift_remove()`。

#### 執行引擎（execution engine）

`ExecutionEngine.clients` 使用 `IndexMap`。`get_clients_for_orders()` 中的 `client_ids` 與 `venues` 累加器使用 `IndexSet`。

#### 回測引擎與交易所

`BacktestEngine.venues` 與 `SimulatedExchange.matching_engines` 為以下操作保留 venue 與金融商品（instrument）的迭代順序：

- 結算。
- 到期。
- 強制平倉（liquidation）。
- 種子化 `FillModel` 抽取。

原始碼位置為 `crates/backtest/src/engine.rs` 與 `crates/backtest/src/exchange.rs`。

#### 交易演算法

`crates/trading/src/algorithm/core.rs` 中的 `strategy_event_handlers` 使用 `IndexMap`，驅動有序的 `msgbus::unsubscribe_*` 扇出。

#### Analyzer

`crates/analysis/src/analyzer.rs` 中的 `account_balances` 與 `account_balances_starting` 使用 `IndexMap`。

#### 快取 API

`crates/common/src/cache/mod.rs` 中的 `get_orders_for_ids` 與 `get_positions_for_ids`，把回傳向量按 `client_order_id` 與 `position_id` 排序。底層儲存保持 `AHashSet`，因為它具有集合語意。

#### 金融商品（instrument）儲存

`crates/common/src/providers.rs` 中的 `InstrumentStore.instruments` 使用帶 `ahash` hasher 的 `IndexMap`。順序之所以可觀察，是因為這些 adapter 從 `get_all()` 或 `list_all()` 為每個條目發布一筆 `DataEvent::Instrument`。

#### Order emulator

`crates/execution/src/order_emulator/emulator.rs` 中的 `on_reset` 在有序的 `msgbus::unsubscribe_*` 扇出前，先排序三個已排空的集合：

- `subscribed_quotes`
- `subscribed_trades`
- `subscribed_strategies`

quote 與 trade 路徑也會推進種子化的 `UUID4::new` 抽取序列。儲存保持 `AHashSet`。

#### WebSocket 訂閱

`crates/network/src/websocket/subscription.rs` 中的 `topics_from_map` 對其回傳向量排序，以在 `all_topics()` 之後保留重連重放順序，而儲存保持 `DashMap` 與 `AHashSet` 值。

#### 無序集合的限制

`nautilus-live` 閉包中的 `AHashMap`／`AHashSet` 呼叫點，僅供查找、位於併發共享所有權（ownership）包裝器（wrapper）（`Arc<DashMap>`、`AtomicMap`）之後，或流入可交換聚合。`backtest` 包含規則 5 兩檔強制範圍之外的額外 hash 集合，包括執行前驗證與結果映射。在每條路徑被稽核之前，將它們的迭代順序視為靜態保證之外。

### 時間接縫（seam）

剩餘的 `Instant::now` 與 `SystemTime::now` 呼叫點，是測試、檔案允許清單位置或標記例外：

| 位置 | 用途 | 處置 |
| ---- | ---- | ---- |
| `crates/common/src/testing.rs` | `wait_until` 與 `wait_until_async` 計時器。 | 行內 `// dst-ok`：測試控制刻意使用真實時間。 |
| `crates/execution/src/engine/mod.rs` | `load_cache` 中的初始化日誌計時。 | 行內 `// dst-ok`：計時不影響 DST 狀態。 |
| `crates/common/src/cache/mod.rs` | `check_integrity` 與 `audit_own_order_books` 中的計時。 | 檔案允許清單。 |
| `crates/model/src/defi/reporting.rs` | 進度日誌。 | 檔案允許清單。 |
| `crates/core/src/time.rs` | 掛鐘（wall-clock）接縫（seam）定義。 | 明確的接縫（seam）例外。 |

`jiff::Timestamp::now` 與 `jiff::Zoned::now` 在範圍內 crate 中被 hook 禁用。剩餘的時間戳呼叫點是日誌橋接與寫入器，依[日誌在真實 OS 執行緒上執行](../../../docs/concepts/dst.md#logging-runs-on-real-os-threads)一節排除在範圍外。`crates/core/src/datetime.rs::is_within_last_24_hours` 經由 `nautilus_core::time::nanos_since_unix_epoch()` 路由，並直接以 `u64` 奈秒比較。

### 隨機性接縫（seam）

DST 路徑上的 production 隨機性使用下列接縫（seam）。

#### UUID 產生

`crates/core/src/uuid.rs::UUID4::new()` 在模擬下、於 madsim runtime 內使用 `madsim::rand::thread_rng()`。一般建置與 madsim runtime 之外的普通 `#[rstest]` 主體使用 `rand::rng()`。

production 模擬路徑在 runtime 內執行並消耗種子化位元組。`nautilus-common` 與 `nautilus-risk` 中的委託（order）與事件 factory 觸及此接縫（seam）。

#### 成交（fill）模型（fill model）隨機性

`crates/execution/src/models/fill.rs::default_std_rng()` 遵循相同的 runtime 分流。`ProbabilisticFillState::new()` 在未提供種子時呼叫它。當呼叫端提供種子時，`StdRng::seed_from_u64` 不經接縫（seam）即具確定性。

#### 隨機撮合引擎（matching engine）ID

`crates/execution/src/matching_engine/ids_generator.rs` 中的 `use_random_ids` 路徑，為部位（position）與 venue order ID 呼叫 `nautilus_core::UUID4::new()`。預設 ID 方案 `{venue}-{raw_id}-{count}` 不需隨機位元組即具確定性。

#### 重連抖動（jitter）

`crates/network/src/backoff.rs` 在模擬 runtime 內取樣 `madsim::rand::thread_rng()`；一般建置與 Madsim runtime 之外的呼叫使用 `rand::rng()`。以相同種子重新啟動 runtime，會重新啟動模擬的抖動（jitter）序列。

### Tokio 子模組劃分

`nautilus-common` 門面（facade）把 `time`、`task`、`runtime` 與 `signal` 路由到 `madsim`；Tokio 的 `sync`、`io`、`fs` 與 `net` 子模組的直接使用，加上 `select!`，在模擬下停留在真實 `tokio`。網路本地的 `dst::net` 邊界另行為受支援的 HTTP 與 WebSocket 路徑選擇 Madsim 位元組串流。

全域的 Tokio 網路替換也會影響下列相依：

- `tokio-tungstenite`
- `tokio-rustls`
- `hyper-util`
- `hyper-rustls`

網路本地邊界透過向 Hyper 與 Tungstenite 供應串流，避開這種全域替換；TLS 保持在其模擬範圍之外。

範圍內的直接使用如下：

| 位置 | 真實 Tokio 介面（surface） | 邊界 |
| ---- | -------------------------- | ---- |
| `crates/network/src/net.rs` | `tokio::net::{TcpListener, TcpStream}` | 在 `crate::net` 接縫（seam）之後重新匯出一般傳輸。 |
| `crates/network/src/socket/client.rs` | `tokio::io::{AsyncReadExt, AsyncWriteExt}` | 對選定的傳輸執行 I/O。 |
| `crates/network/src/tls.rs` | `tokio::io::{AsyncRead, AsyncWrite}` | 定義 TLS I/O 邊界。 |
| `crates/network/src/socket/types.rs` | `tokio::io::{ReadHalf, WriteHalf}` | 分割 `MaybeTlsStream<TcpStream>`。`TcpStream` 來自 `crate::net`。 |

這些路徑即使在模擬下也使用真實 socket。`tokio::sync` channel 實作也保持真實，但 madsim 會排程它的發送端與接收端 task。因此，channel 遞送順序仍是確定性排程合約的一部分。

### 原生執行緒逃逸規則

hook 的規則 4 禁用三個逃逸案例之外的原始執行緒 spawn：

- `#[cfg(test)]` 測試模組。
- `#[cfg(not(madsim))]` 或 `#[cfg(not(all(feature = "simulation", madsim)))]` 的 production 呼叫點（例如日誌寫入執行緒）。
- 行內 `// dst-ok` 標記。

`tokio::task::LocalSet` 與 `tokio::task::spawn_blocking` 在 `madsim` 下不受支援。codebase 稽核未在範圍內 crate 中找到兩者的任何 production 呼叫點；新呼叫點必須帶 cfg 閘或 `// dst-ok` 標記。

### 模擬下的日誌測試

日誌寫入執行緒在模擬下被 cfg 閘排除；在 `cfg(madsim)` 下，日誌事件被丟棄。初始化檔案日誌寫入器的測試，不是掛起就是對空日誌檔斷言，因此受影響的子模組在模組邊界被閘除：

- `crates/common/src/logging/logger.rs::tests::serial_tests`。
- `crates/common/src/logging/macros.rs::tests`。

`logger.rs::tests::sim_test::test_init_under_madsim_skips_writer_thread_and_forces_bypass` 在模擬下執行，並釘住被閘除的行為。

## 範圍邊界

合約受以下邊界限制。各小節指出可能在執行之間變動、或仍在已稽核 DST 路徑之外的行為。

### Python 與 FFI 不在 DST 範圍內

DST 在原生 Rust test harness 下執行，不啟動 Python 直譯器。合約排除：

- `crates/*/src/python/` 下的 PyO3 繫結（binding）。
- `crates/core/src/ffi/` 與 `crates/model/src/ffi/` 下的 Rust FFI 模組。
- `python/nautilus_trader/` 下的 Python 套件。

只能透過這些繫結（binding）觸及的程式碼不在範圍內。任何可從原生 DST harness 觸及的 Rust 路徑都必須滿足合約，即使同一型別也透過繫結（binding）匯出。

`check-dst-conventions` hook 以跳過範圍內 crate 的 `/python/` 與 `/ffi/` 路徑，將此政策編碼。這些路徑之後的時鐘、RNG 與執行緒呼叫不適用於合約。

DST 主要涵蓋 Rust 引擎中的委託（order）生命週期、對帳（reconciliation）、撮合、風控與執行狀態機。使用者的 strategy 只有在以 Rust 撰寫、或由 Rust 原生 test harness 驅動時，才可重放。

Python strategy 可以透過以下方式改變其命令流：

- 呼叫 `time.time()`。
- 發出任意網路請求。
- 依賴 OS 執行緒排程。

Rust 核心依其確定性合約處理該命令流，但 DST 不保證從 Python 進入點出發的端到端重放。

### 平台範圍限定

`madsim` 對 `clock_gettime` 與 `getrandom` 的 libc 覆寫是平台特定的。合約不宣稱跨平台位元級可重現。在 Linux x86_64 上重現失敗的種子，在 macOS aarch64 上可能無法重現。

### 未替換的相依會靜默逃逸

當相依透過以下方式觸及 OS 時，會不帶錯誤地逃離模擬器：

- 直接的 `libc` 呼叫。
- `std::net` 繞過。
- 未路由的隨機性，如 `fastrand` 或 `OsRng`。

> A dependency escapes the simulator without an error when it reaches the OS through direct `libc`
> calls, a `std::net` bypass, or unrouted randomness such as `fastrand` or `OsRng`.

範圍內 crate 已被稽核。Adapter 與基礎設施 crate 需要另行稽核，才能進入 DST 路徑。

### 傳輸範圍限制

以下相依內部使用真實 `tokio`：

- `tokio-tungstenite`
- `tokio-rustls`
- `hyper-util`
- `hyper-rustls`
- `redis`
- `sqlx`

[模擬的 HTTP 與 WebSocket 傳輸](../../../docs/concepts/dst.md#simulated-http-and-websocket-transport)為受支援的明文路徑供應 Madsim 串流；原始 socket client、TLS、Redis 與 SQL 保持在那條邊界之外。Turmoil 提供[網路種子 soak](../../../docs/concepts/dst.md#network-seed-soaks)所述的獨立網路模擬。

以下測試模組驅動真實 localhost socket，並在 `all(feature = "simulation", madsim)` 下被 cfg 閘除：

- `crates/network/src/http/client.rs::tests`
- `crates/network/src/http/tests.rs`
- `crates/network/src/socket/client.rs::tests`
- `crates/network/src/socket/client.rs::rust_tests`
- `crates/network/src/websocket/client.rs::tests`
- `crates/network/src/websocket/client.rs::rust_tests`
- `crates/network/tests/integration/websocket_proxy.rs`

它們的 production 路徑透過 `dst::time::*` 觸及 madsim 時間原語，而這些原語從 `#[tokio::test]` runtime 呼叫時會 panic。

`crates/network/src/retry.rs` 中的重試模組在兩種 runtime 下都執行。其測試屬性在 `#[tokio::test(start_paused = true)]` 與 `#[madsim::test]` 之間切換；時間讀取與 sleep 使用 `crate::dst::time`；明確的虛擬時間推進使用 cfg 閘控的 `advance_clock` 函式。因此，相同的測試主體涵蓋一般與模擬建置。

### 訊號處理

`nautilus_common::live::dst::signal` 曝露路由後的 `ctrl_c` 與 `terminate` 重新匯出。`crates/live/src/node/mod.rs` 中的執行迴圈使用它們。在 `cfg(madsim)` 下，測試可透過 `madsim::runtime::Handle::send_ctrl_c` 注入節點關閉。Adapter binary 進入點仍直接呼叫 `tokio::signal::ctrl_c`，保持範圍外。

### 日誌在真實 OS 執行緒上執行

日誌子系統透過 `std::thread::Builder` spawn 寫入執行緒並使用 `std::sync::mpsc`。模擬下不 spawn 該執行緒，日誌事件被丟棄。日誌輸出在確定性合約之外：寫入器只寫入，從不讀取或改動模擬狀態。

### Adapter

Adapter 的端到端行為保持在上游模擬測試範圍之外。視 adapter 而定，未稽核路徑包含：

- 直接的 `jiff::Timestamp::now` 或 `jiff::Zoned::now` 呼叫。
- 直接的 `SystemTime::now` 呼叫。
- 未路由的 RNG 呼叫。
- 原始傳輸 client。

DST 合約涵蓋某個 adapter 的行為之前，必須先對這些呼叫點稽核該 adapter。

## 與其他測試層的關係

DST 補充既有的測試；它不取代其中任何一者。

> DST complements existing testing. It does not replace any of it.

| 層 | 涵蓋 | 與 DST 的關係 |
| - | ---- | ------------- |
| 單元測試 | 純邏輯、計算、解析器與轉換器。 | 不變。 |
| 整合測試 | 元件互動、I/O 邊界。 | 不變。DST 伴隨執行，而非取代。 |
| 屬性測試（property-based test） | 輸入域上的不變量（invariant）（解析器、往返）。 | 不變。 |
| 驗收測試 | 端到端回測與 live 情境。 | 不變。 |
| 確定性模擬（DST） | async 時序、排程與恢復正確性。 | 加入種子可重放的探索。 |

DST 涵蓋 async 併發與狀態機正確性。代表性失敗包括：

- 某個 task 喚醒順序下被丟棄的關閉訊息。
- 迭代順序改變時遺失的對帳（reconciliation）事件。

其他測試層保有各自既有範圍的責任。

## 狀態

### runtime 替換

第一層已實作。`nautilus_common::live::dst` 曝露 `time`、`task`、`runtime` 與 `signal` 的路由重新匯出。`time`、`task` 與 `runtime` 的 production 呼叫點使用此接縫（seam）。訊號採用仍為部分完成；見[訊號處理](../../../docs/concepts/dst.md#signal-handling)。

### 非確定性替換

第二層已在 17 個範圍內 crate 間實作。接縫（seam）涵蓋掛鐘（wall-clock）時間、單調時間、隨機性與可觀察迭代順序。[實作備註](../../../docs/concepts/dst.md#implementation-notes)列出已稽核路徑與剩餘例外。

### 靜態強制狀態

`check-dst-conventions` 在 pre-commit 與 CI 中執行。它涵蓋承重的結構條件，並透過 `// dst-ok` 允許經審查的逐行例外。

### runtime 驗證限制

驗證涵蓋接縫（seam）測試與靜態檢查。本 repository 不會跨新程序比較完整的 adapter 執行。

> Verification covers seam tests and static checks. This repository does not compare complete
> adapter runs across fresh processes.

### 模擬煙霧測試（smoke test）閘門（gate）

夜間 workflow 與本地 pre-flight 使用相同的 DST 目標：

| 進入點 | 相關順序 | 目的 |
| ------ | -------- | ---- |
| `.github/workflows/nightly-tests.yml` | `check-code-sim` > `cargo-test-sim` | 執行夜間與手動派發的 DST 煙霧測試（smoke test）閘門（gate）。 |
| `make pre-flight` | `check-code-sim` > `cargo-test-sim` > `cargo-test-extras` | 在 Rust 測試套件之前，提早於 DST lint 失敗。 |

`check-code-sim` 以釘選的 stable Clippy 搭配 `--features simulation` 與 `cfg(madsim)`，跨 `nautilus-common`、`nautilus-core`、`nautilus-event-store`、`nautilus-network`、`nautilus-execution` 與 `nautilus-live` 執行；另一條 `--no-default-features` 腿位於標準精度核心腿內，編譯並 lint 每個已稽核 adapter（不帶其預設 feature）。

`cargo-test-sim` 使用三組 feature 一致的 nextest 呼叫：

| 精度 | 套件 | Feature | 選取 |
| ---- | ---- | ------- | ---- |
| 標準 | `nautilus-common`、`nautilus-core`、`nautilus-event-store`、`nautilus-network`、`nautilus-execution`、`nautilus-live` | `simulation` | 所有相容的 common、event-store、network 與 execution 測試，加上聚焦的 live 與 core 測試。 |
| 標準 | 每個已稽核 adapter | `simulation` | 僅整合 `dst` 測試，不帶 adapter 預設 feature。 |
| 高 | `nautilus-common`、`nautilus-execution` | `simulation,high-precision` | 兩個套件中的所有測試。 |

nextest 會編譯選定的 library 與測試目標，因此閘門（gate）不執行單獨的 Cargo 建置。各呼叫在各自的套件集上，只對每組 feature 集解析一次。合起來，它們在兩種定點寬度下，鍛鍊接縫（seam）路由的 `QuantityRaw`（`u64`／`u128`）與 `PriceRaw`（`i64`／`i128`）路徑。

#### `nautilus-common` 測試

標準精度執行會執行所有模擬相容的 `nautilus-common` 測試。其 feature 圖傳播 `nautilus-core/simulation`，在整個套件中選取 `wall_clock_now` cfg 分支。

普通的 `#[rstest]` 主體在 madsim runtime 之外執行，使用接縫（seam）的 `SystemTime::now()` 回退。這與 madsim 的 libc 墊片在 runtime 之外採用的路徑相同。

`LiveClock` 測試模組被 cfg 閘除，因為其普通的 `#[rstest]` 案例在沒有 madsim runtime 的情況下啟動 `LiveTimer` task，且多數等待掛鐘（wall-clock）推進。

`live::dst::tests::test_dst_wall_clock_advances_with_virtual_time` 在 `#[madsim::test]` 下執行，並斷言 `nanos_since_unix_epoch` 隨 `madsim::time::sleep` 推進。這在 runtime 內釘住了虛擬掛鐘（wall-clock）行為。

#### Event store 測試

標準精度執行會執行所有模擬相容的 `nautilus-event-store` 測試。它在 `cfg(madsim)` 下鍛鍊同步的事件與標記（marker）寫入器，包括確定性的序列順序。依賴阻塞 OS 執行緒的測試保有原生覆蓋並被閘除，因為那些執行緒運行於 madsim 排程控制之外。

event-store 煙霧測試（smoke test）車道編譯並測試既有的模擬實作，而不把靜態慣例 hook 延伸到 event-store 的 production 程式碼。

#### live 啟動對帳（reconciliation）

聚焦的 `nautilus-live` 回歸在 madsim 下執行。它驗證一個待處理的大量狀態（mass status）請求會到達其配置的逾時、回報預期的錯誤，並清理節點而不進入真實 Tokio 計時器。

#### `nautilus-network` 測試

該執行會執行所有 `nautilus-network` 測試，除了在原始碼就被 cfg 閘除的傳輸綁定模組。覆蓋包括 sleep、逾時與速率限制器的虛擬時間接縫（seam）測試，加上鍛鍊退避計時的重試套件。`crates/network/tests/simulation.rs` 加上 WebSocket 重連、不支援端點與 Sockudo 的拒絕，以及抖動（jitter）重置檢查。`crates/network/src/http/simulation.rs` 的單元測試涵蓋請求位元組、回應上限、主體期限、取消、重定向政策與 HTTPS／代理拒絕。

`#[madsim::test]` 預設使用變動的種子，並在失敗時回報該種子。設定 `MADSIM_TEST_SEED` 可重放某個排程。`.github/workflows/nightly-tests.yml` 的 `dst smoke (cfg madsim)` job 從 `GITHUB_RUN_NUMBER * MADSIM_TEST_NUM` 選取五個連續種子；抖動（jitter）runtime 重置測試釘住自己的種子，補足跨種子的網路檢查。

#### `nautilus-execution` 測試

該執行會執行所有 `nautilus-execution` 測試。這些普通的 `#[rstest]` 案例在不進入 madsim runtime 的情況下，鍛鍊撮合引擎（matching engine）、成交（fill）模型（fill model）與執行引擎（execution engine）中的 cfg 閘控分支。因此，`default_std_rng()` 在這些測試中採用其主機 RNG 回退。

#### `nautilus-core` 接縫（seam）測試

聚焦的 `nautilus-core` 選取，對著虛擬時間釘住 `wall_clock_now`。

#### Adapter 測試

每個已稽核 adapter 在 `simulation` 下、不帶 crate 預設 feature 地執行其整合 `dst` 測試。這些 `#[madsim::test]` 案例釘住該 adapter 整合指南記錄的切片：訂閱位元組、重連行為、認證幀與每個操作的 wire 欄位。

#### 整體閘門（gate）覆蓋

`nautilus-common`、`nautilus-core`、`nautilus-network`、`nautilus-live` 與已稽核 adapter 中的 `#[madsim::test]` 案例，提供確定性排程器覆蓋。完整閘門（gate）能抓到 cfg 閘控接縫（seam）中的漂移（drift），但不驗證端到端的 adapter 確定性。

## 延伸閱讀

- `.pre-commit-hooks/check_dst_conventions.sh` 完整定義七條強制規則，並記錄 `// dst-ok` 標記慣例。
- [FoundationDB testing philosophy](https://apple.github.io/foundationdb/testing.html)。
- [TigerBeetle simulation testing blog posts](https://tigerbeetle.com/blog/)。
- [madsim repository](https://github.com/madsim-rs/madsim)，確定性 runtime。
- [Turmoil repository](https://github.com/tokio-rs/turmoil)，確定性網路模擬器。

## 譯註

- DST 在本頁與 NT 文檔中一律指確定性模擬測試（deterministic simulation testing），與日光節約時間（daylight saving time）無關——以 "DST" 為關鍵字搜尋文件時請留意此歧義。
- 「soak」保留英文不譯：指 `scripts/soak-network-turmoil.sh` 持續掃描 Turmoil 種子的長跑測試（軟體測試學中的 soak test，耐久測試），與腳本及環境變數名綁定。
- 「單調時間」為 monotonic time 的自然化譯法（corpus 既有先例：已譯 developer_guide 各頁的「單調遞增」「單調的 nonce」）；「種子」同理（seed event → 種子事件的 C 類先例延伸至 RNG 種子語境）。
- 原文標題刻意保持 "DST"（較長標題在左側導覽渲染不佳），本譯文標題因此以全名加縮寫呈現。
- 與已譯 [developer_guide/testing.md](../../../docs/developer_guide/testing.md) 的「DST 準備（DST readiness）」節互為上下游：該節是模組升級到 DST 下執行前的檢查清單，本頁是合約與強制機制的權威定義。
- 「宣示路徑（claimed path）」對齊已譯 [developer_guide/adapters.md](../../../docs/developer_guide/adapters.md) 的「宣示能力」譯法（claim → 宣示、slice → 切片、wire 保留原文）；「wire 記錄（transcript）」「跨新程序證明（fresh-process proof）」為本頁首現譯法。
