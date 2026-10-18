# 模擬模組（Simulation Modules）

> 原文：[docs/concepts/backtesting/simulation-modules.md](../../../../docs/concepts/backtesting/simulation-modules.md) · 最後對齊 `55c0e82053` · EN blob: `5b1cb15a59bb1aa63554d5bdf8d38de12e738181`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

模擬模組（simulation module）是回測交易所上可插拔的週期性金額調整機制（FX 展期（rollover）利息與 CFD swap 費率都由它入帳）：模組以 enum（`SimulationModuleAny`）與共用 handle（`SimulationModuleHandle`）兩種形式表示，配置邊界決定儲存形式；handle 複製即共用狀態，需要隔離狀態的 venue 或執行必須使用不同實例。生命週期每個時間戳一次：`pre_process` → 命令結算後對唯讀交易所快照的 `process`（第一個失敗即停、該時間戳起零調整）→ 批次以 `Money` 調整入帳 → 對每個完成結果恰好一次（exactly-once）的 `acknowledge`（空批次亦然）；生命週期失敗會使交易所停在錯誤狀態，診斷失敗則否。內建模組為 FX 展期（rollover）與 CFD swap；永續合約的資金費用（funding）不在此機制內。與 [fill-models](../../../../docs/concepts/backtesting/fill-models.md)（成交（fill）模型（fill model）假設）、[bar-execution](../../../../docs/concepts/backtesting/bar-execution.md)（bar 內路徑與命令釋出（release）時序）互補。

## 正文

模擬模組採用 enum 與共用 handle 兩種形式，設計說明見
[行為模型（Behavioral models）設計](../../../../docs/concepts/behavioral_models.md)。配置邊界決定
儲存的形式：

| 邊界                                           | 儲存形式                 | 接受的實作                            |
| ---------------------------------------------- | ------------------------ | ------------------------------------- |
| 宣告式 `BacktestVenueConfig`                   | `SimulationModuleAny`    | 內建與語言橋接。                      |
| `SimulatedVenueConfig` 與 `SimulatedExchange`  | `SimulationModuleHandle` | 任何連結的 Rust trait 實作。          |

:::warning[共用模組狀態]
`SimulationModuleHandle` 持有一個 `Rc<dyn SimulationModule>`，因此複製 handle 會共用該模組及其
狀態。複製內建的 enum 值會複製其狀態，而複製 Python 橋接器會保留同一個 Python 物件。因此，
需要隔離狀態的 venue 或執行要使用不同的模組實例，包括**不同的 Python 物件**。
:::

## 生命週期

交易所讓每個模組走過以下生命週期：

1. `pre_process` 在交易所處理每個支援的市場資料項之前執行。
1. 該時間戳的命令結算之後，`process` 依序對每個模組執行，且各模組對同一份唯讀的交易所快照
   運作。處理在第一個失敗處停止，且交易所自該時間戳起不套用任何調整。
1. 對每個完成的結果依序，交易所會將其批次套用為有序的 `Money` 調整。接著以對應的結果呼叫該
   模組的 `acknowledge` 恰好一次（exactly-once），空批次亦然。

## 失敗處理

- **生命週期失敗**：來自 `pre_process`、`process`、`acknowledge` 或 `reset` 的失敗，會使交易所
  停留在錯誤狀態，直到每個模組都成功重置為止。這能防止一次失敗的確認（acknowledgement）
  重放帳戶可能已經包含的調整。
- **診斷失敗**：這類失敗會連同模組索引與 hook 名稱回傳給引擎，且不改變交易所的錯誤狀態。

## Python 模組

Python `SimulationModule` 子類別的 `process` hook 會收到一份具有所有權（ownership）的
`SimulationModuleContext` 快照，其中包含：

- venue。
- 可選的基準貨幣（base currency）。
- 金融商品（instrument）。
- order book。
- 未平倉的部位（position）。

橋接器不會暴露可變的快取或撮合引擎（matching engine）狀態。Python 例外在經過交易所與
`BacktestEngine.run` 傳播的過程中，會保留 hook 名稱。

## 連結的原生型別

連結的原生 PyO3 型別可以為其 Python 類別註冊抽取器（extractor）。抽取器（extractor）會為
命令式的 `BacktestEngine.add_venue` 配置解析出一個物件。Python 配置以下列方式解析模組：

| 配置路徑                  | 接受的物件                              | 儲存形式                 | 原生抽取器（extractor）行為 |
| ------------------------- | --------------------------------------- | ------------------------ | ----------------------- |
| `BacktestEngine.add_venue` | 內建、連結的原生型別與 Python 子類別   | `SimulationModuleHandle` | 匹配確切型別。          |
| `BacktestVenueConfig`     | 內建與 Python 子類別                    | `SimulationModuleAny`    | 不查詢登錄表（registry）。 |

同名的不相關類別不會選中已註冊的抽取器（extractor）。抽取器（extractor）註冊並不會為跨
`cdylib` 邊界的 trait 物件建立 runtime ABI。

## 內建模組

內建的 FX 展期（rollover）與 CFD swap 模組，使用完成批次的確認（acknowledgement）流程。

CFD swap 費率是按金融商品（instrument）設定、以結算名目金額（notional）計的帶符號每日
`Decimal` 分數，多頭與空頭的值各自獨立。UTC 展期時間與三倍展期（triple-roll）的星期幾可配置。
對單一貨幣帳戶，模組會以快取的中間匯率，將調整轉換為帳戶的基準貨幣（base currency）。

當下列任一輸入缺失時，CFD swap 模組會推遲整個批次：

- 撮合引擎（matching engine）。
- 結算價格。
- 匯率。

在重試轉趨安靜之前，模組會對每個記帳日期、金融商品（instrument）與失敗種類各記錄一筆警告。

永續合約的資金費用（funding）仍是 `SimulatedExchange` 的一部分，並不是模擬模組。

## 譯註

- 形式分界＝配置邊界：宣告式 `BacktestVenueConfig` 存 `SimulationModuleAny`（enum 分派）；`SimulatedVenueConfig`／`SimulatedExchange` 與命令式 `add_venue` 存 `SimulationModuleHandle`（`Rc` 共用）。選錯邊界的直接後果是模組狀態被意外共用（見上方 warning）。
- handle 共用語義三態：複製 handle＝共用模組與狀態；複製內建 enum 值＝複製狀態；複製 Python 橋接器＝仍是同一個 Python 物件——多 venue 或多次執行共用模組時最易踩坑，需要隔離就用不同實例（含不同 Python 物件）。
- 生命週期與 [execution-flow](../../../../docs/concepts/backtesting/execution-flow.md) 頁是同一機制的兩面：`process` 在命令迴圈完成後對唯讀快照執行、第一個失敗即停且該時間戳起零調整；`acknowledge` 對每個完成結果恰好一次（exactly-once）、空批次也呼叫——模組不會在關閉時重新執行，重新喚起會重複施加調整。
- CFD swap 三項輸入（撮合引擎（matching engine）／結算價格／匯率）任一缺失即推遲整批，不做部分記帳；單一貨幣帳戶以快取中間匯率將調整換算至帳戶基準貨幣（base currency）。
- 永續合約資金費用（funding）不經模擬模組——仍內建於 `SimulatedExchange`；與 fill-models 頁（成交（fill）模型（fill model）假設）、bar-execution 頁（命令釋出（release）時序）合讀，可見回測模擬的三個配置層。
