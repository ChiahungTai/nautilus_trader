# docs/ — 理解 NautilusTrader 的主入口（行為契約權威）

**Docs 決定 CAPABILITY，source 只顯示 IMPLEMENTATION**——concepts 的宣稱是行為契約，原始碼資料結構不能推翻它。外部教學/訓練資料多為 v1（深路徑、舊 API 名），差異對照見 root `MIGRATION_V2.md`；實作側導航見 [../crates/AGENTS.md](../crates/AGENTS.md)。

## concepts/ — 領域概念（先讀這裡）

入口：`index.md`、`overview.md`、`architecture.md`；子目錄各有 `index.md`。依主題分組：

- **系統骨架**：overview、architecture、message_bus、cache、actors、strategies、adapters（adapter 元件模型）、configuration、logging、networking
- **交易域**：orders/、execution、positions、portfolio、accounting、order_book、instruments/
- **資料域**：data/、events/、custom_data、synthetics、continuous_futures、greeks、options
- **生命週期與恢復**：live、backtesting/、reconciliation、**event_sourcing**（v2 核心新概念）
- **平台**：rust、value_types、dst、reports、visualization

**狀態與恢復的三行契約**（`event_sourcing.md`）：event store 是 durable authority；cache 是 write-through projection（不是真相）；市場資料留在 data catalog（catalog ≠ event store）。event store 本體在 `crates/event_store`（Rust 內部），API 演進中。

## developer_guide/ — 開發者指南

`coding_standards.md`（格式/註解慣例）、`design_principles.md`、`environment_setup.md`、`rust.md` / `python.md` / `ffi.md`、`adapters.md` / `plugins.md`（adapter 與 plugin 開發）、`testing.md`＋`spec_data_testing.md` / `spec_exec_testing.md` / `test_datasets.md`、`benchmarking.md`、`releases.md`、`security.md`

## how_to/ — 任務導向（含 Rust 作者指南）

`write_rust_strategy.md`、`write_rust_actor.md`、`run_rust_backtest.md`、`run_rust_live_trading.md`、`configure_live_trading.md`（含 messagebus 配置段）、`get_started_lighter.md`、資料載入腳本範例（`loading_external_data.py`、`data_catalog_databento.py`）

## integrations/ — 各 venue 能力與設定

每個 adapter 一篇（binance.md、bybit.md、databento.md…）——查「某 venue 支援什麼」先來這裡，再對照該 adapter 的 Rust config。

## getting_started/ — 安裝與 quickstart

`installation.md`（wheel channels、`--pre`、v1/v2 不可同 venv）、`quickstart.py`、`backtest_high_level.py` / `backtest_low_level.py`——**high/low-level backtest 教學仍是 v1 寫法（MIGRATION_V2 明言待移植）**，照抄前以 stubs 與 examples/ 為準。

## tutorials/ — 策略教程

多為 v1 寫法（同上待移植）——當策略概念參考，API 用法以 stubs + `examples/` 為準。

## api_reference/ — Sphinx API docs 原始檔

按 domain 分（model/、adapters/、各引擎域）；由 `make docs-python` 建置。

## dev_templates/ — Rust 效能測試模板（criterion / iai）
