# emulated 委託（Emulated orders）

> 原文：[docs/concepts/orders/emulated.md](../../../../docs/concepts/orders/emulated.md) · 最後對齊 `55c0e82053`
> EN blob: `aec9551516d3843a8fd30d2fa69ac7ce673065ca`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群的訂單模擬機制專頁——`OrderEmulator` 監控由 `emulation_trigger` 選定的市場資料，在 venue（交易場所）不原生支援某些委託（order）類型時於本地代為觸發：委託（order）滿足釋出（release）條件時被轉換為 `MARKET` 或 `LIMIT` 委託（order），並路由至配置的執行演算法（execution algorithm）或執行引擎（execution engine）。頁面依序涵蓋：`emulation_trigger` 的三個本地可用值與 `None` 停用（含不支援值的取消行為與快取資料的立即釋出（release））、emulated 委託（order）的生命週期（提交即檢查 → 持有 → 釋出（release） → 路由至執行路徑，附風控保證的警示）、可 emulation 的委託（order）類型對照、`Cache` 查詢，以及重啟後的恢復。與 [Execution](../../../../docs/concepts/execution/index.md)（命令路由全貌）、[Strategies](../../../../docs/concepts/strategies.md)（提交端視角）互補。

## 正文

emulation 讓你即使在交易 venue 不原生支援某些委託（order）類型時，也能使用它們。

> Emulation lets you use order types even when your trading venue does not natively support them.

`OrderEmulator` 監控由 `emulation_trigger` 選定的市場資料。當本地委託（order）滿足其釋出（release）條件時，emulator 會將它轉換為 `MARKET` 或 `LIMIT` 委託（order），並將該委託（order）路由至配置的執行演算法（execution algorithm）或執行引擎（execution engine）。例如，一張 emulated `STOP_LIMIT` 在停損價觸發後會變成 `LIMIT` 委託（order）。

## 提交委託（order）以進行 emulation

**支援的觸發值**：在委託（order）建構子或 `OrderFactory` 方法上設定 `emulation_trigger`。本地 emulator 接受這些值。

| 觸發類型     | 使用的市場資料                       |
| ------------ | ------------------------------------ |
| `DEFAULT`    | quote 報價；本地行為與 `BID_ASK` 相同。 |
| `BID_ASK`    | 最佳 bid 與 ask 報價。               |
| `LAST_PRICE` | trade 資料。                         |

將 `emulation_trigger` 保持為 `None`，即可停用本地 emulation 並經正常路徑提交。

其他 `TriggerType` 值描述某些 venue 支援的觸發方式，但本地 `OrderEmulator` 不接受它們作為 `emulation_trigger` 值。

:::warning
emulator 會取消以任何其他 `emulation_trigger` 值提交的委託（order），並將不支援的觸發類型記錄為錯誤。
:::

**觸發行為**：emulation 的行為取決於選定的觸發類型。

- 對停損單（stop order），emulator 將觸發價與選定的市場資料比對。
- 對追蹤停損單（trailing-stop order），它依該市場資料更新追蹤觸發價。
- 對 emulated `LIMIT` 委託（order），它將限價與該市場資料比對，相符時釋出（release）一張 `MARKET` 委託（order）。

**快取資料**：emulator 會為觸發用的金融商品（instrument）建立一個撮合核心。第一張委託（order）的 `emulation_trigger` 決定用來初始化該核心的快取市場資料。

- `DEFAULT` 與 `BID_ASK` 使用最新快取 quote 的 bid 與 ask。
- `LAST_PRICE` 使用最新快取的 trade 價格。

符合此資料的合格委託（order）會在提交時即釋出（release），**且不發 `OrderEmulated` 事件**。若選定的資料來源沒有快取資料，該委託（order）會保持 emulated，直到相符的市場資料到達。

## 技術細節

同一個 `OrderEmulator` 元件在所有[環境情境（environment context）](../../../../docs/concepts/architecture.md#environment-contexts)中，管理受支援的 emulated 委託（order）類型。

:::note
NautilusTrader 不會為 emulated 委託（order）配置固定的數量上限。可用記憶體與市場資料處理的成本，構成實際上的限制。
:::

## 生命週期

**生命週期**：emulated 委託（order）會依序經歷這些階段。

1. `Strategy` 透過 `submit_order` 提交它，該方法會將它路由至 `OrderEmulator`。
2. `OrderEmulator` 檢查能否立即釋出（release）。若委託（order）不相符，它會在本地持有並監控它。
3. 對已持有的委託（order），相符的市場更新會將它轉換為 `MARKET` 或 `LIMIT` 委託（order），並在所需價格可用後釋出（release）它。
4. `exec_algorithm_id` 有設定時，emulator 會將釋出（release）的委託（order）路由至 `ExecutionAlgorithm`，否則路由至 `ExecutionEngine`。

:::warning[emulation 不保證交易前風控檢查]
strategy 的提交會直接進入 `OrderEmulator`。直接釋出（release）的委託（order）會送往 `ExecutionEngine`，不經過 `RiskEngine` 的命令檢查。風控引擎（risk engine）會收到 `OrderReleased` 事件供記錄，但不會驗證它。執行演算法（execution algorithm）的 `submit_order` 方法則會將其提交送經風控引擎（risk engine）。不要僅依賴 emulation 來強制執行交易前風控限制。
:::

:::note
strategy 可以修改或取消 emulated 委託（order），cancel-all 請求也會包含它們。
:::

:::info
emulated 委託（order）在轉換後仍保留其客戶端委託（order） ID（client order ID），因此快取查詢會繼續使用同一個 ID。
:::

### 被持有的 emulated 委託（order）

**持有期間**：`OrderEmulator` 持有一張委託（order）期間，會執行這些動作。

- 它會快取原始的 `SubmitOrder` 命令。
- 它會在本地撮合核心中處理該委託（order）。
- 若沒有現成的相符訂閱，它會訂閱所需的 quote 或 trade 資料。
- 在釋出（release）或取消之前，它接受 strategy 的修改與市場驅動的更新。

### 已釋出（release）的 emulated 委託（order）

**釋出（release）序列**：當市場資料與一張 emulated 委託（order）相符時，釋出（release）會依序執行這些動作。

1. 它透過另一個 `OrderInitialized` 事件，將該委託（order）轉換為 `MARKET` 或 `LIMIT` 委託（order）。這會將 `emulation_trigger` 設為 `None`，讓各元件不再將該委託（order）視為 emulated。
2. 它更新原始的 `SubmitOrder` 命令，使其描述轉換後的委託（order）。
3. 它將該命令送至配置的 `ExecutionAlgorithm`，或（未配置時）`ExecutionEngine`。執行引擎（execution engine）會將合格的委託（order）路由至 `ExecutionClient`。

## 可進行 emulation 的委託（order）類型

**釋出（release）類型**：釋出（release）的類型取決於原本 emulated 的委託（order）類型。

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

`MARKET` 釋出（release）會保留原始的有效時間（time-in-force），唯 `GTD` 會變為 `GTC`，因為市價委託（market order）不支援 `GTD`。

:::warning
未附限價提交的 emulated `TRAILING_STOP_LIMIT`，其限價由追蹤計算取得。若該委託（order）在計算成功前觸發，emulator 會記錄警告並讓它保持 emulated。一旦某次市場更新讓計算得以產生限價，下一個相符的更新便會釋出（release）該委託（order）。

例如，`LAST_OR_BID_ASK` 觸發類型需要一筆最後的 trade 價格。`BID_ASK` emulation trigger 只會讓 emulator 訂閱 quote。因此，該委託（order）會保持持有，直到 trade 資料進入快取（例如來自 strategy 的 trade 訂閱）。
:::

## 查詢

使用 `Cache` 或委託（order）物件，查詢 emulation 狀態。

### 透過 `Cache`

**`Cache` 方法**：`Cache` 提供這些方法。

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

**最佳實踐**：操作 emulated 委託（order）時，遵守這些規則。

- 查詢 `Cache`，而不是把委託（order）參照存在本地。
- 把委託（order）類型會在釋出（release）時改變納入考量。
- 處理釋出（release）委託（order）執行路徑上的拒絕（denial）與駁回（rejection）。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md) — 委託（order）概念、執行指示與 order factory。
- [Advanced orders](../../../../docs/concepts/orders/advanced.md) — 委託（order）清單（order list）、連動委託（contingency order）類型與 bracket 委託（bracket order）。
- [Strategies](../../../../docs/concepts/strategies.md) — 從 strategy 端管理委託（order）。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 corpus 慣例）。
- emulated／emulation 依 glossary A 類保留英文（`OrderEmulator` 語境），動詞用法（emulate）比照辦理；「釋出（release）」為 glossary B 詞（emulation 語境；與資源釋放的「釋放」——如 `on_dispose`——區分）。
- EN 本輪改版重寫了釋出（release）後的路徑語義：emulated 委託（order）釋出（release）後不再重經 `RiskEngine` 檢查（舊版「提交前再風控」的階段已移除），而是路由至 `ExecutionAlgorithm`／`ExecutionEngine`——emulation 不保證交易前風控檢查，詳見「生命週期」的警示；執行演算法（execution algorithm）的 `submit_order` 提交則會經過風控引擎（risk engine）。
- 本頁無 Python 程式碼塊，無 v1 深層 import 殘留；`Cache` 查詢方法的完整說明見已譯的 cache 頁。
- `NO_TRIGGER` 已不作為本地 emulator 接受的 `emulation_trigger` 值列於表格：EN 新版改以 `None` 停用本地 emulation，其餘不支援值會被取消並記錄錯誤（見「提交委託（order）以進行 emulation」的警示）。
