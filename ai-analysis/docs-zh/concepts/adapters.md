# Adapter（Adapters）

> 原文：[docs/concepts/adapters.md](../../../docs/concepts/adapters.md) · 最後對齊 `55c0e82053` · EN blob: `96678f80704cabf61bbe977539482a874a91ee92`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 adapter 的使用者視角：五種組件（`HttpClient`／`WebSocketClient`／`InstrumentProvider`／`DataClient`／`ExecutionClient`）如何把 venue 協定轉為 Nautilus 領域物件；配置與 factory 如何在 `LiveNode` 建構時生成 client；自訂 adapter（獨立 Python 套件或自有 Rust/PyO3 擴充模組，含唯讀快取視圖、運行與停止語義，細節見未譯的 EN 頁 developer_guide/python_adapters.md）；金融商品（instrument）載入的政策與陷阱（`load_ids` 用含 venue 後綴的 Nautilus ID、訂閱與提交本身不會載入金融商品（instrument））；以及資料／執行 client 的非同步語義與 reduce-only 執行合約。與已譯的 developer_guide/adapters.md（開發者視角：打造自訂 adapter 的規範）互補——本頁回答「怎麼用」，該指南回答「怎麼寫」。mosaic 消費點：自建 venue adapter 前的使用面理解（如未來的 Shioaji adapter）。互補頁：live（節點運行）、execution（命令結果）、networking（底層傳輸）。

## 正文

Adapter 把資料供應商與交易 venue 連接到 NautilusTrader，將 venue 專屬協定轉換為資料引擎（data engine）與執行引擎（execution engine）使用的領域物件與事件。官方 Python adapter 可從 `nautilus_trader.adapters` 取得。[整合指南](../../../docs/integrations/index.md)記錄各 adapter 支援的能力。

一個 adapter 通常由下列組件組成：

```mermaid
flowchart LR
    subgraph Venue ["Trading Venue"]
        API[REST API]
        WS[WebSocket]
    end

    subgraph Adapter ["Adapter"]
        HTTP[HttpClient]
        WSC[WebSocketClient]
        IP[InstrumentProvider]
        DC[DataClient]
        EC[ExecutionClient]
    end

    subgraph Core ["Nautilus Core"]
        DE[DataEngine]
        EE[ExecutionEngine]
    end

    API <--> HTTP
    WS <--> WSC
    HTTP --> IP
    HTTP --> DC
    HTTP --> EC
    WSC --> DC
    WSC --> EC
    DC <--> DE
    EC <--> EE
```

| 組件                | 用途                                    |
| ------------------- | --------------------------------------- |
| `HttpClient`        | REST API 通訊。                        |
| `WebSocketClient`   | 即時串流連線。                         |
| `InstrumentProvider` | 從 venue 載入並解析金融商品（instrument）定義。 |
| `DataClient`        | 處理市場資料訂閱與請求。               |
| `ExecutionClient`   | 處理委託（order）提交、修改與取消。    |

## 配置與路由

每個 adapter 會為其支援的 client 公開配置型別與 factory。配置選擇 venue 專屬設定，例如產品、環境、憑證與金融商品（instrument）載入政策。`LiveNode` 建構時，由 factory 建立這些 client。之後 actor 與 strategy 使用共通的 Nautilus API，而不是直接呼叫 adapter 傳輸。

一個節點可以註冊多個資料與執行 client。當某項請求、訂閱或委託（order）必須由特定 client 處理時，從 actor 或 strategy 傳入 `client_id`。沒有明確指定 client 時，資料引擎（data engine）與執行引擎（execution engine）使用節點配置的 venue 與預設路由。

## 自訂 adapter

你可以把 adapter 開發成獨立的 Python 套件，不需要重新建置 NautilusTrader。自訂 adapter 實作與內建 adapter 相同的資料與執行職責，並且能與它們在同一個 `LiveNode` 中一起運行。Strategy 繼續使用標準的請求、訂閱與委託（order）API，節點會把這些操作路由到已註冊的 client。

自訂套件可以用 Python 實作其 client，也可以把 venue 操作委派給自有的 Rust/PyO3 擴充模組。兩者都使用 [Python client 介面](../../../docs/developer_guide/python_adapters.md)。

獨立擴充套件經由 PyO3 與 GIL，交換來自已安裝 NautilusTrader wheel 的 Python 物件；它不需要共享的 Rust ABI，也不需要第二份 Nautilus model 型別。請選擇曾針對你安裝的 NautilusTrader 版本測試過的套件版本。

以相異的 client 名稱，向節點註冊套件的 factory 與配置。自訂配置可以保留 venue 專屬欄位，而可 import 的配置支援從套件路徑載入 factory。照內建 client 的方式設定 venue 與預設路由，或從 strategy 明確選定 client。

[確定性 Python 範本](../../../examples/live/_template/README.md)示範了在沒有 venue 連線的情況下，完成資料傳遞、執行對帳（reconciliation）與一筆委託（order）的成交（fill）。

### 快取與狀態所有權（ownership）

自訂 client 會拿到唯讀的快取視圖。它們可以檢視金融商品（instrument）、報價、委託（order）、帳戶與部位（position），但不能更動核心快取。回傳的物件是快照：改動某個快照，並不會改變 strategy 或引擎所看到的狀態。

Adapter 在同步核心邊界之外運行，提交型別化的資料、回應與執行事件，交給核心處理。

> Thus, an adapter's output call does not mean that the corresponding cache update has already
> occurred.

因此，adapter 的輸出呼叫完成，不代表對應的快取更新已經發生。這讓快取更動與引擎狀態轉換保持在核心的所有權（ownership）之下。

快取存取與輸出都綁定於所屬節點的執行緒與生命週期。單靠 GIL 並不允許從另一個執行緒存取，或在釋放之後存取。

### 運行與停止

當節點擁有自己的事件迴圈時，使用 `node.run()`；在既有的 asyncio 應用程式之內，則等待 `node.run_async()`。兩種啟動模式都支援自訂 Python client 與獨立 PyO3 client。節點會在連線之前先將 client 綁定到運行中的迴圈，接著執行一般的啟動、對帳（reconciliation）與關閉程序。建構子不會啟動網路或背景任務。

命令與訂閱變更會依每個自訂 client 的受理順序（admission order）執行；歷史請求與對帳（reconciliation）可以分別推進。某個 client 的一個慢命令會延後其後續命令，而滿載的命令佇列會拒絕新工作，而不是靜默丟棄。

在關閉託管事件迴圈之前，先等待關閉完成。斷線會停止受理，並要求 adapter 工作終止；請求取消並不能證明工作已經結束，未完成的清理會被回報。Client 實例屬於單一次節點運行，不得重複用於另一次運行。

無論哪種啟動模式，Redis/PostgreSQL 快取後備在自訂 client 之下皆不受支援。此介面也要求 v1 Cython adapter 進行遷移，而不是原樣接受其原始碼。

歷史請求的完成、修訂後的 bar、自訂發布/訂閱（publish/subscribe）與網路 API 差異，見[遷移細節與剩餘限制](../../../docs/developer_guide/python_adapters.md#migration-from-v1)；獨立擴充套件另見[套件建構與已安裝 wheel 驗證](../../../docs/developer_guide/python_adapters.md#independent-rustpyo3-packages)。

## 金融商品（instrument）provider

金融商品（instrument）provider 會載入 venue 端的定義，並解析成 Nautilus `Instrument` 物件。這個行為由各 adapter 自行掌管；其 Python API 可能提供獨立的載入器、專屬的 provider 配置、經由 client 配置控制的載入行為，或上述方式的組合。

`InstrumentProvider` 服務兩種使用情境：

- 為研究或回測（backtesting）獨立探索可用金融商品（instrument）
- 在 `sandbox` 或 `live` [環境情境（environment context）](../../../docs/concepts/architecture.md#environment-contexts)中，為 actor 與 strategy 進行 runtime 載入

### 研究與回測（backtesting）

此範例透過公開的 Python API，載入一個 Binance USD-M 金融商品（instrument）：

```python
import asyncio

from nautilus_trader.adapters.binance import BinanceDataClientConfig
from nautilus_trader.adapters.binance import BinanceEnvironment
from nautilus_trader.adapters.binance import BinanceInstrumentProviderConfig
from nautilus_trader.adapters.binance import BinanceProductType
from nautilus_trader.adapters.binance import load_binance_instruments


async def main() -> None:
    config = BinanceDataClientConfig(
        product_type=BinanceProductType.USD_M,
        environment=BinanceEnvironment.LIVE,
        instrument_provider=BinanceInstrumentProviderConfig(
            load_all=False,
            load_ids=["BTCUSDT-PERP.BINANCE"],
        ),
    )
    instruments = await load_binance_instruments(config)

    for instrument in instruments:
        print(instrument.id)


if __name__ == "__main__":
    asyncio.run(main())
```

### 即時交易（live trading）

各整合對啟動載入的處理方式不同。例如 Binance 的 provider 配置可以載入完整 catalog：

```python
from nautilus_trader.adapters.binance import BinanceInstrumentProviderConfig

BinanceInstrumentProviderConfig(load_all=True)
```

也可以改為只載入指定的金融商品（instrument）：

```python
BinanceInstrumentProviderConfig(
    load_all=False,
    load_ids=["BTCUSDT-PERP.BINANCE", "ETHUSDT-PERP.BINANCE"],
)
```

> `load_ids` contains Nautilus instrument IDs, including the venue suffix, rather than raw venue
> symbols.

`load_ids` 的內容是 Nautilus 金融商品（instrument）ID（含 venue 後綴），而不是原始的 venue 代號（symbol）。

金融商品（instrument）載入設定、預設值與過濾器因整合而異。在 adapter 之間複製配置之前，請先查閱對應的整合指南。

> Subscriptions, order submission, and execution reconciliation do not load instruments by themselves.

訂閱、委託（order）提交與執行對帳（reconciliation）本身不會載入金融商品（instrument）。請將 adapter 配置為在啟動時載入每個需要的金融商品（instrument），或明確請求它，並等它進入快取之後再使用。對帳（reconciliation）如何處理金融商品（instrument）未載入的回報，見[金融商品（instrument）可用性](../../../docs/concepts/execution/reconciliation.md#instrument-availability)。

## 資料 client

資料 client 處理某個 venue 的市場資料訂閱與請求。它們連線到 venue API，並將送達的資料標準化為 Nautilus 型別。

### 請求資料

actor 與 strategy 可以使用內建方法請求資料。資料經由回呼（callback）回傳：

```python
from collections.abc import Sequence
from typing import Any

from nautilus_trader.model import Bar
from nautilus_trader.model import BarType
from nautilus_trader.model import InstrumentId
from nautilus_trader.trading import Strategy


class MyStrategy(Strategy):
    def on_start(self) -> None:
        # Request an instrument definition
        self.request_instrument(InstrumentId.from_str("BTCUSDT-PERP.BINANCE"))

        # Request historical bars
        self.request_bars(BarType.from_str("BTCUSDT-PERP.BINANCE-1-HOUR-LAST-EXTERNAL"))

    def on_instrument(self, instrument: Any) -> None:
        self.log.info(f"Received instrument: {instrument.id}")

    def on_historical_bars(self, bars: Sequence[Bar]) -> None:
        self.log.info(f"Received {len(bars)} historical bars")
```

### 訂閱資料

即時資料請使用訂閱方法：

```python
from nautilus_trader.model import Bar
from nautilus_trader.model import BarType
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import TradeTick
from nautilus_trader.trading import Strategy


class MyStrategy(Strategy):
    def on_start(self) -> None:
        # Assumes the instrument has already been loaded into the cache
        self.subscribe_trades(InstrumentId.from_str("BTCUSDT-PERP.BINANCE"))
        self.subscribe_bars(BarType.from_str("BTCUSDT-PERP.BINANCE-1-MINUTE-LAST-EXTERNAL"))

    def on_trade(self, trade: TradeTick) -> None:
        self.log.info(f"Trade: {trade}")

    def on_bar(self, bar: Bar) -> None:
        self.log.info(f"Bar: {bar}")
```

:::tip
可用的請求與訂閱方法、以及對應回呼（callback）的完整參考，見 [Actors](../../../docs/concepts/actors.md) 文檔。
:::

## 執行 client

執行 client 處理某個 venue 的委託（order）管理。它們將 Nautilus 委託（order）命令轉換為 venue 專屬 API 呼叫，並將執行回報（execution report）處理回 Nautilus 事件。

職責：

- 提交、修改與取消委託（order）。
- 處理成交（fill）與執行回報（execution report）。
- 將委託（order）狀態與 venue 對帳（reconciliation）。
- 處理帳戶與部位（position）更新。

執行 client 可以宣告歷史對帳（reconciliation）適用的時間下限，以及必要的委託（order）、成交（fill）與部位（position）來源是否已完整取得。

> When an adapter supplies this contract, the engine can recover authoritative order state. It does
> not apply historical position or portfolio economics that the available evidence cannot support.

當 adapter 提供此合約時，引擎能夠恢復權威的委託（order）狀態；它不會套用現有證據無法支持的歷史部位（position）或投資組合（portfolio）經濟數字。見[界限歷史安全性](../../../docs/concepts/execution/reconciliation.md#bounded-history-safety)。

### Reduce-only 執行合約

> An execution client **must never silently discard** `reduce_only=true`.

執行 client **絕不可靜默丟棄** `reduce_only=true`。它必須送出有文件記載、且能貫徹相同意圖的 venue 指令，或在傳輸前拒絕該委託（order）。Venue 仍可能因下列原因駁回（rejected）編碼後的指令：

- 產品不支援該指令。
- 該委託（order）不會減少任何未平倉部位（position）。
- 另一條 venue 規則使該組合無效。

等效的強制指令可以取代字面的 venue 旗標。例如 Binance Futures 的全部平倉（close-all）條件單（conditional order）：Nautilus 委託（order）上保留 `reduce_only=true`，但 adapter 送出 `closePosition=true`，且不帶 Binance 不相容的 `reduceOnly` 欄位。見 [Binance Futures 平倉委託（order）](../../../docs/integrations/binance.md#close-position)。

回測與 sandbox 撮合引擎（matching engine）在 `use_reduce_only` 啟用時會強制執行 reduce-only，在停用時則駁回（rejected）reduce-only 委託（order）。自訂執行 client 與外部路由遵循相同的送出否則駁回（send-or-reject）合約。

> Order commands and venue results are asynchronous. `OrderSubmitted` means that the adapter has
> started the submission path, not that the venue has accepted the order.

委託（order）命令與 venue 結果是非同步的。`OrderSubmitted` 表示 adapter 已展開提交路徑，不代表 venue 已接受該委託（order）。傳輸失敗可能讓結果維持未知，因此 adapter 會使用串流更新、查詢或對帳（reconciliation），而不是假定已被駁回（rejected）。

對新的委託（order），`ExecutionEngine` 會使用明確選定的 client、venue 路由或配置的預設值。對既有委託（order）的後續命令，在已知來源時會回到其原始 client。從 strategy 視角管理委託（order），見[執行（Execution）](../../../docs/concepts/execution/index.md)指南。

:::tip
要打造自訂 adapter，請見 [Adapter 開發者指南](../../../docs/developer_guide/adapters.md)。
:::

## 相關指南

- [即時交易（live trading）](../../../docs/concepts/live.md)：以 adapter 配置並執行即時交易（live trading）。
- [執行（Execution）](../../../docs/concepts/execution/index.md)：經由 adapter 的委託（order）執行。
- [資料](../../../docs/concepts/data/)：adapter 提供的市場資料。

## 譯註

- 「完整 catalog」的 catalog 指 venue 端金融商品（instrument）總表，不是 `ParquetDataCatalog` 那種資料目錄（data catalog）——依 glossary A 類型別語境規則保留英文。
- 與 developer_guide/adapters.md 的分工：本頁為使用者視角（配置、載入、訂閱、路由與非同步語義），開發者視角（自訂 adapter 的實作規範）見該指南譯文；兩頁的 adapter 均依 glossary 規則保留英文。
- `load_ids` 要用 Nautilus ID（如 `BTCUSDT-PERP.BINANCE`）而非 venue 原始代號（symbol），是在 adapter 之間複製配置時最常見的陷阱（見「即時交易（live trading）」節金句）。
- 本頁 Python 範例皆為 v2 頂層 import（`nautilus_trader.adapters.binance`／`nautilus_trader.model` 等），經 rg 查證無 `nautilus_trader.(model|common).` 深 import 的 v1 殘留。
- 自訂 adapter 節為 rc7 對齊新增：EN 舊 note「Python v2 will eventually provide a custom-adapter API that matches Python v1」已移除——該承諾由本節落地（介面已存在，但 v1 Cython adapter 需遷移而非原樣相容）；深入規範見未譯的 EN 頁 [python_adapters](../../../docs/developer_guide/python_adapters.md)。
- 「送出否則駁回（send-or-reject）合約」詞形沿 execution/index.md 既有連結文字（兩頁 EN 各自表述：本頁 "the same send-or-reject contract"、execution 頁 "the reduce-only send-or-reject contract"）；reduce-only／close-all 沿 corpus 先例保留英文，`closePosition`／`reduceOnly` 為 Binance API 欄位依機械規則保留。
- 受理順序（admission order）為本頁新詞，已入 glossary B 表（2026-10-18 批次六收編），首現括注；「快取後備」沿 live 頁「快取資料庫後備」家族自然化，「唯讀快取視圖」沿 developer_guide/adapters.md「唯讀的 `CacheView`」先例。
