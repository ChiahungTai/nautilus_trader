# 資料目錄（Data Catalog）

> 原文：[docs/concepts/data/catalog.md](../../../../docs/concepts/data/catalog.md) · 最後對齊 `55c0e82053`
> EN blob: `31b05a208305b87005968b5bd14781a1d097cd9d`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的儲存樞紐頁——資料目錄（data catalog）以 Parquet 檔案儲存 NautilusTrader 資料，本頁是 `ParquetDataCatalog`（Rust catalog 與 DataFusion 查詢引擎的 Python 介面）的完整指南：儲存後端與 URI scheme（本地／S3／GCS／Azure／HTTP）、壓縮與列群組配置、寫入器的單一身分＋`ts_init` 升序約束、檔名承載時間戳範圍的目錄組織、型別化查詢與 `BacktestDataConfig` 回測載入、重設檔名／重疊恢復／整併／刪除等維運操作，以及 Feather 暫存→`StreamingConfig` 升級的串流管道。本頁內容 rc7 前位於 data 索引頁，EN 已拆出獨立成頁，譯文隨頁遷移並對齊新 EN；十二種內建市場資料型別見 data 群各型別頁，資料遷移 CLI 見 [Migrate a Parquet catalog](../../../../docs/how_to/migrate_parquet_catalog.md)。

## 正文

資料目錄（data catalog）以 [Parquet](https://parquet.apache.org) 檔案儲存 NautilusTrader 資料，供回測、即時交易（live trading）與研究使用。

## 總覽與架構

`ParquetDataCatalog` 是 Rust catalog 與 DataFusion 查詢引擎的 Python 介面（interface）。Rust 的 model 與 persistence crate 定義內建資料的 Arrow schema。已註冊的自訂資料在執行時供應其 schema 與編碼/解碼處理器（handler）。

Instant 時間戳使用 `Timestamp(Nanosecond, Some("UTC"))`。Duration 保持整數。Arrow 讀取器與 Nautilus 查詢會保留奈秒與 UTC 標註。將這些欄位映射到微秒精度 `TIMESTAMPTZ` 的 SQL 讀取器，可能截斷次微秒值。

Parquet 提供壓縮的列式儲存與跨語言存取。catalog 將這些檔案儲存於單一根目錄下，無需獨立的資料庫服務。以本地路徑或物件儲存 URI 選擇儲存後端。

## 初始化

將本地路徑或 URI 作為第一個建構子引數：

```python
from pathlib import Path

from nautilus_trader.persistence import ParquetDataCatalog


CATALOG_PATH = Path.cwd() / "catalog"
catalog = ParquetDataCatalog(str(CATALOG_PATH))
```

## 檔案系統協定與儲存選項

catalog 接受其 Rust object-store 後端支援的儲存協定。

### 支援的檔案系統協定

| 儲存              | URI scheme        | 常用選項鍵                                                        |
| ------------------ | ------------------ | ----------------------------------------------------------------- |
| 本地檔案系統      | 純路徑、`file`    | 無。                                                              |
| Amazon S3          | `s3`               | `region`、`access_key_id`、`secret_access_key`、`endpoint_url`。  |
| Google Cloud Storage | `gs`、`gcs`      | `service_account_path`、`service_account_key`、`application_credentials`。 |
| Azure Blob Storage | `az`、`abfs`       | `account_name`、`account_key`、`sas_token`。                      |
| HTTP 或 WebDAV     | `http`、`https`    | `timeout`、`connect_timeout`、`proxy_url`。                       |

選項鍵是該 URI scheme 的 `object_store` 配置鍵：

- S3、GCS 與 Azure 的鍵也接受帶前綴的形式，如 `aws_region`、`google_application_credentials` 或 `azure_storage_sas_token`。
- `timeout` 等客戶端選項適用於每個遠端 scheme。設定 `allow_http` 為 `true` 可透過純 `http://` 連線。
- S3 另接受舊版 `key` 與 `secret` 名稱。
- 未知鍵會失敗，並以指名該鍵的錯誤回報。

透過 `storage_options` 傳入憑證與其他後端設定：

```python
catalog = ParquetDataCatalog(
    "s3://my-bucket/nautilus-data/",
    storage_options={
        "access_key_id": "your-key",
        "secret_access_key": "your-secret",
        "region": "us-east-1",
    },
)

azure_catalog = ParquetDataCatalog(
    "abfs://container@account.dfs.core.windows.net/nautilus-data/",
    storage_options={"account_key": "your-account-key"},
)
```

在儲存桶、容器或主機之後，遠端 URI 的基底路徑不得包含空格或非 ASCII 字元，也必須排除 object-store 路徑會編碼的字元，如 `~`、`%`、`#`、`?`、`^` 或 `|`。catalog 開啟這樣的 URI 時會將其拒絕，並以指名該 URI 的錯誤回報。

## 壓縮與列群組

`DataCatalogConfig` 設定已配置 catalog 讀寫資料檔的方式：

| 欄位                | 控制                             | 預設             |
| ------------------- | -------------------------------- | ---------------- |
| `batch_size`        | catalog 讀寫的每批列數           | 10,000           |
| `compression`       | 寫入資料檔的 codec 名稱          | `zstd`（等級 1） |
| `max_row_group_size` | 每個寫入列群組的最大列數        | 131,072          |

```python
from nautilus_trader.config import DataCatalogConfig


catalog = DataCatalogConfig(path="./catalog", compression="snappy", max_row_group_size=65_536)
```

`ParquetDataCatalog` 接受相同的 `batch_size` 與 `max_row_group_size` 設定，但 `compression` 以數字代碼選擇。`DataCatalogConfig` 接受下表名稱，不分大小寫：

| Codec        | `DataCatalogConfig` 名稱 | `ParquetDataCatalog` 代碼 |
| ------------ | ------------------------ | ------------------------- |
| 未壓縮      | `uncompressed`           | `0`                       |
| Snappy       | `snappy`                 | `1`                       |
| gzip         | `gzip`                   | `2`                       |
| Brotli       | `brotli`                 | `4`                       |
| LZ4          | `lz4`, `lz4_raw`         | `5`                       |
| zstd         | `zstd`                   | `6`                       |

任何其他壓縮名稱，以及為零的 `batch_size` 或 `max_row_group_size`，都會使建構失敗。`params` 僅承載外部 catalog 後端的選項；Parquet catalog 拒絕任何 `params` 鍵。

:::info
`lz4` 與 `lz4_raw` 指同一 codec：catalog 寫出 Parquet `LZ4_RAW`。Parquet 格式已棄用較舊的 Hadoop 框架 `LZ4` codec，因此 catalog 永不寫出它。壓縮代碼 `5` 寫出的是 `LZ4_RAW`，即使 Parquet 將 `LZ4_RAW` 編號為 `7`。較早以 Hadoop 框架 codec 寫出的檔案仍可讀取。

不支援 LZO，因為 Parquet 寫入器無法產生它，因此名稱 `lzo` 與代碼 `3` 在建構時失敗。
:::

## 寫入資料

使用對應具體資料型別的寫入器。金融商品（instrument）定義與自訂資料另有專屬寫入器。

```python
catalog.write_instruments([instrument])
catalog.write_quote_ticks(quote_ticks)

catalog.write_trade_ticks(
    trade_ticks,
    start=1704067200000000000,
    end=1704153600000000000,
)

catalog.write_bars(bars, skip_disjoint_check=True)
```

內建市場資料寫入器有：

- `write_quote_ticks`
- `write_trade_ticks`
- `write_order_book_deltas`
- `write_order_book_depths`
- `write_bars`
- `write_mark_price_updates`
- `write_index_price_updates`
- `write_option_greeks`

每個寫入器接受可選的 `start` 與 `end` 覆寫，單位為 UNIX 奈秒。單次呼叫中的資料必須具有單一身分（如單一金融商品（instrument）ID 或 bar 類型），且必須依 `ts_init` 排序。

## 檔案命名與資料組織

catalog 依時間戳範圍以 `{start_timestamp}_{end_timestamp}.parquet` 模式命名檔案。它將每個 ISO 8601 時間戳轉換為檔名安全形式：把 `:` 與 `.` 換成 `-`。

內建資料依資料型別與識別碼組織為目錄。對金融商品（instrument）ID 與 bar 類型，catalog 在建立 URI 安全目錄名時會移除 `/` 並將 `^` 換成 `_`：

```text
catalog/
├── data/
│   ├── quotes/
│   │   └── EURUSD.SIM/
│   │       └── 2024-01-01T00-00-00-000000000Z_2024-01-01T23-59-59-999999999Z.parquet
│   └── trades/
│       └── BTCUSD.BINANCE/
│           └── 2024-01-01T00-00-00-000000000Z_2024-01-01T23-59-59-999999999Z.parquet
```

自訂資料使用 `data/custom/<type_name>/`，可附加識別碼路徑段。

金融商品（instrument）依各自具體類別使用獨立目錄，如 `data/currency_pair/` 或 `data/equity/`，而非共享的 `instruments` 目錄。

catalog 查詢——因此也包括回測——**只讀取這些標準目錄**。查詢不會讀取舊版布局，如 `data/trade_tick/`、`data/quote_tick/`，以及 Python 寫入的 `data/custom_<snake_case>/`。

要升級仍使用舊版布局的 catalog，請以 [nautilus catalog migrate-parquet](../../../../docs/how_to/migrate_parquet_catalog.md) 轉換。

:::warning[重疊寫入]
預設情況下，重疊寫入會拋出 `OSError` 以維護資料完整性（data integrity）。只有刻意重疊時才設定 `skip_disjoint_check=True`。
:::

## 讀取資料

已知預期回傳型別時使用型別化查詢。`start` 與 `end` 為 UNIX 奈秒：

```python
quotes = catalog.query_quote_ticks(
    identifiers=["EUR/USD.SIM"],
    start=1704067200000000000,
    end=1704153600000000000,
)

trades = catalog.query_trade_ticks(
    identifiers=["BTC/USD.BINANCE"],
    start=1704067200000000000,
    end=1704153600000000000,
)
```

## `BacktestDataConfig`：回測資料

`BacktestDataConfig` 定義 `BacktestNode` 在單次運行中載入的 catalog 資料。

### 核心參數

- `data_type` 是 `NautilusDataType` 值：`QuoteTick`、`TradeTick`、`Bar`、`OrderBookDelta`、`OrderBookDepth`、`MarkPriceUpdate`、`IndexPriceUpdate`、`FundingRateUpdate`、`InstrumentStatus`、`OptionGreeks`、`InstrumentClose` 或 `Instrument`。`Instrument` 會為所選識別碼載入 catalog 持有的每個金融商品（instrument）類別。
- `catalog_path` 識別 catalog 根目錄。
- `instrument_id`、`instrument_ids` 或 `bar_types` 三者必須擇一。
- `start_time` 與 `end_time` 為可選的 UNIX 奈秒邊界。
- `filter_expr` 為可選的 DataFusion SQL 判斷述詞（predicate）。
- `catalog_fs_protocol` 作為遠端儲存的 `catalog_path` 協定前綴。
- `catalog_fs_rust_storage_options` 供應 Rust 後端選項。未設定時，`BacktestNode` 退回使用 `catalog_fs_storage_options`。
- 對 bar 而言，`bar_spec` 與金融商品（instrument）ID 結合選出 `EXTERNAL` bar 類型。明確指定 `bar_types` 則可選擇內部、外部或複合 bar。
- `optimize_file_loading` 在可行時註冊整個目錄。
- `batch_deltas`（預設 `True`）將 `OrderBookDelta` 資料重放為以 `F_LAST` 收批的 `OrderBookDeltas` 批次。見 [order book delta 重放](../../../../docs/concepts/backtesting/apis-and-runs.md#order-book-delta-replay)。

### 基本用法範例

```python
from nautilus_trader.config import BacktestDataConfig
from nautilus_trader.model import BarAggregation
from nautilus_trader.model import BarSpecification
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import NautilusDataType
from nautilus_trader.model import PriceType

quote_data = BacktestDataConfig(
    data_type=NautilusDataType.QuoteTick,
    catalog_path="/path/to/catalog",
    instrument_id=InstrumentId.from_str("EUR/USD.SIM"),
    start_time=1704067200000000000,
    end_time=1704153600000000000,
)

trade_data = BacktestDataConfig(
    data_type=NautilusDataType.TradeTick,
    catalog_path="/path/to/catalog",
    instrument_ids=[
        InstrumentId.from_str("BTC/USD.BINANCE"),
        InstrumentId.from_str("ETH/USD.BINANCE"),
    ],
)

bar_data = BacktestDataConfig(
    data_type=NautilusDataType.Bar,
    catalog_path="/path/to/catalog",
    instrument_id=InstrumentId.from_str("AAPL.NASDAQ"),
    bar_spec=BarSpecification(5, BarAggregation.MINUTE, PriceType.LAST),
)
```

此 bar 配置選出 `AAPL.NASDAQ-5-MINUTE-LAST-EXTERNAL`。

### 雲端儲存與過濾

```python
book_data = BacktestDataConfig(
    data_type=NautilusDataType.OrderBookDelta,
    catalog_path="my-bucket/nautilus-data",
    catalog_fs_protocol="s3",
    catalog_fs_rust_storage_options={
        "access_key_id": "your-access-key",
        "secret_access_key": "your-secret-key",
        "region": "us-east-1",
    },
    instrument_id=InstrumentId.from_str("BTC/USD.COINBASE"),
    filter_expr="ts_init >= 1704067200000000000",
)
```

### 與 `BacktestRunConfig` 整合

將資料配置傳給 `BacktestRunConfig`：

```python
from decimal import Decimal

from nautilus_trader.config import BacktestDataConfig
from nautilus_trader.config import BacktestRunConfig
from nautilus_trader.config import BacktestVenueConfig
from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.model import AccountType
from nautilus_trader.model import BookType
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import NautilusDataType
from nautilus_trader.model import OmsType

data_configs = [
    BacktestDataConfig(
        data_type=NautilusDataType.QuoteTick,
        catalog_path="/path/to/catalog",
        instrument_id=InstrumentId.from_str("EUR/USD.SIM"),
    ),
]

run_config = BacktestRunConfig(
    venues=[
        BacktestVenueConfig(
            name="SIM",
            oms_type=OmsType.HEDGING,
            account_type=AccountType.MARGIN,
            book_type=BookType.L1_MBP,
            starting_balances=["1_000_000 USD"],
            fee_model=MakerTakerFeeModel(
                maker_rate=Decimal("0"),
                taker_rate=Decimal("0"),
            ),
        ),
    ],
    data=data_configs,
    start=1704067200000000000,
    end=1704153600000000000,
)
```

### 資料載入流程

回測運行時，`BacktestNode` 依以下步驟處理每個 `BacktestDataConfig`：

1. 從配置建立 `ParquetDataCatalog`。
1. 建立引擎的同時載入所需的金融商品（instrument）定義。
1. 依配置欄位建立並執行 DataFusion 查詢。
1. 將合併後的資料依 `ts_init` 排序並加入回測引擎。

## 直接存取 catalog

- 直接查詢或寫入 catalog 時使用 `ParquetDataCatalog`。
- 當 `BacktestNode` 需為某次運行載入 catalog 資料時使用 `BacktestDataConfig`。
- `LiveNodeConfig` 沒有載入 catalog 資料的對應機制；請透過已配置的資料 client 請求歷史資料，或直接查詢 catalog。其 `streaming` 欄位僅配置 Feather 寫入。

## 查詢與過濾

泛用 `query` 透過 `NautilusDataType` 選擇資料家族，後者映射到 `quotes`、`trades` 或 `bars` 等 catalog 目錄。需要 `files` 或 `optimize_file_loading` 控制時使用：

```python
catalog.query(
    data_type=NautilusDataType.QuoteTick,
    identifiers=["EUR/USD.SIM"],
    start=1704067200000000000,
    end=1704153600000000000,
    where_clause="ts_event <= ts_init",
    files=None,
)
```

以下查詢方法都以 UNIX 奈秒為時間邊界，並接受 DataFusion SQL `where_clause`：

- `query` 提供泛用介面。
- `query_quote_ticks`、`query_trade_ticks`、`query_bars` 等型別化方法回傳具體 model 型別。
- `query_custom_data` 透過執行時登錄表（registry）解析自訂解碼器。

:::warning[時區資料庫不一致]
在目前 `Cargo.lock` 下，DataFusion SQL 的時間函式以傳遞依賴 `chrono-tz` 0.10.4 資料庫（IANA 2025b）解析具名時區。Rust 核心時區操作使用 Jiff 0.2.38 及其內建 IANA 2026e 資料庫。在 DataFusion 遷移之前，當時區規則變更或 2025b 之後的歷史資料被修正時，時區結果可能不一致。

若 RustSec 對 `chrono` 或 `chrono-tz` 提出未維護警示（unmaintained advisories），請在 `.cargo/audit.toml` 與 `deny.toml` 維護相符且有文件說明的忽略項，直到 DataFusion 遷移。
:::

## Catalog 操作

catalog 操作可重新命名、整併或刪除資料檔案。其型別選擇器有：

- `NautilusDataType`：選擇資料家族。`NautilusDataType.Instrument` 涵蓋每個金融商品（instrument）類別。
- `NautilusRecordType`：選擇記錄家族。
- `NautilusInstrumentType`：針對單一金融商品（instrument）類別。

`delete_data_range(...)` 只收 `NautilusDataType`，因為只有資料家族支援範圍刪除。

### 重設檔名

將 Parquet 檔名重設為與內容時間戳一致，讓依檔名過濾保持精確。`reset_all_file_names()` 處理整個 catalog；`reset_data_file_names(...)` 針對單一資料路徑。

對依金融商品（instrument）分割的資料型別：

- 提供金融商品（instrument）ID 可針對該金融商品（instrument）的目錄。
- 未提供 ID 時，操作會遞迴讀取該型別目錄，並在各自的金融商品（instrument）目錄內重新命名每個檔案。它在重新命名任何檔案之前，會先檢查每個目錄的區間。

```python
catalog.reset_all_file_names()
catalog.reset_data_file_names(NautilusDataType.QuoteTick, "EUR/USD.SIM")
catalog.reset_data_file_names(NautilusDataType.TradeTick, "BTC/USD.BINANCE")
```

### 從重疊檔名恢復

重疊檔名會阻擋寫入受影響的目錄。被拒絕的涵蓋範圍擴展絕不會重新命名檔案，因此重疊指向更早的重新命名、手動搬移或併發寫入器。

當檔案內容仍然互不重疊時，以檔名重設恢復該目錄：

1. 停止所有對該 catalog 的寫入器。
1. 備份受影響的目錄。重設會逐一重新命名檔案，因此中途的 I/O 失敗可能留下部分已改名的檔案。在以「先複製再刪除」方式改名的物件儲存上，失敗還可能讓同一個檔案同時存在於兩個名稱之下。
1. 對受影響路徑執行 `reset_data_file_names(...)`。自訂資料型別請改用 `reset_all_file_names()`，它涵蓋每個葉層資料夾，包括自訂布局。
1. 若重設回報另一個檔案已持有新名稱，請重新命名該檔案——使用資料範圍之外未使用的區間名稱。然後再次執行重設。重複直到成功。
1. 確認每個改名的檔案與其內容範圍相符，再寫入一個較晚的不相交區間，確認該目錄重新接受寫入。

重設一次處理一個目錄。在重新命名目錄內任何檔案之前，它會讀取每個檔案的 `ts_init` 範圍。當內容範圍重疊、或某檔案的新名稱是另一檔案的現行名稱時，它會失敗。失敗時，該目錄內的每個檔名保持不變；在失敗目錄之前重設的目錄保留其新名稱。

檔名重設僅用於只涉及檔名的損壞。當檔案內容重疊時，檔名重設無法調和資料，重設因此失敗。請透過另行驗證的程序，從來源重建受影響的範圍。

### 整併 catalog

合併小型 Parquet 檔以減少檔案數與查詢負擔。不設邊界時，`consolidate_catalog()` 處理 catalog 中每個葉層資料夾。`consolidate_data(...)` 作用於單一目錄；對依金融商品（instrument）分割的資料型別請提供金融商品（instrument）ID。

```python
catalog.consolidate_catalog()

catalog.consolidate_catalog(
    start=1704067200000000000,
    end=1704153600000000000,
    ensure_contiguous_files=True,
)

catalog.consolidate_data(
    NautilusDataType.QuoteTick,
    identifier="EUR/USD.SIM",
    start=1704067200000000000,
    end=1706745600000000000,
)
```

### 依期間整併 catalog

將資料檔切分為固定期間。期間長度與時間邊界以奈秒表示。兩個方法都接受可選邊界。對依金融商品（instrument）分割的資料，請在資料型別方法中提供識別碼。

- **catalog 全域方法**：處理 quotes、trades、order book deltas、order book depths、bars、指數價格（index price）、標記價格（mark price）、金融商品（instrument）收盤與已註冊的自訂型別；其他型別會記錄警告並跳過。
- **資料型別方法**：拒絕金融商品（instrument）與記錄選擇器，兩者沒有期間型別的重寫；這些請改用 `consolidate_data(...)`。

```python
DAY_NS = 86_400_000_000_000
HOUR_NS = 3_600_000_000_000

catalog.consolidate_catalog_by_period(period_nanos=DAY_NS)

catalog.consolidate_catalog_by_period(
    period_nanos=HOUR_NS,
    start=1704067200000000000,
    end=1704153600000000000,
)

catalog.consolidate_data_by_period(
    data_type=NautilusDataType.QuoteTick,
    identifier="EUR/USD.SIM",
    period_nanos=HOUR_NS,
)

catalog.consolidate_data_by_period(
    data_type=NautilusDataType.TradeTick,
    identifier="EUR/USD.SIM",
    period_nanos=HOUR_NS,
    start=1704067200000000000,
    end=1706745600000000000,
)
```

### 刪除資料範圍

刪除時間範圍內的資料，可選擇限定單一資料型別與金融商品（instrument）。對依金融商品（instrument）分割的資料請提供金融商品（instrument）ID。時間邊界的行為如下：

- 省略 `start` 會將範圍延伸至開頭。
- 省略 `end` 會將範圍延伸至結尾。
- 對 `delete_data_range(...)`，同時省略兩個邊界會刪除所有符合的資料。

`delete_data_range(...)` 支援 quotes、trades、bars、order book deltas、order book depth 與已註冊的自訂型別。order book depth 請傳 `NautilusDataType.OrderBookDepth`，自訂資料型別請傳 `NautilusDataType.Custom("MarketTickPython")`。

- `delete_catalog_range(...)` 遇到不支援的目錄會記錄警告、繼續執行，並保留其資料不變。
- 需要確認請求的型別受支援時，請使用 `delete_data_range(...)`；`NautilusDataType.Instrument` 會被拒絕，因為金融商品（instrument）定義不支援範圍刪除。

```python
catalog.delete_catalog_range(
    start=1704067200000000000,
    end=1704153600000000000,
)

catalog.delete_catalog_range(end=1704067200000000000)

catalog.delete_data_range(
    data_type=NautilusDataType.QuoteTick,
    identifier="BTC/USD.BINANCE",
)

catalog.delete_data_range(
    data_type=NautilusDataType.TradeTick,
    identifier="EUR/USD.SIM",
    start=1704067200000000000,
    end=1706745600000000000,
)
```

:::danger[永久刪除資料]
刪除操作無法復原。catalog 會切分部分重疊的檔案，以保留範圍外的資料。
:::

## Feather 串流與轉換

runtime 可將記錄暫存於本地 Feather 檔案，並以 `StreamingConfig(writer_path=..., catalog=DataCatalogConfig(...))` 將其升級進 catalog。暫存的記錄在**升級成功之後**才對 catalog 查詢可用。暫存沖刷與 catalog 提交是兩個分離的步驟。

串流的預設為關閉時升級（promotion on close）、不做基於間隔的升級，並保留已提交的 Feather 來源。`promotion_interval_ms` 為正值時：

- live 串流使用掛鐘（wall-clock）排程。
- 回測串流在寫入期間檢查所供應的時鐘並沖刷。

預設值、配置、查詢可見性與恢復見 [Stream Data Into a Parquet Catalog](../../../../docs/how_to/stream_parquet_catalog.md)。

`StreamingFeatherWriter` 仍可用於直接暫存；其已完成的 session 可用 `ParquetDataCatalog.convert_stream_to_data()` 手動轉換。

## 譯註

- 本頁由 data 索引頁 rc7 前的「資料目錄（data catalog）」各節遷移而成；搬移時四處已依新 EN 改寫：①舊譯稱「並未為 `BacktestNode` 提供 `StreamingConfig`」——否定已反轉，現行 EN 明載 `StreamingConfig(writer_path=..., catalog=DataCatalogConfig(...))` 存在，且串流預設為關閉時升級（promotion on close）；②`BacktestDataConfig.data_type` 與泛用 `query` 由字串形（如 `"QuoteTick"`、`"quotes"`）改收 `NautilusDataType` 列舉（`OrderBookDepth10` 型別亦更名 `OrderBookDepth`，另新增 `Instrument` 與 `batch_deltas`）；③catalog 操作（`reset_data_file_names`／`consolidate_data`／`consolidate_data_by_period`／`delete_data_range`）的型別引數由目錄名字串改收 `NautilusDataType`，自訂型別改以 `NautilusDataType.Custom("MarketTickPython")` 表示；④時區警示的 Jiff 0.2.35／IANA 2026c 更新為 0.2.38／IANA 2026e。
- 寫入器硬約束：單次呼叫單一身分（金融商品（instrument）ID 或 bar 類型）＋依 `ts_init` 升序；重疊寫入預設拋 `OSError`——即拒絕非不相交（non-disjoint）的區間，刻意重疊才 `skip_disjoint_check=True`；檔名承載時間戳範圍，因此檔名層損壞以檔名重設恢復，內容重疊則須從來源重建。
- 壓縮與列群組、SQL 讀取器微秒截斷（`TIMESTAMPTZ` 映射）、遠端 URI 基底路徑字元限制、「從重疊檔名恢復」與標準目錄／舊版布局對照，均為本頁新增內容（data 索引頁舊譯無對應）；`lz4` 家族實際寫出 Parquet `LZ4_RAW`（Hadoop 框架 `LZ4` 已棄用）與 LZO 建構期即失敗，屬 fail-fast 設計。
