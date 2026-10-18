# 回測（Backtesting）

> 原文：[docs/concepts/backtesting/index.md](../../../../docs/concepts/backtesting/index.md) · 最後對齊 `55c0e82053` · EN blob: `15a7bcaa09b69acba64256201b29367018dec454`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁是 backtesting 子目錄的群入口：先確立回測（backtesting）與即時交易（live trading）共用同一套核心元件的定位，再以兩個 API 層級（高階 `BacktestNode`／低階 `BacktestEngine`）分流，給出八頁的建議閱讀順序（側邊欄是字母序，與此不同），並指向模擬模組（simulation module）頁。實作面對應 `crates/backtest` 的 Rust 回測引擎與其 Python 套件根 API——研究迴圈（策略開發 → 回測 → 分析，如 mosaic 的回測工作流）直接消費的就是這一層 API。

## 正文

回測（backtesting）以歷史資料模擬交易，使用與即時交易（live trading）相同的核心元件。這些元件包括：
內建各引擎、`Cache`、[MessageBus](../../../../docs/concepts/message_bus.md)、`Portfolio`、
[Actors](../../../../docs/concepts/actors.md)、[Strategies](../../../../docs/concepts/strategies.md)、
[執行演算法（execution algorithm）](../../../../docs/concepts/execution/algorithms.md)以及使用者自訂模組。

> Backtesting simulates trading against historical data with the same core components as live trading.

`BacktestEngine` 處理一串歷史資料。資料流耗盡時，引擎會產生結果與績效指標供分析。NautilusTrader
的回測提供兩個 API 層級：

| API 層級 | 使用時機 |
| -------- | -------- |
| 高階 | 你想要 `BacktestNode`、配置物件、資料目錄（data catalog）與批次執行。 |
| 低階 | 你想要直接控制 `BacktestEngine` 並手動設置元件。 |

本節描述 Rust 回測引擎及其 Python 套件根 API。

## 閱讀指南

產生的側邊欄可能按字母排序這些頁面。從頭到尾閱讀本節時，請使用以下順序：

| 步驟 | 頁面 | 用途 |
| ------ | ---------------------------------------------------- | -------------------------------- |
| 1 | [API 與重複執行](../../../../docs/concepts/backtesting/apis-and-runs.md) | 選擇 API 層級、載入資料、跑批次。 |
| 2 | [資料與 venue](../../../../docs/concepts/backtesting/data-and-venues.md) | 讓資料粒度與 venue 的 `book_type` 匹配。 |
| 3 | [執行流](../../../../docs/concepts/backtesting/execution-flow.md) | 理解順序安排、計時器與 trade ID。 |
| 4 | [成交（fill）價與撮合](../../../../docs/concepts/backtesting/fill-prices-and-matching.md) | 理解確定性的撮合行為。 |
| 5 | [Trade 執行](../../../../docs/concepts/backtesting/trade-execution.md) | 使用 trade tick、主動方（aggressor side）與佇列。 |
| 6 | [Bar 執行](../../../../docs/concepts/backtesting/bar-execution.md) | 使用 bar、OHLC 順序與 bar 時序。 |
| 7 | [成交（fill）模型（fill model）](../../../../docs/concepts/backtesting/fill-models.md) | 配置滑價與機率性成交（fill）。 |
| 8 | [帳戶與保證金](../../../../docs/concepts/backtesting/accounts-and-margin.md) | 配置資金費用（funding）、餘額與保證金模型。 |

## 模擬模組

[模擬模組（simulation module）](../../../../docs/concepts/backtesting/simulation-modules.md)涵蓋模組配置、生命週期、失敗處理，以及內建的 FX 展期（rollover）與 CFD swap 行為。

## 相關指南

- [Strategies](../../../../docs/concepts/strategies.md)：開發要回測的 strategy。
- [Visualization](../../../../docs/concepts/visualization.md)：從回測結果產生 tearsheet。
- [Reports](../../../../docs/concepts/reports.md)：分析回測績效資料。

## 譯註

- 「Python 套件根 API」指從 `nautilus_trader` 套件根 import 的公開 API（如 `from nautilus_trader.backtest import BacktestEngine`）；本群頁面的程式碼範例均已採此 v2 慣例，無 v1 深層 import（`nautilus_trader.model.`／`nautilus_trader.common.`）殘留。
- 閱讀順序表的設計：先選 API 與資料（步驟 1-2），再進入撮合行為（步驟 3-6），最後微調成交（fill）假設與帳戶（步驟 7-8）；步驟 4-6 三頁互相交叉引用，可按需要跳讀。
