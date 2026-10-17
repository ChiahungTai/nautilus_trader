# 即時交易（Live Trading）

> 原文：[docs/concepts/live.md](../../../docs/concepts/live.md) · 最後對齊 `6eb86259e5`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 live 環境的使用者視角總覽：`LiveNode::run()` 的啟動生命週期（快取還原 → client 連線 → 啟動對帳（reconciliation）→ trader 啟動）、Rust runner 指標與佇列壓力（queue pressure）監控、socket 傳輸狀態（socket transport state）事件、端點重連命令，以及錯誤時關閉。貫穿全頁的風險命題：傳輸失敗可能讓命令結果維持未知，而 socket 狀態只是營運證據、不是執行結果——證據要靠串流更新、查詢或對帳（reconciliation）補齊。mosaic 消費點：v2 node 的 live 部署與監控配置（`queue_monitor` 門檻、`shutdown_on_error`）。互補頁：reconciliation（狀態恢復深掘）、execution（命令結果）、adapters（venue 連線）。

## 正文

NautilusTrader 將回測過的 strategy 部署到 live 市場，無需修改任何程式碼。相同的 actor、strategy 與執行演算法（execution algorithm），可同時對回測引擎與即時交易（live trading）節點運行。

:::warning
**即時交易（live trading）涉及真實的財務風險。部署到 production 之前，請先了解系統配置、節點操作、執行對帳（reconciliation），以及回測（backtesting）與即時交易（live trading）之間的差異。**
:::

## Live 節點生命週期

Rust `LiveNode::run()` 會在啟動 trader 元件之前，先備妥快取與 venue 狀態，接著掌管事件迴圈與協調式關閉。

```mermaid
flowchart TD
    Build[Configure and build LiveNode] --> Cache[Restore cached state when configured]
    Cache --> Data[Connect data clients and cache instruments]
    Data --> Exec[Connect execution clients]
    Exec --> Recon{Startup reconciliation enabled?}
    Recon -->|Yes| Align[Fetch venue reports and align state]
    Recon -->|No| Trader[Start trader components]
    Align --> Trader
    Trader --> Run[Run event loop and periodic checks]
    Run -->|Stop or shutdown request| Stop[Stop trader and process residual events]
    Stop --> Final[Disconnect clients and finalize]
```

> Live node lifecycle: instruments and execution state are prepared before strategies start trading.

Live 節點生命週期：在 strategy 開始交易之前，先備妥金融商品（instrument）與執行狀態。

只有在掛上後備儲存（backing store）資料庫且啟用快取載入時，才會執行快取還原。連線、對帳（reconciliation）或 trader 啟動一旦失敗，會中止啟動程序並走協調式清理路徑。

## 配置

config 結構如何處理預設值、`T` 與 `Option<T>` 的語義差異，以及 builder 模式（builder pattern），見 [Configuration](../../../docs/concepts/configuration.md) 概念指南。

節點與執行引擎（execution engine）設定、strategy 配置、快取後備儲存（backing store）與多 venue 接線，見[設定即時交易（live trading）節點](../../../docs/how_to/configure_live_trading.md)操作指南（how-to guide）。

## 執行對帳（reconciliation）

提交、修改與取消命令的結果如何判定，見[命令結果](../../../docs/concepts/execution/index.md#command-outcomes)。

啟動時，對帳（reconciliation）會在 trader 元件啟動之前，將快取中的委託（order）與部位（position）狀態，和 venue 回報對齊。之後可在節點運行期間，以持續檢查監控在途（in-flight）委託（order）、未成交（fill）委託（open order）、部位（position）與 own order book。

當 adapter 宣告有界限的歷史回報時，啟動對帳（reconciliation）只有在回報集合與保留狀態能證明一次連貫的部位（position）轉移時，才會套用其成交（fill）經濟數字。

> Incomplete or ambiguous history can still recover exact order state without changing positions or
> portfolio economics.

不完整或語義模糊的歷史，仍可在不改變部位（position）或投資組合（portfolio）經濟數字的前提下，恢復精確的委託（order）狀態。

配置、恢復程序、runtime 檢查、情境與不變量（invariant），見[執行對帳（reconciliation）](../../../docs/concepts/execution/reconciliation.md)。

## Rust live runner 指標

Rust `LiveNode` 透過 `LiveNodeHandle::metrics_snapshot()` 公開基礎的 runner 指標。在呼叫 `run()` 之前先從節點取得 handle，之後從另一個 task 輪詢快照，並從差值導出速率或使用率。

```rust
use std::time::Duration;

use nautilus_common::enums::Environment;
use nautilus_live::node::{LiveNode, RunnerMetricsDelta};

let mut node = LiveNode::builder(trader_id, Environment::Live)?
    // Add clients, actors, and strategies here.
    .build()?;

let metrics_handle = node.handle();

tokio::spawn(async move {
    let mut prev = metrics_handle.metrics_snapshot();
    let mut interval = tokio::time::interval(Duration::from_secs(1));

    loop {
        interval.tick().await;

        let next = metrics_handle.metrics_snapshot();
        let delta = RunnerMetricsDelta::from_snapshots(prev, next);
        if delta.elapsed_ns == 0 {
            prev = next;
            continue;
        }

        let elapsed_s = delta.elapsed_ns as f64 / 1_000_000_000.0;
        let data_event_rate = delta.data_events as f64 / elapsed_s;
        let data_event_staleness_ns = if next.data_events.last_dispatch_at_ns == 0 {
            0
        } else {
            next.elapsed_ns
                .saturating_sub(next.data_events.last_dispatch_at_ns)
        };

        log::info!(
            "Runner metrics: data_event_rate={data_event_rate:.0} \
             data_event_staleness_ns={data_event_staleness_ns} \
             dispatch_utilization={:.6} loop_utilization={:.6} \
             mean_dispatch_ns={} data_queue_depth={}",
            delta.dispatch_utilization(),
            delta.loop_utilization(),
            delta.mean_dispatch_ns(),
            next.data_events.queue_depth,
        );

        prev = next;
    }
});

node.run().await?;
```

快照涵蓋啟動之後 `LiveNode::run` 的 channel 分發，包括關閉寬限期間的殘餘分發。`dispatch_busy_ns` 涵蓋五個分發分支；`maintenance_busy_ns` 與 `external_msgbus_busy_ns` 涵蓋分發以外的迴圈工作。快照不包括啟動緩衝、啟動沖刷，或迴圈結束後的最終排空。佇列深度是節點運行期間維護 tick 上的點取樣，在關閉寬限期間可能過時。

> Snapshots are lock-free and may not be a consistent cross-field view; derive rates from successive
> snapshots with saturating deltas.

快照是無鎖的，跨欄位未必構成一致視圖；請以飽和差值從連續快照導出速率。計數器會在 `LiveNode::run` 進入穩態時重置。

## 佇列壓力（queue pressure）監控

設定 `LiveNodeConfig.queue_monitor` 時，`LiveNode` 會將 runner 佇列取樣轉換為型別化的狀態轉移。此監控預設停用；欄位未設定期間，不發布任何佇列狀態事件。

### 配置門檻

以下範例設定套用到每個受監控 runner channel 的門檻：

```rust tab="Rust"
use nautilus_live::config::{LiveNodeConfig, QueueMonitorConfig};

let config = LiveNodeConfig {
    queue_monitor: Some(
        QueueMonitorConfig::builder()
            .queue_depth_trigger(1_000)
            .queue_depth_clear(500)
            .mean_dispatch_ns_trigger(250_000)
            .mean_dispatch_ns_clear(150_000)
            .build(),
    ),
    ..Default::default()
};
```

```python tab="Python"
from nautilus_trader.live import LiveNodeConfig
from nautilus_trader.live import QueueMonitorConfig

config = LiveNodeConfig(
    queue_monitor=QueueMonitorConfig(
        queue_depth_trigger=1_000,
        queue_depth_clear=500,
        mean_dispatch_ns_trigger=250_000,
        mean_dispatch_ns_clear=150_000,
    ),
)
```

這四個值套用到每個受監控的 runner channel：

- `time_events`
- `exec_events`
- `exec_commands`
- `data_events`
- `data_commands`

每個清除門檻必須低於對應的觸發門檻。配置驗證會拒絕相等或倒置的門檻。

### 狀態轉移

live runner 在每 100 ms 的維護 tick 上評估此監控，時點在取樣當前佇列深度之後。佇列深度是時間點數值；平均分發時間使用自前一個指標快照以來累計的訊息數與分發忙碌時間。

| 條件        | 量測                           | `Triggered`                                    | `Cleared`                                    |
| ----------- | ------------------------------ | ---------------------------------------------- | -------------------------------------------- |
| `Backlogged` | 時間點佇列深度。               | `queue_depth >= queue_depth_trigger`           | `queue_depth <= queue_depth_clear`           |
| `Slow`       | 取樣期間內該 channel 的平均分發時間。 | `mean_dispatch_ns >= mean_dispatch_ns_trigger` | `mean_dispatch_ns <= mean_dispatch_ns_clear` |

每個 channel 獨立追蹤 `Backlogged` 與 `Slow`。數值落在清除與觸發門檻之間時保留先前狀態，因此不會再發布事件。若兩個條件在同一個 tick 交叉，節點會發布兩個事件，且各條件獨立清除。取樣期間內沒有任何分發時不評估 `Slow`；該條件保持先前狀態，直到某個期間出現分發。

### 型別化交付

每次轉移都會在 `events.system.QueueStateChanged` 上發布一個新的 `QueueStateChanged` 值。該事件標識所配置的 trader、runner channel、條件與轉移狀態，並記錄交叉當時的佇列深度與平均分發時間、新的事件 ID 與事件時間戳。

actor 以 `subscribe_queue_state(...)` 訂閱，並透過 `on_queue_state(...)` 接收事件。Python API 從 `nautilus_trader.common` 公開 `SystemChannel`、`QueueCondition`、`QueueState` 與 `QueueStateChanged`。發布保持在行程內的型別化訊息匯流排（message bus）上；該事件沒有可供外部訊息匯流排（message bus）串流的 wire 表示。actor 範例見[佇列壓力（queue pressure）狀態](../../../docs/concepts/actors.md#queue-pressure-state)。

## Socket 傳輸狀態（socket transport state）

### 發布與路由

對於選擇加入 socket 狀態回報的 adapter，actor 可以觀察其傳輸可用性。Binance Futures 與 Polymarket 提供參考實作。`LiveNode` 在 `events.system.SocketStateChanged` 上發布 `SocketStateChanged`，內容包含 trader ID、client ID、可選的 venue、穩定的端點標籤、狀態、新的事件 ID 與事件時間戳；兩個時間戳在處理該傳輸的中立狀態通知時，取自 kernel 時鐘。adapter 透過 runner 的系統事件 channel 送出通知，與市場資料分開。此內部 channel 不屬於佇列壓力（queue pressure）監控。

### 狀態語義

`Connected` 表示 TCP 或 WebSocket 傳輸可用，不代表認證、訂閱重放或 adapter 恢復已完成。`Disconnected` 表示一條活躍傳輸已流失。連線失敗與重試嘗試不發布事件，刻意關閉也不發布斷線事件。傳輸流失已回報之後，重連耗盡同樣不再追加事件。

> Socket state is operational evidence, not an execution-command outcome.

socket 傳輸狀態（socket transport state）是營運證據，不是執行命令的結果。斷線本身不會拒絕、取消或結案一筆在途（in-flight）命令；在[命令結果政策](../../../docs/concepts/execution/index.md#command-outcomes)之下，串流更新、查詢或對帳（reconciliation）才提供該證據。

### 端點標籤

端點標籤識別一條邏輯上的 adapter 傳輸，而不暴露其 URL。Binance Futures 資料 client 使用 `binance-futures-market-streams` 與 `binance-futures-public-streams`。Polymarket 對主要的共用 CLOB 市場連線使用 `polymarket-market-streams`，對額外的 pool 分片使用如 `polymarket-market-streams-1` 的編號標籤；RTDS 資料使用 `polymarket-rtds-streams`，執行事件使用 `polymarket-user-streams`。每條 Polymarket WebSocket 在同一標籤下，都有自己的狀態 sink 與重連 handle。

### Adapter 與 actor 整合

adapter 整合會建構 `SocketStateSink`，並透過 `connect_with_state_sink` 或 `connect_stream_with_state_sink` 傳入。發布需要 `LiveNode` runner；獨立的 `AsyncRunner` 不會發布這些事件。

actor 以 `subscribe_socket_state(...)` 訂閱，並透過 `on_socket_state(...)` 接收事件。Python API 從 `nautilus_trader.common` 公開 `SocketState` 與 `SocketStateChanged`。交付保持在行程內的型別化訊息匯流排（message bus）上；外部訊息匯流排（message bus）串流與 wire 格式不會暴露這些事件。

### 端點重連命令

actor 或 strategy 可以使用來自狀態事件的端點標籤，呼叫 `reconnect_socket(client_id, endpoint)`。runner 會將此型別化命令經由 kernel，路由到擁有該已註冊端點的引擎。引擎只叫用該傳輸的重連 handle，不會呼叫其所屬 `DataClient` 或 `ExecutionClient` 的斷線與連線生命週期。

> The API is fire‑and‑observe. A successful return means the command passed local validation and was
> queued. It does not acknowledge kernel acceptance or completed recovery.

此 API 屬 fire-and-observe（送出後觀察）。成功回傳只代表命令通過本地驗證並已入列，不構成 kernel 已接受或恢復已完成的確認（acknowledgment）。被接受的請求會在所選端點進入重連模式時，對其發出帶 `SocketState.DISCONNECTED` 的 `SocketStateChanged`；之後的 `SocketState.CONNECTED` 事件回報傳輸已恢復。正常的 WebSocket controller 保留其認證、訂閱重放與 adapter 恢復行為。

kernel 會記錄未知的 client、不支援的 client、未知或語義不明的端點、重複請求、正在斷線的傳輸與已關閉的傳輸。這些拒絕不發布 socket 狀態變更，也不影響其他端點。端點標籤只使用識別字元，絕不包含原始 URL。

## 錯誤時關閉

設定 `LiveNodeConfig.shutdown_on_error=True`，讓 Rust 錯誤日誌得以請求 live 節點關閉。Rust logger 會記錄 kernel 啟動之後發出的第一個 `log::error!`（包括來自其他執行緒的錯誤日誌）；live 事件迴圈下一次檢查關閉時，kernel 便發布 `ShutdownSystem` 命令。

關閉請求走正常的 live 節點停止路徑：節點停止 trader、等待停止後延遲、切斷 client 連線並停止各引擎，但不會中止行程。

```python
from nautilus_trader.config import LiveNodeConfig

config = LiveNodeConfig(shutdown_on_error=True)
```

被元件過濾器或日誌旁路模式抑制的錯誤日誌，仍會請求關閉。新的 kernel run 開始時，觸發器會被清除並重新武裝，因此行程可以在不重新初始化日誌系統的情況下重啟節點。逐引擎的 `graceful_shutdown_on_error` 選項已移除；請改在節點／kernel 層級配置 shutdown-on-error。Shutdown-on-error 觀察的是 Rust `log` 記錄，而非 Python 的 `logging.error(...)` 呼叫。

## 相關指南

- [執行對帳（reconciliation）](../../../docs/concepts/execution/reconciliation.md)：狀態恢復與 runtime 一致性檢查。
- [設定即時交易（live trading）節點](../../../docs/how_to/configure_live_trading.md)：節點與引擎配置。
- [以 Rust 執行即時交易（live trading）](../../../docs/how_to/run_rust_live_trading.md)：Rust 節點設定與 venue 連線。
- [Adapter](../../../docs/concepts/adapters.md)：venue 連線。
- [執行（Execution）](../../../docs/concepts/execution/index.md)：命令結果與委託（order）執行。
- [訊息匯流排（message bus）](../../../docs/concepts/message_bus.md)：行程內的型別化發布（typed publish）與訂閱行為。
- [回測（backtesting）](../../../docs/concepts/backtesting/)：部署前測試 strategy。

## 譯註

- 「Configure thresholds」節的「四個值」指四個門檻參數（`queue_depth_trigger`／`queue_depth_clear`／`mean_dispatch_ns_trigger`／`mean_dispatch_ns_clear`），套用到其後清單列出的**五個** channel——原文以冒號清單列出 channel，勿誤讀為四個值對應四個 channel。
- `shutdown_on_error` 觀察的是 Rust `log` 記錄；Python 端的 `logging.error(...)` 不會觸發關閉——混合語言部署時的常見誤區（原文末段明言）。
- 金句 blockquote 的英文為原文語句照錄；「fire-and-observe（送出後觀察）」中的括注為譯者補充語義，非 glossary 詞條。
- 本頁程式範例均為 v2 頂層 import（Python 側 `nautilus_trader.live`／`nautilus_trader.config`；Rust 側 `nautilus_live`／`nautilus_common`），經 rg 查證無 `nautilus_trader.(model|common).` 深 import 的 v1 殘留。
