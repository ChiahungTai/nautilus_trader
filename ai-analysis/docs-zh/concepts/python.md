# Python

> 原文：[docs/concepts/python.md](../../../docs/concepts/python.md) · 最後對齊 `55c0e82053` · EN blob: `b80dfebf74ca15c1dccc624cbda90a31e2f4361e`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader「Python 面向」的概念頁：Runtime 模型（Python 應用、PyO3 繫結（binding）、Rust 核心三層職責）、使用者元件（`DataActor`／`Strategy`／`ExecutionAlgorithm`／`Controller` 四類基底類別與回呼（callback）的同步執行紀律）、非同步執行（`run()` 與 `run_async()` 的訊號擁有者與完成語義、託管事件迴圈的四步操作）、公開 API 合約（產生 stub 為唯一依據、`.pyi` 非獨立定義、Side 列舉相容性別名）、所有權（ownership）與生命週期邊界（引擎內部化、`dispose()` 時點、單節點限制），以及支援邊界（官方 Rust adapter、自訂 live adapter、獨立 Rust/PyO3 套件），最後給出 Python 與 Rust 的選路建議。與兩類文檔分工：[developer_guide/python.md](../../../docs/developer_guide/python.md) 是貢獻者向的 Python 開發慣例（程式碼風格、docstring、測試命名）——那是開發指南、回答「怎麼寫」；本頁是概念頁，回答「Python 程式碼在哪裡執行、誰擁有狀態、什麼是受支援的公開合約」。[rust.md](../../../docs/concepts/rust.md) 是對蹠的純 Rust 路徑；託管事件迴圈的完整生命週期、取消與公平性細節在 [live.md](../../../docs/concepts/live.md)，本頁僅摘四步。

## 正文

NautilusTrader 透過 PyO3 在 Rust 核心之上提供一層 Python 控制介面（control surface）。本指南說明系統的各部分分別由哪個 runtime 擁有、Python 程式碼在哪裡執行，並指認構成受支援公開合約的 Python 介面。

純 Rust 應用程式見 [Rust](../../../docs/concepts/rust.md)。安裝方式與支援的 Python 版本見 [Installation](../../../docs/getting_started/installation.md)。

## Runtime 模型

Python 套件由 `nautilus_trader` 之下的 Python 門面（facade）與編譯出的 `nautilus_trader._libnautilus` 擴充模組組成。預建 wheel 內含該擴充模組，執行時不需要 Rust 工具鏈。

| 層                   | 職責                                                                     |
| -------------------- | ------------------------------------------------------------------------ |
| Python 應用程式      | 配置、組合、使用者元件、分析，以及與 Python 服務的整合。                   |
| PyO3 繫結（binding） | 型別轉換、參數驗證、例外，以及對 Rust 狀態所有權（ownership）安全的包裝器（wrapper）。 |
| Rust 核心            | 領域型別、引擎、節點、快取、Portfolio、訊息匯流排（message bus）、adapter 與持久化。 |

`Cache` 與 `Portfolio` 這類 Python 物件是 Rust 所擁有狀態之上的包裝器（wrapper）。節點與引擎將內部 runtime 物件保持私有，只暴露有界的檢查與控制方法。這在保持狀態單一來源的同時，讓 Python 程式碼能配置系統並檢視其結果。

## 使用者元件

Python 使用者元件繼承公開的 PyO3 基底類別，並覆寫其文檔記載的回呼（callback）：

| 元件                 | 用途                                                               |
| -------------------- | ------------------------------------------------------------------ |
| `DataActor`          | 訂閱資料、處理事件，以及執行非交易的工作流程。                       |
| `Strategy`           | 實作交易決策並提交委託（order）。                                    |
| `ExecutionAlgorithm` | 透過執行引擎（execution engine）拆分或排程經路由的委託（order）。     |
| `Controller`         | 透過 `ImportableControllerConfig` 建立並管理 actor 與 strategy。     |

應用程式程式碼建構配置、註冊官方 adapter factory，並把元件加入 `BacktestNode`、`BacktestEngine` 或 `LiveNode`。路由、引擎狀態、委託（order）管理、會計與 venue client 仍由 Rust 負責。

回呼（callback）在事件處理執行緒上**同步**執行，且必須迅速返回。阻斷式 I/O、模型推論或冗長計算會延誤市場資料處理與委託（order）執行；請把這類工作交給 executor 或另一個行程。live-trading 規則見 [Configure a live trading node](../../../docs/how_to/configure_live_trading.md)。

## 非同步執行

Rust adapter 的網路運行在 Tokio 上。Python 非同步函式庫運行在 asyncio 事件迴圈上。PyO3 不會把 Python coroutine 轉成 Tokio task。

`LiveNode` 支援兩種執行模式：

| 方法          | 執行情境                 | 訊號擁有者              | 完成                                 |
| ------------- | ------------------------ | ----------------------- | ------------------------------------ |
| `run()`       | 呼叫執行緒（阻斷式）     | `LiveNode`              | 協調式關閉（coordinated shutdown）完成後返回。                |
| `run_async()` | Python 宿主（host）迴圈  | 宿主（host）應用程式    | 走完同一條協調式關閉（coordinated shutdown）路徑後 resolve。 |

`run_async()` 讓 asyncio 或 ASGI 應用程式在自己既有的迴圈上託管節點。它驅動與 `run()` 相同的 Rust 生命週期，並把 `SIGINT` 與 `SIGTERM` 的處理留給宿主（host）。

相容性以預設 asyncio 迴圈、uvloop，以及由 Uvicorn 管理的 ASGI lifespan 測試。Python wheel 不會安裝 uvloop 或 Uvicorn；應用程式自備選定的迴圈與伺服器。lifespan 會建構節點的 ASGI 應用程式，必須以單一 worker 運行且不使用熱重載。

對託管執行（hosted run）而言：

1. 在啟動 `run_async()` 之前，先擷取 `node.cache`、`node.portfolio` 與 `node.handle()`。coroutine 在結束前擁有節點，而被擷取的物件持續可用。
1. 先等 handle 回報 `Running`，再回報啟動完成。在整個生命週期監看運行 task；task 若意外結束，將服務判定為失效。
1. 透過 `LiveNodeHandle.stop()` 停止，然後 await 運行 task 以完成關閉。取消會在傳播之前，先請求同樣的優雅關閉（graceful shutdown）。
1. task 結束後呼叫 `node.dispose()`，釋放節點的資源。

生命週期、取消、公平性與快取後備合約，見[託管事件迴圈](../../../docs/concepts/live.md#hosted-event-loops)。

## 公開 API 合約

`python/nautilus_trader/` 之下產生的型別 stub，定義了受支援的 Rust 繫結（binding）Python 介面（surface）。它們記錄來自 Rust 繫結（binding）原始碼的公開 class、方法、property、參數與回傳型別。[Python API reference](../../../docs/api_reference/index.md) 呈現同樣的公開模組及其文件。

Rust 繫結（binding）class 上未出現在產生 stub 的 runtime 屬性，不屬於受支援的合約。文檔記載的 Python client、provider 與可 import 配置 class 同樣構成公開介面。PyO3 會在 Rust 程式碼執行前驗證繫結（binding）的參數，並將可失敗操作映射為 Python 例外。程式碼應處理文檔記載的例外型別，而不是依賴內部的 Rust 錯誤表示。

產生的 stub 是由原始碼衍生的產物（artifact）。繫結（binding）變更時，會更新 Rust 原始碼並重新產生 stub；repo 中簽入的 `.pyi` 檔案不是獨立的 API 定義。

:::warning[Side 列舉相容性別名]
`OrderSide.NO_ORDER_SIDE` 與 `PositionSide.NO_POSITION_SIDE` 仍以 `None` 的相容性別名形式提供。它們不是列舉成員，未來版本可能移除。可選的 side 值請使用 `None`。
:::

## 所有權（ownership）與生命週期

Rust 的所有權（ownership）在節點邊界上保持可見：

- `BacktestNode` 把引擎留在內部。以 `dispose_on_completion=False` 在一次運行後保留引擎，再透過節點的快取、portfolio、統計與報表方法檢視它。
- `LiveNode.run_async()` 把節點出借給它的 coroutine。運行期間透過節點存取狀態會拋出例外，而 `is_running` 與 `handle()` 持續可用。運行期間呼叫 `dispose()` 是 no-op，不是延後執行的請求；請在運行結束後再次呼叫。運行前擷取的物件在此之前持續可用。
- 同一行程中並行的多個 `LiveNode` 或 `BacktestNode` 實例不受支援，因為其 runtime 狀態並未隔離。請先 dispose 一個節點再啟動下一個，或以各自獨立的行程進行平行執行。在同一執行緒建構替代的 `LiveNode` 之前，也要釋放對前一個節點的所有參考。只有單一參考時，請在下一次建構前 `del node`——直接重新賦值會在釋放舊節點之前，就先建構替代節點。

這些邊界防止 Python 參考暴露可變的引擎內部，或為同一份 runtime 狀態建立多個擁有者。

## 支援邊界

官方 adapter 以 Rust 實作，並透過 `nautilus_trader.adapters` 之下的 Python 配置、factory、client 與資料型別暴露。各家的整合指南定義受支援的 venue 能力。

自訂 live adapter 繼承 Python 的 client 基底類別，並透過 `LiveNodeBuilder` 或 `LiveNode.build` 註冊。其非同步工作運行在節點所繫結（binding）的 Python 事件迴圈上。這類 adapter 取得唯讀的快取視圖，並透過佇列輸出發出型別化資料、事件與報告。

獨立的 Rust/PyO3 套件可以在同一套 Python 協定上，使用已安裝 wheel 提供的模型物件。支援的 hook、factory/config 合約、生命週期規則與 v1 遷移限制，見 [Python adapter interface](../../../docs/developer_guide/python_adapters.md)。

## 選擇 Python 或 Rust

當應用程式組合、快速的 strategy 開發、分析工具或與 Python 生態系的整合是重點時，使用 Python。當應用程式必須在沒有 Python runtime 的環境運行，或需要原生 trait 與直接的 crate 級控制時，使用 Rust。

兩條路徑使用同一套 Rust 領域模型與引擎。[Rust 能力矩陣](../../../docs/concepts/rust.md#capability-matrix)列出各路徑分別暴露哪些元件與官方 adapter。

## 相關指南

- [Architecture](../../../docs/concepts/architecture.md)－核心元件、執行緒與依賴流向。
- [Rust](../../../docs/concepts/rust.md)－原生 Rust API 與 runtime 用法。
- [Live trading](../../../docs/concepts/live.md)－`LiveNode` 生命週期與託管事件迴圈。
- [Backtesting](../../../docs/concepts/backtesting/)－回測引擎、節點、資料與 venue。
- [Adapters](../../../docs/concepts/adapters.md)－官方 adapter 配置與路由。
- [Migration from v1](../../../MIGRATION_V2.md)－Python API 變更與遷移邊界。

## 譯註

1. 頁域區分：本頁是 concepts 層的 Python 生態概念頁（runtime 歸屬、使用者元件、公開合約、支援邊界）；[developer_guide/python.md](../../../docs/developer_guide/python.md) 是貢獻者向的 Python 開發慣例（PEP-8、docstring、測試命名、live 回呼（callback）路由）。兩頁在「回呼（callback）同步執行」與該指南的 runtime 不變量（invariant）「Tokio worker 執行緒不執行 Python 程式碼」是同一邊界的兩面。
2. 詞語處理現況：coordinated shutdown 譯「協調式關閉（coordinated shutdown）」（沿 live.md 先例）；control surface 譯「控制介面（control surface）」首現括注，surface 族 B 詞其後逐次括注——兩詞已登錄 glossary B 表（逐次括注）；hosted run（單數）沿 B 詞「託管執行（hosted runs）」家族；hot reload 譯「熱重載」（沿 live.md 先例）；read-only cache view 譯「唯讀快取視圖」（沿 adapters.md 導讀先例）；queued output 譯「佇列輸出」（queue 家族，corpus 新詞）；base class 為 C 詞「基底類別」不括注；coroutine、task、executor、stub、factory、client、wheel、hook、no-op 依 glossary A 類或機械規則保留英文。
3. 本頁無 v1 殘留（rg `nautilus_trader\.(model|common)\.` 無命中）；文中 `nautilus_trader._libnautilus` 為 v2 正式的頂層擴充模組路徑，非深 import。
