# NT v2 學習文檔集（ai-analysis）

理解 NautilusTrader v2 的四軌道學習 corpus。**本 README 是跨 session 進度權威**——任一 session 開場讀表接續（afml 模式）。

| 軌道 | 內容 | 狀態 |
|---|---|---|
| 1. docs-zh 翻譯 | `docs/concepts/` 全量 105 頁 + Rust authoring 五檔 + developer_guide 全量 18 檔 → 繁中 | 🔶 **rc7 對帳中（2026-10-17 開弧；EP=`execution-plans/ep-docs-zh-reconciliation-rc7.md`）**——初譯 128/128 收案（2026-08-24）；merge 後 5 clean/120 drifted/3 manual，目標集合 137 頁（G0→Final 六波；EN universe＝原宣告範圍，含 7 頁範圍內新增） |
| 2. use-cases 導讀 | 量化公司日常 → call graph + class 清單 | ⬜ 未開工（下一波候選①） |
| 3. rust-study 練習場 | `rust-study/` 獨立 workspace：indicator → strategy → catalog → adapter | ⬜ 未開工（下一波候選②） |
| 4. crates 導覽 | `crates/<crate>/docs/` illustrate 式內部導覽 | ⬜ 未開工（下一波候選③） |
| 5. callstack corpus | `blueprint/` 三軌枚舉＋`callstack/` 14 鏈（`.tours/arch/` 14 族＋`archived/` 30 條 curated；106 tours 0 fails） | ✅ 完成收案（2026-08-24） |

## 下一波（待 user 排序；各需開新規劃 session）

- [ ] **候選① use-cases 導讀（軌道 2）——建議優先**：從 mosaic 實際消費場景反推要讀什麼（終極目標＝mosaic v2 全 Rust；優先序由 mosaic 消費點導出）
- [ ] **候選② rust-study 練習場（軌道 3）**：Rust 語言本身（indicator → strategy → catalog → adapter）
- [ ] **候選③ crates 導覽（軌道 4）**：逐 crate illustrate 式內部導覽
- [ ] 背景（隨 mosaic 進度觸發）：N4——mosaic 遷移 wave 推進時對應讀 NT 14 鏈（catalog→序列化/cache；indicator→value-types/bar-aggregation；SJ adapter→network/adapter-tester）

## 連結與錨點慣例（全 corpus 共用）

- **相對前綴按鏡像深度計算**：根層鏡像頁（`docs-zh/concepts/x.md`）連原文用 `../../../docs/...`、連 glossary/README 用 `../../`；子目錄鏡像頁（`docs-zh/concepts/<sub>/x.md`）連原文用 `../../../../docs/...`、連 glossary/README 用 `../../../`
- **行號僅供參考**：link text 可帶 `path:line` 資訊，但 fork main 持續 rebase on upstream nightly，行號會 rot——錨點以 **path + symbol** 為主（rg/LSP 可搜）
- **譯文內容中的內部連結一律連原文** `docs/` 路徑（原文恆存在、錨點穩定），中文版從本 README 導航
- **金句 blockquote**：原文關鍵句以 `>` blockquote 保留原文（afml 風格）
- **程式碼塊原樣不譯**；`:::note`/`:::tip` directive 保留語法只譯內容；表格逐欄譯（欄位名/型別保留原文）

## 軌道 1：docs-zh 翻譯進度

> 執行依據：[EP](execution-plans/ep-docs-zh-translation.md) · 譯名權威：[glossary](glossary.md) · 完成定義（gate 六項）見 EP S2

### concepts 根目錄（29）

| 頁 | 原文 | 譯文 | 狀態 |
|---|---|---|---|
| accounting | [docs](../docs/concepts/accounting.md) | [譯文](docs-zh/concepts/accounting.md) | ✅ |
| actors | [docs](../docs/concepts/actors.md) | [譯文](docs-zh/concepts/actors.md) | ✅ |
| adapters | [docs](../docs/concepts/adapters.md) | [譯文](docs-zh/concepts/adapters.md) | ✅ |
| architecture | [docs](../docs/concepts/architecture.md) | [譯文](docs-zh/concepts/architecture.md) | ✅ |
| behavioral_models | [docs](../docs/concepts/behavioral_models.md) | [譯文](docs-zh/concepts/behavioral_models.md) | ✅ |
| cache | [docs](../docs/concepts/cache.md) | [譯文](docs-zh/concepts/cache.md) | ✅ |
| configuration | [docs](../docs/concepts/configuration.md) | [譯文](docs-zh/concepts/configuration.md) | ✅ |
| continuous_futures | [docs](../docs/concepts/continuous_futures.md) | [譯文](docs-zh/concepts/continuous_futures.md) | ✅ |
| custom_data | [docs](../docs/concepts/custom_data.md) | [譯文](docs-zh/concepts/custom_data.md) | ✅ |
| dst | [docs](../docs/concepts/dst.md) | [譯文](docs-zh/concepts/dst.md) | ✅ |
| event_sourcing | [docs](../docs/concepts/event_sourcing.md) | [譯文](docs-zh/concepts/event_sourcing.md) | ✅ |
| greeks | [docs](../docs/concepts/greeks.md) | [譯文](docs-zh/concepts/greeks.md) | ✅ |
| index | [docs](../docs/concepts/index.md) | [譯文](docs-zh/concepts/index.md) | ✅ |
| live | [docs](../docs/concepts/live.md) | [譯文](docs-zh/concepts/live.md) | ✅ |
| logging | [docs](../docs/concepts/logging.md) | [譯文](docs-zh/concepts/logging.md) | ✅ |
| message_bus | [docs](../docs/concepts/message_bus.md) | [譯文](docs-zh/concepts/message_bus.md) | ✅ |
| networking | [docs](../docs/concepts/networking.md) | [譯文](docs-zh/concepts/networking.md) | ✅ |
| options | [docs](../docs/concepts/options.md) | [譯文](docs-zh/concepts/options.md) | ✅ |
| order_book | [docs](../docs/concepts/order_book.md) | [譯文](docs-zh/concepts/order_book.md) | ✅ |
| overview | [docs](../docs/concepts/overview.md) | [譯文](docs-zh/concepts/overview.md) | ✅ |
| portfolio | [docs](../docs/concepts/portfolio.md) | [譯文](docs-zh/concepts/portfolio.md) | ✅ |
| positions | [docs](../docs/concepts/positions.md) | [譯文](docs-zh/concepts/positions.md) | ✅ |
| python | [docs](../docs/concepts/python.md) | [譯文](docs-zh/concepts/python.md) | ✅ |
| reports | [docs](../docs/concepts/reports.md) | [譯文](docs-zh/concepts/reports.md) | ✅ |
| rust | [docs](../docs/concepts/rust.md) | [譯文](docs-zh/concepts/rust.md) | ✅ |
| strategies | [docs](../docs/concepts/strategies.md) | [譯文](docs-zh/concepts/strategies.md) | ✅ |
| synthetics | [docs](../docs/concepts/synthetics.md) | [譯文](docs-zh/concepts/synthetics.md) | ✅ |
| value_types | [docs](../docs/concepts/value_types.md) | [譯文](docs-zh/concepts/value_types.md) | ✅ |
| visualization | [docs](../docs/concepts/visualization.md) | [譯文](docs-zh/concepts/visualization.md) | ✅ |

### concepts/backtesting（10）

| 頁 | 原文 | 譯文 | 狀態 |
|---|---|---|---|
| accounts-and-margin | [docs](../docs/concepts/backtesting/accounts-and-margin.md) | [譯文](docs-zh/concepts/backtesting/accounts-and-margin.md) | ✅ |
| apis-and-runs | [docs](../docs/concepts/backtesting/apis-and-runs.md) | [譯文](docs-zh/concepts/backtesting/apis-and-runs.md) | ✅ |
| bar-execution | [docs](../docs/concepts/backtesting/bar-execution.md) | [譯文](docs-zh/concepts/backtesting/bar-execution.md) | ✅ |
| data-and-venues | [docs](../docs/concepts/backtesting/data-and-venues.md) | [譯文](docs-zh/concepts/backtesting/data-and-venues.md) | ✅ |
| execution-flow | [docs](../docs/concepts/backtesting/execution-flow.md) | [譯文](docs-zh/concepts/backtesting/execution-flow.md) | ✅ |
| fill-models | [docs](../docs/concepts/backtesting/fill-models.md) | [譯文](docs-zh/concepts/backtesting/fill-models.md) | ✅ |
| fill-prices-and-matching | [docs](../docs/concepts/backtesting/fill-prices-and-matching.md) | [譯文](docs-zh/concepts/backtesting/fill-prices-and-matching.md) | ✅ |
| index | [docs](../docs/concepts/backtesting/index.md) | [譯文](docs-zh/concepts/backtesting/index.md) | ✅ |
| simulation-modules | [docs](../docs/concepts/backtesting/simulation-modules.md) | [譯文](docs-zh/concepts/backtesting/simulation-modules.md) | ✅ |
| trade-execution | [docs](../docs/concepts/backtesting/trade-execution.md) | [譯文](docs-zh/concepts/backtesting/trade-execution.md) | ✅ |

### concepts/data（14）

| 頁 | 原文 | 譯文 | 狀態 |
|---|---|---|---|
| bar | [docs](../docs/concepts/data/bar.md) | [譯文](docs-zh/concepts/data/bar.md) | ✅ |
| catalog | [docs](../docs/concepts/data/catalog.md) | [譯文](docs-zh/concepts/data/catalog.md) | ✅ |
| funding_rate_update | [docs](../docs/concepts/data/funding_rate_update.md) | [譯文](docs-zh/concepts/data/funding_rate_update.md) | ✅ |
| index | [docs](../docs/concepts/data/index.md) | [譯文](docs-zh/concepts/data/index.md) | ✅ |
| index_price_update | [docs](../docs/concepts/data/index_price_update.md) | [譯文](docs-zh/concepts/data/index_price_update.md) | ✅ |
| instrument_close | [docs](../docs/concepts/data/instrument_close.md) | [譯文](docs-zh/concepts/data/instrument_close.md) | ✅ |
| instrument_status | [docs](../docs/concepts/data/instrument_status.md) | [譯文](docs-zh/concepts/data/instrument_status.md) | ✅ |
| mark_price_update | [docs](../docs/concepts/data/mark_price_update.md) | [譯文](docs-zh/concepts/data/mark_price_update.md) | ✅ |
| option_greeks | [docs](../docs/concepts/data/option_greeks.md) | [譯文](docs-zh/concepts/data/option_greeks.md) | ✅ |
| order_book_delta | [docs](../docs/concepts/data/order_book_delta.md) | [譯文](docs-zh/concepts/data/order_book_delta.md) | ✅ |
| order_book_deltas | [docs](../docs/concepts/data/order_book_deltas.md) | [譯文](docs-zh/concepts/data/order_book_deltas.md) | ✅ |
| order_book_depth | [docs](../docs/concepts/data/order_book_depth.md) | [譯文](docs-zh/concepts/data/order_book_depth.md) | ✅ |
| quote_tick | [docs](../docs/concepts/data/quote_tick.md) | [譯文](docs-zh/concepts/data/quote_tick.md) | ✅ |
| trade_tick | [docs](../docs/concepts/data/trade_tick.md) | [譯文](docs-zh/concepts/data/trade_tick.md) | ✅ |

### concepts/events（22）

| 頁 | 原文 | 譯文 | 狀態 |
|---|---|---|---|
| index | [docs](../docs/concepts/events/index.md) | [譯文](docs-zh/concepts/events/index.md) | ✅ |
| account_state | [docs](../docs/concepts/events/account_state.md) | [譯文](docs-zh/concepts/events/account_state.md) | ✅ |
| order_accepted | [docs](../docs/concepts/events/order_accepted.md) | [譯文](docs-zh/concepts/events/order_accepted.md) | ✅ |
| order_cancel_rejected | [docs](../docs/concepts/events/order_cancel_rejected.md) | [譯文](docs-zh/concepts/events/order_cancel_rejected.md) | ✅ |
| order_canceled | [docs](../docs/concepts/events/order_canceled.md) | [譯文](docs-zh/concepts/events/order_canceled.md) | ✅ |
| order_denied | [docs](../docs/concepts/events/order_denied.md) | [譯文](docs-zh/concepts/events/order_denied.md) | ✅ |
| order_emulated | [docs](../docs/concepts/events/order_emulated.md) | [譯文](docs-zh/concepts/events/order_emulated.md) | ✅ |
| order_expired | [docs](../docs/concepts/events/order_expired.md) | [譯文](docs-zh/concepts/events/order_expired.md) | ✅ |
| order_fill_voided | [docs](../docs/concepts/events/order_fill_voided.md) | [譯文](docs-zh/concepts/events/order_fill_voided.md) | ✅ |
| order_filled | [docs](../docs/concepts/events/order_filled.md) | [譯文](docs-zh/concepts/events/order_filled.md) | ✅ |
| order_initialized | [docs](../docs/concepts/events/order_initialized.md) | [譯文](docs-zh/concepts/events/order_initialized.md) | ✅ |
| order_modify_rejected | [docs](../docs/concepts/events/order_modify_rejected.md) | [譯文](docs-zh/concepts/events/order_modify_rejected.md) | ✅ |
| order_pending_cancel | [docs](../docs/concepts/events/order_pending_cancel.md) | [譯文](docs-zh/concepts/events/order_pending_cancel.md) | ✅ |
| order_pending_update | [docs](../docs/concepts/events/order_pending_update.md) | [譯文](docs-zh/concepts/events/order_pending_update.md) | ✅ |
| order_rejected | [docs](../docs/concepts/events/order_rejected.md) | [譯文](docs-zh/concepts/events/order_rejected.md) | ✅ |
| order_released | [docs](../docs/concepts/events/order_released.md) | [譯文](docs-zh/concepts/events/order_released.md) | ✅ |
| order_submitted | [docs](../docs/concepts/events/order_submitted.md) | [譯文](docs-zh/concepts/events/order_submitted.md) | ✅ |
| order_triggered | [docs](../docs/concepts/events/order_triggered.md) | [譯文](docs-zh/concepts/events/order_triggered.md) | ✅ |
| order_updated | [docs](../docs/concepts/events/order_updated.md) | [譯文](docs-zh/concepts/events/order_updated.md) | ✅ |
| position_changed | [docs](../docs/concepts/events/position_changed.md) | [譯文](docs-zh/concepts/events/position_changed.md) | ✅ |
| position_closed | [docs](../docs/concepts/events/position_closed.md) | [譯文](docs-zh/concepts/events/position_closed.md) | ✅ |
| position_opened | [docs](../docs/concepts/events/position_opened.md) | [譯文](docs-zh/concepts/events/position_opened.md) | ✅ |

### concepts/execution（4；W0 結構遷移自 concepts/{execution,reconciliation}.md——節 mapping 見 reports/docs-zh-reconciliation/w0-mapping.md）

| 頁 | 原文 | 譯文 | 狀態 |
|---|---|---|---|
| index | [docs](../docs/concepts/execution/index.md) | [譯文](docs-zh/concepts/execution/index.md) | ✅ |
| reconciliation | [docs](../docs/concepts/execution/reconciliation.md) | [譯文](docs-zh/concepts/execution/reconciliation.md) | ✅ |
| algorithms | [docs](../docs/concepts/execution/algorithms.md) | [譯文](docs-zh/concepts/execution/algorithms.md) | ✅ |
| policies | [docs](../docs/concepts/execution/policies.md) | [譯文](docs-zh/concepts/execution/policies.md) | ✅ |

### concepts/instruments（20）

| 頁 | 原文 | 譯文 | 狀態 |
|---|---|---|---|
| betting_instrument | [docs](../docs/concepts/instruments/betting_instrument.md) | [譯文](docs-zh/concepts/instruments/betting_instrument.md) | ✅ |
| binary_option | [docs](../docs/concepts/instruments/binary_option.md) | [譯文](docs-zh/concepts/instruments/binary_option.md) | ✅ |
| cfd | [docs](../docs/concepts/instruments/cfd.md) | [譯文](docs-zh/concepts/instruments/cfd.md) | ✅ |
| commodity | [docs](../docs/concepts/instruments/commodity.md) | [譯文](docs-zh/concepts/instruments/commodity.md) | ✅ |
| crypto_future | [docs](../docs/concepts/instruments/crypto_future.md) | [譯文](docs-zh/concepts/instruments/crypto_future.md) | ✅ |
| crypto_futures_spread | [docs](../docs/concepts/instruments/crypto_futures_spread.md) | [譯文](docs-zh/concepts/instruments/crypto_futures_spread.md) | ✅ |
| crypto_option | [docs](../docs/concepts/instruments/crypto_option.md) | [譯文](docs-zh/concepts/instruments/crypto_option.md) | ✅ |
| crypto_option_spread | [docs](../docs/concepts/instruments/crypto_option_spread.md) | [譯文](docs-zh/concepts/instruments/crypto_option_spread.md) | ✅ |
| crypto_perpetual | [docs](../docs/concepts/instruments/crypto_perpetual.md) | [譯文](docs-zh/concepts/instruments/crypto_perpetual.md) | ✅ |
| currency_pair | [docs](../docs/concepts/instruments/currency_pair.md) | [譯文](docs-zh/concepts/instruments/currency_pair.md) | ✅ |
| equity | [docs](../docs/concepts/instruments/equity.md) | [譯文](docs-zh/concepts/instruments/equity.md) | ✅ |
| futures_contract | [docs](../docs/concepts/instruments/futures_contract.md) | [譯文](docs-zh/concepts/instruments/futures_contract.md) | ✅ |
| futures_spread | [docs](../docs/concepts/instruments/futures_spread.md) | [譯文](docs-zh/concepts/instruments/futures_spread.md) | ✅ |
| index | [docs](../docs/concepts/instruments/index.md) | [譯文](docs-zh/concepts/instruments/index.md) | ✅ |
| index_instrument | [docs](../docs/concepts/instruments/index_instrument.md) | [譯文](docs-zh/concepts/instruments/index_instrument.md) | ✅ |
| option_contract | [docs](../docs/concepts/instruments/option_contract.md) | [譯文](docs-zh/concepts/instruments/option_contract.md) | ✅ |
| option_spread | [docs](../docs/concepts/instruments/option_spread.md) | [譯文](docs-zh/concepts/instruments/option_spread.md) | ✅ |
| perpetual_contract | [docs](../docs/concepts/instruments/perpetual_contract.md) | [譯文](docs-zh/concepts/instruments/perpetual_contract.md) | ✅ |
| synthetic_instrument | [docs](../docs/concepts/instruments/synthetic_instrument.md) | [譯文](docs-zh/concepts/instruments/synthetic_instrument.md) | ✅ |
| tokenized_asset | [docs](../docs/concepts/instruments/tokenized_asset.md) | [譯文](docs-zh/concepts/instruments/tokenized_asset.md) | ✅ |

### concepts/orders（12）

| 頁 | 原文 | 譯文 | 狀態 |
|---|---|---|---|
| advanced | [docs](../docs/concepts/orders/advanced.md) | [譯文](docs-zh/concepts/orders/advanced.md) | ✅ |
| emulated | [docs](../docs/concepts/orders/emulated.md) | [譯文](docs-zh/concepts/orders/emulated.md) | ✅ |
| index | [docs](../docs/concepts/orders/index.md) | [譯文](docs-zh/concepts/orders/index.md) | ✅ |
| limit | [docs](../docs/concepts/orders/limit.md) | [譯文](docs-zh/concepts/orders/limit.md) | ✅ |
| limit_if_touched | [docs](../docs/concepts/orders/limit_if_touched.md) | [譯文](docs-zh/concepts/orders/limit_if_touched.md) | ✅ |
| market | [docs](../docs/concepts/orders/market.md) | [譯文](docs-zh/concepts/orders/market.md) | ✅ |
| market_if_touched | [docs](../docs/concepts/orders/market_if_touched.md) | [譯文](docs-zh/concepts/orders/market_if_touched.md) | ✅ |
| market_to_limit | [docs](../docs/concepts/orders/market_to_limit.md) | [譯文](docs-zh/concepts/orders/market_to_limit.md) | ✅ |
| stop_limit | [docs](../docs/concepts/orders/stop_limit.md) | [譯文](docs-zh/concepts/orders/stop_limit.md) | ✅ |
| stop_market | [docs](../docs/concepts/orders/stop_market.md) | [譯文](docs-zh/concepts/orders/stop_market.md) | ✅ |
| trailing_stop_limit | [docs](../docs/concepts/orders/trailing_stop_limit.md) | [譯文](docs-zh/concepts/orders/trailing_stop_limit.md) | ✅ |
| trailing_stop_market | [docs](../docs/concepts/orders/trailing_stop_market.md) | [譯文](docs-zh/concepts/orders/trailing_stop_market.md) | ✅ |

### Rust authoring（5；concepts/rust.md 已列於根目錄表）

| 頁 | 原文 | 譯文 | 狀態 |
|---|---|---|---|
| how_to/run_rust_backtest | [docs](../docs/how_to/run_rust_backtest.md) | [譯文](docs-zh/how_to/run_rust_backtest.md) | ✅ |
| how_to/run_rust_live_trading | [docs](../docs/how_to/run_rust_live_trading.md) | [譯文](docs-zh/how_to/run_rust_live_trading.md) | ✅ |
| how_to/write_rust_actor | [docs](../docs/how_to/write_rust_actor.md) | [譯文](docs-zh/how_to/write_rust_actor.md) | ✅ |
| how_to/write_rust_strategy | [docs](../docs/how_to/write_rust_strategy.md) | [譯文](docs-zh/how_to/write_rust_strategy.md) | ✅ |
| developer_guide/rust | [docs](../docs/developer_guide/rust.md) | [譯文](docs-zh/developer_guide/rust.md) | ✅ |

### developer_guide 其餘（21；使用者 2026-08-19 決策全譯——學習 NT 開發與測試流程）

| 頁 | 原文 | 譯文 | 狀態 |
|---|---|---|---|
| adapters | [docs](../docs/developer_guide/adapters.md) | [譯文](docs-zh/developer_guide/adapters.md) | ✅ |
| benchmarking | [docs](../docs/developer_guide/benchmarking.md) | [譯文](docs-zh/developer_guide/benchmarking.md) | ✅ |
| callback_dispatch | [docs](../docs/developer_guide/callback_dispatch.md) | [譯文](docs-zh/developer_guide/callback_dispatch.md) | ✅ |
| coding_standards | [docs](../docs/developer_guide/coding_standards.md) | [譯文](docs-zh/developer_guide/coding_standards.md) | ✅ |
| design_principles | [docs](../docs/developer_guide/design_principles.md) | [譯文](docs-zh/developer_guide/design_principles.md) | ✅ |
| docs | [docs](../docs/developer_guide/docs.md) | [譯文](docs-zh/developer_guide/docs.md) | ✅ |
| environment_setup | [docs](../docs/developer_guide/environment_setup.md) | [譯文](docs-zh/developer_guide/environment_setup.md) | ✅ |
| ffi | [docs](../docs/developer_guide/ffi.md) | [譯文](docs-zh/developer_guide/ffi.md) | ✅ |
| index | [docs](../docs/developer_guide/index.md) | [譯文](docs-zh/developer_guide/index.md) | ✅ |
| markdown_style | [docs](../docs/developer_guide/markdown_style.md) | [譯文](docs-zh/developer_guide/markdown_style.md) | ✅ |
| plugins | [docs](../docs/developer_guide/plugins.md) | [譯文](docs-zh/developer_guide/plugins.md) | ✅ |
| python | [docs](../docs/developer_guide/python.md) | [譯文](docs-zh/developer_guide/python.md) | ✅ |
| python_adapters | [docs](../docs/developer_guide/python_adapters.md) | [譯文](docs-zh/developer_guide/python_adapters.md) | ✅ |
| releases | [docs](../docs/developer_guide/releases.md) | [譯文](docs-zh/developer_guide/releases.md) | ✅ |
| runtime_conformance | [docs](../docs/developer_guide/runtime_conformance.md) | [譯文](docs-zh/developer_guide/runtime_conformance.md) | ✅ |
| security | [docs](../docs/developer_guide/security.md) | [譯文](docs-zh/developer_guide/security.md) | ✅ |
| shell | [docs](../docs/developer_guide/shell.md) | [譯文](docs-zh/developer_guide/shell.md) | ✅ |
| spec_data_testing | [docs](../docs/developer_guide/spec_data_testing.md) | [譯文](docs-zh/developer_guide/spec_data_testing.md) | ✅ |
| spec_exec_testing | [docs](../docs/developer_guide/spec_exec_testing.md) | [譯文](docs-zh/developer_guide/spec_exec_testing.md) | ✅ |
| test_datasets | [docs](../docs/developer_guide/test_datasets.md) | [譯文](docs-zh/developer_guide/test_datasets.md) | ✅ |
| testing | [docs](../docs/developer_guide/testing.md) | [譯文](docs-zh/developer_guide/testing.md) | ✅ |

狀態：⬜ 未開始 · 🔶 部分完成（附已完成節）· ✅ 完成（全節 + gate + 連結檢查通過）

## 每頁 gate（完成定義，六項）

1. 全節翻譯（對照原文無略節；`:::` directive 語法完整）
2. 譯註涵蓋該頁 v1 殘留（若有：rg 該頁 `nautilus_trader\.(model|common)\.` 深 import）
3. glossary 一致性：`python3 ai-analysis/scripts/term_gate.py`（179 strict B 詞對 longest-match 檢查；碰撞詞為 advisory，見 glossary 決策原則 5）
4. `python3 ai-analysis/scripts/link_check.py` 本檔連結全綠
5. 本表更新（✅）
6. commit（`git add ai-analysis/`）

## drift 使用說明（rebase 後必跑）

`python3 ai-analysis/scripts/link_check.py --drift` 對每個已譯頁，以其檔頭「最後對齊 `<hash>`」跑 `git diff` 檢查對應原文：

- `[OK] N clean / 0 drifted`：全部譯文與原文同步，無事可做
- `[DRIFT] <頁>`：原文在譯文對齊後被 upstream 改過 → 排程重譯/補譯該頁的變動節，完成後更新檔頭 hash
- `[MANUAL] <頁>`：對齊 hash 因 rebase 後 gc 變 unreachable → 該頁人工比對原文（導讀+節標題掃一遍），完成後以當下 HEAD 更新檔頭 hash
- upstream **新增** concepts 頁不會出現在 drift（無對應譯文）→ 每次 rebase 後另跑 `fd -e md . docs/concepts/ | wc -l` 與本表行數對帳

