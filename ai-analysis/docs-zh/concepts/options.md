# 選擇權（Options）

> 原文：[docs/concepts/options.md](../../../docs/concepts/options.md) · 最後對齊 `a369dfd5b2`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是選擇權交易總覽：五種選擇權金融商品（instrument）型別（`OptionContract`／`OptionSpread`／`CryptoOption`／`CryptoOptionSpread`／`BinaryOption`）；greeks 的兩級訂閱（逐契約 `subscribe_option_greeks` 與選擇權鏈 `subscribe_option_chain`）、`StrikeRange` 履約價（strike）範圍篩選、快照與原始模式；選擇權鏈回測（backtesting）（Tardis catalog 契約、撮合模型與手續費模型）；以及 `DataEngine`／`OptionChainManager`／`OptionChainAggregator`／`AtmTracker` 的事件驅動（event-driven）架構與啟動程序、再平衡機制。末段附 `OptionGreeks` 與 `OptionChainSlice` 欄位表及 adapter 支援矩陣（Deribit／Bybit／OKX）。互補頁：greeks（本地計算與風險管理）、data/（資料型別總覽）、actors（訂閱與處理器（handler）參考表）。

## 正文

Nautilus 對傳統市場與加密市場的選擇權交易提供第一級支援，包括選擇權專屬的金融商品（instrument）型別、venue（交易場所）提供的 greeks 串流、選擇權鏈彙總，以及用於風險管理的本地 Black-Scholes greeks 計算器。

## 選擇權金融商品（instrument）型別

平台定義了數種選擇權金融商品（instrument）型別：

| 金融商品（instrument） | 說明                                                       |
| ---------------------- | ---------------------------------------------------------- |
| `OptionContract`       | 在標的上交易、帶履約價（strike）與到期日的交易所選擇權。   |
| `OptionSpread`         | 交易所定義的多腿選擇權策略，以單一行呈現。                 |
| `CryptoOption`         | 以加密貨幣報價／結算的加密選擇權；反向或 quanto 型。        |
| `CryptoOptionSpread`   | 加密選擇權價差，帶反向、結算貨幣與小數數量。               |
| `BinaryOption`         | 固定賠付、結算為 0 或 1 的選擇權。                         |

與 greeks 相關的詮釋資料（metadata）依金融商品（instrument）型別而異：

- `OptionContract`、`CryptoOption`：完整的 greeks 輸入，包括 `strike_price`、
  `option_kind`（CALL/PUT）、`expiration_ns`、`underlying`、`multiplier`。
- `OptionSpread`、`CryptoOptionSpread`：由交易所定義的多腿策略，以單一可交易
  金融商品（instrument）發布。具有 `underlying`、`expiration_ns` 與
  `strategy_type`（venue 定義的代碼）。價差本身不帶 `strike_price` 或
  `option_kind`；當 adapter 有提供時，venue 端的各腿細節會存於 `info`。委託（order）
  以單一行對該價差執行。`CryptoOptionSpread` 另帶 `is_inverse` 與
  `settlement_currency`，用於 Deribit 這類 venue。
- `BinaryOption`：具有 `expiration_ns` 與 `outcome`／`description`，但沒有
  `strike_price`、`option_kind` 或 `underlying`。

## 訂閱 greeks

Deribit、Bybit 與 OKX 這類 venue 在其選擇權市場旁發布即時 greeks。Nautilus 提供兩種訂閱層級：

- **逐金融商品（instrument）greeks**：訂閱個別選擇權契約。
- **選擇權鏈切片**：訂閱整個選擇權系列的彙總視圖。

### 逐金融商品（instrument）greeks

從 actor 或 strategy 訂閱單一選擇權契約由 venue 提供的 greeks：

```python
from nautilus_trader.model.identifiers import ClientId

client_id = ClientId("DERIBIT")
self.subscribe_option_greeks(instrument_id, client_id=client_id)
```

實作 `on_option_greeks` 處理器（handler）來處理送達的更新：

```python
def on_option_greeks(self, greeks) -> None:
    self.log.info(
        f"{greeks.instrument_id}: "
        f"delta={greeks.delta:.4f} gamma={greeks.gamma:.6f} "
        f"vega={greeks.vega:.4f} theta={greeks.theta:.4f} "
        f"mark_iv={greeks.mark_iv} underlying={greeks.underlying_price}"
    )
```

停止接收更新：

```python
self.unsubscribe_option_greeks(instrument_id, client_id=client_id)
```

### 選擇權鏈訂閱

選擇權鏈訂閱將一個選擇權系列中所有履約價（strike）的報價與 greeks 彙總為 `OptionChainSlice` 快照。`DataEngine` 為每個系列建立一個 Rust `OptionChainManager` 並持有其生命週期：建立 manager、路由送入的資料、執行快照計時器，以及排出 wire 訂閱變更。

```python
from nautilus_trader.model import OptionSeriesId
from nautilus_trader.model import StrikeRange

series_id = OptionSeriesId(...)  # venue, underlying, settlement currency, expiry

# Subscribe to 5 strikes above and below ATM, snapshot every 1000ms
strike_range = StrikeRange.atm_relative(strikes_above=5, strikes_below=5)
self.subscribe_option_chain(
    series_id,
    strike_range=strike_range,
    snapshot_interval_ms=1000,
)
```

實作 `on_option_chain` 處理器（handler）來處理快照：

```python
def on_option_chain(self, chain) -> None:
    for strike in chain.strikes():
        call = chain.get_call(strike)
        put = chain.get_put(strike)
        if call and call.greeks:
            self.log.info(f"Call {strike}: delta={call.greeks.delta:.4f}")
```

### 履約價（strike）範圍篩選

`StrikeRange` 控制選擇權鏈訂閱中哪些履約價（strike）處於活躍：

| 變體         | 說明                                            | 範例                             |
| ------------ | ----------------------------------------------- | -------------------------------- |
| `Fixed`      | 訂閱一組明確的履約價（strike）。                | `StrikeRange.fixed([...])`       |
| `AtmRelative` | ATM 履約價（strike）上方 N 個、下方 N 個履約價（strike）。 | `StrikeRange.atm_relative(5, 5)` |
| `AtmPercent` | ATM 周圍一定百分比區間內的所有履約價（strike）。 | `StrikeRange.atm_percent(0.10)`  |
| `Delta`      | 買權或賣權 delta 接近目標值的履約價（strike）。  | `StrikeRange.delta(0.25, 0.05)`  |

對以 ATM 為基準的變體，訂閱會延後至 ATM 價格確定為止。ATM 由 venue 提供之 `OptionGreeks` 更新（`underlying_price` 欄位）中內嵌的遠期價格（forward price）推導，也可由經 HTTP 取得的初始遠期價格（forward price）作為種子，讓 live WebSocket tick 抵達前就能即時啟動程序。當 ATM 移動時，活躍的履約價（strike）集合會自動再平衡。

`Delta` 由 venue 提供的 greeks 解析：當某履約價（strike）的買權或賣權 delta 大小（買權為正、賣權為負，以絕對值比較）落在 `target` 的容差（tolerance）內時，該履約價（strike）為活躍。典型的價外目標如 `0.25` 會在 ATM 兩側各選出一個履約價（strike）。在 ATM／遠期價格（forward price）已知之前，`Delta` 與其他以 ATM 為基準的範圍一樣延後。ATM 已知後，若沒有活躍履約價（strike）的 greeks 落在區間內（包括任何 greeks 抵達之前），`Delta` 會退回 ATM 兩側各五個履約價（strike）的 ATM 相對窗口。從後備窗口切換到選定的 delta 履約價（strike）之前，彙總器會等到後備窗口的每一腿都有 greeks，以免早期的部分更新丟失鄰近的履約價（strike）。

### 快照模式 vs. 原始模式

`snapshot_interval_ms` 參數控制發布行為：

- **快照模式**（`snapshot_interval_ms=1000`）：報價與 greeks 累積在緩衝區，並依計時器
  發布為 `OptionChainSlice`。適合週期性投資組合（portfolio）再平衡或 UI 顯示。
- **原始模式**（`snapshot_interval_ms=None`）：活躍金融商品（instrument）的每筆報價
  或 greeks 更新立即發布一個切片。適合對個別更新快速反應、延遲敏感的 strategy。

## 選擇權鏈回測（backtesting）

選擇權鏈回測使用與 live 訂閱相同的 `OptionChainManager` 與 `OptionChainAggregator` 路徑。前提是 Nautilus Parquet catalog 已含該鏈所需的選擇權金融商品（instrument）與逐金融商品（instrument）資料：

- 每個選擇權契約的 `QuoteTick` 記錄，承載重放的最佳買價與賣價。
- 每個選擇權契約的 `OptionGreeks` 記錄，承載 delta、隱含波動率（implied volatility）、
  慣例，以及作為 ATM 種子的 `underlying_price`。
- 對應相同金融商品（instrument）ID 的 `CryptoOption` 或 `OptionContract` 金融商品（instrument）。

當選擇權訂簿快照或報價寫入為 `QuoteTick`、且 `option_summary` 訊息寫入為 `OptionGreeks` 時，Tardis 重放即滿足此契約。

> The backtest does not download or request missing catalog data during the run.

回測執行期間不會下載或請求缺少的 catalog 資料。

為系列中的選擇權金融商品（instrument）配置同時含兩種資料流的 `BacktestNode` 回測：

```python
data = [
    BacktestDataConfig(
        data_type="QuoteTick",
        catalog_path="/path/to/catalog",
        instrument_ids=option_instrument_ids,
    ),
    BacktestDataConfig(
        data_type="OptionGreeks",
        catalog_path="/path/to/catalog",
        instrument_ids=option_instrument_ids,
    ),
]
```

然後從 strategy 訂閱：

```python
strike_range = StrikeRange.delta(0.25, 0.05)
self.subscribe_option_chain(
    series_id,
    strike_range=strike_range,
    snapshot_interval_ms=1000,
)
```

原始模式使用 `snapshot_interval_ms=None`：活躍金融商品（instrument）的每筆報價或 greeks 更新後立即發布一個切片。使用整數間隔可得到稀疏快照：稀疏模式為每個金融商品（instrument）累積最新 BBO 與 greeks，並依計時器節奏發布選擇權鏈，降低大型鏈的事件量。

每個 `OptionChainSlice` 依金融商品（instrument）聯結最新 BBO 與 greeks，再按履約價（strike）與選擇權種類分組。報價可能先於 greeks 抵達，greeks 也可能先於報價；彙總器保存最新狀態，兩者皆可用時一併附上。`OptionGreeks` 中的 `underlying_price` 驅動 ATM 偵測。

篩選可發生在訂閱範圍內，也可以在 strategy 內部進行：

- 價內外（moneyness）：使用 `StrikeRange.atm_relative(...)` 或 `StrikeRange.atm_percent(...)`。
- Delta：使用 `StrikeRange.delta(target, tolerance)`，或在 `on_option_chain` 中檢視
  `entry.greeks.delta`。
- 履約價（strike）：使用 `StrikeRange.fixed([...])`，或讀取 `chain.get_call(strike)` 與
  `chain.get_put(strike)`。

> Matching is quote-driven for options. Market orders and marketable limits fill as takers against
> the opposing replayed BBO.

選擇權的撮合由報價驅動：市價委託（market order）與可立即撮合的限價委託（limit order）以 taker 身分對反向的重放 BBO 成交（fill）。被動限價委託（limit order）掛在模擬訂簿上，當後續 BBO 更新穿越限價時，可以 maker 身分成交（fill）。此模型不為選擇權模擬 L2 佇列位置（queue position）。

結構性選擇權手續費模型配置在模擬 venue 上，不從 venue 名稱推斷：

```python
from decimal import Decimal

from nautilus_trader.execution import CappedOptionFeeModel
from nautilus_trader.execution import TieredNotionalOptionFeeModel

deribit_like = CappedOptionFeeModel(
    maker_rate=Decimal("0.0003"),
    taker_rate=Decimal("0.0003"),
)
okx_like = TieredNotionalOptionFeeModel(
    maker_rate=Decimal("0.0002"),
    taker_rate=Decimal("0.0005"),
)
```

在 `BacktestVenueConfig` 上以 `fee_model` 傳入其中一個物件。Rust 介面（surface）使用 `FeeModelAny::CappedOption(CappedOptionFeeModel::new(...))` 與 `FeeModelAny::TieredNotionalOption(TieredNotionalOptionFeeModel::new(...))`。

參見 `examples/backtest/tardis_option_chain.py` 與 `crates/backtest/examples/` 中的 Rust 範例 `tardis-option-chain`。

## 選擇權鏈架構

選擇權鏈系統是事件驅動（event-driven）的，並以每系列隔離為核心建造。`DataEngine` 為每個已訂閱的選擇權系列建立一個 Rust `OptionChainManager`。該 manager 包裝 `OptionChainAggregator` 與 `AtmTracker`，註冊訊息匯流排（message bus）處理器（handler），發布快照，並將 wire 訂閱變更排入佇列供引擎排出。

```mermaid
flowchart TD
    subgraph DataEngine
        DE[DataEngine]
    end

    subgraph "OptionChainManager (per series)"
        MGR[OptionChainManager]
        AGG[OptionChainAggregator]
        ATM[AtmTracker]
        TMR[SnapshotTimer]
    end

    DC[DataClient] -- QuoteTick --> DE
    DC -- OptionGreeks --> DE
    DE -- "handle_quote()" --> MGR
    DE -- "handle_greeks()" --> MGR
    MGR --> AGG
    MGR --> ATM
    ATM -- "forward price" --> AGG
    TMR -- "timer tick" --> MGR
    MGR -- "OptionChainSlice" --> MB((MessageBus))
    MB -- "on_option_chain" --> S[DataActor / Strategy]
    DE -- "sub/unsub" --> DC
```

### 元件職責

#### DataEngine

為每個活躍的 `OptionSeriesId` 持有一個 `OptionChainManager`。收到 `SubscribeOptionChain` 時，它從快取解析金融商品（instrument）、為以 ATM 為基準的範圍請求遠期價格（forward price）、建立 manager、向資料客戶端訂閱活躍金融商品（instrument），並設置快照計時器。每次計時器觸發時，manager 檢查是否需要再平衡、發布快照，並將任何 wire 訂閱變更排入佇列供引擎排出。收到 `UnsubscribeOptionChain` 或所有金融商品（instrument）到期時，它會清理（teardown）manager、取消計時器，並退訂 wire 層級 feed。

#### OptionChainManager

圍繞 `OptionChainAggregator` 與 `AtmTracker` 的每系列 Rust manager。`DataEngine` 透過 `handle_quote()` 與 `handle_greeks()` 餵入市場資料。快照模式下，計時器回呼（callback）呼叫 `publish_slice()`；原始模式下，活躍金融商品（instrument）的每筆報價或 greeks 更新立即呼叫 `publish_slice()`。manager 會在第一個 ATM 價格出現時，於內部完成活躍金融商品（instrument）集合的啟動程序。

#### OptionChainAggregator

使用 keep-latest 語意將報價與 greeks 累積到買權／賣權緩衝區。自上次快照以來未更新的金融商品（instrument）仍會納入。在某金融商品（instrument）任何報價之前抵達的 greeks 會先保存在 `pending_greeks` 緩衝區，待第一筆報價抵達時附上。每次呼叫 `snapshot()` 時，彙總器產生一個不可變的 `OptionChainSlice`。

#### AtmTracker

從送入之 `OptionGreeks` 事件（該到期日的 venue 端遠期價格（forward price））的 `underlying_price` 欄位，以響應式方式推導 ATM 價格。它可由 HTTP 遠期價格（forward price）回應預先播種，不必等待 WebSocket tick 即可即時啟動程序。

### 啟動程序與再平衡

對以 ATM 為基準的履約價（strike）範圍（`AtmRelative`、`AtmPercent`），活躍金融商品（instrument）集合在 ATM 價格已知之前無法確定。啟動程序有兩條路徑：

**即時啟動程序（遠期價格（forward price）可用）：**

1. `DataEngine` 收到 `SubscribeOptionChain`，從快取解析該系列的所有金融商品（instrument），
   並向資料客戶端請求遠期價格（forward price）。
2. 遠期價格（forward price）回應抵達時，引擎建立 manager 並預先播種 ATM 價格。manager
   在建構期間計算活躍履約價（strike）集合。
3. 引擎立即訂閱活躍金融商品（instrument）。

**延後啟動程序（無遠期價格（forward price））：**

1. 同上，但回應中找不到相符的遠期價格（forward price）。
2. 引擎建立 manager 時沒有初始 ATM 價格。活躍集合為空，且不為鏈建立任何 wire 訂閱。
3. 啟動程序依賴已從其他訂閱流入的相關 greeks 資料（例如逐金融商品（instrument）的
   `subscribe_option_greeks` 呼叫）。當引擎透過 `handle_greeks()` 餵入帶有
   `underlying_price` 的 `OptionGreeks` 事件時，manager 會啟動活躍金融商品（instrument）
   集合、註冊訊息匯流排（message bus）處理器（handler），並將新的 wire 訂閱排入佇列
   供引擎排出。

啟動完成後，彙總器會監控 ATM 漂移（drift）。每次快照計時器觸發時，manager 呼叫彙總器的 `check_rebalance()`，由它回傳要新增或移除的金融商品（instrument）。

> A hysteresis threshold and cooldown period prevent thrashing near strike boundaries.

遲滯（hysteresis）門檻與冷卻期（cooldown）可防止在履約價（strike）邊界附近反覆震盪。

## OptionGreeks 資料型別

`OptionGreeks` 承載單一選擇權契約由 venue 提供的敏感度與隱含波動率（implied volatility）：

| 欄位               | 型別               | 說明                                  |
| ------------------ | ------------------ | ------------------------------------- |
| `instrument_id`    | `InstrumentId`     | 此 greeks 適用的選擇權契約。         |
| `convention`       | `GreeksConvention` | 這些 greeks 的計價單位（numeraire）慣例。 |
| `delta`            | `float`            | 選擇權價格對每單位標的的變化率。      |
| `gamma`            | `float`            | delta 對每單位標的的變化率。          |
| `vega`             | `float`            | venue 回報的 vega。                   |
| `theta`            | `float`            | venue 回報的 theta。                  |
| `rho`              | `float`            | venue 回報的 rho；預設為零。          |
| `mark_iv`          | `float` or None    | 標記隱含波動率（implied volatility）。 |
| `bid_iv`           | `float` or None    | 買價隱含波動率（implied volatility）。 |
| `ask_iv`           | `float` or None    | 賣價隱含波動率（implied volatility）。 |
| `underlying_price` | `float` or None    | 計算當時的標的價格。                  |
| `open_interest`    | `float` or None    | 該契約的未平倉量（open interest）。   |
| `ts_event`         | `int`              | 事件的 UNIX 時間戳（奈秒）。          |
| `ts_init`          | `int`              | 初始化時的 UNIX 時間戳（奈秒）。      |

## OptionChainSlice 資料型別

`OptionChainSlice` 是整個選擇權系列在某一時間點的快照。

屬性：

| 屬性        | 型別             | 說明                            |
| ----------- | ---------------- | ------------------------------- |
| `series_id` | `OptionSeriesId` | 選擇權系列識別碼。              |
| `atm_strike` | `Price` or None  | 目前的 ATM 履約價（strike）（若已確定）。 |
| `ts_event`  | `int`            | UNIX 時間戳（奈秒）。           |
| `ts_init`   | `int`            | UNIX 時間戳（奈秒）。           |

買權與賣權資料透過方法存取，而非直接屬性。這些方法回傳的每個 `OptionStrikeData` 含該履約價（strike）的一個 `quote`（`QuoteTick`）與可選的 `greeks`（`OptionGreeks`）。

方法：

- `strikes()`：鏈中所有不重複的履約價（strike）。
- `strike_count()`、`call_count()`、`put_count()`：各類數量。
- `get_call(strike)`、`get_put(strike)`：完整的 `OptionStrikeData`。
- `get_call_greeks(strike)`、`get_put_greeks(strike)`：僅 greeks。
- `get_call_quote(strike)`、`get_put_quote(strike)`：僅報價。
- `is_empty()`：鏈沒有資料時為 true。

## adapter 支援

下列 adapter 目前支援選擇權 greeks 訂閱：

| adapter   | 逐金融商品（instrument）greeks | 選擇權鏈  |
| --------- | :----------------------------: | :-------: |
| Deribit   | ✓                              | ✓         |
| Bybit     | ✓                              | ✓         |
| OKX       | ✓                              | -         |

## 相關指南

- [Greeks](../../../docs/concepts/greeks.md)：本地 greeks 計算與投資組合（portfolio）風險管理。
- [Data](../../../docs/concepts/data/)：內建資料型別與訂閱模型。
- [Actors](../../../docs/concepts/actors.md)：訂閱與處理器（handler）參考表。

## 譯註

- 本頁 Python 範例含一處 v1 風格深 import（`from nautilus_trader.model.identifiers import ClientId`）；程式碼塊依慣例原樣保留，v2 對應的頂層寫法為 `from nautilus_trader.model import ClientId`。其餘範例皆為 `nautilus_trader.<module>` 頂層 import。
- ATM 依微結構慣例保留英文（at-the-money，價平）；「價內／價外（in-/out-of-the-money）」與「價內外（moneyness）」自然化，其中 moneyness 首現括注一次。
- 「遲滯（hysteresis）」為本頁新引入詞，尚未登錄 glossary（建議見翻譯報告）。
- greeks 為 A 類保留英文；delta／gamma／vega／theta／rho 等單一 greek 名與 `vanna`／`volga`／`charm` 同為社群慣用英文，不另中譯。
