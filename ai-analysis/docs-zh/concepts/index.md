# 概念（Concepts）

> 原文：[docs/concepts/index.md](../../../docs/concepts/index.md) · 最後對齊 `a369dfd5b2`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 concepts 全區的導覽索引：每個 `##` 節對應一份指南（單頁或一群子頁），一段話摘要該頁涵蓋的內容，節的順序即站上側邊欄順序。原文正文沒有任何連結（站上由側邊欄自動連結各頁），譯文保持同構；中文版導航請用 ai-analysis README 的進度表。頁尾的 note 是全區通用原則：指南與 API 參考有出入時，以 API 參考為準。

## 正文

這些指南說明 NautilusTrader 的核心元件、架構與設計。

> These guides explain the core components, architecture, and design of NautilusTrader.

## 總覽（Overview）

平台的主要功能與預期使用情境。

## 架構（Architecture）

支撐平台的各項原則、結構與設計。

## Actor（Actors）

`DataActor` 是與交易系統互動的基礎元件。涵蓋能力與實作細節。

## 策略（Strategies）

如何使用 `Strategy` 元件實作交易策略。

## 金融商品（Instruments）

可交易資產與合約的金融商品（instrument）定義。

## 合成商品（Synthetics）

把數值運算式套用在成分金融商品（instrument）價格上求值，藉此算出價格的使用者自訂金融商品（instrument）。

## 連續期貨（Continuous Futures）

透過明確的轉倉表（roll table），把連續的期貨合約拼接成一條經調整的 bar 序列；涵蓋四種調整模式、請求與訂閱流程，以及 bar 內轉倉邊界政策。

## 值型別（Value Types）

平台全程使用的不可變數值型別（`Price`、`Quantity`、`Money`），包括其算術行為、精度處理與各型別專屬約束。

## 資料（Data）

交易領域的內建資料型別，以及如何使用自訂資料。

## 事件（Events）

驅動系統的事件型別：委託（order）事件、部位（position）事件、帳戶事件與時間事件。涵蓋處理器（handler）派發、從委託（order）成交（fill）到部位（position）事件的因果鏈，以及從委託（order）追蹤到部位（position）。

## 事件溯源（Event Sourcing）

記錄影響狀態訊息的持久（durable）事件儲存（event store）日誌，包括擷取邊界、關聯標頭、重放模式、恢復錨點與驗證器行為。

## 選擇權（Options）

選擇權金融商品（instrument）型別、venue（交易場所）提供的 greeks 串流、帶履約價（strike）範圍過濾的選擇權鏈訂閱，以及快照聚合。

## Greeks

從兩條路徑取得選擇權 greeks（delta、gamma、vega、theta）：透過 Rust/PyO3 的 `OptionGreeks` 型別取得 venue 提供的即時 greeks，以及用本地 `GreeksCalculator` 進行 Black-Scholes 計算——含衝擊情境（shock scenario）、beta 加權與投資組合（portfolio）聚合。

## 自訂資料（Custom Data）

自訂資料系統如何在 Python 與 Rust 之間運作：註冊、持久化、Arrow 編碼，以及透過 actor 與 strategy 的 runtime 路由。

## Order Book

高效能 order book、own 委託（order）追蹤、淨流動性的過濾檢視（filtered view），以及二元市場支援。

## 執行（Execution）

（每個實例）跨多個 strategy 與 venue 同時進行的交易執行與委託（order）管理，包括命令結果、涉及的元件，以及執行訊息的流動。

## 委託（Orders）

可用的委託（order）型別、支援的執行指示、進階委託（order）型別與 emulated 委託（order）。

## 部位（Positions）

部位（position）生命週期、從委託（order）成交（fill）聚合、損益（PnL）計算，以及 netting OMS 配置下的部位（position）快照。

## 快取（Cache）

`Cache` 是所有交易相關資料的中央記憶體內儲存。涵蓋能力與最佳實務。

## 訊息匯流排（Message Bus）

`MessageBus` 使元件之間能夠解耦傳訊，支援點對點（point-to-point）、發布/訂閱（publish/subscribe）與請求/回應（request/response）模式。

## 會計（Accounting）

帳戶型別（Cash、Margin、Betting）、`AccountBalance` 與 `MarginBalance` 資料模型、逐金融商品（instrument）與帳戶整體的保證金範圍、strategy 查詢 API、內建保證金模型，以及跨即時 venue 的 adapter 慣例。

## Portfolio

`Portfolio` 追蹤跨 strategy 與金融商品（instrument）的所有部位（position），提供持倉、風險曝險（exposure）與績效的統一視圖。

## 報表（Reports）

執行回報（execution report）、投資組合（portfolio）分析、損益（PnL）會計，以及回測運行後分析。

## 日誌（Logging）

回測（backtesting）與即時交易（live trading）兩者適用、以 Rust 實作的高效能日誌。

## 回測（Backtesting）

回測 API、資料與 venue 設置、執行順序安排、成交（fill）模擬、帳戶、資金費用（funding）與保證金配置。

## 視覺化（Visualization）

分析回測結果的互動式 tearsheet，包括圖表、主題、自訂選項，以及透過可擴充圖表登錄表（registry）實現的自訂視覺化。

## 配置（Configuration）

config struct 在 Python 與 Rust 之間如何運作：預設值解析、`T` vs `Option<T>` 慣例、builder 模式（builder pattern），以及跨 adapter 與引擎共用的常見欄位。

## 即時交易（Live Trading）

把經回測的策略不經改碼部署到即時環境，以及回測（backtesting）與即時交易（live trading）之間的關鍵差異。

## 執行對帳（Execution Reconciliation）

即時執行如何在啟動時恢復 venue 狀態，並在節點運行期間偵測委託（order）與部位（position）差異。

## Adapter（Adapters）

為資料供應商與交易 venue 開發整合 adapter 的要求與最佳實務。

## 網路（Networking）

共享 HTTP、WebSocket 與 raw TCP socket client 的架構、可靠性政策與效能特性。

## Rust

以純 Rust 直接使用 `crates/` 實作，撰寫 actor 與 strategy，並執行回測與即時交易（live trading）。

## 確定性模擬測試（DST）

種子可重放執行的確定性合約、實作合約的源碼層接縫（seam）、強制合約的 pre-commit hook，以及已知的範圍邊界。

:::note
若這些指南與 API 參考之間有出入，以 API 參考為準。
:::

## 譯註

- 原文各節僅有標題與一段描述、無任何內部連結（站上由側邊欄／卡片自動連結各頁）；譯文保持同構、不另加連結——中文版導航以 [ai-analysis README](../../README.md) 進度表為準，各頁原文在 `docs/concepts/` 下同名對照。
- 節標題譯名與已譯各頁的譯文檔題一致（如「執行對帳（Execution Reconciliation）」＝reconciliation.md、「Actor（Actors）」＝actors.md）；尚未翻譯的 continuous_futures、value_types、options、greeks、portfolio 五頁，本頁譯名（連續期貨（Continuous Futures）、值型別（Value Types）、選擇權（Options）、Greeks、Portfolio）為先行定案，後續翻譯時應沿用。
- 「轉倉表（roll table）」「bar 內轉倉邊界政策」為連續期貨描述引入的暫譯（glossary 未登錄），建議隨 continuous_futures 頁翻譯時列入 glossary。
- Order Book 節依 glossary A 類保留英文標題（同 rust.md 的 `# Rust` 慣例），「訂簿」不出現於譯文。
- 本頁無程式碼塊，無 v1 `nautilus_trader.(model|common).` 深 import 語境。
