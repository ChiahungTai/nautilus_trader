# 測試資料集（Test Datasets）

> 原文：[docs/developer_guide/test_datasets.md](../../../docs/developer_guide/test_datasets.md) · 最後對齊 `709d414aa8`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁定義 NautilusTrader 測試夾具（fixture）所用外部資料集的管理標準：三種分布模式（入庫小型資料、R2 儲存桶大型資料、使用者自行取得（user-fetched）資料）、必備 `metadata.json` 欄位、Nautilus Parquet 儲存格式、命名慣例、編整（curate）工作流與再生成流程，以及教學用資料的取得方式。負責新增或維護測試資料集的貢獻者以本頁為依據。

## 正文

這是對用作測試夾具（fixture）之外部資料集進行編整（curate）、儲存與消費的目標標準。新資料集應遵循這些標準。早於本政策存在的既有資料集，記錄於[舊版資料集](../../../docs/developer_guide/test_datasets.md#legacy-datasets)一節。

## 資料集類別（Dataset categories）

**小型資料**（< 1 MB）直接 check in 到 `test_data/<source>/`，並附一份 `metadata.json` 檔案。這些檔案無需網路即可使用。

**大型資料**（> 1 MB）以 Parquet 形式 hosting 在 R2 test-data 儲存桶。SHA-256 校驗和記錄於 `test_data/large/checksums.json`。`ensure_test_data_exists()` 輔助函式會在首次使用時下載檔案並驗證其完整性。

**使用者自行取得資料（user-fetched data）**用於供應商授權、權限（entitlement）模型或存取控制不允許 NautilusTrader 透過公開 repo 或公開 R2 儲存桶再散布該資料時。在此模式下，repo 只儲存 manifest、抓取指示與轉換程式碼。每位使用者以自己的供應商帳號下載來源資料，並在本機轉換。

以下任一條件成立時，使用 user-fetched 模式：

- 供應商要求每位使用者持有自己的帳號、API key 或歷史資料授權。
- 授權允許內部使用，但未明確允許再散布衍生的夾具（fixture）。
- 資料集適合範例或選擇加入的整合測試，但不適合預設 CI。

## 必備 metadata（Required metadata）

每個會儲存或再散布具體產物的已編整（curated）資料集，都必須附帶一份 `metadata.json`，至少包含：

| 欄位           | 說明                                       |
| -------------- | ------------------------------------------ |
| `file`         | 資料集檔名。                               |
| `sha256`       | 檔案的 SHA-256 雜湊。                      |
| `size_bytes`   | 檔案大小（位元組）。                       |
| `original_url` | 原始來源資料的下載 URL。                   |
| `licence`      | 授權條款與任何再散布限制。                 |
| `added_at`     | 資料集完成編整（curate）時的 ISO 8601 時間戳。 |

這些欄位對應 `scripts/curate-dataset.sh` 的輸出。為了更完整的溯源（provenance），建議另加欄位：

| 欄位             | 說明                                               |
| ---------------- | -------------------------------------------------- |
| `instrument`     | 涵蓋的金融商品（instrument）代碼。                 |
| `date`           | 涵蓋的交易日期。                                   |
| `format`         | 儲存格式（如 "Nautilus OrderBookDelta Parquet"）。 |
| `original_file`  | 轉換前的原始供應商檔名。                           |
| `parser`         | 轉換使用的解析器（如 "itchy 0.3.4"）。             |

user-fetched 資料集在適用處使用相同的 metadata 欄位，另應包含：

| 欄位                | 說明                                                             |
| ------------------- | ---------------------------------------------------------------- |
| `distribution`      | 必須為 `"user-fetch"`。                                          |
| `fetch_method`      | 使用者取得來源資料的方式（API、網頁入口、CLI 等）。             |
| `fetch_reference`   | 面向使用者的下載流程之 URL 或文件參考。                         |
| `auth`              | 所需的憑證或權限（entitlement）（若有）。                       |
| `transform_version` | 建構最終檔案的本機轉換 pipeline 之版本。                        |
| `redistribution`    | 簡短說明該資料集的再散布限制。                                   |
| `public_mirror`     | 受限供應商資料集必須為 `false`。                                 |

對沒有單一 committed 或鏡像產物的 user-fetched 資料集，`metadata.json` 中可省略 `file`、`sha256` 與 `size_bytes`。此時，`manifest.json` 的 `target_files` 是本機輸出檔案的權威。對 user-fetched 資料集，當確切檔案是按使用者帳號或按請求產生時，`original_url` 可指向供應商下載入口，而非確切的檔案 URL。

其他 metadata 欄位在適用處仍建議填寫。特別是 user-fetched 資料集仍應記錄 `licence` 與 `added_at`。

## 儲存格式（Storage format）

新資料集應儲存為 **Nautilus Parquet**（而非原始供應商格式）。這確保：

- 所有測試資料集的資料型別一致。
- 測試時不需要解析供應商格式。
- 授權上的衍生作品狀態明確。

使用 ZSTD 壓縮（level 3）與 1M 列群組（row group）。

user-fetched 資料集在本機轉換步驟之後，也應以 Nautilus Parquet 作最終形態。

> Raw vendor files should stay outside the repo and outside the public R2 bucket.

原始供應商檔案應留在 repo 之外、公開 R2 儲存桶之外。

## 命名慣例（Naming convention）

```
<source>_<instrument>_<date>_<datatype>.parquet
```

範例：

- `itch_AAPL_2019-01-30_deltas.parquet`
- `tardis_BTCUSDT_2020-09-01_depth10.parquet`
- `histdata_EURUSD.SIM_2020-01_quotes.parquet`

## 編整（curate / curated）工作流（Curation workflow）

### 簡單檔案（單一下載）

使用 `scripts/curate-dataset.sh`：

```bash
scripts/curate-dataset.sh <slug> <filename> <download-url> <licence>
```

這會建立一個版本化目錄（`v1/<slug>/`），內含檔案、`LICENSE.txt`，以及包含上述必備欄位的 `metadata.json`。

### 複雜 pipeline（解析＋轉換）

對需要格式轉換的資料集（如二進位 ITCH 轉 Parquet）：

1. 在 `crates/testkit/src/<source>/` 寫一個編整（curation）函式，以 `#[cfg(test)]` 或 `#[ignore]` 測試閘控。
2. 該函式應：下載、解析、過濾、轉換為 NautilusTrader 型別、寫出 Parquet。
3. 將 Parquet 檔案與 `metadata.json` 輸出到本機目錄。
4. 手動上傳到 R2，再將校驗和加進 `checksums.json`。

### User-fetched pipeline（受限再散布）

對 NautilusTrader 無法再散布的資料集：

1. Commit manifest 與 `metadata.json`，但不要 commit 真實的供應商資料或衍生的 Parquet 輸出。
2. 提供一個使用使用者自身供應商憑證、權限（entitlement）或購得歷史資料檔的本機抓取指令或輔助函式。
3. 在本機將供應商資料轉換為 Nautilus Parquet。
4. 將產出的檔案存放在被 git 忽略的本機快取路徑。
5. 讓測試與範例選擇加入。資料集缺失時應乾淨地跳過。

新資料集的預設分布優先順序：

1. 入庫的小型資料。
2. 公開 R2 的大型資料。
3. 使用者自行取得（user-fetched）的資料。

只有在前兩個選項在供應商條款下不可行時，才選擇 user-fetched。

不要：

- 將受限供應商資料集上傳到公開 R2 儲存桶。
- 在再散布權利不明時，將真實的供應商衍生 Parquet 檔案 commit 進 repo。
- 讓預設 CI 依賴供應商憑證或付費歷史資料存取。

當授權允許內部共享時，可以為內部 CI 或員工維護私有鏡像。將它視為另一條獨立的營運路徑，而非公開測試資料標準的一部分。

## 新增資料集（Adding a new dataset）

1. 依上述工作流編整（curate）資料。
2. 寫下包含所有必備欄位的 `metadata.json`。
3. 小型資料：commit 到 `test_data/<source>/`。
4. 大型資料：將 Parquet 上傳到 R2，把校驗和加進 `test_data/large/checksums.json`。
5. user-fetched 資料：只 commit manifest 與抓取指示。來源與衍生資料留在 repo 與公開 R2 儲存桶之外。
6. 需要共享 testkit 存取時，在 `crates/testkit/src/common.rs` 加上路徑輔助函式。
7. 撰寫消費該資料集的測試。

user-fetched 資料偏好以下佈局：

```text
test_data/<source>/<slug>/
  metadata.json
  manifest.json
  README.md
```

以 `test_data/local/<source>/<slug>/` 作為產生產物的標準本機快取路徑。需要本機保留時，將原始供應商下載放在同一快取路徑下的兄弟 `vendor/` 目錄。

manifest 應機器可讀且穩定。它應捕捉在另一台機器上重現抓取與轉換步驟所需的最少資訊。

`metadata.json` 是溯源（provenance）、授權與再散布規則的權威。`manifest.json` 是抓取輸入、指令、快取位置與輸出檔案的權威。

建議的 manifest 欄位：

| 欄位                | 說明                                                 |
| ------------------- | ---------------------------------------------------- |
| `slug`              | 穩定的資料集識別碼。                                 |
| `vendor`            | 供應商或 venue（交易場所）名稱。                     |
| `source_type`       | `api`、`portal-download`、`purchased-archive` 等。   |
| `source_filters`    | 代碼、事件 ID、市場 ID、日期範圍或檔名。             |
| `target_files`      | 轉換後預期出現的 Nautilus Parquet 輸出檔案。         |
| `cache_dir`         | 相對於 `test_data/local/` 的本機輸出位置。           |
| `fetch_command`     | 建議的指令或腳本入口。                               |
| `transform_command` | 建議的本機轉換指令。                                 |
| `env`               | 必要的環境變數。                                     |
| `notes`             | 給使用者的簡短營運備註。                             |

依賴 user-fetched 資料的測試應：

- 與預設 CI 測試分開標記或分組。
- 本機資料集不存在時，以清楚訊息跳過。
- 除非使用者明確選擇加入，避免網路存取。
- 重用穩定的本機快取路徑，讓每台機器只抓取一次。

pytest 測試偏好這種防護：

```python
if not filepath.exists():
    pytest.skip(f"User-fetched test data not found: {filepath}")
```

對需要手動準備資料集的 Rust 測試，當該測試預期不在預設 CI 執行時，偏好 `#[ignore]`。

## 測試執行器循序化（Test runner serialization）

下載大型資料檔案的測試，會跨測試 binary 共享目標路徑。由於 `nextest` 在個別行程中執行每個 binary，對同一路徑的併發下載可能相互競爭。`.config/nextest.toml` 的 nextest 配置定義了 `max-threads = 1` 的 `large-data-tests` 群組，讓這些 binary 循序執行。

新增會下載大型共享檔案的測試 binary 時，把它加進群組過濾器：

```toml
[[profile.default.overrides]]
filter = 'binary(grid_mm_itch) | binary(orderbook_integration) | binary(your_new_binary)'
test-group = 'large-data-tests'
```

## 再生成資料集（Regenerating datasets）

當 schema 變更使大型 Parquet 檔案失效時，用下面的編整（curation）測試從原始來源資料再生成。再生成之後：

1. `sha256sum /tmp/<output_file>.parquet`
2. 以新的雜湊更新 `test_data/large/checksums.json`。
3. 更新對應的 `metadata.json`（sha256、size_bytes）。
4. 將 Parquet 檔案上傳到 R2。
5. Commit `checksums.json` 與 `metadata.json`（這也會讓 CI 快取失效）。

### ITCH AAPL L3 deltas

來源：來自 NASDAQ EMI 的 `01302019.NASDAQ_ITCH50.gz`（約 4.4 GB）。

```bash
# Download source (keep a local copy, this is a large file)
wget -O ~/Downloads/01302019.NASDAQ_ITCH50.gz \
  "https://emi.nasdaq.com/ITCH/Nasdaq%20ITCH/01302019.NASDAQ_ITCH50.gz"

# Curation test expects source at /tmp
ln -sf ~/Downloads/01302019.NASDAQ_ITCH50.gz /tmp/01302019.NASDAQ_ITCH50.gz

# Regenerate parquet (output: /tmp/itch_AAPL.XNAS_2019-01-30_deltas.parquet)
cargo test -p nautilus-testkit --lib test_curate_aapl_itch -- --ignored --nocapture
```

### Tardis Deribit BTC-PERPETUAL L2 deltas

來源：來自 [Tardis](https://tardis.dev/) 的 `tardis_deribit_incremental_book_L2_2020-04-01_BTC-PERPETUAL.csv.gz`。每月首日資料可作為免費樣本取得（無需 API key）。

```bash
# Download source (free sample, no API key needed)
wget -O test_data/large/tardis_deribit_incremental_book_L2_2020-04-01_BTC-PERPETUAL.csv.gz \
  "https://datasets.tardis.dev/v1/deribit/incremental_book_L2/2020/04/01/BTC-PERPETUAL.csv.gz"

# Regenerate parquet (output: /tmp/tardis_BTC-PERPETUAL.DERIBIT_2020-04-01_deltas.parquet)
cargo test -p nautilus-tardis test_curate_deribit_deltas -- --ignored --nocapture
```

## 教學測試資料（Tutorial test data）

部分教學與指南會載入使用者提供的市場資料。環境變數 `NAUTILUS_DATA_DIR` 會覆寫其基準資料路徑。以 `test_data/local/` 作為這些檔案的 repo 本地（被 git 忽略）位置。

### 目錄佈局（Directory layout）

```text
test_data/local/
  Binance/
    BTCUSDT_T_DEPTH_2022-11-01_depth_snap.csv
    BTCUSDT_T_DEPTH_2022-11-01_depth_update.csv
  Bybit/
    2024-12-01_XRPUSDT_ob500.data.zip
  HISTDATA/
    DAT_ASCII_EURUSD_T_202001.csv.gz
```

`test_data/local/` 目錄已被 gitignore。預期檔案不存在時，教學腳本會以缺少資料的訊息停止。

### 取得資料（Obtaining the data）

**Binance 深度快照（depth snapshot）**可從 [Binance 公開資料入口](https://data.binance.vision/)取得。下載 2022-11-01 的 BTCUSDT T_DEPTH 檔案，並將 snap 與 update CSV 放在 `test_data/local/Binance/` 之下。測試上，列的子集（如前 10,000 列）即已足夠。

**Bybit ob500 order book 資料**可從 Bybit CDN 取得：

```bash
curl -L "https://quote-saver.bycsi.com/orderbook/linear/XRPUSDT/2024-12-01_XRPUSDT_ob500.data.zip" \
  -o test_data/local/Bybit/2024-12-01_XRPUSDT_ob500.data.zip
```

完整檔案約 360 MB。測試上，解出前幾百行並重新打包成較小的 zip。

**HISTDATA tick 資料**可從 [histdata.com](https://www.histdata.com/) 取得。下載任一月份的 EUR/USD ASCII tick 資料，並將 CSV（或 `.csv.gz`）放在 `test_data/local/HISTDATA/` 之下。

### 執行教學（Running the tutorials）

建置 V2 Python 套件，然後從 repo 根目錄執行原始教學：

```bash
make build-debug
UV_PROJECT_ENVIRONMENT="$PWD/.venv" \
  NAUTILUS_DATA_DIR="$PWD/test_data/local" \
  uv run --project python --no-sync python docs/tutorials/backtest_orderbook_binance.py
UV_PROJECT_ENVIRONMENT="$PWD/.venv" \
  NAUTILUS_DATA_DIR="$PWD/test_data/local" \
  uv run --project python --no-sync python docs/tutorials/backtest_orderbook_bybit.py
```

## 舊版資料集（Legacy datasets）

這些資料集早於本政策，使用原始供應商格式（CSV/CSV.gz）且沒有 `metadata.json`。它們對既有測試仍然有效。新資料集應遵循上面的 Parquet 標準。

| 資料集                    | 來源    | 格式            | 位置                | 狀態           |
| ------------------------- | ------- | --------------- | ------------------- | -------------- |
| Tardis Deribit L2 deltas  | Tardis  | Parquet（大型） | `test_data/large/`  | 已編整（curated）|
| ITCH AAPL L3 deltas       | NASDAQ  | Parquet（大型） | `test_data/large/`  | 已編整（curated）|
| HISTDATA EURUSD.SIM quotes| HISTDATA| Parquet（大型） | `test_data/large/`  | 已遷移         |
| Tardis Deribit L2         | Tardis  | CSV（入庫）     | `test_data/tardis/` | 舊版           |
| Tardis Binance snapshots  | Tardis  | CSV.gz（大型）  | `test_data/large/`  | 舊版           |
| Tardis Bitmex trades      | Tardis  | CSV.gz（大型）  | `test_data/large/`  | 舊版           |

先前的 `nautechsystems/nautilus_data` 資料目錄（data catalog）對應到上面的 HISTDATA EURUSD.SIM Parquet 檔案。原始 HISTDATA CSV 檔案仍屬 user-fetched。

## 譯註

1. 「Test runner serialization」的 serialization 指**循序執行**（`max-threads = 1` 讓下載大型檔案的測試 binary 一次跑一個），不是資料序列化——glossary 的「序列化（serialization）」條目不適用於此節。
2. 原文「Adding a new dataset」清單七個項目、再生成流程五個步驟照常編號；「Curation workflow」各清單維持原文數字標記。
3. 本頁為 v2 原生頁面，無 v1 殘留。
4. 未登錄 glossary 的詞依以下方式處理（建議已列於翻譯報告，待裁決）：manifest、slug、pipeline、feed、check in、hosting（hosted）等保留英文，理由是與檔名／欄位／腳本生態詞直接綁定；curate（編整（curate / curated））、user-fetched（使用者自行取得）、entitlement（權限）、checksum（校驗和）、row group（列群組）、redistribution（再散布）、vendor（供應商）、bucket（儲存桶）採中譯（user-fetched／curate 括注）。文首對「legacy datasets」的頁內連結依 corpus 慣例改指原文錨點。
