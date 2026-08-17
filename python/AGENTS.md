# python/ — Python workspace：建置、stubs、測試

`nautilus_trader` Python 套件的 workspace：PyO3 綁定套件（maturin 建置）+ 少量純 Python 高階邏輯 + 測試。套件架構與「哪裡有真 Python 邏輯」見 [nautilus_trader/AGENTS.md](nautilus_trader/AGENTS.md)。

## 建置

- 工具鏈 **uv**（版本 pin 在 root `tools.toml`）；build backend **maturin**（精確 pin 於 `pyproject.toml`；CI 由 root `scripts/maturin-version.bash` 校驗）
- `make build` / `make build-debug`（root Makefile；maturin develop --release / dev profile）
- root `patches/`：`pyo3-stub-gen` 的本地 vendored patch（上游支援後移除）——動 stub 生成前先讀 `patches/README.md`

## 生成物（禁止手改——root AGENTS.md 規則：改生成源，不改生成物）

- `.pyi` stubs：`generate_stubs.py`（pyo3-stub-gen 產生後做重定位/修補）→ `make py-stubs`；`make check-generated-drift` 檢查生成物與提交一致
- Python docstrings：`generate_docstrings.py` 掃 `crates/*/src/python/` 的 `py_*` wrapper，把 Rust doc comment 轉寫進 Python（丟 `# Panics`、保留 `# Errors` / `# Safety`）

## 測試

- `tests/`：`unit/`（依模組分：adapters、backtest、model…）+ `integration/` + `acceptance/`；root 另有 `providers.py` / `stubs.py`
- 標準跑法：`make pytest`（root Makefile；會先 build-debug）
- `tests/conftest.py`：session 級 autouse `bypass_logging` + 基本 fixtures（trader_id / strategy_id / venue / 貨幣 / instrument id）
- lint / type：ruff、mypy

## 服務（整合測試用）

`make init-db` / `init-services` / `start-services` / `stop-services`（PostgreSQL；schema 在 root `schema/sql/`）
