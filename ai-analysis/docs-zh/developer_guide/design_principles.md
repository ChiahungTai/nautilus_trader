# 設計原則（Design Principles）

> 原文：[docs/developer_guide/design_principles.md](../../../docs/developer_guide/design_principles.md) · 最後對齊 `55c0e82053` · EN blob: `d22480726a234c206fd23ee26e70187eaa226ee5`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁定義引導 NautilusTrader 設計、實作與審視的原則、政策與取捨。前半是核心政策：設計優先序（品質屬性（quality attributes）的權重排序）、資料完整性（data integrity）與失敗（無效操作快速失敗（fail-fast）與失敗圍堵（failure containment））、以可執行的不變量（executable invariant）落實高保證（high-assurance）工程，以及訊息不可變性（message immutability）；後半是橫切政策：證據與權威、受控的非確定性、有界的資源使用、失敗後的恢復、領域與整合邊界、回測（backtesting）與 live 的行為分際，以及佇列回呼（callback）派發要求。其中前三節自[架構（Architecture）](../../../docs/concepts/architecture.md)頁原「設計哲學」章移入。政策的落地現況見 [runtime 符合規範（conformance）合約](../../../docs/developer_guide/runtime_conformance.md)；互補閱讀：架構頁（元件與 runtime 結構）、[訊息匯流排（message bus）：訊息完整性](../../../docs/concepts/message_bus.md#message-integrity)（訊息不可變性（message immutability）的所有權（ownership）規則）、[執行政策（execution policies）](../../../docs/concepts/execution/policies.md)（命令結果與對帳（reconciliation）權威）。

## 正文

本頁定義引導 NautilusTrader 設計、實作與審視的原則、政策與取捨。[架構（Architecture）](../../../docs/concepts/architecture.md)一頁描述元件與 runtime 結構。

這些政策並不宣稱每條既有路徑都已符合；個別指南描述現行行為與限制。[runtime 符合規範（conformance）合約](../../../docs/developer_guide/runtime_conformance.md)把選定的要求對應到原始碼、代表性檢查與實作限制。

## 設計優先序

設計決策會大致依下列順序衡量這些品質屬性（quality attributes）：

- 可靠性
- 效能
- 模組化
- 可測性
- 可維護性
- 可部署性

效能改善必須保住關鍵不變量（invariant）及其必要驗證。可測性與可維護性支撐可靠性；可部署性影響安全上線（rollout）、配置與恢復。優先順序並不使這些品質成為可有可無。

## 資料完整性（data integrity）與失敗

> NautilusTrader prioritizes data integrity over availability for trading operations. Arithmetic and
> data-handling boundaries return errors or panic rather than silently accepting invalid values that
> could affect trading decisions.

對交易操作而言，NautilusTrader 將資料完整性（data integrity）置於可用性之上。算術與資料處理邊界會回傳錯誤或 panic，而不是默默接受可能影響交易決策的無效值。

### 無效操作

系統會依 API 合約，以回傳錯誤或 panic 的方式快速失敗（fail-fast），適用於：

- 對時間戳、價格或數量的運算超出有效範圍時的算術溢位（overflow）或下溢（underflow）。
- 反序列化時的無效資料，包括市場資料或配置中的 NaN、無窮大或超範圍值。
- 型別轉換失敗，例如只允許正值（時間戳、數量）的欄位出現負值。
- 價格、時間戳或精度值的輸入解析格式錯誤。

在交易系統中，一個錯誤的價格、時間戳或數量可能傳播為：

- 錯誤的部位（position）規模計算或風控計算。
- 以錯誤價格送出的委託（order）。
- 產生誤導性結果的回測（backtesting）。
- 無聲的財務損失。

在無效操作處直接失敗可帶來：

- **不靜默損毀**：受檢的輸入會在無效值傳播之前失敗。
- **立即回饋**：呼叫端在合約被違反之處收到錯誤，或行程直接終止。
- **診斷資訊**：錯誤與 panic 訊息會指明被拒絕的操作或數值。
- **確定性行為**：在具確定性的順序與配置下，同樣的無效輸入會產生同樣的失敗；非確定性輸入仍可能改變結果。

預期中的網路、儲存、業務驗證與使用者輸入失敗，都有明確的錯誤介面（error surface）。無法恢復的不變量（invariant）違規，會在無效狀態傳播之前終止操作或行程。[Rust 錯誤合約](../../../docs/developer_guide/rust.md#failure-contract-examples)定義 panic 與可失敗（fallible）API 行為。

### 失敗圍堵（failure containment）

止住完整性已無法確立的最小範圍——前提是其餘系統仍能安全運作。在隔離已建立的前提下，被拒絕的輸入或失敗的操作不必停下無關的元件；不可信的共享狀態則可能需要停下整個節點。圍堵必須遵循 API 的失敗合約與已證實的隔離邊界，且不得假設元件能從任意 panic 中恢復。

停止行程並不會取消仍在 venue（交易場所）生效的委託（order），也不會消除曝險（exposure）。恢復必須先確立 venue 狀態，才能決定哪些後續動作是安全的。

## 可執行的不變量（executable invariants）

NautilusTrader 對關鍵路徑漸進式套用高保證（high-assurance）實務，以可執行的不變量（invariant）驗證行為是否符合業務需求：

- 識別高影響力的元件，包括核心領域型別與風控、執行流程，並以平白的語言描述其不變量（invariant）。
- 將這些不變量（invariant）編碼為在 CI 中執行的可執行檢查（單元測試、屬性測試（property test）、模糊測試器（fuzzer）與靜態斷言）。
- 透過型別與明確的失敗合約，落實所有權（ownership）與狀態不變量（invariant）；只在保證效益足以抵銷成本時，才引入形式化工具。
- 要求整合必須保留既有的關鍵路徑不變量（invariant），並為其引入或改變的不變量（invariant）增加可執行的覆蓋。

此做法讓高風險流程獲得額外審視，而不必對每條路徑施加相同的保證成本。

延伸閱讀：[High Assurance Rust](https://highassurance.rs/)。

## 訊息不可變性（message immutability）

> Messages (requests, responses, events, and commands) are immutable after creation. Their fields
> remain unchanged for the rest of the message lifetime.

訊息（請求、回應、事件、指令）在建立之後即不可變，其欄位在訊息生命週期的其餘時間內保持不變。由此不變量（invariant）衍生的所有權（ownership）規則，見[訊息匯流排（message bus）：訊息完整性](../../../docs/concepts/message_bus.md#message-integrity)。

這條不變量（invariant）保護了系統賴以運作的數項性質：

- **穩定的輸入**：每個消費者都看到相同的訊息 payload。重放一段序列會保留原始邏輯輸入，供回測（backtesting）、事故重建與回歸測試使用。
- **時序完整性（temporal integrity）**：訊息保存其生產者在建立當下所報告、觀察、請求或推論的內容；保留可得的溯源（provenance）。不可變性並不確立生產者的資訊為真——更正需要一筆明確的新紀錄。
- **更安全的並行**：讀取者不需要為了保護訊息 payload 免於後續改寫而做協調。這消除了一類圍繞共享狀態的常見競爭。
- **除錯與可稽核性**：日誌、追蹤、重放工具與死信（dead-letter）檢查持續保有原始 payload，使「系統當時收到或建立了什麼、何時發生、據此做了什麼」得以調查。
- **清晰的所有權（ownership）邊界**：元件把收到的訊息視為輸入。若元件需要不同的表示，它明確地衍生新的本地狀態或新的訊息。
- **更穩健的分散式**：序列化的訊息本來就是以副本形式跨越行程與服務邊界。同一條所有權（ownership）規則讓記憶體內模型與這個現實保持一致。

## 證據與權威

區分外部報告、本地觀察、推論與政策決策，並在衍生狀態時保留其來源與不確定性。一個有效的數值或狀態轉換，本身並不能確立一項 venue（交易場所）事實。缺失的證據不得僅因逾時或重試上限到期，就成為已確認的結果。

[執行政策（execution policies）](../../../docs/concepts/execution/policies.md)將此規則應用於命令結果、對帳（reconciliation）與保留歷史的限制。

## 受控的非確定性

在消費時間、隨機性、輸入順序與外部效果的邊界上，將它們明確化。可重現的測試必須控制會影響其斷言的來源，並保留調查失敗所需的輸入、種子（seed）與配置。任何確定性保證都必須載明其 binary、平台與輸入條件。

[DST 合約](../../../docs/concepts/dst.md)定義種子控制執行（seed-controlled execution）的支援範圍；live venue 行為與獨立的外部輸入，不在該保證範圍內。

## 有界的資源使用

設計佇列、重試、保留歷史與回呼（callback）鏈時，必須有明確的資源預算與耗盡行為。若記憶體用量會變動，除了項目數，也要把 payload 大小計入。對工作量與儲存量都設界，使不斷補充的佇列無法獨占執行。

依受影響的合約，選擇背壓、拒絕或安全終止。過載不得靜默丟失必要的狀態轉換，也不得把部分套用的操作呈現為已完成。這些是設計要求；既有路徑仍可能無界，如 [live 派發與過載行為](../../../docs/concepts/live.md#dispatch-priority-and-overload-behavior)所載。

## 失敗後的恢復

無法恢復的故障不得讓系統繼續在可能無效的狀態上運作。正常啟動就包含配置的狀態恢復，因此重新啟動會走與一般啟動相同的初始化路徑。恢復取決於保留的狀態與後備儲存（backing store）的持久性。

行程故障後的重啟由外部監督器（supervisor）掌管。恢復以最小化停機時間為目標；其持續時間取決於待恢復的狀態與後備儲存（backing store）。執行恢復必須對帳（reconciliation）venue 狀態，而不是盲目重試 venue 命令。正常運作仍保留優雅關閉（graceful shutdown）；無法恢復的故障可能使清理變得不安全。

[Runtime 故障與恢復](../../../docs/concepts/architecture.md#crash-only-design)描述行程與持久化邊界。

## 領域與整合邊界

領域型別與合約定義交易行為。元件透過明確的介面與不可變訊息溝通。埠與轉接器（ports and adapters）將 venue 傳輸與後備儲存（backing store）實作擋在共用交易核心之外，因此自訂整合仍保有用相同的領域合約。

## 回測與 live 行為

回測（backtesting）、sandbox 與 live 環境共用核心交易元件與行為合約。同一份 strategy 與執行演算法（execution algorithm）程式碼可以在這些環境之間通用。live 執行另外引入模擬未必能重現的 venue、傳輸、時序、持久化、外部活動與對帳（reconciliation）行為。共用程式碼不代表不同的輸入或運作條件會產生相同結果。

[共用核心（common core）](../../../docs/concepts/architecture.md#common-core)供應引擎與介面；[行為模型（Behavioral models）](../../../docs/concepts/behavioral_models.md)定義模型實作如何進入 runtime。

## 佇列回呼（callback）派發要求

標準的（canonical）actor 與 strategy 遞送，必須在有界進展的前提下，保住發布順序、元件獨占存取與生命週期資格。重入（reentry）不得改變順序規則；有序遞送並不隱含事件時間點的快取（cache）快照。

runtime 在少數幾個明確的所有權（ownership）邊界上掌管排空（drain）排程，且是在外層包裹的可變借用結束之後。個別的派發、沖刷（flush）與生命週期方法，不得各自再取得一套排空政策。失敗處理與清理應留在既有生命週期擁有者之下；只有在能降低複雜度、且同時保住回測結算與 live 讓出規則時，才共用排程程式碼。

同步核心與回測中的確定性回呼（callback）順序，是一項必要的啟用準則（activation criterion）。應透過真實的 native 與 Python 元件驗證確切序列，涵蓋巢狀發布、扇出（fan-out）、回呼（callback）產生的命令、同時間戳工作，以及跨有界排空趟次的延續。僅有最終計數與餘額，並不能確立順序。

以上是對佇列派發的要求，不是對既有同步路徑的保證。[回呼（callback）派發合約（callback dispatch contract）](../../../docs/developer_guide/callback_dispatch.md)規範維護時機、所有權（ownership）邊界、生命週期失效與排空行為；[runtime 符合規範（conformance）合約](../../../docs/developer_guide/runtime_conformance.md#callback-ordering-and-ownership)記錄實作覆蓋與尚未完成的啟用要求。

## 譯註

1. 「訊息不可變性（message immutability）」一節首段括號中的「請求、回應、事件、指令」為對 message 種類的列舉，非 glossary「請求/回應（request/response）」訊息傳遞模式（messaging pattern）術語的完整語境，故不加複合括注。
2. 「設計優先序」「資料完整性（data integrity）與失敗」「可執行的不變量（executable invariants）」三節原屬架構（architecture）頁「設計哲學」章，EN 已移入本頁並改寫；譯文自該頁頁尾「待分流」小節吸收重對齊（EN 改寫處不可逐字照搬，詳 receipt），該小節隨之刪除。
3. 未登錄 glossary 的詞依以下方式處理（建議已列於 receipt，待裁決）：message immutability（訊息不可變性（message immutability））、temporal integrity（時序完整性）、dead-letter（死信（dead-letter））、failure containment（失敗圍堵（failure containment））、runtime conformance contract（runtime 符合規範（conformance）合約）、callback dispatch contract（回呼（callback）派發合約（callback dispatch contract））採中譯加括注；activation criterion（啟用準則）、error surface（錯誤介面）、fallible（可失敗）、rollout（上線）、drain（排空）、flush（沖刷）採中譯，首現加括注；payload、replay 依 glossary 既有歸屬處理（payload 保留原文；replay 譯「重放」）。
4. 本頁為 v2 原生頁面，無 v1 殘留。
