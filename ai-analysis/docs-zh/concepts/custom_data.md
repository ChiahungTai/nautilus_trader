# 自訂資料（Custom Data）

> 原文：[docs/concepts/custom_data.md](../../../docs/concepts/custom_data.md) · 最後對齊 `55c0e82053` · EN blob: `5fa74a9912744c97f120819ec6e981e73e1e3543`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

自訂資料架構頁：兩種撰寫模式（純 Python class 與同 binary Rust `#[custom_data]`）收斂到同一個 PyO3 `CustomData` 包裝器（wrapper）與 `DataType` 識別模型；核心在 `crates/model` 的全行程登錄表（registry）（JSON／Arrow 處理器（handler）與 Python 抽取器（extractor））。內容涵蓋註冊架構與優先順序、Parquet catalog 動態持久化（寫入路徑 `data/custom/<type_name>/<identifier...>`、讀取只認 `data/custom/{TypeName}`；catalog 寫入會驗證 Arrow schema 的 `ts_init` 與時間戳型別，Feather 暫存串流可轉換為 Parquet，舊版 `data/custom_<snake_case>` 布局以 `nautilus catalog migrate-parquet` 遷移）、Arrow C FFI 橋接、runtime 路由整合，以及 PostgreSQL／Redis 快取整合。互補頁：data/（資料型別總覽）、message_bus（主題（topic）路由）。

## 正文

NautilusTrader 支援以 Python 或 Rust 撰寫的自訂資料。

> Both forms use the same runtime routing, persistence, and query pipeline as built-in data.

兩種形式都使用與內建資料相同的 runtime 路由、持久化與查詢 pipeline。

本文件說明自訂資料如何：

- 在 runtime 註冊。
- 跨 Python／Rust 邊界包裝。
- 與 Arrow/Parquet 之間序列化／反序列化。
- 經 actor 與 strategy 路由。

## 目標

自訂資料架構滿足下列需求：

- 讓使用者以純 Python 定義自訂資料，不必撰寫 Rust 程式碼。
- 讓以 Rust 定義的自訂資料使用原生 Rust 的 JSON 與 Arrow 處理器（handler）。
- 在 PyO3 邊界保持單一對使用者的 `CustomData` 包裝器（wrapper）。
- 支援以動態型別註冊（而非寫死 schema）在 `ParquetDataCatalog` 中持久化。
- 讓自訂資料可經由正常的資料引擎（data engine）、actor 與 strategy 訂閱流程路由。

## 高階模型

NautilusTrader 支援兩種撰寫模式：

| 模式             | 撰寫形式                        | 註冊路徑                        | 編碼／解碼路徑               | 包裝器（wrapper）後端     |
| ---------------- | ------------------------------- | ------------------------------- | ---------------------------- | ------------------------- |
| 純 Python        | 帶 JSON 與 Arrow 方法的 class   | `register_custom_data_class(...)` | Python 回呼（callback）＋ Arrow C FFI | `PythonCustomDataWrapper` |
| 同 binary Rust   | `#[custom_data]` 或 `#[custom_data(pyo3)]` 型別 | `ensure_custom_data_registered::<T>()` 與抽取器（extractor）註冊 | 原生 Rust | 原生 Rust payload |

兩種模式都收斂到同一個外層 PyO3 `CustomData` 包裝器（wrapper）與同一個 `DataType` 識別模型。

## 端到端流程

```mermaid
sequenceDiagram
    participant U as User code
    participant P as Python layer
    participant R as Rust model/catalog
    participant G as Process-wide registries
    participant S as Storage

    U->>P: define class/type
    U->>P: register_custom_data_class(...) or module init
    P->>R: install type registration
    R->>G: store JSON/Arrow and optional extractor handlers

    U->>P: CustomData(data_type, data)
    P->>R: write_custom_data([...])
    R->>G: lookup encoder by type_name
    G-->>R: encoder
    R->>S: write RecordBatch to Parquet

    U->>P: query(type_name, ...)
    P->>R: query catalog
    R->>S: read RecordBatch + metadata
    R->>G: lookup decoder by type_name
    G-->>R: decoder
    R-->>P: CustomData wrappers
    P-->>U: typed data via .data
```

## 核心元件

### 登錄表（registry）模組

`crates/model/src/data/registry.rs` 持有全行程的 JSON、Arrow 與 Python 抽取登錄表（registry）。註冊使用原子的 `DashMap::entry()` 操作，因此併發的 `register_*` 與 `ensure_*` 呼叫在認領條目時不會相互競爭。

該模組透過 `OnceLock` 初始化其登錄表（registry）狀態，並儲存：

- 以 `type_name` 為鍵的 JSON 反序列化器。
- 以 `type_name` 為鍵的 Arrow schema、編碼器與解碼器。
- 將 Python 物件轉換為 `Arc<dyn CustomDataTrait>` 的 Python 抽取器（extractor）。
- 為同 binary 型別產生 Python 抽取器（extractor）的 Rust 抽取器（extractor） factory。

> Instead of hardcoding each type into the main binary, NautilusTrader resolves handlers at runtime using the
> `type_name` stored in `DataType` and Parquet metadata.

NautilusTrader 不把每個型別寫死進主 binary，而是在 runtime 使用儲存於 `DataType` 與 Parquet 詮釋資料（metadata）中的 `type_name` 解析處理器（handler）。

### `CustomData`

外層 PyO3 `CustomData` 包裝器（wrapper）是跨 FFI 邊界的共用容器。

建構子簽名：`CustomData(data_type, data)`，`DataType` 在前，內部 payload 在後。

它包含：

- 一個 `DataType`。
- 一個實作 `CustomDataTrait` 的內部自訂 payload（包裝於 `Arc<dyn CustomDataTrait>`）。

時間戳（`ts_event`、`ts_init`）委派給內部的 `CustomDataTrait` 實作，並以包裝器（wrapper）上的屬性暴露。

在 Python 端，`CustomData` 實作 `__eq__` 與 `__repr__`。Rust 的 `PartialEq` 實作比較 `DataType`，並將 payload 相等性委派給內部值。實例刻意設為不可雜湊，讓相等性與 payload 比較保持一致。

此包裝器（wrapper）為兩種自訂資料模式共用。使用者程式碼面對單一 API，儘管底層 payload 可能是：

- 以 Python 為後端的包裝器（wrapper）。
- 同 binary 的 Rust 值。

#### `CustomData` JSON 信封（envelope）

序列化為 JSON 時（例如 `to_json_bytes`／`from_json_bytes`、SQL 快取或 Redis），`CustomData` 使用單一標準信封（envelope），因此反序列化不依賴使用者 payload 的欄位名稱：

- `type`：自訂型別名稱（來自 `CustomDataTrait::type_name`）。
- `data_type`：帶 `type_name`、`metadata` 與可選 `identifier` 的物件。
- `payload`：僅內部 payload（`CustomDataTrait::to_json` 的結果解析為值）。已註冊的
  反序列化器只把此值傳給 `from_json`，因此使用者 struct 可使用任何欄位名稱（包括
  `value`），不會與包裝器（wrapper）詮釋資料（metadata）衝突。

此信封（envelope）由 Rust `CustomData` 序列化產生，並由登錄表（registry）模組在從 JSON 反序列化自訂資料時消費。

### `DataType`

`DataType` 識別自訂資料以供路由與持久化。

建構子：`DataType(type_name, metadata=None, identifier=None)`。

它包含：

- `type_name`。
- 可選的 `metadata`。
- 可選的 `identifier`，用於持久化路徑與快取資料庫查找。它不影響路由、相等性或雜湊。

**相等性、雜湊與主題（topic）路由**僅由 `type_name` 與 `metadata` 推導。兩個 `DataType` 值若型別名稱與 metadata 相同但 identifier 不同，比較結果相等，並發布到相同的訊息匯流排（message bus）主題（topic）。

`identifier` 選擇 `data/custom/<type_name>/<identifier...>` 之下的 catalog 路徑，並參與 PostgreSQL 與 Redis 的篩選。

持久化會隨每個 `CustomData` 值儲存完整 `DataType` 並在查詢時還原，而處理器（handler）查找使用 `type_name`。因此同一個邏輯型別可帶不同的 metadata 或 identifier，仍透過同一個已註冊的處理器（handler）解碼。

## 註冊架構

註冊在 Python 物件與 Rust trait 物件之間搭橋。

```mermaid
flowchart TD
    A[User-defined custom type] --> B{Mode}
    B --> C[Pure Python]
    B --> D[Same-binary Rust]

    C --> F[register_custom_data_class]
    D --> G[ensure_custom_data_registered and native extractor]

    F --> I[Python callbacks registered]
    G --> J[Native JSON and Arrow handlers registered]

    I --> L[Process-wide registries]
    J --> L
```

### 純 Python 註冊

當 Python 程式碼呼叫 `register_custom_data_class(MyType)` 時：

1. Rust 保留該 class 供 JSON 重建。
1. Rust 註冊會叫用 class 回呼（callback）的 JSON 與 Arrow 處理器（handler）。
1. 建構 `CustomData` 時，若有已註冊的原生抽取器（extractor）接受該物件，Rust 會使用之；否則將物件
   包裝進 `PythonCustomDataWrapper`。

供 catalog 使用時，請在註冊前透過 `_schema` 或 `arrow_schema_py()` 提供 Arrow schema，或使用 `@customdataclass`。註冊也接受不帶 schema 的 class，供 JSON 與訊息匯流排（message bus）用途；catalog 寫入則強制執行 [catalog schema 要求](../../../docs/concepts/custom_data.md#catalog-write-flow)。

此路徑上的 JSON 與 Arrow 回呼（callback）在 Python GIL 下執行。

### 同 binary Rust 註冊

對編譯進行程式的 Rust 型別：

1. `#[custom_data]` 或 `#[custom_data(pyo3)]` 產生 trait 與 JSON 實作，且預設加上
   Arrow 實作。
1. `ensure_custom_data_registered::<T>()` 將原生 schema／編碼器／解碼器處理器（handler）
   插入全行程登錄表（registry）。
1. `ensure_rust_extractor_registered::<T>()` 為 PyO3 暴露的型別註冊抽取器（extractor） factory。一旦
   經 Python class 註冊啟用，抽取器（extractor）即可還原具體的 Rust 型別，而不使用 Python
   包裝器（wrapper）。

此路徑的編碼／解碼完全留在 Rust 原生。

### 註冊優先順序

`register_custom_data_class(...)` 依下列順序解析處理器（handler）：

1. 已註冊原生抽取器（extractor）與既有原生 JSON／Arrow 處理器（handler）時，使用之。
1. 否則，使用 Python 包裝器（wrapper）與回呼（callback）處理器（handler）。

冪等的 `ensure_*` 註冊不會覆寫既有的處理器（handler）。對每個型別名稱，第一個 Arrow 註冊會保留其 schema、編碼器與解碼器。在 PyO3 暴露之 Rust 型別（如 `YieldCurve`）的型別名稱下註冊不同的 class，會引發 `ValueError`。修正已註冊 Python class 的 Arrow schema 之後，須先重新啟動行程，才能再次註冊。

## 包裝器（wrapper）後端

在內部，外層 `CustomData` 包裝器（wrapper）可持有不同的 payload 實作。

### `PythonCustomDataWrapper`

用於純 Python 自訂資料。

職責：

- 儲存 Python 物件的參照。
- 快取 `ts_event`、`ts_init` 與 `type_name`。
- 實作 `CustomDataTrait`。
- 支援在 GIL 下呼叫 Python 的 JSON 與 Arrow 回呼（callback）路徑。

這是沒有已註冊抽取器（extractor）接受物件時的建構後備。Python 的 JSON 與 Arrow 解碼器也直接產生此包裝器（wrapper）。

### 原生同 binary Rust payload

對編譯進行程式的 Rust 型別，內部 payload 即具體的 Rust 型別，可直接從 `Arc<dyn CustomDataTrait>` downcast。序列化或解碼不需要任何 Python 回呼（callback）路徑。

## 持久化架構

### 為何需要動態 Arrow 註冊

內建 NautilusTrader 資料型別的 schema 與編碼器對 Rust binary 是靜態已知的；自訂資料則否。因此持久化層使用已註冊的 `type_name` 動態解析自訂資料。

### catalog 寫入流程

`ParquetDataCatalog` 期望自訂寫入以 `CustomData` 值送入。

自訂資料寫入路徑：

1. 從內部 payload 取 `type_name`，並從第一個值的 `DataType` 取 `metadata` 與
   `identifier`。
1. 驗證已註冊的 Arrow schema 含有 `ts_init`，且任何 `ts_event` 或 `ts_init` 欄位皆使用
   `timestamp("ns", tz="UTC")`。
1. 在全行程登錄表（registry）查找 Arrow 編碼器。
1. 將值編碼為 `RecordBatch`。
1. 附加一個含有被持久化 `DataType` 的 `data_type` 欄。
1. 將 `type_name` 與詮釋資料（metadata）附到 Arrow schema。
1. 將 batch 寫入自訂資料路徑下的 Parquet。

路徑布局為 `data/custom/<type_name>/<identifier...>`。

identifier 成為路徑段之前會先正規化。

### catalog 讀取流程

查詢時：

1. catalog 讀取相符的 Parquet 檔案。
1. 從 schema 詮釋資料（metadata）萃取 `type_name`。
1. 向全行程登錄表（registry）請求解碼器。
1. 將 `RecordBatch` 解碼為 `Vec<Data>`。
1. 以原始 `DataType` 重建 `CustomData`。

這使自訂資料的查詢解析與寫入時的註冊對稱。

Feather 轉 Parquet 期間（例如回測後），自訂資料分支會轉換 Arrow batch，並將結果直接寫入相符的自訂資料路徑：

- 將資料 class 以 `custom/{TypeName}` 傳入，型別名稱逐字使用已註冊的名稱。Feather session 會把自訂資料儲存在 `data/custom/{TypeName}` 之下，而非 snake_case 目錄之下。
- 若打算手動轉換，請設 `promote_on_close=False`。關閉時升級（promotion on close）是預設行為；轉換已升級的 session 會以不同檔名重寫相同的 `ts_init` 區間，catalog 會以非不相交（non-disjoint）為由拒絕。

:::info
Python 的 `StreamingFeatherWriter.write()` 接受已註冊且具 Arrow 能力之型別的 `CustomData` 包裝器（wrapper），且 `convert_stream_to_data` 會將這些暫存的 Feather 串流轉換為 Parquet。若要略過暫存，請以 `ParquetDataCatalog.write_custom_data` 將自訂資料直接寫入 catalog。
:::

讀取只使用 `data/custom/{TypeName}`。仍在使用舊版（Python 寫入）`data/custom_<snake_case>` 布局（例如 `data/custom_binance_bar`）的 catalog，請以 [nautilus catalog migrate-parquet](../../../docs/how_to/migrate_parquet_catalog.md) 轉換。

## Arrow C FFI 橋接

純 Python 自訂資料不提供原生 Rust 的 Arrow 編碼邏輯。對這些型別，NautilusTrader 使用 Arrow C FFI 介面在 Python 與 Rust 之間傳遞 `RecordBatch` 資料，無需 JSON 或二進位序列化。

```mermaid
sequenceDiagram
    participant R as Rust encoder
    participant P as Python payload
    participant F as Arrow C FFI structs
    participant C as Parquet writer

    R->>P: encode_record_batch_py(items)
    P->>P: build pyarrow.RecordBatch
    P-->>F: _export_to_c (FFI_ArrowArray + FFI_ArrowSchema)
    F-->>R: reconstruct native RecordBatch
    R->>C: write Parquet
```

### 純 Python 編碼路徑

對純 Python class：

1. Rust 取得 GIL。
1. Rust 對第一個 Python payload 呼叫 `encode_record_batch_py(...)`。
1. Python 將物件轉換為 `pyarrow.RecordBatch`。
1. Python 透過 `_export_to_c` 將 batch 匯出到 Arrow C FFI struct。
1. Rust 從 FFI struct 重建原生 `RecordBatch` 並寫入。

### 純 Python 解碼路徑

反方向：

1. Rust 將其 `RecordBatch` 轉換為 Arrow C FFI struct。
1. Python 透過 `RecordBatch._import_from_c` 匯入 batch。
1. Python 對該 class 呼叫 `decode_record_batch_py(metadata, batch)`。
1. Rust 將回傳的 Python 物件包裝進 `PythonCustomDataWrapper`。

### 原生路徑

Arrow C FFI 橋接不用於同 binary 的 Rust 自訂資料。這些型別使用註冊於主行程的原生 Rust 編碼／解碼處理器（handler）。

## 查詢時的重建

從 catalog 載回自訂資料時，重建方式依後端而定：

- 同 binary Rust 型別直接解碼為原生 Rust 值。
- 純 Python 型別透過已註冊 class 的 `decode_record_batch_py(...)` 回呼（callback）重建。

無論哪種情況，呼叫端在 PyO3 API 邊界都會收到相同的外層 `CustomData` 包裝器（wrapper）。

## runtime 整合

自訂資料也參與 NautilusTrader 的 runtime 路由。

相關整合包括：

- `crates/data/src/engine/dispatch.rs` 透過訊息匯流排（message bus）發布 `CustomData`。
- `crates/common/src/msgbus/switchboard.rs` 從 `DataType` 推導自訂主題（topic）。
- `crates/common/src/actor/*` 將自訂資料路由進 actor 訂閱。
- `crates/trading/src/python/strategy.rs` 將自訂資料暴露給 Python strategy 的 `on_data`。
- `crates/backtest/src/engine.rs` 將 `Data::Custom` 視為資料引擎（data engine）遞送的輸入，
  而非交易所路由的資料。

> A registered custom type can be persisted, queried, subscribed to, and consumed through the
> same runtime interfaces as built-in data families.

已註冊的自訂型別可透過與內建資料家族相同的 runtime 介面持久化、查詢、訂閱與消費。

## 快取資料庫整合

PostgreSQL 與 Redis 快取資料庫實作支援 `CustomData`。

- PostgreSQL 將自訂資料存於 `custom` 表。
- 儲存的記錄包含 `data_type`、`metadata`、`identifier` 與完整 JSON payload。
- 讀取時以 `CustomData::from_json_bytes(...)` 重建 `CustomData`。
- Python SQL 繫結（binding）暴露 `add_custom_data` 與 `load_custom_data`。
- Redis 快取以 `custom:<ts_init_020>:<uuid>` 為鍵儲存自訂資料，值為完整 `CustomData` JSON。
- Redis 的 `add_custom_data` 與 `load_custom_data` 依 `DataType`（type_name、metadata、
  identifier）篩選，並回傳按 `ts_init` 排序的結果；此功能經 PyO3 `RedisCacheDatabase`
  API 暴露。

## 實務影響

僅 Python 的撰寫方式與原生 Rust 的編碼／解碼，仍是一個概念上自訂資料系統的兩個後端，而非各自獨立的 Python-only 與 Rust-only 功能集。

## 譯註

- 「信封（envelope）」為 B 詞，語境源頭正是本頁（`CustomData` JSON 外殼），glossary 已收錄。
- schema 依資料工程生態慣例保留英文（Arrow schema／hardcoded schemas），與 docs-zh corpus 既有用法一致。
- 「抽取器（extractor）」最初由本頁引入，現已收錄 glossary；「同 binary（same-binary）」指編譯進主執行檔的 Rust 型別，binary 保留原文。
- 「後備（fallback）」沿 corpus 既有用法自然化（多檔既有裸用）；「持久化（persistence）」為既有自然化用語，與 B 詞「持久（durable）」的交付語義不同。
- 本次對齊新引入：「關閉時升級（promotion on close）」（指 Feather session 於關閉之際升級為 Parquet 的預設行為）與「非不相交（non-disjoint）」（catalog 對 `ts_init` 區間重疊的拒絕理由，與 data/index.md「重疊保護 `OSError`」同族語義）皆已入 glossary B 表（2026-10-18 批次六收編）；「暫存（staging）」自然化；Feather session 的 session 依 corpus 慣例保留原文。
- 本頁無 Python import 範例，無 v1 深 import 殘留。
