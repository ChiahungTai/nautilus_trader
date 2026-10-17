# consistency 六維單檔檢查：execution/policies.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/execution/policies.md` | **評分**: 92/100

檢查基準：全文完整讀取（226 行，非 diff）；對照 EN 原文 `docs/concepts/execution/policies.md`（305 行）；併入段忠實性以 `git show HEAD:ai-analysis/docs-zh/concepts/execution/index.md` 頁尾「待分流（rc7 前版本）」小節逐段比對（該小節 45 行已於本波次刪除，刪除宣稱屬實）；技術宣稱（原因碼、enum 變體與預設、config 鍵、Polymarket 行為、終態對帳機制）逐項對照 Rust 原始碼機械驗證；連結與錨點逐條解析。檢查日期：2026-10-17。

### 0. 對齊宣稱機械驗證（前置）

- `55c0e82053` 存在（完整 SHA `55c0e82053142bce3a5cba4de4221d3929c2d3bc`）。
- EN blob 宣稱 `0c447da61f…` 與實算一致：`git hash-object docs/concepts/execution/policies.md` = `0c447da61f80f9422163f8104846f6d9ccf2fbae`，且等於 `git rev-parse 55c0e82053:docs/concepts/execution/policies.md`——工作樹 EN 與對齊 commit 零 drift，freshness 宣稱準確。
- 併入譯文來源宣稱屬實：HEAD 版 index.md 頁尾確有「待分流」小節收錄 rc7 前「命令結果」完整譯文（證據分類表、失敗事件表、兩組 EN blockquote＋中譯、note 第二段、在途三狀態）；現行 index.md 已無該小節（rg 待分流/inflight 僅餘譯註紀錄行），兩頁譯註的併入／移除宣稱互相吻合。
- 指向本頁的回指錨點可用：index.md 兩處 `policies.md#command-outcomes` 對 EN `docs/concepts/execution/policies.md:72`（`## Command outcomes`）實標題，搬移後導航不斷。

### 1. 自洽性 ✅（含 3 個 🟡）

- 併入譯文 vs 新譯銜接乾淨，逐段比對歸類：**原樣復用**（EN 未變區）——失敗事件表 4 列＋引言句、證據表第 1 列、批次回應段、warning 首段、在途三狀態 bullet；**隨 EN 更新**（EN 改稿區）——「確定的結果」→「確定的 venue 結果」（EN 78-79 改詞）、`Nautilus`→`NautilusTrader`（EN 106）、駁回（rejection）→駁回（rejected）；**隨 EN 結構變化拆除**——兩組 EN blockquote＋中譯重複對改為普通段落（新 EN 無 blockquote）、note 第二段（live 引擎起初讓未知結果保持在途…）於新 EN 已不存在，語義由證據表第 3 列結果欄＋終態對帳節＋index.md 摘要承接，無資訊丟失。
- 舊譯 `inflight` 註記三處全數消除（rg `inflight` = 0 hits），統一為跟隨 EN 同位形態的 `in flight`（63 行，述語）／`in-flight`（91、195-196 行，形容詞）——前份 execution-index 報告 🟢-1 的統一建議已落實；「在途（inflight）委託（in-flight order）」雙重括注收斂為「在途（in-flight）委託（order）」。
- denied/rejected 二分與 glossary（270-271「NT 的刻意區分」）一致：拒絕（deny/denied）＝本地（61、79、83 行）；駁回（reject/rejected）＝venue 端（26、62、83、107、117、194 行），全頁零混用。
- 核心術語全頁統一：持久（durable）、閘門（gate）、容差（tolerance）、失敗封閉（fail closed）、重述（restatement）、全歷史（full-history）、行程內（process-local／in-process，隨 EN 同位區分）、外部委託（external order）、空倉（flat，167-175 行內部統一）。無「訂單／對賬／持倉」等簡體或變體。
- 🟡-1（跨頁）：`origin` 譯註（215 行）宣稱「依 reconciliation 頁 W0 慣例保留原文」，但同工作樹的 reconciliation.md 已於 W2a 改譯「執行客戶端來源（execution-client origin）」（reconciliation.md:110-112，譯註 733 行明載）——所引慣例已過時，且同一概念（order-to-client origin）兩頁兩種表述（本頁 24、141、143、145、150 行保留原文 vs 對頁譯出）。
- 🟡-2（跨頁）：flat 的表述分歧——本頁譯「空倉（flat）」（167、169、173、175 行），reconciliation.md 保留大寫 `FLAT`（35-43 行）；EN 兩頁均為小寫 flat（policies.md:225-234、reconciliation.md:32-41），故分歧非 EN 鏡像，屬譯文層不一致。同一條權威規則（明確 flat 回報 fail-closed）在 corpus 內兩份表述用詞不同，待 glossary 裁決後兩頁須同步。
- 🟡-3（頁內）：session token 一詞兩形——109 行「工作階段權杖（session token）」（譯註 215 行已登記待 glossary），120 行表格 cell 卻用原文「…的 session token 請求」「不撤銷 session」；同頁表格其他 cell 皆承載完整括注（如「提交委託（order）清單（order list）」），非篇幅考量，屬術語統一缺口。

### 2. 矛盾性 ✅

- delivery／retry 規則鏈一致：政策摘要第 3 列（重複安全才重試、非恰好一次）↔ 安全測試三條件（105-107 行）↔ 重複效果表 7 列「一次，除非安全測試成立／暫時性失敗時重試」↔ 結果節「安全可重試與 venue 結果是兩回事」（131 行）↔ conformance warning（126 行，Bybit/OKX/Kraken 現貨）互證無矛盾，與摘要「並非所有 adapter 都遵循該合約」呼應。
- persistence 規則一致：摘要第 5 列 ↔ 五步順序（139-143 行）↔ 入列失敗先於客戶端呼叫、入列成功≠後備儲存已提交（145 行）↔ 持久化缺口 warning（150 行）↔ 事件儲存非同步不設閘門（153 行）——鏈條完整，「客戶端呼叫成功與 `OrderSubmitted` 都不證明 venue 已接受」（147 行）與命令結果節的證據三分法語義銜接。
- reconciliation authority 規則一致：info 塊 fail-closed 保證（162-179 行）與摘要第 6/7 列、終態來源 warning（205 行「其餘各列…不證明 venue 駁回或取消」）三方互證；「未認領委託（order）使用 `EXTERNAL` strategy」（182 行）與 bounded-history 安全防護「無論是否認領都適用」（184 行）不矛盾。
- 終態來源表 vs 原始碼逐列吻合：`SUBMITTED`＋`INFLIGHT_TIMEOUT`→`OrderRejected`（`crates/live/src/execution/manager.rs:1996-2005`）；`PENDING_UPDATE/PENDING_CANCEL`→`OrderCanceled`（同檔 2006-2010）；重試＋定向查詢後失蹤 `SUBMITTED/ACCEPTED`→`NOT_FOUND_AT_VENUE` 駁回、`PARTIALLY_FILLED`→取消（`manager.rs:3666-3677`，日誌 "after retries and a targeted query" 與表列「在重試與定向查詢後仍失蹤」同義）；`UNKNOWN` 缺漏回退（`crates/execution/src/reconciliation/orders.rs:914` `reason.unwrap_or("UNKNOWN")`）。
- `SubmissionRecoveryPolicy` 兩變體語義與代碼一致：`crates/live/src/execution/submission.rs:45-51`（`#[default] ResolveLocally`；`RetainUnresolved` 文檔註解 "without further automatic per-order recovery queries"＝202 行「自動的逐筆恢復查詢會停止」）；Polymarket「無論配置為何都要求此行為」＝`crates/adapters/polymarket/src/execution/mod.rs:418-420` 無條件回 `true`。
- index.md 摘要段（325-327 行）與本頁無矛盾：「重試耗盡後可套用合成終態對帳事件」＝本頁 195-198 行兩條合成路徑＋208 行「合成的對帳路徑」用詞一致；摘要為 EN index.md:386-392 stub 的忠實鏡像，同一概念僅摘要＋指標層表述，非雙份完整表述。

### 3. 順序 ✅

- EN 全部 13 個內容標題在本頁 1:1 存在且順序一致：Policy summary→政策摘要（16）、Order state→委託（order）狀態（28）、Ordering→順序（34）、Duplicate application→重複套用（40）、Command outcomes→命令結果（55）、Delivery and retry limits→遞送與重試限制（97）、Safety test→安全測試（101）、Outcome→結果（129）、Persistence before transport→傳輸前持久化（133）、Reconciliation authority→對帳（reconciliation）權威（155）、Terminal reconciliation provenance→終態對帳（reconciliation）來源（188）、Related guides→相關指南（218）；層級 `##`/`###`/`####` 無跳級，`####` 僅出現於 `###` 之下。
- corpus 模板節（導讀 6、正文 10、譯註 212）位置與 sibling 一致；「譯註→相關指南」順序同 execution/index.md 線。
- 導讀內容預告與實際節構精確對應：「七條邊界一行一條」（摘要表 7 列）、「五步順序」（139-143 行 5 項）、證據三分法／失敗事件表／在途三狀態均實在。

### 4. 自包含 ✅

- 20 個 `docs/` 原文連結目標全數存在（含目錄連結 `docs/concepts/events/`）；5 個帶錨點連結逐一對照標題實測解析：`orders/index.md#order-state-flow`（63 行 `### Order state flow`）、`live.md#dispatch-priority-and-overload-behavior`（335 行 `##`）、`adapters.md#retry-gate-conformance`（1837 行 `####`）、`reconciliation.md#external-order-creation`（255 行 `###`）、`reconciliation.md#runtime-checks`（768 行 `##`）；檔頭自連結 EN policies.md 亦達。
- 檔頭 `../../../glossary.md`→`ai-analysis/glossary.md`、`../../../README.md`→`ai-analysis/README.md` 存在；相對前綴深度（原文 `../../../../docs/...`）符合 corpus 成文慣例。
- 內部連結一律連 EN 原文路徑＝README 明文慣例，且本頁譯註 216 行如實記載此慣例（前份 index 報告 🟡-1 同類問題於本頁未重現）。
- `:::` directive 5 組（87、125、149、161、204 行）開閉成對，類型與位置與 EN 5 組（warning/warning/warning/info/warning @113、160、197、218、280）逐一對應；無 code fence（EN 亦無）。
- 譯註 215 行待收錄術語清單與 glossary 現況吻合：重述、工作階段權杖、空倉、屏障、全歷史、成交（fill）窗口均未在 glossary（glossary 僅 337 行 lookback window=回看窗口、340 行 flatten=出清，屬不同概念），登記屬實。

### 5. 精準度 ✅

逐項對照原始碼驗證，全部吻合：

- `INFLIGHT_TIMEOUT`：`crates/live/src/execution/manager.rs:2001` 等多處字面存在。
- `NOT_FOUND_AT_VENUE`：`manager.rs:3670`（注意 Polymarket 的 `ORDER_NOT_FOUND_AT_VENUE` 為另一 venue 端字串，本頁未混入）。
- `SubmissionRecoveryPolicy::ResolveLocally`／`::RetainUnresolved`：`submission.rs:45-51`，`#[default]` 落在 `ResolveLocally`＝「設定預設為 `SubmissionRecoveryPolicy::ResolveLocally`」（200 行）；`submission_recovery_policy` config 鍵：`crates/live/src/node/config.rs:466-468`。
- `generate_missing_orders` 預設啟用：`config.rs:456-457` `#[builder(default = true)]`。
- `OrderCore::apply`：`crates/model/src/orders/mod.rs:834`（trait 方法 381 行、文檔註解 21 行同款引用）。
- `ORDER_LIST_DENIED`：`crates/risk/tests/risk_engine.rs:15101` 等字面存在，與 index.md GENERATED 表同一代碼族。
- 5 張表欄列數與 EN 逐表相同：摘要表 7×3（18-26 行）、證據表 3×3（59-63）、失敗事件表 4×3（67-72）、重試表 7×3（113-121）、終態來源表 5×4（192-198，含「可用的事件來源資訊」第 4 欄）＝EN（13-21、76-80、84-89、147-155、263-269 行）。
- 譯註 214 行併入宣稱與 HEAD 比對屬實（見第 0、1 節）；「index.md 頁尾原『待分流』小節已同步移除」屬實。
- 對齊宣稱見第 0 節。
- 🟢 級形態差異（非錯誤）：`acknowledgment`（88、143 行括注，美式）vs EN 原文 `acknowledgement`（英式）——括注層拼寫差、頁內自洽；reconciliation.md:304 括注為 `acknowledgement`，跨頁括注形態不一，純外觀。

### 6. Signal/Noise ✅

- High Signal 充分：導讀一段完成本頁定位（七邊界→狀態→命令結果→遞送→持久化→對帳權威→終態來源）並預告互補頁分工；譯註完整交代併入來源、去重處置與待收錄術語，暫態透明；「本地終態不是 venue 確認」warning 與 208 行 `OrderCanceled.reason` 未設段的消費者指引，是操作者視角的高價值內容。
- Low Noise 控制良好：表格逐欄譯且欄位名／狀態碼／enum 保留原文；括注密度屬 glossary 慣例的全篇機械化形態，與 sibling 一致；無 blockquote 殘留、無停放段標記殘留、無重複表述。
- 引用語法：全部連結 `[描述](path)` 形，無裸 URL、無損壞語法。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（跨頁） | 215（正文 24、141、143、145、150） | origin 譯註引用已過時的「reconciliation 頁 W0 慣例保留原文」：該頁 W2a 已改譯「執行客戶端來源（execution-client origin）」（reconciliation.md:110-112、譯註 733），同一概念兩頁兩種表述且譯註理由與現況不符。建議改譯並對齊，或改引實際現況並記錄分歧待裁。 |
| 🟡 | 自洽（跨頁） | 167-175 | flat 譯「空倉（flat）」vs reconciliation.md:35-43 保留 `FLAT`；EN 兩頁均小寫 flat，分歧屬譯文層。同一 fail-closed 規則兩份表述用詞不同；已列譯註待 glossary 收錄，裁決後兩頁須同步。 |
| 🟡 | 自洽（頁內） | 120（vs 109） | session token 一詞兩形：109 行「工作階段權杖（session token）」（譯註已登記），120 行重試表 cell 用原文「session token 請求」「不撤銷 session」；同頁表格 cell 慣例承載完整括注，統一成本低。 |
| 🟢 | 順序 | 129 | `#### 結果` 對 EN `#### Outcome`：標題單字過簡、與上層「命令結果」及表格欄名「結果」同形；首句即刻消歧且忠實映射 EN，可留；如改「結果判定」更利掃讀。 |
| 🟢 | 自洽 | 24 vs 133 | 摘要列「送出前持久化」vs 節題「傳輸前持久化」：EN 自身 Persistence before send／before transport 兩式，譯文忠實鏡像，非矛盾。 |
| 🟢 | 自洽 | 63 vs 91、195 | 「在途（in flight）」（述語）與「在途（in-flight）」（形容詞）並存：逐位跟隨 EN 同形態，舊譯 `inflight` 已清零，屬忠實映射。 |
| 🟢 | 精準 | 88、143 | 括注 `acknowledgment`（美式）vs EN 原文 `acknowledgement`（英式）；reconciliation.md:304 括注為英式，跨頁括注拼寫不一，純外觀、無語義影響。 |
| 🟢 | 自洽 | 47 | 「保留狀態的更新」（state-preserving updates）可讀作「保留『狀態的更新』」；與 190 行「提交保留」（submission retention）、49 行「保留的證據」（retained）共用「保留」一詞，上下文可消歧。 |

### 改善建議
1. （🟡 應修）215 行譯註改寫並對齊 origin 譯名：正文 5 處「執行客戶端 origin／委託（order）到客戶端 origin」統一為 reconciliation.md 現行譯名「執行客戶端來源（execution-client origin）」（或反向：由 corpus 裁決後兩頁同步），譯註改引實際依據。
2. （🟡 應修）flat 譯名列入 glossary 裁決（空倉 vs FLAT 保留）：本頁與 reconciliation.md:35-43 同步收斂；裁決前可在本頁譯註標注與對頁的已知分歧。
3. （🟡 應修）120 行 cell 統一為「工作階段權杖（session token）請求」「不撤銷既有工作階段（session）」或至少補括注，與 109 行及譯註登記一致。
4. （🟢 可選）129 行「結果」可改「結果判定」提升掃讀性；跨頁括注拼寫（acknowledgment/acknowledgement）可於 glossary 收錄時統一。

### 結論
六維全部通過，無 🔴 問題；3 個 🟡 均為術語對齊類（一個附帶譯註事實過時），非正文語義誤導。工單三項重點全數過關：併入段落與新譯銜接乾淨（原樣復用／隨 EN 更新／隨 EN 拆除三類處置與 HEAD 舊譯逐段吻合，`inflight` 變體清零，blockquote 重複拆除，index.md 側待分流小節確實移除且摘要＝EN stub 鏡像，同一概念無雙份完整表述）；命令結果證據分類表語義完整（三分法＋4 列失敗事件表＋5 列終態來源表，原因碼 `ORDER_LIST_DENIED`／`INFLIGHT_TIMEOUT`／`NOT_FOUND_AT_VENUE`／`UNKNOWN` 逐一代碼實證）；13 標題對 EN 骨架 1:1、5 表欄列數與 EN 逐表相同。譯文與 EN 原文（blob `0c447da61f`，與 WT 零 drift）逐節對齊；20 連結＋5 錨點全數解析。可過 gate，建議先修 🟡-1（origin 對齊，涉及跨頁一致性最深）。
