# 訊息匯流排（Message Bus）

> 原文：[docs/concepts/message_bus.md](../../../docs/concepts/message_bus.md) · 最後對齊 `77ca77bd8d`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁深掘 common crate 的 `MessageBus`：訊息匯流排（message bus）以主題（topic）階層定址，承載資料、事件與命令三類訊息，並以訊息完整性規則（訊息建立後欄位不可變）支撐重放、除錯與稽核。頁中段是三種訊息風格的選擇指南——Rust `MessageBus` 原生發布/訂閱（publish/subscribe）、自訂資料、訊號——Python 端只暴露後兩者（不暴露 `self.msgbus`）。後半是外部出口（egress）與入口（ingress）：把序列化訊息寫入 Redis 串流、從外部串流收回後在內部重新發布，以及 `MessageBusConfig` 的完整配置面（encoding、串流鍵、型別過濾、自動修剪（autotrim））。實作位於 `nautilus-common` crate 的 msgbus 模組（Redis 後備儲存（backing）在 `nautilus-infrastructure`）。與 [architecture](../../../docs/concepts/architecture.md) 的「訊息傳遞」與資料流追蹤（「先存快取再發布」的完整序列）、[actors](../../../docs/concepts/actors.md)、[custom_data](../../../docs/concepts/custom_data.md) 互補。

## 正文

`MessageBus` 使系統元件能透過訊息傳遞進行通訊。此設計形成鬆耦合架構——元件互動不需要直接相依。

訊息傳遞模式（messaging pattern）包括：

- 點對點（Point-to-Point）
- 發布/訂閱（Publish/Subscribe）
- 請求/回應（Request/Response）

透過 `MessageBus` 交換的訊息分為三類：

- 資料
- 事件
- 命令

## 主題（topic）階層

Nautilus 將市場資料主題（topic）放在 `data` 根之下。live 資料發布使用直接的 `data.<kind>...` 主題（topic），例如 `data.book.deltas.XCME.ESZ24`。

當被請求、重放或工作流產生的資料以主題（topic）可定址的形式流經訊息匯流排（message bus）時，`DataEngine` 會將其發布在 `data.pipeline.<kind>...` 之下。長請求、分組請求與聚合鏈可以在父請求完成之前拆分、轉換資料再匯回。這些訊息仍是資料訊息，但並不宣稱與一般即時發布相同的 live 順序與時序語義。例如 pipeline 路徑上的 book delta 使用
`data.pipeline.book.deltas.XCME.ESZ24`。

相關聯的請求回應透過以關聯 ID（correlation ID）為鍵的回應處理器（handler）交付。`data.response` 主題（topic）是回應發布的捕捉通道，不是 pipeline 資料路徑。

## 訊息完整性

訊息一經建立，其欄位就不得被變更。這包括如 `params` map 的容器欄位。元件可以讀取訊息並從中衍生本地狀態，但不得改寫原始訊息。

不可變的訊息讓每個消費者看到相同的輸入、保留發布時刻為真的事實，並消除一類共享狀態競爭。重放、除錯與稽核都依賴訊息在派發後保持穩定。

> Immutable messages keep every consumer seeing the same input, preserve what was true at emission
> time, and remove a class of shared-state races. Replay, debugging, and audit all depend on
> messages remaining stable after dispatch.

由此衍生三條所有權（ownership）規則：

- 呼叫端提供的請求選項留在訊息上。
- 回傳給呼叫端的回應詮釋資料（metadata）留在回應上。
- 元件工作流狀態（有界的日期範圍、分組狀態、重放游標、計數器、處理旗標）保存在以訊息或請求 ID 為鍵、由元件擁有的 context 中。

當元件需要衍生訊息時，它會以所需值建立新的訊息，而不是改寫原始訊息。

## 資料與訊號發布

雖然 `MessageBus` 是較低階的元件、使用者通常間接與之互動，`DataActor` 與 `Strategy` 在其上提供了型別化方法：

```python
def publish_data(self, data_type: DataType, data: CustomData) -> None:
def publish_signal(self, name: str, value, ts_event: int = 0) -> None:
```

這些方法發布自訂資料與訊號，而不把原始訊息匯流排（message bus）暴露給 Python。

## 直接存取

Python 的 `DataActor` 與 `Strategy` API 不暴露 `self.msgbus`。Python 元件支援的訊息傳遞請使用自訂資料或訊號。Rust 元件則可直接使用型別化的訊息匯流排（message bus）門面（facade）。

## 訊息風格

NautilusTrader 是一個事件驅動（event-driven）框架，元件透過發送與接收訊息通訊。理解不同的訊息風格有助於建構交易系統。

本指南說明 NautilusTrader 中三種主要的訊息傳遞模式（messaging pattern）：

| **訊息風格**                           | **用途**              | **適用於**                          |
| :------------------------------------- | :-------------------- | :---------------------------------- |
| **自訂資料發布/訂閱（publish/subscribe）** | 結構化交易資料交換    | 交易指標、indicator、需要持久化的資料 |
| **訊號發布/訂閱（publish/subscribe）**    | 輕量通知              | 簡單警報、旗標與狀態更新            |
| **Rust MessageBus 發布/訂閱（publish/subscribe）** | 低階、型別化主題（topic）通訊 | 原生 runtime 元件        |

每種做法各有用途。用本指南決定該使用哪種模式。

### Rust MessageBus 的主題（topic）發布/訂閱（publish/subscribe）

#### 概念

`MessageBus` 是 NautilusTrader 所有訊息的中樞。Rust 元件可以向具名主題（topic）發布型別化訊息，並將處理器（handler）訂閱到這些主題（topic）。這個低階介面不屬於 Python actor 或 strategy 的公開面。

> This low‑level interface is not part of the Python actor or strategy surface.

#### 效益與使用場景

直接存取訊息匯流排（message bus）適用於需要下列特性的原生元件：

- 系統內的**跨元件通訊**。
- 定義型別化主題（topic）與 payload 的**彈性**。
- 發布者與訂閱者不需要彼此認識的**解耦**。
- 訊息可被多個訂閱者接收的**全域觸及**。
- 處理不符合 data actor 模型的事件。
- 需要完整訊息控制力的進階情境。

#### 注意事項

- 你必須手動追蹤主題（topic）名稱（打錯字可能導致訊息遺漏）。
- 你必須手動定義處理器（handler）。

### 自訂資料發布/訂閱（publish/subscribe）

#### 概念

自訂資料在 data actor 與 strategy 之間交換結構化的值。一個 `CustomData` 值攜帶 `DataType`、payload、事件時間戳與初始化時間戳，用於路由與事件排序。

#### 效益與使用場景

下列情況適合自訂資料（Data）發布/訂閱（publish/subscribe）做法：

- **交換結構化交易資料**：如市場資料、indicator、自訂指標或選擇權 greeks。
- **正確的事件排序**：內建時間戳（`ts_event`、`ts_init`）對回測準確性至關重要。
- **資料持久化與序列化**：透過註冊的自訂資料類別，與 NautilusTrader 的資料目錄（data catalog）系統整合。
- 系統元件之間的**標準化交易資料交換**。

#### 注意事項

- payload 必須暴露 `ts_event` 與 `ts_init`。
- 持久化需要註冊一個可序列化的自訂資料類別。

#### 快速總覽程式碼

```python
from dataclasses import dataclass

from nautilus_trader.model import CustomData
from nautilus_trader.model import DataType


@dataclass
class GreeksData:
    delta: float
    gamma: float
    ts_event: int
    ts_init: int


data_type = DataType("GreeksData")
data = CustomData(
    data_type,
    GreeksData(
        delta=0.75,
        gamma=0.1,
        ts_event=1_630_000_000_000_000_000,
        ts_init=1_630_000_000_000_000_000,
    ),
)
self.publish_data(data_type, data)

self.subscribe_data(data_type)


def on_data(self, data: CustomData) -> None:
    if data.data_type == data_type:
        greeks = data.data
        self.log.info(f"Delta: {greeks.delta}, Gamma: {greeks.gamma}")
```

註冊與持久化細節見[自訂資料](../../../docs/concepts/custom_data.md)。

### 訊號發布/訂閱（publish/subscribe）

#### 概念

**訊號（signal）** 是在 actor 框架內發布與訂閱簡單通知的輕量方式。這是最簡單的訊息做法，不需要定義自訂類別。

#### 效益與使用場景

下列情況適合訊號（Signal）做法：

- **簡單、輕量的通知/警報**：如 "RiskThresholdExceeded" 或 "TrendUp"。
- **快速、即興的訊息傳遞**：無需定義自訂類別。
- **廣播警報或旗標**：以簡單的原始值形式。
- **容易的 API 整合**：方法直接了當（`publish_signal`、`subscribe_signal`）。
- **多訂閱者通訊**：發布時所有訂閱者都會收到訊號。
- **最少的設定負擔**：不需要類別定義。

#### 注意事項

- 每個訊號攜帶單一值。該值在發布時轉為字串，因此處理器（handler）收到的 `signal.value` 恆為 `str`；複雜資料結構不會被保留。
- 在 `on_signal` 處理器（handler）中用 `signal.name` 區分不同訊號。

#### 快速總覽程式碼

```python
# Define signal constants for better organization (optional but recommended)
import types

from nautilus_trader.common import LogColor
from nautilus_trader.core.datetime import unix_nanos_to_dt

signals = types.SimpleNamespace()
signals.NEW_HIGHEST_PRICE = "NewHighestPriceReached"
signals.NEW_LOWEST_PRICE = "NewLowestPriceReached"

# Subscribe from a DataActor or Strategy
self.subscribe_signal(signals.NEW_HIGHEST_PRICE)
self.subscribe_signal(signals.NEW_LOWEST_PRICE)

# Publish from a DataActor or Strategy
self.publish_signal(
    name=signals.NEW_HIGHEST_PRICE,
    value=signals.NEW_HIGHEST_PRICE,  # value can be the same as name for simplicity
    ts_event=bar.ts_event,  # timestamp from triggering event
)


# Handler (fixed callback name)
def on_signal(self, signal):
    match signal.name:
        case signals.NEW_HIGHEST_PRICE:
            self.log.info(
                f"New highest price was reached. | "
                f"Signal value: {signal.value} | "
                f"Signal time: {unix_nanos_to_dt(signal.ts_event)}",
                color=LogColor.GREEN,
            )
        case signals.NEW_LOWEST_PRICE:
            self.log.info(
                f"New lowest price was reached. | "
                f"Signal value: {signal.value} | "
                f"Signal time: {unix_nanos_to_dt(signal.ts_event)}",
                color=LogColor.RED,
            )
```

### 總結與決策指南

#### 決策指南：該選哪種風格？

| **使用場景**                     | **建議做法**                            | **所需設定**                    |
| :------------------------------- | :-------------------------------------- | :------------------------------ |
| 原生系統級通訊                   | Rust `MessageBus` 發布/訂閱（publish/subscribe） | 型別化主題（topic）與處理器（handler） |
| 結構化 Python 元件資料           | `DataActor` 自訂資料方法                | `DataType`、`CustomData` 與 `on_data()` |
| 簡單的 Python 警報與通知         | `DataActor` 訊號方法                    | 訊號名稱與 `on_signal()`        |

## 外部出口（egress）與入口（ingress）

`MessageBus` 可以將序列化訊息寫入外部串流。本節說明外部匯流排的外部出口（egress）與入口（ingress）兩側。Rust 原生 live 節點使用注入的 `MessageBusExternalEgress` 與 `MessageBusExternalIngress` 表面，因此核心節點不依賴 Redis、broker、共享記憶體實作或 socket 協定。

:::info
Redis 是可序列化訊息的內建外部後備儲存（backing）。最低支援的 Redis 版本為 6.2——自動修剪（autotrim）所用到的 `MINID` 串流修剪需要它。
:::

配置外部出口（egress）後，外送的發布訊息會先派發給行程內訂閱者，再序列化為既有的 `BusMessage` wire record：

- `topic`：內部 publish 呼叫使用的確切訊息匯流排（message bus）主題（topic），例如 `data.quotes.BINANCE.BTCUSDT` 或 `events.order.S-001`。
- `type`：正規的 payload 型別名稱，例如 `QuoteTick` 或 `OrderEventAny`。
- `encoding`：依訊息匯流排（message bus）編碼政策選定的 payload 編碼。
- `payload`：以選定編碼產生的序列化位元組。

直接寫入 Redis 串流的外部生產者必須包含 `topic`、`type` 與 `payload`。`topic` 必須是合法的發布主題（topic），不能包含 `*` 或 `?`。`encoding` 欄位可省略，省略時預設為 JSON。接收端節點會略過沒有 `type` 的條目，因為它無法選擇 payload 解碼器。

外部出口（egress）以 `publish(BusMessage)` 的形式接收該紀錄。此對外呼叫不得阻擋節點的 bus 執行緒。有界的出口（egress）實作在佇列滿時直接丟棄，而不是對交易迴圈施加背壓。關閉訊息匯流排（message bus）會連帶關閉配置的出口（egress）。

> Bounded egress implementations drop on a full queue instead of applying back-pressure to the
> trading loop.

入站的外部串流透過獨立的 Rust `MessageBusExternalIngress` trait 暴露。入口（ingress）產生同樣的 `BusMessage { topic, payload_type, encoding, payload }` 結構。`republish_external_message` 會解碼受支援的入站訊息並在內部重新發布，而不會把訊息再轉送出去。入站 payload 型別必須先在接收端的訊息匯流排（message bus）上註冊為可串流；未註冊的型別會被略過、不解碼。

對自訂資料，出口（egress）寫入、入口（ingress）預期的是 Redis `payload` 欄位中的信封（envelope），而不是裸的自訂物件。正規的 JSON 信封（envelope）如下：

```json
{
  "type": "MyData",
  "data_type": {
    "type_name": "MyData",
    "metadata": {
      "source": "external"
    },
    "identifier": "optional-storage-key"
  },
  "payload": {
    "value": 42,
    "ts_event": 0,
    "ts_init": 0
  }
}
```

信封（envelope）必填 `type` 與 `payload`；`data_type` 在入口（ingress）端可選，省略時預設為訊息型別、不含詮釋資料（metadata）或 identifier。在正規的發布形式中，`data_type.type_name` 使用同一個自訂型別名稱、`metadata` 是可為空的物件、`identifier` 僅在被指派時出現。信封（envelope）的 `type` 必須與 Redis 串流的 `type` 一致。信封（envelope）的 `payload` 是傳給已註冊類別之 `from_json(...)` 方法的裸物件。MessagePack 使用同樣的 map 欄位、編碼為 MessagePack 位元組。

對 Python 自訂資料，在啟動節點之前註冊類別：

```python
from nautilus_trader.model import register_custom_data_class

register_custom_data_class(MyData)
```

external-client 訂閱會把 payload 型別註冊為可串流，而 `register_custom_data_class(...)` 安裝行程級的 JSON 解碼器。兩個註冊都需要。類別要求見[自訂資料](../../../docs/concepts/custom_data.md#registration-architecture)。

對 Redis，訊息經由多重生產者單一消費者（MPSC）通道傳送給獨立的 Rust task，該 task 再將訊息寫入 Redis 串流。

把 I/O 卸載到獨立 task，讓發布執行緒保持不阻塞。

使用 MessagePack 或 JSON 時，Rust 原生外部出口（egress）會轉送可序列化的型別化發布（typed publish），包括金融商品（instrument）、quote、trade、bar、book delta、depth-10 深度快照（depth snapshot）、標記/指數/資金費率（funding / funding rate）更新、選擇權 greeks（`OptionGreeks`）、帳戶狀態、投資組合（portfolio）快照、委託（order）事件、部位（position）事件與自訂資料。啟用 `defi` feature 時還包括 DeFi 區塊、池、流動性更新、費用收取與 flash 事件。完整 order book 快照、`GreeksData` 紀錄、選擇權鏈切片與 DeFi 池交換不會被轉送，因為這些型別未實作 Serde 序列化。

使用 SBE 或 Cap'n Proto 時，Rust 原生外部出口（egress）以 schema codec 轉送內建市場資料 payload：quote、trade、bar、book delta、depth-10 深度快照（depth snapshot）、標記價格（mark price）更新、指數價格（index price）更新、資金費率（funding / funding rate）更新與選擇權 greeks。選用這些 schema 編碼時，其他 payload 型別會被丟棄並記錄一條 debug 日誌。

## 配置

訊息匯流排（message bus）的外部後備儲存（backing）技術使用一個行為配置，加上一個由技術自身擁有的後備儲存（backing）配置。`MessageBusConfig` 控制訊息匯流排（message bus）行為；`RedisMessageBusConfig` 擁有 Redis 連線設定並實作 `MessageBusBackingFactory`。

```rust
use nautilus_common::{
    enums::SerializationEncoding,
    msgbus::{MessageBusBackingFactory, MessageBusConfig},
};
use nautilus_infrastructure::redis::msgbus::RedisMessageBusConfig;

let config = MessageBusConfig {
    encoding: SerializationEncoding::Json,
    encoding_market_data: Some(SerializationEncoding::Sbe),
    timestamps_as_iso8601: true,
    buffer_interval_ms: Some(100),
    autotrim_mins: Some(30),
    use_trader_prefix: true,
    use_trader_id: true,
    use_instance_id: false,
    streams_prefix: "streams".to_string(),
    types_filter: Some(vec!["QuoteTick".to_string(), "TradeTick".to_string()]),
    ..Default::default()
};

let redis_config = RedisMessageBusConfig::default();
let backing = redis_config.create(trader_id, instance_id, config.clone())?;
```

既有的 Rust 呼叫端可以繼續使用 `RedisMessageBusFactory::new(redis_config)`，它會委派給 config 實作。

### 後備儲存（backing）配置

使用內建 Redis 後備儲存（backing）時需要 `RedisMessageBusConfig`。對本地回環上的預設 Redis 設定，可以直接傳 `RedisMessageBusConfig::default()`。

Redis 的選擇在 Rust 型別中是顯式的。配置不使用如 `type = "redis"` 或 `backing_type = "redis"` 這類面向使用者的選擇器。

以 `LiveNodeBuilder::with_external_msgbus_egress` 注入 `MessageBusExternalEgress` 的 Rust 原生呼叫端，在建構該出口（egress）表面時傳入具體連線細節。核心訊息匯流排（message bus）對注入的出口（egress）不要求 `RedisMessageBusConfig`。

Rust live runtime 接受 `MessageBusConfig` 中的 `external_streams`，並在呼叫端以 `LiveNodeBuilder::with_external_ingress` 注入 `MessageBusExternalIngress` 時消費入站 `BusMessage`。配置負責命名外部串流鍵；注入的入口（ingress）是具體的 runtime 來源。Rust 呼叫端可以用 `LiveNodeBuilder::with_external_msgbus_factory` 安裝 `RedisMessageBusConfig`。當 factory 與分別注入的出口（egress）或入口（ingress）混用時，建置會失敗。factory 恆安裝出口（egress），僅在 `external_streams` 非空時才建立入口（ingress）。

Python 對內建後備儲存（backing）配置暴露同樣的 builder 方法，目前是 `RedisMessageBusConfig`。既有的 `RedisMessageBusFactory` wrapper 仍受支援。Python 不接受任意 factory 類別。

內建 Redis 入口（ingress）從當前時間戳開始讀取每個配置的串流，因此節點啟動時已存在的條目不會被重放。啟動後它會推進每個串流的 last-seen ID，並在連線重試之間保留這些 ID。需要持久的啟動前重放時，請使用快取恢復或事件儲存（event store）；`external_streams` 提供的是 live 轉發，不是消費者群組積壓。

> Use cache recovery or the event store when durable pre-start replay is required;
> `external_streams` provides live forwarding, not a consumer-group backlog.

### 編碼

Rust 原生的外部訊息匯流排（message bus）出口（egress）支援這些編碼名稱：

- JSON（`json`）
- MessagePack（`msgpack`）
- Cap'n Proto（`capnp`，需 Rust `capnp` feature）
- SBE（`sbe`，需 Rust `sbe` feature）

用 `encoding` 配置選項控制訊息寫入編碼。用 `encoding_market_data` 覆寫由外部匯流排二進位 codec 支援之市場資料 payload 的編碼。用 `encoding_builtin` 覆寫帳戶狀態、投資組合（portfolio）快照、委託（order）事件與部位（position）事件 payload 的編碼。自訂與未映射的 payload 型別恆用 `encoding`。

`MessageBusConfig::validate` 要求預設 `encoding` 支援自訂 payload，因此必須是 JSON 或 MessagePack。類別覆寫必須被該類別中每個發布的 payload 型別支援。SBE 與 Cap'n Proto 目前只能用於 `encoding_market_data`，且僅在對應的 Rust feature 啟用時可用。在這些 schema codec 覆蓋內建事件類別之前，`encoding_builtin = "sbe"` 與 `encoding_builtin = "capnp"` 會驗證失敗。

Redis 快取 payload 路徑只支援 MessagePack 與 JSON。SBE 與 Cap'n Proto 是 Rust 原生外部訊息匯流排（message bus）出口（egress）的 schema payload 編碼，不是 Redis 快取編碼；為 Redis 快取 payload 選擇任一者是錯誤。

:::tip
`json` 編碼是預設值，考量的是人類可讀性與互通性。當 payload 大小與序列化效能是主要考量時，使用 `msgpack`。
:::

### 時間戳格式

預設的時間戳格式化為 UNIX epoch 奈秒整數。你也可以將 `timestamps_as_iso8601` 設為 `true`，改用 ISO 8601 字串格式。

### 訊息串流鍵

訊息串流鍵識別個別 trader 節點，並組織串流內的訊息。`trader-` 前綴、trader ID 與執行個體 ID 區段是可選的，由下列選項控制；streams 前綴恆包含。啟用每個區段時，trader 鍵的結構如下：

```
trader-{trader_id}:{instance_id}:{streams_prefix}
```

在預設選項（啟用 `use_trader_prefix` 與 `use_trader_id`、停用 `use_instance_id`）下，基礎串流鍵為 `trader-{trader_id}:{streams_prefix}`。

這些選項控制的是 Redis 串流鍵。它們不改寫傳給注入 `MessageBusExternalEgress` 的 `topic`；該主題（topic）仍是內部訊息匯流排（message bus）的發布主題（topic）。`stream_per_topic` 為 `True` 時，Redis 出口（egress）把主題（topic）附加到串流鍵；為 `False` 時，Redis 把所有訊息存在基礎串流鍵上，並將主題（topic）保留為訊息欄位。

下列選項可用於配置訊息串流鍵：

#### trader 前綴

鍵是否應以 `trader-` 前綴開頭。

#### trader ID

鍵是否應包含該節點的 trader ID。

#### 執行個體 ID

每個 trader 節點都被指派一個唯一的執行個體 ID，它是 UUIDv4。當訊息分佈在多個串流上時，這個執行個體 ID 有助於區分個別 trader。將 `use_instance_id` 配置選項設為 `True`，即可把執行個體 ID 納入 trader 鍵。在多節點交易系統中需要跨各種串流追蹤與識別 trader 時特別有用。

#### streams 前綴

`streams_prefix` 字串讓你能將單一 trader 執行個體的所有串流分組，或組織多個執行個體的訊息。配置方式是傳一個字串給 `streams_prefix` 配置選項，並確保其他前綴設為 false。

#### 每主題（topic）一串流

指示生產者是否為每個主題（topic）寫入獨立的串流。這對 Redis 後備儲存（backing）特別有用——Redis 在監聽串流時不支援萬用字元主題（topic）。設為 False 時，所有訊息會寫入同一個串流。

:::info
Redis 不支援萬用字元串流主題（topic）。為了與 Redis 的相容性，建議將此選項設為 False。
:::

### 型別過濾

訊息在訊息匯流排（message bus）上發布時，若配置並啟用了訊息匯流排（message bus）的後備儲存（backing），就會被序列化並寫入串流。為避免如高頻 quote 之類的資料灌爆串流，你可以把某些型別的訊息從對外發布中過濾掉。

啟用此過濾機制的方式：把 payload 型別名稱清單傳給訊息匯流排（message bus）配置中的 `types_filter` 參數。列出的型別會被排除在對外發布之外。

```python
from nautilus_trader.config import MessageBusConfig

# Create a MessageBusConfig instance with types filtering
message_bus = MessageBusConfig(types_filter=["QuoteTick", "TradeTick"])
```

### 串流自動修剪（autotrim）

用 `autotrim_mins` 設定以分鐘計的回看窗口，用 `autotrim_maxlen` 設定每個 Redis 串流的大約最大條目數。兩種政策可配置其一，也可同時配置。同時設定時，訊息匯流排（message bus）會移除超過時間窗口或條目數門檻（任一）的條目。

Redis 以近似修剪的方式套用 `autotrim_maxlen` 以取得較好的寫入效能，因此串流實際包含的條目可能略多於配置門檻。

:::info
Redis 實作對每個串流至多每分鐘修剪一次，因此條目可能比 `autotrim_mins` 窗口多留存約一分鐘。
:::

## 外部串流

`LiveNode`（節點）內的訊息匯流排（message bus）稱為「內部訊息匯流排（message bus）」。生產者節點是將訊息發布到外部串流的節點（見[外部出口（egress）與入口（ingress）](../../../docs/concepts/message_bus.md#external-egress-and-ingress)）。消費者節點監聽外部串流，接收反序列化後的訊息 payload 並發布到自己的內部訊息匯流排（message bus）。

```mermaid
flowchart TB
    producer[Producer Node]
    stream[Stream]
    consumer1[Consumer Node 1]
    consumer2[Consumer Node 2]

    producer --> stream
    stream --> consumer1
    stream --> consumer2
```

:::tip
將 `LiveDataEngineConfig.external_clients` 設為用來代表外部串流客戶端的 `client_id` 清單。`DataEngine` 會過濾掉這些客戶端的訂閱命令，確保外部串流為這些客戶端的任何訂閱提供必要的資料。當 Rust `DataEngine` 略過一個 external-client 訂閱時，它會為對應的串流 payload 型別在訊息匯流排（message bus）上註冊入站重新發布。
:::

### 範例配置

以下範例詳述一個串流設定：生產者節點對外發布 Binance 資料，下游的消費者節點再把這些資料訊息發布到自己的內部訊息匯流排（message bus）。

#### 生產者節點

我們將生產者節點的 `MessageBus` 配置為發布到 `"binance"` 串流。`use_trader_id`、`use_trader_prefix` 與 `use_instance_id` 全部設為 `false`，以確保一個簡單、可預期、消費者節點能夠註冊的串流鍵。

```rust
let message_bus = MessageBusConfig {
    use_trader_id: false,
    use_trader_prefix: false,
    use_instance_id: false,
    streams_prefix: "binance".to_string(), // <---
    stream_per_topic: false,
    autotrim_mins: Some(30),
    ..Default::default()
};

let redis_config = RedisMessageBusConfig {
    connection_timeout: 2,
    response_timeout: 2,
    ..Default::default()
};

let mut node = LiveNode::builder(trader_id, Environment::Live)?
    .with_msgbus_config(message_bus)
    .with_external_msgbus_factory(Box::new(redis_config))
    .build()?;
node.run().await?;
```

#### 消費者節點

我們將消費者節點的 `MessageBus` 配置為從同一個 `"binance"` 串流接收訊息。`RedisMessageBusConfig` 從 `external_streams` 建立入口（ingress），`LiveNode::run` 把收到的訊息發布到節點的內部訊息匯流排（message bus）。我們將客戶端 ID `"BINANCE_EXT"` 宣告為 external client，讓 `DataEngine` 不會嘗試對這個客戶端 ID 送出資料命令。

```rust
let data_engine = LiveDataEngineConfig {
    external_clients: Some(vec![ClientId::from("BINANCE_EXT")]),
    ..Default::default()
};

let message_bus = MessageBusConfig {
    external_streams: Some(vec!["binance".to_string()]), // <---
    ..Default::default()
};

let redis_config = RedisMessageBusConfig {
    connection_timeout: 2,
    response_timeout: 2,
    ..Default::default()
};

let mut node = LiveNode::builder(trader_id, Environment::Live)?
    .with_data_engine_config(data_engine)
    .with_msgbus_config(message_bus)
    .with_external_msgbus_factory(Box::new(redis_config))
    .build()?;
node.run().await?;
```

## 譯註

- Python 端 `DataActor`/`Strategy` 不暴露 `self.msgbus`（見「直接存取」一節）——Python 使用者只有自訂資料與訊號兩條受支援路徑，低階主題（topic）發布/訂閱（publish/subscribe）是 Rust 元件專屬；「決策指南」一節的三行表格是本頁最常被查閱的部分。
- 主題（topic）有兩個命名空間值得注意：live 發布走 `data.<kind>...`、請求/重放/工作流產生的資料走 `data.pipeline.<kind>...`——後者不保證與即時發布相同的順序與時序語義，消費端不應混用兩者的語義假設。
- 資料庫後備儲存（backing）的恢復語義：Redis 入口（ingress）從當前時間戳開始（啟動前已存在的條目不重放），持久的啟動前重放要靠快取恢復或事件儲存（event store）——與 architecture 頁「崩潰即恢復設計（crash-only design）」的外部狀態原則呼應。
- v1 殘留檢查：本頁範例 import 皆為 v2 淺層樣式（`from nautilus_trader.model import ...` 等），無 `nautilus_trader.(model|common).<深層>` import 殘留（`nautilus_trader.core.datetime` 為 v2 現行路徑）。

## 相關指南

- [Actors](../../../docs/concepts/actors.md)：actor 使用訊息匯流排（message bus）處理事件。
- [Architecture](../../../docs/concepts/architecture.md)：訊息匯流排（message bus）在系統架構中的角色。
