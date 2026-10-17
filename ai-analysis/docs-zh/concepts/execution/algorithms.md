# 執行演算法（Execution Algorithms）

> 原文：[docs/concepts/execution/algorithms.md](../../../../docs/concepts/execution/algorithms.md) · 最後對齊 `77ca77bd8d`
> W0 結構遷移（2026-10-17）：自 concepts/execution.md 拆分，內容未對齊 rc7——見 [w0-mapping.md](../../../reports/docs-zh-reconciliation/w0-mapping.md)
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

execution 家族的演算法頁——`ExecutionAlgorithm` 接收由 `exec_algorithm_id` 選定的主委託（primary order），可將其拆分為較小的衍生委託（spawned order）：內建原生 Rust 的 TWAP 實作（固定間隔切片）、自訂 Python 演算法的撰寫（`on_order(...)`／`deny_order(...)` 原因碼）、衍生委託（spawned order）的 ID 模式與數量扣回規則，以及 `Cache` 的演算法委託（order）查詢。互補頁：[執行（Execution）](../../../../docs/concepts/execution/index.md)（元件路由與命令結果）、[執行對帳（reconciliation）](../../../../docs/concepts/execution/reconciliation.md)（live 狀態恢復）。

## 正文

`ExecutionAlgorithm` 接收由 `exec_algorithm_id` 選定的主委託（primary order），並可將其拆分為較小的衍生委託（spawned order）。NautilusTrader 支援自訂演算法，並內建原生 Rust 的 TWAP 實作。

元件與路由模型見[執行（Execution）](../../../../docs/concepts/execution/index.md#execution-flow)。

## TWAP（時間加權平均價格，Time-Weighted Average Price）

TWAP 將主委託（primary order）分散到固定間隔，以降低一次提交全部數量的市場衝擊。要在已初始化的 `BacktestEngine` 註冊原生演算法：

```python
from nautilus_trader.model import ExecAlgorithmId
from nautilus_trader.config import ExecutionAlgorithmConfig

engine.add_native_exec_algorithm(
    "TwapAlgorithm",
    ExecutionAlgorithmConfig(exec_algorithm_id=ExecAlgorithmId("TWAP")),
)
```

路由到 TWAP 的委託（order）需要這些字串值的 `exec_algorithm_params`：

| 鍵             | 含義                                     |
| -------------- | ---------------------------------------- |
| `horizon_secs`  | 與間隔共同決定切片的總期間。             |
| `interval_secs` | 切片之間的時間。                         |

兩個值都必須解析為正數，且 `horizon_secs` 至少須為 `interval_secs`。演算法立即提交第一個切片，其餘切片依配置間隔提交。當委託（order）類型、金融商品（instrument）或排程不受支援或無效時，TWAP 會在提交前拒絕（denied）主委託（primary order）。

## 撰寫執行演算法（execution algorithm）

要定義 Python 執行演算法（execution algorithm），繼承 `ExecutionAlgorithm` 並實作 `on_order(...)`：

```python
from nautilus_trader.model import ExecAlgorithmId
from nautilus_trader.trading import ExecutionAlgorithm
from nautilus_trader.config import ExecutionAlgorithmConfig


class MyExecutionAlgorithm(ExecutionAlgorithm):
    def __init__(self) -> None:
        super().__init__(
            ExecutionAlgorithmConfig(exec_algorithm_id=ExecAlgorithmId("MY-ALGO")),
        )

    def on_order(self, order) -> None: ...
```

Python 執行演算法（execution algorithm）提供快取與 Portfolio 存取、計時器用的時鐘、訊號，以及產生委託（order）的方法。

註冊後，訊息匯流排（message bus）會將委託（order）路由到 `ExecAlgorithmId` 與其 `exec_algorithm_id` 相符的演算法。可選的 `exec_algorithm_params` 欄位是 `Mapping[str, str]`。覆寫 `on_order_list(...)` 可將清單作為單位處理；其預設實作會將每筆委託（order）傳給 `on_order(...)`。

:::warning
在執行委託（order）前，先驗證必要的 `exec_algorithm_params` 鍵並解析其字串值。當委託（order）無法執行時，以標準化[原因碼](../../../../docs/concepts/execution/index.md#order-denied-reasons)呼叫 `deny_order(...)`，例如
`VALIDATION_FAILED: horizon_secs not found in exec_algorithm_params`。
:::

執行演算法（execution algorithm）收到的委託（order）是主委託（primary order）。使用這些方法建立衍生委託（spawned order）：

- `spawn_market(...)`：建立 `MARKET` 委託（order）。
- `spawn_market_to_limit(...)`：建立 `MARKET_TO_LIMIT` 委託（order）。
- `spawn_limit(...)`：建立 `LIMIT` 委託（order）。

每個方法以主委託（primary order）作為第一個引數。預設會從主委託（primary order）數量扣除衍生委託（spawned order）的 `quantity`。傳入 `reduce_primary=False` 可保持主委託（primary order）數量不變。

:::warning
當 `reduce_primary=True` 時，衍生數量不得超過主委託（primary order）的 `leaves_qty`（剩餘未成交（fill）數量）。
:::

若衍生委託（spawned order）在接受之前被拒絕（denied）或駁回（rejected），被扣除的數量會自動還原到主委託（primary order）。一旦被 venue 接受，該扣減即視為已承諾。

執行演算法（execution algorithm）可持續產生衍生委託（spawned order）、提交剩餘的主委託（primary order），或兩者並行。內建 TWAP 演算法會在最後一個間隔提交剩餘的主委託（primary order）。

<!-- TODO(W2a): Custom execution algorithms——EN 新增衍生委託結果對主委託數量的影響細節（Unfilled quantity／Late fill／報價數量換算／作廢回補） -->

## 衍生委託（spawned order）

每筆衍生委託（spawned order）將 `exec_spawn_id` 設為主委託（primary order）的 `client_order_id`。自身的 `client_order_id` 遵循此模式：

```text
{exec_spawn_id}-E{spawn_sequence}
```

例如，從 `O-20230404-001-000` 衍生的第一筆委託（order）ID 為 `O-20230404-001-000-E1`。

:::note
主委託（primary order）與衍生委託（spawned order）的用語，是為了區分執行切片與父子連動委託（contingency order）關係。
:::

## 執行演算法（execution algorithm）委託（order）的管理

`Cache` 提供兩個主要查詢：

- `orders_for_exec_algorithm(...)`：回傳某演算法的委託（order），可選 venue、金融商品（instrument）
  （instrument）、strategy、帳戶與方向篩選。
- `orders_for_exec_spawn(...)`：回傳主委託（primary order）`ClientOrderId` 對應的主委託（primary order）
  （primary order）與其衍生委託（spawned order）。

## 譯註

- 本頁 Python 範例皆為 `nautilus_trader.<module>` 頂層 import，無 `nautilus_trader.model.*`／`nautilus_trader.common.*` 形式的 v1 殘留。
- 本頁由 W0 結構遷移自查 concepts/execution.md 原「執行演算法（execution algorithm）」節族（標題層級自 H3 升為 H2）；原文在 rc7 對應頁為 docs/concepts/execution/algorithms.md，節名與內容已有擴展，逐節對齊屬 W2a。

## 相關指南

- [Execution](../../../../docs/concepts/execution/index.md)：元件路由、OMS 行為、風控檢查與命令結果。
- [Orders](../../../../docs/concepts/orders/)：委託（order）型別與管理。

<!-- TODO(W2a): 相關指南補 Execution policies（policies.md 譯文完成後） -->
