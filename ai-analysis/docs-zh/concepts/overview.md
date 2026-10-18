# 總覽（Overview）

> 原文：[docs/concepts/overview.md](../../../docs/concepts/overview.md) · 最後對齊 `55c0e82053` · EN blob: `4ef802223453d700f003b837fab831990dd8f4ee`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

整個 concepts 文檔區的入口頁：NautilusTrader 是什麼（Rust 原生引擎 + Python 控制平面（control plane））、三大使用情境（backtest／sandbox／live）、以及內建資料型別、bar 聚合、值型別（value type）的規格總表。對應整個 `crates/` workspace 的鳥瞰（L0 core 的時間戳/UUID/值型別（value type） → L6 system 的 node 環境）。與 architecture（結構與設計哲學）互補；各清單的細節分散在 data/、orders/、accounting 等主題頁。

## 正文

## 簡介

NautilusTrader 是一個開源、生產級、Rust 原生的引擎，用於多資產、多 venue（交易場所）的交易系統。

系統在單一事件驅動（event-driven）架構內橫跨研究（research）、確定性模擬與 live 執行。Python 作為控制平面（control plane），承載策略邏輯、配置與編排。

這種分離既提供編譯式交易引擎的效能與安全性，又保留 Python 在系統組裝與策略開發上的彈性。任務關鍵（mission-critical）的工作負載也可以完全用 Rust 撰寫交易系統。

同一套 strategy 與執行演算法（execution algorithm）code 可以橫跨 backtest 與 live 系統運行，降低部署分歧。live 執行仍會引入 venue、傳輸、時序、持久化、外部活動與對帳（reconciliation）等模擬未必能重現的行為。見[回測與 live 差異](../../../docs/concepts/live.md#backtest-and-live-differences)。

> The same strategy and execution-algorithm code can run across backtest and live systems, reducing deployment divergence. Live execution still introduces venue, transport, timing, persistence, external-activity, and reconciliation behavior that a simulation may not reproduce. See Backtest and live differences.

NautilusTrader 不限定資產類別。任何有 REST API 或 WebSocket feed 的 venue 都能透過模組化 adapter 整合。整合範圍涵蓋中心化與去中心化加密貨幣交易所（CEX 與 DEX）、外匯（FX）、股票、期貨、選擇權與博弈交易所。

## 功能

- **快**：Rust 核心，非同步網路採用 [tokio](https://crates.io/crates/tokio)。
- **可靠**：Rust 提供型別安全與執行緒安全，可選的狀態持久化以 Redis 或 PostgreSQL 支撐。
- **可攜**：可在 Linux、macOS 與 Windows 上運行，可用 Docker 部署。
- **彈性**：模組化 adapter 整合任何 REST API 或 WebSocket feed。
- **進階委託（order）**：有效時間（time-in-force）選項包含 `IOC`、`FOK`、`GTC`、`GTD`、`DAY`、`AT_THE_OPEN`、`AT_THE_CLOSE`。領域模型另支援條件觸發、`post-only`、`reduce-only`、冰山單（iceberg）與 `OCO`、`OUO`、`OTO` 連動委託（contingency order）。各 venue 的支援程度依 adapter 而定。
- **可客製**：使用者自訂元件，或直接用 [cache](../../../docs/concepts/cache.md) 與[訊息匯流排（message bus）](../../../docs/concepts/message_bus.md)從零組裝整套系統。
- **回測**：以奈秒解析度同時運行多個 venue、金融商品（instrument）與策略，使用歷史報價、成交（fill）、bar、order book 與自訂資料。
- **Live**：研究與 live 部署使用完全相同的策略實作。
- **多 venue**：同時跨多個 venue 運行造市（market making）與跨 venue 策略。
- **AI 訓練**：高吞吐模擬支援以強化學習（RL）或演化策略（ES）訓練 AI 交易代理之類的工作負載。

## 為什麼選 NautilusTrader？

交易策略研究通常在 Python 裡用向量化方法進行，而生產交易系統則另外用編譯語言的事件驅動（event-driven）架構建造。

NautilusTrader 消除了這種分離。

Rust 原生核心為研究與 live 執行提供確定性的事件驅動（event-driven） runtime，Python 作為控制平面（control plane）。同一套架構、執行語意與時間模型橫跨兩種環境運作，讓策略從研究走向生產無需重新實作。

Rust 原生 runtime 透過 [PyO3](https://pyo3.rs) 提供 Python 繫結（binding）。安裝官方預建 Python wheel 不需要 Rust toolchain。

## 使用情境

NautilusTrader 支援三種主要使用情境：

- 在歷史資料上回測交易系統（`backtest`）。
- 以即時資料與虛擬執行模擬交易系統（`sandbox`）。
- 在真實或 paper 帳戶上部署 live 交易系統（`live`）。

NautilusTrader 為 Python 與 Rust 都提供回測與 live 節點實作。sandbox adapter 為 `sandbox` 環境供應模擬執行。

:::note

- 除非另有說明，範例皆使用這些節點實作。
- 交易策略只是端到端交易系統的一個元件，完整的系統還包含應用層與基礎設施層。

:::

## 分散式

平台可整合進更大的分散式系統：

- [外部訊息匯流排（message bus）](../../../docs/concepts/message_bus.md#encoding)支援 JSON 與 MessagePack payload，對 schema 涵蓋的市場資料另支援 Cap'n Proto 與 Simple Binary Encoding（SBE）。
- Apache Arrow 與 Parquet 透過[資料目錄（data catalog）](../../../docs/concepts/data/catalog.md)提供列式交換與持久化。

格式支援依 payload 類型而定。

## 共通核心

所有節點的[環境情境（environment context）](../../../docs/concepts/architecture.md#environment-contexts)——`backtest`、`sandbox`、`live`——共用同一個系統核心。使用者自訂的 actor、strategy 與執行演算法（execution algorithm）在這些情境間使用同一套生命週期。

## 回測

直接或透過更高階的 `BacktestNode` 與 `ParquetDataCatalog` 餵資料給 `BacktestEngine`，然後以奈秒解析度讓資料流過系統。API 與執行模型見[回測](../../../docs/concepts/backtesting/)。

## Live 交易

`LiveNode` 從多個資料與執行 client 攝取資料與事件，支援 demo、paper 與真實帳戶。Rust 原生節點（含其 PyO3 介面）在呼叫執行緒上運行 kernel 事件迴圈。非同步 I/O 與背景工作則使用共享的多執行緒 Tokio runtime。

節點生命週期與風險考量見 [Live trading](../../../docs/concepts/live.md)，狀態恢復見[執行對帳（reconciliation）](../../../docs/concepts/execution/reconciliation.md)。

## 領域模型

交易領域模型包含[值型別（value type）](../../../docs/concepts/value_types.md)如 `Price` 與 `Quantity`，加上以事件聚合決定狀態的[委託（order）](../../../docs/concepts/orders/)與[部位（position）](../../../docs/concepts/positions.md)。

## 時間戳

NautilusTrader 以 **UNIX 奈秒** 表示系統時間戳。標準 ISO 8601（RFC 3339）格式化器使用 UTC 並保留全部九位小數。毫秒格式化器為特定顯示（如 good-till-date（GTD）到期時間）保留三位小數。

時間戳字串由以下部分組成：

- 完整日期元件恆存在：`YYYY-MM-DD`。
- 日期與時間元件之間以 `T` 分隔。
- 奈秒輸出為九位小數，毫秒輸出為三位。
- UTC 時區以 `Z` 後綴標示。

範例：`2024-01-05T15:30:45.123456789Z`

完整規格見 [RFC 3339: Date and Time on the Internet](https://datatracker.ietf.org/doc/html/rfc3339)。

## UUID

`UUID4` 值型別（value type）為事件、命令、報表與其他內部訊息提供隨機的 Universally Unique Identifier（UUID）version 4 值。解析字串時使用 `uuid` crate 驗證版本與變體位元。

RFC 9562 之下合法的 UUID v4 由以下部分組成：

- 32 個十六進位數字，分 5 組顯示。
- 組間以連字號分隔：`8-4-4-4-12` 格式。
- Version 4 標記（第三組以 "4" 開頭）。
- IETF 變體標記（第四組以 "8"、"9"、"a" 或 "b" 開頭）。

範例：`2d89666b-1a1e-4a75-b193-4eb3b454c757`

完整規格見 [RFC 9562: Universally Unique Identifiers (UUIDs)](https://www.rfc-editor.org/rfc/rfc9562.html)。

## 資料型別

NautilusTrader 定義以下內建市場與參考資料型別。歷史請求與 live 訂閱的可用性取決於供應商與 adapter。欄位與行為見 [Data](../../../docs/concepts/data/index.md)。

- `OrderBookDelta`（單筆 order book 變更）
- `OrderBookDeltas`（容器型別）
- `OrderBookDepth`（可變深度快照（depth snapshot），行內容量十檔）
- `QuoteTick`
- `TradeTick`
- `Bar`
- `MarkPriceUpdate`
- `IndexPriceUpdate`
- `FundingRateUpdate`
- `OptionGreeks`
- `Instrument`
- `InstrumentStatus`
- `InstrumentClose`

應用專屬型別請使用[自訂資料](../../../docs/concepts/custom_data.md)。

以下 `PriceType` 選項為內部 bar 聚合選取粒度資料：

- `BID`
- `ASK`
- `MID`
- `LAST`

`BID`、`ASK`、`MID` 使用 `QuoteTick` 資料，`LAST` 使用 `TradeTick` 資料。複合 bar 類型則聚合較小的 bar。

## Bar 聚合

以下 `BarAggregation` 方法可用：

- `MILLISECOND`
- `SECOND`
- `MINUTE`
- `HOUR`
- `DAY`
- `WEEK`
- `MONTH`
- `YEAR`
- `TICK`
- `VOLUME`
- `VALUE`（又稱 dollar bars）
- `RENKO`（以價格為基礎的磚）
- `TICK_IMBALANCE`
- `TICK_RUNS`
- `VOLUME_IMBALANCE`
- `VOLUME_RUNS`
- `VALUE_IMBALANCE`
- `VALUE_RUNS`

以上聚合皆已為內部聚合實作。資訊驅動的聚合需要 `TradeTick` 資料。

`BarSpecification` 結合價格類型、聚合方法與正的步長。固定子單位的時間 bar 有整除性限制，驗證規則見 [Bar types](../../../docs/concepts/data/index.md#bar-types)。所需輸入資料可用時，內部聚合可在 live 交易期間運行。

## 帳戶類型

[會計引擎](../../../docs/concepts/accounting.md#account-types)在 live 與回測環境支援以下配置：

- `Cash` 單一貨幣（基準貨幣（base currency））
- `Cash` 多貨幣
- `Margin` 單一貨幣（基準貨幣（base currency））
- `Margin` 多貨幣
- `Betting` 單一貨幣
- `Wallet` 多貨幣（區塊鏈錢包；執行客戶端開發中）

## 委託（order）類型

[委託（order）模型](../../../docs/concepts/orders/)支援以下類型，以 venue adapter 支援為前提：

- `MARKET`
- `LIMIT`
- `STOP_MARKET`
- `STOP_LIMIT`
- `MARKET_TO_LIMIT`
- `MARKET_IF_TOUCHED`
- `LIMIT_IF_TOUCHED`
- `TRAILING_STOP_MARKET`
- `TRAILING_STOP_LIMIT`

## 值型別（Value types）

以下定點值型別（value type）以 128 位元或 64 位元原始整數支撐，取決於編譯時使用的[精度模式（precision mode）](../../../docs/getting_started/installation.md#precision-mode)。

- `Price`
- `Quantity`
- `Money`

官方 Python wheel 在所有支援平台使用高精度模式（precision mode）。純 Rust 建置預設標準精度，除非啟用 `high-precision` feature。

### 高精度模式（128 位元）

`high-precision` feature flag **啟用**時，值使用以下規格：

| 型別       | 原始儲存   | 最大精度 | 最小值               | 最大值              |
| :--------- | :--------- | :------- | :------------------- | :------------------ |
| `Price`    | `i128`     | 16       | -17,014,118,346,046  | 17,014,118,346,046  |
| `Money`    | `i128`     | 16       | -17,014,118,346,046  | 17,014,118,346,046  |
| `Quantity` | `u128`     | 16       | 0                    | 34,028,236,692,093  |

### 標準精度模式（64 位元）

`high-precision` feature flag **停用**時，值使用以下規格：

| 型別       | 原始儲存   | 最大精度 | 最小值          | 最大值           |
| :--------- | :--------- | :------- | :-------------- | :--------------- |
| `Price`    | `i64`      | 9        | -9,223,372,036  | 9,223,372,036    |
| `Money`    | `i64`      | 9        | -9,223,372,036  | 9,223,372,036    |
| `Quantity` | `u64`      | 9        | 0               | 18,446,744,073   |

## 譯註

- 本輪 EN 把「無需改 code、research-to-live 一致性」的舊命述改寫為「同一套 strategy 與執行演算法（execution algorithm）code 可橫跨 backtest 與 live」＋live 六個差異面但書（venue／傳輸／時序／持久化／外部活動／對帳（reconciliation））——宣稱從「完全等價」降為「同 code 可跑」。對 mosaic 的意義：indicator 四端等價約束的背景仍在（見 mosaic `ai-analysis/_projects/v2/v2-system-architecture.md` §4.2），但研究端（Polars batch）與引擎端（streaming）的「完全等價」不再是本頁背書的主張——引用本頁支撐等價宣稱時，應以 live 頁[差異節](../../../docs/concepts/live.md#backtest-and-live-differences)的六面清單界定邊界。
- 值型別（value type）精度：官方 wheel 恆為 128 位元高精度——回測數值對照（golden fixture）時的容差（tolerance）與序列化位數須以此為準。
- 本頁 bar 聚合清單即 NT 內建聚合的權威清單；mosaic feed 決策（自建 tick→bar 聚合 vs 使用 NT 內建）應先對照此清單與 `crates/data` 的實作（`BarAggregation` 的 `TICK_IMBALANCE`／`VALUE` 等資訊驅動聚合 NT 已內建——afml ch2 的 bars 家族在引擎層有直接對應）。
