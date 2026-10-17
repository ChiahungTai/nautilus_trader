# 執行（Execution）

> 原文：[docs/concepts/execution.md](../../../docs/concepts/execution/index.md) · 最後對齊 `77ca77bd8d`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁深掘 NautilusTrader 的執行體系：從 `Strategy` 的提交方法出發，命令如何在 `OrderEmulator`、`ExecutionAlgorithm`、`RiskEngine`、`ExecutionEngine` 與 `ExecutionClient` 之間路由分流；命令結果依證據分類（確定本地失敗／確定結果／未知 live 結果）與 `OrderDenied` 原因碼總表；OMS（NETTING／HEDGING）對部位（position）ID 的影響；風控引擎（risk engine）的驗證清單與交易狀態；TWAP 與自訂執行演算法（execution algorithm）的主委託（primary order）／衍生委託（spawned order）模型；own order book、超額成交（overfill）與重複成交（fill）偵測、成交（fill）修正（fill correction）（`OrderFillVoided`），以及四種對帳（reconciliation）回報變體與外部委託（external order）建立。實作核心在 `nautilus-execution` crate（委託（order）執行、emulation 與對帳（reconciliation）的基礎組件），風控在 `nautilus-risk`，兩者均屬 crates 分層的交易層（架構定位見 architecture 頁）。互補頁：reconciliation（live 狀態恢復深掘）、orders/（委託（order）型別）、positions、events/ 與 strategies。

## 正文

NautilusTrader 協調跨多個 strategy 與 venue（交易場所）的委託（order）提交、風控檢查、venue 執行、對帳（reconciliation）與部位（position）更新。本頁說明支援執行的元件與訊息流。

主要的執行相關元件包括：

- `Strategy`
- `ExecutionAlgorithm`
- `OrderEmulator`
- `RiskEngine`
- `ExecutionEngine`
- `ExecutionClient`

## 執行流程

`Strategy` 建立在 data actor 能力之上，加入管理委託（order）與執行的方法：

- `submit_order(...)`
- `submit_order_list(...)`
- `modify_order(...)`
- `cancel_order(...)`
- `cancel_orders(...)`
- `cancel_all_orders(...)`
- `close_position(...)`
- `close_all_positions(...)`
- `query_account(...)`
- `query_order(...)`

這些方法透過訊息匯流排（message bus）送出點對點（point-to-point）執行命令。委託（order）建立也會發布如 `OrderInitialized` 的事件。

命令依不同路徑路由：

- `submit_order(...)` 對 emulated 委託（order）路由至 `OrderEmulator`，設有 `exec_algorithm_id` 時
  路由至 `ExecutionAlgorithm`，否則路由至 `RiskEngine`。
- `submit_order_list(...)` 依 emulation 與 `exec_algorithm_id` 遵循相同的分支行為。
- `modify_order(...)` 對 emulated 委託（order）路由至 `OrderEmulator`，否則路由至 `RiskEngine`。
- 取消與查詢命令可依命令與委託（order）狀態，直接路由至 `OrderEmulator`、`ExecutionAlgorithm`
  或 `ExecutionEngine`。

新委託（order）通常進入這些路徑之一：

`Strategy` -> `OrderEmulator` or `ExecutionAlgorithm` or `RiskEngine`

下游流程為：

`OrderEmulator` -> `ExecutionAlgorithm` or `ExecutionEngine`

`ExecutionAlgorithm` -> `RiskEngine` -> `ExecutionEngine` -> `ExecutionClient`

```mermaid
flowchart LR
    strategy[Strategy]
    emulator[OrderEmulator]
    algo[ExecutionAlgorithm]
    risk[RiskEngine]
    engine[ExecutionEngine]
    client[ExecutionClient]

    strategy --> emulator
    strategy --> algo
    strategy --> risk
    strategy --> engine
    emulator -. OrderReleased .-> risk
    emulator --> algo
    emulator --> engine
    algo --> risk
    risk <--> engine
    engine <--> client
```

執行路徑在抵達執行引擎（execution engine）與客戶端之前，會依 emulation 與演算法路由分支。

## 命令結果

執行命令依可取得的證據決定結果：

| 證據             | 含義                                         | 結果                                                                 |
| ---------------- | -------------------------------------------- | -------------------------------------------------------------------- |
| 確定的本地失敗   | 驗證證明命令未被送出。                       | 當失敗可歸因於該命令時，對提交予以拒絕（deny），或對修改／取消予以駁回（reject）。 |
| 確定的結果       | 撮合引擎（matching engine）或 venue 明確確認結果。 | 套用對應的 accepted、updated、canceled 或 rejected 事件。             |
| 未知的 live 結果 | 命令可能已送達 venue，但結果未知。           | 讓命令保持在途（in flight），不虛構駁回（rejection）。                |

失敗事件取決於命令種類與失敗何時成為確定：

| 命令                            | 事件                  | 含義                                                     |
| ------------------------------- | --------------------- | -------------------------------------------------------- |
| 提交或提交委託（order）清單（order list） | `OrderDenied`         | 本地檢查阻止提交；不發出 `OrderSubmitted` 事件。          |
| 提交或提交委託（order）清單（order list） | `OrderRejected`       | 提交已進入執行，其後被證明失敗。                         |
| 修改                            | `OrderModifyRejected` | 請求的修改被證明失敗。                                   |
| 取消、全數取消或批次取消        | `OrderCancelRejected` | 請求的取消被證明失敗。                                   |

> Nautilus emits the matching rejection only when the failure is attributable to that command and
> proves it was not sent. Otherwise, it logs the failure without inventing an outcome.

對修改或取消的準備，Nautilus 只在失敗可歸因於該命令且證明其未被送出時，才發出對應的駁回（rejection）；否則只記錄失敗，不虛構結果。

> A whole-request failure without per-order evidence does not prove that every child command failed.

成功的批次回應仍可能包含個別委託（order）的確定失敗。缺乏逐筆委託（order）證據的整體請求失敗，並不能證明每個子命令都失敗了。

:::note[未知的 live 結果]
傳輸錯誤、逾時、斷線、task 取消、adapter 請求重試耗盡、缺少確認（acknowledgment）與傳輸後的解析失敗，通常會讓 venue 結果保持未知。HTTP 狀態碼與速率限制，只有在 venue 專屬語義證明命令未被接受時才具確定性。

live 引擎起初讓未知結果保持在途（inflight），同時以串流更新、輪詢、查詢或對帳（reconciliation）判定 venue 狀態。之後的在途（inflight）檢查可在配置的重試上限之後，套用終態的對帳（reconciliation）事件。
:::

**在途（inflight）委託（in-flight order）**正在等待結果判定：

- `SUBMITTED`：初始提交等待接受或駁回（rejected）。
- `PENDING_UPDATE`：修改等待確認。
- `PENDING_CANCEL`：取消等待確認。

live 對帳（reconciliation）如何監控並解決這些狀態，見[runtime 檢查](../../../docs/concepts/execution/reconciliation.md#runtime-checks)。

## 委託（order）拒絕（denied）原因

本地拒絕（denial）（`OrderDenied`）帶有標準化的 `CATEGORY_CONDITION` 原因碼，並可附帶診斷後綴。只有開頭的代碼是權威格式。訊息使用下列形式：

- `CODE`：拒絕（denial）不需要診斷後綴時。
- `CODE: value`：單一型別化數值或自由文字診斷。
- `CODE: key=value, key=value`：多個型別化數值需要消歧時。
- `CODE: value; free text`：單一型別化數值之後接自由文字診斷。

下表涵蓋執行演算法（execution algorithm）與執行客戶端，以及風控引擎（risk engine）與執行引擎（execution engine）發出的本地拒絕（denial）。這些代碼是本地拒絕（denied）委託（order）的真相來源；venue 駁回（rejection）（`OrderRejected`）則承載 venue 提供的含義。adapter 在發出前會移除協定包裝並約束不受信任的 venue 文字，而不是以標準化的本地拒絕（denial）代碼取代。

價格與數量檢查也可能在 `OrderModifyRejected` 上發出這些以代碼開頭的原因：

- `PRICE_PRECISION_EXCEEDS_MAXIMUM`
- `PRICE_NOT_POSITIVE`
- `QUANTITY_PRECISION_EXCEEDS_MAXIMUM`
- `QUANTITY_EXCEEDS_MAXIMUM`
- `QUANTITY_BELOW_MINIMUM`

對價格類原因，`field` 為 `PRICE` 或 `TRIGGER_PRICE`，指名被駁回（rejected）的命令欄位。其他修改駁回（rejection）原因仍為自由格式；`OrderDeniedCode` 不分類它們。

只有當 venue 證據證明 post-only 委託（order）會交叉或立即撮合時，`OrderRejected.due_post_only` 才為 `true`。其他 venue 駁回（rejection）則保持 `false`。

<!-- Generated from the `OrderDeniedReason` enum (crates/model). Regenerate with: cargo test -p nautilus-model regenerate_order_denied_reasons_doc -- --ignored -->
<!-- BEGIN GENERATED: order-denied-reasons -->

| 代碼                                            | 說明                                                        |
| ----------------------------------------------- | ----------------------------------------------------------- |
| `PRICE_PRECISION_EXCEEDS_MAXIMUM`                | 價格精度超過金融商品（instrument）上限。                    |
| `PRICE_NOT_POSITIVE`                             | 價格不為正。                                                |
| `QUANTITY_PRECISION_EXCEEDS_MAXIMUM`             | 數量精度超過金融商品（instrument）上限。                    |
| `QUANTITY_CONVERSION_FAILED`                     | 委託（order）數量無法轉換以供風控檢查。                     |
| `QUANTITY_EXCEEDS_MAXIMUM`                       | 有效委託（order）數量超過金融商品（instrument）上限。       |
| `QUANTITY_BELOW_MINIMUM`                         | 有效委託（order）數量低於金融商品（instrument）下限。       |
| `INVALID_MAX_NOTIONAL_PER_ORDER`                 | 配置的每筆委託（order）名目金額（notional）上限無效。      |
| `INVALID_ORDER_SIDE`                             | 委託（order）方向對此操作無效。                             |
| `MISSING_EXPIRE_TIME`                            | GTD 委託（order）缺少到期時間。                             |
| `EXPIRE_TIME_IN_PAST`                            | 委託（order）的到期時間在過去。                             |
| `MISSING_TRAILING_OFFSET_TYPE`                   | 委託（order）缺少必要的追蹤偏移（trailing offset）類型。                      |
| `UNSUPPORTED_TRAILING_OFFSET_TYPE`               | 委託（order）的追蹤偏移（trailing offset）類型不受支援。                      |
| `MISSING_TRIGGER_TYPE`                           | 委託（order）缺少必要的觸發類型。                           |
| `MISSING_TRAILING_OFFSET`                        | 委託（order）缺少必要的追蹤偏移（trailing offset）。                           |
| `INSTRUMENT_NOT_FOUND`                           | 快取中找不到金融商品（instrument）。                        |
| `POSITION_NOT_FOUND`                             | 找不到 reduce-only 委託（order）對應的部位（position）。    |
| `MARKET_PRICE_UNAVAILABLE`                       | 委託（order）風控檢查沒有可用的市場價格。                   |
| `TRAILING_STOP_CALCULATION_FAILED`               | 追蹤停損觸發價格無法計算。                                   |
| `NOTIONAL_CALCULATION_FAILED`                    | 委託（order）名目金額（notional）無法計算。                 |
| `NOTIONAL_BELOW_MINIMUM`                         | 委託（order）名目金額（notional）低於金融商品（instrument）下限。 |
| `NOTIONAL_EXCEEDS_MAXIMUM`                       | 委託（order）名目金額（notional）超過金融商品（instrument）上限。 |
| `NOTIONAL_EXCEEDS_MAX_PER_ORDER`                 | 委託（order）名目金額（notional）超過配置的每筆上限。       |
| `NOTIONAL_EXCEEDS_FREE_BALANCE`                  | 委託（order）名目金額（notional）超過帳戶可用餘額。         |
| `INITIAL_MARGIN_CALCULATION_FAILED`              | 委託（order）初始保證金無法計算。                           |
| `INITIAL_MARGIN_EXCEEDS_FREE_BALANCE`            | 委託（order）初始保證金超過帳戶可用餘額。                   |
| `BETTING_BALANCE_LOCKED_CALCULATION_FAILED`      | 投注委託（order）應鎖定的餘額無法計算。                     |
| `CUMULATIVE_NOTIONAL_EXCEEDS_FREE_BALANCE`       | 累計委託（order）名目金額（notional）超過帳戶可用餘額。     |
| `CUMULATIVE_INITIAL_MARGIN_CALCULATION_FAILED`   | 累計初始保證金無法計算。                                     |
| `CUMULATIVE_INITIAL_MARGIN_EXCEEDS_FREE_BALANCE` | 累計初始保證金超過帳戶可用餘額。                             |
| `REDUCE_ONLY_WOULD_INCREASE_POSITION`            | reduce-only 委託（order）會增加部位（position）。           |
| `ORDER_LIST_INCOMPLETE`                          | 委託（order）清單（order list）在快取中缺少委託（order）。           |
| `ORDER_LIST_DENIED`                              | 委託（order）因其委託（order）清單（order list）未通過風控檢查而被拒絕（denied）。 |
| `TRADING_HALTED`                                 | 交易已暫停；新委託（order）被拒絕（denied）。               |
| `TRADING_STATE_REDUCING`                         | 交易處於縮減狀態；該委託（order）會增加曝險（exposure）。   |
| `RATE_LIMIT_EXCEEDED`                            | 超過委託（order）提交速率限制。                             |
| `STREAM_RECONCILING`                             | 重連後的串流對帳（reconciliation）正在進行；完成後請重試。  |
| `NO_EXECUTION_CLIENT`                            | 找不到路由命令對應的執行客戶端。                             |
| `CLIENT_VENUE_MISMATCH`                          | 執行客戶端不處理該委託（order）的 venue。                   |
| `SUBMIT_FAILED`                                  | 向執行客戶端提交委託（order）失敗。                         |
| `INVALID_CLIENT_ORDER_ID`                        | 客戶端委託（order） ID（client order ID）對該 venue 無效。           |
| `INVALID_POSITION_ID`                            | 提供的部位（position）ID 對委託（order）提交無效。          |
| `UNSUPPORTED_ORDER_LIST`                         | venue 不支援請求的委託（order）清單（order list）。                  |
| `UNSUPPORTED_ORDER_TYPE`                         | 委託（order）類型不受支援。                                 |
| `UNSUPPORTED_TIME_IN_FORCE`                      | 委託（order）的有效時間（time-in-force）不受支援。          |
| `UNSUPPORTED_TP_SL`                              | venue 不支援請求的停利／停損（take-profit／stop-loss）參數。 |
| `VALIDATION_FAILED`                              | 委託（order）在提交前未通過驗證。                           |

<!-- END GENERATED: order-denied-reasons -->

## 委託（order）管理系統（order management system，OMS）

委託（order）管理系統（order management system，OMS）類型決定委託（order）如何映射到金融商品（instrument）的部位（position）。strategy 與 venue（無論模擬或 live）各自使用由 `OmsType` enum 定義的 OMS 類型。

`OmsType` enum 有三個變體：

- `UNSPECIFIED`：strategy 使用 venue 的 OMS 類型。
- `NETTING`：部位（position）合併為每個金融商品（instrument）與 strategy 一個部位（position）。
- `HEDGING`：每個金融商品（instrument）與 strategy 可維持多個未平倉部位（position）。

當 strategy 與 venue 的 OMS 類型不一致時，`ExecutionEngine` 會在 `OrderFilled` 事件上指定或覆寫 `position_id`。

> A virtual position exists in NautilusTrader but not as a separate venue position.

虛擬部位（position）存在於 NautilusTrader，但不是獨立的 venue 部位（position）。

| strategy OMS | venue OMS  | 結果                                                |
| ------------ | ---------- | --------------------------------------------------- |
| `NETTING`    | `NETTING`  | 每個金融商品（instrument）與 strategy 一個部位（position）。 |
| `HEDGING`    | `HEDGING`  | 每個金融商品（instrument）與 strategy 多個部位（position）。 |
| `NETTING`    | `HEDGING`  | 跨 venue 部位（position）的一個虛擬部位（position）。       |
| `HEDGING`    | `NETTING`  | 對 venue 單一淨額部位（position）的多個虛擬部位（position）。 |

### OMS 配置

當 strategy 省略 `oms_type` 或使用 `UNSPECIFIED` 時，`ExecutionEngine` 遵循 venue 的 OMS 類型，不覆寫 venue 的 `position_id`。請以所要建模 venue 實際使用的 OMS 類型配置回測 venue。

venue 部位（position）模式可能需要 adapter 專屬配置，例如 [Binance Futures 鎖倉模式（hedge mode）](../../../docs/integrations/binance.md#futures-hedge-mode)。

### 自訂部位（position）ID 與 NETTING

自訂部位（position）ID 僅在 `HEDGING` OMS 下有效。`NETTING` 對每個金融商品（instrument）與 strategy 有一個部位（position），ID 為確定性的 `{instrument_id}-{strategy_id}` 形式。

`ExecutionEngine` 在提交時強制此規則。若有效 OMS 解析為 `NETTING`，而 `submit_order`（或 `submit_order_list`）以不符合 `{instrument_id}-{strategy_id}` 的 `position_id` 呼叫，該委託（order）會被拒絕（denied），並附帶說明不符的 `OrderDenied` 事件。

此規則仍允許常見的平倉慣用法：`Strategy.close_position(position)` 轉發 `position.id`，在 `NETTING` 下正是該確定性 ID，因此會被接受。若要以任意 ID 標記或分割部位（position），請將 strategy 配置為 `oms_type=HEDGING`。

對 `submit_order_list`，引擎還會在有提供 `position_id` 時，拒絕（denied）任何混合金融商品（instrument）的清單（無論 OMS 為何）。部位（position）屬於單一金融商品（instrument），因此該組合會以明確的 `OrderDenied` 原因被拒絕（denied）。更完整的混合金融商品（instrument）注意事項見[委託（order）清單（order list）](../../../docs/concepts/orders/advanced.md#order-lists)。

### 跨 NETTING 週期的部位（position）重放

在 `NETTING` 下，引擎跨平倉與重開（reopen）週期重用單一部位（position）ID，因此部位（position）的重放日誌可能累積套用過的每一筆成交（fill）。`ExecutionEngineConfig.carry_replay_events_on_reopen` 選項控制該日誌是否在重開（reopen）後保留：

| `carry_replay_events_on_reopen` | 行為                                                |
| ------------------------------- | --------------------------------------------------- |
| `False`（預設）                 | 僅保留當前週期狀態，限制每筆成交（fill）的成本。    |
| `True`                          | 保留較早的成交（fill）可被更正，但部位（position）狀態可能增長。 |

即時交易（live trading）將此選項固定為 `True`：`LiveExecEngineConfig` 永遠攜帶重放日誌，因此引用較早週期的 venue [`OrderFillVoided`](../../../docs/concepts/events/order_fill_voided.md) 仍可解析。模擬 venue 永不發出作廢（void），因此回測採用有界的預設值。對能更正先前週期成交（fill）的自訂或外部執行客戶端，請明確啟用；沒有攜帶的日誌，引擎找不到相符的部位（position）片段，會拒絕該修正。

已實現損益（PnL）快照跟隨修正。觸及較早週期的作廢（void）會跨越週期邊界重建部位（position），移動其封存快照所描述的邊界，因此引擎會將這些快照結算進更正後歷史自身的已關閉週期，且已實現損益（PnL）對每個週期只計一次。僅限於當前週期的作廢（void）不影響封存。見[部位（position）快照](../../../docs/concepts/positions.md#position-snapshotting)。

## 風控引擎（risk engine）

`RiskEngine` 是每個 Nautilus 系統（包括回測、sandbox 與 live 環境）的元件。它位於提交與修改路徑上，也接收來自 `OrderEmulator` 的委託（order）事件（如 `OrderReleased`）。取消與查詢命令直接路由到其他執行元件，不經過 `RiskEngine`。

除非在 `RiskEngineConfig` 中繞過，引擎會驗證：

- 金融商品（instrument）的價格與觸發價精度。
- 正值價格，除非金融商品（instrument）允許負價格（選擇權、期貨價差、選擇權價差與現貨
  商品）。
- 數量精度與基準數量的最小／最大邊界。
- GTD 委託（order）尚未到期。
- `reduce_only` 委託（order）不會增加所引用的部位（position）。
- 引擎層級的 `max_notional_per_order` 限制與金融商品（instrument）的 `max_notional` 限制。
- 非保證金帳戶的現金帳戶餘額影響。
- 提交與修改速率限制。
- 交易狀態限制（`ACTIVE`、`HALTED`、`REDUCING`）。

若提交時的風控檢查失敗，系統會產生帶標準化[原因碼](../../../docs/concepts/execution/index.md#order-denied-reasons)的 `OrderDenied` 事件。若修改時的風控檢查失敗，則產生 `OrderModifyRejected` 事件。

### 交易狀態

`TradingState` enum 有三個變體：

- `ACTIVE`：提交與修改命令正常運作。
- `HALTED`：新的提交與修改命令被拒絕（denied）。取消仍可通過。
- `REDUCING`：允許取消，且僅接受不增加曝險（exposure）的提交或修改命令。

配置細節見 [`RiskEngineConfig` API 參考](https://nautilustrader.io/docs/python-api-latest/config.html#nautilus_trader.risk.RiskEngineConfig)。

## 執行演算法（execution algorithm）

`ExecutionAlgorithm` 接收由 `exec_algorithm_id` 選定的主委託（primary order），並可將其拆分為較小的衍生委託（spawned order）。NautilusTrader 支援自訂演算法，並內建原生 Rust 的 TWAP 實作。

### TWAP（時間加權平均價格，Time-Weighted Average Price）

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

### 撰寫執行演算法（execution algorithm）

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
在執行委託（order）前，先驗證必要的 `exec_algorithm_params` 鍵並解析其字串值。當委託（order）無法執行時，以標準化[原因碼](../../../docs/concepts/execution/index.md#order-denied-reasons)呼叫 `deny_order(...)`，例如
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

### 衍生委託（spawned order）

每筆衍生委託（spawned order）將 `exec_spawn_id` 設為主委託（primary order）的 `client_order_id`。自身的 `client_order_id` 遵循此模式：

```text
{exec_spawn_id}-E{spawn_sequence}
```

例如，從 `O-20230404-001-000` 衍生的第一筆委託（order）ID 為 `O-20230404-001-000-E1`。

:::note
主委託（primary order）與衍生委託（spawned order）的用語，是為了區分執行切片與父子連動委託（contingency order）關係。
:::

### 執行演算法（execution algorithm）委託（order）的管理

`Cache` 提供兩個主要查詢：

- `orders_for_exec_algorithm(...)`：回傳某演算法的委託（order），可選 venue、金融商品（instrument）
  （instrument）、strategy、帳戶與方向篩選。
- `orders_for_exec_spawn(...)`：回傳主委託（primary order）`ClientOrderId` 對應的主委託（primary order）
  （primary order）與其衍生委託（spawned order）。

## Own order books

啟用 `manage_own_order_books` 時，`ExecutionEngine` 會為每個金融商品（instrument）維護其運作中委託（working orders）的 market-by-order（MBO／L3）視圖。strategy 可將這些委託（order）從公共 book 中扣除，以估計淨可用流動性。生命週期、查詢、篩選與稽核見 [own order book](../../../docs/concepts/order_book.md#own-order-book)。

### 安全的取消查詢

查詢 own order book 的取消候選時，請將 `PENDING_CANCEL` 從 `status` 篩選中排除。

:::warning
納入 `PENDING_CANCEL` 可能發出重複的取消請求，並反覆選到已在等待確認的委託（order）。
:::

## 超額成交（overfill）

超額成交（overfill）發生在委託（order）的累計成交（fill）數量超過其原始數量時。例如，總計 110 單位的成交（fill）使 100 單位的委託（order）超額 10 單位。

### 超額成交（overfill）如何發生

引擎在回報數量超過委託（order）數量時觀察到超額成交（overfill）。

> This can represent a genuine venue result, duplicate delivery under different trade IDs, or
> inconsistent venue reporting. Quantity alone does not identify the cause.

這可能代表真實的 venue 結果、以不同 trade ID 重複交付，或不一致的 venue 回報。僅憑數量無法判定原因。

live 成交（fill）可能經由兩個通道送達：

- 經由 WebSocket 到達的即時成交（fill）事件。
- 定期輪詢 venue 成交（fill）歷史與部位（position）狀態的對帳（reconciliation）。

穩定的 `trade_id` 讓引擎能跨兩個通道對同一筆成交（fill）去重。若邏輯上同一筆成交（fill）以不同 ID 送達，引擎會將其視為不同回報。配置細節見[持續對帳（reconciliation）](../../../docs/how_to/configure_live_trading.md#continuous-reconciliation)。

### 系統行為

`ExecutionEngine` 在套用每個成交（fill）事件前，以委託（order）當前 `filled_qty` 加上送入的 `last_qty` 與原始 `quantity` 比較，檢查潛在的超額成交（overfill）。

`allow_overfills` 配置選項（預設 `False`）控制超額成交（overfill）的處理方式：

| `allow_overfills` | 行為                                                       |
| ----------------- | ---------------------------------------------------------- |
| `False`           | 記錄並拒絕該成交（fill），保留委託（order）當前狀態。      |
| `True`            | 記錄警告、套用該成交（fill），並在 `overfill_qty` 追蹤超額部分。 |

允許超額成交（overfill）時，委託（order）的 `overfill_qty` 欄位追蹤超額數量。委託（order）轉換為 `FILLED` 狀態，`leaves_qty` 壓到零。

### 重複成交（fill）偵測

`Order` 模型強制每個 `trade_id` 只能套用一筆成交（fill）。當同一 ID 已存在於委託（order）上時，`Order.apply()` 回傳錯誤。

#### 核心引擎路徑

套用成交（fill）前，`ExecutionEngine` 會呼叫 `Order.is_duplicate_fill()`，比較：

- `trade_id`
- `order_side`
- `last_px`
- `last_qty`

完全相符者會被跳過並記錄警告。若 `trade_id` 相符但其他欄位不同，四欄位檢查不會將該成交（fill）歸類為完全重複；此時 `Order.apply()` 會拒絕重複使用的 ID，引擎記錄並丟棄該成交（fill）。

#### 對帳（reconciliation）路徑

對帳（reconciliation）路徑在產生 `OrderFilled` 事件前檢查 `trade_id`。當該 ID 已存在於委託（order）上時，無論價格或數量為何，都會丟棄該回報。

合成與推斷的對帳（reconciliation）成交（fill）使用確定性 ID。因此重啟後重放相同輸入會產生相同 `trade_id`，並被去重。

### 配置

在即時交易（live trading）中，於 `LiveExecEngineConfig` 啟用超額容忍：

```python
from nautilus_trader.config import LiveExecEngineConfig

config = LiveExecEngineConfig(
    allow_overfills=True,
)
```

:::warning
請依 venue 的執行合約選擇此設定。預設 `False` 保護本地狀態，但在 venue 合法超額成交（overfill）後可能留下差異。`True` 會套用超額數量，且不能取代重複成交（fill）偵測。請使用[執行對帳（reconciliation）](../../../docs/concepts/execution/reconciliation.md)偵測差異。
:::

## 成交（fill）修正（fill correction）

某些 venue 之後可以減少或作廢（void）一筆成交（fill）。Nautilus 將此記錄為 [`OrderFillVoided`](../../../docs/concepts/events/order_fill_voided.md) 事件，絕不以反方向的成交（fill）表示。該事件識別原始交易，並承載累計作廢（void）數量與手續費修正。

執行引擎（execution engine）在向 strategy 與執行演算法（execution algorithm）發布修正前，會重建受影響的委託（order）與部位（position），並刷新 Portfolio 的部位（position）與損益（PnL）快取。支援成交（fill）修正（fill correction）的 adapter 會在作廢（void）後請求權威的帳戶刷新。

> Without a local fill, a non-reopened correction makes the whole order terminal, even when
> `voided_qty` is less than the order quantity.

adapter 必須在重開（reopen）型修正、或讓委託（order）保持可執行的部分修正之前，先發布被引用的成交（fill）。沒有本地成交（fill）時，非重開（reopen）型修正會使整筆委託（order）進入終態，即使 `voided_qty` 小於委託（order）數量。之後的運作狀態回報不會重開（reopen） `VOIDED`。完整合約見 [`OrderFillVoided` 契約](../../../docs/concepts/events/order_fill_voided.md#contract)。

### 作廢（void）成交（voided fill）如何發生

作廢（void）是 venue 對其已回報交易的行動。各資產類別反覆出現的原因有：

- 錯誤執行審查：venue 作廢（void）一筆與執行當時市場明顯不一致的交易，或由交易所系統故障造成的
  交易。
- 結算失敗：已撮合的交易未能結算，因此該成交（fill）從未產生經濟效果。
- 事件失效：標的事件被取消或競爭者被撤回，因此已撮合部位（position）不帶曝險（exposure）。
- 交易後重述：venue 在清算期間重述交易的數量或手續費。

> The event does not restate the fill price, so a venue price adjustment is not expressible as a
> single correction.

該事件不會重述成交（fill）價格，因此 venue 的價格調整無法以單一修正表達。

打斷（break）依 venue 以不同方式到達客戶端。FIX venue 透過 [`ExecType <150>`](https://www.onixs.biz/fix-dictionary/5.0.sp2/tagnum_150.html) 值 `H`（trade cancel）與 `G`（trade correct）發出訊號。以帶外方式通知的 venue，則讓打斷（break）透過[執行對帳（reconciliation）](../../../docs/concepts/execution/reconciliation.md)浮現。

### venue 參考資料

各 venue 公布其採取行動的條件：

| Venue            | 機制                                                | 參考                                                                                                                                            |
| ---------------- | ---------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| Nasdaq           | 明顯錯誤交易（Rule 11890）。                         | [Clearly erroneous transactions policy](https://www.nasdaqtrader.com/Trader.aspx?id=ClearlyErroneous).                                           |
| NYSE             | 明顯錯誤執行（Rule 7.10）。                          | [Clearly erroneous execution review](https://www.nyse.com/trade/cee).                                                                            |
| Cboe US equities | 明顯錯誤執行（BZX Rule 11.17）。                     | [Clearly erroneous execution form](https://www.cboe.com/us/equities/trading/cee_form/).                                                          |
| CME Group        | 交易取消與價格調整（Rule 588）。                     | [CME rulebook chapter 5](https://www.cmegroup.com/rulebook/CME/I/5/5.pdf).                                                                       |
| Betfair          | 作廢（void）投注，以累計作廢（void）大小（`sv`）回報。               | [Void bets on the Stream API](https://support.developer.betfair.com/hc/en-us/articles/360000391492-How-are-void-bets-treated-by-the-Stream-API). |
| Polymarket       | 鏈上回滾或重組後的 `FAILED` 交易狀態。               | [User channel](https://docs.polymarket.com/developers/CLOB/websocket/user-channel).                                                              |

Nautilus adapter 在 venue 於 adapter 消費的串流上發布作廢（void）時，發出 `OrderFillVoided`：[Betfair](../../../docs/integrations/betfair.md#voided-fills) 來自委託（order）變更訊息的 `sv` 欄位，[Polymarket](../../../docs/integrations/polymarket.md#trades) 來自 user channel 的交易狀態。

## 對帳（reconciliation）回報

執行引擎（execution engine）消費來自 live adapter 的四種對帳（reconciliation）回報變體。當快取中缺少對應委託（order）時，各變體有不同的正常角色。有明確界限的歷史可改用[僅委託（order）成交（fill）投影](../../../docs/concepts/execution/reconciliation.md#order-only-fill-projection)。

| 變體                 | 用途                    | 缺少委託（order）時的行動                  |
| -------------------- | ----------------------- | ------------------------------------------- |
| `OrderStatusReport`  | 委託（order）狀態更新。 | 建立委託（order）並推斷任何回報的成交（fill）。 |
| `FillReport`         | 獨立成交（fill）。      | 建立市價委託（market order），再套用成交（fill）詮釋資料（metadata）。 |
| `OrderWithFills`     | 委託（order）狀態加成交（fill）。 | 建立委託（order）、套用成交（fill）並推斷殘餘量。 |
| `PositionStatusReport` | venue 部位（position）快照。 | 記錄回報；部位（position）仍由成交（fill）推導。 |

### 各變體的使用時機

adapter 選擇與 venue 事件相符的變體：

- 當成交（fill）細節經由另一條串流送達時，對委託（order）生命週期更新使用 `OrderStatusReport`。
- 對有成交（fill）但沒有使用者層級委託（order）的 venue 主動平倉，使用 `FillReport`。
  Hyperliquid 的強制平倉（liquidation）遵循此模式。
- 當單一 venue 事件同時包含委託（order）狀態與其成交（fill）時，使用 `OrderWithFills`。
  Binance Futures 對交易所產生的 ADL（自動減倉）、強制平倉（liquidation）與結算委託（order）
  使用此變體。

### 僅委託（order）成交（fill）投影

在啟動對帳（reconciliation）期間，有界限的歷史回報可以證明委託（order）的狀態與成交（fill）數量，但無法證明其成交（fill）屬於當前部位（position）生命週期。此時引擎只將 `OrderFilled` 事件投影到委託（order）上。委託（order）達到回報的精確狀態，而該成交（fill）不會建立或改變部位（position），也不更新投資組合（portfolio）經濟數字。

此投影僅適用於對帳（reconciliation）恢復。原始回報仍可用，且權威的部位（position）回報可另行對帳（reconciliation）當前 venue 部位（position）。所需證據見[界限歷史安全性](../../../docs/concepts/execution/reconciliation.md#bounded-history-safety)。

### 外部委託（external order）的建立

當回報引用快取中不存在的委託（order）時，引擎會建立*外部委託（external order）*。這涵蓋 venue 主動的 ADL、強制平倉（liquidation）或結算、由另一個行程下達的委託（order），以及本地尚未觀察到的委託（order）。引擎會將所有權（ownership）指派給：

- 透過 `register_external_order_claims` 認領該金融商品（instrument）的 strategy。
- 作為預設後備的 `EXTERNAL` strategy。

外部委託（external order）在回報含有 `client_order_id` 時使用之，否則從 `venue_order_id` 衍生一個。引擎將該委託（order）加入快取、註冊其 venue 委託（order）ID，並發出適用的 `OrderAccepted`、`OrderFilled`、`OrderCanceled` 或 `OrderExpired` 事件。部位（position）隨後經由正常事件管線更新。

## 譯註

- 「委託（order）拒絕（denied）原因」總表在上游由 `OrderDeniedReason` enum 產生（重新產生指令見原文行內 HTML 註解）；譯文內容錨定檔頭的對齊 commit，上游重新產生後需人工再同步此表。
- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析）。
- 本頁 Python 範例皆為 `nautilus_trader.<module>` 頂層 import，無 `nautilus_trader.model.*`／`nautilus_trader.common.*` 形式的 v1 殘留。
- denied 與 rejected 是兩個不同事件族：`OrderDenied` 是本地（引擎／演算法／客戶端）拒絕，`OrderRejected` 是 venue 端駁回；譯文以「拒絕（denied）」與「駁回（rejected）」區分，避免讀者混淆。

## 相關指南

- [Events](../../../docs/concepts/events/)：委託（order）與部位（position）事件型別與派發。
- [執行對帳（reconciliation）](../../../docs/concepts/execution/reconciliation.md)：live 狀態恢復與 runtime 一致性檢查。
- [Order book](../../../docs/concepts/order_book.md)：公共與 own order book 行為。
- [Orders](../../../docs/concepts/orders/)：委託（order）型別與管理。
- [Positions](../../../docs/concepts/positions.md)：從執行追蹤部位（position）。
- [Strategies](../../../docs/concepts/strategies.md)：從 strategy 提交委託（order）。
