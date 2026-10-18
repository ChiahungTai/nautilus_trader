# Python adapter 介面（Python Adapter Interface）

> 原文：[docs/developer_guide/python_adapters.md](../../../docs/developer_guide/python_adapters.md) · 最後對齊 `55c0e82053` · EN blob: `8538540b5fc698eea35222875c1117994dfa3309`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是樹外（out-of-tree）adapter 的 Python 開發者指南：在獨立 Python 套件中實作自訂 live adapter，該套件可自帶 Rust/PyO3 擴充模組。內容覆蓋：client 基底類別（base class）與職責（`DataClient`／`MarketDataClient`／`ExecutionClient`）、factory 定義與向 `LiveNodeBuilder` 註冊的兩條路徑（直接註冊與基於配置的註冊、名稱查找規則、`ImportableConfig` 的可 import 往返）、配置序列化邊界（含憑證警示）、啟動／排程／關閉合約（建構子不得啟動任務、`create_task` 的 runtime 監督、每 client 1,024 個等待操作的 FIFO 命令佇列、斷線排空與「取消不是完成」）、唯讀快取視圖與型別化輸出（核心是交易狀態的唯一寫入者）、資料 client hook 族譜與歷史回應、執行 client 建構與對帳（reconciliation）回報產生、v1 遷移對照表與剩餘限制，以及獨立 Rust/PyO3 套件的佈局、maturin 建置與已安裝 wheel 驗證。與 [Adapter 開發指南](../../../docs/developer_guide/adapters.md)（樹內 Rust adapter）和 [adapters 概念頁](../../../docs/concepts/adapters.md)（使用者視角）成三面一體。對計畫以 Python 套件先行實作 venue adapter（如 SJ／Shioaji）的開發者，這頁是介面合約的直接藍圖；貫穿全頁的兩條鐵律：不要在建構子裡碰事件迴圈，以及一切狀態變更經由型別化輸出交回核心。

## 正文

使用本指南在獨立的 Python 套件中實作自訂 live adapter。該套件可以自帶 Rust/PyO3 擴充模組。本指南涵蓋 client 介面、註冊與 runtime 合約。平台總覽見 [Adapters](../../../docs/concepts/adapters.md)；樹內（in-tree）Rust adapter 見 [Rust adapter 指南](../../../docs/developer_guide/adapters.md)。

自訂 client 運行於節點的 Python 事件迴圈上，並經由 PyO3 與 Rust 引擎交換型別化物件。從 `nautilus_trader.live.clients` 繼承 client 的基底類別（base class）：

| 基底類別（base class） | 職責                                                       |
| ------------------ | -------------------------------------------------------------------- |
| `DataClient`       | 資料訂閱與歷史請求。                          |
| `MarketDataClient` | `DataClient` 的命名特化。hook 與行為完全相同。 |
| `ExecutionClient`  | 委託（order）命令、帳戶更新與對帳（reconciliation）回報。         |

從[確定性 adapter 範本](../../../examples/live/_template/README.md)出發。[獨立 Rust/PyO3 套件](#獨立-rustpyo3-套件)一節展示一個擴充模組如何使用同一份介面。

## 註冊與配置

### 定義 factory

從 `nautilus_trader.live.clients` 繼承 `DataClientFactory` 或 `ExecutionClientFactory`。註冊該子類別（帶一個 static `create` 方法）或它的一個實例。

資料 factory 實作 `create(*, name, config, cache, clock)`；執行 factory 另收到 `trader_id`。factory **同步**回傳適當的 client 子類別。client 會保留收到的 config 與 cache 物件。節點在接受它之前，會驗證其註冊名稱與執行身分。

從 repository 根目錄執行以下範例，註冊範本的資料 client：

```python
from nautilus_trader.config import DataClientConfig
from nautilus_trader.live import LiveNodeBuilder
from nautilus_trader.live.clients import DataClientFactory
from examples.live._template.constants import VENUE
from examples.live._template.data import TemplateDataClient
from examples.live._template.providers import TemplateInstrumentProvider


class ExampleFactory(DataClientFactory):
    @staticmethod
    def create(*, name, config, cache, clock):
        return TemplateDataClient(
            name=name,
            config=config,
            cache=cache,
            clock=clock,
            venue=VENUE,
            instrument_provider=TemplateInstrumentProvider(config.instrument_provider),
        )


builder = LiveNodeBuilder.from_config("example")
builder = builder.add_data_client("TEMPLATE", ExampleFactory, DataClientConfig())
```

範本另附一個執行 client 與其 factory。節點配置與 strategy 保持在 adapter 套件之外。

### 向節點註冊 client

**直接註冊**使用 `LiveNodeBuilder.add_data_client(name, factory, config)` 或 `add_exec_client(...)`。明確提供第四個 `routing` 引數可覆寫 `config.routing`。

**基於配置的註冊**：

1. 把名稱到配置的映射放進 `LiveNodeConfig(data_clients=..., exec_clients=...)`。
1. 把 `data_factories` 與 `exec_factories` 傳給 `LiveNode.build(name, config, ...)` 或 `LiveNodeBuilder.from_config(name, config, ...)`。

factory 查找先比對完整的 client 名稱，再比對第一個連字符之前的前綴。顯式提供的 factory 優先於可 import 配置內的 factory 描述器。venue 與預設路由經由與直接註冊相同的 builder 路徑，使用各配置的 `RoutingConfig`。

兩條註冊路徑都保留這些規則：

- **原生與自訂 client 可共用同一個節點。** 註冊會區分原生 factory 與 Python factory；自訂配置不會經過原生配置的向下轉型。
- **名稱重複即失敗。** 每個已註冊的 client 都需要相異的名稱。
- **建構失敗仍保留 Python client 註冊。** 節點會銷毀該次失敗嘗試的 client，重試則建立全新的 client 實例。

### 定義 adapter 配置

為 adapter 欄位繼承 `DataClientConfig` 或 `ExecutionClientConfig`。繼承而來的原生建構子處理共用欄位。在 Python `__init__` 中以關鍵字引數宣告 adapter 欄位，並以 `**kwargs` 接受共用欄位。factory 收到的是原始的子類別實例。

當配置或 factory 需要以 import 路徑載入時，從 `nautilus_trader.config` 匯入 `ImportableConfig` 與 `ImportableFactoryConfig`。

| 操作                                     | 結果                                                  |
| ---------------------------------------- | ------------------------------------------------------- |
| `config.dict()`                          | 保留其 Python 值的配置欄位。        |
| `config.json()`                          | JSON 位元組。                              |
| `config.to_importable(factory)`          | 帶 `module:qualified_name` 路徑的 `ImportableConfig`。 |
| `ImportableFactoryConfig(path).create()` | 匯入 factory 並以無引數建構。   |

`ImportableConfig` 的 `json()`、`parse()` 與 `create()` 提供一個可 import 的往返。定義於函數內部的類別無法被 import。

### 序列化配置

不要把 runtime 資源放進 config 物件。實例欄位——包括底線前綴的欄位——都參與序列化；`ClassVar` 的詮釋資料（metadata）則不參與。

JSON 序列化支援：

- 原生 JSON 值。
- 常見的路由與金融商品（instrument）provider 配置。
- 以字串編碼的 `Decimal` 值。
- 帶有 `from_str` 的領域值。

為 adapter 欄位加上型別標註，以還原領域值與十進位數，包括 list、dict 與 optional 型別內的值。`Any` 保留解碼後的 JSON 值。不支援的值會拋出 `TypeError`。

:::warning[序列化後的憑證]
序列化一份 config，也會序列化其中包含的任何憑證。請保護序列化後的結果。
:::

## 啟動、排程與關閉

### 啟動時綁定資源

建構子與 factory **不得啟動任務、擷取事件迴圈或開啟網路資源**。建構期間 `client.loop` 為 `None`。宣告了 `loop` 參數的 v1 式 factory 會收到 `None`。

啟動會在 `_connect` 之前，把每個自訂 client 綁定到實際運行中的迴圈。請在該 async hook 內建立依賴迴圈的 session、lock 與網路 client。

### 選擇啟動模式

| 啟動模式                          | 事件迴圈                                        | 訊號所有權（ownership）                     |
| --------------------------------- | ------------------------------------------------- | ------------------------------------------ |
| 帶自訂 client 的 `node.run()`     | 在呼叫端執行緒上建立並驅動 asyncio。             | 完成後還原訊號處理器（handler）。           |
| `await node.run_async()`          | 使用宿主（host）運行中的迴圈。                   | 宿主（host）應用程式自管其訊號。           |

兩種模式都保留 Rust 節點的啟動、對帳（reconciliation）、維護與關閉路徑。僅原生的 `run()` 維持其原生執行路徑。

在作用中的事件迴圈裡呼叫阻斷式的 `run()`，會在消耗節點之前拋出例外。在既有迴圈之內請使用 `run_async()`。

:::warning[資料庫快取後備]
兩種啟動模式下，Redis/PostgreSQL 快取後備都不支援自訂 Python client。兩種模式都會驅動 asyncio，而後備的阻斷式 worker 呼叫會拖住事件迴圈。僅原生的節點可隨 `run()` 使用資料庫後備。
:::

### 排程背景工作

adapter 的背景工作使用 `self.create_task(coroutine, name)`。runtime 會：

- 保留 client 與每一個 task，直到取回終局結果。
- 延後協程的第一次輪詢，包括使用 eager task factory 的情境。
- 以 client 名稱與操作名稱記錄未經等待的操作失敗。

直接經由 asyncio 或外部程式庫建立的 task，仍是該程式碼自己的責任。請在 `_disconnect` 期間 join 它們。

### 依序處理命令

命令與訂閱變更共用一條 **FIFO 佇列**，容量為**每個 client 1,024 個等待中的操作**。佇列滿載時會拒絕後續受理。某個操作失敗會先被記錄，然後才輪到下一個排隊的操作運行。

歷史請求與被 await 的對帳（reconciliation）操作另行運行，因此網路等待不會阻擋命令受理。保持每個命令 hook 有界：它會延後該 client 上的後續命令。

### 斷線並排空 task

節點停止後的寬限期先於斷線，讓 strategy 關閉時的取消得以進入正常命令路徑。之後斷線：

1. 關閉受理，附帶診斷丟棄排隊中的命令。
1. 取消作用中的命令。
1. 呼叫 `_disconnect`——adapter 在其中關閉網路資源，並 join adapter 擁有的工作。

節點以其配置的逾時為斷線劃界。runtime 對每個 task **至多請求一次取消**，並在排空期間遮蔽 task，因此監督器（supervisor）的反覆取消不會打斷非同步清理。屆期會回報未完成的清理，而不是再次發出取消。

被獨立取消的命令允許下一個排隊操作在受理保持開放的狀態下運行。

:::warning[取消不是完成]
頑抗取消的 task 仍受監督，且未完成的清理會被回報——包括宿主（host）過早關閉迴圈的情境。關閉宿主（host）迴圈之前，先完整等待節點。
:::

銷毀會使輸出與快取視圖失效，因此遲來的工作無法發射進入下一個節點。一個 client 實例與其綁定的 provider 歸屬於**單一次節點運行**。

## 唯讀快取與型別化輸出

### 檢視核心狀態

factory 收到 `ClientCache`——所屬核心快取的一個**唯讀視圖**。金融商品（instrument）、委託（order）、帳戶、部位（position）、order book 與查詢集合都是持有的快照；改動回傳的物件不會改變核心狀態。不會有任何可變快取、引擎或原始派發 handle 被傳給 adapter。

快取存取於下列情況發生時會拋出 Python 例外：

- 在另一個執行緒上。
- 銷毀之後。
- 不相容的核心借用（borrow）期間。

讀取方法包括：

| 狀態                             | 方法                                                               |
| -------------------------------- | --------------------------------------------------------------------- |
| 金融商品（instrument）           | `instrument`、`instruments`、`instrument_ids`                     |
| quote 與 order book              | `quote`、`order_book`                                                |
| 帳戶與部位（position）           | `account`、`position`、`positions_open`                            |
| 委託（order）                    | `order`、`order_list`、`orders`、`orders_open`、`orders_inflight`  |
| 委託（order）查詢                | `orders_open_count`、`client_order_ids_open`、委託（order）身分映射 |
| 儲存的位元組                     | `get`                                                                |

報價歷史使用 `quote(instrument_id, index=0)`。`get` 回傳位元組值的 list，與 v2 快取繫結（binding）一致。

### 送出型別化輸出

client 的輸出方法**把型別化值排入佇列交由核心處理**。核心仍是交易狀態的唯一寫入者。

| 輸出                             | client 方法                                                       |
| -------------------------------- | ------------------------------------------------------------------- |
| 金融商品（instrument）定義       | `_handle_instrument`                                                |
| 串流資料                         | `_handle_data`                                                      |
| 歷史回應                         | `_handle_response`                                                  |
| 執行事件                         | `generate_account_state`、`generate_order_*`、`_handle_event`      |
| 對帳（reconciliation）回報       | `_handle_report`                                                    |

`_handle_data` 接受來自 `nautilus_trader.model` 的這些型別：

- **quote、trade 與 bar**：`QuoteTick`、`TradeTick`、`Bar`。
- **order book**：`OrderBookDelta`、`OrderBookDeltas`、`OrderBookDepth`。
- **價格與資金費用（funding）**：`MarkPriceUpdate`、`IndexPriceUpdate`、`FundingRateUpdate`。
- **選擇權與金融商品（instrument）事件**：`OptionGreeks`、`InstrumentStatus`、`InstrumentClose`。
- **自訂資料**：`CustomData`。

`_handle_report` 接受來自 `nautilus_trader.model` 的 `OrderStatusReport`、`FillReport`、`PositionStatusReport` 或 `ExecutionMassStatus`。其可選的 `fills` list 僅伴隨 `OrderStatusReport` 出現。回報的帳戶身分、大量狀態（mass status）回報的 client／venue 身分，以及巢狀回報的所有權（ownership），都必須與已註冊的 client 相符。

## 資料 client hook

### 訂閱與請求

每個 hook 都是 async，並收到來自 `nautilus_trader.live` 的擁有型、凍結的命令或請求；巢狀參數會被複製。只為 venue 支援的能力覆寫 hook。未實作的 hook 拋出 `NotImplementedError`。在 adapter 本地狀態中追蹤 venue 的訂閱確認（acknowledgment）與重連重放。

| 家族                             | 訂閱／退訂後綴                        | 歷史請求後綴                                 |
| -------------------------------- | ------------------------------------- | -------------------------------------------- |
| 自訂資料                         | 無後綴                                | `data`                                       |
| 金融商品（instrument）           | `instruments`、`instrument`           | `instruments`、`instrument`                  |
| order book                       | `book_deltas`、`book_depth`           | `book_snapshot`、`book_deltas`、`book_depth` |
| quote 與 trade                   | `quotes`、`trades`                    | `quotes`、`trades`                           |
| 參考價格                         | `mark_prices`、`index_prices`         | *不支援*                                     |
| 資金費用（funding）              | `funding_rates`                       | `funding_rates`                              |
| bar                              | `bars`                                | `bars`                                       |
| 金融商品（instrument）事件       | `instrument_status`、`instrument_close` | *不支援*                                   |
| 選擇權                           | `option_greeks`                       | `option_chain_reference_price`               |

例如，報價訂閱呼叫 `_subscribe_quotes(command)` 與 `_unsubscribe_quotes(command)`；報價歷史呼叫 `_request_quotes(request)`。

### 歷史回應

建構對應的型別化回應時，保留請求 ID、參數、時間邊界與 payload 身分。`nautilus_trader.live` 中的回應類別有：

- **自訂資料與金融商品（instrument）**：`CustomDataResponse`、`InstrumentResponse`、`InstrumentsResponse`。
- **order book**：`BookResponse`、`BookDeltasResponse`、`BookDepthResponse`。
- **quote 與 trade**：`QuotesResponse`、`TradesResponse`。
- **資金費用（funding）與 bar**：`FundingRatesResponse`、`BarsResponse`。
- **選擇權**：`OptionChainReferencePriceResponse`。

**空回應仍會完成 adapter 的回應路徑**。帶時間窗的請求暴露 UTC 的 `start`／`end` datetime 與精確的 `start_ns`／`end_ns`。回應邊界使用整數奈秒。`RequestBookSnapshot` 與 `RequestOptionChainReferencePrice` 沒有時間窗欄位。

### 金融商品（instrument）provider

`InstrumentProvider` 儲存 adapter 本地的金融商品（instrument）與貨幣。覆寫 `load_all_async`、`load_ids_async` 或 `load_async`。`initialize(reload=False)` 使用 `InstrumentProviderConfig`，並在載入失敗後重試。

同步載入方法的行為取決於 provider 的綁定：

- **綁定到 client**：排程受監督的工作。
- **未綁定、不在作用中的事件迴圈內**：同步執行載入。
- **未綁定、在作用中的事件迴圈內**：改為等待 async 方法。

載入完成的金融商品（instrument）經由 client 輸出送出，以填入核心快取。

## 執行 client hook

### 建構 client

把 factory 的 `name`、`config`、`cache`、`clock` 與 `trader_id` 傳給 `ExecutionClient`。執行 client 另須來自 `nautilus_trader.model` 的這些非可選值：

| 引數             | 型別          |
| ---------------- | ------------- |
| `venue`          | `Venue`       |
| `account_id`     | `AccountId`   |
| `account_type`   | `AccountType` |
| `oms_type`       | `OmsType`     |

`base_currency` 與 `instrument_provider` 為可選。資料 client 可使用 `venue=None`。

### 產生對帳（reconciliation）回報

實作對帳（reconciliation）hook：

- `_generate_order_status_report`
- `_generate_order_status_reports`
- `_generate_fill_reports`
- `_generate_position_status_reports`

回傳型別化回報、list，或各方法指定的可選結果。`_generate_mass_status(lookback_mins)` 預設使用所屬節點的時鐘，原生組合上述各個大量方法；覆寫時回傳 `ExecutionMassStatus`。**向上傳播的回報失敗會使啟動對帳（reconciliation）失敗。**

### 處理委託（order）命令

覆寫 venue 支援的 hook：

- **提交**：`_submit_order`、`_submit_order_list`。
- **修改**：`_modify_order`。
- **取消**：`_cancel_order`、`_cancel_all_orders`。
- **查詢**：`_query_account`、`_query_order`。

`_batch_modify_orders` 與 `_batch_cancel_orders` 預設是對應單筆委託（order）hook 的有序呼叫；為 venue 的批次端點覆寫它們。

命令保留原生識別碼與參數、關聯 ID（correlation ID）／因果 ID（causation ID）、時間戳，以及巢狀的委託（order）或批次成員。

### 做出同步決策並接收通知

`_handles_order_venue`、`_provides_bulk_position_coverage` 與 `_calculate_commission` 是同步決策 hook。它們**必須迅速回傳、不做任何 I/O**。手續費回傳 `Money`，或回傳 `None` 以使用核心後備。`position_reconciliation_tolerance` 於建構時接受一個非負的 `Decimal`。

`_on_instrument` 與 `_register_external_order` 是進入命令佇列的 async 通知。註冊時間戳來自對帳（reconciliation）詮釋資料（metadata），不必然來自委託（order）的初始化事件。

## 從 v1 遷移

本介面以 v2 的命名與所有權（ownership）規則恢復 live adapter 能力；它不會讓未修改的 Cython adapter 原始碼直接相容。

| V1 介面（surface）                     | V2 替代                              | 遷移細節                                     |
| -------------------------------------- | ------------------------------------ | -------------------------------------------- |
| `LiveDataClient`                       | `DataClient`                         | 自 `nautilus_trader.live.clients` 匯入。     |
| `LiveMarketDataClient`                 | `MarketDataClient`                   | 同模組。                                     |
| `LiveExecutionClient`                  | `ExecutionClient`                    | 同模組。                                     |
| `quote_ticks`／`trade_ticks` hook      | `quotes`／`trades` hook              | 型別化的 v2 命令。                           |
| `order_book_*` hook                    | `book_*` hook                        | 深度訂閱使用 `book_depth`。                  |
| `_request`                             | `_request_data`                      | 自訂資料請求。                               |
| `_handle_*` 歷史方法                   | `_handle_response(typed_response)`   | 保留關聯與邊界。                             |
| `_send_*` 執行方法                     | `_handle_event`／`_handle_report`    | 驗證擁有者身分。                             |
| 快取寫入                               | 排隊的金融商品（instrument）與事件   | 由核心套用變更。                             |
| 訂閱追蹤方法                           | adapter 本地訂閱狀態                 | 依 venue 確認（acknowledgment）更新。        |
| 建構子事件迴圈                         | 啟動綁定後的 `client.loop`           | 在 `_connect` 中建立資源。                   |
| `cancel_pending_tasks`                 | 受監督的節點斷線                     | 取消不是終局完成。                           |
| `run_after_delay`                      | 攜帶 `asyncio.sleep` 的協程          | 透過 `create_task` 排程。                    |

### 剩餘差異與限制

- **遠期價格（forward price）**：v2 的選擇權序列使用 `RequestOptionChainReferencePrice` 及其對應的回應。
- **DeFi**：原生的 block／pool 訂閱與 pool 快照不在這份 Python 介面內。
- **歷史請求**：[已知遷移限制](../../../MIGRATION_V2.md#known-limitations)中有關請求 joining／完成的條目仍然適用。
- **自訂發布與訂閱**：同樣的遷移限制適用。client 經由型別化資料輸出發射 `CustomData`；它們不暴露元件的 `publish_message` 或主題（topic）訂閱方法。
- **資料庫快取後備**：兩種啟動模式下皆不支援自訂 Python client。見[啟動、排程與關閉](#啟動排程與關閉)與[託管事件迴圈](../../../docs/concepts/live.md#hosted-event-loops)。
- **修訂後的 bar**：config 保留 `handle_revised_bars`。若較晚時間點的 bar 帶有相同的 `ts_event`，v2 核心快取會取代快取中的 bar；快取會跳過較舊的 bar。v1 的 `Bar.is_revision` 標記仍未提供。adapter 層的過濾仍決定是否發射修訂後的 bar。
- **網路**：本介面不恢復已移除的 HTTP/WebSocket 繫結（binding）。

## 獨立 Rust/PyO3 套件

adapter 可以把它的 venue 實作放進獨立的 Rust/PyO3 擴充模組一併交付。其 Python 門面（facade）與純 Python adapter 一樣繼承相同的 client 基底類別（base class），並經由相同的 factory 註冊。以 PyO3 編譯該擴充模組，並從已安裝的 wheel 匯入 NautilusTrader 的 model 類別。

:::warning[使用已安裝 wheel 的 model 類別]
所有交換的領域值都必須是那些類別的實例。不要連結第二套 Nautilus model pyclass，也不要跨擴充模組交換原生 Rust trait 物件。整合邊界是 Python 協議，不是共享的 Rust ABI。
:::

### 套件佈局與依賴

把 adapter 放在它自己的專案裡，採以下佈局：

```text
external-adapter/
  Cargo.toml
  pyproject.toml
  src/lib.rs
  external_adapter/__init__.py
```

把程式庫配置為 Python 擴充。例如，`Cargo.toml` 可以是：

```toml
[package]
name = "external-adapter"
version = "0.1.0"
edition = "2024"
publish = false

[lib]
name = "_backend"
crate-type = ["cdylib"]

[dependencies]
pyo3 = { version = "=0.29.2", features = ["extension-module"] }

[workspace]
```

若專案位於另一個 Cargo workspace 之下，空 workspace 讓 Cargo 解析保持獨立。把 adapter 的依賴 lockfile 與稽核政策留在它自己的專案裡。

在 `pyproject.toml` 配置 Python 套件：

```toml
[build-system]
requires = ["maturin==1.15.0"]
build-backend = "maturin"

[project]
name = "external-adapter"
version = "0.1.0"
requires-python = ">=3.13,<3.15"
dependencies = ["nautilus-trader"]

[tool.maturin]
module-name = "external_adapter._backend"
python-source = "."
```

這些建置版本與示範的 PyO3 邊界一致。把 NautilusTrader 的依賴範圍設為你的 adapter 測試所涵蓋的版本。

### 交換 wheel 擁有的物件

傳入的命令使用 `Bound<'_, PyAny>`，回傳給 Python 的物件使用 `Py<PyAny>`。在附著於 Python 期間匯入類別、讀取型別化命令的屬性，並以那些匯入的類別建構輸出。以下方法在 `#[pymethods]` 實作之內示範這種轉換：

```rust
fn quote(&self, py: Python<'_>, command: &Bound<'_, PyAny>) -> PyResult<Py<PyAny>> {
    let model = py.import("nautilus_trader.model")?;
    let values = PyDict::new(py);
    values.set_item("instrument_id", command.getattr("instrument_id")?)?;
    for (name, value) in [("bid_price", "1.12345"), ("ask_price", "1.12349")] {
        values.set_item(
            name,
            model.getattr("Price")?.call_method1("from_str", (value,))?,
        )?;
    }
    for (name, value) in [("bid_size", "17000"), ("ask_size", "23000")] {
        values.set_item(
            name,
            model.getattr("Quantity")?.call_method1("from_str", (value,))?,
        )?;
    }
    values.set_item("ts_event", 19)?;
    values.set_item("ts_init", 29)?;
    Ok(model.getattr("QuoteTick")?.call((), Some(&values))?.unbind())
}
```

匯入 `pyo3::{prelude::*, types::PyDict}`，並從一個名為 `_backend` 的 `#[pymodule]` 函數暴露所在的類別。範例中的值是確定性的；真實的 venue 實作提供其收到的價格、數量與奈秒時間戳。價格、數量與金額要從精確的十進值或字串建構，不經浮點數往返。

### 從 Python client hook 委派

Python 門面（facade）匯入 backend，並從自己的 client hook 委派出去。對於帶有上述方法、名為 `Backend` 的 backend 類別，quote hook 是：

```python
from external_adapter._backend import Backend


async def _subscribe_quotes(self, command):
    self._handle_data(Backend().quote(command))
```

把該 hook 放在一個 `MarketDataClient` 子類別上：

- 在其市場資料之前，先發布金融商品（instrument）定義。
- 實作連線與斷線 hook。
- 提供一個 `DataClientFactory`，以節點提供的 name、config、cache 與 clock 建構該子類別。
- 在其 client 中保留一個帶有持久 venue 狀態的 backend。

[Python 範本](../../../examples/live/_template/README.md)示範了這些 hook 與 factory 註冊。

執行 adapter 依相同模式使用 `ExecutionClient` 與 `ExecutionClientFactory`。讀取 `command.order`，並經由 client 的 `generate_*` 方法發射提交、接受、駁回（rejected）與成交（fill）事件。從對帳（reconciliation）hook 回傳文件所載的回報型別。保留 client／帳戶身分、請求關聯、精確的手續費數值與事件順序。從 Rust 呼叫不會改變這些合約。

### 生命週期與快取所有權（ownership）

把 Python 呼叫與快取存取保持在節點的擁有者執行緒與事件迴圈上。GIL 允許 Python 物件存取，但它不授予另一個執行緒使用節點快取或輸出能力的許可。收到的快取是唯讀的，而回傳的可變快照不會改動核心。經由 client 送出型別化輸出，讓同步的核心套用狀態變更。

擴充模組遵循與 Python adapter 相同的生命週期：

- **建構**：保留配置，不啟動網路工作。
- **連線**：在 `_connect` 中建立綁定迴圈的資源。
- **背景工作**：透過 `self.create_task` 排程 Python task。
- **斷線**：在 `_disconnect` 中關閉資源。停止任何由擴充模組擁有的 Rust worker 或網路 task，並取回其終局結果。

不要在節點清理（teardown）之後保留可用的快取／輸出能力。以 Python 例外傳播失敗，讓 client runtime 得以監督它們。

### 建置並驗證已安裝的 wheel

先將 maturin 安裝到一個相容的 CPython 建置直譯器。若 Cargo 會找到不同的直譯器，以 `PYO3_PYTHON` 指定建置直譯器。從 adapter 自己的專案，以有界的 Cargo 並行建置 wheel：

```bash
CARGO_BUILD_JOBS=4 python -m maturin build --out dist
```

把 adapter wheel 與一份標準、非 editable 的 NautilusTrader wheel 安裝到全新的環境。在兩個原始碼樹之外執行這些命令時，使用絕對的 wheel 路徑：

```bash
python -m venv /tmp/adapter-check
/tmp/adapter-check/bin/python -m pip install /absolute/path/nautilus_trader.whl /absolute/path/adapter.whl
/tmp/adapter-check/bin/python -I /absolute/path/verify_adapter.py
```

把 wheel 佔位符替換成實際產生的完整 wheel 檔名。在 Windows 上，使用虛擬環境的 `Scripts/python.exe` 路徑。

你的驗證器應檢查：

- **匯入隔離**：`nautilus_trader`、adapter 套件與其 backend 都解析到 `sys.prefix` 之下。editable 匯入可能掩蓋打包或擴充身分的缺陷。
- **啟動模式**：`node.run()` 與託管的 `run_async()` 都能運作。
- **資料遞送**：一筆 quote 抵達 strategy 與核心快取。
- **對帳（reconciliation）**：對帳（reconciliation）完成。
- **執行**：一筆已提交的委託（order）產生預期的成交（fill）數量、價格、手續費與最終快取的委託（order）狀態。
- **關閉**：資源關閉，且後續的 adapter 輸出被阻止。

更動 adapter 協議或擴充模組支援的 NautilusTrader 版本時，執行這份已安裝 wheel 檢查。

## 譯註

1. 詞彙對齊：本頁與 [concepts/adapters.md](../../../docs/concepts/adapters.md)（使用者視角）、[developer_guide/adapters.md](../../../docs/developer_guide/adapters.md)（樹內 Rust adapter 開發者視角）成三面一體——「受理順序（admission order）」「唯讀快取視圖」「核心快取」「快取後備」「託管事件迴圈」「啟動模式」「單一次節點運行」等語形皆沿兩頁成稿（受理順序（admission order）已收錄 glossary B 表）。concepts/adapters.md 導讀中「細節見未譯的 EN 頁 developer_guide/python_adapters.md」一句，於本頁譯出後改由本表索引，該頁正文連結仍指 EN 原文（corpus 慣例，連結恆指 `docs/` 原文）。
2. 原文同頁錨點 `[independent Rust/PyO3 package section](#independent-rustpyo3-packages)` 與 `[startup](#startup-scheduling-and-shutdown)` 已改指向譯文中文標題的錨點（`#獨立-rustpyo3-套件`、`#啟動排程與關閉`；GitHub 式錨點由標題文字生成，同 live.md／greeks.md 慣例）；指向他頁的錨點（`MIGRATION_V2.md#known-limitations`、`live.md#hosted-event-loops`）保持 EN 錨點。
3. quote／trade／order book／bar 依 glossary A 類保留英文（同 concepts/order_book.md 慣例，正文不出現「訂簿」）；「報價」作為一般名詞（如「報價歷史」「報價訂閱」）自然化使用。eager task factory 為 asyncio API 概念，保留英文。
4. 本頁新詞已列入 glossary C 表：銷毀（disposal）／dispose、命名特化（naming specialization）、factory 描述器（factory descriptor）、可 import 往返（importable round trip）、時間窗（time window）、遮蔽（shield，asyncio.shield 語境）、擁有者執行緒（owner thread）、批次端點（batch endpoint）、阻斷式（blocking）、頑抗取消（cancellation-resistant）。仍待 glossary 收錄（已列 receipt 待辦）：單一次節點運行（one node run，沿 concepts/adapters.md 成稿）。
