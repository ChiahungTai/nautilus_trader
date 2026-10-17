# emulated 委託（Emulated orders）

> 原文：[docs/concepts/orders/emulated.md](../../../../docs/concepts/orders/emulated.md) · 最後對齊 `a878206761`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群的訂單模擬機制專頁——`OrderEmulator` 監控由 `emulation_trigger` 選定的市場資料，在 venue（交易場所）不原生支援某些委託（order）類型時於本地代為觸發：委託（order）滿足釋出（release）條件時被轉換為 `MARKET` 或 `LIMIT` 委託（order），並走正常的風控與執行路徑。頁面依序涵蓋：`emulation_trigger` 的四個本地可用值、emulated 委託（order）的生命週期（持有 → 釋出（release） → 再風控）、可 emulation 的委託（order）類型對照、`Cache` 查詢，以及重啟後的恢復。與 [Execution](../../../../docs/concepts/execution/index.md)（命令路由全貌）、[Strategies](../../../../docs/concepts/strategies.md)（提交端視角）互補。

## 正文

emulation 讓你即使在交易 venue 不原生支援某些委託（order）類型時，也能使用它們。

> Emulation lets you use order types even when your trading venue does not natively support them.

`OrderEmulator` 監控由 `emulation_trigger` 選定的市場資料。當本地委託（order）滿足其釋出（release）條件時，emulator 會將它轉換為 `MARKET` 或 `LIMIT` 委託（order），並經由正常的風控與執行路徑送出。例如，一張 emulated `STOP_LIMIT` 在停損價觸發後會變成 `LIMIT` 委託（order）。

## 提交委託（order）以進行 emulation

在委託（order）建構子或 `OrderFactory` 方法上設定 `emulation_trigger`。本地 emulator 接受這些值：

| 觸發類型     | 使用的市場資料                       |
| ------------ | ------------------------------------ |
| `DEFAULT`    | quote 報價；本地行為與 `BID_ASK` 相同。 |
| `BID_ASK`    | 最佳 bid 與 ask 報價。               |
| `LAST_PRICE` | trade 資料。                         |
| `NO_TRIGGER` | 不做本地 emulation；經正常路徑提交。 |

其他 `TriggerType` 值描述某些 venue 支援的觸發方式，但本地 `OrderEmulator` 不接受它們作為 `emulation_trigger` 值。

觸發類型的選擇決定委託（order）emulation 的行為：

- 對停損單（stop order），emulator 將觸發價與選定的市場資料比對。
- 對追蹤停損單（trailing-stop order），它依該市場資料更新追蹤觸發價。
- 對 emulated `LIMIT` 委託（order），它將限價與該市場資料比對，相符時釋出（release）一張 `MARKET` 委託（order）。

## 技術細節

同一個 `OrderEmulator` 元件在所有[環境情境（environment context）](../../../../docs/concepts/architecture.md#environment-contexts)中，管理受支援的 emulated 委託（order）類型。

:::note
NautilusTrader 不會為 emulated 委託（order）配置固定的數量上限。可用記憶體與市場資料處理的成本，構成實際上的限制。
:::

## 生命週期

emulated 委託（order）會依序經歷這些階段：

1. `Strategy` 透過 `submit_order` 提交它。
2. `RiskEngine` 套用交易前檢查，可能將它拒絕（deny）。
3. `OrderEmulator` 在本地持有並監控它。
4. 相符的市場更新將它轉換為 `MARKET` 或 `LIMIT` 委託（order）並釋出（release）。
5. 提交至 venue 前，`RiskEngine` 會再次檢查釋出（release）的委託（order）。

:::note
emulated 委託（order）會通過正常的風控。strategy 可以修改或取消它們，cancel-all 請求也會包含它們。
:::

:::info
emulated 委託（order）在轉換後仍保留其客戶端委託（order） ID（client order ID），因此快取查詢會繼續使用同一個 ID。
:::

### 被持有的 emulated 委託（order）

當 `OrderEmulator` 持有一張委託（order）時：

- 它會快取原始的 `SubmitOrder` 命令。
- 它會在本地撮合核心中處理該委託（order）。
- 若沒有現成的相符訂閱，它會訂閱所需的 quote 或 trade 資料。
- 在釋出（release）或取消之前，它接受 strategy 的修改與市場驅動的更新。

### 已釋出（release）的 emulated 委託（order）

當市場資料與一張 emulated 委託（order）相符時，釋出（release）會執行這些動作：

- 它透過另一個 `OrderInitialized` 事件，將該委託（order）轉換為 `MARKET` 或 `LIMIT` 委託（order）。
- 它將委託（order）的 `emulation_trigger` 設為 `NO_TRIGGER`，讓各元件不再將它視為 emulated。
- 它將轉換後的委託（order）與原始的 `SubmitOrder` 命令，重新送經 `RiskEngine`。
- 若風控引擎（risk engine）沒有將它拒絕（deny），`ExecutionEngine` 會將它路由至 `ExecutionClient`。

## 可進行 emulation 的委託（order）類型

釋出（release）的類型取決於原本 emulated 的委託（order）類型：

| 用於 emulation 的委託（order）類型 | 可 emulate | 釋出（release）類型 |
| ---------------------------------- | ---------- | ------------------- |
| `MARKET`               | -  | N/A        |
| `MARKET_TO_LIMIT`      | -  | N/A        |
| `LIMIT`                | ✓  | `MARKET`   |
| `STOP_MARKET`          | ✓  | `MARKET`   |
| `STOP_LIMIT`           | ✓  | `LIMIT`    |
| `MARKET_IF_TOUCHED`    | ✓  | `MARKET`   |
| `LIMIT_IF_TOUCHED`     | ✓  | `LIMIT`    |
| `TRAILING_STOP_MARKET` | ✓  | `MARKET`   |
| `TRAILING_STOP_LIMIT`  | ✓  | `LIMIT`    |

## 查詢

使用 `Cache` 或委託（order）物件，查詢 emulation 狀態。

### 透過 `Cache`

`Cache` 提供這些方法：

- `self.cache.orders_emulated(...)` 回傳所有符合其篩選條件的 emulated 委託（order）。
- `self.cache.is_order_emulated(...)` 檢查單一客戶端委託（order） ID（client order ID）。
- `self.cache.orders_emulated_count(...)` 回傳相符 emulated 委託（order）的數量。

完整細節見 [API 參考](https://nautilustrader.io/docs/python-api-latest/cache.html)。

### 直接查詢委託（order）物件

使用 `order.is_emulated` 直接查詢委託（order）物件。值為 `False` 表示該委託（order）已被釋出（release），或從未被 emulate。

:::warning
不要持有 emulated 委託（order）的本地參照。該委託（order）物件會在 emulated 委託（order）被釋出（release）時轉換。請改用 `Cache`。
:::

## 持久化與恢復

啟動時，`OrderEmulator` 會重新啟用由配置的快取資料庫還原進快取的 emulated 委託（order）。這讓它們的狀態在重啟之間得以保留。

## 最佳實踐

操作 emulated 委託（order）時：

1. 查詢 `Cache`，而不是把委託（order）參照存在本地。
2. 把委託（order）類型會在釋出（release）時改變納入考量。
3. 無論是初始風控檢查、還是釋出（release）時的風控檢查，都要處理可能的拒絕（denial）。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md) — 委託（order）概念、執行指示與 order factory。
- [Advanced orders](../../../../docs/concepts/orders/advanced.md) — 委託（order）清單（order list）、連動委託（contingency order）類型與 bracket 委託（bracket order）。
- [Strategies](../../../../docs/concepts/strategies.md) — 從 strategy 端管理委託（order）。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 corpus 慣例）。
- emulated／emulation 依 glossary A 類保留英文（`OrderEmulator` 語境），動詞用法（emulate）比照辦理；「釋出（release）」沿用 corpus strategies.md 先例（與資源釋放的「釋放」——如 `on_dispose`——區分）。兩者均為 glossary 相關詞條待補項（emulated 已 A 類在表、release 未登錄），建議 release 入表。
- 本頁無 Python 程式碼塊，無 v1 深層 import 殘留；`Cache` 查詢方法的完整說明見已譯的 cache 頁。
- 觸發類型表只涵蓋本地 `OrderEmulator` 接受的四個 `emulation_trigger` 值；venue 端原生支援的其他 `TriggerType`（如 `LAST_OR_BID_ASK`）須由 venue 自己觸發，本地不代勞——這是本頁「本地 emulator 不接受其他值」一句的實務含義。
