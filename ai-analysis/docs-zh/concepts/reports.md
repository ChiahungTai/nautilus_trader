# 報表（Reports）

> 原文：[docs/concepts/reports.md](../../../docs/concepts/reports.md) · 最後對齊 `55c0e82053`
> EN blob: `cc6e611baca2bf9353ede39fca940a432bd560da`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 報表體系的完整指南：`ReportProvider` 將快取中的委託（order）、成交（fill）、部位（position）與帳戶狀態轉為 pandas DataFrame，供績效評估、執行品質分析與損益（PnL）會計驗證。內容依序涵蓋五種報表（委託（order）／委託（order）成交（fill）／成交（fill）／部位（position）／帳戶）的欄位定義、多幣別與快照的損益（PnL）會計考量（同一 ID 重開（reopen）時快照保留歷史損益（PnL），兩種 OMS 皆適用）、回測執行後分析（結果統計與 tearsheet 視覺化）、即時交易（live trading）定期產報的模式，以及與其他元件的整合。tearsheet 的視覺化呈現見 [Visualization](../../../docs/concepts/visualization.md)，統計量本身的定義見 [Portfolio](../../../docs/concepts/portfolio.md)。

## 正文

本指南說明 `ReportProvider` 報表如何支援投資組合（portfolio）分析、損益（PnL）會計與回測執行後分析。

## 總覽

`ReportProvider` 將快取中的委託（order）、成交（fill）、部位（position）與帳戶狀態轉為 pandas
DataFrame，供分析與視覺化。這些報表協助你評估策略績效、分析執行品質並驗證損益（PnL）會計。回測（backtesting）與即時交易（live trading）提供相同的報表，使兩者的績效評估與策略比較保持一致。

報表可用兩種方式產生：

- **回測方法**：`BacktestEngine.generate_orders_report()` 及其同族方法讀取引擎自身的快取。`BacktestNode` 暴露相同方法，第一個參數為 run 配置 ID。
- **直接使用 `ReportProvider`**：傳入任意委託（order）或部位（position）集合，例如 live 節點的快取，或過濾後的快取查詢。

沒有符合資料時，每個方法都回傳空 DataFrame。

> Each method returns an empty DataFrame when no matching data exists.

報表產生需要 pandas，`nautilus_trader.analysis` 會惰性（lazy）import 它：未安裝 pandas 時模組仍可
import，`ImportError` 會延遲到你產生報表時才浮現。`visualization` extra 會一併安裝。

## 可用報表

`ReportProvider` 提供靜態方法，從交易資料回傳 pandas DataFrame。每份報表各有自己的欄位與索引供分析
使用。

### 委託（order）報表

產生所有委託（order）的完整視圖：

```python
from nautilus_trader.analysis import ReportProvider

# From a completed backtest run
orders_report = engine.generate_orders_report()

# Or from any cache, such as a live node's
orders_report = ReportProvider.generate_orders_report(cache.orders())
```

回傳 `pd.DataFrame`。欄位包括：

| 欄位              | 說明                                                 |
| ----------------- | ---------------------------------------------------- |
| `client_order_id` | 索引——唯一委託（order）識別碼。                      |
| `instrument_id`   | 交易用金融商品（instrument）。                       |
| `strategy_id`     | 建立該委託（order）的 strategy。                     |
| `trader_id`       | 交易者識別碼。                                       |
| `account_id`      | 帳戶識別碼（若已指派）。                             |
| `venue_order_id`  | venue（交易場所）指派的委託（order）ID（若已接受）。 |
| `side`            | BUY 或 SELL。                                        |
| `type`            | MARKET、LIMIT 等。                                   |
| `status`          | 當前委託（order）狀態。                              |
| `quantity`        | 原始委託（order）數量（字串）。                      |
| `filled_qty`      | 已成交（fill）數量（字串）。                                 |
| `price`           | 限價（字串，依委託（order）類型而定）。              |
| `avg_px`          | 平均成交（fill）價（字串，若已成交（fill））。                       |
| `time_in_force`   | 有效時間（time-in-force）指示。                      |
| `ts_init`         | 委託（order）初始化時間戳（Unix 奈秒）。             |
| `ts_last`         | 最後更新時間戳（Unix 奈秒）。                        |

額外欄位依委託（order）類型而異，例如停損單（stop order）的 `trigger_price` 與 GTD
委託（order）的 `expire_time_ns`。完整欄位清單見 `Order.to_dict()`。

### 委託（order）成交（fill）報表

提供已成交（fill）委託（order）的摘要（**每筆委託（order）一列**）：

```python
# From a completed backtest run
fills_report = engine.generate_order_fills_report()

# Or from any cache
fills_report = ReportProvider.generate_order_fills_report(cache.orders())
```

此報表僅包含 `filled_qty > 0` 的委託（order）；欄位與委託（order）報表相同、過濾為已執行的
委託（order），且會將 `ts_init` 與 `ts_last` 轉為 datetime 物件以便分析。

### 成交（fill）報表

詳列個別成交（fill）事件（**每筆成交（fill）一列**）：

```python
# From a completed backtest run
fills_report = engine.generate_fills_report()

# Or from any cache
fills_report = ReportProvider.generate_fills_report(cache.orders())
```

回傳 `pd.DataFrame`。欄位包括：

| 欄位              | 說明                                  |
| ----------------- | ------------------------------------- |
| `client_order_id` | 索引——委託（order）識別碼。           |
| `trade_id`        | 唯一 trade／成交（fill）識別碼。      |
| `venue_order_id`  | venue 指派的委託（order）ID。         |
| `instrument_id`   | 交易用金融商品（instrument）。        |
| `strategy_id`     | 建立該委託（order）的 strategy。      |
| `account_id`      | 帳戶識別碼。                          |
| `position_id`     | 關聯的部位（position）ID（若適用）。  |
| `order_side`      | BUY 或 SELL。                         |
| `order_type`      | 委託（order）類型（MARKET、LIMIT 等）。|
| `last_px`         | 成交（fill）執行價（字串）。          |
| `last_qty`        | 成交（fill）執行數量（字串）。        |
| `currency`        | 成交（fill）的幣別。                  |
| `liquidity_side`  | MAKER 或 TAKER。                      |
| `commission`      | 手續費金額與幣別（字串）。            |
| `ts_event`        | 成交（fill）時間戳（datetime）。      |
| `ts_init`         | 初始化時間戳（datetime）。            |

完整欄位清單見 `OrderFilled.to_dict()`。此報表會丟棄其 `type` 欄。

### 部位（position）報表

部位（position）分析（含快照）：

```python
# From a completed backtest run, which includes snapshots automatically
positions_report = engine.generate_positions_report()

# Or from any cache
positions_report = ReportProvider.generate_positions_report(
    positions=cache.positions(),
    snapshots=cache.position_snapshots(),  # Needed for NETTING OMS totals
)
```

回傳 `pd.DataFrame`。欄位包括：

| 欄位                | 說明                                                |
| ------------------- | --------------------------------------------------- |
| `position_id`       | 索引——唯一部位（position）識別碼。                  |
| `instrument_id`     | 交易用金融商品（instrument）。                      |
| `strategy_id`       | 管理該部位（position）的 strategy。                 |
| `trader_id`         | 交易者識別碼。                                      |
| `account_id`        | 帳戶識別碼。                                        |
| `opening_order_id`  | 開立該部位（position）的委託（order）ID。           |
| `closing_order_id`  | 平掉該部位（position）的委託（order）ID。           |
| `entry`             | 進場方向（BUY 或 SELL）。                           |
| `side`              | 部位（position）方向（LONG、SHORT 或 FLAT）。       |
| `quantity`          | 當前部位（position）規模（字串）。                  |
| `peak_qty`          | 達到的最大規模（字串）。                            |
| `avg_px_open`       | 平均進場價（float）。                               |
| `avg_px_close`      | 平均出場價（float，若已平倉）。                     |
| `commissions`       | 已支付的手續費，每幣別一項（list）。                |
| `realized_pnl`      | 以成本貨幣（cost currency）計的已實現損益（PnL）（字串）。 |
| `realized_return`   | 已實現報酬，比率形式（float），故 `0.05` 即 5%。    |
| `ts_init`           | 部位（position）初始化時間戳（Unix 奈秒）。         |
| `ts_opened`         | 開倉時間戳（datetime）。                            |
| `ts_last`           | 最後更新時間戳（Unix 奈秒）。                       |
| `ts_closed`         | 平倉時間戳（datetime 或 NA）。                      |
| `duration_ns`       | 部位（position）持續時間（奈秒）。                  |
| `is_snapshot`       | 是否為歷史快照。                                    |

快照列以從原始部位（position）ID 衍生出的生成 ID 索引。請用 `is_snapshot` 而非索引來區分歸檔週期與
live 部位（position）。完整欄位清單見 `Position.to_dict()`。此報表會丟棄 `signed_qty`、
`base_currency`、`quote_currency` 與 `settlement_currency`。

> Snapshot rows are indexed by a generated ID derived from the original position ID. Use `is_snapshot` rather
> than the index to separate archived cycles from live positions.

### 帳戶報表

追蹤帳戶餘額與保證金隨時間的變化：

```python
from nautilus_trader.model import Venue

venue = Venue("BINANCE")

# From a completed backtest run
account_report = engine.generate_account_report(venue=venue)

# Or from any cache
account_report = ReportProvider.generate_account_report(cache.account_for_venue(venue))
```

`BacktestEngine.generate_account_report()` 需要 `venue` 或 `account_id`，兩者皆省略時拋出
`ValueError`。兩者同時提供時 `account_id` 優先；未知帳戶則回傳空 DataFrame。

回傳 `pd.DataFrame`。欄位包括：

| 欄位             | 說明                                   |
| ---------------- | -------------------------------------- |
| `ts_event`       | 索引——帳戶狀態變更的時間戳。           |
| `account_id`     | 帳戶識別碼。                           |
| `account_type`   | 帳戶類型（例如 CASH、MARGIN）。        |
| `base_currency`  | 帳戶的基準貨幣（base currency）。      |
| `total`          | 總餘額金額（字串）。                   |
| `free`           | 可用餘額（字串）。                     |
| `locked`         | 委託（order）中鎖定的餘額（字串）。    |
| `currency`       | 餘額的幣別。                           |
| `reported`       | 餘額是否由 venue 回報。                |
| `margins`        | 保證金資訊（list，若適用）。           |
| `info`           | 額外的 venue 專屬資訊。                |

每列代表一筆餘額條目。多幣別帳戶在每個帳戶狀態事件會產生多列。

## 損益（PnL）會計考量

損益（PnL）會計取決於部位（position）計算、幣別與快照。

### 基於部位（position）的損益（PnL）

- **已實現損益（PnL）**：在部位（position）部分或全部平倉時計算。
- **未實現損益（PnL）**：以現價逐日盯市（mark-to-market）。`Position.unrealized_pnl(last)`
  以給定的 `Price` 對開倉中的部位（position）進行標記。
- **手續費影響**：只有當手續費屬於部位（position）的成本貨幣（cost currency）時才計入。現貨貨幣對的
  基準貨幣（base currency）手續費會改為調整部位（position）規模，見
  [Positions](../../../docs/concepts/positions.md)。

:::warning
已平倉的部位（position）以同一 ID 重開（reopen）時，部位（position）快照會保留歷史損益（PnL）——無論
`NETTING` 或 `HEDGING` 委託（order）管理系統（order management system，OMS）皆適用。**請在報表中納入
快照**，才能準確計算總損益（PnL）。重開（reopen）與翻轉（flip）行為見
[Position snapshotting](../../../docs/concepts/positions.md#position-snapshotting)。
:::

### 多幣別會計

處理多幣別時：

- 每個部位（position）以自身的成本貨幣（cost currency）追蹤損益（PnL）：線性合約為計價貨幣（quote
  currency），反向合約為基準貨幣（base currency），quanto 合約為結算貨幣。
- 投資組合（portfolio）彙總需要幣別轉換。`Portfolio.realized_pnls(target_currency=...)`
  以快取的匯率做這件事。見
  [Supported conversions](../../../docs/concepts/portfolio.md#supported-conversions)。
- 手續費幣別可能不同於部位（position）的成本貨幣（cost currency）。

```python
from decimal import Decimal

# Accessing PnL across positions
for position in cache.positions_closed():
    realized = position.realized_pnl  # Money in the position's cost currency, or None

    if realized is None or realized.currency == base_currency:
        continue

    # Converting by hand: cache.get_xrate() returns a float, so wrap rates as Decimal
    rate = Decimal(str(my_fx_rates[(realized.currency, base_currency)]))
    converted = realized.as_decimal() * rate
```

### 快照考量

在 `NETTING` OMS 下，準確的金融商品（instrument）總計需要把每個歸檔週期的已實現損益（PnL）加總到
live 部位（position）上。執行引擎（execution engine）如何歸檔已平倉週期，見
[Position snapshotting](../../../docs/concepts/positions.md#position-snapshotting)。

```python
from decimal import Decimal

from nautilus_trader.model import Money

pnl_by_currency = {}

for position in cache.positions(instrument_id=instrument_id):
    # Archived cycles are stored under the live position's ID
    snapshots = cache.position_snapshots(position_id=position.id)

    for pnl in (position.realized_pnl, *(s.realized_pnl for s in snapshots)):
        if pnl is None:
            continue

        running = pnl_by_currency.get(pnl.currency, Decimal(0))
        pnl_by_currency[pnl.currency] = running + pnl.as_decimal()

# Create Money objects for each currency
total_pnls = [Money.from_decimal(amount, currency) for currency, amount in pnl_by_currency.items()]
```

## 回測執行後分析

回測完成後，可透過結果統計與產生的報表進行分析。

### 存取回測結果

```python
# After backtest run
engine.run()

# Access result statistics
result = engine.get_result()

# Generate reports from the backtest engine
fills_report = engine.generate_fills_report()
venue = engine.list_venues()[0]
account_report = engine.generate_account_report(venue=venue)

# Or access data directly for custom analysis
orders = engine.cache.orders()
positions = engine.cache.positions()
snapshots = engine.cache.position_snapshots()
```

### 投資組合（portfolio）統計

回測結果提供績效指標：

```python
# Access backtest result statistics
result = engine.get_result()

# Get different categories of statistics
stats_pnls = result.stats_pnls  # Keyed by currency code, then statistic name
stats_returns = result.stats_returns  # Keyed by statistic name
stats_general = result.stats_general  # Keyed by statistic name
```

每個統計量會計入所有它有實作計算的類別：已實現損益（PnL）、報酬或部位（position）；自訂統計量可計入
多個類別。

> Each statistic contributes to the categories for which it implements a calculation: realized PnLs,
> returns, or positions. A custom statistic can contribute to more than one category.

:::info
預設統計集、各類別的推導方式，以及部位（position）報酬與投資組合（portfolio）報酬的差異，見
[Portfolio guide](../../../docs/concepts/portfolio.md#portfolio-statistics)。
:::

### 視覺化

NautilusTrader 透過 Plotly 提供互動式 tearsheet 與圖表：

```python
from nautilus_trader.analysis import create_tearsheet

# After backtest run
engine.run()

# Generate interactive HTML tearsheet
create_tearsheet(engine, output_path="tearsheet.html")
```

這會建立包含以下內容的互動式 HTML 報告：

- 權益曲線（equity curve）
- 回落（drawdown）分析
- 月報酬熱力圖（heatmap）
- 績效統計表
- 報酬分布

需要更多控制時，可產生個別圖表：

```python
import pandas as pd

from nautilus_trader.analysis import create_equity_curve

returns = pd.Series(
    [0.01, -0.005, 0.002],
    index=pd.date_range("2024-01-01", periods=3, tz="UTC"),
)
fig = create_equity_curve(returns, title="My Strategy Equity")
fig.show()  # Display in browser
fig.write_image("equity.png")  # Export to PNG (requires kaleido)
```

安裝視覺化相依套件：

```bash
uv pip install --pre "nautilus_trader[visualization]"
```

## 報表產生模式

### 即時交易（live trading）

即時交易（live trading）期間，可定期產生報表：

```python
from datetime import timedelta

from nautilus_trader.analysis import ReportProvider
from nautilus_trader.common import DataActor
from nautilus_trader.common import TimeEvent


class ReportingActor(DataActor):
    def on_start(self) -> None:
        # Schedule periodic reporting
        self.clock.set_timer(
            name="generate_reports",
            interval=timedelta(minutes=30),
            callback=self.generate_reports,
        )

    def generate_reports(self, event: TimeEvent) -> None:
        # Generate and log reports
        positions_report = ReportProvider.generate_positions_report(
            positions=self.cache.positions(),
            snapshots=self.cache.position_snapshots(),
        )

        # Save or transmit report
        positions_report.to_csv(f"positions_{event.ts_event}.csv")
```

### 績效分析

用於回測分析：

```python
import pandas as pd

# Run the backtest
engine.run()

# Collect results
positions_closed = engine.cache.positions_closed()
result = engine.get_result()
stats_pnls = result.stats_pnls
stats_returns = result.stats_returns
stats_general = result.stats_general

# Create summary dictionary
results = {
    "total_positions": len(positions_closed),
    "pnl_total": stats_pnls.get("USD", {}).get("PnL (total)"),
    "win_rate": stats_pnls.get("USD", {}).get("Win Rate"),
    "sharpe_ratio": stats_returns.get("Sharpe Ratio (252 days)"),
    "profit_factor": stats_returns.get("Profit Factor"),
    "long_ratio": stats_general.get("Long Ratio"),
}

# Display results
results_df = pd.DataFrame([results])
print(results_df.T)  # Transpose for vertical display
```

:::info
報表是從記憶體內資料結構產生的。對大規模分析或長時間運行的系統，可考慮將報表持久化到資料庫以便高效
查詢。持久化選項見 [Cache guide](../../../docs/concepts/cache.md)。
:::

## 與其他元件整合

`ReportProvider` 與數個系統元件協作：

- **Cache**：報表所有交易資料（委託（order）、部位（position）、帳戶）的來源。
- **Portfolio**：從相同快取資料獨立計算其統計，而非從這些報表。
- **BacktestEngine**：暴露用於執行後分析與視覺化的報表方法。
- **部位（position）快照**：在 `NETTING` OMS 下準確的損益（PnL）報表所必需。

## 譯註

- 原文內部連結（`positions.md`、`portfolio.md`、`cache.md` 等）已改指原文 `docs/` 路徑；[Visualization](../../../docs/concepts/visualization.md) 與 [Backtesting](../../../docs/concepts/backtesting/) 同。
- 表格中的「Index -」譯為「索引——」，指該欄位為 DataFrame 的索引（`client_order_id`、`position_id`、`ts_event` 分別為各報表的索引欄）。
- 統計鍵（`"PnL (total)"`、`"Win Rate"`、`"Sharpe Ratio (252 days)"`、`"Profit Factor"`、`"Long Ratio"`）是 `stats_pnls`／`stats_returns`／`stats_general` 字典的實際鍵值，連同程式碼區塊一律保留原文。
- `NETTING`／`HEDGING`、`GTD`、`MAKER`／`TAKER`、`CASH`／`MARGIN`、`LONG`／`SHORT`／`FLAT` 等列舉值保留原文；OMS 首現採全稱「委託（order）管理系統（order management system，OMS）」，同 execution 頁慣例。
- 本頁程式碼僅使用 v2 頂層 import（`nautilus_trader.analysis`／`.model`／`.common`），無 v1 深層 import 殘留。

## 相關指南

- [Visualization](../../../docs/concepts/visualization.md)：從回測結果產生互動式 tearsheet 與圖表。
- [Portfolio](../../../docs/concepts/portfolio.md)：投資組合（portfolio）統計與績效指標。
- [Backtesting](../../../docs/concepts/backtesting/)：執行會產生報表的回測。
- [Cache](../../../docs/concepts/cache.md)：為報表儲存資料的快取系統。
