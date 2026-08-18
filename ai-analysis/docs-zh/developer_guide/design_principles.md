# 設計原則（Design Principles）

> 原文：[docs/developer_guide/design_principles.md](../../../docs/developer_guide/design_principles.md) · 最後對齊 `709d414aa8`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁闡述 NautilusTrader 的核心設計原則：訊息不可變性（message immutability）——訊息（請求、回應、事件、指令）一旦建立，欄位就不得變動——並逐一列出這條不變量（invariant）所保護的系統性質（確定性、時序完整性（temporal integrity）、並行安全、可除錯性、可重放、所有權（ownership）邊界、可稽核性、分散式穩健性）。與之配套的所有權（ownership）規則在[訊息匯流排（message bus）概念頁](../../../docs/concepts/message_bus.md#message-integrity)。

## 正文

## 訊息不可變性（Message immutability）

> Once a message (request, response, event, or command) is created, its fields must not be mutated.

訊息（請求、回應、事件、指令）一旦建立，其欄位就不得再變動。由此衍生的所有權（ownership）規則，見[訊息匯流排（message bus）：訊息完整性](../../../docs/concepts/message_bus.md#message-integrity)。

這條不變量（invariant）保護了系統賴以運作的數項性質：

- **確定性**：每個消費者都看到相同的輸入。行為更容易推理、重放與測試。
- **時序完整性（temporal integrity）**：訊息保存了系統發出它當下為真的事實。事件與指令始終是事實記錄，而不是狀態持續漂移（drift）的容器。
- **更安全的並行**：讀取者不需要為了保護訊息 payload 免於後續改寫而做協調。這消除了一類圍繞共享狀態的常見競爭。
- **更容易除錯**：日誌、追蹤、重放工具與死信（dead-letter）檢查持續有用，因為訊息仍然反映原始 payload。
- **可靠的重放與模擬**：重放一段序列會產生與原始執行相同的邏輯輸入。這支撐回測（backtesting）、事故重建與回歸測試。
- **清晰的所有權（ownership）邊界**：元件把收到的訊息視為輸入。若元件需要不同的表示，它明確地衍生新的本地狀態或新的訊息。
- **更好的可稽核性**：系統能夠回答——它當時知道什麼、何時知道、以及據此做了什麼。
- **更穩健的分散式**：序列化的訊息本來就是以副本形式跨越行程與服務邊界。同一條所有權（ownership）規則讓記憶體內模型與這個現實保持一致。

## 譯註

1. 首段括號中的「請求、回應、事件、指令」為對 message 種類的列舉，非 glossary「請求/回應（request/response）」訊息傳遞模式（messaging pattern）術語的完整語境，故不加複合括注。
2. 本頁為 v2 原生頁面，無 v1 殘留。
3. 未登錄 glossary 的詞依以下方式處理（建議已列於翻譯報告，待裁決）：message immutability（訊息不可變性（message immutability））、temporal integrity（時序完整性）、dead-letter（死信（dead-letter））採中譯加括注；payload、replay 依 glossary 既有歸屬處理。
