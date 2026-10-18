# 即時交易（Live Trading）

> 原文：[docs/concepts/live.md](../../../docs/concepts/live.md) · 最後對齊 `55c0e82053` · EN blob: `0297421d11b0d3044d5536837d1e8bb1560a7cc2`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 live 環境的使用者視角總覽：回測與 live 的六個差異面（venue／傳輸／時序／持久化／外部活動／對帳（reconciliation））、執行客戶端路由（`RoutingConfig` 的 venue 與預設路由）、`LiveNode::run()` 的啟動生命週期（快取還原 → client 連線 → 啟動對帳（reconciliation）→ trader 啟動）與關閉時的提交恢復界限、託管事件迴圈（`run_async()`）的存取與限制、Rust runner 指標、派發優先順序與過載行為、佇列壓力（queue pressure）監控、socket 傳輸狀態（socket transport state）事件、死對端（dead peer）偵測、端點重連命令，以及錯誤時關閉。貫穿全頁的風險命題：傳輸失敗可能讓命令結果維持未知，而 socket 狀態只是營運證據、不是執行結果——證據要靠串流更新、查詢或對帳（reconciliation）補齊。mosaic 消費點：v2 node 的 live 部署與監控配置（`queue_monitor` 門檻、`shutdown_on_error`）。互補頁：reconciliation（狀態恢復深掘）、policies（命令結果與遞送邊界）、execution（命令結果）、adapters（venue 連線）。

## 正文

相同的 strategy 與執行演算法（execution algorithm）程式碼可以同時在回測與 live 環境運行。live 執行還會引入模擬未必能重現的 venue、傳輸、時序、持久化、外部活動與對帳（reconciliation）行為。

:::warning
**即時交易（live trading）涉及真實的財務風險。**部署到 production 之前，請先了解系統配置、節點操作、執行對帳（reconciliation），以及回測（backtesting）與即時交易（live trading）之間的差異。
:::

## 回測與 live 差異

回測以歷史資料推進一個受控時鐘，並在模擬 venue 上執行委託（order）。live 節點與回測共用 strategy 與執行演算法（execution algorithm）程式碼，但必須與行程邊界之外的系統協調。

- **Venue**：venue 規則與 adapter 能力決定可用的委託（order）型別、指示與事件。見 [Adapter](../../../docs/concepts/adapters.md)。
- **傳輸**：網路失敗可能讓委託（order）命令的結果維持未知。見[命令結果](../../../docs/concepts/execution/policies.md#command-outcomes)。
- **時序**：獨立輸入可能交錯，且 runner 不定義單一全域 FIFO 順序。見[派發優先順序](#派發優先順序與過載行為)。
- **持久化**：內建快取後端獨立於 venue 傳輸處理寫入，而事件儲存（event store）擷取不以持久（durable）提交作為派發閘門（gate）。見[傳輸前持久化](../../../docs/concepts/execution/policies.md#persistence-before-transport)。
- **外部活動**：venue 回報可能包含節點之外建立的委託（order）。見[外部委託（external order）的建立](../../../docs/concepts/execution/reconciliation.md#external-order-creation)。
- **對帳（reconciliation）**：啟動與 runtime 檢查會將保留的本地狀態與 venue 回報對齊。見[執行對帳（reconciliation）](../../../docs/concepts/execution/reconciliation.md)。

## 執行客戶端路由

live 節點可以為同一個 venue 註冊多個各自具名的執行客戶端。命令的 `client_id` 會直接選出已註冊的 client。當命令的 `client_id` 與帳戶路由都無法解析出 client 時，才由 venue 路由與預設路由選擇。

:::warning[帳戶隔離]
為同一個 venue 註冊多個 client，並不為同 venue 各帳戶之間的部位（position）與委託（order）管理提供端到端的帳戶隔離。交易前風控檢查使用將執行各命令之 client 的帳戶。見[帳戶選擇](../../../docs/concepts/execution/index.md#account-selection)。
:::

### 委託（order）路由

透過各 client 的 `RoutingConfig` 配置 venue 與預設路由：

- `venues` 將列出的 venue 指派給該 client。這些明確路由的優先順序高於自動 venue 路由與預設 client。
- `default=True` 在沒有適用的 venue 路由時，選出後備 client。

某個 venue 僅註冊一個 client 時，該 client 自動路由該 venue，除非另一個 client 明確路由它。同一 venue 的多個 client 需要一條明確的 venue 路由或一個預設 client——即使 strategy 為每個命令提供 `client_id` 也一樣。重複的 client ID、衝突的 venue 路由與多個預設，都會在節點建構期間失敗。

### 金融商品（instrument）更新

金融商品（instrument）更新會送達每個自身 venue 相符的 client，加上（若有）路由至該 venue 的 client。每個相符的 client 都會收到該更新一次。收到金融商品（instrument）更新，不代表該 client 被選為委託（order）命令的收件者。

### 直接的 Rust 呼叫端

`ExecutionEngine::register_client` 只註冊 client、不指派路由。之後呼叫 `register_venue_routing` 或 `set_default_client` 來配置 venue 或後備路由；或者改用 `register_default_client`，一步註冊 client 並將其設為預設。

## Live 節點生命週期

Rust `LiveNode::run()` 會在啟動 trader 元件之前，先備妥快取與 venue 狀態，接著掌管事件迴圈與協調式關閉（coordinated shutdown）。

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

### 關閉時的提交恢復

Rust 的 `LiveNode::stop`、`run` 與 `run_with_mode`，以及 Python 的 `run_async()`，共用同一條提交恢復界限：

1. 在 `delay_post_stop` 期間，節點持續處理 venue 證據與原生的受管出場（managed exit）計時器，但不啟動新的對帳（reconciliation）查詢。
2. 該窗口結束時，任何仍保留且沒有原生結果或 venue 確認的提交，都會使關閉回傳錯誤；錯誤中列出未解決的客戶端委託 ID（client order ID）。
3. 即使恢復未完成，client 仍會斷線、kernel 仍會停止。

在此界限之後排空的證據，無法改變已記錄的關閉結果。

上述行為適用於 `RetainUnresolved`，以及要求提交保留的 client——包括恢復預算尚未耗盡的提交。Polymarket 自動要求保留，因此其呼叫端即使在未選擇加入政策的情況下，也可能收到此錯誤。對不要求保留的 client，預設的 `ResolveLocally` 政策維持不變。

提交的確認（acknowledgement）會終結提交恢復。它不證明一筆已接受委託（order）的取消或更新已完成，也不證明部位（position）已空倉（flat）。受管出場（managed exit）保有既有的嘗試預算，且此結果不會把清理（teardown）延長到 `delay_post_stop` 之後，也不實作跨重啟的恢復。身分與查詢預算規則見[提交恢復](../../../docs/concepts/execution/reconciliation.md#submission-recovery)。

## 託管事件迴圈

在 Python 中使用 `run_async()`，在你已經擁有的事件迴圈上運行節點。例如 ASGI 伺服器可以在節點旁一併服務一個儀表板。當節點應該擁有呼叫執行緒與訊號處理時，則使用 `run()`。

這份生命週期草圖將節點配置與請求服務留給應用程式：

```python
import asyncio

from nautilus_trader.live import LiveNode
from nautilus_trader.live import LiveNodeHandle


async def wait_until_running(
    handle: LiveNodeHandle,
    task: asyncio.Task[None],
) -> None:
    while not handle.is_running:
        if task.done():
            await task
            raise RuntimeError("LiveNode stopped during startup")
        await asyncio.sleep(0.01)


async def serve_with_node(node: LiveNode) -> None:
    cache, portfolio, handle = node.cache, node.portfolio, node.handle()
    run_task: asyncio.Task[None] | None = None
    service_task: asyncio.Task[None] | None = None
    try:
        run_task = asyncio.create_task(node.run_async())
        await wait_until_running(handle, run_task)

        service_task = asyncio.create_task(serve_requests(cache, portfolio, handle))
        done, _ = await asyncio.wait(
            (run_task, service_task),
            return_when=asyncio.FIRST_COMPLETED,
        )
        if run_task in done:
            await run_task
            raise RuntimeError("LiveNode stopped while the service was running")
        await service_task
    finally:
        if service_task is not None and not service_task.done():
            service_task.cancel()
            await asyncio.gather(service_task, return_exceptions=True)
        try:
            if run_task is not None:
                handle.stop()
                await run_task
        finally:
            node.dispose()
```

兩個入口都運行同一套生命週期，因此託管節點會與自持節點執行相同的啟動順序、維護、對帳（reconciliation）與關閉。模式只決定誰擁有訊號處理：託管節點不安裝任何處理器（handler），把 `SIGINT` 與 `SIGTERM` 留給宿主（host）。

### 存取與關閉

`run_async()` 回傳一個 coroutine，並在運行期間把節點出借給它：

- 在**啟動之前**擷取 `cache`、`portfolio` 與 `handle()`。節點運行期間三者持續可用；反之，透過節點本身讀取狀態會拋出例外，直到運行把它歸還為止。
- `handle()` 全程可用，因為宿主（host）正是靠它停止節點。`is_running` 也全程有答案，因為它讀的是同一個 handle。
- 在**運行 task 結束之後**才呼叫 `dispose()`，以釋放節點的資源。運行期間呼叫它會直接返回、不做任何事；它不會延後釋放。

`LiveNodeHandle` 可從任何執行緒安全呼叫，包括訊號處理器（handler）。`stop()` 請求優雅關閉（graceful shutdown）後立即返回，因此等待中的 task 要等關閉完成才會結束。取消該 task 會請求同樣的關閉、等待它完成，然後重新拋出取消——這讓 `asyncio.timeout` 與 task 群組的行為符合呼叫端的預期。

共用的[關閉時提交恢復契約](#關閉時的提交恢復)也適用於託管節點。若等待中的 Python task 被取消，取消仍會在清理（teardown）之後傳播，且任何關閉錯誤都保留為取消例外的原因（cause）。

### 宿主整合與限制

相容性以預設的 asyncio 迴圈與 uvloop 測試。由 Uvicorn 管理的 ASGI lifespan 可套用相同的所有權（ownership）模式，而無須把訊號處理轉移給節點。

在 ASGI lifespan 回報啟動完成之前，先等待 handle 回報 `Running`，同時檢查運行 task 是否已失敗。啟動之後持續監看該 task，並將意外結束視為服務失效。

節點運行期間會週期性讓出給宿主（host）迴圈，因此一陣叢發（burst）的事件不會餓死宿主（host）自己的回呼（callback）。啟動與關閉則在不讓出的情況下排空所屬佇列；因此，大量的金融商品（instrument）載入或關閉積壓，可能讓迴圈被占住整段排空的時間。

:::warning[每個行程一個 LiveNode]
每個行程同時只運行一個 `LiveNode`。runner 會把它的 channel 傳送端與訊息匯流排（message bus）繫結（binding）進執行緒區域（thread-local）儲存，其他 runtime 狀態則是行程級的。`run_async()` 也會拒絕在同一事件迴圈上託管的第二個節點。額外的節點請在各自獨立的行程中運行。

當第一個節點存在或正在建構時，在同一執行緒上建構另一個 `LiveNode` 會引發錯誤。在 Python 中，`node.build(...)` 是一個靜態建構子，會嘗試建立另一個節點。

單靠呼叫 `dispose()` 並不會釋放這個建構 guard。在建構替代節點之前，請先捨棄現有節點，或在 Python 中釋放對它的所有參考：

- 只有單一 Python 參考時，先 `del node`：`node = LiveNode.build(...)` 會在舊節點仍存在時嘗試建構。
- 例外與未完成的 coroutine 也可能留住節點；這些參考也要釋放。
- 若是無法觸及的參考循環留住了它，請在重建前執行 `gc.collect()`。

當 ASGI 應用程式的 lifespan 負責建構節點時，該應用程式請以單一 worker 運行。不要在即時交易（live trading）使用熱重載，因為它會重啟 worker 與其節點。HTTP 請求處理的擴充，請交給不建構交易節點的行程。
:::

配置了快取資料庫後備的節點，會在宿主（host）迴圈上被拒絕。這類後備以阻斷呼叫執行緒的方式等待各自的 worker task——這會讓宿主（host）迴圈整個停擺，而不只是變慢。僅原生的節點可以對資料庫後備使用 `run()`。自訂 Python client 在兩種啟動模式下都會驅動 asyncio，因此兩者都不支援快取資料庫後備。

## 配置

config 結構如何處理預設值、`T` 與 `Option<T>` 的語義差異，以及 builder 模式（builder pattern），見 [Configuration](../../../docs/concepts/configuration.md) 概念指南。

節點與執行引擎（execution engine）設定、strategy 配置、快取後備儲存（backing store）與多 venue 接線，見[設定即時交易（live trading）節點](../../../docs/how_to/configure_live_trading.md)操作指南（how-to guide）。

## 執行對帳（reconciliation）

提交、修改與取消命令的結果如何判定，見[命令結果](../../../docs/concepts/execution/policies.md#command-outcomes)。

啟動時，對帳（reconciliation）會在 trader 元件啟動之前，將快取中的委託（order）與部位（position）狀態，和 venue 回報對齊。之後可在節點運行期間，以持續檢查監控在途（in-flight）委託（order）、未成交委託（open order）、部位（position）與 own order book。

adapter 可以宣告有界限的歷史回報。啟動對帳（reconciliation）只有在回報集合與保留狀態能證明一次連貫的部位（position）轉移時，才會套用其成交（fill）經濟數字。不完整或語義模糊的歷史，仍可在不改變部位（position）或投資組合（portfolio）經濟數字的前提下，恢復精確的委託（order）狀態。

配置、恢復程序、runtime 檢查、情境與不變量（invariant），見[執行對帳（reconciliation）](../../../docs/concepts/execution/reconciliation.md)。執行期針對過時快照的防護，以及其與真正修正、明確成交（fill）作廢（void）事件的區分，見[快照新鮮度與成交修正（fill correction）](../../../docs/concepts/execution/reconciliation.md#snapshot-freshness-and-fill-corrections)。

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

### 快照範圍與判讀

快照涵蓋啟動之後 `LiveNode::run` 的 channel 派發，包括關閉寬限期間的殘餘派發。它**不**包括啟動緩衝、啟動沖刷，或迴圈結束後的最終排空。

- `dispatch_busy_ns` 涵蓋五個派發分支；`maintenance_busy_ns` 與 `external_msgbus_busy_ns` 涵蓋派發以外的迴圈工作。
- 佇列深度是節點運行期間維護 tick 上的點取樣，在關閉寬限期間可能過時。
- 快照是無鎖的，跨欄位未必構成一致視圖；請以**飽和差值**從連續快照導出速率。
- 計數器會在 `LiveNode::run` 進入穩態時重置。

## 派發優先順序與過載行為

live runner 的七個內部訊息 channel 各自獨立且無界。多個訊息 channel 同時就緒時，runner 依下列順序輪詢：

1. 時間與系統工作。
2. 執行事件。
3. 執行命令。
4. 外部訊息匯流排（message bus）入口（ingress）。
5. 資料事件。
6. 資料命令。

在執行與資料兩對 channel 中，事件先於命令。

此輪詢順序避免市場資料積壓優先於已就緒的執行流量，但它不定義跨 channel、adapter 或 venue 的**單一全域 FIFO 順序**。

每個被選中的分支都會執行到完成，runner 才會再次輪詢，因此慢的處理器（handler）會拖慢每個 channel。runner 會週期性讓出給宿主（host）事件迴圈，但讓出不會改變 channel 優先順序，也不會縮短慢處理器（handler）的時間。

:::warning[無界佇列]
runner channel 不對生產端施加背壓、不整併訊息、不捨棄市場資料，也不強制最大佇列深度。因此，持續高於派發容量的輸入會推高佇列深度、延遲與記憶體用量。門檻被跨越時，runner 不會自動節流（throttling）feed、暫停交易或關閉。
:::

使用 runner 指標與佇列狀態事件來偵測這種壓力。門檻是營運訊號，不是服務時間保證。壓力持續時，應用程式必須自行決定如何告警、降低輸入、停止新的曝險（exposure）或停止節點。

## 佇列壓力（queue pressure）監控

設定 `LiveNodeConfig.queue_monitor` 時，`LiveNode` 會將 runner 佇列取樣轉換為型別化的狀態轉移。此監控**預設停用**；欄位未設定期間，不發布任何佇列狀態事件。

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

每個清除門檻必須**低於其對應的觸發門檻**。配置驗證會拒絕相等或倒置的門檻。

### 狀態轉移

live runner 在每 100 ms 的維護 tick 上評估此監控，時點在取樣當前佇列深度之後。佇列深度是時間點數值；平均派發時間使用自前一個指標快照以來累計的訊息數與派發忙碌時間。

| 條件        | 量測                           | `Triggered`                                    | `Cleared`                                    |
| ----------- | ------------------------------ | ---------------------------------------------- | -------------------------------------------- |
| `Backlogged` | 時間點佇列深度。               | `queue_depth >= queue_depth_trigger`           | `queue_depth <= queue_depth_clear`           |
| `Slow`       | 取樣期間內該 channel 的平均派發時間。 | `mean_dispatch_ns >= mean_dispatch_ns_trigger` | `mean_dispatch_ns <= mean_dispatch_ns_clear` |

每個 channel 獨立追蹤 `Backlogged` 與 `Slow`：

- 數值落在清除與觸發門檻之間時保留先前狀態，因此不會再發布事件。
- 若兩個條件在同一個 tick 交叉，節點會發布兩個事件，且各條件獨立清除。
- 取樣期間內沒有任何派發時不評估 `Slow`；該條件保持先前狀態，直到某個期間出現派發。

### 型別化遞送

每次轉移都會在 `events.system.QueueStateChanged.<channel>` 上發布一個新的 `QueueStateChanged` 值，其中 `<channel>` 是 Rust 變體名——例如 Python `SystemChannel.DATA_EVENTS` 對應 `DataEvents`。該事件標識所配置的 trader、runner channel、條件與轉移狀態，並記錄交叉當時的佇列深度與平均派發時間、新的事件 ID 與事件時間戳。

actor 以 `subscribe_queue_state(...)` 訂閱，並透過 `on_queue_state(...)` 接收事件。Python API 從 `nautilus_trader.common` 公開 `SystemChannel`、`QueueCondition`、`QueueState` 與 `QueueStateChanged`。發布保持在行程內的型別化訊息匯流排（message bus）上；該事件沒有可供外部訊息匯流排（message bus）串流的 wire 表示。actor 範例見[佇列壓力（queue pressure）狀態](../../../docs/concepts/actors.md#queue-pressure-state)。

## Socket 傳輸狀態（socket transport state）

### 發布與路由

對於選擇加入 socket 狀態回報的 adapter，actor 可以觀察其傳輸可用性。`LiveNode` 在 `events.system.SocketStateChanged.<client_id>.<endpoint>` 上發布 `SocketStateChanged`，內容包含 trader ID、client ID、可選的 venue、穩定的端點標籤、狀態、新的事件 ID 與事件時間戳。端點標籤識別一條邏輯上的 adapter 傳輸，而不暴露其 URL。

`LiveNode` 在處理該**傳輸中立（transport-neutral）**的狀態通知時，取兩個時間戳自 kernel 時鐘。adapter 透過 runner 的系統事件 channel 送出通知，與市場資料分開。此內部 channel 不屬於佇列壓力（queue pressure）監控。

client ID 與端點元件會對 ASCII 字母、數字、`-` 與 `_` 以外的位元組做百分號編碼（percent-encode）。因此，標籤中的點號與萬用字元無法改變主題（topic）比對。使用 `subscribe_socket_state` 的過濾器來選擇 client、端點或兩者，不必自行拼湊主題（topic）名稱。

### 狀態語義

| 傳輸事件或條件        | 發布                                                  |
| --------------------- | ----------------------------------------------------- |
| TCP 或 WebSocket 變為可用。 | `Connected`。                                    |
| 活躍傳輸流失。        | `Disconnected`。                                       |
| 連線或重試嘗試失敗。  | 不發布事件。                                           |
| 刻意關閉。            | 不發布斷線事件。                                       |
| 重連嘗試耗盡。        | 已回報傳輸流失後，不再追加事件。                       |

`Connected` 回報的是**傳輸可用性**，不代表認證、訂閱重放或 adapter 恢復已完成。

:::warning
socket 傳輸狀態（socket transport state）是營運證據，不是執行命令的結果。斷線本身不會拒絕、取消或結案一筆在途（in-flight）命令；在[命令結果政策](../../../docs/concepts/execution/policies.md#command-outcomes)之下，串流更新、查詢或對帳（reconciliation）才提供該證據。
:::

### 死對端（dead peer）偵測

一條連線可能在未關閉的情況下停止遞送。NAT 或負載平衡器丟棄它時，既不送 `FIN` 也不送 `RST`。於是，寫入會持續成功進入傳送緩衝，而沒有任何機制讓這個失效浮上檯面。

#### 心跳逾時

處理器（handler）模式的 WebSocket 與原始 TCP client 會在心跳逾時時重連。在已配置心跳的前提下，預設逾時為**三個心跳間隔**；明確設定 `heartbeat_timeout_secs` 可覆寫該窗口。WebSocket client 在任何入站幀上重置它；原始 TCP client 則在位元組抵達時重置。

client 預期對端回答心跳，因此沒有心跳的傳輸不會有預設窗口。明確設定的逾時仍可在無心跳的情況下啟用偵測。

對 WebSocket client 而言，該窗口計入所有幀，因此 keepalive 回應會刷新它，而安靜的市場不會誤觸。

#### Feed 閒置逾時

adapter 可以另行設定閒置逾時，用來偵測傳輸仍健康、feed 卻停止流動的情況。只有文字與二進位幀會刷新此逾時。這第二個窗口適合以已知節律推送資料的 venue。venue 若以文字 payload 回應 keepalive，該回應會與真實資料一樣刷新閒置逾時。因此，這個窗口只有在低於心跳間隔時才有意義。

### Adapter 與 actor 整合

adapter 整合會建構 `SocketStateSink`，並透過網路 client 的 `state_sink` builder 選項設定它。發布需要 `LiveNode` runner；獨立的 `AsyncRunner` 不會發布這些事件。

actor 以 `subscribe_socket_state(...)` 訂閱，並透過 `on_socket_state(...)` 接收事件。Python API 從 `nautilus_trader.common` 公開 `SocketState` 與 `SocketStateChanged`。遞送保持在行程內的型別化訊息匯流排（message bus）上；外部訊息匯流排（message bus）串流與 wire 格式不會暴露這些事件。

### 端點重連命令

actor 或 strategy 可以使用來自狀態事件的端點標籤，呼叫 `reconnect_socket(client_id, endpoint)`。runner 會將此型別化命令經由 kernel，路由到擁有該已註冊端點的引擎。引擎只叫用該傳輸的重連 handle，不會呼叫其所屬 `DataClient` 或 `ExecutionClient` 的斷線與連線生命週期。

:::note
此 API 屬 **fire-and-observe（送出後觀察）**。成功回傳只代表命令通過本地驗證並已入列，不構成 kernel 已接受或恢復已完成的確認（acknowledgment）。
:::

被接受的請求會對所選端點發出 `SocketStateChanged`：

1. 傳輸進入重連模式時的 `SocketState.DISCONNECTED`。
2. 傳輸恢復之後的 `SocketState.CONNECTED`。

傳輸正常的重連 controller 保留其認證、訂閱重放與 adapter 恢復行為。

kernel 會記錄未知的 client、不支援的 client、未知或語義不明的端點、重複請求、正在斷線的傳輸與已關閉的傳輸。這些拒絕不發布 socket 狀態變更，也不影響其他端點。端點標籤只使用識別字元，絕不包含原始 URL。

## 錯誤時關閉

設定 `LiveNodeConfig.shutdown_on_error=True`，讓 Rust 錯誤日誌得以請求 live 節點關閉。Rust logger 會記錄 kernel 啟動之後發出的第一個 `log::error!`（包括來自其他執行緒的錯誤日誌）；live 事件迴圈下一次檢查關閉時，kernel 便發布 `ShutdownSystem` 命令。

關閉請求走正常的 live 節點停止路徑：節點停止 trader、等待停止後延遲、切斷 client 連線並停止各引擎，但不會中止行程。

```python
from nautilus_trader.config import LiveNodeConfig

config = LiveNodeConfig(shutdown_on_error=True)
```

觸發器依下列規則運作：

- 被元件過濾器或日誌旁路模式抑制的錯誤日誌，仍會請求關閉。
- 新的 kernel run 開始時會清除並重新武裝觸發器，因此行程可以在不重新初始化日誌系統的情況下重啟節點。
- Shutdown-on-error 觀察的是 **Rust `log` 記錄**，而非 Python 的 `logging.error(...)` 呼叫。

:::note
逐引擎的 `graceful_shutdown_on_error` 選項已移除；請改在節點／kernel 層級配置 shutdown-on-error。
:::

## 相關指南

- [執行對帳（reconciliation）](../../../docs/concepts/execution/reconciliation.md)：狀態恢復與 runtime 一致性檢查。
- [執行政策（execution policy）](../../../docs/concepts/execution/policies.md)：命令遞送、持久化與恢復邊界。
- [Python](../../../docs/concepts/python.md)：Python 的所有權（ownership）、runtime 與公開 API 邊界。
- [設定即時交易（live trading）節點](../../../docs/how_to/configure_live_trading.md)：節點與引擎配置。
- [以 Rust 執行即時交易（live trading）](../../../docs/how_to/run_rust_live_trading.md)：Rust 節點設定與 venue 連線。
- [Adapter](../../../docs/concepts/adapters.md)：venue 連線。
- [執行（Execution）](../../../docs/concepts/execution/)：命令結果與委託（order）執行。
- [訊息匯流排（message bus）](../../../docs/concepts/message_bus.md)：行程內的型別化發布（typed publish）與訂閱行為。
- [回測（backtesting）](../../../docs/concepts/backtesting/)：部署前測試 strategy。

## 譯註

- 「Configure thresholds」節的「四個值」指四個門檻參數（`queue_depth_trigger`／`queue_depth_clear`／`mean_dispatch_ns_trigger`／`mean_dispatch_ns_clear`），套用到其後清單列出的**五個** channel——原文以冒號清單列出 channel，勿誤讀為四個值對應四個 channel。
- `shutdown_on_error` 觀察的是 Rust `log` 記錄；Python 端的 `logging.error(...)` 不會觸發關閉——混合語言部署時的常見誤區（原文以粗體明言）。
- 「fire-and-observe（送出後觀察）」中的括注為譯者補充語義，非 glossary 詞條；hosted 譯「託管」與 reconciliation 頁「託管執行（hosted runs）」同源，host 另譯「宿主（host）」。
- 本頁 dispatch 統一譯「派發」（glossary C 表）、delivery 譯「遞送」，與 execution 家族（policies／reconciliation）頁一致；本波重對齊已將舊譯「分發／交付」收斂。
- 本頁程式範例均為 v2 頂層 import（Python 側 `nautilus_trader.live`／`nautilus_trader.config`；Rust 側 `nautilus_live`／`nautilus_common`），經 rg 查證無 `nautilus_trader.(model|common).` 深 import 的 v1 殘留。
