# 部位（Positions）

> 原文：[docs/concepts/positions.md](../../../docs/concepts/positions.md) · 最後對齊 `55c0e82053`
> EN blob: `1fc41099b61d5c0ccf73c0aa347828b8c3e22185`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁說明 NautilusTrader 如何從委託（order）成交（fill）建立與更新部位（position）：部位（position）生命週期與成交（fill）聚合、`PositionAdjusted` 調整（基準貨幣（base currency）手續費與資金費用（funding））、合約到期結算、NETTING／HEDGING 兩種 OMS 模式與虛擬翻轉（virtual flip）路由、反轉會計（reversal accounting）、已關閉週期快照、已實現／未實現損益（PnL）計算，以及 `f64` 數值精度邊界。對 mosaic 而言，部位（position）屬性與 `unrealized_pnl()`／`notional_value()` 是策略層讀取曝險（exposure）與損益（PnL）的主要入口。互補頁：execution（OMS 與成交（fill）處理）、reconciliation（live 對帳（reconciliation））、portfolio（跨商品彙總）。

## 正文

本指南說明 NautilusTrader 如何從委託（order）成交（fill）建立與更新部位（position）、計算損益（PnL），以及在 `NETTING` 委託（order）管理系統（order management system，OMS）配置下保留已關閉週期。

## 總覽

> A position records exposure to an instrument during an open-close cycle.

部位（position）記錄一個開倉-平倉週期（open-close cycle）中對某金融商品（instrument）的曝險（exposure）。它彙總指派給同一部位（position）ID 的成交（fill），追蹤其數量、平均價格、已實現損益（PnL）、手續費與相關識別碼。將市場價格傳入部位（position）的方法，即可計算未實現損益（PnL）與名目金額（notional）價值。

執行引擎（execution engine）在委託（order）成交（fill）時建立部位（position），並從開倉追蹤到平倉。OMS 配置決定成交（fill）是共用一個淨額部位（position），還是保持在各自獨立的避險部位（position）。

## 部位（position）生命週期

### 建立

系統在第一筆成交（fill）開倉：

- **NETTING OMS**：在金融商品（instrument）與 strategy 的第一筆成交（fill）開倉。部位（position）使用確定性 ID `{instrument_id}-{strategy_id}`。
- **HEDGING OMS**：在新 `position_id` 的第一筆成交（fill）開倉（每個金融商品（instrument）可有多個部位（position））。

部位（position）追蹤：

- 開倉委託（order）與成交（fill）細節。
- 進場方向（`BUY` 或 `SELL`）。
- 套用開倉成交（fill）後的數量與平均進場價格。
- 初始化與開倉的時間戳。

:::tip
你可以在 actor／strategy 內透過 Cache 使用 `self.cache.position(position_id)` 或 `self.cache.positions(instrument_id=instrument_id)` 存取部位（position）。
:::

### 更新

隨著更多成交（fill）發生，部位（position）會：

- 彙總買入與賣出成交（fill）的數量。
- 重新計算平均進場與出場價格。
- 更新當前週期的峰值數量（peak quantity）。
- 追蹤當前週期的委託（order）ID 與 trade ID。
- 依貨幣累計手續費。

### 平倉

部位（position）在**淨數量歸零**（`FLAT`）時平倉。平倉時：

- 記錄平倉委託（order）ID；合約到期結算則將其留空。
- 計算從開倉到平倉的持續時間。
- 計算最終已實現損益（PnL）。
- 無論哪種 OMS 類型，當部位（position）之後以同一 ID 重開（reopen）時，引擎會對已關閉狀態建立快照以保留歷史損益（PnL）（見[部位（position）快照](../../../docs/concepts/positions.md#position-snapshotting)）。

### 合約到期結算

在 live 節點中，`CONTRACT_EXPIRED` 類型的 `InstrumentClose` 僅在節點執行客戶端所服務的 venue 上結算二元選擇權部位（position）。在該條件下，它會以收盤價結算該金融商品（instrument）的每個未平倉部位（position）（例如勝出結果為 `1`、落敗結果為 `0`）。對每個部位（position），執行引擎（execution engine）會：

- 以收盤價平倉當前週期，而不建立委託（order）或成交（fill）。
- 為結算數量入帳已實現損益（PnL）。成交（fill）數量與手續費維持原成交（fill）樣貌，因此開倉手續費會留在已實現損益（PnL）中。
- 發出一個不帶平倉委託（order）ID 的 `PositionClosed`。

對某金融商品（instrument）最先套用的收盤具有權威性。重複或衝突的收盤、或重啟後恢復已結算部位（position），都不會再次結算。結算後，該金融商品（instrument）的成交（fill）或成交（fill）作廢（void）仍會更新其委託（order），但不再改變部位（position）。引擎會記錄警告，不發出部位（position）事件。

結算不會贖回 venue 資產，也不會改變帳戶餘額。現金的權威以 venue 帳戶回報為準，因此未贖回的給付只在 venue 回報已贖回資金後才計入帳戶餘額。

回測與 sandbox paper trading 則保留模擬 venue 的到期處理。撮合引擎（matching engine）以到期成交（fill）平倉部位（position），這些成交（fill）會貸記模擬帳戶。若 venue 的執行客戶端自行結算到期合約（如 sandbox 客戶端），live 節點就不對該 venue 套用引擎結算。

## 委託（order）成交（fill）彙總

部位（position）彙總委託（order）成交（fill），以維持對市場曝險（exposure）的準確視圖。彙總過程處理交易活動的兩個方向：

### 買入成交（fill）

當買入委託（order）成交（fill）時：

- 增加多頭曝險（exposure）或減少空頭曝險（exposure）。
- 對開倉交易更新平均進場價格。
- 對平倉交易更新平均出場價格。
- 對任何已關閉部分計算已實現損益（PnL）。

### 賣出成交（fill）

當賣出委託（order）成交（fill）時：

- 增加空頭曝險（exposure）或減少多頭曝險（exposure）。
- 對開倉交易更新平均進場價格。
- 對平倉交易更新平均出場價格。
- 對任何已關閉部分計算已實現損益（PnL）。

### 淨部位（position）計算

部位（position）維護代表淨曝險（exposure）的 `signed_qty` 欄位：

- 正值表示 `LONG` 部位（position）。
- 負值表示 `SHORT` 部位（position）。
- 零表示 `FLAT`（已關閉）部位（position）。

```python
# Example: Position aggregation
# Initial BUY 100 units at $50
signed_qty = +100  # LONG position

# Subsequent SELL 150 units at $55
signed_qty = -50  # Closes the LONG cycle and opens a SHORT cycle

# Final BUY 50 units at $52
signed_qty = 0  # Position FLAT (closed)
```

### 反轉會計（reversal accounting）

數量大於未平倉數量的反方向成交（fill）會平掉既有曝險（exposure），並在另一方向開出殘餘量。執行引擎（execution engine）將這筆成交（fill）拆為一筆平倉與一筆新開倉，已關閉狀態的保留由[部位（position）快照](../../../docs/concepts/positions.md#position-snapshotting)規範。

未經拆分、直接套用到單一 `Position` 的反轉成交（fill），會為殘餘曝險（exposure）展開新的事件段。該事件段有以下重置（包括成交（fill）作廢（void）重放期間）：

- `avg_px_open` 成為該反轉成交（fill）的價格。
- `avg_px_close` 成為 `None`，且 `realized_return` 歸零，直到後續平倉成交（fill）。
- `buy_qty` 與 `sell_qty` 重新起算：新進場方向只含開倉殘餘量，另一側為零。因此之後的平倉均價不含前一方向的量。

**只有平倉部分**會以前一個進場價格實現損益（PnL）。物件的 `realized_pnl` 與手續費總計跨此次反轉保持累計，且該筆成交（fill）的手續費只計一次。此重置不會清除成交（fill）歷史、開倉時間戳或峰值數量（peak quantity）。若部位（position）是先達到 `FLAT`、之後才由成交（fill）重開（reopen），則整個週期重置，包括已實現損益（PnL）與手續費。

這些事件段重置適用於成交（fill）驅動的反轉；改變部位（position）方向的數量調整不做相同重置。

## 部位（position）調整

部位（position）調整記錄發生在正常委託（order）成交（fill）之外的數量或損益（PnL）變動。系統以 `PositionAdjusted` 事件表示這些變動。

### 基準貨幣（base currency）手續費

交易現貨貨幣對（例如 BTC/USDT）或 FX 現貨時，以基準貨幣（base currency）支付的手續費會直接影響收到或交付的淨數量：

- **開倉成交（fill）**：手續費從成交（fill）數量扣除。買入 1.0 BTC 並支付 0.001 BTC 手續費，得到淨多頭部位（position）0.999 BTC。
- **平倉成交（fill）**：手續費套用到 `signed_qty`，因為它影響實際存貨。賣出 0.999 BTC 的多頭部位（position）並支付 0.000999 BTC 手續費，結果是空頭 0.000999 BTC 而非 FLAT，因為你總共付出了 0.999999 BTC。
- **翻轉（flip）**：手續費影響翻轉（flip）後兩側的最終部位（position）大小。

:::note
基準貨幣（base currency）手續費僅適用於手續費貨幣與 `instrument.base_currency` 相同的現貨貨幣對與 FX 現貨金融商品（instrument）。對其他金融商品（instrument），手續費會被分開追蹤，不影響部位（position）數量。
:::

### 資金費用（funding）支付

資金費用（funding）調整追蹤永續合約的定期支付，而不影響部位（position）數量。它們使用 `quantity_change = None`，且可包含損益（PnL）變動。

### 調整追蹤

部位（position）會公開其保留的調整：

- `position.adjustments()` 回傳所有 `PositionAdjusted` 事件的清單。
- 每筆調整包含其類型（`COMMISSION` 或 `FUNDING`）、數量或損益（PnL）變動、原因、事件 ID 與時間戳。
- 已關閉的部位（position）重開（reopen）時，會清除當前的調整歷史。
- 若 `purge_events_for_order()` 之後仍有成交（fill）留存，部位（position）會從倖存的成交（fill）重新產生手續費調整，並重新套用非手續費調整。若沒有成交（fill）留存，部位（position）會成為空的 `FLAT` 殼並清除其調整歷史。

## OMS 類型與部位（position）管理

NautilusTrader 支援兩種部位（position）管理模式。以 `OmsType.UNSPECIFIED` 配置的 strategy 使用所屬執行客戶端的 OMS 類型。所有權（ownership）解析與部位（position）ID 規則見[執行指南](../../../docs/concepts/execution/index.md#order-management-system-oms)。

### `NETTING`

在 `NETTING` 模式下，每個金融商品（instrument）與 strategy 的成交（fill）會彙總為單一部位（position）：

- 每個金融商品（instrument）與 strategy 一個部位（position）。
- 所有成交（fill）都計入同一部位（position）。
- 穿越零軸的成交（fill）會關閉當前週期，並在相反方向開啟新週期。
- 歷史快照保留已關閉的部位（position）狀態。

### `HEDGING`

在 `HEDGING` 模式下，同一金融商品（instrument）可存在多個部位（position）：

- 可同時存在多個 `LONG` 與 `SHORT` 部位（position）。
- 每個部位（position）有唯一的部位（position）ID。
- 各部位（position）獨立追蹤。
- 部位（position）之間不自動淨額化。
- 帶有新部位（position）ID 的成交（fill）會建立獨立部位（position）。若之後的成交（fill）重用已關閉的部位（position）ID，引擎會先封存已關閉週期，再取代快取狀態。
- 虛擬部位（position）翻轉（virtual flip）會建立新 ID，並在快取中保留原始已關閉部位（position），因此該路徑不需要已關閉週期快照。

虛擬翻轉後，同一委託（order）的後續成交（fill）會跟隨目的地部位（position），即使它們帶有原始部位（position）ID。引擎從保留的委託（order）與部位（position）歷史推導目的地——包括快取恢復與成交（fill）作廢（void）更正之後；當該歷史不完整或不明確時，引擎會拒絕成交（fill）。

虛擬 `HEDGING` 部位（position）跨重開（reopen）永遠保留重放歷史（即使 `carry_replay_events_on_reopen=False`），以在部位（position）ID 被重用時保留此路由。

:::warning
當 venue 獨立維護多頭與空頭部位（position）時，`HEDGING` 可能增加保證金需求。採 `NETTING` OMS 的 venue 只揭露其淨額部位（position），即使 NautilusTrader 追蹤多個虛擬部位（position）也一樣。請查核 venue 的部位（position）模式與保證金規則。
:::

### Strategy 與 venue 的 OMS

Strategy 與 venue 的 OMS 類型可能不同：

| Strategy OMS | venue OMS  | 結果                                                |
| ------------ | ---------- | --------------------------------------------------- |
| `NETTING`    | `NETTING`  | 每個金融商品（instrument）與 strategy 一個部位（position）。 |
| `HEDGING`    | `HEDGING`  | 每個金融商品（instrument）與 strategy 多個部位（position）。 |
| `NETTING`    | `HEDGING`  | 跨 venue 部位（position）的一個虛擬部位（position）。       |
| `HEDGING`    | `NETTING`  | 對 venue 單一淨額部位（position）的多個虛擬部位（position）。 |

:::tip
除非 strategy 需要虛擬部位（position），否則請讓 strategy 與 venue 的 OMS 類型一致。venue 部位（position）模式的配置見各整合指南。
:::

## 部位（position）快照

當後續成交（fill）重開（reopen）已關閉部位（position）時，部位（position）快照為損益（PnL）追蹤與報表保留已關閉週期。

### 為什麼快照重要

> When a position closes (becomes `FLAT`) and then reopens under the same ID with a new trade, its object
> resets. This reset tracks the new exposure. Without snapshotting, the historical realized PnL from the
> previous position cycle would be lost.

當部位（position）平倉（成為 `FLAT`）後以同一 ID 因新交易重開（reopen）時，其物件會重置，以追蹤新的曝險（exposure）。若沒有快照，前一個部位（position）週期的歷史已實現損益（PnL）就會遺失。

### 運作方式

當一筆成交（fill）以同一 ID 重開（reopen）已關閉的部位（position）時，執行引擎（execution engine）會在開啟下一個週期前封存已關閉狀態。這同時適用於 `NETTING` 與 `HEDGING` 兩種 OMS；使用非虛擬 ID 的 `HEDGING` 翻轉（flip）走另一條路徑——重用該 ID 而不封存已關閉週期。

快照保留：

- 最終數量與價格。
- 已實現損益（PnL）。
- 所有成交（fill）事件。
- 手續費總計。

快取以部位（position）ID 儲存快照。作用中的快取條目代表新週期，而先前的快照仍可存取。Portfolio 會將其已實現損益（PnL）計入金融商品（instrument）總計。

修正較早週期成交（fill）的作廢（void）是唯一例外。該修正會移動已儲存快照所描述的週期邊界，因此引擎會以修正後歷史實際關閉的週期取代它們，確保每個週期只計一次。見[跨 NETTING 週期的部位（position）重放](../../../docs/concepts/execution/index.md#position-replay-across-netting-cycles)。

:::note
此已關閉週期封存與可選的部位（position）狀態快照不同：

- `snapshot_positions=True` 會在部位（position）開倉、變動或平倉時發布狀態。
- `snapshot_positions_interval_secs` 會定期發布所有未平倉部位（position）。

備有 Redis 或 Postgres 後備的快取也會持久化這些快照；沒有快取後備時，兩條路徑都只在程序內的訊息匯流排（message bus）上發布快照而不持久化。這些設定見 [`LiveExecutionEngineConfig`](https://nautilustrader.io/docs/python-api-latest/live.html#nautilus_trader.live.LiveExecutionEngineConfig)。
:::

### 範例情境

```text
# NETTING OMS Example
# Cycle 1: Open LONG position
BUY 100 units at $50   # Position opens
SELL 100 units at $55  # Position closes, PnL = $500
# Snapshot taken preserving $500 realized PnL

# Cycle 2: Open SHORT position
SELL 50 units at $54   # Position reopens (SHORT)
BUY 50 units at $52    # Position closes, PnL = $100
# Snapshot taken preserving $100 realized PnL

# Total realized PnL = $500 + $100 = $600 (from snapshots)
```

## 損益（PnL）計算

部位（position）損益（PnL）計算會考量金融商品（instrument）規格與市場慣例。

### 已實現損益（PnL）

已實現損益（PnL）的價格分量，在成交（fill）部分或全部平倉部位（position），或由[合約到期結算](../../../docs/concepts/positions.md#settlement-at-contract-expiration)將其平倉時計算。每筆成交（fill）到達時，以部位（position）成本貨幣（cost currency）計價的手續費會影響已實現損益（PnL）。

```python
# For standard instruments
# LONG: realized_pnl = (exit_price - entry_price) * closed_quantity * multiplier
# SHORT: realized_pnl = (entry_price - exit_price) * closed_quantity * multiplier

# For inverse instruments (side-aware)
# LONG: realized_pnl = closed_quantity * multiplier * (1/entry_price - 1/exit_price)
# SHORT: realized_pnl = closed_quantity * multiplier * (1/exit_price - 1/entry_price)
```

依部位（position）方向選擇公式。以權利金計價的反向金融商品（instrument）（例如以幣本位結算的選擇權）以基準貨幣（base currency）報價權利金，因此使用標準公式，並以基準貨幣（base currency）報告損益（PnL）與名目金額（notional）價值。

### 未實現損益（PnL）

`unrealized_pnl()` 以傳入的 `price` 為未平倉部位（position）計算損益（PnL）。可以傳入 bid、ask、mid、last 或標記價格（mark price）：

```python
position.unrealized_pnl(last_price)  # Using last traded price
position.unrealized_pnl(bid_price)  # Conservative for LONG positions
position.unrealized_pnl(ask_price)  # Conservative for SHORT positions
```

對 `FLAT` 部位（position），無論傳入價格為何，都回傳 `Money(0, cost_currency)`。

### 總損益（PnL）

`total_pnl()` 結合已實現與未實現分量：

```python
total_pnl = position.total_pnl(current_price)
# Returns realized_pnl + unrealized_pnl
```

### 貨幣考量

- 損益（PnL）以金融商品（instrument）的成本貨幣（cost currency）計算：線性合約為計價貨幣（quote currency），反向合約為基準貨幣（base currency），quanto 合約為結算貨幣。
- 外匯的成本貨幣（cost currency）通常為計價貨幣（quote currency）。
- Portfolio 以成本貨幣（cost currency）彙總每個金融商品（instrument）的已實現損益（PnL）。
- 多貨幣總計需要在 Position 類別之外轉換。

## 手續費與成本

部位（position）追蹤成交（fill）手續費：

- 手續費依貨幣累計。
- 每筆成交（fill）的手續費會加入累計總額。
- 支援多種手續費貨幣。
- 已實現損益（PnL）僅在以部位（position）的成本貨幣（cost currency）計價時，才計入手續費。
- 其他手續費分開追蹤，可能需要轉換。

```python
commissions = position.commissions()
# Returns list[Money] with aggregated commission totals per currency

notional = position.notional_value(current_price)
# Returns Money in quote (linear), base (inverse), or settlement currency (quanto)
```

:::warning
在 Python 中，`notional_value()` 於下列條件下會拋出 `ValueError`：

- 反向部位（position）缺少基準貨幣（base currency）。
- 對非權利金反向部位（position）傳入不為正的價格。
- 結果無法以 `Money` 表示。

Rust 呼叫端可用 `try_notional_value()` 處理這些計算錯誤；計算失敗時 `notional_value()` 會 panic。
:::

## 部位（position）屬性與狀態

### 識別碼

- `id`：唯一部位（position）識別碼。
- `instrument_id`：交易的金融商品（instrument）。
- `account_id`：持有部位（position）的帳戶。
- `trader_id`：擁有部位（position）的交易者。
- `strategy_id`：管理部位（position）的 strategy。
- `opening_order_id`：開倉的客戶端委託（order） ID（client order ID）。
- `closing_order_id`：平倉的客戶端委託（order） ID（client order ID）（若由成交（fill）平倉）。

### 部位（position）狀態

- `side`：當前部位（position）方向（`LONG`、`SHORT` 或 `FLAT`）。
- `entry`：當前週期的開倉方向（`LONG` 為 `BUY`，`SHORT` 為 `SELL`）。部位（position）反轉方向時會更新。
- `quantity`：當前部位（position）絕對大小。
- `signed_qty`：帶符號的部位（position）大小（`LONG` 為正，`SHORT` 為負）。
- `peak_qty`：當前開倉-平倉週期內達到的最大數量。
- `is_open`：部位（position）當前是否開倉中。
- `is_closed`：部位（position）是否已關閉（`FLAT`）。
- `is_long`：部位（position）方向是否為 `LONG`。
- `is_short`：部位（position）方向是否為 `SHORT`。

### 定價與評價

- `avg_px_open`：平均進場價格。
- `avg_px_close`：平倉時的平均出場價格。
- `realized_pnl`：已實現損益（PnL）。
- `realized_return`：以小數表示的已實現報酬率（例如 5% 為 0.05）。
- `quote_currency`：金融商品（instrument）的計價貨幣（quote currency）。
- `base_currency`：基準貨幣（base currency）（若適用）。
- `settlement_currency`：損益（PnL）結算貨幣。

未拆分的成交（fill）反轉單一部位（position）時，價格均價與報酬率如何重置、已實現損益（PnL）如何保持累計，見[反轉會計（reversal accounting）](../../../docs/concepts/positions.md#reversal-accounting)。

### 金融商品（instrument）規格

- `multiplier`：合約乘數。
- `price_precision`：價格的小數精度。
- `size_precision`：數量的小數精度。
- `is_inverse`：金融商品（instrument）是否為反向。

### 時間戳

- `ts_init`：部位（position）初始化時刻。
- `ts_opened`：部位（position）開倉時刻。
- `ts_last`：最後更新時間戳。
- `ts_closed`：部位（position）平倉時刻（若已關閉）。
- `duration_ns`：開倉到平倉的持續時間（奈秒），開倉中為零。

### 相關資料

- `symbol`：金融商品（instrument）的代號（symbol）。
- `venue`：交易的 venue。
- `client_order_ids`：當前週期保留成交（fill）的唯一客戶端委託（order） ID（client order ID）。
- `venue_order_ids`：當前週期保留成交（fill）的唯一 venue 委託（order）ID。
- `trade_ids`：當前週期保留成交（fill）的唯一 trade ID。
- `events`：當前週期保留的委託（order）成交（fill）事件。
- `adjustments`：當前週期保留的部位（position）調整。
- `event_count`：當前週期保留的成交（fill）事件數。
- `last_event`：最近保留的成交（fill）事件。
- `last_trade_id`：最近保留成交（fill）的 trade ID。

:::info
完整的型別資訊與詳細屬性文件，見 Position [API 參考](https://nautilustrader.io/docs/python-api-latest/model/position.html#nautilus_trader.model.Position)。
:::

## 事件與追蹤

每個 `Position` 物件記錄其當前開倉-平倉週期的成交（fill）與調整：

- 成交（fill）事件保持套用順序。
- 客戶端委託（order） ID（client order ID）、venue 委託（order）ID 與 trade ID 的存取器回傳排序後的唯一值。
- `event_count` 回報保留的成交（fill）事件數。
- 已關閉的 `NETTING` 週期會在前述快取快照中保留其事件歷史。

這些資料支援：

- 詳細的部位（position）分析。
- 交易對帳（reconciliation）。
- 績效歸因。
- 稽核軌跡。

:::tip
使用 `position.events()` 存取當前週期保留的成交（fill）以進行對帳（reconciliation）。`position.trade_ids()` 的結果有助於與經紀商結單核對。對帳（reconciliation）最佳實務見[執行指南](../../../docs/concepts/execution/index.md)。
:::

## 數值精度

> Converting `Position` float outputs back to decimal, including through `signed_decimal_qty()`,
> cannot restore discarded precision.

`Position` 對帶符號數量、平均價格、已實現報酬率與損益（PnL）中間值使用 `f64`。`Price`、`Quantity` 與 `Money` 在 API 邊界保留其定點表示，但這些型別與 `f64` 之間的轉換可能引入捨入。

`f64` 只能精確表示到 `2^53` 的每個整數；超過該邊界後，轉換可能遺失低位元。它提供約 15 至 16 位有效十進位數字，而非固定數量的精確小數位。

此設計避免了任意精度算術的較高計算成本。平均價格計算也避免將原始定點值相乘，因為那些乘積可能溢位其整數表示。平均價格重用先前的 `f64` 平均值，而已實現損益（PnL）會隨成交（fill）累積而在 `Money` 與 `f64` 之間轉換。最終精度取決於數值、結算貨幣精度與成交（fill）順序。

數值限制影響數量、反向損益（PnL）與高精度成交（fill）：

- **數量**：`quantity` 由 `signed_qty` 依金融商品（instrument）的 `size_precision` 推導。若該轉換將殘餘數量捨入為零，部位（position）會成為 `FLAT` 並將 `signed_qty` 正規化為零。
- **反向損益（PnL）**：非權利金金融商品（instrument）的計算會拒絕非正的開倉或平倉價格，以及低於 `1e-15` 的正價格。
- **DeFi 精度**：啟用 `defi` feature 時，將超過 16 個小數位的 `Price` 或 `Quantity` 轉換為 `f64` 會 panic，因此 `Position` 不支援 17 或 18 個小數位的成交（fill）值。

`crates/model/src/position.rs` 中的測試涵蓋 `0.01` 美元手續費、九位小數的價格輸入、100 筆連續成交（fill）、從 `0.00001` 到 `99999.99999` 的價格，以及同價往返。這些案例並不建立通用的精度界限。

:::warning
若工作流程需要為法規申報或稽核紀錄進行精確十進位算術，請從原始成交（fill）與調整另行執行並保留十進位計算。將 `Position` 的浮點輸出轉回十進位（包括透過 `signed_decimal_qty()`）無法還原已捨棄的精度。`Position` 不提供精確十進位保證。請驗證應用程式使用的金融商品（instrument）、貨幣、金額範圍與成交（fill）序列。
:::

## 與其他元件的整合

部位（position）與數個關鍵元件互動：

- **Portfolio**：跨金融商品（instrument）與 strategy 彙總部位（position）曝險（exposure）與損益（PnL）。
- **ExecutionEngine**：從成交（fill）建立並更新部位（position）。
- **Cache**：儲存當前部位（position）狀態與已關閉週期快照。
- **RiskEngine**：在檢查委託（order）是否減少曝險（exposure）時，讀取未平倉部位（position）。

:::info
價差金融商品（instrument）不會建立部位（position）。連動委託（contingency order）仍可為價差觸發，但它們在沒有部位（position）連結的情況下運作。引擎會將價差金融商品（instrument）與一般部位（position）分開處理。
:::

## 相關指南

- [Events](../../../docs/concepts/events/)：成交（fill）如何產生部位（position）事件。
- [Orders](../../../docs/concepts/orders/)：建立與修改部位（position）的委託（order）。
- [Execution](../../../docs/concepts/execution/index.md)：更新部位（position）的成交（fill）處理。
- [Portfolio](../../../docs/concepts/portfolio.md)：Portfolio 層級的部位（position）彙總。

## 譯註

- 原文站內絕對路徑連結（`/docs/python-api-latest/live.html#...LiveExecutionEngineConfig`、`/docs/python-api-latest/model/position.html#...Position`）在譯文中改寫為完整 `https://nautilustrader.io/docs/...` URL（站內相對前綴在譯文位置無法解析，連結目標相同）。
- 原文同頁錨點（`#position-snapshotting`、`#settlement-at-contract-expiration`、`#reversal-accounting`）與相對連結（`execution/`、`events/`、`orders/`、`portfolio.md`）一律改指原文 `docs/` 路徑。
- 金句 blockquote：原文關鍵句以 `>` 保留英文（afml 風格），譯文緊隨其後。
- 「翻轉（flip）」沿用 glossary C 表 flip case（翻轉情境）家族；「穿越零軸」對應 reconciliation 頁的 zero-crossing（零軸穿越（zero-crossing））概念；「反轉」對應本頁反轉會計（reversal accounting）的 reversal；reconciliation 頁同語境（部位（position）方向翻轉）的 EN 用詞為 flip（"Position side flip"），譯作「翻轉」。
- 本頁無 Python import 語境，無 v1 `nautilus_trader.(model|common).` 深 import 殘留。
