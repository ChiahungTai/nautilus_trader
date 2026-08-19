# 視覺化（Visualization）

> 原文：[docs/concepts/visualization.md](../../../docs/concepts/visualization.md) · 最後對齊 `986369abda`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 回測結果視覺化體系的完整指南：以 Plotly 為基礎的互動 HTML tearsheet，由圖表登錄表（registry）、主題系統與 `TearsheetConfig` 聲明式配置三部分組成。內容涵蓋九種內建圖表（執行資訊、績效統計、權益曲線（equity curve）、回落（drawdown）、月／年報酬、K 線（candlestick）＋成交（fill）標記等）、自訂主題與自訂圖表的兩種註冊層級（`register_chart` 與 `register_tearsheet_chart`）、離線分析，以及高階／低階 API 的分工。與 [Reports](../../../docs/concepts/reports.md)（tearsheet 背後的統計定義）、[Backtesting](../../../docs/concepts/backtesting/)（產生 tearsheet 的回測執行）與 [Portfolio](../../../docs/concepts/portfolio.md)（投資組合（portfolio）追蹤）互補。

## 正文

NautilusTrader 提供互動式 HTML tearsheet，透過建構在 Plotly 之上的可擴充視覺化系統分析回測結果。你可以用最少的程式碼產生報告，並加入自訂圖表與主題。

## 總覽

視覺化系統有三個部分：

1. **圖表登錄表（registry）**——解耦的圖表定義，可用自訂視覺化擴充。
2. **主題系統**——以內建與自訂主題提供一致的樣式。
3. **配置**——以宣告式規格描述要渲染什麼、如何顯示。

所有視覺化輸出都是自包含的 HTML 檔案，可在任何現代瀏覽器中檢視、與利害關係人共享，或封存供日後參考。

:::note
視覺化系統需要 `visualization` extra。它會安裝用於 DataFrame 處理的 Pandas、用於互動圖形的
Plotly，以及用於靜態圖片匯出的 Kaleido：

```bash
uv pip install "nautilus_trader[visualization]"
```

:::

## Tearsheet

tearsheet 是一份將多張圖表與統計量結合為單一互動視覺化的績效報告。tearsheet 在回測執行完成後產生，對策略績效提供立即的視覺回饋。

### 快速開始

以預設設定產生 tearsheet：

```python
from nautilus_trader.analysis import create_tearsheet
from nautilus_trader.backtest import BacktestEngine

# After running your backtest
engine.run()

# Generate tearsheet
create_tearsheet(
    engine=engine,
    output_path="backtest_results.html",
)
```

這會以淺色主題與自動版面配置產生包含所有預設圖表的 HTML 檔案。在瀏覽器中開啟
`backtest_results.html` 即可檢視互動式 tearsheet。

### 回測結果輸入

設 `result` 為已完成回測所回傳的 `BacktestResult`。不帶其 node 直接傳入，可產生僅含結果的
tearsheet：

```python
create_tearsheet(
    engine=result,
    output_path="backtest_results.html",
)
```

若要納入 node 報告中的起始帳戶餘額，請保留 node 狀態。當配置的 tearsheet 包含需要快取支撐的圖表
（如 `bars_with_fills`）時，也必須提供 node。

請遵循完整的 [`BacktestNode`
設定](../../../docs/concepts/backtesting/apis-and-runs.md#high-level-api)，在其
`BacktestRunConfig` 上設定 `dispose_on_completion=False`，然後傳入完成的結果與保留的 node：

```python
create_tearsheet(
    engine=result,
    node=node,
    output_path="backtest_results.html",
)
```

傳入的 node 若其對應 run 配置啟用了 dispose，會拋出 `ValueError`，因為其快取與報告已不可用。

### 自訂

控制要顯示哪些圖表以及它們的樣式：

```python
from nautilus_trader.config import TearsheetConfig
from nautilus_trader.analysis import TearsheetDrawdownChart
from nautilus_trader.analysis import TearsheetEquityChart
from nautilus_trader.analysis import TearsheetRunInfoChart
from nautilus_trader.analysis import TearsheetStatsTableChart

config = TearsheetConfig(
    charts=[
        TearsheetRunInfoChart(),
        TearsheetStatsTableChart(),
        TearsheetEquityChart(),
        TearsheetDrawdownChart(),
    ],
    theme="nautilus_dark",
    height=2000,
)

create_tearsheet(
    engine=engine,
    output_path="custom_tearsheet.html",
    config=config,
)
```

### 幣別過濾

針對多幣別回測，可將統計過濾為特定幣別：

```python
from nautilus_trader.model.currencies import USD

create_tearsheet(
    engine=engine,
    output_path="usd_only.html",
    currency=USD,  # Currency object, shows only USD statistics
)
```

當 `currency` 為 `None`（預設）時，所有幣別的統計會在 tearsheet 中分別顯示。報酬型圖表只有在
各帳戶共用單一幣別時，才會從帳戶報告重建；多幣別回測請傳入 `currency`，讓報酬圖表使用選定的
幣別。

對 `BacktestResult` 輸入，`currency` 會過濾損益（PnL）統計與帳戶餘額；結果內儲存的報酬序列則
保持不變。

## 可用圖表

tearsheet 可包含以下內建圖表的任意組合：

| 圖表名稱         | 類型              | 說明                                              |
| ---------------- | ----------------- | ------------------------------------------------- |
| `run_info`       | 表格              | 執行詮釋資料（metadata）與帳戶餘額。               |
| `stats_table`    | 表格              | 績效統計（損益（PnL）、報酬、一般指標）。          |
| `equity`         | 折線              | 隨時間變化的累積報酬，可選搭配基準（benchmark）。  |
| `drawdown`       | 面積              | 相對權益峰值的回落（drawdown）百分比。             |
| `monthly_returns`| 熱力圖（heatmap） | 按年份組織的月投資組合（portfolio）報酬百分比。    |
| `distribution`   | 直方圖            | 個別報酬值的分布。                                 |
| `rolling_sharpe` | 折線              | 60 日滾動夏普比率（Sharpe ratio）。                |
| `yearly_returns` | 條形              | 年度報酬百分比。                                   |
| `bars_with_fills`| K 線（candlestick）| 價格 bar（OHLC）疊加委託（order）成交（fill）標記。|

所有圖表都註冊於圖表登錄表（registry），並透過 `TearsheetConfig.charts` 中的圖表物件配置
（每個圖表物件對應一個內建圖表名稱）。

### 執行資訊表

`run_info` 圖表顯示回測執行的關鍵詮釋資料（metadata）：

- 執行 ID、開始時間、結束時間
- 回測期間（起訖日期）
- 已處理的總迭代數
- 事件、委託（order）與部位（position）數量
- 帳戶起始與結束餘額（依幣別）

此表預設出現在左上角位置。

### 績效統計表

`stats_table` 圖表顯示分節組織的績效指標：

- **損益（PnL）統計**（依幣別）：總損益（PnL）、勝率、獲利因子（profit factor）等。
- **報酬統計**：夏普比率（Sharpe ratio）、索提諾比率（Sortino ratio）、最大回落（max
  drawdown）等。
- **一般統計**：總交易次數、平均交易持續時間等。

此表預設出現在右上角位置。

### 權益曲線（equity curve）

`equity` 圖表繪製回測期間的累積報酬。當 `benchmark_returns` 提供給 `create_tearsheet()` 時，
會疊加基準（benchmark）供比較。

```python
import pandas as pd

# Load benchmark returns (e.g., from a market index)
# Index should be datetime, aligned with strategy returns timeframe
benchmark_returns = pd.read_csv("sp500_returns.csv", index_col=0, parse_dates=True)["return"]

create_tearsheet(
    engine=engine,
    output_path="with_benchmark.html",
    benchmark_returns=benchmark_returns,
    benchmark_name="S&P 500",
)
```

基準（benchmark）序列會按原樣繪製；請確保索引與你策略的報酬日期對齊，比較才會準確。

### 月報酬與年報酬

`monthly_returns` 與 `yearly_returns` 圖表預設採複利（時間加權）報酬：每個格子以滾動的期初
餘額衡量該期間的收益，各期間複合成總報酬。

設定 `compounding=False` 可改為回報以固定初始資本衡量的簡單（非複利）報酬。此時每個格子以
起始資本的百分比衡量該期間收益，各期間是加總成總報酬而非複利成總報酬。這是名目報酬率——以固定
大小交易並提取利潤的固定資本策略所使用的慣例。

```python
config = TearsheetConfig(
    charts=[
        TearsheetMonthlyReturnsChart(compounding=False),
        TearsheetYearlyReturnsChart(compounding=False),
    ],
)
create_tearsheet(engine=engine, config=config)
```

獨立的 `create_monthly_returns_heatmap()` 與 `create_yearly_returns()` 函式接受相同的
`compounding` 參數。若要非複利圖如實呈現固定資本，請以固定數量建立部位（position），而非以當前
權益的某個比例；否則隨滾動餘額增長，後期期間會被膨脹。

> For the non-compounding figures to faithfully represent constant capital, size positions at a
> fixed quantity rather than as a fraction of current equity; otherwise later periods inflate as
> the running balance grows.

## 主題

主題控制圖表的視覺樣式，包括顏色、字型與背景。NautilusTrader 提供四種內建主題：

| 主題名稱        | 說明                                       | 使用情境            |
| --------------- | ------------------------------------------ | ------------------- |
| `plotly_white`  | 深灰色標題列的乾淨淺色主題。               | 預設值、專業報告。  |
| `plotly_dark`   | 深色背景搭配標準 Plotly 顏色。             | 低光環境。          |
| `nautilus`      | NautilusTrader 品牌色的淺色主題。          | 官方淺色模式。      |
| `nautilus_dark` | 藍綠／青色招牌色的深色主題。               | 官方深色模式。      |

### 選擇主題

在 `TearsheetConfig` 中指定主題：

```python
config = TearsheetConfig(theme="nautilus_dark")
create_tearsheet(engine=engine, config=config)
```

### 自訂主題

註冊自訂主題，讓所有視覺化保持一致的品牌風格：

```python
from nautilus_trader.analysis import register_theme

register_theme(
    name="corporate",
    template="plotly_white",  # Base Plotly template
    colors={
        "primary": "#003366",  # Navy blue
        "positive": "#2e8b57",  # Sea green
        "negative": "#c41e3a",  # Cardinal red
        "neutral": "#808080",  # Gray
        "background": "#ffffff",  # White
        "grid": "#e5e5e5",  # Light gray
        # Optional table colors (defaults will be provided if omitted)
        "table_section": "#e5e5e5",
        "table_row_odd": "#f8f8f8",
        "table_row_even": "#ffffff",
        "table_text": "#000000",
    },
)

# Use the custom theme
config = TearsheetConfig(theme="corporate")
```

主題系統會依 `background` 與 `grid` 顏色自動為 `table_*` 顏色提供合理預設，確保與表格專屬顏色
引入前即已註冊的主題保持回溯相容。

## 配置

`TearsheetConfig` 類別對 tearsheet 的產生提供宣告式控制：

```python
from nautilus_trader.analysis import GridLayout
from nautilus_trader.config import TearsheetConfig
from nautilus_trader.analysis import TearsheetDrawdownChart
from nautilus_trader.analysis import TearsheetEquityChart
from nautilus_trader.analysis import TearsheetStatsTableChart

config = TearsheetConfig(
    charts=[
        TearsheetEquityChart(),
        TearsheetDrawdownChart(),
        TearsheetStatsTableChart(),
    ],
    theme="nautilus_dark",
    title="Q4 2024 Strategy Performance",
    height=1800,
    include_benchmark=True,
    benchmark_name="SPY",
    layout=GridLayout(
        rows=2,
        cols=2,
        heights=[0.60, 0.40],
        vertical_spacing=0.08,
        horizontal_spacing=0.12,
    ),
)
```

### 配置參數

| 參數               | 型別                   | 預設             | 說明                                |
| ------------------ | ---------------------- | ---------------- | ----------------------------------- |
| `charts`           | `list[TearsheetChart]` | 內建圖表         | 要納入的圖表，依序排列。            |
| `theme`            | `str`                  | `"plotly_white"` | 樣式主題名稱。                      |
| `layout`           | `GridLayout`           | `None`           | 自訂子圖網格版面。                  |
| `title`            | `str`                  | 自動產生         | tearsheet 標題。                    |
| `include_benchmark`| `bool`                 | `True`           | 有提供時顯示基準（benchmark）。     |
| `benchmark_name`   | `str`                  | `"Benchmark"`    | 基準（benchmark）的顯示名稱。       |
| `height`           | `int`                  | `1500`           | 總高度（像素）。                    |
| `show_logo`        | `bool`                 | `True`           | 保留供未來的標誌渲染。              |

當 `layout` 為 `None` 時，網格維度與列高會依圖表數量自動計算。對 8 個圖表（預設），採用 4x2
網格與高度 `[0.50, 0.22, 0.16, 0.12]`，給頂列的表格更多空間。

## 自訂圖表

登錄表（registry）模式讓你能加入自訂圖表。圖表是將 trace 繪製到 Plotly figure 物件上的函式。

### 註冊自訂圖表

```python
from nautilus_trader.analysis.tearsheet import register_chart
import plotly.graph_objects as go


def my_custom_chart(returns, output_path=None, title="Custom Chart", theme="plotly_white"):
    """
    Create a custom visualization.

    This function signature matches the built-in chart functions for consistency.
    """
    from nautilus_trader.analysis.themes import get_theme

    theme_config = get_theme(theme)

    # Create your visualization
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=returns.index,
            y=returns.cumsum(),
            mode="lines",
            name="Custom Metric",
            line={"color": theme_config["colors"]["primary"]},
        )
    )

    fig.update_layout(
        title=title,
        template=theme_config["template"],
        xaxis_title="Date",
        yaxis_title="Value",
    )

    if output_path:
        fig.write_html(output_path)

    return fig


# Register the chart for standalone use (via `get_chart()` / `list_charts()`)
register_chart("my_custom", my_custom_chart)
```

### 整合進 tearsheet

若要以正確的網格定位整合進 tearsheet，請使用 `register_tearsheet_chart`。與 `register_chart`
（註冊自行回傳 figure 的獨立函式）不同，tearsheet 渲染器會將 trace 直接繪製到共用的
子圖網格格子上，因此其簽名接受目標 `fig`，以及要渲染進去的 `row` 與 `col`。

> Unlike `register_chart` (which registers a standalone function that returns its own figure), a
> tearsheet renderer draws traces directly onto a shared subplot grid cell, so its signature takes
> the target `fig` plus the `row` and `col` to render into.

```python
from nautilus_trader.config import TearsheetConfig
from nautilus_trader.analysis import TearsheetCustomChart
from nautilus_trader.analysis import TearsheetEquityChart
from nautilus_trader.analysis import TearsheetStatsTableChart
from nautilus_trader.analysis import register_tearsheet_chart


def _render_my_metric(fig, row, col, returns, theme_config, **kwargs):
    """
    Render custom metric directly onto a subplot.

    Parameters
    ----------
    fig : go.Figure
        The figure to add traces to.
    row : int
        Subplot row position.
    col : int
        Subplot column position.
    returns : pd.Series
        Strategy returns series supplied to the renderer.
    theme_config : dict
        Theme configuration dictionary.
    **kwargs : dict
        Additional parameters (stats_pnls, stats_returns, benchmark_returns, etc.).
    """
    metric_values = returns.rolling(30).std() * 100  # Example metric

    fig.add_trace(
        go.Scatter(
            x=returns.index,
            y=metric_values,
            mode="lines",
            name="30-Day Volatility",
            line={"color": theme_config["colors"]["neutral"]},
        ),
        row=row,
        col=col,
    )

    fig.update_xaxes(title_text="Date", row=row, col=col)
    fig.update_yaxes(title_text="Volatility (%)", row=row, col=col)


# Register for tearsheet use
register_tearsheet_chart(
    name="volatility",
    subplot_type="scatter",
    title="Rolling Volatility (30-day)",
    renderer=_render_my_metric,
)

# Now "volatility" can be used in TearsheetConfig.charts:
config = TearsheetConfig(
    charts=[
        TearsheetStatsTableChart(),
        TearsheetEquityChart(),
        TearsheetCustomChart(chart="volatility"),
    ],
)
```

渲染器函式會收到所有必要資料（報酬、統計、主題配置），並直接渲染到指定的子圖
位置。

## 離線分析

當你手上有預先計算的統計、卻沒有 `BacktestEngine` 實例時，可使用較低階的 API：

```python
import pandas as pd

from nautilus_trader.analysis.tearsheet import create_tearsheet_from_stats

# Load precomputed data. The structure matches BacktestResult stats fields.
stats_pnls = {"USD": {"PnL (total)": 1500.0, "Win Rate": 0.55, ...}}  # Per-currency
stats_returns = {"Sharpe Ratio (252 days)": 1.2, "Max Drawdown": -0.15, ...}
stats_general = {"Avg Winner": 100.0, "Avg Loser": -50.0, ...}
returns = pd.Series(...)  # Daily returns with datetime index

create_tearsheet_from_stats(
    stats_pnls=stats_pnls,
    stats_returns=stats_returns,
    stats_general=stats_general,
    returns=returns,
    output_path="offline_analysis.html",
)
```

字典的鍵應與 `engine.get_result().stats_pnls`、`engine.get_result().stats_returns` 與
`engine.get_result().stats_general` 回傳的鍵一致。

此方法適用於：

- 分析分開儲存的多個回測執行結果。
- 使用預先計算的指標比較策略。
- 與外部分析管線整合。

## 最佳實務

### 圖表選擇

- 探索性分析時使用預設圖表，以看到所有可用指標。
- 當你知道哪些指標對你的策略重要時，再自訂圖表。
- 移除無關的圖表，以減少視覺雜訊與檔案大小。

### 主題使用

- 專業報告與簡報使用 `plotly_white`。
- 官方素材或低光環境檢視時使用 `nautilus_dark`。
- 建立自訂主題以符合內部規範或個人偏好。

### 效能考量

- tearsheet 的 HTML 檔案內嵌所有資料，長回測可能達數 MB。
- 考慮為不同分析時間跨度產生個別的 tearsheet。
- 對非常大的資料集，請使用個別圖表函式而非完整 tearsheet。

### 自訂統計整合

自訂圖表與透過內建 tearsheet 圖表所用的相同 `stats_pnls`、`stats_returns` 與 `stats_general`
字典供應的統計搭配時，效果最好。live `BacktestEngine` 用法中這些值來自 `engine.get_result()`；
離線分析則直接將相容的字典傳給 `create_tearsheet_from_stats()`：

```python
stats_returns = {
    "Sharpe Ratio (252 days)": 1.2,
    "Custom Volatility Score": 0.42,
}
```

## API 層級

視覺化系統提供兩個 API 層級：

### 高階 API

建議用於大多數使用情境：

```python
create_tearsheet(engine=engine, config=config)
```

自動從 `BacktestEngine` 或 `BacktestResult` 擷取資料，產生所有配置的圖表，並輸出完整的 HTML
tearsheet。

### 低階 API

用於進階自訂或離線分析：

```python
create_tearsheet_from_stats(
    stats_pnls=stats_pnls,
    stats_returns=stats_returns,
    stats_general=stats_general,
    returns=returns,
    run_info=run_info,
    account_info=account_info,
    config=config,
)
```

對資料輸入提供精細控制，並允許分析預先計算的統計。

### 獨立圖表函式

個別圖表函式可獨立使用，為自訂分析工作流產生單一用途的 HTML 視覺化或 Plotly figure。

#### 帶成交（fill）標記的價格 bar

`create_bars_with_fills` 函式產生疊加委託（order）成交（fill）標記的 K 線（candlestick）圖，
適合用於以視覺方式分析策略在價格走勢中的執行情形。它可獨立使用，也可納入 tearsheet：

```python
from nautilus_trader.analysis import create_bars_with_fills
from nautilus_trader.analysis import create_tearsheet
from nautilus_trader.analysis import TearsheetBarsWithFillsChart
from nautilus_trader.config import TearsheetConfig
from nautilus_trader.analysis import TearsheetEquityChart
from nautilus_trader.analysis import TearsheetStatsTableChart
from nautilus_trader.model.data import BarType

# Standalone usage
bar_type = BarType.from_str("ESM4.XCME-1-MINUTE-LAST-EXTERNAL")
fig = create_bars_with_fills(
    engine=engine,
    bar_type=bar_type,
    title="ES Futures - Entry/Exit Analysis",
)
fig.show()  # Display in Jupyter
fig.write_html("bars_with_fills.html")  # Or save to file

# Include in tearsheet
config = TearsheetConfig(
    charts=[
        TearsheetStatsTableChart(),
        TearsheetEquityChart(),
        TearsheetBarsWithFillsChart(
            bar_type="ESM4.XCME-1-MINUTE-LAST-EXTERNAL",
            title="Bars with Fills",
        ),
    ],
)
create_tearsheet(engine=engine, config=config)

# Multiple bars-with-fills charts in one tearsheet
config = TearsheetConfig(
    charts=[
        TearsheetStatsTableChart(),
        TearsheetEquityChart(),
        TearsheetBarsWithFillsChart(
            bar_type=f"{instrument.id}-5-MINUTE-MID-INTERNAL",
            title=f"Bars with Order Fills - {instrument.id}",
        ),
        TearsheetBarsWithFillsChart(
            bar_type=f"{other_instrument.id}-5-MINUTE-MID-INTERNAL",
            title=f"Bars with Order Fills - {other_instrument.id}",
        ),
    ],
)
create_tearsheet(engine=engine, config=config)
```

此視覺化以 K 線（candlestick）呈現 OHLC 價格走勢，並以三角形標記表示委託（order）成交（fill）
（買進為綠色上三角、賣出為紅色下三角）。需要額外配置的圖表（如 `bar_type`）會直接在圖表物件上
帶入這些參數（例如 `TearsheetBarsWithFillsChart(bar_type=...)`）。

其他個別圖表函式包括 `create_equity_curve`、`create_drawdown_chart`、
`create_monthly_returns_heatmap` 等。完整清單請見 API 參考。

## 譯註

- 本頁 Python 範例混用 v2 頂層 import（`nautilus_trader.analysis`、`nautilus_trader.config`、`nautilus_trader.backtest`）與深層 import（`nautilus_trader.model.currencies` 的 `USD`、`nautilus_trader.model.data` 的 `BarType`、`nautilus_trader.analysis.tearsheet` 與 `nautilus_trader.analysis.themes`）——均照原文逐字保留（同 order_book_delta 頁慣例，見 [data 群](../../../docs/concepts/data/order_book_delta.md)）。
- `compounding=False` 語義（「月報酬與年報酬」節）：非複利模式以固定初始資本為分母，各期數值「加總」為總報酬；若策略以權益比例建倉（而非固定數量），後期數值仍會隨餘額增長而膨脹——原文的警示即針對此。
- 基準（benchmark）序列按原樣繪製，不會重取樣或補齊缺失日期；索引與策略報酬日期的對齊責任在使用者。

## 相關指南

- [Backtesting](../../../docs/concepts/backtesting/)：學習如何執行會產生 tearsheet 的回測。
- [Reports](../../../docs/concepts/reports.md)：理解 tearsheet 中顯示的底層統計。
- [Portfolio](../../../docs/concepts/portfolio.md)：探索投資組合（portfolio）追蹤與績效指標。
