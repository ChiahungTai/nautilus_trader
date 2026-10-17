# consistency 六維單檔檢查：live.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/live.md` | **評分**: 93/100

檢查基準：全文完整讀取（462 行，非 diff）；對照 EN 原文 `docs/concepts/live.md`（586 行）；W2a 波次邊界以 `git diff HEAD` 機械確認（working tree 245 insertions／39 deletions，與工單「245 新行」宣稱一致）；6 個 code block 逐位元組比對 EN；技術宣稱（topic 格式、channel 結構、門檻與逾時常數、config 鍵、API 名）逐項對照 Rust／Python 原始碼機械驗證；連結與錨點（含刪除節的 inbound 回指）逐條解析。檢查日期：2026-10-17。

### 0. 對齊宣稱機械驗證（前置）

- `55c0e82053` 存在（完整 SHA `55c0e82053142bce3a5cba4de4221d3929c2d3bc`）。
- EN blob 宣稱與實算一致：`sha1(blob)` of working-tree EN = `0297421d11b0d3044d5536837d1e8bb1560a7cc2`＝檔頭宣稱；且 `git diff 55c0e82053 HEAD -- docs/concepts/live.md` 為空——對齊 commit 以來 EN 零 drift，freshness 宣稱準確。
- W2a 變更形態屬實：diff 顯示 +15 個標題／−2 個標題；−2 為 `### 型別化交付`（改名「型別化遞送」）與 `### 端點標籤`（整節刪除），+15 扣除 1 個改寫（回測與 live 差異）與 1 個改名後，淨新節＝13，與工單「13 個新節」宣稱吻合。
- 指向本頁的回指錨點全部可用：actors.md 兩處（`live.md#queue-pressure-monitoring`→EN:366、`#socket-transport-state`→EN:451）、strategies.md（`#backtest-and-live-differences`→EN:13）、policies.md（`#dispatch-priority-and-overload-behavior`→EN:335）、reconciliation.md（`#submission-recovery-at-shutdown`→EN:94）均對應 EN 現存實標題。

### 1. 自洽性 ⚠️（1 個 🟡）

- 新舊節銜接乾淨：13 個新節全部經由頁內交叉引用織入既有結構——「時序」差異面（24 行）前向指到新節[派發優先順序](#派發優先順序與過載行為)；「傳輸／持久化」差異面（23、25 行）指向 policies 頁對應節；託管事件迴圈 157 行回指[關閉時的提交恢復](#關閉時的提交恢復)契約（「共用的…也適用於託管節點」正確地把兩個新節縫合）；兩個內部錨點均解析（`#派發優先順序與過載行為`→265 行、`#關閉時的提交恢復`→78 行實標題）。
- dispatch=派發（12 處）、publish=發布、hosted=託管（6 處）／host=宿主（7 處）全頁零混用；託管／宿主分立在譯註 460 行有明確依據（reconciliation.md:292「託管執行（hosted runs）」同源宣稱屬實）。
- 譯註宣稱逐條屬實：dispatch 譯「派發」對應 glossary C 表（glossary.md:323 表頭、352 行 `dispatch`→`派發`）；「與 execution 家族頁一致」成立（policies.md 遞送 5 處、交付 0 處；reconciliation.md 兩詞皆 0 處，宣稱未過度）；462 行 v2 import 宣稱成立（rg `nautilus_trader.(model|common).` 非引用用法 0 hits）。
- 🟡-1（頁內）：385 行「一條連線可能在未關閉的情況下**停止交付**」（EN "A connection can stop delivering without closing"）——delivery 殘留舊譯「交付」，應為「停止遞送」。此為全頁唯一殘留，但恰與譯註 461 行「本波重對 align 已將舊譯『分發／交付』收斂」的宣稱直接矛盾：收斂宣稱過度。分發則已清零（僅譯註行自述用）。

### 2. 矛盾性 ✅

- 「七個內部訊息 channel」（267 行）vs 輪詢清單僅 6 項 vs 監控清單 5 個 channel vs「五個派發分支」（260 行）四方數字不矛盾且與 EN 逐位相同：7＝6 個輪詢 channel＋1 個系統事件 channel（363 行明言「此內部 channel 不屬於佇列壓力監控」，即不進輪詢清單也不進監控）；5 個監控 channel（328-332 行）與 Rust `SystemChannel` enum 5 個變體逐一對應（crates/common/src/runner.rs:65-71：TimeEvents/ExecEvents/ExecCommands/DataEvents/DataCommands）；「五個派發分支」＋maintenance＋external msgbus＝7 項迴圈工作。譯註 458 行另對「四個值套用到五個 channel」的易誤讀點做了防禦性說明。
- 訊號處理所有權一致：94 行（run()＝節點擁有）↔145 行（託管節點不安裝 handler、SIGINT/SIGTERM 留給宿主）↔168 行（run_async() 拒絕同迴圈第二節點）三方互證。
- dispose() 語義一致：153 行（運行期間呼叫直接返回、不延後釋放）↔172 行（單靠 dispose() 不釋放建構 guard）不矛盾——前者談資源釋放時機、後者談建構 guard，與 EN 同構。
- socket 證據等級一致：導讀「socket 狀態只是營運證據、不是執行結果」↔377 行（Connected≠認證完成）↔380 行 warning（斷線不拒絕/取消/結案在途命令）↔410 行（fire-and-observe：成功回傳≠kernel 已接受）貫穿一致。
- 佇列監控預設停用（290 行）↔門檻驗證拒絕相等/倒置（334 行）↔觸發/清除遲滯語義（345-349 行）內部自洽。

### 3. 順序 ✅

- EN 全部 12 個 H2 內容節＋19 個 H3/H4 在本頁 1:1 存在且順序一致：Backtest and live differences→回測與 live 差異（18）、Execution client routing→執行客戶端路由（29，含委託路由/金融商品更新/直接 Rust 呼叫端三小節同序）、Live node lifecycle→Live 節點生命週期（54，含關閉時的提交恢復）、Hosted event loops→託管事件迴圈（92，含存取與關閉/宿主整合與限制）、Configuration→配置（183）、Execution reconciliation→執行對帳（189）、Rust live runner metrics→指標（199，含快照範圍與判讀）、Dispatch priority→派發優先順序（265）、Queue pressure monitoring→佇列壓力監控（288，含配置門檻/狀態轉移/型別化遞送）、Socket transport state→Socket 傳輸狀態（357，含發布與路由/狀態語義/死對端偵測（心跳逾時/Feed 閒置逾時兩個 H4）/Adapter 與 actor 整合/端點重連命令）、Shutdown on error→錯誤時關閉（422）、Related guides→相關指南（444）。層級無跳級，H4 僅出現於 H3 之下。
- corpus 模板節（導讀 6、正文 10、譯註 456）位置與 sibling 一致；mermaid 後 EN caption blockquote＋中譯段（72-74 行）為 docs-zh 成文慣例（positions.md:16-18 同款），非格式錯誤。

### 4. 自包含 ✅

- 14 個 `docs/` 原文連結目標全數存在；7 個帶錨點連結逐一對照 EN 實標題解析：`policies.md#command-outcomes`（EN:72）、`policies.md#persistence-before-transport`（EN:173）、`reconciliation.md#external-order-creation`（EN:255）、`reconciliation.md#submission-recovery`（EN:385）、`reconciliation.md#snapshot-freshness-and-fill-corrections`（EN:193）、`execution/index.md#account-selection`（EN:209）、`actors.md#queue-pressure-state`（EN:197）；檔頭自連結 EN live.md 亦達。
- 檔頭 `../../glossary.md`→`ai-analysis/glossary.md`、`../../README.md`→`ai-analysis/README.md` 存在。
- 2 個頁內錨點解析（見第 1 節）；刪除節零孤兒：`### 端點標籤` 刪除後，全 ai-analysis 樹 rg `#端點標籤` 與「見…端點標籤…節」式引用均 0 hits；頁內剩餘 4 處「端點標籤」（361、365、407、420 行）皆為概念內嵌用法（與 EN endpoint label 用法同構），非節引用。`型別化交付`→`型別化遞送`改名後全樹唯一殘留在 W2a receipt 的改名紀錄行（`reports/docs-zh-reconciliation/receipts/live.md:32`，屬紀錄非譯文）。
- `:::` directive 7 組（14、33、167、282、379、409、440 行）開閉成對，與 EN 7 組（7、39、209、356、481、529、570）逐一對應。
- 範例可達性：`nautilus_trader.config.LiveNodeConfig` re-export 屬實（python/nautilus_trader/config/__init__.py:41）；`nautilus_trader.live`／`nautilus_trader.common` 為 build-time `_libnautilus` 生成綁定（WT 僅 `__init__.pyi`，無法靜態展開），但對應 Rust 側實體均在：`reconnect_socket` pyo3 暴露（crates/common/src/python/actor.rs:2618）、`QueueMonitorConfig`（crates/live/src/node/queue.rs:38）。

### 5. 精準度 ✅

- 6 個 code block 與 EN **逐位元組相同**（機械比對：mermaid 11 行、python 託管生命週期 44 行、rust 指標 50 行、rust queue config 13 行、python queue config 11 行、python shutdown 3 行，含 `tab="Rust"`／`tab="Python"` 語言標籤）。
- topic 字串與原始碼逐字一致：`events.system.QueueStateChanged.<channel>`（353 行）＝`crates/common/src/msgbus/switchboard.rs:254`（`format!("events.system.QueueStateChanged.{channel}")`）；`events.system.SocketStateChanged.<client_id>.<endpoint>`（361 行）＝`switchboard.rs:277`。全頁僅此 2 處 `events.system.*`，格式全頁一致。
- 百分號編碼宣稱與原始碼註解同文：365 行「對 ASCII 字母、數字、`-` 與 `_` 以外的位元組做百分號編碼」＝`switchboard.rs:266` doc comment。
- `DataEvents` Rust 變體名宣稱屬實：`switchboard.rs:1183` 測試字串 `"events.system.QueueStateChanged.ExecCommands"` 證實 topic 用 Rust 變體名。
- API 改名無殘留：`connect_with_state_sink` 全頁 0 hits；`state_sink` builder 選項（401 行）在原始碼存在（crates/network/src/sink.rs 等）。
- 數值宣稱逐項代碼實證：心跳預設逾時「三個心跳間隔」（389 行）＝`crates/network/src/heartbeat.rs:22`（`DEFAULT_HEARTBEAT_TIMEOUT_INTERVALS: u64 = 3`）；100 ms 維護 tick（338 行）＝runner.rs `Duration::from_millis(100)`；`metrics_snapshot()`（201 行）＝crates/live/src/node/state.rs:193；`delay_post_stop`（80 行）＝node/config.rs:799；`shutdown_on_error`（424、431 行）＝node/config.rs:778。
- 對齊宣稱見第 0 節。

### 6. Signal/Noise ✅

- High Signal 充分：導讀一段完成本頁定位（六差異面→路由→生命週期→託管迴圈→指標→派發優先順序→佇列壓力→socket 狀態→死對端→重連→錯誤關閉）並提煉貫穿風險命題（「socket 狀態只是營運證據、不是執行結果」）與 mosaic 消費點（`queue_monitor` 門檻、`shutdown_on_error`），預告與實際節構逐項對應；譯註 458-462 行的五條註記皆為防誤讀／術語溯源的高價值內容（四值五渠道、Rust log vs Python logging、fire-and-observe 括注性質、譯名收斂紀錄、v2 import 查證）。
- Low Noise 控制良好：表格逐欄譯且欄位名／enum／config 鍵保留原文；code block 為 EN 原文逐字鏡像（翻譯 parity 要求，非譯者添加）；括注密度屬 glossary 慣例。
- 引用語法：全部連結 `[描述](path)` 形，無裸 URL、無損壞語法。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（頁內） | 385（vs 譯註 461） | delivery 殘留：「停止交付」應為「停止遞送」（EN "stop delivering"）；與譯註「已將舊譯『分發／交付』收斂」宣稱直接矛盾——全頁唯一殘留，但使譯註宣稱失準。單詞修正成本極低。 |
| 🟢 | 自洽 | 145 | 「自持節點」（EN "an owned one"）為全 corpus 唯一一處的一次性鑄詞，未入 glossary、譯註 460 行討論託管／宿主時未涵蓋；句內與「託管節點」對舉可消歧，建議補進譯註或 glossary。 |
| 🟢 | S-N | 8 | 導讀節構預告未列「配置」（183 行）與「執行對帳」（189 行）兩個獨立 H2（後者僅以差異面與互補頁身分出現）；非錯誤，補列可讓導讀預告與實際節構完全對映。 |
| 🟢 | 自洽（跨頁，非本頁缺陷） | 355、403（對 actors.md:237、294） | delivery 一詞跨頁分歧：actors.md 對同一概念（佇列/socket 狀態的 typed delivery）仍用「交付」，本頁與 policies.md 已收斂「遞送」。譯註宣稱範圍僅及 execution 家族故未失準；分歧屬 actors.md 側，留供 doc-health／glossary 裁決。 |

### 改善建議
1. （🟡 應修）385 行「停止交付」改「停止遞送」，完成交付清零；譯註 461 行宣稱即恢復準確，無需改寫。
2. （🟢 可選）譯註 460 行補一句「owned（非託管模式）譯『自持』」，或 glossary C 表收錄；導讀補列配置／執行對帳兩節使預告完全對映。
3. （🟢 可選）delivery 跨頁分歧（actors.md「交付」vs 本頁/policies「遞送」）登記待 glossary 裁決後同步，避免下一波 actors 對帳時遺漏。

### 結論
六維中五維通過、自洽一個 🟡；無 🔴。工單五項重點全數過關：13 個新節與既有節銜接完整（兩個頁內錨點＋差異面前向引用＋提交恢復契約回指，縫合點語義一致）；topic 格式變更全頁一致且與原始碼逐字吻合（`switchboard.rs:254/277` 實證，僅 2 處、無舊格式殘留）；`connect_with_state_sink` 零殘留（`state_sink` 於 401 行正確使用）；dispatch=派發／delivery=遞送收斂僅剩 385 行一詞（🟡-1）；Endpoint labels 節刪除後零孤兒引用（含全樹 inbound 回指檢查）。6 個 code block 與 EN 逐位元組相同、EN blob 宣稱機械驗證零 drift、7 外部錨點＋2 內部錨點＋5 條跨頁回指全部解析。可過 gate，建議先修 🟡-1（單詞改動）。
