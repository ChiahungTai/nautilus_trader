# 執行（Execution）

> 原文：[docs/concepts/execution/index.md](../../../../docs/concepts/execution/index.md) · 最後對齊 `55c0e82053` · EN blob: `d67d969fe7a7df53e993bdf695c0393dac832347`
> W0 結構遷移＋Pilot 對齊（2026-10-17）：已對齊 55c0e82053；待分流段見頁尾
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁深掘 NautilusTrader 的執行體系：從 `Strategy` 的提交方法出發，命令如何在 `OrderEmulator`、`ExecutionAlgorithm`、`RiskEngine`、`ExecutionEngine` 與 `ExecutionClient` 之間路由分流；風控引擎（risk engine）的驗證清單、帳戶選擇順序、全部位（whole-position）條件出場的佔位數量豁免與交易狀態（`ACTIVE`／`HALTED`／`REDUCING`）；`cancel_all_orders` 的 strategy 範圍與廣泛取消路由；命令結果的證據分類（確定本地失敗／確定結果／未知 live 結果——詳細版已移往執行政策（execution policy）頁）與 `OrderDenied` 原因碼總表；OMS（NETTING／HEDGING）對部位（position）ID 的影響；own order book、超額成交（overfill）與重複成交（fill）偵測、成交（fill）修正（fill correction）（`OrderFillVoided`）。實作核心在 `nautilus-execution` crate（委託（order）執行、emulation 與對帳（reconciliation）的基礎組件），風控在 `nautilus-risk`，兩者均屬 crates 分層的交易層（架構定位見 architecture 頁）。互補頁：[執行演算法（execution algorithm）](../../../../docs/concepts/execution/algorithms.md)（TWAP 與自訂演算法）、[執行政策（execution policy）](../../../../docs/concepts/execution/policies.md)（遞送、狀態、持久化與恢復邊界）、[執行對帳（reconciliation）](../../../../docs/concepts/execution/reconciliation.md)（live 狀態恢復、四種回報變體與外部委託（external order）建立）、orders/（委託（order）型別）、positions、events/ 與 strategies。

## 正文

NautilusTrader 協調跨多個 strategy 與 venue（交易場所）的委託（order）提交、風控檢查、venue 執行、對帳（reconciliation）與部位（position）更新。本頁說明支援執行的元件與訊息流。

依想回答的問題選用執行指南：

| 問題                                             | 指南                                                                                      |
| ------------------------------------------------ | ----------------------------------------------------------------------------------------- |
| 哪些元件處理委託（order）命令？                  | 本頁：[執行流程](#執行流程)。                                                              |
| 委託（order）有哪些狀態與轉換？                  | [Orders：委託（order）狀態流](../../../../docs/concepts/orders/index.md#order-state-flow)。 |
| 哪些政策約束 venue 邊界的執行？                   | [執行政策（execution policy）](../../../../docs/concepts/execution/policies.md)。           |
| 執行演算法（execution algorithm）如何拆分並管理委託（order）？ | [執行演算法（execution algorithm）](../../../../docs/concepts/execution/algorithms.md)。 |
| live 狀態如何恢復並保持一致？                    | [執行對帳（reconciliation）](../../../../docs/concepts/execution/reconciliation.md)。       |
| 如何配置 live 節點？                             | [live 節點配置](../../../../docs/how_to/configure_live_trading.md)。                       |
| live 節點如何排程並監控執行？                    | [即時交易（live trading）](../../../../docs/concepts/live.md)。                             |

主要的執行元件包括：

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
- 對 emulated 委託（order），`modify_order(...)` 路由至 `OrderEmulator`。對非 emulated 委託（order），
  若該委託（order）設有 `exec_algorithm_id` 且仍在本地系統內活動中，則路由至 `ExecutionAlgorithm`；
  否則路由至 `RiskEngine`。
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

## 委託（order）管理系統（order management system，OMS）

**委託（order）管理系統（order management system，OMS）**類型決定委託（order）如何映射到金融商品（instrument）的部位（position）。strategy 與 venue（無論模擬或 live）各自使用由 `OmsType` enum 定義的 OMS 類型。

`OmsType` enum 有三個變體：

- `UNSPECIFIED`：strategy 使用所屬執行客戶端的 OMS 類型。
- `NETTING`：部位（position）合併為每個金融商品（instrument）與 strategy 一個部位（position）。
- `HEDGING`：每個金融商品（instrument）與 strategy 可維持多個未平倉部位（position）。

當 strategy 與 venue 的 OMS 類型不一致時，`ExecutionEngine` 會在 `OrderFilled` 事件上指定或覆寫 `position_id`。**虛擬部位（position）**存在於 NautilusTrader，但不是獨立的 venue 部位（position）。

| strategy OMS | venue OMS  | 結果                                                |
| ------------ | ---------- | --------------------------------------------------- |
| `NETTING`    | `NETTING`  | 每個金融商品（instrument）與 strategy 一個部位（position）。 |
| `HEDGING`    | `HEDGING`  | 每個金融商品（instrument）與 strategy 多個部位（position）。 |
| `NETTING`    | `HEDGING`  | 跨 venue 部位（position）的一個虛擬部位（position）。       |
| `HEDGING`    | `NETTING`  | 對 venue 單一淨額部位（position）的多個虛擬部位（position）。 |

若一筆成交（fill）解析到不同金融商品（instrument）的快取部位（position），`ExecutionEngine` 會記錄錯誤並丟棄該成交（fill）。委託（order）保持非終態，因此之後的有效成交（fill）仍可套用。

繼承部位（position）存量的減倉，見[縮減外部部位（position）](../../../../docs/concepts/execution/reconciliation.md#reducing-external-positions)。

### OMS 配置

當 strategy 省略 `oms_type` 或使用 `UNSPECIFIED` 時，`ExecutionEngine` 使用所屬執行客戶端的 OMS 類型。明確的 `NETTING` 或 `HEDGING` strategy 覆寫優先。

引擎依操作識別所有權（ownership）：

- **提交驗證**：使用命令路由所選的客戶端。
- **成交（fill）處理**：使用快取委託（order）的客戶端來源。該來源不可得時，使用與成交（fill）帳戶相符、且處理其金融商品（instrument）venue 的唯一已註冊客戶端。此帳戶查找也涵蓋無快取委託（order）的價差腿成交（fill）。

對附帶委託（order）的成交（fill），既有的快取部位（position）保留其記錄的 OMS 類型。

若所有權（ownership）缺失或不明確，成交（fill）使用 `NETTING`，除非 strategy 提供明確覆寫。venue 與預設命令路由不選擇成交（fill）的 OMS 類型。請以所要建模 venue 實際使用的 OMS 類型配置回測 venue。

venue 部位（position）模式可能需要 adapter 專屬配置，例如 [Binance Futures 鎖倉模式（hedge mode）](../../../../docs/integrations/binance.md#futures-hedge-mode)。

### 自訂部位（position）ID 與 NETTING

自訂部位（position）ID 僅在 `HEDGING` OMS 下有效。`NETTING` 對每個金融商品（instrument）與 strategy 有一個部位（position），ID 為確定性的 `{instrument_id}-{strategy_id}` 形式。

`ExecutionEngine` 在提交時強制此規則。若有效 OMS 解析為 `NETTING`，`submit_order`（或 `submit_order_list`）中提供的 `position_id` 必須符合 `{instrument_id}-{strategy_id}`；不符時該委託（order）會被拒絕（denied），並附帶說明不符的 `OrderDenied` 事件。

此規則仍允許常見的平倉慣用法：`Strategy.close_position(position)` 轉發 `position.id`，在 `NETTING` 下正是該確定性 ID，因此會被接受。若要以任意 ID 標記或分割部位（position），請將 strategy 配置為 `oms_type=HEDGING`。

對 `submit_order_list`，引擎還會在有提供 `position_id` 時，拒絕（denied）任何混合金融商品（instrument）的清單（無論 OMS 為何）。部位（position）屬於單一金融商品（instrument），因此該組合會以明確的 `OrderDenied` 原因被拒絕（denied）。更完整的混合金融商品（instrument）注意事項見[委託（order）清單（order list）](../../../../docs/concepts/orders/advanced.md#order-lists)。

### 跨 NETTING 週期的部位（position）重放

在 `NETTING` 下，引擎跨平倉與重開（reopen）週期重用單一部位（position）ID，因此部位（position）的重放日誌可能累積套用過的每一筆成交（fill）。`ExecutionEngineConfig.carry_replay_events_on_reopen` 選項控制該日誌是否在重開（reopen）後保留：

| `carry_replay_events_on_reopen` | 行為                                                       |
| ------------------------------- | ---------------------------------------------------------- |
| `False`（預設）                 | 僅保留當前週期狀態，限制每筆成交（fill）的成本。           |
| `True`                          | 保留較早的成交（fill）可被更正，但部位（position）狀態可能增長。 |

- **即時交易（live trading）**：`LiveExecutionEngineConfig` 永遠攜帶重放日誌（`True`），因此引用較早
  週期的 venue [`OrderFillVoided`](../../../../docs/concepts/events/order_fill_voided.md) 仍可解析。
- **回測**：模擬 venue 永不發出作廢（void），因此回測採用有界的預設值。
- **自訂或外部執行客戶端**：若客戶端能更正先前週期的成交（fill），請明確啟用此選項。沒有攜帶的日誌，
  引擎找不到相符的部位（position）片段，會拒絕該修正。

已實現損益（PnL）快照跟隨修正。觸及較早週期的作廢（void）會跨越週期邊界重建部位（position），移動其封存快照所描述的邊界，因此引擎會將這些快照結算進更正後歷史自身的已關閉週期，且已實現損益（PnL）對每個週期只計一次。僅限於當前週期的作廢（void）不影響封存。見[部位（position）快照](../../../../docs/concepts/positions.md#position-snapshotting)。

## 風控引擎（risk engine）

`RiskEngine` 是每個 Nautilus 系統（包括回測、sandbox 與 live 環境）的元件。它位於提交與修改路徑上，也接收來自 `OrderEmulator` 的委託（order）事件（如 `OrderReleased`）。取消與查詢命令直接路由到其他執行元件，不經過 `RiskEngine`。

除非在 `RiskEngineConfig` 中繞過，引擎會驗證：

- 金融商品（instrument）的價格與觸發價精度。
- 正值價格，除非金融商品（instrument）允許負價格（期貨、選擇權、期貨價差、選擇權價差與現貨
  商品）。反向（inverse）期貨與期貨價差要求正值價格。
- 數量精度與基準數量的最小／最大邊界。
- GTD 委託（order）尚未到期。
- `reduce_only` 委託（order）不會增加所引用的部位（position）。
- 引擎層級的 `max_notional_per_order` 限制與金融商品（instrument）的 `min_notional` 與 `max_notional`
  欄位，依名目金額（notional）大小比較。
- 非保證金帳戶的現金帳戶餘額影響。
- 提交與修改速率限制。
- 交易狀態限制（`ACTIVE`、`HALTED`、`REDUCING`）。

若提交時的風控檢查失敗，系統會產生帶標準化原因碼的 `OrderDenied` 事件（原因碼總表見下方「委託（order）拒絕（denied）原因」節）。若修改時的風控檢查失敗，則產生 `OrderModifyRejected` 事件。

### 帳戶選擇（Account selection）

餘額、保證金與部位（position）檢查使用將執行該命令之執行客戶端的帳戶——此時早於 `OrderSubmitted` 為委託（order）指派帳戶。風控引擎（risk engine）依下列順序選擇帳戶：

1. 已帶帳戶的委託（order）（例如正被修改的委託（order））使用該帳戶。
1. 對外部客戶端（`external_clients`）的命令，僅在該 venue 下恰好發行一個帳戶時，使用該 venue 的帳戶。
1. 命令 `client_id` 指名已註冊執行客戶端者，使用該客戶端的帳戶。
1. 其他命令先使用為金融商品（instrument）venue 路由之客戶端的帳戶，其次使用預設客戶端的帳戶。
   這包括 `client_id` 既非已註冊、亦非外部客戶端的命令——執行引擎（execution engine）以相同方式路由它們。
1. 無 venue 路由且無預設客戶端的命令，僅在該 venue 下恰好發行一個帳戶時，使用該 venue 的帳戶。

委託（order）清單（order list）從命令的 `client_id` 與金融商品（instrument）選出單一帳戶。當沒有帳戶可解析、或所選客戶端的帳戶尚未進入快取時，風控引擎（risk engine）會以 `VALIDATION_FAILED` 拒絕（denied）該委託（order）或駁回（reject）該修改。它絕不回退到其他帳戶。部位（position）與未平倉委託（order）僅在屬於所選帳戶時，才計入部位（position）縮減類檢查。

### 全部位條件出場（Whole-position conditional exits）

有些執行客戶端支援條件出場（conditional exit）：觸發時由 venue 依未平倉部位（position）決定平倉數量。Nautilus 委託（order）仍會攜帶佔位數量（placeholder quantity）供本地驗證。`RiskEngineConfig` 與 `LiveRiskEngineConfig` 上的 `full_position_exit_venues` 設定，識別其執行客戶端強制此語義的 venue。預設為空。

委託（order）僅在以下條件全部成立時，才符合佔位豁免資格：

- 該委託（order）為個別提交，不在委託（order）清單（order list）中。
- 其 venue 列於 `full_position_exit_venues`。
- 使用受支援的期貨或永續金融商品（instrument）。
- 是帶觸發價且 `close_position=true` 的 `StopMarket` 或 `MarketIfTouched` 委託（order）。
- 帶正佔位數量，並設定 `reduce_only=true`。
- 命令、委託（order）與關聯的快取部位（position）使用相同金融商品（instrument）與部位（position）ID。
- 關聯部位（position）屬於[所選帳戶](#帳戶選擇account-selection)。
- 關聯部位（position）未平倉、委託（order）方向使之平倉，且佔位數量不超過部位（position）數量。

對符合資格的出場，風控引擎（risk engine）對各項檢查的處理如下：

| 風控檢查                                             | 處理                       |
| ---------------------------------------------------- | -------------------------- |
| 數量精度與正值性                                     | 強制執行。                 |
| 價格與觸發價精度與正值性                             | 強制執行。                 |
| GTD 到期、交易狀態限制與提交速率限制                 | 強制執行。                 |
| 部位（position）曝險（exposure）、保證金與餘額       | 視為減倉。                 |
| 金融商品（instrument）數量最小／最大                 | 對佔位數量略過。           |
| 金融商品（instrument）名目金額（notional）最小／最大 | 對佔位名目金額（notional）略過。 |
| 配置的 `max_notional_per_order`                      | 對佔位名目金額（notional）略過。 |
| 不符合資格的委託（order）                             | 所有一般風控檢查照常適用。 |

僅在下游執行客戶端強制全部位（whole-position）平倉時，才將 venue 列入允許清單。支援的配置見 [Binance Futures close-position 委託（order）](../../../../docs/integrations/binance.md#close-position)。

:::warning
模擬交易所不會解譯 `close_position`，也不會以未平倉部位（position）數量取代佔位數量。請勿將模擬回測 venue 列入 `full_position_exit_venues`。回測出場請改以明確數量與 `reduce_only` 建模。
:::

### 交易狀態

各狀態漸進趨嚴：

| 狀態        | 數值 | 允許的命令                                 |
| ----------- | ---: | ------------------------------------------ |
| `ACTIVE`   |    1 | 提交、修改、取消與查詢命令正常運作。       |
| `REDUCING` |    2 | 符合資格的個別 reduce-only 提交、取消與查詢。 |
| `HALTED`   |    3 | 僅取消與查詢；不允許新的提交與修改。       |

在 `REDUCING` 下，個別 `SubmitOrder` 僅在以下條件全部成立時符合資格：

- 該委託（order）設定 `reduce_only=true`。
- 命令與委託（order）指名相同金融商品（instrument）。
- 提供的部位（position）ID 符合該委託（order）在[所選帳戶](#帳戶選擇account-selection)上的快取未平倉部位（position）。
- 委託（order）方向與該部位（position）相反。
- 提交數量不超過快取的部位（position）數量。

委託（order）清單（order list）與修改都會被拒絕（denied）。

風控引擎（risk engine）在將命令轉發執行前套用這些規則。

:::warning[繞過交易狀態檢查]
啟用 `RiskEngineConfig.bypass` 時，不強制交易狀態。執行客戶端仍遵循 [reduce-only 送出否則駁回（send-or-reject）合約](../../../../docs/concepts/adapters.md#reduce-only-execution-contract)。
:::

配置細節見 [`RiskEngineConfig` API 參考](https://nautilustrader.io/docs/python-api-latest/config.html#nautilus_trader.risk.RiskEngineConfig)。

## 執行演算法（execution algorithm）

`ExecutionAlgorithm` 接收由 `exec_algorithm_id` 選定的主委託（primary order），並可將其拆分為較小的衍生委託（spawned order）。NautilusTrader 支援自訂演算法，並內建原生 Rust 的 TWAP 實作。

TWAP 配置、自訂演算法、衍生委託（spawned order）行為與快取查詢，見[執行演算法（execution algorithm）](../../../../docs/concepts/execution/algorithms.md)。

## 全數取消路由（Cancel-all routing）

`Strategy.cancel_all_orders(...)` 支援 strategy 範圍與廣泛兩種取消：

| `strategy_only` | Strategy 輸出                            | 範圍                                                | 下游路由                        |
| --------------- | ---------------------------------------- | --------------------------------------------------- | ------------------------------- |
| `True`          | 每筆相符委託（order）一個 `CancelOrder`。 | 與呼叫 strategy 相關聯的相符委託（order）。           | 每筆委託（order）走其正常取消路由。 |
| `False`         | 單一根 `CancelAllOrders`，即使本地無相符。 | 為單一已解析執行客戶端與帳戶的相符委託（order）。     | 執行引擎（execution engine）建立所需的子命令。 |

廣泛模式在 strategy 檢查其快取之前即委派。因此即使 NautilusTrader 沒有相符的本地委託（order），命令仍會送達已解析的執行客戶端。這讓 venue 的批次取消端點得以移除存在於 venue、但本地快取缺少的委託（order）；當 adapter 提供此類端點時，單一命令也可以減少取消請求的數量。

對本地執行客戶端，`ExecutionEngine` 依下列順序將根命令解析到恰好一個客戶端：

1. 明確的 `client_id`，當它識別已註冊的本地客戶端。
1. 為金融商品（instrument）venue 路由的客戶端。
1. 預設執行客戶端。

引擎接著為所選客戶端與其帳戶建立全新的子命令：

- 一個給執行客戶端的 `CancelAllOrders`，涵蓋相符的 venue 委託（order）。
- 一個給 `OrderEmulator` 的 `CancelAllOrders`，涵蓋相符的 emulated 委託（order）。
- 每筆符合資格、本地活動中的執行演算法（execution algorithm）委託（order）各一個 `CancelOrder`。

```mermaid
flowchart LR
    invoke[Strategy.cancel_all_orders]
    scope{strategy_only?}
    exact[Exact CancelOrder per matching strategy order]
    root[One root CancelAllOrders]
    external{External client?}
    pass[Pass through unchanged]
    resolve[Resolve one explicit, venue, or default client and account]
    venue[One venue CancelAllOrders]
    emulator[One emulator CancelAllOrders]
    algo[Exact CancelOrder per eligible algorithm order]

    invoke --> scope
    scope -->|True| exact
    scope -->|False| root
    root --> external
    external -->|Yes| pass
    external -->|No| resolve
    resolve --> venue
    resolve --> emulator
    resolve --> algo
```

廣泛模式在展開（fan-out）前選定單一客戶端，絕不對所有執行客戶端廣播。要跨多個客戶端取消，請對每個客戶端各呼叫一次 `cancel_all_orders(...)`。

每個子命令有新的命令 ID、複製根命令參數、與根操作關聯，並將根命令記錄為其原因。金融商品（instrument）與可選的方向篩選適用於每條本地路由。所選的執行帳戶也約束撮合引擎（matching engine）的取消，包括處於 `SUBMITTED` 與其他可取消在途（in-flight）狀態的委託（order）。

客戶端所有權（ownership）適用於本地 emulated 與執行演算法（execution algorithm）委託（order）：

- 已指派給其他客戶端的委託（order）保持不動。
- 根命令省略 `client_id` 時，相符的未指派委託（order）會在本地取消前，由引擎選定的客戶端認領。
- 根命令提供 `client_id` 時，未指派委託（order）保持不動，因為引擎無法推斷它們屬於該明確客戶端。
- emulated 委託（order）依其成交（fill）的金融商品（instrument）相符，即使其觸發來自另一個金融商品（instrument）。

明確配置的外部執行客戶端會收到原樣的根命令；該界線之後所需的任何展開，由外部客戶端自行負責。

## 命令結果

執行命令區分確定的本地失敗、確定的 venue 結果與未知的 live 結果。未知結果保持在途（in flight），等待串流更新、輪詢、查詢或對帳（reconciliation）判定；重試耗盡之後，可套用合成的終態對帳（reconciliation）事件。

證據分類、遞送與重試限制、持久化邊界與終態對帳（reconciliation）來源，見[執行政策（execution policy）](../../../../docs/concepts/execution/policies.md#command-outcomes)；持續對帳（reconciliation）程序見[runtime 檢查](../../../../docs/concepts/execution/reconciliation.md#runtime-checks)。

> 譯註：本節在 rc7 前的詳細版（證據分類表、失敗事件表與在途狀態說明）移至頁尾「待分流」小節——上游已將該內容擴充移往 policies 頁。

## 委託（order）拒絕（denied）原因

本地拒絕（denial）（`OrderDenied`）帶有標準化的 `CATEGORY_CONDITION` 原因碼，並可附帶診斷後綴。只有開頭的代碼是權威格式。訊息使用下列形式：

- `CODE`：拒絕（denial）不需要診斷後綴時。
- `CODE: value`：單一型別化數值或自由文字診斷。
- `CODE: key=value, key=value`：多個型別化數值需要消歧時。
- `CODE: value; free text`：單一型別化數值之後接自由文字診斷。

下表涵蓋執行演算法（execution algorithm）與執行客戶端，以及風控引擎（risk engine）與執行引擎（execution engine）發出的本地拒絕（denial）。這些代碼是本地拒絕（denied）委託（order）的真相來源。

`OrderRejected` 的原因依來源而定：

- **venue 確認的駁回（rejection）**：承載 venue 提供的含義。adapter 在發出前會移除協定包裝並約束
  不受信任的 venue 文字，而不是以標準化的本地拒絕（denial）代碼取代。
- **合成的對帳（reconciliation）駁回（rejection）**：使用[終態對帳（reconciliation）來源](../../../../docs/concepts/execution/policies.md#terminal-reconciliation-provenance)所記載的原因。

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
| `TRADING_HALTED`                                 | 交易已暫停；新提交與修改被拒絕（denied）。                  |
| `TRADING_STATE_REDUCING`                         | 交易處於縮減狀態；僅允許符合資格的 reduce-only 提交。       |
| `RATE_LIMIT_EXCEEDED`                            | 超過委託（order）提交速率限制。                             |
| `STREAM_RECONCILING`                             | 執行串流無法使用或正在恢復；恢復後請重試。                  |
| `NO_EXECUTION_CLIENT`                            | 找不到路由命令對應的執行客戶端。                             |
| `CLIENT_VENUE_MISMATCH`                          | 執行客戶端不處理該委託（order）的 venue。                   |
| `SUBMIT_FAILED`                                  | 向執行客戶端提交委託（order）失敗。                         |
| `INVALID_CLIENT_ORDER_ID`                        | 客戶端委託（order） ID（client order ID）對該 venue 無效。           |
| `INVALID_POSITION_ID`                            | 提供的部位（position）ID 對委託（order）提交無效。          |
| `UNSUPPORTED_ORDER_LIST`                         | venue 不支援請求的委託（order）清單（order list）。                  |
| `UNSUPPORTED_ORDER_TYPE`                         | 委託（order）類型不受支援。                                 |
| `UNSUPPORTED_REDUCE_ONLY`                        | 執行客戶端或 venue 不支援請求的 reduce-only 指示。          |
| `UNSUPPORTED_TIME_IN_FORCE`                      | 委託（order）的有效時間（time-in-force）不受支援。          |
| `UNSUPPORTED_TP_SL`                              | venue 不支援請求的停利／停損（take-profit／stop-loss）參數。 |
| `VALIDATION_FAILED`                              | 委託（order）在提交前未通過驗證。                           |

<!-- END GENERATED: order-denied-reasons -->

## Own order books

啟用 `manage_own_order_books` 時，`ExecutionEngine` 會為每個金融商品（instrument）維護其運作中委託（working orders）的 market-by-order（MBO／L3）視圖。strategy 可將這些委託（order）從公共 book 中扣除，以估計淨可用流動性。生命週期、查詢、篩選與稽核見 [own order book](../../../../docs/concepts/order_book.md#own-order-book)。

### 安全的取消查詢

查詢 own order book 的取消候選時，請將 `PENDING_CANCEL` 從 `status` 篩選中排除。

:::warning
納入 `PENDING_CANCEL` 可能發出重複的取消請求，並反覆選到已在等待確認的委託（order）。
:::

## 超額成交（overfill）

**超額成交（overfill）**發生在委託（order）的累計成交（fill）數量超過其原始數量時。例如，總計 110 單位的成交（fill）使 100 單位的委託（order）超額 10 單位。

### 超額成交（overfill）如何發生

引擎在回報數量超過委託（order）數量時觀察到超額成交（overfill）。這可能代表真實的 venue 結果、以不同 trade ID 重複交付，或不一致的 venue 回報。僅憑數量無法判定原因。

live 成交（fill）可能經由兩個通道送達：

- 經由 WebSocket 到達的即時成交（fill）事件。
- 定期輪詢 venue 成交（fill）歷史與部位（position）狀態的對帳（reconciliation）。

穩定的 `trade_id` 讓引擎能跨兩個通道對同一筆成交（fill）去重。若邏輯上同一筆成交（fill）以不同 ID 送達，引擎會將其視為不同回報。配置細節見[持續對帳（reconciliation）](../../../../docs/how_to/configure_live_trading.md#continuous-reconciliation)。

### 系統行為

`ExecutionEngine` 在套用每個成交（fill）事件前，以委託（order）當前 `filled_qty` 加上送入的 `last_qty` 與原始 `quantity` 比較，檢查潛在的超額成交（overfill）。

`allow_overfills` 配置選項（預設 `False`）控制超額成交（overfill）的處理方式：

| `allow_overfills` | 行為                                                                |
| ----------------- | ------------------------------------------------------------------- |
| `False`           | 記錄並拒絕該成交（fill）。獨立的對帳（reconciliation）成交（fill）可能先提高數量。 |
| `True`            | 記錄警告、套用該成交（fill），並在 `overfill_qty` 追蹤超額部分。    |

當 `allow_overfills` 為 `False` 且執行客戶端允許該超額時，引擎會將委託（order）數量提高到已成交數量加上該筆成交（fill），再套用該成交（fill）。已全部成交（fill）的委託（order）不會被提高。adapter 成交（fill）事件、隨委託（order）回報綁送的成交（fill），以及 live manager 投影的成交（fill），不使用此提高。

允許超額成交（overfill）時，委託（order）的 `overfill_qty` 欄位追蹤超額數量。委託（order）轉換為 `FILLED` 狀態，`leaves_qty` 壓到零。

### 重複成交（fill）偵測

`Order` 模型強制每個 `trade_id` 僅能有一筆承載數量的成交（fill）。以該交易最近記錄的價格重複送達的成交（fill），會被視為重複而拒絕；以新價格重複送達的成交（fill），則重述該交易貢獻給 `avg_px` 的價格，不變動數量、狀態或原始儲存的成交（fill）。

#### 核心引擎路徑

套用成交（fill）前，`ExecutionEngine` 會呼叫 `Order.is_duplicate_fill()`，就該 `trade_id` 比較最近一筆成交（fill）的：

- `trade_id`
- `order_side`
- `last_px`
- `last_qty`

完全相符者會被跳過並記錄警告。若 `trade_id` 相符但價格不同，該成交（fill）屬價格重述（price restatement）：委託（order）重述其平均價格，引擎重述未平倉部位（position）的平均價格，不套用數量。若其他欄位不同，`Order.apply()` 會拒絕重複使用的 ID，引擎記錄並丟棄該成交（fill）。

#### 對帳（reconciliation）路徑

對帳（reconciliation）路徑在產生 `OrderFilled` 事件前檢查 `trade_id`。當該 ID 已存在於委託（order）上時，無論價格或數量為何，都會丟棄該回報。

合成與推斷的對帳（reconciliation）成交（fill）使用確定性 ID。因此重啟後重放相同輸入會產生相同 `trade_id`，並被去重。

### 成交（fill）拒絕通知（Declined fill notification）

當 `ExecutionEngine` 拒絕（reject）一筆 `OrderFilled` 或 `OrderFillVoided` 而非套用時，會在 `events.order_fill_declined.{instrument_id}` 主題上發布該未變更的事件。例如重複、超額，或找不到對應委託（order）的事件都會被拒絕。需要追蹤自身成交（fill）與修正是否被套用的 adapter，可訂閱此主題。

各拒絕點會記錄原因，發布的事件不承載原因。對帳（reconciliation）投影不在此主題發布——投影只更新委託（order）。

### 配置

在即時交易（live trading）中，於 `LiveExecutionEngineConfig` 啟用超額容忍：

```python
from nautilus_trader.config import LiveExecutionEngineConfig

config = LiveExecutionEngineConfig(
    allow_overfills=True,
)
```

:::warning
請依 venue 的執行合約選擇此設定。預設 `False` 保護本地狀態，但在 venue 合法超額成交（overfill）後可能留下差異。`True` 會套用超額數量，且不能取代重複成交（fill）偵測。請使用[執行對帳（reconciliation）](../../../../docs/concepts/execution/reconciliation.md)偵測差異。
:::

## 成交（fill）修正（fill correction）

某些 venue 之後可以減少或作廢（void）一筆成交（fill）。Nautilus 將此記錄為 [`OrderFillVoided`](../../../../docs/concepts/events/order_fill_voided.md) 事件，絕不以反方向的成交（fill）表示。該事件識別原始交易，並承載累計作廢（void）數量與手續費修正。

執行引擎（execution engine）在向 strategy 與執行演算法（execution algorithm）發布修正前，會重建受影響的委託（order）與部位（position），並刷新 Portfolio 的部位（position）與損益（PnL）快取。支援成交（fill）修正（fill correction）的 adapter 會在作廢（void）後請求權威的帳戶刷新。

adapter 必須在重開（reopen）型修正、或讓委託（order）保持可執行的部分修正之前，先發布被引用的成交（fill）。沒有本地成交（fill）時，非重開（reopen）型修正會使整筆委託（order）進入終態，即使 `voided_qty` 小於委託（order）數量。之後的運作狀態回報不會重開（reopen） `VOIDED`。完整合約見 [`OrderFillVoided` 契約](../../../../docs/concepts/events/order_fill_voided.md#contract)。

### 作廢（void）成交（voided fill）如何發生

作廢（void）是 venue 對其已回報交易的行動。各資產類別反覆出現的原因有：

- **錯誤執行審查**：venue 作廢（void）一筆與執行當時市場明顯不一致的交易，也作廢（void）由交易所系統
  故障造成的交易。
- **結算失敗**：已撮合的交易未能結算，因此該成交（fill）從未產生經濟效果。
- **事件失效**：標的事件被取消或競爭者被撤回，因此已撮合部位（position）不帶曝險（exposure）。
- **交易後重述**：venue 在清算期間重述交易的數量或手續費。

venue 的價格調整使用同一 `trade_id`、新價格的新 `OrderFilled`：這會重述該交易的會計，而不變動其撮合數量。`OrderFillVoided` 事件本身更正的是數量，而非價格。

打斷（break）依 venue 以不同方式到達客戶端。FIX venue 透過 [`ExecType <150>`](https://www.onixs.biz/fix-dictionary/5.0.sp2/tagnum_150.html) 值 `H`（trade cancel）與 `G`（trade correct）發出訊號。以帶外方式通知的 venue，則讓打斷（break）透過[執行對帳（reconciliation）](../../../../docs/concepts/execution/reconciliation.md)浮現。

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

Nautilus adapter 在 venue 於 adapter 消費的串流上發布作廢（void）時，發出 `OrderFillVoided`。支援的 adapter 與來源為：

- [Betfair](../../../../docs/integrations/betfair.md#voided-fills)：委託（order）變更訊息的 `sv` 欄位。
- [Polymarket](../../../../docs/integrations/polymarket.md#trades)：user channel 的交易狀態。

## 譯註

- 「委託（order）拒絕（denied）原因」總表在上游由 `OrderDeniedReason` enum 產生（重新產生指令見原文行內 HTML 註解）；譯文內容錨定檔頭的對齊 commit，上游重新產生後需人工再同步此表。
- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析）。
- 本頁 Python 範例皆為 `nautilus_trader.<module>` 頂層 import，無 `nautilus_trader.model.*`／`nautilus_trader.common.*` 形式的 v1 殘留。
- denied 與 rejected 是兩個不同事件族：`OrderDenied` 是本地（引擎／演算法／客戶端）拒絕，`OrderRejected` 是 venue 端駁回；譯文以「拒絕（denied）」與「駁回（rejected）」區分，避免讀者混淆。
- 本頁由 W0 結構遷移自查 concepts/execution.md 拆分，並於 Pilot 波次（2026-10-17）逐節對齊 `55c0e82053`；A/B/C 分類與處置紀錄見 `ai-analysis/reports/docs-zh-reconciliation/receipts/execution-index.md`。
- 頁尾「待分流」小節收錄 rc7 前版本「命令結果」的完整譯文：上游已將該內容擴充移往 `docs/concepts/execution/policies.md`（#command-outcomes），policies 譯文完成後該段搬移併入該頁，屆時刪除該小節。
- 本頁對 concepts 原文頁的內部連結，依 corpus 慣例一律連 EN 原文。

## 相關指南

- [Events](../../../../docs/concepts/events/)：委託（order）與部位（position）事件型別與派發。
- [執行演算法（execution algorithm）](../../../../docs/concepts/execution/algorithms.md)：TWAP、自訂演算法與衍生委託（spawned order）。
- [執行政策（execution policy）](../../../../docs/concepts/execution/policies.md)：遞送、狀態、持久化與恢復邊界。
- [執行對帳（reconciliation）](../../../../docs/concepts/execution/reconciliation.md)：live 狀態恢復與 runtime 一致性檢查。
- [Order book](../../../../docs/concepts/order_book.md)：公共與 own order book 行為。
- [Orders](../../../../docs/concepts/orders/)：委託（order）型別與管理。
- [Positions](../../../../docs/concepts/positions.md)：從執行追蹤部位（position）。
- [Strategies](../../../../docs/concepts/strategies.md)：從 strategy 提交委託（order）。

## 待分流（policies/reconciliation 譯文完成後搬移）

> 譯註：以下為本頁 rc7 前版本「命令結果」節的完整譯文，內容原樣保留。上游 `55c0e82053` 已將該節濃縮為指向 policies 的 stub，詳細版（證據分類、失敗事件、未知結果與在途狀態）擴充移往 `docs/concepts/execution/policies.md` #command-outcomes；policies 譯文完成後，本段搬移併入該頁，屆時刪除本小節。

#### 命令結果（rc7 前版本）

執行命令依可取得的證據決定結果：

| 證據             | 含義                                         | 結果                                                                 |
| ---------------- | -------------------------------------------- | -------------------------------------------------------------------- |
| 確定的本地失敗   | 驗證證明命令未被送出。                       | 當失敗可歸因於該命令時，對提交予以拒絕（deny），或對修改／取消予以駁回（reject）。 |
| 確定的結果       | 撮合引擎（matching engine）或 venue 明確確認結果。 | 套用對應的 accepted、updated、canceled 或 rejected 事件。             |
| 未知的 live 結果 | 命令可能已送達 venue，但結果未知。           | 讓命令保持在途（inflight），不虛構駁回（rejection）。                |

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

live 對帳（reconciliation）如何監控並解決這些狀態，見[runtime 檢查](../../../../docs/concepts/execution/reconciliation.md#runtime-checks)。
