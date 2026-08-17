# nautilus_trader（Python 套件）— 薄 PyO3 shell + 少量純 Python 高階邏輯

v2 的 Python 套件是**極薄 control plane**：大多數 domain 只是 Rust 綁定的 re-export。行為契約的 truth 在 [crates/ workspace](../../crates/AGENTS.md)。

## 載入機制

- 每個 domain `__init__.py`：`from nautilus_trader._libnautilus.<domain> import *` → `_fixup.py` 的 `fixup_module_names()` 把 PyO3 型別的 `__module__` 重指到當前 domain（pickle 相容；守衛規則見 `_fixup.py`）
- `_libnautilus/` 是 maturin 建置出的 ext module（由 `crates/pyo3` 聚合；source tree 只含 `__init__.pyi`）
- `__init__.pyi` 全部是生成 stub——禁止手改（root AGENTS.md；生成源與流程見 [../AGENTS.md](../AGENTS.md)）

## 哪裡有真的 Python 邏輯（其餘 domain 全是 shell）

| 位置 | 內容 |
|---|---|
| `analysis/` | tearsheet 報表引擎、ReportProvider（pandas + plotly）——最大的純 Python 區 → [analysis/AGENTS.md](analysis/AGENTS.md) |
| `testkit/providers.py` | `TestInstrumentProvider`（測試 instruments 工廠）+ `TestDataProvider`（測試資料下載/轉換）；Rust 側另有 tester harness |
| `persistence/loaders.py` | CSV / Parquet 的 pandas loaders（注意：`ParquetDataCatalog` 本體在 Rust） |
| `core/datetime.py` | `unix_nanos_to_dt` / `dt_to_unix_nanos`（pandas 可選 fallback） |
| `config/` | 純聚合 re-export 各 domain 的 `*Config` 型別（無對應 Rust crate） |
| `adapters/binance/instruments.py` | async wrapper（唯一 adapter 例外）→ [adapters/AGENTS.md](adapters/AGENTS.md) |

## Domain → Rust crate 對應

- 同名對齊：common / core / data / execution / indicators / live / model / network / persistence / portfolio / risk / serialization / trading 等 → `crates/<同名>`
- `trading.Controller` 實際來自 `nautilus_system`（`PyController` 的掛載點）；event_store / plugin / cli 沒有 python 目錄
- 使用者 Python 擴充點：subclass `Strategy`（Rust `PyStrategy`）、`DataActor`、`Controller`；節點用 `live.LiveNode` / `backtest.BacktestEngine`（皆 Rust pyclass，v2 沒有 LiveEngine / Trader）

## 模組邊界（純 Python 檔之間）

- `config/` → 聚合多個 domain 的 Config；`analysis/` → core、model（backtest 僅 type-checking import）；`testkit/providers.py` → model、persistence（lazy）；`loaders.py` 無 sibling 依賴
- **不要在 shell domain 加新邏輯**——v2 的行為修改走 `crates/`（Rust）或上表既有純 Python 區
