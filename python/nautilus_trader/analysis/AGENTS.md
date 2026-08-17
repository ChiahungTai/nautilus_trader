# analysis — 純 Python 報表 / 視覺化

Rust 側（`crates/analysis`）只提供 `PortfolioAnalyzer` / `PortfolioStatistics`；本目錄是其上的報表層，是 v2 少數真正的純 Python 區之一。

## 內容

- `tearsheet.py`：`create_tearsheet()`（從 BacktestEngine / BacktestResult 抽 equity / returns 產 HTML 報告）、`create_tearsheet_from_stats()`、各 `create_*_chart`、`register_chart` / `register_tearsheet_chart`（自訂圖表註冊表）
- `config.py`：`TearsheetChart` 家族（dataclass 式圖表宣告：Equity / Drawdown / MonthlyReturns / Distribution / RollingSharpe…）+ `GridLayout` + `TearsheetConfig`
- `reporter.py`：`ReportProvider`——從 catalog 讀 fills 產生報表
- `themes.py`：`get_theme` / `register_theme` / `list_themes` 主題註冊

## 邊界

- Depends on: core（版本 / iso8601）、model（BarType / AggregationSource 等）；backtest 僅 type-checking import（避免 runtime 迴圈）
- pandas + plotly 是依賴主體（可選依賴；其他 domain 不碰）
- 不做：績效計算本體（在 Rust `PortfolioAnalyzer`）——這裡只做呈現與報表組裝
