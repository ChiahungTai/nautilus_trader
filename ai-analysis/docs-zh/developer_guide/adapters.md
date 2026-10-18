# Adapter 開發指南（Adapters）

> 原文：[docs/developer_guide/adapters.md](../../../docs/developer_guide/adapters.md) · 最後對齊 `55c0e82053` · EN blob: `e7da814e4919921afa58b1bccf2530d24fad18ce`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader Rust 原生 adapter 的開發者指南，覆蓋一個 adapter 從 Phase 0（定義範圍）到 Phase 9（文件與維運）的完整開發順序：crate 目錄結構與 repository 接線、config 欄位佈局與憑證處理（含機密分類、共享機密型別、明文存續期與診斷遮蔽的完整子節）、代號（symbol）與金融商品（instrument）身分、資料／執行 client trait 與 factory（含 client 命名規範）、order book 同步與恢復的所有權（ownership）歸屬、HTTP 與 WebSocket client 模式、task 世代管理、測試與效能驗證。頁中「Adapter 的結構」的目錄樹與 `crates/adapters/<adapter>/` 一一對應，各條規則也多附共享組件（`HttpClient`、`SubscriptionState`、`CommandFailure`、`RetryManager`、`BookSync`、`TaskGroup` 等）的源碼連結，並以「共享規則／常見模式／範例／例外」四級區分強制程度；對維護中（Official 層級）的 adapter，另訂強制的確定性模擬（DST）合約。對計畫自訂 venue adapter（如 SJ／Shioaji）的開發者，這頁是最重要的前置讀物：它界定了資料與執行 client 的合約、對帳（reconciliation）回報的產生方式、指令結果（明確本地失敗／明確 venue 結果／未知結果）的證據分類，以及哪些行為必須留在 adapter 內、哪些必須使用共享實作；以 Python 或獨立 Rust/PyO3 套件實作的樹外（out-of-tree）adapter，改用 Python adapter 介面指南。實際範本可對照 `crates/adapters/interactive_brokers/` 的目錄結構（見譯註 1）。

## 正文

## 前言

使用本指南為 NautilusTrader 建立或擴充 Rust 原生 adapter。Adapter 將平台連接到各 venue 與資料供應商，保留 venue 語意，產生有效的 Nautilus 領域事件，並讓不確定的結果保持明確。它們在 Rust 中實作平台的資料與執行 client trait，再透過 PyO3 將配置、factory 與精選的低階 API 暴露給 Python。

:::note
以 Python 或獨立 Rust/PyO3 套件實作的樹外（out-of-tree）adapter，請使用 [Python adapter 介面](../../../docs/developer_guide/python_adapters.md)。本指南涵蓋樹內（in-tree）的 Rust adapter。
:::

有選擇地使用參考 adapter。它們的佈局反映了不同的 venue 協定、產品家族與實作歷史。

| Adapter            | 值得參考之處                                                                                              |
| ------------------ | --------------------------------------------------------------------------------------------------------- |
| [Bybit][bybit]     | 多產品的 HTTP 與 WebSocket client、選擇權資料與執行結果處理。                                             |
| [OKX][okx]         | 公開、私有與業務 WebSocket 端點，以及廣泛的金融商品（instrument）涵蓋。                                    |
| [Binance][binance] | 現貨與期貨產品拆分、交易 WebSocket 與 SBE 市場資料。                                                      |
| [Kraken][kraken]   | 現貨與期貨子模組，各有獨立的 HTTP、WebSocket、資料與執行路徑。                                            |
| [Lighter][lighter] | Layer-2 簽章、標準基準測試、覆蓋率導向模糊測試（fuzzing）與細緻的執行狀態處理。                           |
| [Derive][derive]   | JSON-RPC 資料與執行、EIP-712 簽章、標準基準測試與基於不變量（invariant）的模糊測試（fuzzing）。           |

本指南區分四種指導：

- **共享規則**來自共同的 trait、網路抽象、hook 或 CI。
- **常見模式**出現在多個 adapter 中，但允許其他設計。
- **範例**展示一個健全的實作，但不強制。
- **例外**在 venue 語意或協定邊界需要時是正當的。

## 符合規範（Conformance）

當 adapter 滿足下文每一條適用於它的規則、或將例外記錄成文件時，即為符合規範（conformance）。為使該例外成為必要的 venue 行為命名；把例外保持在 adapter 之內；加入一個在 venue 不再需要該例外時就會失敗的測試。[Phase 7](../../../docs/developer_guide/adapters.md#phase-7-prove-conformance) 排定了證明符合規範（conformance）的工作。

> An adapter conforms when it satisfies each rule below that applies to it, or documents an exception. Name the venue behavior that makes the exception necessary.

### Adapter 基礎

| 規則                                                                                          | 適用對象           |
| --------------------------------------------------------------------------------------------- | ------------------ |
| [Repository 與 Python 接線](../../../docs/developer_guide/adapters.md#repository-and-python-wiring) | 新 adapter crate   |
| [憑證與機密處理](../../../docs/developer_guide/adapters.md#credentials-and-secret-handling)        | 每個 adapter       |
| [配置（config.rs）](../../../docs/developer_guide/adapters.md#configurations-configrs)              | 每個 adapter       |
| [代號（symbol）與金融商品（instrument）身分](../../../docs/developer_guide/adapters.md#symbols-and-instrument-identity) | 每個 adapter |
| [venue payload 建模與精度](../../../docs/developer_guide/adapters.md#modeling-venue-payloads)       | 每個 adapter       |
| [client trait 與 factory](../../../docs/developer_guide/adapters.md#client-traits-and-factories-datars-executionrs-factoriesrs) | 每個 adapter |

### Runtime 與 client 生命週期

| 規則                                                                     | 適用對象              |
| ------------------------------------------------------------------------ | --------------------- |
| [連線生命週期（connect）](../../../docs/developer_guide/adapters.md#connection-lifecycle-connect) | 資料與執行 client |
| [資料事件與請求新鮮度](../../../docs/developer_guide/adapters.md#data-client) | 資料 client        |
| [背壓](../../../docs/developer_guide/adapters.md#backpressure)            | 每個 adapter          |
| [Task 管理](../../../docs/developer_guide/adapters.md#task-management)    | 每個 adapter          |
| [確定性模擬](../../../docs/developer_guide/adapters.md#deterministic-simulation) | 維護中的 adapter |

### 執行與對帳（reconciliation）

| 規則                                                                                              | 適用對象       |
| ------------------------------------------------------------------------------------------------- | -------------- |
| [執行 client 邊界](../../../docs/developer_guide/adapters.md#execution-client)                     | 執行 client    |
| [對帳（reconciliation）回報](../../../docs/developer_guide/adapters.md#reconciliation-reports)     | 執行 client    |
| [手續費失敗處理](../../../docs/developer_guide/adapters.md#commission-failure-handling)           | 執行 client    |
| [有界的大量狀態（mass status）回報](../../../docs/developer_guide/adapters.md#bounded-mass-status-reports) | 執行 client |
| [對帳（reconciliation）期間的金融商品（instrument）解析](../../../docs/developer_guide/adapters.md#instrument-resolution-during-reconciliation) | 執行 client |
| [追蹤中與外部的執行更新](../../../docs/developer_guide/adapters.md#tracked-and-external-execution-updates) | 執行 client |
| [事件排序與去重](../../../docs/developer_guide/adapters.md#event-ordering-and-deduplication)       | 執行 client    |
| [委託（order）指令的結果政策](../../../docs/developer_guide/adapters.md#order-command-outcome-policy) | 執行 client |
| [為證據類別命名](../../../docs/developer_guide/adapters.md#naming-the-evidence-classes)           | 執行 client    |
| [將診斷與面向 strategy 的原因分離](../../../docs/developer_guide/adapters.md#separate-diagnostics-from-strategy-facing-reasons) | 執行 client |

### 傳輸與串流

| 規則                                                                                  | 適用對象                    |
| ------------------------------------------------------------------------------------- | --------------------------- |
| [請求流程](../../../docs/developer_guide/adapters.md#request-flow)                    | HTTP client                 |
| [請求簽章與認證](../../../docs/developer_guide/adapters.md#request-signing-and-authentication) | HTTP 與 WebSocket 請求路徑 |
| [錯誤處理與重試邏輯](../../../docs/developer_guide/adapters.md#error-handling-and-retry-logic) | HTTP 與 WebSocket 請求路徑 |
| [速率限制](../../../docs/developer_guide/adapters.md#rate-limiting)                   | HTTP 與 WebSocket client    |
| [處理器（handler）初始化交握（SetClient）](../../../docs/developer_guide/adapters.md#handler-initialization-handshake-setclient) | WebSocket client |
| [認證](../../../docs/developer_guide/adapters.md#authentication)                      | WebSocket client            |
| [訂閱管理](../../../docs/developer_guide/adapters.md#subscription-management)         | WebSocket client            |
| [訊息路由](../../../docs/developer_guide/adapters.md#message-routing)                 | WebSocket client            |
| [重連與關閉](../../../docs/developer_guide/adapters.md#reconnection-and-shutdown)     | WebSocket client            |

[資料測試規格](../../../docs/developer_guide/spec_data_testing.md)與[執行測試規格](../../../docs/developer_guide/spec_exec_testing.md)收錄了對 venue 證明這些合約的情境。

### 共享基線

使用下表每一項的共享實作，之後可以選擇任何滿足其合約的狀態結構。共享型別自帶該合約，讓跨 venue 的行為可相互比較；本地結構必須以自己的實作證明同一份合約。

有兩個執行 client 實作同一 trait 卻不透過 venue API 交易，因此基線不適用於它們：

- [sandbox](../../../crates/adapters/sandbox/src/execution.rs) 在本地模擬成交（fill）。
- [blockchain](../../../crates/adapters/blockchain/src/execution/client.rs) 在 `defi` feature 之後於鏈上執行。

確定性模擬對維護中的 adapter 是必要條件。每個維護中的 adapter 都必須滿足 [adapter DST 合約](../../../docs/concepts/dst.md#adapter-dst-contract)，或帶有一份追蹤該缺口的 venue 範圍遷移記錄。OKX 是參考實作。[確定性模擬](../../../docs/developer_guide/adapters.md#deterministic-simulation)一節定義了接縫（seam）、閘門（gate）與新 adapter 的門檻。

| 目標                             | 共享組件                                                                                          | 合約                                                                                     |
| -------------------------------- | ------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| 指令結果證據                     | [`CommandFailure`](../../../crates/live/src/execution/failure.rs)                                 | [為證據類別命名](../../../docs/developer_guide/adapters.md#naming-the-evidence-classes) |
| 委託（order）身分與情境          | [`OrderIdentity` 與 `OrderContext`](../../../crates/live/src/execution/context.rs)                | [追蹤中與外部更新](../../../docs/developer_guide/adapters.md#tracked-and-external-execution-updates) |
| 重放去重                         | [`FifoCache` 與 `FifoCacheMap`](../../../crates/common/src/cache/fifo.rs)                         | [事件排序與去重](../../../docs/developer_guide/adapters.md#event-ordering-and-deduplication) |
| 委託（order）拒絕原因            | [`OrderDeniedReason`](../../../crates/model/src/events/order/denied_reason.rs)                    | [診斷與原因](../../../docs/developer_guide/adapters.md#separate-diagnostics-from-strategy-facing-reasons) |
| Task 生命週期                    | [`TaskGroup`](../../../crates/live/src/task.rs) 與 [`TaskHandles`](../../../crates/common/src/live/task.rs) | [Task 管理](../../../docs/developer_guide/adapters.md#task-management)        |
| 擷取精度                         | [領域數值型別（value type）](../../../docs/developer_guide/rust.md#domain-numeric-types)          | [venue payload 建模](../../../docs/developer_guide/adapters.md#modeling-venue-payloads)  |
| HTTP 傳輸                        | [`HttpClient`](../../../crates/network/src/http/client.rs)                                        | [請求流程](../../../docs/developer_guide/adapters.md#request-flow)                       |
| 認證狀態                         | [`AuthTracker`](../../../crates/network/src/websocket/auth.rs)                                    | [認證](../../../docs/developer_guide/adapters.md#authentication)                         |
| 訂閱身分                         | [`SubscriptionState`](../../../crates/network/src/websocket/subscription.rs)                      | [訂閱管理](../../../docs/developer_guide/adapters.md#subscription-management)            |
| 重連請求                         | [`request_reconnect`](../../../crates/network/src/websocket/client.rs)                            | [重連與關閉](../../../docs/developer_guide/adapters.md#reconnection-and-shutdown)        |
| 重試機制                         | [`RetryManager`](../../../crates/network/src/retry.rs)                                            | [錯誤處理與重試邏輯](../../../docs/developer_guide/adapters.md#error-handling-and-retry-logic) |
| 推斷成交（fill）手續費           | [`ExecutionClient`](../../../crates/common/src/clients/execution.rs)                              | [手續費失敗處理](../../../docs/developer_guide/adapters.md#commission-failure-handling)  |
| 時間、task 與 runtime            | [`nautilus_common::live::dst`](../../../crates/common/src/live/dst.rs)                            | [確定性模擬](../../../docs/developer_guide/adapters.md#deterministic-simulation)         |
| 掛鐘（wall-clock）讀取           | [`duration_since_unix_epoch`](../../../crates/core/src/time.rs)                                   | [確定性模擬](../../../docs/developer_guide/adapters.md#deterministic-simulation)         |

venue 可能以 IEEE-754 欄位（而非十進位字串或 JSON 數字）傳遞離散值。此時應在解析邊界，將該情況記錄為文件化的例外，並讓 `f64` 保持在該邊界之內。

重試分類是此表的例外：它保持為 adapter 自有，因為 venue 狀態碼與速率限制語意各不相同。其周邊的共享機制則不然。兩者的分界見[錯誤處理與重試邏輯](../../../docs/developer_guide/adapters.md#error-handling-and-retry-logic)。

### 確定性模擬

每個維護中的 adapter——依 [ADAPTERS.md](../../../ADAPTERS.md#adapter-tiers) 的分級，即 Official 層級的 adapter——都必須滿足 [adapter DST 合約](../../../docs/concepts/dst.md#adapter-dst-contract)。尚未符合的 adapter，要帶有一份追蹤該缺口的 venue 範圍遷移記錄。未被宣示的能力，在有一個切片證明它們之前，保持在合約之外。

OKX 是參考實作。它以共享接縫（seam）、靜態與行為兩種閘門（gate）證明該合約：

- **接縫（seam）**：`nautilus_common::live::dst` 門面（facade）供應時間、task、runtime 與訊號；`nautilus_core::time` 接縫（seam）供應掛鐘（wall-clock）存取；`nautilus-network` 供應模擬的 HTTP 與 WebSocket 傳輸。共享的訂閱、重連與重試機制見上方基線表。
- **靜態閘門（gate）**：`check-dst-conventions` 涵蓋每個 DST 路徑的 production 檔案（`.pre-commit-hooks/check_dst_conventions.sh` 的 `ADAPTER_PATHS`），而夜間的 `dst-smoke` 閘門（gate）執行模擬建置的 Clippy 與測試腿。
- **行為閘門（gate）**：`crates/adapters/okx/tests/integration/dst.rs` 對受控的本機對端，釘住精確的訂閱位元組與每個操作的 wire 欄位。完整的 wire 到領域、跨新程序的比較，位於下游 harness。

[OKX 整合指南的 DST 節](../../../docs/integrations/okx.md#deterministic-simulation-testing)記錄了已稽核的切片。

新的 adapter 從它的第一個傳輸起，就要證明該合約：

1. 加入每個 DST 路徑檔案時，同步補上它的閘門（gate）。
1. 把每個端點從配置驅動到一個本機對端。
1. 在擴大切片之前，先釘住 wire 位元組。

在第二個 adapter 證明需要同一個邊界之前，不要引入共享抽象。

## Adapter 的結構

Rust crate 是協定行為的真相來源。adapter 通常會分離以下關注點：

```text
crates/adapters/<adapter>/
├── Cargo.toml
├── src/
│   ├── common/              # Shared credentials, enums, models, parsing, symbols, and URLs
│   ├── http/                # Typed requests, responses, signing hooks, and transport client
│   │   ├── client.rs
│   │   ├── error.rs
│   │   ├── models.rs
│   │   ├── parse.rs
│   │   └── query.rs
│   ├── websocket/           # Streaming transport, protocol messages, parsing, and routing
│   │   ├── client.rs
│   │   ├── handler.rs
│   │   ├── messages.rs
│   │   ├── parse.rs
│   │   ├── subscription.rs  # When subscription identity or replay needs a boundary
│   │   └── dispatch.rs      # When execution routing needs a boundary
│   ├── config.rs
│   ├── data.rs              # Or data/ when product implementations need a split
│   ├── execution.rs         # Or execution/ when product implementations need a split
│   ├── factories.rs
│   ├── python/              # PyO3 projection
│   ├── signing/             # When authentication or transaction signing is a subsystem
│   └── lib.rs
├── tests/                   # Public Rust boundary tests
├── test_data/               # Canonical venue payloads and protocol vectors
├── benches/                 # When confirmed hot paths warrant benchmarks
│   ├── common/              # Shared benchmark fixtures
│   ├── data.rs
│   ├── exec.rs
│   └── micros.rs
├── fuzz/                    # When untrusted codecs warrant coverage-guided fuzzing
│   ├── fuzz_targets/
│   └── README.md
├── examples/                # Rust tester nodes and focused usage examples
├── bin/                     # Optional protocol inspection or capture tools
└── README.md
```

Python 與文件介面位於 crate 之外：

```text
python/nautilus_trader/adapters/<adapter>/  # Public package and generated stubs
examples/live/<adapter>/                    # Python data and execution testers
python/tests/unit/adapters/<adapter>/       # Public Python package tests
docs/integrations/<adapter>.md              # User-facing integration guide
```

只有 `Cargo.toml` 與 `src/lib.rs` 是每個 crate 皆備的邊界。其他模組在 adapter 需要時才加入：

- 將代號（symbol）、憑證、URL、共享列舉與共享解析放在 `common/` 之下。
- 將傳輸模型、型別化請求、簽章與 HTTP client 放在 `http/` 之下。
- 將幀、訊息、訂閱狀態、路由與 WebSocket client 放在 `websocket/` 之下。
- 在 `data.rs` 與 `execution.rs` 中實作 live 資料與執行 trait；當 venue 暴露實質不同的協定時，可改用產品子模組。
- PyO3 投影程式碼保持在 `python/` 之下。
- 以公開邊界或產品組織整合測試。不要強迫所有 adapter 使用相同檔名。

當產品家族的協定不同時，按產品拆分是正當的。當請求與狀態語意保持共用時，一個共享 client 也可以跨多個端點。貼合 venue 的真實邊界，並將共享行為保持在這些拆分之上。

adapter 的公開 Python 套件位於 `python/nautilus_trader/adapters/<adapter>/` 之下，通常重新匯出產生的繫結（binding）。修改 Rust 繫結（binding）metadata 或其他產生器輸入後，執行 `make py-stubs`；不要手工編輯產生的 `.pyi` 檔。

### Repository 與 Python 接線

一個新的 adapter crate 必須能被每一個擁有它的建置面發現：

| 建置面                        | 必要變更                                                                                                    | 強制或證明方式                                                                                |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| 根 Rust workspace             | 在 [`Cargo.toml`](../../../Cargo.toml) 的 members 與 workspace 依賴中加入該 crate。                        | workspace metadata 與針對性 Cargo 檢查會發現該 crate。                                        |
| workspace 測試清單            | 在 [`Makefile`](../../../Makefile) 的 `ADAPTER_CRATES` 中加入該 crate。                                    | [workspace 測試涵蓋檢查](../../../scripts/ci/check-workspace-test-coverage.sh) 要求每個 crate 都有測試清單。 |
| PyO3 crate                    | 在 [`crates/pyo3/Cargo.toml`](../../../crates/pyo3/Cargo.toml) 加入可選依賴與 feature 傳播。               | 建置對應的 PyO3 feature 會編譯該 adapter 投影。                                               |
| PyO3 根模組                   | 在 [`crates/pyo3/src/lib.rs`](../../../crates/pyo3/src/lib.rs) 註冊 adapter 模組。                         | 慣例 hook 將此模組清單視為公開 API 白名單。                                                   |
| adapter PyO3 登錄表（registry） | 以 `get_global_pyo3_registry()` 註冊每個適用的 factory 與配置擷取器。                                     | factory 邊界測試證明 Python 配置物件能到達 Rust factory。                                     |
| Python 套件與使用者指南        | 僅為 adapter 實際暴露的能力加入套件投影、測試、範例與整合指南。                                            | import、產生漂移（drift）、範例建置與文件檢查涵蓋這些介面。                                            |

[Nautilus 慣例 hook](../../../.pre-commit-hooks/check_nautilus_conventions.sh) 將 PyO3 模組清單視為公開 API 白名單。[PyO3 慣例 hook](../../../.pre-commit-hooks/check_pyo3_conventions.sh) 另外強制：

- stub metadata 使用 `nautilus_trader.adapters.<adapter>`。
- runtime 擴充 import 使用 `nautilus_trader._libnautilus.<adapter>`。
- 以 `#[pyo3(name = ...)]` 改名的 Rust 函式，其 Rust 名稱要有 `py_` 前綴。
- Python 例外使用專案的錯誤轉換函式。

## Adapter 實作順序

以這些階段組織工作。它們描述的是依賴關係，而非發布閘門（gate）。純市場資料的 adapter 可省略執行，adapter 也可以先完成一個產品再開始另一個。在整個工作過程中讓能力矩陣保持最新，而不是等到最後的文件階段。省略不適用於該 adapter 的階段與步驟。

### Phase 0：定義範圍

| 步驟 | 組件         | 工作                                                                   |
| ---- | ------------ | ---------------------------------------------------------------------- |
| 0.1  | 能力矩陣     | 列出範圍內的產品、環境、帳戶模式、資料型態、委託（order）類型與回報。  |
| 0.2  | venue 約束   | 記錄 venue 限制、不支援的能力與 testnet 差異。                         |
| 0.3  | 協定邊界     | 識別各自獨立的產品 API、公開與私有端點，以及二進位或 JSON 傳輸。       |
| 0.4  | 初始切片     | 選擇能證明一條端到端路徑的最小切片。                                   |
| 0.5  | repository 接線 | 將 crate 加入 Rust workspace 與測試清單，然後只加入它實際暴露的投影介面。 |

**結束條件：** 整合指南含有初始能力矩陣、已知缺口與測試計畫。

### Phase 1：建立協定核心

| 步驟 | 組件               | 工作                                                                             |
| ---- | ------------------ | -------------------------------------------------------------------------------- |
| 1.1  | HTTP 錯誤型別      | 建模傳輸、HTTP 狀態、venue、解析與驗證失敗；在支援時分類可重試性。               |
| 1.2  | HTTP client        | 實作端點解析與型別化請求，並視需要加入憑證、簽章、速率限制、重試與分頁。         |
| 1.3  | HTTP API 模型      | 定義型別化請求與回應，通常在 `http/` 或其產品專屬模組之下。                     |
| 1.4  | HTTP 解析          | 在 `http/parse.rs` 或 `common/parse.rs` 的確定性邊界，將 venue 回應轉為領域型別。 |
| 1.5  | WebSocket 錯誤型別 | 建模連線、協定與解析失敗，加上適用時的認證與指令失敗。                           |
| 1.6  | WebSocket client   | 實作生命週期與關閉，加上適用時的認證、心跳、訂閱狀態與重連。                     |
| 1.7  | WebSocket 訊息     | 在 `websocket/` 或產品專屬模組下定義幀與訊息；視需要納入確認（acknowledgement）與 venue 錯誤。 |
| 1.8  | WebSocket 解析     | 每幀只解碼一次、轉換領域事件，並以型別化身分路由資料或執行訊息。                 |
| 1.9  | 協定測試           | 以 mock peer 證明夾具（fixture）、標準請求、適用的簽章向量、生命週期與原始往返。 |

**結束條件：** crate 可編譯、協定夾具（fixture）可解析、適用的簽章向量通過，且 mock 或受控請求完成任何必要的認證並交換原始 venue 訊息。

### Phase 2：實作金融商品（instrument）

| 步驟 | 組件                     | 工作                                                                   |
| ---- | ------------------------ | ---------------------------------------------------------------------- |
| 2.1  | 金融商品（instrument）解析 | 以完整的身分、精度、幣別與合約欄位解析每一個支援的家族。             |
| 2.2  | 金融商品（instrument）載入 | 在每個需要情境的解析邊界載入、過濾、快取並發布定義。                 |
| 2.3  | 代號（symbol）映射       | 定義雙向的 venue 代號（symbol）與 `InstrumentId` 轉換，且不將不同的商品塌縮為同一個。 |
| 2.4  | 金融商品（instrument）更新 | 實作最新的金融商品（instrument）請求與任何支援的定義或狀態更新。     |

**結束條件：** 相異的夾具（fixture）涵蓋每個支援的金融商品（instrument）家族、無效定義清楚地失敗，且資料 client 發布或回傳完整的 Nautilus 金融商品（instrument）。

### Phase 3：實作市場資料

先從一條公開串流與一個金融商品（instrument）開始，之後才擴展到多產品或多端點。

| 步驟 | 組件                 | 工作                                                                       |
| ---- | -------------------- | -------------------------------------------------------------------------- |
| 3.1  | 公開 WebSocket 串流  | 為每種宣示的 live 資料型態訂閱與退訂，同時保留訂閱意圖。                   |
| 3.2  | 歷史資料請求         | 以精確的關聯 ID（correlation ID）與新鮮度規則，請求支援的 bar、trade、quote 或 order book 快照。 |
| 3.3  | 資料 client          | 實作 `DataClient` 的請求、訂閱、生命週期，以及完整的 `DataEvent` 發布。    |
| 3.4  | order book 處理      | 保留快照、增量更新、序號、清除（purge）與批次邊界。                                 |
| 3.5  | 串流恢復             | 處理畸形輸入、缺口、退訂、斷線、重連與訂閱重放。                           |

**結束條件：** 單元與 mock 傳輸測試證明，支援的請求與訂閱矩陣會產生完整領域事件。

### Phase 4：實作執行

在啟用委託（order）流（order flow）之前，先建立帳戶狀態與對帳（reconciliation）。

| 步驟 | 組件                  | 工作                                                                         |
| ---- | --------------------- | ---------------------------------------------------------------------------- |
| 4.1  | 帳戶啟動程序          | 建立帳戶身分、初始帳戶狀態、私有訂閱與連線就緒。                             |
| 4.2  | 對帳（reconciliation）回報 | 在啟動時與按需產生適用的委託（order）、成交（fill）、部位（position）與大量狀態（mass status）回報。 |
| 4.3  | 基本委託（order）提交 | 以確定性的本地驗證，實作支援的市價委託（market order）與限價委託（limit order）提交。       |
| 4.4  | 委託（order）修改     | 實作支援的修改與取消指令，包括取消重送（cancel-replace）的 venue 語意。                |
| 4.5  | 執行 client           | 實作 `ExecutionClient` 指令、生命週期、追蹤中與外部路由，以及有序的事件發布。 |
| 4.6  | 結果恢復              | 保留未知結果、為成交（fill）去重，並透過串流、查詢或對帳（reconciliation）解析狀態。 |

**結束條件：** mock 傳輸測試涵蓋每個支援的指令、明確拒絕、不確定傳輸、重複或亂序更新，以及啟動對帳（reconciliation）。

### Phase 5：加入可選的 venue 能力

只在基本生命週期穩定之後才加入這些。

| 步驟 | 組件                 | 工作                                                                   |
| ---- | -------------------- | ---------------------------------------------------------------------- |
| 5.1  | 進階委託（order）類型 | 加入適用的條件、停損、止盈、追蹤停損或其他進階委託（order）。         |
| 5.2  | 批次操作             | 加入批次提交、批次取消與大量取消（mass cancel），並逐筆處理結果。      |
| 5.3  | venue 專屬資料       | 將資金費用（funding）、greeks、強平或 venue 擴充作為獨立的能力切片加入。 |
| 5.4  | 產品或端點拆分       | 僅在協定、認證、配額或恢復邊界需要時才拆分所有權（ownership）。        |
| 5.5  | 能力證明             | 為每個能力加入夾具（fixture）、功能測試、驗收案例與已記錄的限制。     |

**結束條件：** 每個可選能力都可獨立測試，且不削弱既已建立的基本路徑。

### Phase 6：完成 factory 與投影

| 步驟 | 組件           | 工作                                                                   |
| ---- | -------------- | ---------------------------------------------------------------------- |
| 6.1  | 配置結構體     | 敲定型別化的資料與執行配置、預設值、環境回退與機密遮蔽。               |
| 6.2  | client factory | 以 `CacheView` 輸入與資料 client 時鐘實作 Rust factory。               |
| 6.3  | PyO3 註冊      | 以 PyO3 登錄表（registry）註冊適用的 factory 與配置擷取器。            |
| 6.4  | Python 套件    | 為暴露給 Python 的能力加入公開套件與 Python 邊界測試。                 |
| 6.5  | 產生的 stub    | 加入 Rust stub metadata，並以 `make py-stubs` 重新產生 `.pyi` 輸出。   |

**結束條件：** Rust factory 測試與 PyO3 邊界測試通過、套件 import 可解析，且產生輸出與其 Rust 輸入一致。

### Phase 7：證明符合規範（conformance）

| 步驟 | 組件               | 工作                                                                     |
| ---- | ------------------ | ------------------------------------------------------------------------ |
| 7.1  | Rust 單元測試      | 證明解析器、序列化器、代號（symbol）、簽章、狀態轉移與畸形輸入。         |
| 7.2  | Rust 整合測試      | 以確定性的 mock 傳輸鍛鍊公開的 HTTP、WebSocket、資料與執行邊界。         |
| 7.3  | Python 邊界測試    | 證明 import、配置擷取、factory、型別轉換與代表性的 async 呼叫。         |
| 7.4  | 驗收測試           | 在 testnet 或受控帳戶上執行每個適用的 `DataTester` 與 `ExecTester` 案例。 |
| 7.5  | 恢復測試           | 鍛鍊連線失敗、重連、關閉、速率限制與狀態恢復。                           |
| 7.6  | 規格缺口           | 為每個跳過的規格案例記錄 venue 或能力上的原因。                         |

**結束條件：** 適用的資料與執行測試規格通過，且每個宣示的能力都有確定性與 venue 證據。

### Phase 8：測量效能與穩健性

| 步驟 | 組件             | 工作                                                                         |
| ---- | ---------------- | ---------------------------------------------------------------------------- |
| 8.1  | 標準基準測試     | 以代表性夾具（fixture）測量已確認的端到端資料與執行熱路徑（hot path）。      |
| 8.2  | 微基準測試       | 隔離已確認的簽章、雜湊、認證、編解碼器、解析或序列化成本。                   |
| 8.3  | fuzz target      | 以真實語料，對不可信的解析、解碼、正規化、簽章與編碼邊界做模糊測試（fuzzing）。 |
| 8.4  | 不變量（invariant） | 斷言比「不引發 panic」更強的領域與協定性質。                               |

**結束條件：** 標準基準測試與模糊測試（fuzzing）套件以代表性夾具（fixture）與已記錄的不變量（invariant）執行，且沒有 adapter 用不到的必填類別。

### Phase 9：完成文件與維運

| 步驟 | 組件          | 工作                                                 |
| ---- | ------------- | ---------------------------------------------------- |
| 9.1  | 能力矩陣      | 將每一項支援宣稱與例外，和已測試的實作逐項核對。     |
| 9.2  | 整合指南      | 記錄憑證、配置、限制、對帳（reconciliation）、環境差異與已知缺口。 |
| 9.3  | tester 進入點 | 為適用的 Rust 與 Python 資料／執行 tester 提供安全的預設值。 |
| 9.4  | 維運          | 記錄恢復、疑難排解，以及維運者必須了解的任何 venue 行為。 |
| 9.5  | 最終驗證      | 驗證連結、產生輸出、範例與聚焦的文件檢查。           |

**結束條件：** 使用者不需要閱讀 adapter 原始碼，就能配置、測試、操作並診斷它。

## Rust adapter 模式

全 repository 的 import 政策適用於 adapter 程式碼：import Nautilus 型別並使用其短名，而不是在呼叫點完整限定。[Nautilus 慣例 hook](../../../.pre-commit-hooks/check_nautilus_conventions.sh) 強制此規則，並記錄其限定範圍的例外標記。

### 配置（config.rs）

遵循共享的[配置指南](../../../docs/concepts/configuration.md)。具體而言，Rust 配置使用型別化欄位、嚴格的 Serde 解碼、預設值的單一真相來源（single source of truth），以及 `bon::Builder`。adapter 配置接著只加入 venue 語意：

- 封閉集合（如環境、產品家族、帳戶模式或端點）使用列舉。
- 只有當缺席本身有獨特意義時才使用 `Option<T>`，包括 runtime 憑證回退。
- 當資料與執行配置的能力或憑證不同時，將兩者分開。
- 不得出現在 `Debug` 中的欄位，以 `SecretString` 儲存。當每個敏感欄位都使用具遮蔽能力的型別時，直接衍生（derive）`Debug`。只有在下列任一條件成立時，才撰寫自訂實作：

  - 某欄位無法使用具遮蔽能力的型別。
  - 該型別需要更嚴格的輸出。
- Python 配置投影保持輕薄。它只做型別轉換，並委派給 Rust 配置。

將預設的 HTTP 與 WebSocket 端點解析集中化，使單一次環境選擇不可能混用 live 與測試端點。僅在自訂閘道、mock server 或 venue 部署需要時，才保留明確的 URL 覆寫。測試每一個支援的環境，以及環境選擇與明確覆寫之間的任何優先順序。

配置欄位依以下順序佈局：

| 順序 | 欄位群組                         | 放置規則                                                          |
| ---- | -------------------------------- | ----------------------------------------------------------------- |
| 1    | 帳戶身分、憑證、環境             | venue 的對應欄位亦計入：`network`、`deployment`、`region`。       |
| 2    | URL 覆寫                          | 一個連續區塊：先 `base_url_http`，之後依序各個 `base_url_ws*`。   |
| 3    | `proxy_url`                       | 緊接在 URL 區塊之後。                                             |
| 4    | 其他一切                          | 逾時、重試、venue 專屬行為。                                      |

在配置方法中，把每個 `None` 覆寫解析為環境預設值，再將解析後的 URL 傳給 client 建構子。建構子不直接讀取 `Option` 欄位。

在 struct 欄位、`bon::Builder` 存取器、pyo3 getter 清單與 Python `__init__` 簽名之間，保持相同的相對順序。**已發布的 Python 簽名**保持其位置順序：追加新參數而不重排既有參數，因此簽名可能落後於 struct 順序。刻意的重排是一個破壞性變更；在 `RELEASES.md` 的 Breaking Changes 之下註記它。

### 憑證與機密處理

當 HTTP 與 WebSocket client 使用相同的金鑰材料時，將憑證處理集中在一個型別中，通常放在 `common/credential.rs`。讓配置保持為資料傳輸物件。在建構憑證、factory 或 client 時解析憑證；不要在 Python 包裝器（wrapper）或個別請求方法中解析。

#### 分類敏感值

先為一個值分類，再選擇其型別與診斷輸出。當 venue 給同一個值多個角色時，套用較嚴格的規則。

| 值類別                 | 範例                                                                                                        | 診斷輸出                                                                                  |
| ---------------------- | ----------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| 機密材料               | 密碼、私鑰、API secret、通關密語、bearer 與 session token、刷新 token 與簽章。                              | 恆顯示 `<redacted>`。                                                                     |
| 憑證身分               | 認證期間使用的 API key、client ID、使用者名稱與帳戶識別碼。                                                 | 預設遮蔽。只有當維運關聯確實需要時，才使用遮罩後的 API key。                              |
| 含機密的位置           | 可能含有憑證的 proxy URL、RPC URL、請求路徑與查詢參數。                                                     | 至多顯示公開 origin（見下）；當整個位置的 origin 屬於機密時，整個遮蔽。                   |
| 刻意公開的身分         | venue 對外公開的錢包位址、vault 位址與公開帳戶名稱。                                                        | 只有當型別與 adapter 合約刻意將該值分類為公開時，才顯示。                                 |

API key、使用者名稱或 URL 本身可能不足以完成認證。不要因此推論它可以安全輸出。配置經常跨越日誌、例外與 Python 表示邊界，在這些邊界上，部分的憑證身分仍然是敏感的。

當 adapter 將某個 URL 的 scheme、host 與 port 分類為公開時，診斷至多顯示該 origin：省略使用者資訊、路徑、查詢與片段。若 origin 本身含有憑證身分（某些 RPC URL 如此），以 `SecretString` 或 `REDACTED` 遮蔽整個 URL。

#### 使用共享機密型別

使用 `nautilus_core::string::secret`、`nautilus_network` 與 `zeroize`，而不是自訂 adapter 本地的遮蔽或歸零慣例。

| 機制                             | 用途                                                                                                                            |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `SecretString`                   | 持有一個必須在 drop 時歸零、且 `Debug` 顯示為 `<redacted>` 的字串。                                                            |
| `ConnectionUrl`                  | 儲存帶公開 origin 的 URL；`Debug` 只顯示該 origin。僅在必要處以 `expose()` 借用原始值。                                         |
| `url_origin`                     | 格式化 URL 的公開 HTTP 或 WebSocket origin，包括相容的既有 `String` 欄位；否則顯示 `<redacted>`。                               |
| `TransportError::redacted_message` | 保留型別化的傳輸分類、I/O 種類與 HTTP 拒絕狀態，而省略任意錯誤 payload。                                                      |
| `REDACTED`                       | 在自訂 `Debug` 或 `Display` 實作中，替換一個無條件屬於機密的欄位。                                                              |
| `redact_option`                  | 在自訂 `Debug` 中，遮蔽可選欄位的同時保留 `Some` 與 `None` 的區別。                                                             |
| `mask_api_key`                   | 僅透過明確的遮罩身分方法關聯 API key。不得用於機密材料。                                                                        |
| `Zeroizing<T>`                   | 為自有的明文 `String`、位元組緩衝、解碼後的金鑰、正規 payload 或序列化後的認證訊息設存續期上限。                                |
| `Zeroize` 與 `ZeroizeOnDrop`     | 清除無法使用 `SecretString` 的結構中含機密的欄位，包括位元組陣列與簽章型別。                                                    |
| `zeroize_json_value`             | 序列化含機密欄位之後，清除可變 JSON 值中的自有字串。                                                                            |

#### 安全使用 `SecretString`

- 將序列化視為明文。`SecretString` 為了 wire 格式相容而使用底層字串，因此絕不為了診斷而序列化配置、憑證或認證模型。
- 不要以普通的 `SecretString` 相等比較，驗證攻擊者可控的機密。它不是常數時間的。
- 只在需要明文的簽章、編碼或傳輸邊界，透過 `expose_secret()` 借用明文。
- 只為了轉移所有權（ownership）才以 `into_inner()` 消耗。若接收端 API 要求 `String`，在呼叫邊界建立最後一份副本；不要把該副本留在 adapter 程式碼中。
- 函式只讀取該值時傳 `&SecretString`；函式保留或消耗該值時傳值。
- 把含機密的欄位放進已認證的 wire 模型，而不是只為了改 `Debug` 另造第二個模型。每個敏感欄位都會遮蔽時，衍生 `Serialize` 與 `Debug`。
- 某些憑證使用位元組陣列、簽章金鑰等無法以 `SecretString` 儲存機密欄位的型別。這類憑證要撰寫自訂 `Debug`。
- 除非呼叫端要求，避免為含機密的型別實作 `Display`。任何實作都必須遮蔽機密材料。

#### 解析並共享憑證

- 環境變數名稱只定義一次，並從型別化的環境與產品值中選取。
- 在 adapter 的整合指南中，記錄既已確立的環境變數名稱。
- 將每個 adapter 環境變數登錄在 `scripts/strip-adapter-env.bash`。`make pre-flight` 會在全部變數未設定的情況下，透過該 wrapper 執行；一個未登錄的變數，可能讓某個測試在本地通過，實際上卻依賴環境中既有的憑證。
- 所有欄位作為同一組憑證解析。公開 client 可以保持未認證，但已認證的 client 會在送出請求前，就拒絕不完整或無效的憑證組。
- 在憑證邊界，將配置與環境字串轉換為會歸零的擁有者。轉換之後，不要在 adapter 狀態中，保留一份不會歸零的明文副本。
- 只有當各傳輸使用相同金鑰材料時，才跨傳輸共享憑證儲存。當 HTTP、WebSocket 與交易簽章的正規 payload 不同時，保持各自的方法分離。

#### 將憑證投影到 Python

- 將 Python 建構子接受的憑證字串，在 Rust 邊界轉換為 `SecretString`。
- 將 Rust 的 `Debug` 與 `Display` 遮蔽規則，套用到 Python 的 `__repr__` 與 `__str__`。
- 對機密材料與含機密的位置，只暴露存在性檢查；既存端點 URL getter 為了呼叫端相容而必須保留者除外。讓該原始值遠離診斷。
- 只有在既有的公開 API 或其他明確呼叫端需要時，才回傳憑證身分（如使用者名稱）。記錄該抉擇，並讓該值遠離診斷。
- 絕不透過明文 getter 暴露密碼、私鑰、API secret、通關密語、token 或簽章。

#### 限定明文存續期

- 在每份自有明文配置的最後一次使用之後歸零它。這包括正規化與解碼後的金鑰、含機密的簽章 payload、序列化後的認證訊息、編碼後的表單值，以及可變的請求模型。
- 優先使用借用切片與既有的歸零擁有者，而不是中間的 `String` 與 `Vec<u8>` 副本。
- 將保證範圍限定在 adapter 自有的配置。序列化函式庫、傳輸層、TLS 與作業系統，可能做出 adapter 無法觸及的副本。
- 保持明文存續期短暫。不要承諾整個行程或整個傳輸層的抹除。

#### 遮蔽診斷與傳輸錯誤

- 絕不在任何層級的錯誤或日誌中，納入憑證、簽章、機密材料或含機密的 URL 組件。至多顯示一個依上述位置規則分類為公開的 origin。
- 記錄請求的 metadata——如方法、欄位數與位元組長度——而不是憑證或認證 payload。共享傳輸記錄 metadata 而非 payload 內容。
- 將 TRACE 視為面向開發者的診斷輸出。當原始入站 payload 的 schema 不可能含有憑證材料時，允許輸出。
- 將私有串流的原始 TRACE 輸出視為敏感——它可能洩漏委託（order）、餘額、部位（position）與帳戶身分。分享前先遮蔽。
- 當 metadata 或一段清理後、有界的摘錄足以診斷協定問題時，優先使用它們。
- 序列化之後，清除仍持有另一份明文副本的可變來源模型。
- 絕不記錄原始的認證請求或回應，或任何 schema 可能含有機密材料的幀。

| 介面                        | 必要處理                                                                                                       | 邊界                                                                       |
| --------------------------- | -------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| HTTP 機密主體              | 使用 `HttpClient::request_with_secret_body`。                                                                  | client 保留會歸零的擁有者。較低層可能複製它。                              |
| HTTP 路徑或 `HashMap` 查詢 | 使用 `HttpClient::request`。                                                                                   | client 只以請求 origin 作為 URL 情境。                                    |
| HTTP 型別化查詢            | 使用 `HttpClient::request_with_params`。                                                                       | client 只以請求 origin 作為 URL 情境。                                    |
| HTTP 機密 origin           | 對 origin 屬於機密的端點，設定 `HttpClient::builder().redact_url(true)`。                                     | client 不附加任何 URL 情境。                                              |
| HTTP header 與 proxy       | 在 client 邊界建立含憑證的字串、避免克隆，並且不在 adapter 狀態中保留它們。                                    | 共享 client 或傳輸層可能保留副本。                                        |
| WebSocket 認證             | 將欄位與序列化後的幀保持在 `SecretString`。在 `send_text` 之前一刻，才建立最終的 `String`。                    | 共享 client 沒有保留機密擁有者的發送方法。                                |
| 未支援的組合               | 擴充共享 client，而不是實作 adapter 本地的 URL 或錯誤清理。                                                    | 共享 API 必須定義結果的所有權（ownership）與遮蔽規則。                                 |

HTTP URL 政策控制 `HttpClient` 附加的 URL 情境；較低層的診斷訊息不受影響。例如，TLS 憑證驗證的錯誤與相依套件日誌，可能包含主機名稱——即使設定了 `redact_url(true)`。

:::warning 停用已認證請求的重定向
送出憑證或已簽章 payload 的 client，必須設定 `HttpRedirectPolicy::Reject`。搭配其他 HTTP 傳輸時，使用等價的不重導向政策，使重定向無法把憑證或已簽章 payload 轉送到另一個目的地。
:::

#### 驗證憑證處理

除了成功的認證，也要測試機密處理合約：

- 涵蓋明確值、環境回退、不完整憑證與無效憑證。
- 斷言配置、憑證、請求、回應與 client 的 `Debug` 輸出，都省略確切的輸入機密。對每個實作了 `Display` 的含機密型別，另行測試 `Display`。
- 斷言 Python 的 `__repr__` 與 `__str__` 省略憑證身分與機密材料。測試存在性檢查與每個刻意暴露的身分 getter。
- 斷言序列化與傳輸在 venue 要求明文之處，保留確切的 wire 值。
- 對含憑證的 URL 強制傳輸失敗，並斷言 `Display` 與 `Debug` 的錯誤輸出，都省略使用者資訊、路徑機密、查詢機密與片段。斷言被允許的公開 origin 仍可見；否則斷言完全遮蔽。
- 對 `Zeroize` 或 `ZeroizeOnDrop` 使用編譯期 trait 斷言，並對可變的請求與回應模型，測試明確的清除。
- 保留確定性的簽章向量，使遮蔽與歸零的變更，無法改變簽章位元組、欄位順序或編碼。

### 代號（symbol）與金融商品（instrument）身分

將 venue 代號（symbol）與 Nautilus `InstrumentId` 值分離。代號（symbol）模組通常擁有：

- venue 代號（symbol）的解析與格式化。
- 構成唯一 Nautilus 代號（symbol）所需的產品或合約後綴。
- venue 與產品身分的驗證。
- 對支援形式的往返測試，與對歧義形式的拒絕測試。

依 venue 的身分機制選擇映射：

| venue 身分機制                           | Nautilus 表示                    | 範例                                                 |
| ---------------------------------------- | -------------------------------- | ---------------------------------------------------- |
| 原生代號（symbol）即可區分產品           | 保留代號（symbol）並加上 venue。 | `BTC-USDT-SWAP` -> `BTC-USDT-SWAP.OKX`。             |
| 原始代號（symbol）跨產品家族重用         | 加入並驗證穩定的產品後綴。       | Bybit linear `BTCUSDT` -> `BTCUSDT-LINEAR.BYBIT`。   |
| Nautilus 與 venue 使用不同的合約標記     | 在同一個邊界實作雙向轉換。       | Binance USD-M `BTCUSDT` -> `BTCUSDT-PERP.BINANCE`。  |
| 傳輸大小寫與正規身分不同                 | 只在建構傳輸值時轉換。           | Binance 串流 `BTCUSDT-PERP.BINANCE` -> `btcusdt`。   |

[`BybitSymbol`](../../../crates/adapters/bybit/src/common/symbol.rs) 包裝器（wrapper）與 [Binance 代號（symbol）轉換](../../../crates/adapters/binance/src/common/symbol.rs)展示了後綴與雙向轉換模式。將它們視為範例，而非共享的後綴機制。

> Do not normalize distinct venue instruments to the same `InstrumentId`.

不要將 venue 上不同的商品正規化為同一個 `InstrumentId`。讓測試夾具（fixture）使用相異的代號（symbol）、精度、幣別與合約欄位，使調換與遺漏會明顯失敗。

為每個支援的產品家族，測試 venue 代號（symbol）-> `InstrumentId` -> venue 代號（symbol）。在身分邊界一次性地正規化大小寫，其他地方保留 venue 有意義的大小寫。當映射需要產品標記時，在快取該金融商品（instrument）之前，先拒絕缺少或歧義的標記。

從當前的 venue 定義建構金融商品（instrument）。在快取或發布之前，先驗證必要的身分與精度。解析函式保持確定性，並儘可能獨立於 live client 狀態。

### venue payload 建模

建模 wire 格式，而不是想像中的穩定子集：

- 已知欄位使用型別化的請求與回應結構體。
- 只在支援的 payload 需要時，才使用 Serde 別名或自訂反序列化器。
- 對語意會影響領域行為的封閉集合，拒絕未知值。
- 對可能在協定版本不變的情況下擴充的開放 venue 集合，保留未知值或對其明確分類。
- 原始模型與 Nautilus 領域物件保持分離。在一個可稽核的邊界轉換。
- 必要的解析情境必須明確傳遞，包括金融商品（instrument）精度、幣別、帳戶身分與 `ts_init`。live client 狀態不進解析器。
- 依 venue schema 處理缺失、null 與空值。當它們承載不同意義時，不要塌縮成同一個回退值。
- payload 提供 venue 時間戳時，`ts_event` 使用該時間戳。`ts_init` 則由 adapter 時鐘在收到或建構事件時指定。只有當 venue 沒有權威時間戳時，才以接收時間作為事件時間，並測試該回退。

避免把新的 venue 值靜默轉成既有語意值的寬鬆回退。穩定的錯誤處理是解析器合約的一部分。

#### 數值精度

價格、數量、金額、手續費與其他離散值，以 `Decimal` 反序列化。以 `Price::from_decimal`、`Price::from_decimal_dp`、`Quantity::from_decimal`、`Quantity::from_decimal_dp`、`Money::from_decimal` 或 `Money::zero` 建構領域值；絕不讓 wire 值經過 `f64`。見[領域數值型別（value type）](../../../docs/developer_guide/rust.md#domain-numeric-types)。

依欄位合約選擇領域精度，而不是依偶然的 payload 格式：

| 欄位合約                                       | `"25.000"` 的結果   | 轉換                                                        |
| ---------------------------------------------- | -------------------- | ----------------------------------------------------------- |
| venue 宣告的 scale 具有意義                    | 精度 3 的 `25.000`   | 使用 `Price::from_decimal` 或 `Quantity::from_decimal`。    |
| 已記錄成文件的尾隨零屬非語意填充              | 精度 0 的 `25`       | 先呼叫 `Decimal::normalize`，再使用推斷 scale 的建構子。    |
| 金融商品（instrument）或幣別精度主宰該值       | 精度 2 的 `25.00`    | 使用 `Price::from_decimal_dp` 或 `Quantity::from_decimal_dp`。 |

事件與回報值在可用時，使用金融商品（instrument）或幣別精度。venue 可能把同一個值送成 `"25"`、`"25.0"` 或 `"25.000"`；除非 adapter 定義並測試了明確的相容回退，否則不要依 payload 逐次推斷精度。宣告精度的建構子，在值帶有多餘的非零位數時，套用銀行家捨入。若欄位合約要求精確表示，驗證往返相等。對帳（reconciliation）期間若精度 metadata 缺失，遵循[對帳（reconciliation）期間的金融商品（instrument）解析](../../../docs/developer_guide/adapters.md#instrument-resolution-during-reconciliation)。

#### venue 列舉回退

venue 不預警就擴充 wire 列舉：新的委託（order）狀態、委託（order）類型與類別代碼，會在 client 更新之前就出現在 production。為每個可擴充的 venue 列舉，提供一個帶 `#[serde(other)]` 的向前相容回復變體。venue 狀態使用 `Unknown`；開放值集（如類型與類別）使用 `Other`。如此，單一個新值就無法讓攜帶它的訊息反序列化失敗。adapter 自行定義的封閉集合保持嚴格。

該回復改變的是嚴格性所在的位置，而不是嚴格性是否存在：

- 絕不因未知的 wire 變體而 panic。回復讓連線，與同一 payload 中的其他紀錄，保持存活。
- 絕不把未知變體映射到既有的領域值。讓領域映射可失敗（`TryFrom`），使回復變體在映射邊界被明確拒絕。
- 即使兄弟分類未映射，仍保留安全關鍵的 payload 資料。若委託（order）狀態或委託（order）類型未知，adapter 仍必須解析並發布該成交（fill）；成交（fill）欄位自帶其價格、數量與手續費。
- 只跳過無法映射的分類，並記錄一條 warning，附上調查所需的 venue 識別碼（委託（order）ID、金融商品（instrument））。當訊息不帶值得保留的資料時，明確地讓該筆紀錄失敗，而不是發明一個狀態。委託（order）到達已映射狀態時，對帳（reconciliation）會治癒該缺口；未映射的值在對帳（reconciliation）路徑上，以同樣方式失敗。因此，把該 warning 視為需要補上映射的訊號。

#### 區分權威回應與投影

一個端點可能同時回傳權威證據，與較窄讀取所需的資料。該證據建立權限，或授權狀態變更。這類端點要使用分離的回應模型。

| 邊界             | 目的                                             | 驗證                                                                                   | 成功的意義                                                |
| ---------------- | ------------------------------------------------ | -------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| **權威回應**     | 建立權限，或授權狀態變更。                       | 要求所有權（ownership）威欄位；在映射前，先拒絕舊有衝突與語意重複。                                 | 該回應足以支撐它所建模的權威決策。                        |
| **窄投影**       | 讀取餘額、健康值或 metadata，而不動用權威。      | 只解碼回傳的欄位；其型別無法暴露、授予或推論被省略的權威。                             | 僅有投影值本身；被省略的權限或帳戶證據為未知。            |

當畸形的權威欄位不得阻擋較窄的讀取時，使用投影。權威模型保持嚴格。

### client trait 與 factory（data.rs、execution.rs、factories.rs）

共享的 [`DataClient`](../../../crates/common/src/clients/data.rs)、[`ExecutionClient`](../../../crates/common/src/clients/execution.rs) 與 [client factory](../../../crates/common/src/factories/client.rs) trait 定義了 adapter 邊界。實作支援的方法，並在整合指南中明確列出未支援的能力。

client trait 使用 `#[async_trait(?Send)]`。client 物件不打算跨執行緒移動，且可能持有非 `Send` 的 Python 狀態。當非同步工作必須活得比同步 trait 呼叫更久時，將自有的、`Send` 的輸入移進明確的 runtime task。

#### client 命名與註冊

每個 client 家族對稱命名：

- **資料**：`<Venue>DataClient`、`<Venue>DataClientConfig` 與 `<Venue>DataClientFactory`。
- **執行**：`<Venue>ExecutionClient`、`<Venue>ExecutionClientConfig` 與 `<Venue>ExecutionClientFactory`。

每個 factory 直接消耗其對應的 client 配置；不要另加獨立的 factory 配置包裝器（wrapper）。live 節點將其 `LiveNodeConfig.trader_id` 傳給執行 factory，而 venue 專屬值（如 `account_id`）屬於執行 client 配置。

在同一個 Python 模組內，client 家族的 `add_class` 註冊，依匯出型別名稱的字母順序排列，讓資料與執行家族保持群聚。

不要為普通的 client 家族加上 `Live` 前綴。已連線的 client 就是預設。如 `SandboxExecutionClient` 與 `DatabentoHistoricalClient` 這類名稱，標示的是替代行為。只有在 `Live` 區分明確的 runtime 或協定兄弟時，才保留該限定詞；`LiveNode`、`LiveClock` 與 `Live*EngineConfig` 家族這類 runtime 型別，保留該限定詞。

在公開、專案擁有的 PascalCase 型別名稱中，不得縮寫 `Execution`。內部實作型別可保留既有的 `Exec` 名稱。在[一般命名慣例](../../../docs/developer_guide/coding_standards.md#naming-conventions)允許之處也保留 `Exec`，包括如 `ExecType` 這類 venue 協定用語。協定專屬的 wire 模型，依 venue 概念命名，如 `HyperliquidExchangeAction`。保留既有的公開名稱；此慣例套用到新 API。

#### factory 輸入與快取所有權

factory 會收到一個向下轉型的 `ClientConfig`，與唯讀的 [`CacheView`](../../../crates/common/src/cache/mod.rs)。資料 factory 另外收到共享時鐘。以該視圖解析金融商品（instrument）與既有狀態。引擎快取的寫入留在引擎內：發布領域事件與回報，而不是從 adapter 變動引擎快取。當解析、訂閱重放或回應關聯需要時，私有協定快取是正當的。

### Adapter 擁有的狀態

依所有權（ownership）與更新行為選擇集合：

- 由單一 task 擁有的狀態，使用普通的 `AHashMap` 或 `AHashSet`。
- 讀多寫少、不可變快照的場景，使用 `AtomicMap` 或 `AtomicSet`。寫入者可能競爭時使用 `rcu`；分開的 load 與 store，可能丟失其他寫入者的更新。
- 各自獨立的鍵收到併發條目更新時，使用 `DashMap` 或 `DashSet`。

各 adapter 以不同的組合使用這些模式。將集合藏在擁有其所屬不變量（invariant）的元件之後，而不是僅為了避免傳遞訊息而共享它。重複出現的協定字串，在 intern 能降低配置或比較成本時使用 `Ustr`；唯一的請求 ID 與短壽命的 payload 文字，保持其自然型別。

### 連線生命週期（connect）

將每個生命週期方法視為一份合約：

| 方法        | 職責                                                                       | 成功後置條件                                        |
| ----------- | -------------------------------------------------------------------------- | --------------------------------------------------- |
| `start`     | 安裝本地事件管道，並啟動 client 擁有的背景工作。                           | 在任何 task 可以發布之前，本地事件路徑已存在。      |
| `connect`   | 建立傳輸、認證、載入必要的定義或帳戶狀態，並啟動串流處理。                 | 公開指令可使用傳輸，且必要的啟動程序狀態可被觀察。  |
| `disconnect`| 停止新的網路工作，並關閉傳輸。                                             | client 不再收發 venue 流量。                        |
| `stop`      | 以冪等路徑，結束 client 擁有的工作。                                       | 重複拆解是安全的。                                  |
| `reset`     | 清除（purge）可重連的快取、計數器、取消狀態，與過時的在途（in-flight）狀態。        | 之後的 start 或連線，不會繼承無效的 session 狀態。   |
| `dispose`   | 釋放背景 task、執行緒與外部 handle。                                       | 沒有任何 client 擁有的資源仍在活動。                |

在公開指令可使用傳輸、且必要的引擎端狀態可被觀察之前，不要回報已連線。對帳（reconciliation）與 strategy 啟動，都將 **connected 視為就緒訊號**：

- 以非同步方式發布初始帳戶狀態的執行 client，要等到引擎快取含有該帳戶之後，才呼叫 `set_connected`。
- 同樣的就緒規則，也適用於必要的金融商品（instrument）或串流啟動狀態。
- 當傳輸連線完成早於 socket 生效時，在訂閱或回報就緒之前，使用有界的 `wait_until_active` 步驟。

連線在部分資源啟動之後失敗時，清理那些資源，並讓狀態保持一致，以供重試或釋放。

#### 執行事件發送端設置

對使用 [`ExecutionEventEmitter`](../../../crates/live/src/execution/emitter.rs) 的執行 client，在兩個階段安裝發送端：

1. **factory 建立**：以 `try_get_exec_event_sender` 解析發送端。當它回傳 `Some` 時，在 `create` 中、回傳 client 之前，安裝該發送端。`LiveNodeBuilder` 在呼叫已註冊的 factory 之前，會把 runner 的發送端綁定到執行緒區域（thread-local）儲存；因此發送端在每個 factory 中都可用。

   回傳 `None` 表示呼叫執行緒沒有已綁定的發送端。這在 factory 單元測試，或稍後才綁定的 host 中，屬於預期情況，不是建構失敗。
1. **client start**：在 `start` 中，無條件地從 `get_exec_event_sender` 安裝發送端。`LiveNode` 在啟動 client 之前，會在呼叫執行緒上重新綁定 runner 的發送端，因此此處的安裝是權威的。emitter 在其所有克隆之間，共享同一個發送端槽位，因此它會觸及建構期間取出的每一個克隆——包括交給 client 自有 task 的那些。

若 host 在 `LiveNodeBuilder` 之外呼叫 factory，它必須在 `start` 之前，先把 runner 的發送端綁定到 client 的執行緒。`get_exec_event_sender` 只讀取執行緒區域（thread-local）槽位；沒有任何東西綁定該槽位時，它會 panic。

經由 host 的 factory 或 client 建構子傳入的發送端，會透過 `set_sender` 到達 emitter 的共享槽位，但不會填入執行緒區域（thread-local）槽位。因此，僅靠建構子注入，無法滿足該查找。

只有當 client 的 `start` 接受一個已安裝的發送端，而不執行無條件查找時，建構子注入才能獨立成立。本 repository 中所有以 emitter 支撐的執行 client，都執行該查找。

#### 啟動順序

連線程式碼各有不同，但其依賴關係不變。資料 client 通常：

1. 解析環境，並驗證啟動程序期間所需的任何憑證。
1. 抓取必要的金融商品（instrument）定義，並填入解析情境。
1. 發布引擎在資料到達前必須觀察到的定義。
1. 啟動傳輸，並等待指令路徑生效。
1. 只在處理器（handler）初始化完成後，才訂閱或重放意圖。
1. 在必要的引擎與協定狀態就緒後，回報 connected。

執行 client 通常：

1. 驗證憑證、帳戶身分與必要的金融商品（instrument）情境。
1. 建立並認證私有傳輸。
1. 以不會丟失確認（acknowledgement）或帳戶更新的順序，啟動串流處理與訂閱。
1. 抓取並發布初始帳戶狀態，或等待權威的串流快照。
1. 等待必要的帳戶與金融商品（instrument）狀態，對引擎變得可觀察。
1. 只有在指令與對帳（reconciliation）可執行之後，才回報 connected。

將這些視為依賴約束，而不是必要的函式名稱。當測試證明相同的後置條件時，venue 可以合併或重排步驟。若任何步驟在資源啟動後失敗，先拆解那些資源，再回傳錯誤。

### 資料 client

訂閱表達持續的意圖；請求則向供應商索取當前或歷史資料。兩者的新鮮度語意保持分離：

- 明確的金融商品（instrument）請求向供應商抓取，除非 API 合約明確允許快取結果。
- 私有快取可以提供解析情境，但不得把新請求變成過時回應。
- 只對滿足請求身分與過濾條件的資料，發布回應。
- 在回應事件中，保留請求的關聯 ID（correlation ID）與原始參數。

共享的 [`DataEvent`](../../../crates/common/src/messages/mod.rs) 信封（envelope）決定資料如何進入引擎：

| 變體                        | 用態                                                   | 須保留的合約                                                       |
| --------------------------- | ------------------------------------------------------ | ------------------------------------------------------------------ |
| `DataEvent::Instrument`     | 來自啟動程序、請求或更新的金融商品（instrument）定義。 | 可用時，保留完整的身分、精度與 venue 時間戳。                      |
| `DataEvent::InstrumentStatus` | 交易或可用性狀態變化。                               | 發布有意義的轉換，而非重複不變的輪詢快照。                         |
| `DataEvent::Data`           | trade、quote、order book 資料、bar 與其他型別化市場資料。 | 發布前，先完成解析與事件邊界建構。                              |
| `DataEvent::Response`       | 當前或歷史資料請求的結果。                             | 保留請求關聯（correlation）、參數、過濾器與新鮮度語意。            |
| `DataEvent::FundingRate`    | 衍生品的資金費率（funding rate）更新。                 | 保留 venue 的生效或事件時間，與金融商品（instrument）身分。        |
| `DataEvent::OptionGreeks`   | venue 提供的選擇權 greeks。                            | 保留來源金融商品（instrument），並區分 venue 值與本地計算。        |
| `DataEvent::DeFi`           | 功能旗標（feature flag）閘控的去中心化金融資料。       | 只有在 adapter 與建置都暴露共享 `defi` feature 時，才發布。        |

加入一個回歸測試，讓兩次請求之間上游的金融商品（instrument）回應發生變化。第二個回應必須反映新的 venue 狀態，而非私有快取條目。

透過引擎的資料事件路徑發布型別化資料。發布前先解析並驗證，且不要在下游派發期間持有可變的 adapter 狀態。關閉的事件接收端通常表示引擎正在停止：記錄發送失敗，並讓生命週期拆解擁有恢復，而不是無限期重試同一個事件。

對 order book 增量，遵循 [delta 旗標與事件邊界合約](../../../docs/concepts/data/index.md#delta-flags-and-event-boundaries)。每個邏輯更新以 `F_LAST` 結束；快照使用 `F_SNAPSHOT`，並以 `F_SNAPSHOT | F_LAST` 結束——包括僅以 `Clear` 表示的空快照。

當 venue 只以輪詢快照暴露金融商品（instrument）狀態時，與前一個完整快照做差異，發布變化而不是重複每個狀態。依 venue 合約處理從快照中移除的金融商品（instrument）。只有當消失代表該商品不可交易時，才將移除映射為 `NotAvailableForTrading`。即使發布被過濾為活躍訂閱，也要更新完整的私有快取。

### Order book 恢復的所有權（ownership）

[`nautilus_live::book`](../../../crates/live/src/book/mod.rs) 提供共享的恢復機制。將 venue 專屬的 book 同步與恢復，保持在各 adapter 的 `src/book/` 之內，由串流處理器（handler）派發指令與幀。

#### 逐 book 同步

`BookSync` 持有單一 book 的相位（等待第一個快照、在某個 venue 位置已同步、或恢復中）、其擱置中的快照，以及其恢復狀態。它不執行任何 I/O，因此 [L0 屬性測試（property test）](../../../docs/developer_guide/spec_data_testing.md#validation-levels)能以任意的訂閱、快照、缺口、拒絕、重連與截止時間排程驅動它。

失去同步的 book 需要一個擁有者：一個執行中的恢復，或一個已武裝的快照截止時間。`BookSync::gap` 只有在兩者皆不存在時才請求恢復，而 `BookSync::claim` 一次只容許一個執行中的恢復，因此重複的缺口回報，無法啟動相互競爭的恢復。只在有監視器檢查它的地方武裝截止時間，否則 book 會持有一個永不行動的擁有者。過時串流回報，涵蓋每個沒有執行中恢復擁有的 book。

- OKX、Polymarket、Binance、Hyperliquid、Bybit 與 AX Exchange，為每個 book 各持有一個 `BookSync`。
- Derive 為每個精確的 wire channel 各持有一個 `BookSync`，由參數相符的 delta 與深度消費者共享。
- Betfair 為每個市場各持有一個 `BookSync`，因為它對整個市場成像。
- Lighter 在其處理器（handler）擁有的追蹤器之內，為每個 book 各持有一個 `BookRecoveryState`。

#### 啟動恢復

一個 `BookSync` book 的恢復，經過四個步驟，且 book 可以在任兩步之間停下：

1. **標記**：`BookSync::gap` 將 book 移入 `Recovering`，在此相位它不發布任何東西。
1. **請求**：同一個呼叫，只有在沒有執行中的恢復、也沒有已武裝的快照截止時間擁有該 book 時，才回傳 `BookSequenceOutcome::Recover`。請求本身不授予所有權（ownership），因此在某個事件段（episode）被認領之前，後續呼叫會再次回傳 `Recover`。
1. **認領**：`BookSync::claim` 容許一個事件段（episode）；它隨即擁有該 book，並終結任何擱置中的快照等待。
1. **執行**：adapter 在其 task 範圍內，為已認領的事件段（episode）spawn `BookRecovery::run`。

Binance 在偵測到缺口的同一步驟就認領：對未同步 book 的每個 diff 都嘗試 `claim`，而它在有事件段（episode）執行時拒絕。

當恢復無法啟動時，讓 book 保有能力再次請求：

- 在認領之前，先檢查替換所需的條件（如 socket、channel 或 token）。提早回傳會讓 book 保持無擁有者。
- 對未同步 book 的每個增量更新，都經過 `BookSync::gap` 處理——包括它已在恢復中時抵達的更新。只依相位抑制一個更新，會讓 book 落入無人擁有的擱淺狀態：其輸出將持續變暗，直到某個快照恰好抵達。
- 若 task 範圍拒絕已認領事件段（episode）的 task，就取消該事件段。例如，在事件段的取消 token 上使用 drop guard；該 task 取得此 guard 的所有權（ownership）。一個沒有 task 的執行中事件段，會擁有 book 並拒絕之後的每次認領。
- 退訂或關閉之後，不啟動任何東西。移除 book 會取消其事件段，而已關閉的 task 範圍會拒絕該 task，因此 drop guard 會取消遲來的認領。

#### 恢復狀態與重試預算

在 adapter 既有狀態鎖或擁有 task 之下，為每個已訂閱 book 保留一個 `BookRecoveryState`。直接儲存它，或存放在共享的逐 book `BookSync` 之內。它容許一個執行中的恢復，並取消過時的工作。book 絕不會終結於失敗狀態。

`BookRecovery::run` 擁有替換嘗試、子取消 token、快照等待、退避與重試上限。它在 180 秒內最多進行八次嘗試。該預算耗盡之後，重試間隔從一分鐘倍增至十五分鐘。重試持續進行，直到 book 接受某個快照，或該事件段（episode）被取消。被分類器拒絕的錯誤，直接進入該間隔。

預算之後的每次嘗試，都有 `max(snapshot_timeout, 60 秒)` 的界限。如此，停滯的寫入或被停用的快照截止時間，都無法阻止重試。adapter 提供替換操作與錯誤分類器。

讓一個執行中的調用在重連之間保持存活，使重連既無法補充預算，也無法放棄進行中的替換寫入。重連絕不打斷預算之內的嘗試，也不縮短其中的退避。它喚醒一個在預算耗盡後、於嘗試之間等待的調用，使下一次嘗試立即使用新連線。落在嘗試期間、或預算耗盡之前抵達的重連，則改為終結預算之後的下一個嘗試間等待。

#### 快照接受

僅有已確認的寫入，永遠無法建立可用的 book。依以下順序協調替換與接受：

1. 替換之前，關閉 `SnapshotGate`。
1. 在預期的連線確認訂閱寫入之後，開啟該閘門（gate）。
1. 在啟動恢復的同一個所有權（ownership）邊界之下接受快照，然後替換所有檔位——包括空快照的情況。

`PendingSnapshot` 在快照被接受、或擱置擁有者被移除時，取消初始等待。

#### venue 規則與共享決策

adapter 擁有定序、channel 路由、wire 指令、確認（acknowledgement）關聯與快照解析。共享型別描述驗證與監控的結果：

- `BookSequenceOutcome`：接受、抑制或恢復。各 adapter 保留自己的驗證規則與缺口診斷。
- `BookSyncSignal`：單一 book 的過時串流或缺少快照。

- **Lighter**：保留訂閱世代，以及控制確認／型別化快照的關聯。
- **OKX**：保留其已記錄成文件的[確認（acknowledgement）關聯限制](../../../docs/integrations/okx.md#snapshot-correlation-limitation)。
- **Hyperliquid**：將每個 `l2Book` 幀都視為快照。在啟用過時串流恢復時，其串流健康監視器會為過時的 delta book 啟動恢復。
- **Betfair**：每條連線只承載一個市場訂閱，因此替換會對每個市場重新成像。各恢復加入一個擱置中的成像請求，而不是寫出相互競爭的訂閱。重連時，已同步的 book 從訂閱的時鐘恢復。
- **AX Exchange**：將每個 L2 與 L3 幀都視為快照，並跨 client 重連保留 book，因為其 WebSocket client 會在連線時重放訂閱。
- **Derive**：只在完整快照的時間戳前進時接受它們，並跨重連保留該下限。時間戳有前進的空快照視為更新。替換在既有 socket 上使用一對退訂／訂閱。計時器預設值與通知關聯限制，見 [Derive order book 恢復](../../../docs/integrations/derive.md#order-book-recovery)。

各 adapter 分屬兩個恢復家族，決定壓力 harness 可用的 oracle：

- 推送（push）（OKX、Polymarket、Lighter、Hyperliquid、Bybit、Betfair、AX Exchange、Derive）：替換即重新訂閱，由 venue 串流遞送快照。
- 拉取（pull）（Binance）：diff 串流保持訂閱。替換抓取 REST 快照，而 adapter 只在其緩衝的 diff 從 `lastUpdateId` 無縫接續時，才接受該快照。

#### Task 壽命與取消

在 client 的 task 範圍或處理器（handler）擁有的 future 之內執行非同步工作。處理器（handler）必須在寫入等待期間，持續排空指令與幀，使退訂、關閉與恢復截止時間能取消過時的操作。

#### 命名與配置

實作此機制的 adapter 共享名稱與調校，讓維運者在 venue 之間移動時，不需要重新學習行為：

- 將 book 同步狀態，保存在 `src/book/sync.rs` 的 `BookSyncTracker` 之後。
- 以 `book_snapshot_timeout_secs` 等待快照，預設為 `nautilus_live::book` 中共享的 `DEFAULT_BOOK_SNAPSHOT_TIMEOUT_SECS`（10 秒）。該值依部署保持可調。
- 將零逾時視為所有等待路徑上的快照截止時間停用。這包括共享 runner 之外的 adapter 自有發送與快照等待。沒有截止時間時，那些等待只在取消時解決。共享 runner 仍以其 180 秒初始預算，與其後一分鐘的嘗試界限，約束恢復。
- 將 live 壓力 harness 保存在 `tests/stress/book_stress.rs`，作為 `<venue>-book-stress` 測試 target。[Order book 同步符合規範（conformance）](../../../docs/developer_guide/spec_data_testing.md#order-book-sync-conformance)規格，定義了它檢查的合約與它強制的故障。

### 執行 client

執行 client 轉換指令、保留委託（order）身分、發布帳戶狀態，並為對帳（reconciliation）產生回報。它們必須一致地支援以下邊界：

- 提交之前，先驗證確定性的本地約束。
- 只有當指令進入 adapter 的提交路徑時，才發布 `OrderSubmitted`。
- 將 venue 回應與串流更新，關聯到正確的 client 與 venue 委託（order）ID。
- 以 factory 所用的帳戶類型與基準貨幣（base / quote / cost currency），發布餘額與保證金。
- 從 venue 狀態產生委託（order）、成交（fill）、部位（position）與大量狀態（mass status）回報，供對帳（reconciliation）使用。
- 在發布帳戶狀態之前，先釋放共享時鐘、快取或帳戶借用，因為訂閱者可能同步存取同一狀態。

把確定性的 adapter 專屬檢查，集中在同一個回傳 `OrderDeniedReason` 的 `validate_order` 函式中。在單筆與委託（order）清單兩種提交路徑上，於發布 `OrderSubmitted` 之前呼叫它。

> Do not infer support from a venue API alone. Implement and test the Nautilus command and event semantics, then advertise the capability.

不要只憑 venue API 推斷支援。實作並測試 Nautilus 的指令與事件語意，之後才宣示該能力。

#### 對帳（reconciliation）回報

對帳（reconciliation）透過五個 [`ExecutionClient`](../../../crates/common/src/clients/execution.rs) 的回報方法讀取 venue 狀態。它們回傳回報而不是發布委託（order）事件，讓執行引擎（execution engine）自行決定，快取狀態與 venue 狀態之間的差異意味著什麼。

| 方法                             | 產出                                                                        | 驅動來源                                               |
| -------------------------------- | --------------------------------------------------------------------------- | ------------------------------------------------------ |
| `generate_order_status_report`   | 一個可選的 [`OrderStatusReport`](../../../crates/model/src/reports/order.rs)。 | 針對未成交委託（open order）檢查未能解決之單筆委託（order）的定向探查。 |
| `generate_order_status_reports`  | [`OrderStatusReport`](../../../crates/model/src/reports/order.rs) 值。      | 大量狀態（mass status）與週期性未成交委託（open order）檢查。 |
| `generate_fill_reports`          | [`FillReport`](../../../crates/model/src/reports/fill.rs) 值。              | 大量狀態（mass status）。                              |
| `generate_position_status_reports` | [`PositionStatusReport`](../../../crates/model/src/reports/position.rs) 值。 | 大量狀態（mass status）與週期性部位（position）檢查。  |
| `generate_mass_status`           | 一個可選的 [`ExecutionMassStatus`](../../../crates/model/src/reports/mass_status.rs)。 | 啟動對帳（reconciliation），每個執行 client 一次。 |

##### 啟動大量狀態（mass status）

`generate_mass_status` 在交易開始前，對每個執行 client 執行一次。其預設實作：

- 以單一 `ts_init` 並發組合三個批量方法。
- 由 `lookback_mins` 推導每個指令的 `start`。
- 以 `open_only=false` 請求完整委託（order）歷史。

因此，實作批量方法即足以完成啟動。當 client 宣告歷史邊界（見[有界的大量狀態（mass status）回報](../../../docs/developer_guide/adapters.md#bounded-mass-status-reports)），或不使用即時時鐘時，覆寫該組合。

回傳 `Ok(None)` 會記錄一條 warning，並讓該 client 保持未對帳（reconciliation）；而錯誤則使啟動失敗。

##### 大量狀態（mass status）的委託（order）證據

為每個成交（fill）回報，提供來自以下來源之一的委託（order）證據：

- 同一次大量狀態（mass status）中，該 venue 委託（order）ID 的委託（order）回報。
- 快取中已持有的委託（order）。

兩者皆無的成交（fill）群組，會被對帳（reconciliation）捨棄並記錄一條 warning——但該群組的成交（fill）帶有 `venue_position_id` 者例外。對該例外，`generate_missing_orders` 啟用時，對帳（reconciliation）從該群組建立該委託（order）；停用時則跳過。

因此，只含未成交委託（open order）的大量狀態（mass status），會失去快取中未包含之已關閉委託（order）的成交（fill）。例子包括在節點之外下出的委託（order），或在沒有持久化快取的重新啟動之前下出的委託（order）。

若 venue 沒有可查詢的委託（order）紀錄，從其成交（fill）建立一個 `FILLED` 委託（order）回報。例子包括沒有已關閉委託（order）歷史的 venue、大宗交易成交（fill），與結算成交（fill）。套用它們會虛報部位（position）時——例如它們漏掉了未經交易的餘額變動——改為保留不發布這些成交（fill）。

##### 部位（position）回報進場均價

將 venue 的平均進場價格，未捨入地以 `avg_px_open` 傳遞，並說明對帳（reconciliation）可以如何使用它：

- Nautilus 對開倉成交（fill）計算數量加權平均；減倉不改變它，反轉則重置它。若 venue 平均遵循這些規則，保持預設。
- 當 venue 以其他方式計算該平均（例如按 FIFO 批次）時，呼叫 `with_avg_px_open_reconciliation(AvgPxReconciliation::OpeningOnly)`。對帳（reconciliation）於是只在從零部位（flat）開倉時使用它，且絕不將它與快取的平均比較。
- 當 venue 對該平均捨入或截斷時，呼叫 `with_avg_px_open_precision(precision)`。比較於是在該精度上容許一個單位的差異；數量匹配不變。當 adapter 以精確值替換該平均時，移除該標記。

[回報進場均價](../../../docs/concepts/execution/reconciliation.md#reported-entry-averages)說明各項效果。

##### 大量狀態（mass status）時間戳合約

`ExecutionMassStatus.ts_init` 標記快照收集的起點。對每個產生者——包括重連快照與自訂的 `generate_mass_status` 實作：

- **收集前擷取**：在第一個請求、快取讀取或並發收集 task 之前，讀取 adapter 的本地時鐘。
- **使用一致的時鐘**：使用與執行成交（fill）及成交（fill）空白初始化時間戳相同的本地時鐘。絕不代入 venue 時間戳或零。
- **保留該界限**：讓該值貫穿快照建構與發布。完成時間或個別回報的時間戳，都不取代它。

runtime 對帳（reconciliation）在快取的成交（fill）或成交（fill）空白，具有 `ts_init` 落在該界限之上（含）時，跳過該委託（order）快照。伴隨交易（companion trades）仍正常處理。

不正確的時間戳會改變對帳（reconciliation）行為：

- **完成時間戳**可能使較舊的快照，看起來比重疊的成交（fill）更新，使引擎錯誤地將該成交（fill）作廢（void）。
- **零時間戳**可能無限期抑制合法的快照修正。

對自訂產生者，延遲一個回報的回應；斷言大量狀態（mass status）時間戳，是在收集開始之前擷取，並斷言該時間戳在收集完成時保持不變。

啟動時的區別，以及 venue 狀態在收集開始時已過情境下的限制，見[快照新鮮度與成交（fill）修正](../../../docs/concepts/execution/reconciliation.md#snapshot-freshness-and-fill-corrections)。

##### 批量回報過濾器

批量方法接受一個攜帶 `instrument_id`、`start` 與 `end` 的過濾指令，加上委託（order）回報的 `open_only`，與成交（fill）回報的 `venue_order_id`。套用 venue 端點支援的每個過濾器，其餘在本地補齊：

- `open_only` 區分週期性檢查所需的當前未成交委託（open order），與大量狀態（mass status）所需的歷史。對 `open_only`，保留狀態為未成交**或**在途（in-flight）的回報，而不是只有未成交。venue 會把「已持有但尚未確認（acknowledgement）」的委託（order）回報為 `SUBMITTED`；該狀態是在途（in-flight），不是未成交。
- `start` 與 `end` 只套用到已關閉的回報。在 venue 上運作中的委託（order）是權威的，無論它已多久沒有更新。
- 以 `is_closed()` 測試回報是否為終態，絕不用 `!is_open()`——後者會把 `SUBMITTED` 歸為終態。

以指令的 `log_receipt_level` 記錄回報數量，讓週期性檢查維持在 debug，而大量狀態（mass status）以 info 記錄。

週期性檢查請求失敗時，引擎會將該 client 標記為本週期失敗，並停止對其涵蓋的委託（order）與部位（position）推斷缺席。因此，回傳錯誤比回傳空集合更安全。

##### 單筆委託（order）探查

`generate_order_status_report` 解析單筆委託（order）。引擎在未成交委託（open order）檢查重試後，仍無法確認某筆快取委託（order）時發出它——這要求該檢查以完整歷史模式（`open_check_open_only=false`）執行。該指令攜帶被查詢的 `instrument_id` 與 `client_order_id`，加上委託（order）已有時的 `venue_order_id`，因此要支援尚無 venue 識別碼的查找。引擎會丟棄身分與查詢不符的回報。

在該探查中區分缺席與失敗，因為引擎會依此差異行動：

- `Ok(None)` 表示 venue 已回答，且沒有該委託（order）。引擎將該回答視為證據，把已接受、已提交或部分成交（fill）的委託（order）解析為終態；而待取消與待更新狀態保持未解析。
- 錯誤表示該查找沒有得到答案，因此引擎將缺失委託（order）的解析，推遲到稍後的週期。

> A failed lookup returned as `Ok(None)` can therefore reject or cancel an order that is live at the venue.

因此，以 `Ok(None)` 回傳的失敗查找，可能拒絕或取消一筆在 venue 上仍活躍的委託（order）。trait 的預設，是在記錄處理器（handler）未實作之後回傳 `Ok(None)`，因此，要在未成交委託（open order）檢查以完整歷史模式執行之前，先實作此方法。

##### 共享對帳（reconciliation）變更

執行引擎（execution engine）與 live 的 `ExecutionManager`，以同一份程式碼套用所有 adapter 的回報。因此，對共享執行或對帳（reconciliation）邏輯的變更，會一次改變所有 venue 的行為。評估這類變更時，要對每個具有執行 client 的 adapter 進行——而不只是促成該變更的 venue。對每個 adapter，檢查該變更所依賴的回報欄位，例如：

- `OrderStatusReport.ts_accepted` 所攜帶的時間：venue 的接受時間、其最後更新時間，或本地時間戳。最後更新或本地時間，可能使委託（order）的接受時間，落在它自己的成交（fill）之後。
- 已關閉委託（order）的 `OrderStatusReport.ts_last` 所攜帶的時間：其關閉時間，或較早的時間（如建立時間）。較早的時間，可能使取消落在該委託（order）自己的成交（fill）之前。
- 成交（fill）回報是否與同一委託（order）的委託（order）回報，攜帶相同的 `venue_order_id`。
- 單一客戶端委託（order）在一次大量狀態（mass status）中，是否可能攜帶多個 venue 委託（order）ID——例如價格替換之後。
- 大量狀態（mass status）包含已關閉的委託（order），還是只有未成交的。

將每個 adapter 分類為受益、不受影響或有風險；引用決定該分類的程式碼，並將結果納入 pull request 說明。

[執行對帳（reconciliation）](../../../docs/concepts/execution/reconciliation.md)說明引擎如何處理這些回報，包括啟動程序、驅動週期性與定向請求的 runtime 檢查，以及其重試與節流（throttling）規則。[執行測試規格](../../../docs/developer_guide/spec_exec_testing.md)中的 TC-E84 到 TC-E87 與 TC-E101 案例，會對 venue 鍛鍊啟動對帳（reconciliation）。TC-E88 與 TC-E89 使用確定性夾具（fixture），鍛鍊 REST 與私有串流的手續費失敗。

#### 手續費失敗處理

手續費是成交（fill）經濟記錄的一部分。以精確的十進位算術計算，再建構 venue 幣別的 [`Money`](../../../crates/model/src/types/money.rs) 值。共享的 `ExecutionClient::calculate_commission` hook 區分這些結果：

| 結果                  | 意義                                                                       |
| --------------------- | -------------------------------------------------------------------------- |
| `Ok(Some(commission))`| venue 公式適用，並產生可表示的手續費。使用該精確值。                      |
| `Ok(None)`            | adapter 沒有 venue 覆寫。呼叫端可使用通用手續費公式。                      |
| `Err(error)`          | venue 公式適用，但無法產生可表示的值。以失敗封閉（fail closed）處理。      |

> Never replace `Err(error)` with zero commission or the generic formula. That substitution records a confirmed trade with economics the venue did not report.

絕不把 `Err(error)` 換成零手續費或通用公式。該替換等於以 venue 未回報的經濟數字，記錄一筆已確認的交易。

##### REST 回報建構

手續費建構屬於 REST 回報請求。若某個必要成交（fill）的手續費建構失敗，從受影響的請求回傳錯誤：

- 直接的成交（fill）回報請求。
- 定向恢復。
- 完整大量狀態（mass status）。

絕不因此丟掉該筆成交（fill）、回傳部分的大量狀態（mass status），或為此失敗將有界的回報集合標記為不完整。否則，委託（order）或部位（position）回報，可能使引擎在沒有 venue 手續費的情況下，推斷出相同的數量。

啟動期間，該錯誤會阻止節點啟動，並讓該 client 的大量狀態（mass status）保持未套用。週期性與定向對帳（reconciliation），會將受影響的工作推遲到稍後的週期。

##### 推斷成交（fill）

對每個由 adapter 支撐的推斷成交（fill）呼叫該 hook：外部與快取的委託（order）、持續對帳（reconciliation），以及定向委託（order）恢復。若手續費計算失敗，引擎仍可套用有效的明確成交（fill），但會將剩餘的推斷數量，與依賴它的終態轉移保持擱置。

對外部委託（order），要在快取或事件轉移可能阻止重試之前，先計算手續費。若負責的執行 client 不可用，將推斷成交（fill）擱置；不要把缺失的 client 當作 `Ok(None)` 回應。

傳入與推斷成交（fill）事件相同的數量、價格與流動性方向（liquidity side）。快取委託（order）可能已有先前的成交（fill）；對這種委託（order），以未入帳增量數量反解出的價格計算手續費，不要以 venue 回報的累計均價計算該手續費。

僅涉及部位（position）的合成修正，沒有底層交易證據，手續費可以未指定。不要把聚合值或通用值，當成該未知成交（fill）的精確手續費；這種情況與 venue 計算失敗不同。

##### WebSocket 交易處理

以原子方式處理每筆 WebSocket 交易。在以下任何動作之前，先建構所有自有的 maker 與 taker 成交（fill）回報：

- 發布任何回報。
- 變動成交（fill）追蹤器。
- 消耗該交易的去重鍵。

只有在所有回報都成功路由之後，才消耗該鍵。

失敗時，記錄錯誤，並讓該交易保持未處理。不要確認受影響的委託（order）、不要將其推入終態，也不要將其標記為永久無法對帳（reconciliation）。重複或重連重放，可以重試該交易。排程的 REST 對帳（reconciliation）仍是權威的恢復路徑；WebSocket 處理器（handler）不會發起立即的 REST 請求。

#### 有界的大量狀態（mass status）回報

當執行 client 對歷史對帳（reconciliation）回報，套用較低的時間邊界時，以 `ExecutionMassStatus::set_report_window(Some(lookback_start), reports_complete)` 記錄該合約。為大量狀態（mass status）請求擷取單一截止點，並在每個歷史委託（order）與成交（fill）查詢中使用同一個值。移動的截止點，可能在不同邊界省略紀錄，產生一個在 venue 上從未存在過的回報集合。

只有當以下兩個條件同時成立時，才設 `reports_complete=true`：

- 詮釋該有界歷史所需的每個來源都已完成。
- 所有必要的紀錄都已解析、映射並連結到其委託（order）。

失敗的必要來源、無法解析或映射的必要資料列、或缺少其必要委託（order）回報的歷史成交（fill），都會使該集合不完整。保留成功的部分與權威的活躍委託（order），但不要把失敗的歷史查詢，表示為成功的空結果。

手續費建構是部分有界歷史的例外。遵循[手續費失敗處理](../../../docs/developer_guide/adapters.md#commission-failure-handling)，讓回報請求失敗，而不是回傳省略受影響成交（fill）的集合。

:::danger[部位（position）回報解析即市場曝險（exposure）]
**精確解析部位（position）回報。引擎將每個明確回報視為該部位（position）本身，接著在對帳（reconciliation）容差（tolerance）內對齊，或以失敗封閉（fail closed）收場。** 錯誤的數量、錯誤的方向、被丟棄的資料列，或被發明的零部位（flat），都會變成 strategy 會拿來交易的曝險（exposure）。

引擎預設會產生到達你所發布回報所需的委託（order）與成交（fill）；它無法恢復你丟棄或發明的部位（position）事實。

只對 venue 明確陳述的事實發布回報：

- 未平倉數量與方向，作為持倉回報
- 沒有部位（position），作為明確的零部位（flat）回報——且只在涵蓋證明該部位（position）為零之後

不要為以下情況發布回報：

- 沒有權威涵蓋的被省略金融商品（instrument）
- null 數量
- 未解析的資料列
- 不發布部位（position）的 venue

丟棄一個被回報的零或零部位（flat），或在沒有權威涵蓋的情況下發明一個零，是 adapter 的編碼錯誤。完整的 venue 快照，只有在其已記錄成文件的涵蓋範圍包含該部位（position）時，才能確立零部位（flat）；缺失或失敗的回應不能。
:::

當部位（position）來自已快取的串流時，只有當來自目前連線世代（epoch）的完整快照，明確涵蓋該金融商品（instrument）時，缺席才證明零部位（flat）。重連時使快照涵蓋失效，並在某一列無法解析或映射時，保持其未涵蓋。只有在該涵蓋確立之後，才對缺席的已觸及商品，發出明確的無部位（flat）回報。

在 live 派發與大量狀態（mass status）之間，保持穩定的 venue 委託（order）與交易身分。venue 提供時納入 client 端委託（order）連結；`venue_position_id` 亦同。這些欄位讓執行引擎（execution engine）能區分連貫的生命週期與歧義的歷史。引擎的經濟套用規則，見[有界歷史安全性](../../../docs/concepts/execution/reconciliation.md#bounded-history-safety)。

#### 對帳（reconciliation）期間的金融商品（instrument）解析

回報產生時，要將每筆紀錄的金融商品（instrument）解析出來，才能以正確的價格與數量精度，解析 venue payload。從 adapter 在 connect 期間載入的金融商品（instrument）中解析，並依該紀錄是否在範圍內，來分類缺失。

產生回報時，不要向 venue 請求金融商品（instrument）：

- 逐筆紀錄的請求，會成倍增加啟動對帳（reconciliation）已對 venue 速率限制發出的批量查詢。
- 隱藏的請求，使對帳（reconciliation）的時序與結果不可重現。
- 失敗的請求，無法與 venue 沒有的金融商品（instrument）區分。

改為在 connect 期間，就載入 adapter 所需的一切。

範圍內的紀錄缺少金融商品（instrument）時，絕不靜默丟棄。被丟棄的未成交委託（open order）回報，與 venue 從未有的委託（order）無法區分，這會使引擎把活躍委託（order），解析為在 venue 上缺失。範圍決定缺失是否為預期，因此先評估範圍，再分類紀錄：

| 紀錄                                                   | 結果                           | 回報集合                     |
| ------------------------------------------------------ | ------------------------------ | ---------------------------- |
| `load_ids` 範圍外                                      | 以 debug 記錄並丟棄           | 不受影響                     |
| 範圍內，未成交委託（open order）或部位（position）狀態回報  | 從回報請求回傳錯誤             | 不回傳                       |
| 範圍內，已關閉或歷史紀錄                               | 記錄一條指明金融商品（instrument）的 warning | 歷史有界時即為不完整 |

`InstrumentProviderConfig.load_ids` 定義了該範圍。當它指名一個明確集合時，集合之外商品的紀錄屬於預期缺席而非錯誤；因此，範圍限定於單一金融商品（instrument）的節點，不會因 venue 回傳其餘商品的紀錄，而失敗或警告。

歷史查詢經常會超出已載入的金融商品（instrument）集合，因為到期會讓早先成交（fill）仍引用的商品退役。為了一個已到期商品，而讓有界歷史查詢失敗，會扣留該查詢回傳的所有其他紀錄；因此，透過 `set_report_window` 記錄不完整。

**部位（position）效應**：

- 不完整不否決明確的部位（position）回報。
- 沒有明確部位（position）回報的金融商品（instrument），其有界成交（fill）不改變部位（position）。
- 只有在涵蓋證明 venue 沒有部位（position）時，才發出明確的零部位（flat）回報。不要省略該資料列，而期待引擎推斷為零部位（flat）。

`reconciliation_instrument_ids` 是在執行引擎（execution engine）收到回報之後才過濾，因此無法防止 adapter 內部的解析失敗。把 adapter 的範圍，放在其金融商品（instrument）供應器的配置中。

#### 追蹤中與外部的執行更新

依委託（order）所有權（ownership）路由執行更新，與派發模組的佈局無關：

- 對由本 client 提交並追蹤的委託（order），透過正常的委託（order）狀態機，發布型別化的委託（order）事件。
- 對未追蹤或外部的委託（order），發布 `OrderStatusReport` 與 `FillReport` 值，讓執行引擎（execution engine）可以對帳（reconciliation），或建立該外部委託（order）。

不要為未追蹤的委託（order），捏造 strategy 或 client 身分。在回報中保留可用的 venue 身分，讓引擎套用[外部委託（order）建立](../../../docs/concepts/execution/reconciliation.md#external-order-creation)。adapter 可以使用任何能證明此路由決策的狀態結構。

以兩個概念層，建模追蹤中的所有權（ownership）：

- **委託（order）身分**包含將更新關聯到已提交委託（order）的穩定欄位：客戶端委託 ID（client order ID）、strategy、金融商品（instrument）、方向與委託（order）類型。
- **委託（order）情境**將該身分，與已提交委託（order）的形狀結合。該形狀供應在不存取引擎快取的情況下，建構後續事件所需的欄位——包括數量、價格與觸發細節、有效時間（time-in-force）與執行旗標。

將 venue 委託（order）綁定、請求關聯、累計成交（fill）與取代狀態，放在該共同介面周圍的 adapter 自有情境中。

[`OrderIdentity` 與 `OrderContext`](../../../crates/live/src/execution/context.rs)提供該介面。從它們出發；只在 adapter 本地結構，同樣能證明該路由決策之處，才保留本地結構。

在送出、或 spawn 可能產生入站更新的工作之前，先註冊委託（order）情境。在處理活躍本地委託（order）的 live 更新之前，先恢復其情境，並在該委託（order）仍可能產生自有更新期間，保留該情境。不要僅為了限制重放狀態，就驅逐活躍的情境。

讓每個執行更新，只走一條明確的路由：

| 路由     | 證據                                       | 結果                                                       |
| -------- | ------------------------------------------ | ---------------------------------------------------------- |
| 追蹤中   | 活躍或擱置的情境擁有該委託（order）。      | 發布、去重，或安全地擱置型別化的委託（order）事件。        |
| 外部     | 不存在追蹤中、擱置或終態的所有權（ownership）。 | 轉發回報，供對帳（reconciliation）或外部委託（order）建立。 |
| 抑制     | 該更新已被證明為重複、過時或被取代。       | 既不發布事件，也不發布回報。                               |

缺少追蹤中的 metadata、解析失敗，或未解析的 venue 綁定，都不能證明更新屬於外部。沒有對應 Nautilus 生命週期事件的追蹤中狀態，是追蹤中的 no-op 或擱置更新——除非 adapter 將某個回報例外記錄成文件，並以測試覆蓋。

##### 觸發後的父委託（parent order）與子委託（child order）

某些 venue 在觸發之後，以一個子委託（child order）取代被追蹤的父 venue 委託（order）。將兩個 venue ID 視為同一個委託（order）情境：

- 保持客戶端身分穩定。
- 在觸發轉移的同時，原子地綁定子委託（child order）。子委託（child order）ID 對之後的事件與指令成為權威。
- 若子委託（child order）在綁定競態期間抵達，以 venue 連結完成追蹤中的轉移，或擱置該更新；不要將它路由為外部。
- 子委託（child order）成為權威之後，抑制過時的父委託（parent order）接受，以及任何會使子委託（child order）權威倒退的被取代父更新。

##### 不完整與遲到的更新

將這些情況與正常的追蹤中事件分開：

- 缺少型別化事件所需之交易身分或其他欄位的聚合父狀態，保持為追蹤中的 no-op 或擱置更新。權威的子委託（child order）產生 live 事件，而基於回報的恢復，留在對帳（reconciliation）路徑。
- 在追蹤中生命週期已達終態之後，才抵達、帶有新交易身分的成交（fill），保持為 `FillReport`。活躍的委託（order）情境已無法用於型別化事件，因此由對帳（reconciliation）套用該遲到的 venue 證據。

抑制終態重放，以及交易身分已被處理過的成交（fill）。

#### 事件排序與去重

venue 可能透過委託（order）回應、私有串流、查詢與對帳（reconciliation）結果，回報同一個轉換。依穩定的 venue 身分去重，而不是依遞送該更新的傳輸：

- 成交（fill）使用 venue 的交易或撮合 ID。當 venue 不保證全域唯一時，加入帳戶、金融商品（instrument）或產品身分。
- 當 live 派發與對帳（reconciliation）路徑可能重疊時，在兩者之間共享成交（fill）身分。
- 在解析與路由成功之前，不要消耗去重鍵。若實作採先預留，失敗後要釋放該鍵，讓重放可以恢復該事件。
- 對長壽命的去重狀態設限，但跨重連保留足以涵蓋 venue 重放的歷史。只有當協定證明舊識別碼不會回來時，才重置。
- 當先進先出的驅逐，符合重放合約時，重用共享的 [`FifoCache` 與 `FifoCacheMap`](../../../crates/common/src/cache/fifo.rs)。當多個狀態變更必須保持原子時，保留 adapter 專屬的鎖定。
- 讓重複的確認（acknowledgement）與委託（order）快照冪等。它們不得使狀態倒退，或發布第二個生命週期事件。

將活躍委託（order）情境、擱置的關聯、重放去重與終態墓碑（tombstone），保持為分離的生命週期概念——即使它們由同一個狀態物件擁有。對重放與墓碑（tombstone）狀態設限，但不讓驅逐把活躍委託（order）的更新，重新分類為外部。

對追蹤中的委託（order），明確的成交（fill）可能早於確認（acknowledgement）或未成交委託（open order）更新到達。只有在下列兩個條件同時成立時，才發布必要的前置生命週期事件：

- adapter 擁有完整的委託（order）身分。
- venue 證據證明該狀態。

記錄該合成轉移，讓稍後的確認（acknowledgement）不會重複它。未追蹤的委託（order），繼續透過回報處理，而不是合成的 strategy 事件。

當父委託（parent order）與子委託（child order）的更新，可能在不同串流上抵達時：

- 將 venue 委託（order）ID 綁定，與發布該綁定的生命週期事件一起序列化。
- 在路由子委託（child order）的成交（fill）或取消之前，先發布任何必要的 `OrderAccepted`、`OrderUpdated` 與 `OrderTriggered` 事件。
- 從同一個權威綁定路由指令。不要從可能仍在處理這些事件的引擎快取，推斷該綁定。

當 venue 以取消重送（cancel-replace）實作修改時，在路由取代腿之前，先更新 venue 委託（order）ID 映射。區分舊腿的過時取消，與活躍取代腿的取消，並從當前累計成交（fill）計算取代數量。此行為屬於 venue 專屬，需要聚焦的競態測試；它不意味著存在共享的派發狀態佈局。

聚焦的測試，要能區分追蹤中與外部更新、早於確認（acknowledgement）的成交（fill）、來自重疊來源的重複、提交或 venue 綁定競態，以及終態之後的過時更新。將活躍情境的保留，與有界重放驅逐分開測試。

#### 委託（order）指令的結果政策

以[執行政策](../../../docs/concepts/execution/policies.md)作為指令遞送、事件套用、持久化與恢復的跨 adapter 合約。

區分三種證據類別：

- **明確的本地失敗：** 本地證據證明該指令從未送出。提交前的確定性驗證是一例。在 `OrderSubmitted` 之前，先發布 `OrderDenied`。對取消或修改的準備，只有在下列兩個條件同時成立時，才發布對應的拒絕：

  - 該失敗可歸因於該指令。
  - 該失敗證明該指令未曾送出。

  否則，只記錄該失敗，不要捏造拒絕。
- **明確的 venue 結果：** 結構化的 venue 回應或狀態，明確接受、更新或拒絕單一指令。發布對應的領域事件。
- **未知結果：** 請求可能已到達 venue，但沒有明確的結果可用。讓指令保持 in-flight，等待串流更新、輪詢、查詢或對帳（reconciliation）。

```mermaid
flowchart TD
    command[Submit order] --> valid{Deterministic local validation passes?}
    valid -->|No| denied[OrderDenied]
    valid -->|Yes| submitted[OrderSubmitted]
    submitted --> unsent{Local evidence proves no transmission?}
    unsent -->|Yes| rejected[Emit OrderRejected]
    unsent -->|No| evidence{Definitive venue evidence?}
    evidence -->|Accepted or updated| event[Apply the venue event]
    evidence -->|Explicit rejection| rejected
    evidence -->|No| unknown[Keep the outcome unknown]
    unknown --> recovery[Resolve from stream, query, polling, or reconciliation]
    recovery --> event
    recovery --> rejected
```

若提交失敗發生在 `OrderSubmitted` 之後，只有當本地證據證明該指令從未送出時，才發布 `OrderRejected`。否則，讓委託（order）保持 in-flight，直到明確的 venue 證據解決它。

傳輸錯誤、逾時、斷線、task 取消、重試耗盡、HTTP 5xx 回應、速率限制、缺少確認（acknowledgement），與送出之後的解析失敗，通常都屬於未知結果。不要把它們轉換成 venue 拒絕。

對批次指令，逐筆套用證據。整個請求的失敗，不能證明每個子指令都失敗了。依已記錄成文件的 venue 語意，處理如「not found」或「already closed」之類的 venue 訊息；它們描述的可能是一場與成交（fill）或取消的競態，而不是明確的指令拒絕。

此政策保持獨立於送出指令所用的 HTTP 或 WebSocket 路徑。

#### 為證據類別命名

使用一致的名稱，讓指令失敗的分類可以跨 adapter 相互比較，且同一個 wire 狀況得到一致的分類。將每個改變狀態的委託（order）指令失敗，分類為一個 [`CommandFailure`](../../../crates/live/src/execution/failure.rs) 變體：

| 證據類別           | `CommandFailure` 變體 | 此證據是否產生終態事件 |
| ------------------ | --------------------- | ---------------------- |
| 明確本地失敗       | `NotSent`             | 會                     |
| 明確 venue 拒絕    | `VenueRejected`       | 會                     |
| 未知結果           | `Ambiguous`           | 絕不                   |

`Ambiguous` 分類本身，絕不產生終態事件。稍後來自串流更新、查詢、輪詢或對帳（reconciliation）的明確證據，仍可將該指令解析為任一結果。

明確的 venue 接受或更新，不是失敗，不帶變體。直接套用該 venue 事件。

使用較低層保留下來的證據，在執行邊界一次性地分類；不要在每個發布點，重新對錯誤列舉做分支。將此套用到每個改變狀態的委託（order）指令——提交、修改與取消皆然，包括其批次與清單形式。只針對單一指令類型的分類器，會讓其餘指令的分類漂移（drift）。查詢不產生終態指令事件，不需要分類。

將此軸與 `is_retryable` 保持分離。可重試性回答「是否再次送出請求」；歧義性回答「venue 是否可能已對第一次嘗試行動」。一個錯誤可以兩者皆是、只居其一、或兩者皆非——把它們塌縮，正是讓未知結果看起來像拒絕的原因。

兩種狀況容易歸錯類：

- 沒有明確指令證據的 HTTP 5xx 屬於歧義。它只證明指令未被確認，不證明 venue 沒有套用該指令；而閘道的 5xx，也不證明請求沒有到達 venue。
- 回應的解析失敗屬於歧義，而請求的編碼失敗屬於 `NotSent`。兩者可能以同一個序列化錯誤變體浮現，因此要依失敗發生在寫入邊界的哪一側來分類。

#### 將診斷與面向 strategy 的原因分離

讓結構化的診斷錯誤，貫穿分類與日誌。只在執行事件的邊界、於結果與重試決策之後，才推導面向 strategy 的原因。

對來自 client trait 的不透明錯誤，只記錄操作與受信任的公開指令 metadata。將型別化狀態、venue 代碼或傳輸分類，保留在其型別已知的 adapter 邊界；不要格式化任意錯誤 payload 來還原那些細節。共享的指令 logger 為了呼叫端相容，保留其錯誤參數，但省略其文字。

| 表示                 | 消費者                                | 必要內容                                                                                                |
| -------------------- | ------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| 診斷錯誤             | 分類、重試控制、日誌與維運者          | 型別化來源，加上可用的狀態、venue 代碼、端點、退避、傳輸與解碼情境。                                    |
| 面 strategy 的原因   | strategy 所消費的拒絕事件             | 有界的 venue 意義，不含 HTTP 前綴、回應信封（envelope）、標記語言（markup）、控制字元或機密。          |

以 [`OrderDeniedReason`](../../../crates/model/src/events/order/denied_reason.rs) 格式化標準化的本地拒絕訊息，並附上辨識診斷情境所需的最少後綴：

- 拒絕不需要診斷後綴時，發布 `CODE`。
- 單一型別化值，或自由文字診斷，使用 `CODE: value`。代碼已辨識出單一值，因此不要重複其名稱。
- 只有當多個型別化值需要消歧時，才使用 `CODE: key=value, key=value`。
- 當一個型別化值之後，接的是自由文字診斷時，使用 `CODE: value; free text`。

只有開頭的代碼是正規的。不要解析診斷後綴，來還原分類、可重試性或指令結果。

在邊界套用這些規則：

- 從型別化或結構化的證據分類。絕不從格式化後的顯示文字，還原狀態、可重試性或指令結果。
- 萃取乾淨的原因，不得抹除診斷錯誤，或抹除用來分類的證據。
- 優先使用已記錄成文件的 venue 錯誤欄位與代碼。在記錄、intern 或發布原始回退文字之前，先對其清理並設限；當沒有留下有用文字時，使用穩定的回退。
- 無論等效的 venue 證據，經由 HTTP、WebSocket、輪詢或對帳（reconciliation）中的哪一條到達，都透過同一套 adapter 自有的分類與原因函式映射。

當協定提供結構化的 venue 代碼或旗標時，從中設定 `OrderRejected.due_post_only`。否則，跨每個 venue 路徑，使用一個窄的、adapter 自有、有來源支撐的訊息分類器。測試精確的正向案例，以及接近但不相符的訊息。不要引入跨 adapter 的 venue 分類器。

## HTTP client 模式

### Client 結構

常見的設計，分離三種職責：

| 層           | 接受                             | 產出                                     | 擁有                                                 |
| ------------ | -------------------------------- | ---------------------------------------- | ---------------------------------------------------- |
| 原始 client  | venue 的請求與查詢型別。        | venue 回應模型與傳輸錯誤。               | 傳輸、認證、速率限制，與精確的 wire 編碼。           |
| 領域 client  | Nautilus 識別碼與領域值。        | 領域物件、回報或確認（acknowledgement）。 | 操作語意、解析情境、快取，與領域映射。               |
| 執行 client  | Nautilus 執行指令。              | 生命週期事件與執行回報（execution report）。 | 指令生命週期、失敗證據分類，與終態事件政策。     |

執行 client 是共享的指令結果邊界。原始與領域 client，保留足夠的 adapter 專屬證據，以區分「傳輸之前」的失敗，與「venue 可能已收到請求之後」的失敗。它們保持自然的 venue 與領域回傳型別；不要為了標準化指令處理，而讓它們回傳 `CommandFailure`。

跨 adapter 共享 `CommandFailure` 證據類別，與終態事件政策。將 venue 錯誤代碼、回應狀態、協定語意，及其到證據類別的映射，留在 adapter 之內。不要引入跨 adapter 的 venue 分類器，或共享的分類 trait。

當協定很小、原始／領域的拆分只會增加轉發方法時，使用單一 HTTP client 層。當不同產品家族的端點、簽章或回應模型不同時，按產品拆分。無論哪種結構，執行邊界都保持一致。

低階方法在可行時，以 venue 操作命名，如 `get_instruments` 或 `place_order`。領域方法以 Nautilus 語意命名，如 `request_instruments`、`submit_order` 或 `cancel_order`。

#### 請求流程

無論這些職責由一個或兩個 client 擁有，都要保持邊界明確：

1. 在領域邊界，驗證 Nautilus 輸入，並建構型別化的 venue 參數。
1. 在傳輸邊界，選擇 HTTP 方法與路徑，再序列化精確的查詢或主體。
1. 配置任何必要的請求身分、時間戳或 nonce。需要時，對精確的 wire 表示簽章，再連同適用的速率限制鍵，透過共享的 `nautilus_network::http::HttpClient` 送出。
1. 解碼回應信封（envelope），並保留傳輸、HTTP 狀態、venue 與解析的失敗。
1. 在領域邊界，以明確的金融商品（instrument）、帳戶與時間情境，將成功的 payload 轉換為領域型別。

將型別化的請求建構，與送出保持分離。這讓簽章與標準查詢編碼，無需伺服器即可測試。當回應轉換不需要 live 狀態時，放進純解析函式。

型別化的請求與查詢 builder，要保留「省略的欄位」、「明確的零」與「空值」之間的差異。必要的 venue 參數保持必要；缺席的可選參數，從 wire 表示中省略；並測試精確序列化後的查詢或主體。分頁測試涵蓋游標方向、包含式邊界、重複的邊界紀錄，以及重複游標或空頁，使分頁不可能無限循環。

### 請求簽章與認證

對每次嘗試，先建構 venue 要求的精確標準位元組，再對該表示簽章一次。測試：

- 欄位順序與分隔符。
- 時間戳與接收窗口的單位。
- 十進位與列舉的編碼。
- 主體或查詢的雜湊。
- 環境與帳戶識別碼。
- 可取得時，已知的 venue 向量。

保持 nonce 或序號的所有權（ownership）明確。若指令可以並發執行，定義 adapter 如何序列化、配置或拒絕衝突的 nonce。除非 venue 語意使之安全，絕不以新的身分，重試已簽章、會改變狀態的請求。

即使 venue 把請求身分、時間戳與 nonce，打包進同一個已簽章的 payload，也要將它們視為分離的協定欄位。配置 nonce 的元件，同時擁有其排序規則。從同一個預留值建構並簽章，然後依已記錄成文件的 venue 消耗語意，處理送出前失敗、不確定傳輸，與 venue 的 nonce 拒絕。序號不符時，先從權威來源重新同步，再發出後續會改變狀態的指令。測試確定性向量、並發配置、單調性或唯一性，以及序號被拒後的恢復。

### 錯誤處理與重試邏輯

映射傳輸、HTTP 狀態、venue 錯誤、解析與驗證的失敗，而不抹除其來源。只有當失敗被分類為暫時性，且操作可以安全重複時，才重試。在 client 邊界組合這兩個決策；僅作用於錯誤本身的述語，不是完整的重試政策。此合約適用於 HTTP 與 WebSocket 的請求路徑。

#### 分類暫時性失敗

暫時性失敗的分類，保持為 adapter 自有，因為 venue 狀態碼、錯誤代碼與速率限制語意各不相同。給每個 adapter 傳輸，恰好一個 production 分類器的入口。HTTP 與 WebSocket 共享的規則，在 adapter 內定義一次，再從那些入口呼叫。移除被取代的分類器路徑。不要引入跨 adapter 的 venue 分類器，或共享的 trait。

#### 以操作安全性把關重試

在每個呼叫點，對不安全的操作繞過重試，或傳入一個 `should_retry` 述語，將暫時性失敗分類與操作安全性結合。`POST` 可以安全重試，`DELETE` 也可以不安全。這實作的是[安全測試](../../../docs/concepts/execution/policies.md#safety-test)。

重複必須在以下條件全部成立時才安全：

- 它不可能二次套用一個狀態變更。
- 它不可能改動第一次嘗試未指名的委託（order）。
- 它不可能把一次更早的成功回報成拒絕。

對每種操作套用這些條件：

- 讀取或其他冪等操作，可以重試已分類的暫時性失敗。唯讀的 `POST` 可以重試。方法白名單（如 `GET` 與 `DELETE`）不能證明安全性。
- session-token 請求只有在以下條件下才可重試：

  - 重試只是額外鑄造一個短壽命 token。
  - 它不撤銷既有的 session。
  - 它不建立持久憑證。

- 提交、提交委託（order）清單、修改、取消、批次取消與全數取消指令，只送出一次。只有在「對穩定請求身分的重複偵測」、或「對同一目標的冪等語意」，在整個重試窗口內都成立時，才可重試。

該窗口不只是第一次委託（order）掛在帳上的時間：

- 它包含目標委託（order）成交（fill）或取消之後的時間。
- 它一直延伸到任何 venue 去重時鐘到期為止。讓重試預算在該時鐘之內結束。

Betfair 在 60 秒的 `customerRef` 窗口之內，保留 45 秒的委託（order）重試預算。

當該測試不成立時，只送出一次指令。讓未知結果留給串流更新、查詢、輪詢或對帳（reconciliation）解決。見[保留身分與歧義性](../../../docs/developer_guide/adapters.md#preserve-identity-and-ambiguity)。

#### 保留身分與歧義性

在重試閉包之外，配置語意上的請求身分，並讓它跨嘗試保持穩定。只有在變更這些欄位，不會改變 venue 的請求身分或重複偵測時，才重新產生認證時間戳、簽章或其他傳輸欄位。

> Ambiguity is monotonic across attempts for one semantic command. Once any attempt may have reached the venue, a later failure remains ambiguous.

對單一語意指令，歧義性跨嘗試單調。一旦任何嘗試可能已到達 venue，稍後的失敗就保持歧義。稍後的 venue 拒絕，只有在已記錄成文件的語意，使該回應對同一請求身分具有權威、並證明沒有任何嘗試被套用時，才解決該歧義。

接受只有在關聯到同一語意指令時，才解決歧義。在建構領域識別碼、或將其綁定到本地委託（order）之前，先驗證回傳 venue 識別碼的語法與預期範圍；非空字串本身不是證明。畸形或不符的識別碼，使結果保持歧義——除非另有獨立的權威證據，證明該拒絕。

將 venue 的「重複身分」回應，視為「venue 看過較早的、同一 wire 身分的請求」的證據，預設不是對原始指令的拒絕。只有當 adapter 證明是同一語意身分時，才用它解決當前指令。若身分可能碰撞、或其範圍不確定，保持結果歧義，並對 venue 狀態進行對帳（reconciliation）。

#### 處理退避與終止

尊重 venue 的退避與速率限制訊號，並在取消時停止重試。當共享的 [`RetryManager`](../../../crates/network/src/retry.rs)，其取消與退避模型合用時，就使用它。

`RetryManager` 會將型別化的 [`RetryError`](../../../crates/network/src/retry.rs) 傳給呼叫端的錯誤回呼（callback）：`Canceled`、`OperationTimeout`、`ElapsedBudgetExceeded` 或 `InvalidConfiguration`。當 adapter 必須區分其控制原因時，匹配變體；絕不對顯示文字做分支。`OperationTimeout` 所回傳的錯誤，會交由 `should_retry` 評估，因此當逾時應該重試時，把它映射到 adapter 的暫時性逾時變體。其他合成原因直接終止，不重新分類。

`InvalidConfiguration` 在操作可執行之前就產生，因此它是明確的本地失敗。保留該證據，而不是把它映射為傳輸或歧義的結果。

`RetryManager` 的控制錯誤，不記錄操作是否已執行。在 adapter 邊界，為會改變狀態的指令追蹤「可能的傳輸」——除非有更精確的證據，將進入送出操作視為可能已傳輸。只有當本地證據證明，沒有任何嘗試被送出時，才將取消、單次嘗試逾時與重試耗盡，分類為 `CommandFailure::NotSent`；否則，分類為 `CommandFailure::Ambiguous`。

依傳輸證據（而非回傳的錯誤外形），映射每一條預算耗盡的終止路徑。當錯誤帶有最小延遲、而有效的重試延遲放不進剩餘預算時，`RetryManager` 會回傳原始的操作錯誤，而非合成的預算錯誤。

#### 測試重試行為

聚焦的測試要能區分：

- 暫時性失敗與永久性失敗。
- 協定有暴露 venue 退避提示時，HTTP 429 回應「有提示」與「無提示」兩種情況。
- 會重試的唯讀或冪等操作（包括非 `GET` 請求），與只送出一次的提交、修改、取消、批次取消或全數取消。mock server 對那些指令恰好收到一次請求。可能傳輸之後的暫時性失敗，讓結果保持歧義，且不發布拒絕。
- 在一次可能已傳輸的先前嘗試之後的最終失敗，包括稍後的 venue 拒絕。
- 對同一語意指令的「重複身分」回應，與「不同指令的 wire 身分碰撞」。
- 語意請求身分跨嘗試保持穩定，包括協定允許時，以刷新過的認證欄位重試。
- 取消、單次嘗試逾時，以及「可能傳輸之前」與「之後」的每一條預算耗盡終止路徑。

#### 重試閘門（gate）符合規範（conformance）

此表只涵蓋 HTTP 重試閘門（gate）。它不是完整的普查，也不評估 WebSocket 或 gRPC 重試。新的 adapter 必須遵循安全測試；不要複製不安全的閘門（gate）。

狀態欄使用以下定義：

- **符合（Conforms）**：adapter 依操作判斷，在重複不安全時將委託（order）指令只送出一次；重複安全時得以重試。
- **過度限制（Over-restricts）**：委託（order）指令只送出一次，但閘門（gate）是 HTTP 方法，因此安全的 `POST` 沒有被重試。
- **不安全（Unsafe）**：委託（order）指令或其他狀態變更，可能被套用兩次。

| Adapter      | 重試閘門（gate）                                 | 委託（order）指令                                                                          | 狀態     | 備註                                                                                                        |
| ------------ | ------------------------------------------------ | ------------------------------------------------------------------------------------------- | -------- | ----------------------------------------------------------------------------------------------------------- |
| Architect AX | 方法白名單：`GET`、`HEAD` 與 `OPTIONS`。         | 只送出一次。                                                                                | 過度限制 | `POST /authenticate` 不重試。                                                                               |
| Binance      | 方法白名單：`GET`。                              | 只送出一次。                                                                                | 過度限制 |                                                                                                             |
| Betfair      | 歧義的委託（order）重試重用 `customerRef`。      | 在 45 秒預算與 60 秒 `customerRef` 窗口之內重試。                                           | 符合     |                                                                                                             |
| Bybit        | 錯誤可重試時，所有方法皆重試。                   | demo 的提交、提交委託（order）清單、修改、取消與批次取消會重試；全數取消在所有環境都重試。  | 不安全   |                                                                                                             |
| Coinbase     | 方法白名單：`GET` 與 `DELETE`。                  | 只送出一次。                                                                                | 過度限制 | 唯讀的預覽 `POST` 不重試。                                                                                  |
| Derive       | 讀取會重試；寫入只送出一次。                     | 只送出一次。                                                                                | 符合     | place、cancel 與 replace 使用 `send_private_write`；全數取消與依標籤取消使用 `send_private_once`。          |
| Hyperliquid  | `/info` 重試；`/exchange` 不重試。               | 只送出一次。                                                                                | 符合     |                                                                                                             |
| Kraken spot  | `send_request` 會重試。                          | 單筆取消會重試；提交與修改只送出一次。執行的全數取消選擇明確 ID 並只送出一次。              | 不安全   | `CancelAll` 與 `EditOrder` 會重試，但執行 client 不呼叫它們。非認證的 HTTP 4xx 被分類為網路錯誤。          |
| Lighter      | 委託（order）與推薦人寫入只送出一次。            | 只送出一次。                                                                                | 符合     |                                                                                                             |
| OKX          | 提交路徑豁免；其他 `POST` 請求會重試。           | 一般提交、修改與取消使用 WebSocket；algo 取消、價差取消與價差全取消經 HTTP 重試。           | 不安全   |                                                                                                             |

### 速率限制

共享的 [`HttpClient`](../../../crates/network/src/http/client.rs) 支援一或多個速率限制器。將限制器狀態的範圍，錨定在 venue 配額上，而不是錨定在某個方便的 Rust 物件：

- 跨「消耗同一額度」的 client 與操作，共享同一個桶。
- 只有在 venue 公布獨立配額時，才使用分離的桶。
- 送出請求之前，先取得所有必要的額度。
- 讓分頁與重試迴圈，留在同一政策之內。

貼合 venue 實際的計量方式：窗口形狀、突發行為、端點權重，與共享的外部流量。以頭條速率運作的令牌桶，在閒置突發之後，仍可能超過嚴格的滾動窗口。不要假設 wire 延遲會帶來餘裕。

當 venue 另外限制「並發的未確認（acknowledgement）指令」數量時，在送出速率限制器之外，加入一個閉環的在途（in-flight）閘門（gate）。在每個終態確認（acknowledgement）、拒絕或送出失敗時釋放槽位，並在重連時重置閘門（gate）。速率限制器本身，無法觀察確認（acknowledgement）延遲。

不要把某個 adapter 的桶名或配額，複製到另一個 adapter。將使用者可見的限制與配置，記錄在整合指南中。

## WebSocket client 模式

WebSocket 派發遵循共享的所有權（ownership）與路由合約，而模組佈局與狀態容器，保持 adapter 專屬。讓新程式碼對齊共享的網路抽象、有界的快取原語，與最接近的協定同儕。不要把某個 adapter 的派發模組、或多個 venue 狀態的聯集，當成目標架構。

### Client 結構

常見模式將外層 client，與處理器（handler）task 分離：

- 外層 client 擁有生命週期、認證協調、訂閱意圖，以及暴露給資料或執行 client 的串流。
- 處理器（handler）擁有 `WebSocketClient`、序列化指令、解碼幀，並發布型別化訊息。
- channel 跨越邊界，傳遞自有的指令與訊息。

有些 adapter 使用串流模式，並在 adapter 內自行重連；其他 adapter 則使用網路 client 的處理器（handler）模式與自動重連。兩者皆正當。只有當端點、認證、吞吐量或協定語意，值得額外的生命週期時，才拆分市場資料與交易的處理器（handler）。

依協定事實選擇 client 邊界：

| 協定形態                             | 可考慮的結構                          | 義務                                                       |
| ------------------------------------ | ------------------------------------- | ---------------------------------------------------------- |
| 單一端點與單一多工協定               | 單一 client 與處理器（handler）      | 以型別化 channel 身分路由，不重複生命週期狀態。            |
| 一種協定跨多個獨立的產品端點         | 一個協調器，搭配多個 client 的集合    | 對每個活躍的產品 client，連線、關閉並重放意圖。            |
| 分離的公開、私有或交易端點           | 分離的傳輸，在有用處共享模型          | 依各自的合約，對每個端點認證並恢復。                       |
| 不同的 wire 格式、簽章或重連規則     | 共享資料／執行邏輯之下的分離協定模組 | 將共享的金融商品（instrument）與委託（order）身分，保持在協定專屬程式碼之上。 |

此表是決策輔助，不是目標派發架構。不要只為了對齊另一個 adapter 的檔名而拆分 client；也不要在合併端點會隱藏獨立的認證、配額或恢復時，去合併它們。

```mermaid
flowchart LR
    subgraph client["Client (orchestrator)"]
        cmd_tx["cmd_tx<br/>├ Subscribe { args }<br/>├ PlaceOrder { params }<br/>└ MassCancel { id }"]
        out_rx["out_rx<br/><- {Venue}WsMessage<br/><- Authenticated<br/><- ChannelData"]
    end

    subgraph handler["Handler (I/O boundary)"]
        cmd_rx[cmd_rx]
        out_tx[out_tx]
        ws[WebSocket]
    end

    cmd_tx --> cmd_rx
    cmd_rx -->|"serialize"| ws
    ws -->|"parse -> transform"| out_tx
    out_tx --> out_rx
```

圖中展示的是常見的所有權（ownership）邊界，不是必要的型別或欄位名稱。

#### 處理器（handler）初始化交握（SetClient）

若干 adapter 透過 `SetClient` 指令，把已連線的 `WebSocketClient` 移入一個已在執行的處理器（handler）。其他 adapter 則以不同方式建構或發布處理器（handler）。無論哪種設計，都要保留這條不變量（invariant）：

> 任何公開的訂閱、委託（order）或控制指令，都不得搶在處理器（handler）初始化之前。
>
> No public subscribe, order, or control command can overtake handler initialization.

在發布指令發送端、或已連線狀態之前，先將初始化排入佇列，或使用另一個能證明相同順序的機制。測試在連線邊界發出的指令，使競態無法靜默丟失它。

### 認證

當認證狀態需要在 client、處理器（handler）與重連路徑之間共享時，使用 [`AuthTracker`](../../../crates/network/src/websocket/auth.rs)。協定細節仍屬 adapter：

- 開始一次認證嘗試，並關聯其回應。
- 從明確的 venue 幀，標記正面的成功或失敗。
- 在可重連的連線遺失時，使認證失效。
- 在終態關閉時，讓等待者失敗。
- 在認證成功之前，封鎖私有重放與指令。

可刷新的 token、多帳戶 session，與混合的公開／私有端點，需要 adapter 專屬狀態。讓該狀態靠近憑證與訂閱路徑，並以聚焦的測試，涵蓋輪替或過期。

### 訂閱管理

當 venue 具有需確認（acknowledgement）的訂閱、或重連重放時，使用 [`SubscriptionState`](../../../crates/network/src/websocket/subscription.rs)。它將意圖與確認分離，並為重複的訂閱者，納入參考計數。

| 狀態         | 意義                                                                 |
| ------------ | -------------------------------------------------------------------- |
| 擱置訂閱     | client 意圖訂閱，並等待 venue 確認（acknowledgement）或首批資料。   |
| 已確認       | venue 已確認（acknowledgement）該訂閱，或為其送出了權威資料。       |
| 擱置退訂     | client 意圖移除該訂閱，並等待確認（acknowledgement）。               |

| 觸發                                   | 共享操作                                 | 結果                                             |
| -------------------------------------- | ---------------------------------------- | ------------------------------------------------ |
| 第一個本地訂閱者                       | `try_mark_subscribe` 或 `mark_subscribe` | 記錄擱置的訂閱意圖，並在需要時送出。             |
| 訂閱確認（acknowledgement）或權威首幀  | `confirm_subscribe`                      | 將擱置意圖移為已確認。                           |
| 訂閱失敗                               | `mark_failure`                           | 保持訂閱意圖擱置，以待恢復。                     |
| 最後一個本地訂閱者                     | `mark_unsubscribe`                       | 移除活躍意圖，並記錄擱置的退訂。                 |
| 退訂確認（acknowledgement）            | `confirm_unsubscribe`                    | 移除擱置的退訂，而不抹除稍後的重新訂閱。         |

當協定有提供時，從明確的 venue 確認（acknowledgement）進行確認。若確認（acknowledgement）缺席或不可靠，權威的首批資料，也可以確認該主題（topic）。兩條路徑可以並存，因為確認是冪等的。絕不只憑本地送出成功，就進行確認。在負面的訂閱結果上，呼叫 `mark_failure`，讓重連保留該意圖。分開關聯退訂結果，使遲到的訂閱確認（acknowledgement），無法復活已移除的意圖；而過時的退訂確認（acknowledgement），無法抹除稍後的重新訂閱。

從 venue 的訂閱參數，推導穩定的主題（topic）鍵；但當重放會因而需要的有損解析時，保留原始參數。重連時：

1. 使連線與認證狀態失效。
1. 重建傳輸。
1. 需要時進行認證。
1. 重放活躍與擱置的訂閱意圖。
1. 從明確的確認（acknowledgement）或權威資料，確認訂閱。
1. 在下游消費者必須重置協定狀態時，通知它們。

不要重放擱置中的退訂。處理遲到或過時的確認（acknowledgement），而不復活已移除的訂閱。`SubscriptionState` 提供這些狀態轉移；adapter 則提供 wire 關聯。

### 訊息路由

保持路由邊界可稽核：

- 對原始幀只解碼一次。
- 在領域資料之前，先處理傳輸控制、認證與訂閱確認（acknowledgement）。
- 選擇解析器之前，先驗證 channel 與產品身分。
- 將 venue payload，轉換為一個型別化的 adapter 訊息，或有界的訊息序列。
- 在可行之處，於可變的協定狀態之外，派發領域事件。
- 保留足以關聯執行回應，並對重疊來源去重的身分。

處理器（handler）擁有傳輸控制、認證、訂閱確認（acknowledgement）、幀解碼，與協定關聯。消費端的資料或執行 client，擁有領域路由與發布。當解析依賴處理器（handler）自有的協定狀態時，解析可以留在處理器（handler）之內；但「追蹤中 vs 外部」的執行所有權（ownership），仍是由 client 做的決策。

回報畸形幀時，將解析錯誤，與一段清理後、有界的 payload 摘錄，分開記錄。絕不記錄原始的認證幀，或任何 schema 可能含有機密材料的幀。對端關閉碼在收到它的傳輸層記錄；將任意伺服器控制的原因排除在診斷之外，但在重試分類或遞送需要時保留它們。adapter 不應重複共享傳輸的日誌。

派發模組的佈局、中間層的列舉名稱、情境登錄表（registry）、venue 綁定與狀態容器，保持 adapter 專屬。偏好能讓協定所有權（ownership）與狀態轉移，變得可測試的最小設計；只有當多個 adapter 共享其語意與原子性時，才抽取另一個元件。

### 重連與關閉

> Reconnection must restore protocol state, not only the socket.

重連必須恢復協定狀態，而不只是 socket：

- 在回報 client 活躍之前，先重建或替換指令路徑。
- 重新認證私有 session。
- 恢復訂閱意圖，與必要的金融商品（instrument）情境。
- 當 venue 需要全新的啟動程序時，重置序號、快照或缺口狀態。
- 保留為了關聯遲到回應、或對帳（reconciliation），所需的在途（in-flight）執行狀態。

在適用之處，同時支援 WebSocket 控制幀與 venue 的文字心跳。讓共享 client 處理協定的控制幀；應用層的心跳訊息，留在 venue 處理器（handler）中。

#### 重連所有權（ownership）

處理器（handler）模式的 client，透過共享 client 請求重連，而不是自帶私有的重連迴圈。其 `request_reconnect`，只有在該呼叫確實將活躍的 client，移入重連狀態時，才回傳 `true`。當 adapter 必須區分 `ReconnectRequestOutcome` 的各個變體時，取用重連 handle 上的 `request_reconnect`——因為「已在重連」「正在斷線」「已關閉」或「傳輸不支援」，各自需要不同的應對。串流模式的 client，擁有自己的重連迴圈，其 handle 會回報 `Unsupported`。

#### 關閉

關閉程序向 task 發出訊號、請求傳輸關閉，然後依有界的政策，join 或 abort 擁有的工作。讓重複的關閉保持安全。當 client 物件可以被克隆時，不要假設處理器（handler）的 `JoinHandle` 只有一個擁有者。

### 背壓

共享的 WebSocket 傳輸與 adapter 事件路徑，使用**無界**的 Tokio channel，讓接收迴圈不必等待佇列容量。為 live 事件路徑保留該慣例。引入有界 channel、合併、丟棄、或「滿載即斷線」的政策，會改變平台語意，需要明確的共享設計，而不是 adapter 本地的變更。

無界佇列，以記憶體成長換取背壓。保持接收迴圈的工作聚焦、暴露處理器（handler）的失敗，並測試從「已斷線的消費者」恢復。

> Never drop execution events.

絕不丟棄執行事件。市場資料只有在其協定合約，定義了該恢復方式時，才可以使用快照與重新同步。

## Task 管理

在選擇儲存與關閉路徑之前，先依所有權（ownership）為每個 production task 分類：

| 所有權（ownership）   | 用態                                                                         | 必要行為                                                                  |
| --------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| session 範圍          | 串流消費者、keepalive、健康輪詢、刷新迴圈與重連驅動器。                      | 一個 session 群組，從成功准入到斷線或啟動失敗為止，擁有該 task。          |
| 指令範圍              | 由同步資料請求或執行指令 spawn 的工作。                                      | 一個獨立的指令群組擁有該 task，不將其結果綁定到傳輸 session。             |
| 明確單例              | 其 handle 或型別化結果，必須保持在擁有狀態、以供直接 join 的單一 task。      | 儲存一個具名 handle，並套用相同的有界 join、強制 abort 與失敗回報規則。   |
| 處理器（handler）本地 | 重試 future、發送工作器，與在同一個處理器（handler）內建立並 join 的子工作。 | 處理器（handler）在退出前排空該工作，並向其擁有者暴露失敗。               |
| 協定例外              | 型別化扇出結果、鍵控逾時，或本地 join 仍保留協定意義的工作。                  | 將例外保持本地、說明共享群組為何會失去意義，並測試其關閉路徑。            |

即使兩個群組採用相同的逾時政策，也使用分離的 session 與指令群組。斷線結束 session，而一個已被接受的指令，仍可能需要對帳（reconciliation）或明確的歧義結果。不要讓傳輸關閉，靜默地重新分類該指令結果。

### Task 儲存與觀察

[`TaskHandles`](../../../crates/common/src/live/task.rs) 儲存單元輸出的 task handle，而不設定 spawn、取消、世代或 join 政策。在定義這些規則的元件之內使用它。

[`TaskGroup`](../../../crates/live/src/task.rs) 為單元輸出的 session 與指令 task，提供共享的 live client 政策。當 client 狀態必須觀察群組化 task 的邏輯名稱、實例身分或終態時，使用 `TaskGroup::spawn_named`。其 `TaskRef` 是唯讀的：群組仍是取消與 join 的唯一擁有者；唯讀觀察不會使該 task 成為明確單例。

`TaskRef::is_active` 與 `TaskRef::is_finished` 暴露相同的單向生命週期狀態。活躍表示該 task 已被准入，且尚未到達終態；一個 task 可能在 `spawn_named` 回傳之前就已完成。兩種狀態都不證明使用者 future 已收到第一次 poll。

同一個 task 模組的 `finish_task` 函式，對明確單例的 handle 套用有界政策，而不抹除型別化結果。另一個明確所有權（ownership）模式，是如 [Async code](../../../docs/developer_guide/rust.md#async-code)所述，透過 `nautilus_common::live::get_runtime().spawn()` 進行 spawn，之後保留或在本地等待回傳的 handle。

### 透過 task 群組 spawn

同步的 client trait 方法，不得阻擋活躍的 Tokio runtime。克隆自有的輸入、spawn 該非同步操作，並回傳本地的驗證結果。將 client 擁有的工作，註冊到其 `TaskGroup`。該群組在開啟 task 的啟動閘門（gate）之前，就先儲存 handle；因此一次並發的關閉，要嘛擁有該 task，要嘛拒絕其准入。

[Tokio 使用 hook](../../../.pre-commit-hooks/check_tokio_usage.sh) 在 adapter 的 production 程式碼中，拒絕 `tokio::spawn`，並要求完整限定的 Tokio spawn、time 與 sync 路徑。

保持同步邊界小巧：

```rust
fn spawn_request<F>(&self, description: &'static str, future: F)
where
    F: Future<Output = anyhow::Result<()>> + Send + 'static,
{
    let future = async move {
        if let Err(e) = future.await {
            log::warn!("{description} failed: {e:?}");
        }
    };

    if let Err(e) = self.command_tasks.spawn(future) {
        log::warn!("Skipping {description} after shutdown began: {e}");
    }
}
```

在建構 future 之前，先驗證指令並克隆每個輸入。活得比 trait 呼叫更久的工作，不得捕捉以下值：

- `RefCell` 借用。
- 快取防護。
- 時鐘借用。
- 對該指令的參照。

當長壽命 task 建立子工作時，從擁有的群組擷取一個 `TaskSpawner`。當那些子 task 也需要在關閉失敗中具有身分時，使用 `TaskSpawner::spawn_named`。來自較舊世代的 spawner，無法在替換世代中註冊工作。

給每個 task：

- 一個負責 join 或 abort 它的擁有者。
- 一個供失敗日誌使用的穩定描述。
- 一條取消路徑。
- 不保留 `RefCell` 或引擎借用的自有輸入。

將型別化的 task 結果，保持在等待它的元件本地。當 `T` 帶有委託（order）、傳輸或啟動證據時，不要為了塞進單元輸出的群組，而抹除 `JoinHandle<T>`。

### 關閉並重開 task 世代

task 關閉有分離的同步與非同步階段：

1. `stop`、`reset` 與 `dispose` 呼叫 `begin_shutdown`。這會關閉准入並取消當前世代，而不阻擋 runtime。只有當既有的同步合約，要求立即取消 task 時，才改用 `abort`。
1. `disconnect`、或下一次非同步的 `connect`，以必要的協定順序，關閉該世代的傳輸，並以有界的優雅與強制間隔呼叫 `finish_shutdown`。
1. `finish_shutdown` 反覆排空由允許競態註冊的 task；它回報意外的取消與 join 失敗。優雅間隔之後，它 abort 未完成的工作，並在其第二個界限之內，等待該強制 abort。
1. `start_generation` 只在先前世代排空之後，才重開（reopen）群組。逾時時，保留剩餘的 handle 並保持准入關閉。

當 `connect` 在建立傳輸或准入 task 之後失敗，回傳啟動錯誤之前，先套用同樣的順序：關閉該次嘗試建立的所有傳輸、排掉無法在該失敗中存活的 session 與指令工作，並將拆解失敗納入回傳或記錄的證據。

讓重複的 `begin_shutdown` 與 `finish_shutdown` 呼叫保持安全。一個同步的生命週期方法，可能在一個非同步邊界完成拆解之前，多次開始拆解。

### 絕不在 trait 方法中使用 block_on

live runner 會在 Tokio 之內，呼叫同步的資料與執行方法。在那裡呼叫 `block_on`，可能引發 panic，因為已經有活躍的 runtime。

| 邊界                                    | adapter 動作                                        | 原因                                                       |
| --------------------------------------- | --------------------------------------------------- | ---------------------------------------------------------- |
| 同步的 `DataClient` 或 `ExecutionClient`| 克隆自有輸入、spawn 該操作，並回傳。                | live runner 可能已在 Tokio 之內執行該方法。                |
| async 的 client、處理器（handler）或 task 方法 | 等待該操作，或將其與取消一起 select。        | async 邊界已參與活躍的 runtime。                           |
| 頂層 binary，或專屬的非 Tokio 執行緒    | 只有當該邊界擁有 runtime 生命週期時，才進行阻擋。  | 邊界建構正確時，不存在環境中的 runtime。                   |
| 測試                                    | 使用 `#[tokio::test]`，或測試自有的 runtime。       | 測試環境擁有 runtime 設置，並避免巢狀的 `block_on` 呼叫。  |

不要以頂層與測試的例外，來合理化在 live client trait 方法之內的阻擋。將不明確的邊界，重新設計為 async。

### 以 CancellationToken 優雅關閉（graceful shutdown）

多個 task 共享生命週期時，使用 `CancellationToken`。在 select 之中，讓取消與串流、計時器或回應 channel 並列。對群組化的 task，從世代群組或 spawner 取得子 token，並讓 `begin_shutdown` 取消其父 token。只有在 `finish_shutdown` 排空每個 handle、且 `start_generation` 重開（reopen）群組之後，才取得替換 token。重用已取消的 token，會使替換 task 立即退出；而在排空之前替換它，則會讓舊工作跨越重連邊界。

## 測試

測試在逐漸加寬的邊界上，證明 adapter 的語意。將標準的有效夾具（fixture），存放在 `test_data/` 之下，並讓一般的單元與整合測試，不涉及網路存取。從官方 venue 文件、或擷取的 venue 回應，取得有效的 payload；不要手工捏造。合成的畸形或變種輸入，在測試將其標記為此類時，對負面、屬性測試（property test）與模糊測試（fuzzing）仍然有用。

| 邊界                   | 典型位置                                    | 必要證明                                                                 |
| ---------------------- | ------------------------------------------- | ------------------------------------------------------------------------ |
| 純協定邏輯             | `src/**` 測試模組                           | 代號（symbol）、列舉、時間戳、十進位、簽章、編解碼器、解析器與畸形輸入。 |
| 公開 Rust client 邊界  | `tests/`                                    | 透過 mock server 的型別化 HTTP 與 WebSocket 行為、事件派發、生命週期與重試。 |
| Rust PyO3 邊界         | `tests/integration/python.rs` 或另一個 feature 閘控的 crate 測試 | 模組註冊、轉換、建構子，與代表性的 async 呼叫。                 |
| 公開 Python 套件       | `python/tests/unit/adapters/`               | 套件 import、配置、factory，以及 Rust 測試未證明的使用者可見行為。      |
| live venue 驗收        | adapter 的 examples 或測試節點              | 認證、訂閱、執行、回報、恢復，與已宣示的限制。                           |

### Rust 測試

repository 共享的測試政策：Rust 測試函式使用 `#[rstest]`、async 測試允許 `#[tokio::test]`、並拒絕 arrange/act/assert 註解。[測試慣例 hook](../../../.pre-commit-hooks/check_testing_conventions.sh) 在全 repository 強制這些規則。

#### 夾具（fixture）與解析器斷言

使用精確的夾具（fixture）值，並對每個穩定的輸出欄位做斷言。相異的輸入，應能暴露欄位調換、遺漏值、錯誤的精度，與意外的預設值。

解析器與序列化器的測試，應涵蓋：

- 每個支援的訊息或金融商品（instrument）家族，各一個寫實的夾具（fixture）。
- 十進位精度、數量、時間戳、ID 與列舉代碼的邊界值。
- 依 venue 合約，處理未知、缺失、null 與畸形的欄位。
- 協定有定義之處的往返，或標準位元組。
- 對被拒輸入的穩定錯誤。

當狀態欄位、分頁游標、時間戳，或巢狀的結果包裝器（wrapper）會影響行為時，保留完整的 venue 信封（envelope）。將夾具（fixture）的出處，記錄在夾具（fixture）本身、鄰近的 README，或來源清單中。對結構上不同的狀態——如 long、short、flat、empty 與部分成交（fill）——使用各自分離的真實 payload；不要把單一個 happy-path 夾具（fixture），變造成所有有效案例。

當 HTTP 與 WebSocket 測試，共享夾具（fixture）載入器或模型 builder 時，將僅供測試的程式碼，放在 `common::testing` 模組，而不是複製進 production 模組。沒有共享測試程式碼時，此模式為可選。

#### client 同步

透過 mock 的 HTTP 或 WebSocket server，驅動公開的 client 方法。對發布的事件、請求、連線狀態、訂閱狀態、重試次數與關閉行為做斷言。

當操作本身暴露通知時，優先使用由測試或 mock 擁有的通知：先訂閱、再讀取權威狀態，並在每次通知之後重新檢查它，使「讀取」與「等待」之間發生的轉移不會被錯過。不存在合適訊號時，使用 [`wait_until_async`](../../../crates/common/src/testing.rs)。當受測的對象就是時間窗口本身時，短暫的 sleep 是正當的，但它不應掩蓋缺少的同步點。

### 功能與整合測試

以成功與逆境兩種協定證據，鍛鍊每個公開邊界：

| 介面          | 成功證據                                                                   | 失敗與恢復證據                                                                     |
| ------------- | -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| HTTP client   | 精確的方法、路徑、查詢或主體、認證，與型別化回應。                        | 缺少憑證、venue 錯誤、畸形主體、重試分類，與分頁終止。                             |
| WebSocket client | 連線、認證、心跳、訂閱確認（acknowledgement），與型別化路由。          | 認證失敗、畸形幀、過時的確認（acknowledgement）、斷線、重放與關閉。                |
| 資料 client   | 請求與訂閱，以正確的身分與時間，產生完整的領域事件。                      | 新鮮度、過濾、畸形輸入、串流缺口、退訂與重連行為。                                 |
| 執行 client   | 指令產生有序的事件、帳戶狀態，與對帳（reconciliation）回報。              | 本地拒絕、明確拒絕、未知結果、重複、部分批次，與啟動恢復。                         |

mock 傳輸應暴露足夠的狀態，以對請求、連線次數、認證、訂閱與發布的事件做斷言。等待那些可觀察的條件，而不是 sleep。對邊界的兩側同時做斷言：精確的 venue 請求，以及產生的 Nautilus 事件或回報。

資料測試涵蓋每個宣示的請求與訂閱，另外加上：

- 金融商品（instrument）的身分、精度與新鮮度。
- 快照與增量的 order book 邊界。
- 多個代號（symbol）或產品家族，共享同一條連線。
- 確認（acknowledgement）、拒絕、退訂、重連與重新訂閱行為。
- 畸形或未知的訊息，不遺失之後的有效資料。

執行測試涵蓋每個宣示的指令與回報，另外加上：

- 提交之前的本地拒絕。
- 明確的 venue 拒絕。
- 每條會改變拒絕結果的路徑，其診斷情境，與精確的乾淨面 strategy 原因。
- 保持可對帳（reconciliation）的未知傳輸結果。
- 一次歧義的嘗試，之後跟著一個「看來明確」的回應。
- 缺失、畸形與不符的回傳 venue 識別碼。
- 結構化的錯誤欄位，與有界的原始主體回退：空、純文字、畸形的結構化資料、標記語言（markup）、無效 UTF-8，與過大的輸入。
- 等效的 HTTP、WebSocket、輪詢與對帳（reconciliation）證據，產生相同的原因與分類。
- 結構化的 post-only 證據，或精確的文字分類器，包括接近但不相符的訊息。
- 部分的與逐筆的批次結果。
- 重複或亂序的串流更新。
- 帳戶狀態、未成交委託（open order）、成交（fill）、部位（position），與啟動對帳（reconciliation）。
- 跨有界的委託（order）與成交（fill）查詢，使用單一固定的截止點，包括落在邊界上的紀錄。
- 對每個會獨立失敗的回報來源，提供完整與不完整的大量狀態（mass status）。
- 重連後的部位（position）快照涵蓋、被略過的列、明確的無部位（flat）回報，與缺席的金融商品（instrument）。
- 當有界歷史不完整或歧義時，精確的委託（order）恢復，且不產生部位（position）或投資組合（portfolio）效應。
- 冪等的 stop、reset 與釋放。

讓 adapter 測試聚焦於 adapter 行為。[資料測試規格](../../../docs/developer_guide/spec_data_testing.md)與[執行測試規格](../../../docs/developer_guide/spec_exec_testing.md)定義了共享的情境目錄與跳過規則；連結到它們，而不是把部分清單複製進 adapter 的 README。

### 驗收測試

只在確定性測試通過之後，才執行驗收測試。使用 testnet 或受控帳戶，並記錄：

- venue 環境與產品。
- 支援與跳過的規格案例。
- 實際鍛鍊到的委託（order）類型與旗標。
- 實際鍛鍊到的重連或恢復案例。
- venue 限制、速率限制與已知缺口。

> Acceptance tests must verify events and venue state, not only the absence of errors.

驗收測試必須驗證事件與 venue 狀態，而不只是「沒有錯誤」。依測試計畫清理未成交委託（open order）與部位（position），且絕不從單一個 happy path，推斷 production 支援。

提供適用的 tester 進入點：

- Rust：`crates/adapters/<adapter>/examples/node_data_tester.rs` 與 `node_exec_tester.rs`；當協定按產品拆分時，提供產品子目錄。
- Python：`examples/live/<adapter>/data_tester.py` 與 `exec_tester.py`，使用 `LiveNode` 以及 Rust 的配置與 factory 類別。

Python tester 的設定，位於檔案頂端的模組層級常數。執行該腳本會立即連線並啟動，而不使用 CLI 旗標。

**執行 tester 預設會下出真實委託（order）。** 在模組頂端以 warning 聲明這一點；在 `ExecTesterConfig` 中明確設定 `dry_run=False`，以宣示 dry-run 選項的存在。Rust tester 的控制方式各異；執行前先檢視。

### Python 邊界測試

對暴露給 Python 的 adapter，先測試 Rust 模組，再測試廣泛的 Python 工作流。驗證：

- 該模組可在 runtime 路徑上 import。
- stub metadata 指向公開的 adapter 套件。
- 配置轉換保留可選值，並拒絕未知欄位。
- factory 能對配置向下轉型，並建構正確的 Rust client。
- 代表性的 async client 方法，會轉換成功與錯誤的結果。

在 Python 的金融商品（instrument）邊界，使用 `instrument_any_to_pyobject` 與 `pyobject_to_instrument_any`，以在雙向保留具體的金融商品（instrument）變體。

變更已匯出的 Rust 型別或簽名後，以 `make py-stubs` 重新產生 stub。[產生漂移（drift）檢查](../../../scripts/ci/check-generated-drift.bash)驗證產生器的輸入，與已提交的 `.pyi` 輸出一致。

## 效能與穩健性

在功能、整合與驗收工作，確立了正確行為之後，才加入這些套件。它們為已確認的熱路徑（hot path）與不可信的 venue 輸入，深化保證；它們不取代符合規範（conformance）測試。

### 標準基準測試

以 Criterion，對「經測量確認重要」的 production 邊界，進行深度效能檢驗。Lighter 與 Derive 的套件，提供參考結構：

| 套件               | 標準邊界                                                                                                | 參考                                                                                                                      |
| ------------------ | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `benches/data.rs`  | 從原始 venue 幀或 payload，經解碼、解析、必要時的快取查找，到 Nautilus 領域建構。                      | [Lighter data](../../../crates/adapters/lighter/benches/data.rs)、[Derive data](../../../crates/adapters/derive/benches/data.rs) |
| `benches/exec.rs`  | 委託（order）指令經序列化與簽章；適用時，入站執行 payload 經事件派發。                                  | [Lighter execution](../../../crates/adapters/lighter/benches/exec.rs)、[Derive execution](../../../crates/adapters/derive/benches/exec.rs) |
| `benches/micros.rs`| 僅解碼、僅解析，與聚焦的元件成本，用於定位在管線邊界發現的回歸。                                        | [Lighter micros](../../../crates/adapters/lighter/benches/micros.rs)、[Derive micros](../../../crates/adapters/derive/benches/micros.rs) |

將共享的寫實金融商品（instrument）、payload、簽章器狀態與其他夾具（fixture），放在 `benches/common/`。當 production 不會在每次操作時，負擔設置、配置與狀態成本時，就將它們放在計時區域之外建構。當設置屬於真實熱路徑（hot path）的一部分時，則將它納入。

先測量代表性的端到端管線。加入診斷性元件，是為了解釋回歸，不是為了膨脹套件。當以位元組、訊息、委託（order）或其他單位，能夠澄清營運容量時，設定吞吐量。

對已確認的熱路徑（hot path）——如簽章、雜湊、二進位編解碼器或認證——加入 venue 專屬套件。Lighter 有聚焦的密碼學套件，Derive 有一個簽章套件。不要要求該 adapter 用不到的類別。Lighter 已記錄的簽章數字與官方 Go 對照，見 [Lighter adapter 基準測試](../../../crates/adapters/lighter/benches/BENCHMARKS.md)。

工具選擇、基線、噪訊控制與結果報告，遵循 repository 的[基準測試指南](../../../BENCHMARKING.md)。基準測試結構與本地命令，使用 [Criterion 實務指南](../../../docs/developer_guide/benchmarking.md#writing-criterion-benchmarks)。

### 模糊測試（fuzzing）

覆蓋率導向的模糊測試（fuzzing），在任意 venue 位元組或數值跨越信任邊界之處，增加保證。優先：

- 原始 WebSocket 或二進位幀的解碼。
- 十進位、時間戳、代號（symbol）與列舉的正規化。
- 簽章 payload 與標準編碼。
- 雜湊與二進位編解碼器。
- nonce 或序號的配置。
- 其他接受不可信輸入的 venue 專屬解析器與編碼器。

當 `test_data/` 中的代表性 payload，能改善涵蓋時，以其作為解析器與解碼器的種子語料。讓 harness 維持在 live 網路與 runtime 層之下，除非該 target 特別需要其中一個邊界。

僅僅免於 panic 只是基線。要斷言確定性的性質，例如：

- 編碼/解碼往返。
- 標準編碼與冪等性。
- 長度、精度、範圍與配置的上限。
- 確定性的雜湊與簽章。
- 單調的 nonce 或序號模型。
- 與獨立實作的一致性。
- 對無效輸入的穩定拒絕。

當存在夠獨立的參考實作時，使用差分模糊測試（differential fuzzing）。Lighter 的純量乘法 target，與 Derive 的 nonce 模型，示範了如何比較實作，而不把網路狀態放進 harness。

標準的 adapter 接線為：

| 介面                                                      | 必要接線                                                                    | 強制或用途                                                          |
| --------------------------------------------------------- | --------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| adapter `[features]`                                      | `fuzz = ["nautilus-live/fuzz"]`                                             | 在不改變一般建置的情況下，啟用共享的 fuzz 支援。                    |
| adapter `[package.metadata]`                              | `cargo-fuzz = true`                                                         | 讓 `cargo fuzz` 將 adapter manifest 視為一個 fuzz 套件。            |
| adapter `[[bin]]`                                         | 每個 target 一條項目，帶 `fuzz` feature，且 `test`、`doc` 與 `bench` 為 false。 | 註冊可發現的 binary，而不將它們加進一般的測試執行。             |
| `fuzz/fuzz_targets/`                                      | 位於 live 網路與 runtime 層之下的聚焦 target。                              | 讓任意輸入，停留在解析器、編解碼器、正規化或模型的邊界。            |
| [`scripts/fuzz-adapter.sh`](../../../scripts/fuzz-adapter.sh) | adapter target 的探索，與重複的分時片段執行。                            | 使用已註冊的 binary，並保留語料庫與產物的位置。                     |

adapter crate 不得直接依賴 `libfuzzer-sys`；[Cargo 慣例 hook](../../../.pre-commit-hooks/check_cargo_conventions.sh) 強制此共享 feature 路徑。設置、語料庫、產物與 target 命令，請使用聚焦的 [Lighter fuzz README][lighter-fuzz] 與 [Derive fuzz README][derive-fuzz]，而不是在此複製每個調用。

## 文件

建立或更新 `docs/integrations/<adapter>.md`，內容包含：

- 支援的產品、環境、資料型態、委託（order）類型與回報。
- 認證與環境變數。
- 配置範例與 factory 註冊。
- venue 限制、對帳（reconciliation）行為與已知缺口。
- testnet 或 sandbox 的差異。
- 實作所用 venue 協定文件的連結。

讓能力宣稱保持可測試，並為正當的例外命名。連結到共享的[配置](../../../docs/concepts/configuration.md)、[基準測試](../../../BENCHMARKING.md)與測試指南，而不是複製其政策。

遵循 repository 的[文件指南](../../../docs/developer_guide/docs.md)與 [Markdown 風格指南](../../../docs/developer_guide/markdown_style.md)。變更產生器的輸入，並重新產生輸出。

## 測試 spec 參考

使用這些共享規格，規劃並回報 adapter 的符合規範（conformance）：

- [資料 client 測試規格](../../../docs/developer_guide/spec_data_testing.md)。
- [執行 client 測試規格](../../../docs/developer_guide/spec_exec_testing.md)。

[binance]: ../../../crates/adapters/binance/src/lib.rs
[bybit]: ../../../crates/adapters/bybit/src/lib.rs
[derive]: ../../../crates/adapters/derive/src/lib.rs
[derive-fuzz]: ../../../crates/adapters/derive/fuzz/README.md
[kraken]: ../../../crates/adapters/kraken/src/lib.rs
[lighter]: ../../../crates/adapters/lighter/src/lib.rs
[lighter-fuzz]: ../../../crates/adapters/lighter/fuzz/README.md
[okx]: ../../../crates/adapters/okx/src/lib.rs

## 譯註

1. 實際範本可對照 `crates/adapters/interactive_brokers/` 目錄結構（`Cargo.toml`、`src/`、`tests/`、`test_data/`、`examples/` 等），與本頁「Adapter 的結構」目錄樹逐項對應；文中所引 Bybit、OKX、Binance、Kraken、Lighter、Derive 等參考 adapter 亦同。對 SJ（Shioaji）Rust adapter 而言，Phase 0-9 的順序表可作為工作分解的直接藍圖，而「共享基線」表列出的共享組件（`HttpClient`、`AuthTracker`、`SubscriptionState`、`CommandFailure`、`OrderIdentity`／`OrderContext`、`RetryManager`、`TaskGroup`／`TaskHandles`、`BookSync` 等）是必須優先重用、不得重造的基礎設施。
2. 本頁原文使用 `#####`（五級）標題的小節，位於「對帳（reconciliation）回報」（啟動大量狀態（mass status）等七節）、「手續費失敗處理」（REST 回報建構等三節）與「追蹤中與外部的執行更新」（觸發後的父委託（parent order）與子委託（child order）等兩節）之下，譯文依原文層級保留。
3. 本頁未登錄於 glossary 的詞，依以下方式處理（建議已列於翻譯報告，待裁決）：factory／wire／payload／metadata／production／mock／happy path／nonce／post-only／dry-run／epoch（僅首現括注）／out-of-tree／in-tree／origin／session／TRACE 等保留英文，理由是與 crate、API 名稱或生態慣用詞直接綁定；conformance／symbol／mass status／hot path／fuzzing／tombstone／cancel-replace／fail closed／seam／wall-clock／ownership（本頁採 glossary 詞形「所有權（ownership）」，W2a 批次二起全頁統一）等採中譯加括注；episode（恢復事件段）、push／pull（恢復家族）等本頁新詞採中譯加括注並列於 receipt 待辦。原文拼法 `in-flight`／`acknowledgement`（英式）與 glossary 條目 `inflight`／`acknowledgment` 為同一詞，括注採原文拼法。
4. EN 原文的 TC-E84 交叉引用段落（[Execution reconciliation] 起至 commission failure 句，EN 位於對帳（reconciliation）回報五方法表之後、Startup mass status 節之前）在譯文移至「共享對帳（reconciliation）變更」節尾——內容逐字保留，僅節內位置不同，特此記錄。
