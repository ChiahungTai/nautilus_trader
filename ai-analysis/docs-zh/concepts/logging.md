# 日誌（Logging）

> 原文：[docs/concepts/logging.md](../../../docs/concepts/logging.md) · 最後對齊 `55c0e82053` · EN blob: `e38c47cbbd38caa1ad326b7c100b6b22ef8bdb1d`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 日誌體系的完整指南：以 Rust 實作、經 `log` crate 門面（facade）標準化的日誌子系統——核心 logger 在獨立執行緒運行，經 MPSC channel 接收訊息，讓日誌輸出 I/O 離開呼叫執行緒（訊息引數仍在事件排入佇列前於呼叫執行緒格式化）。內容依序涵蓋架構與輸出路徑、`LoggerConfig` 配置面（stdout／檔案等級、日誌檔輪替與命名慣例、元件過濾）、`NAUTILUS_LOG` 環境變數與模組路徑過濾（僅 Rust）、Python 回呼（callback）例外的記錄行為與錯誤後關閉（`shutdown_on_error`）、直接使用 logger 與 `LogGuard` 的參考計數生命週期，以及外部 Rust 程式庫的 tracing subscriber 與 Windows 關閉行為。系統全貌見 [Architecture](../../../docs/concepts/architecture.md)。

## 正文

平台為回測（backtesting）與即時交易（live trading）提供以 Rust 實作的日誌，經由標準 `log` crate
門面（facade）。

核心 logger 在獨立執行緒中運行，使用多生產者單消費者（MPSC）channel 接收日誌訊息。這讓日誌輸出的
I/O 離開呼叫執行緒；但訊息引數在事件排入佇列前，仍在呼叫執行緒上格式化。

> The core logger operates in a separate thread and uses a multi-producer single-consumer (MPSC)
> channel to receive log messages. This moves log output I/O off the calling thread. Message
> arguments are still formatted on the calling thread before the event is queued.

日誌輸出可配置，支援：

- **stdout/stderr 寫入器**——輸出到主控台
- **檔案寫入器**——日誌的持久儲存

:::tip
可以整合 [Vector](https://github.com/vectordotdev/vector) 這類基礎設施，收集並聚合系統內的事件。
:::

## 架構

日誌子系統從多個來源擷取事件，經 MPSC channel 路由到專屬的日誌執行緒：

```mermaid
flowchart TB
    subgraph Sources["Log Sources"]
        PY["Python Logger"]
        NAUT["Nautilus Rust Components"]
        LOG["External Rust Libraries<br/>(using log crate)<br/>rustls, etc."]
    end

    subgraph Filtering["Filtering"]
        LF["stdout_level / fileout_level<br/>(LoggerConfig)"]
    end

    subgraph Logger["Nautilus Logger"]
        NL["Logger<br/>(implements log::Log)"]
    end

    subgraph Channel["MPSC Channel"]
        TX["Sender (tx)"]
        RX["Receiver (rx)"]
    end

    subgraph Thread["Logging Thread"]
        LT["Log Writer"]
    end

    subgraph Output["Output"]
        STDOUT["stdout/stderr"]
        FILE["Log Files"]
    end

    PY --> NL
    NAUT --> NL
    LOG --> LF --> NL

    NL --> TX --> RX --> LT
    LT --> STDOUT
    LT --> FILE

    subgraph Tracing["Tracing Subscriber (optional)"]
        TRACE["External Rust Libraries<br/>(using tracing crate)<br/>hyper_util, h2, tokio, etc."]
        EF["RUST_LOG<br/>(EnvFilter)"]
        FMT["fmt::Layer"]
    end

    TRACE --> EF --> FMT --> STDOUT
```

- **Python 與 Nautilus 元件**：直接透過 Nautilus Logger 記錄。
- **外部 `log` crate 使用者**：由 `LoggerConfig` 中的 `stdout_level`／`fileout_level` 過濾。
- **外部 `tracing` crate 使用者**：啟用後，輸出直接走 stdout（與 Nautilus 日誌分離），由 `RUST_LOG` 環境變數過濾。
- **日誌執行緒**：NautilusTrader 將所有日誌事件經由 MPSC channel 送往專屬執行緒，因此日誌的 I/O 操作不會阻塞主執行緒。

## 配置

日誌可透過 import `LoggerConfig` 物件來配置。預設情況下，`INFO` `LogLevel` 及以上的日誌事件會寫入
stdout/stderr。

支援的日誌等級如下：

- `OFF`——停用日誌。
- `TRACE`——最詳細的等級。
- `DEBUG`——詳細的診斷資訊。
- `INFO`——一般運作訊息。
- `WARNING`——不影響運作的潛在問題。
- `ERROR`——可能影響功能的錯誤。

進一步細節見 `LoggerConfig` [API Reference](https://nautilustrader.io/docs/python-api-latest/common.html#nautilus_trader.common.LoggerConfig)。

日誌可透過以下方式配置：

- stdout/stderr 的最低 `LogLevel`。
- 日誌檔的最低 `LogLevel`。
- 日誌檔輪替前的最大大小。
- 輪替時保留的最大備份日誌檔數。
- 以日期或時間戳組成的自動日誌檔命名，或自訂日誌檔名。
- 寫入日誌檔的目錄。
- 純文字或 JSON 日誌檔格式。
- 依日誌等級過濾個別元件。
- 日誌行中的 ANSI 顏色。
- 完全繞過日誌。
- 初始化時將 Rust 配置印到 stdout。
- 啟動時截斷既有日誌檔（`clear_log_file`）。

### 標準輸出日誌

日誌訊息經 stdout/stderr 寫入器輸出到主控台。以 `stdout_level` 設定最低等級。

### 檔案日誌

日誌檔預設寫入當前工作目錄。命名與輪替行為由配置控制。

以 `FileWriterConfig.directory` 與 `FileWriterConfig.file_name` 設定日誌目錄與自訂檔案主檔名。

:::warning
啟用檔案日誌時，若日誌目錄無法建立或日誌檔無法開啟，日誌初始化會失敗。因此，日誌路徑無法使用的
節點不會啟動。從 `NAUTILUS_LOG` 惰性（lazy）初始化日誌的純 Rust 執行檔，則會回報該錯誤並僅以主控台
日誌繼續運行。
:::

日誌執行緒大約每 100 毫秒會把檔案緩衝沖刷到作業系統，但不同步到磁碟。因此，以 `tail` 追蹤的日誌檔
能保持最新。阻斷的主控台輸出可能延後沖刷，而行程突然結束仍可能遺失已緩衝或已排入日誌執行緒佇列的行。

**日誌檔格式**：

- `None`（預設）——副檔名 `.log` 的純文字格式。
- `"json"`——副檔名 `.jsonl` 的 JSON 格式，適合日誌聚合工具。

有關日誌檔命名慣例與輪替行為的詳細資訊，見下方[日誌檔案輪替](../../../docs/concepts/logging.md#log-file-rotation)與[日誌檔案命名慣例](../../../docs/concepts/logging.md#log-file-naming-convention)兩節。

#### 日誌檔案輪替

輪替行為取決於兩件事：是否設定大小上限，以及是否提供自訂檔名：

- **大小輪替**：
  - 將 `FileWriterConfig.file_rotate` 設為 `(max_file_size, max_backup_count)` 元組，例如
    `(100_000_000, 5)` 代表 100 MB 與五個備份檔。
  - 當寫入一筆日誌會使當前檔案超過此大小時，該檔案會被關閉並建立新檔。
  - 輪替檔名具有毫秒解析度。若輪替解析出的路徑與作用中路徑相同，日誌會繼續寫入該檔，可能短暫超過配置的大小上限。
- **日期輪替（僅預設命名）**：
  - 適用於 `file_rotate` 與 `file_name` 皆未設定的情況。
  - 在每次 UTC 日期變更（午夜）後的首次寫入時，logger 會關閉當前日誌檔並開始新檔。如此即每個 UTC 日一個檔案。
- **不輪替**：
  - 當 `file_name` 已設定而 `file_rotate` 未設定時，日誌持續附加到同一檔案。
  - 注意：大小輪替優先——若自訂名稱與大小上限同時提供，仍會輪替。
- **備份檔管理**：
  - `file_rotate` 的第二個值限制保留的輪替檔總數。
  - 超過此上限時，最舊的備份檔會被自動刪除。
  - 此上限僅適用於當前行程輪替所產生的檔案；早前執行輪替出的檔案不會被刪除。跨重啟的保留請使用 `logrotate` 這類外部工具。
- **輪替失敗**：
  - 若輪替失敗（例如無法開啟新檔），日誌會繼續寫入當前檔案，並在下一個大小或日期邊界重試輪替。

#### 日誌檔案命名慣例

預設命名慣例確保日誌檔唯一可辨識並帶有時間戳。格式取決於是否啟用檔案輪替：

**啟用檔案輪替**：

- **格式**：`{trader_id}_{%Y-%m-%d_%H%M%S-%3f}_{instance_id}.{log|jsonl}`
- **範例**：`TESTER-001_2025-04-09_210721-521_d7dc12c8-7008-4042-8ac4-017c3db0fc38.log`
- **組成**：
  - `{trader_id}`：交易者識別碼（如 `TESTER-001`）。
  - `{%Y-%m-%d_%H%M%S-%3f}`：毫秒解析度的 UTC 日期時間。
  - `{instance_id}`：唯一的實例識別碼。
  - `{log|jsonl}`：依格式設定的副檔名。

**無大小輪替（預設命名）**：

- **格式**：`{trader_id}_{%Y-%m-%d}_{instance_id}.{log|jsonl}`
- **範例**：`TESTER-001_2025-04-09_d7dc12c8-7008-4042-8ac4-017c3db0fc38.log`
- **組成**：
  - `{trader_id}`：交易者識別碼。
  - `{%Y-%m-%d}`：僅日期（YYYY-MM-DD）。
  - `{instance_id}`：唯一的實例識別碼。
  - `{log|jsonl}`：依格式設定的副檔名。
- **注意**：預設命名且無大小上限時，日誌於 UTC 午夜每日輪替。

**自訂命名**：

若設定了 `file_name`（如 `my_custom_log`）：

- 停用輪替：檔名會與所提供的一字不差（如 `my_custom_log.log`）。
- 啟用輪替：檔名會包含自訂名稱與時間戳（如 `my_custom_log_2025-04-09_210721-521.log`）。
- `file_name` 中的副檔名會被格式後綴取代，因此 `my_custom_log.log` 產生的檔名與 `my_custom_log` 相同。

### 元件日誌過濾

`component_levels` 參數為個別元件設定日誌等級。輸入值應為元件 ID 字串到日誌等級字串的字典：
`dict[str, str]`。

以下是包含上述部分選項的交易節點日誌配置範例：

```python
from nautilus_trader.common import LogLevel
from nautilus_trader.config import FileWriterConfig
from nautilus_trader.config import LoggerConfig
from nautilus_trader.config import LiveNodeConfig
from nautilus_trader.model import TraderId

config_node = LiveNodeConfig(
    trader_id=TraderId.from_str("TESTER-001"),
    logging=LoggerConfig(
        stdout_level=LogLevel.INFO,
        fileout_level=LogLevel.DEBUG,
        component_levels={"Portfolio": "INFO"},
        file_config=FileWriterConfig(file_format="json"),
    ),
)
```

回測可用 `BacktestEngineConfig` 取代 `LiveNodeConfig`，兩者提供相同選項。

### 環境變數配置

`NAUTILUS_LOG` 環境變數提供了另一種配置日誌的方式：以分號分隔的規格字串。這對純 Rust
執行檔，或想在不修改程式碼的情況下覆寫日誌設定時很有用。

```bash
export NAUTILUS_LOG="stdout=Info;fileout=Debug;RiskEngine=Error;is_colored"
```

**支援的鍵**：

| 鍵                   | 型別       | 說明                                    |
| -------------------- | ---------- | --------------------------------------- |
| `stdout`             | 日誌等級   | stdout 輸出的最高等級。                 |
| `fileout`            | 日誌等級   | 檔案輸出的最高等級。                    |
| `is_colored`         | 旗標       | 啟用 ANSI 顏色（預設：true）。          |
| `print_config`       | 旗標       | 啟動時將配置印到 stdout。               |
| `log_components_only`| 旗標       | 僅記錄有明確過濾器的元件。              |
| `<Component>`        | 日誌等級   | 元件專屬等級（精確匹配）。              |
| `<module::path>`     | 日誌等級   | 模組專屬等級（前綴匹配，僅 Rust）。     |

旗標只要出現在規格字串中即視為啟用（無需值）。日誌等級不分大小寫：`Off`、`Trace`、`Debug`、
`Info`、`Warn`、`Error`。

:::note
對純 Rust 執行檔，日誌子系統會在首次使用時惰性（lazy）初始化。設定 `NAUTILUS_LOG`
即可配置它，無需明確呼叫 `init_logging()`。
:::

### 僅元件日誌模式

當只想聚焦少數噪雜的系統時，啟用 `log_components_only` 可只記錄列於 `component_levels`
的元件之訊息。其他元件一律靜默，無論全域 stdout 或檔案等級為何。

範例（Python 配置）：

```python
logging = LoggerConfig(
    stdout_level=LogLevel.INFO,
    component_levels={
        "RiskEngine": "DEBUG",
        "Portfolio": "INFO",
    },
    log_components_only=True,
)
```

若透過環境變數以 Rust 規格字串配置，請將 `log_components_only` 與元件過濾器一併納入，例如：

```bash
export NAUTILUS_LOG="stdout=Info;log_components_only;RiskEngine=Debug;Portfolio=Info"
```

### 模組路徑過濾（僅 Rust）

使用 `NAUTILUS_LOG` 環境變數時，除了元件名稱，也可以用 Rust 模組路徑過濾。含 `::` 的鍵會被視為
前綴匹配的模組路徑過濾器；不含 `::` 的鍵則是精確匹配的元件過濾器。

```bash
# Filter all OKX adapter modules to Warn, but allow Debug for the websocket modules
export NAUTILUS_LOG="stdout=Info;nautilus_okx::=Warn;nautilus_okx::websocket=Debug"
```

最長匹配前綴優先。在上例中，`nautilus_okx::websocket::handler` 會使用 `Debug`
等級（前綴較長），而 `nautilus_okx::data` 會使用 `Warn`。

> The longest matching prefix takes precedence. In the example above,
> `nautilus_okx::websocket::handler` would use the `Debug` level (longer prefix), while
> `nautilus_okx::data` would use `Warn`.

:::tip
Rust 日誌巨集（macro）在未提供明確元件時會自動擷取模組路徑。這讓模組層級過濾能與標準日誌呼叫
一起運作。
:::

:::note
模組路徑過濾僅能透過 `NAUTILUS_LOG` 環境變數使用。Python 的 `component_levels`
配置僅使用元件名稱匹配。
:::

:::warning
若 `log_components_only=True`（或規格字串中出現 `log_components_only`）且 `component_levels`
為空，將不會有任何日誌訊息輸出到 stdout/stderr 或檔案。請至少加入一個元件過濾器，或停用僅元件
日誌模式。
:::

### 日誌顏色

ANSI 顏色代碼可提升日誌在終端機的可讀性。在不支援 ANSI 顏色渲染的環境（如某些雲端環境或文字
編輯器），這些顏色代碼可能不合適，因為它們會以原始文字的形式出現。

這類環境請設定 `LoggerConfig.is_colored=False`。

## Python 回呼（callback）例外

Python 回呼（callback）的錯誤會附上 traceback 與鏈結的例外（chained exceptions）。若 traceback
格式化失敗，回報會退回為例外型別與訊息。

Python strategy 與執行演算法（execution algorithm）的委託（order）與部位（position）回呼（callback）
以 `ERROR` 等級記錄失敗，並附上元件識別與回呼（callback）名稱。strategy 的市場退出（market exit）
回呼（callback）採用相同的回報方式。Python 的資料與計時器回呼（callback）錯誤同樣會以 `ERROR` 記錄；
這些記錄以發出事件的 Rust 模組作為其元件。

對這些事件回呼（callback）而言，例外會中斷該次 Python 呼叫。預設情況下，runtime 會繼續派發事件，且
不會回滾回呼（callback）在拋出例外前已完成的工作。

若想在錯誤後請求正常關閉，請在[回測引擎](../../../docs/concepts/backtesting/apis-and-runs.md#shutdown-on-error)
或 [live 節點](../../../docs/concepts/live.md#shutdown-on-error)配置中啟用 `shutdown_on_error`。該請求
會在 runtime 下一次檢查關閉時生效，而非中斷當前的事件派發。

## 直接使用 logger

可以直接使用 `Logger` 物件，且可在任何地方初始化（與 Python 內建 `logging` API 非常相似）。

若沒有會初始化 `NautilusKernel`（與日誌）的物件（如 `BacktestEngine` 或 `LiveNode`），可以用以下
方式啟用日誌：

```python
from nautilus_trader.common import init_logging
from nautilus_trader.common import Logger
from nautilus_trader.common import LogLevel
from nautilus_trader.core import UUID4
from nautilus_trader.model import TraderId

log_guard = init_logging(
    trader_id=TraderId.from_str("TESTER-001"),
    instance_id=UUID4(),
    level_stdout=LogLevel.INFO,
)
logger = Logger("MyLogger")
```

進一步細節見 [`init_logging` API Reference](https://nautilustrader.io/docs/python-api-latest/common.html)。

只要仍需直接記錄日誌，就**讓回傳的 `LogGuard` 保持存活**。日誌子系統最多支援 255 個並行 guard。

> **Keep the returned `LogGuard` alive** for as long as direct logging is needed. The logging
> subsystem supports up to 255 concurrent guards.

## LogGuard：管理日誌生命週期

`init_logging` 回傳一個 `LogGuard`，追蹤行程全域日誌子系統的一個使用者。`BacktestEngine` 與
`LiveNode` 內部持有自己的 guard，因此應用程式碼不需要從引擎或節點取得 guard。

### 參考計數實作

日誌系統使用參考計數追蹤作用中的 `LogGuard` 實例：

- **計數器遞增**：建立新的 `LogGuard` 時，原子計數器會遞增。
- **計數器遞減**：`LogGuard` 被 drop 時，計數器會遞減。
- **最後一個 guard**：計數器歸零時，待寫入的檔案日誌會被沖刷並同步。行程全域的日誌執行緒仍保持
  可用，供後續 guard 使用。
- **guard 上限**：系統最多支援 255 個並行 `LogGuard` 實例。嘗試建立更多時，`init_logging` 會拋出
  `ValueError`，引擎或節點的建立則會拋出 `RuntimeError`。

突然終止仍可能遺失緩衝中的日誌。請正常銷毀引擎與節點，並保留直接呼叫 `init_logging`
所回傳的 guard，直到應用程式不再需要日誌為止。

> Abrupt termination can still lose buffered logs. Dispose engines and nodes normally, and keep the
> guard returned by direct `init_logging` calls until the application no longer needs logging.

## 外部 Rust 程式庫的 tracing subscriber

使用 `tracing` crate 的外部 Rust crate，可透過啟用 tracing subscriber 顯示其日誌輸出。這對
外部相依套件的除錯，或整合編譯為獨立 PyO3 擴充功能的自訂 Rust 元件（如特徵萃取器或 adapter）
時很有用。

### 啟用 subscriber

直接初始化 tracing subscriber：

```python
from nautilus_trader.common import init_tracing

init_tracing()
```

### 以 RUST_LOG 過濾

`RUST_LOG` 環境變數控制要顯示哪些 tracing 事件：

```bash
# Show debug logs from your crate, warn and above from hyper
RUST_LOG=my_feature_extractor=debug,hyper=warn python my_script.py
```

若未設定 `RUST_LOG`，預設過濾等級為 `warn`。

### 運作原理

tracing subscriber 使用 `tracing-subscriber` 的 fmt layer 與自訂格式化器，直接輸出到
stdout。這與 Nautilus 日誌基礎設施是分開的——tracing 輸出採用與 Nautilus 對齊的格式與奈秒
時間戳。

tracing 輸出範例：

```
2026-01-24T05:51:42.809619000Z [DEBUG] hyper_util::client::legacy::connect::http: connecting to 104.18.5.240:443
2026-01-24T05:51:42.810543000Z [DEBUG] hyper_util::client::legacy::pool: pooling idle connection for ("https", api.example.com)
```

**與 Nautilus 日誌的差異**：

- tracing 輸出直接走 stdout，不經過 Nautilus 日誌執行緒。
- tracing 事件不會寫入 Nautilus 日誌檔。
- 過濾完全由 `RUST_LOG` 控制，與 `LoggerConfig` 無關。

對使用 `log` crate 的外部程式庫（如 `rustls`），其事件會經過 Nautilus logger，並由
`LoggerConfig` 中的 `stdout_level`／`fileout_level` 過濾。

:::tip
`RUST_LOG` 只影響使用 `tracing` 的 crate。對使用 `log` 的 crate，請透過 `LoggerConfig`
或 `NAUTILUS_LOG` 環境變數配置詳細程度（如 `NAUTILUS_LOG=stdout=Debug`）。
:::

:::note
tracing subscriber 每個行程只能初始化一次。第二次呼叫 `init_tracing()` 會拋出錯誤。
:::

## 平台特定考量

### Windows 關閉行為

在 Windows 上，直譯器關閉期間的非確定性垃圾回收偶爾會延後最後一個 `LogGuard` 的
drop，直到直譯器清理（teardown）已開始之後。drop 最後一個 guard 正是沖刷並同步待寫檔案日誌的
動作，因此延後的 drop 可能導致日誌截斷。

## 譯註

- 站內絕對連結 `/docs/python-api-latest/...`（`LoggerConfig` 與 `init_logging` 的 API Reference）已改寫為完整 `https://nautilustrader.io/docs/...` URL（站內相對前綴在譯文位置無法解析；同 order_book_delta 等頁慣例）。
- 原文同頁錨點 `[Log file rotation](#log-file-rotation)` 與 `[Log file naming convention](#log-file-naming-convention)` 已改指原文路徑＋錨點（譯文標題為中文、GitHub 式錨點不匹配；同 event_sourcing 頁慣例）。
- 「Python 回呼（callback）例外」節的跨頁錨點連結（`backtesting/apis-and-runs.md#shutdown-on-error`、`live.md#shutdown-on-error`）同上改指原文路徑＋錨點（同 execution-flow 頁慣例）。
- guard、channel、tracing subscriber、drop、stdout/stderr 等日誌與 Rust 併發生態詞依 glossary A 類精神保留原文；「沖刷」（flush）、「輪替」（rotation）、「參考計數」（reference counting）、「直譯器」（interpreter）採自然化中譯（corpus 既有慣例）。
- 架構圖（mermaid）與所有程式碼區塊原樣保留，未譯。

## 相關指南

- [Architecture](../../../docs/concepts/architecture.md)：包含日誌基礎設施的系統架構。
