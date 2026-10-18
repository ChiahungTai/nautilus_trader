# 配置（Configuration）

> 原文：[docs/concepts/configuration.md](../../../docs/concepts/configuration.md) · 最後對齊 `55c0e82053` · EN blob: `0923988e94691df782e0ff14eb80170d5da2fa21`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁說明 NautilusTrader 的型別化配置物件體系：data client、execution client、引擎與 strategy 的元件配置（如 `DataEngineConfig`、`LiveExecutionEngineConfig`，乃至節點層的 `LiveNodeConfig` 與日誌的 `LoggerConfig`）如何層層組合，以及 Python（PyO3 包裝器（wrapper））與 Rust（bon builder／serde）兩側的建構語義差異——預設值來源、`Option<T>` 欄位語義、未知欄位處理，以及 `Type::default()` 與 builder 兩條路徑的分歧。讀完能判斷「省略參數」在 Python 與 Rust 各自代表什麼，避免把一側的嚴格度推論到另一側。

## 正文

NautilusTrader 對 data client、execution client、引擎與 strategy 使用型別化配置物件。較高層的配置會組合這些元件配置。例如，`LiveNodeConfig` 持有節點核心元件的設定。adapter client 透過 `LiveNode.builder(...)` 註冊。當能力或憑證不同時，adapter 會保持分離的 data 與 execution client 配置。

## 設計原則

### 具體欄位承載已解析的值

Rust 配置欄位在元件需要已解析的設定時，通常承載具體值。例如，adapter 的逾時、重試次數、退避延遲與心跳間隔，常使用 `u64` 或 `u32` 這類單純型別。建構會在元件啟動之前解析這些欄位，因此下游程式碼可直接取用，無需重複套用預設邏輯。

### Option 語義依欄位而定

在儲存於記憶體的 Rust 配置中，`Option<T>` 包含 `Some(value)` 或 `None`。儲存的值並不記錄呼叫端是否省略了某個輸入。元件可以將 `None` 詮釋為停用某功能、讓回看窗口保持無界、退回執行環境，或套用內部預設。**欄位的文件定義其含義**。

> This distinction makes config semantics visible in the type. A plain `u64` always has a value, while
> the code consuming an `Option<u64>` handles the absent case.

這個區分讓配置語義在型別上顯而易見：單純的 `u64` 永遠有值，而消費 `Option<u64>` 的程式碼必須處理值缺席的情況。

### 預設值依型別而定

Rust 配置型別透過 `#[builder(default = value)]` 註解、自訂的 `Default` 實作，或兩者並用來定義預設值。PyO3 建構子通常會從 Rust 的 `Default` 實作解析被省略的具體參數，而不是維護另一套 Python 預設值。

配置 struct 上的容器層級 `#[serde(default)]`，會以該配置自身的 `Default` 實作填補遺失的序列化欄位。欄位層級的 `#[serde(default)]` 則改用欄位型別的預設，除非該屬性另外指名了一個函式。

`Type::default()` 與 `Type::builder().build()` 是兩條分離的建構路徑。自訂的 `Default` 實作可以將部分建構工作交給 builder，但這依型別而定。

> Do not assume that the two paths are interchangeable unless the implementation or documentation
> guarantees it.

除非實作或文件明確保證，否則不要假設這兩條路徑可以互換。

### 未知欄位的處理取決於建構路徑

Rust 反序列化與 Python 建構子綁定，各自獨立強制未知欄位：

- **Rust**：例如 `BybitDataClientConfig` 使用 `#[serde(deny_unknown_fields)]`，會拒絕多餘的序列化鍵；沒有該屬性的 Rust 型別則可能接受它們。
- **Python**：固定的 Python 配置建構子對不支援的關鍵字引發 `TypeError`。`DataActorConfig`、`StrategyConfig` 與 `ExecutionAlgorithmConfig` 則接受 Python 子類別的額外關鍵字。

> Do not infer one construction path's strictness from another.

不要從一條建構路徑的嚴格度，推論另一條的嚴格度。

## Python 配置

核心配置型別從 `nautilus_trader.config` 匯入。adapter 配置則從該 adapter 的公開模組匯入，例如 `nautilus_trader.adapters.bybit`。

多數 runtime 配置類別是 Rust 配置 struct 的 PyO3 包裝器（wrapper）。在 Python 建構子中，省略一個簽名預設為 `None` 的參數，等同於明確傳入 `None`。包裝器（wrapper）接著依欄位而定，選用 Rust 預設、或保留缺席的可選值。請查閱欄位文件，而不是從 Python 註記推論其行為。

屬性會暴露選定的配置值。持有秘密的配置可以省略其值，或只暴露存在性檢查。在顯示或記錄任何配置之前，先查閱該配置的 API。

可變性依型別而定：許多配置只暴露唯讀 getter，而可擴充的元件配置與部分 adapter 配置會暴露有文件記載的 setter。`DataActorConfig`、`StrategyConfig` 與 `ExecutionAlgorithmConfig` 也為 Python 子類別接受額外欄位。Python 自有的分析配置則保留其文件所述的 dataclass 行為。

```python
from nautilus_trader.adapters.bybit import BybitDataClientConfig

omitted = BybitDataClientConfig()
explicit_none = BybitDataClientConfig(
    http_timeout_secs=None,
    base_url_http=None,
)
assert omitted.http_timeout_secs == explicit_none.http_timeout_secs == 60
assert omitted.base_url_http is explicit_none.base_url_http is None

# Override the timeout
config = BybitDataClientConfig(http_timeout_secs=30)

# Read the resolved value
assert config.http_timeout_secs == 30
```

> When a wrapper maps `None` to a non-`None` Rust default, Python cannot use that parameter to store Rust
> `None`.

當包裝器（wrapper）把 `None` 映射到非 `None` 的 Rust 預設時，Python 就無法透過該參數表達 Rust 的 `None`。例如，對 `BybitDataClientConfig` 傳入 `instrument_status_poll_secs=None` 會保留 60 秒的預設。Rust 呼叫端則可以將 `instrument_poll_interval_secs` 設為 `None`，停用定期的金融商品（instrument）與狀態輪詢。

## Rust 配置

許多 Rust 配置 struct 衍生 [`bon::Builder`](https://bon-rs.com)，產生型別安全的 builder，並對必要欄位做編譯期檢查。宣告了 builder 預設的欄位，可以在 builder 上省略。

請使用該配置型別文件所載的建構風格。以 `DataEngineConfig` 為例，下面的 builder 與 struct 更新兩種形式，都會啟用 delta 緩衝，並保留其他欄位的宣告預設：

```rust
use nautilus_data::engine::config::DataEngineConfig;

let with_builder = DataEngineConfig::builder()
    .buffer_deltas(true)
    .build();

let with_struct_update = DataEngineConfig {
    buffer_deltas: true,
    ..Default::default()
};
```

不需要覆寫任何欄位時，使用 `DataEngineConfig::default()`。

## adapter 配置欄位

相同的名稱會在各 adapter 配置間反覆出現，但其型別與預設取決於 adapter 與 client。例如，`BybitDataClientConfig` 定義下列欄位。`Default` 欄顯示來自 `BybitDataClientConfig::default()` 的值：

| Rust 欄位                       | Rust 型別    | 預設       | 用途                                |
| ------------------------------- | ------------ | ---------- | ----------------------------------- |
| `http_timeout_secs`             | `u64`        | `60`       | REST 請求逾時。                     |
| `max_retries`                   | `u32`        | `3`        | 最大重試次數。                      |
| `retry_delay_initial_ms`        | `u64`        | `1_000`    | 初始退避延遲。                      |
| `retry_delay_max_ms`            | `u64`        | `10_000`   | 最大退避延遲。                      |
| `heartbeat_interval_secs`       | `u64`        | `20`       | WebSocket keepalive 間隔。          |
| `recv_window_ms`                | `u64`        | `5_000`    | 簽署請求的到期窗口。                |
| `instrument_poll_interval_secs` | `Option<u64>` | `Some(60)` | 金融商品（instrument）與狀態輪詢。  |

Python 將 `instrument_poll_interval_secs` 暴露為 `instrument_status_poll_secs`。

`BybitDataClientConfig::builder().build()` 則會將 `instrument_poll_interval_secs` 留為 `None`，也就是停用定期的金融商品（instrument）與狀態輪詢。這是型別的 **`Default` 路徑與 builder 路徑有所分歧**的一個實例。

速率限制、輪詢間隔與保證金模式等 adapter 專屬欄位，記錄於[整合指南](../../../docs/integrations/index.md)。

## 引擎配置

引擎配置採用相同的型別化欄位做法。在 `LiveExecutionEngineConfig` 中，`reconciliation`、`inflight_check_interval_ms` 與 `open_check_threshold_ms` 等欄位有具體預設：

| 欄位                         | 預設     | 用途                                                       |
| ---------------------------- | -------- | ---------------------------------------------------------- |
| `reconciliation`             | `True`   | 啟動時執行對帳（reconciliation）。                          |
| `inflight_check_interval_ms` | `2_000`  | 檢查在途（in-flight）委託（order）是否超過門檻。            |
| `open_check_threshold_ms`    | `5_000`  | 對未成交（fill）委託（open order）差異採取行動前的等待時間。        |

`open_check_interval_secs` 與 `position_check_interval_secs` 這類可選欄位，會啟用或停用各自的定期檢查：

```python
from nautilus_trader.config import LiveExecutionEngineConfig

config = LiveExecutionEngineConfig(
    open_check_interval_secs=30.0,  # Enable open order polling
    open_check_lookback_mins=60,  # Look back 60 minutes
)

assert config.open_check_interval_secs == 30.0
assert config.open_check_lookback_mins == 60
assert config.position_check_interval_secs is None  # Disabled by default
```

啟動之後，只要 execution client 可用，此配置便會每 30 秒排程一次未成交（fill）委託（open order）回報請求，且每次請求僅涵蓋前 60 分鐘。它不會排程定期的部位（position）回報請求。所提供的定期間隔必須是正值、有限、且至少一奈秒的數值。

獨立的 `reconciliation` 欄位啟用啟動時的對帳（reconciliation），預設為 `True`。各間隔欄位則獨立控制定期檢查。啟用啟動對帳（reconciliation）時，`reconciliation_startup_delay_secs` 另會延後啟動之後的第一次定期檢查。此延遲必須是有限值，且落在 [0, 86400] 秒的範圍內。

完整的 live 引擎選項，見 [ExecutionEngine 配置](../../../docs/how_to/configure_live_trading.md#executionengine-configuration)。

## 譯註

- 本頁「配置」對應 config／configuration（C 類自然化），與 glossary 中 B 詞「配置（allocation）」（allocator 家族）同形不同義——本頁無 allocation 語境，機械 gate 對該碰撞詞為 advisory 跳過。
- 「`Default` 路徑 vs builder 路徑」的分歧是本頁最容易踩的坑：同一欄位（如 `instrument_poll_interval_secs`）經 `::default()` 得 `Some(60)`、經 `builder().build()` 得 `None`；Python 端的 `None` 也不一定落到 Rust `None`（可能被映射回預設值）。
- `LiveExecEngineConfig` 已於上游改名為 `LiveExecutionEngineConfig`（本頁 prose、import 與建構子呼叫三處同步）；`reconciliation_startup_delay_secs` 的延遲另受「有限且 [0, 86400] 秒」約束，與各定期檢查間隔的「正值、有限、至少一奈秒」為兩組各自獨立的界限。
- 表格中的 `True`／`None` 等預設值按原文保留 Python 常數大小寫。
- 本頁 Python 範例皆為 `nautilus_trader.config`／`nautilus_trader.adapters.bybit` 頂層 import，經查無 `nautilus_trader.(model|common).` 深 import 的 v1 殘留。
