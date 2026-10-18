# consistency 六維單檔檢查：concepts/events/order_released.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_released.md` | **評分**: 90/100

檢查基準：全文完整讀取（43 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_released.md`（32 行）；本頁無對帳 receipt（不在 W1 events-A/B/C 批）——對齊狀態以 blob 三方對比機械求值：`git hash-object`（worktree `f9aa321d1c1afaf8b0c1dcc0979346b0f436950e`）＝`git ls-tree 55c0e82053`＝`git ls-tree b3fab0b184` 同值，且 `git diff b3fab0b184..55c0e82053 -- <en>` 空輸出（EN 檔最後變更 `fab97ca724`，為兩 ref 共同祖先）——內容層面零 drift；orders-emulated consistency 報告（2026-10-18）跨頁 🟡（本頁 :8 導讀、:42 譯註舊「再走一次風控」語義）複掃驗證；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 orders/emulated.md（:67-68 警示、:92 重建）與 order_emulated.md（:36）取證；跨頁對照 events/index.md 轉移表（:61）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- **檔頭缺口**：無 `EN blob:` 行、`最後對齊` 停在 `b3fab0b184`（corpus 67 頁主流已 stamp `55c0e82053`＋blob）。
- **內容等值證據**：EN worktree hash `f9aa321d1c1afaf8b0c1dcc0979346b0f436950e`＝blob@`55c0e82053`＝blob@`b3fab0b184`（三方逐字相同）；`git diff b3fab0b184..55c0e82053` 對該路徑零變更——**檔頭 ref 停舊不構成內容 drift**，ZH 譯文對照的 EN 即當前 EN。
- code block：1/1（python handler 片段，4 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**1 單格溢出**（22 行 col3 50>41，cosmetic）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中；舊語義掃描（`rg '再風控|再走一次風控' ai-analysis/docs-zh/concepts/`）本頁 0 命中（:8/:42 均為修正後「不重經風控引擎」語義）。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### 跨頁 🟡 修復複核（orders-emulated 報告遗留項）

orders-emulated consistency 報告曾列本頁 `:8` 導讀「釋出（release）委託（order），**再走一次風控與提交**」與 `:42` 譯註「交回正常執行路徑（**再風控** -> `ExecutionEngine`）」持舊版「釋出後重經風控」語義、與重對帳後 orders/emulated.md 新警示矛盾（🟡 待分流）。**本輪複核＝已修**：

- `git log` 顯示本頁最後變更 commit `808d47f8c6`（2026-10-18「W2a tail + W2b batches 5-9: reconcile 31 pages」），修正發生於該批。
- 當前 `:8` 導讀＝「路由至執行演算法（execution algorithm）或 `ExecutionEngine`，**不重經風控引擎（risk engine）**」、`:42` 譯註同款語義——與 orders/emulated.md:67-68 警示（「直接釋出的委託會送往 `ExecutionEngine`，不經過 `RiskEngine` 的命令檢查…執行演算法的 `submit_order` 則會將其提交送經風控引擎」）逐點一致。舊語義 rg 全 corpus 0 殘留（僅 orders/emulated.md:164 變更記錄描述，宣示性）。

### R5 獨立對照（EN 全文逐節）

| # | EN 節 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 正文（records that the `OrderEmulator` has released an order after its trigger condition was met；emulator applies/updates/publishes before routing onward） | PASS | ZH 12 行「記錄 `OrderEmulator` 在委託（order）的觸發條件滿足後，將它釋出（release）。emulator 會將此事件套用…更新 `Cache`，並在 `MessageBus` 上發布，**然後才把委託（order）繼續路由下去**」——before routing 語序正確 |
| 2 | 典型轉移＋handler | PASS | ZH 14 行「`EMULATED` -> `RELEASED`。處理器（handler）：`on_order_released`」＝EN 逐字；與 events/index.md:61（`Emulated -> Released`）互證 |
| 3 | Fields（`released_price` 單列） | PASS | ZH 22 行「讓委託（order）從 emulator 釋出（release）的價格。」＝EN "The price which released the order from the emulator."；型別 `Price`／必填逐字 |
| 4 | Example／Related guides | PASS | code block 逐位元組相同；相關指南 2 條 1:1（Events／Emulated orders，描述「本地 emulation 生命週期」＝EN "The local emulation lifecycle"） |

**譯註取證**：

- 譯註 1「釋出（release）…與資源釋放的『釋放』無關」＝glossary.md:201「release｜釋出（release）（emulation 釋出…語境；資源釋放為「釋放」）」——詞對宣稱成立。
- 譯註 2「`released_price` 是讓觸發條件成立的市場價格；轉換後的 `MARKET`／`LIMIT` 委託另經一個新的 `OrderInitialized` 種子事件建立」——後半與 orders/emulated.md:92（另一個 `OrderInitialized` 事件轉換）互證成立。

### 1. 自洽性 ✅

- 「釋出（release）」譯名貫穿導讀/正文/欄位/譯註，與 glossary 及 order_emulated.md／orders/emulated.md 一致。
- 導讀（:8）與譯註（:42）的釋出後路徑語義同形（不重經風控引擎）。

### 2. 矛盾性 ✅

- 頁內無矛盾；:8/:42 語義與 orders/emulated.md:67-68 警示三方一致（舊矛盾已清，見修復複核節）；「交易前風控不保證」意涵與 emulated 家族敘述同向。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；ZH 增設節（導讀、譯註）位置＝sibling 模板。

### 4. 自包含 ✅

- 8 條連結程式全驗（corpus link_check 1986/1986）：`events/index.md#common-python-order-event-fields`（18 行）錨點存在；orders/emulated.md 連結實存；對外 URL 0 條。

### 5. 精準度 ✅

- 正文三動作＋路由時序（發布後才路由）＝EN 語序；`released_price` 欄位說明語義正確。
- 「典型轉移」狀態代碼逐字。

### 6. Signal/Noise ✅

- High Signal：釋出語義（交回執行路徑）、不重經風控引擎的交易前風控警示、`released_price` 語義、與 `OrderInitialized` 重建的銜接（譯註 2）。
- Low Noise：譯註 2 條皆有 glossary／跨頁取證。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 對齊宣稱（檔頭） | 3 | 檔頭缺 `EN blob:` 行、`最後對齊` 停 `b3fab0b184`——不符 corpus 67 頁 `55c0e82053`＋blob 慣例。內容層面零 drift（blob 三方等值機械證明），故為 metadata 缺口非內容錯誤；補寫檔頭即除（零內容編輯）。 |
| 🟢 | 自洽（譯形） | 38 | 相關指南連結文字 `Emulated orders` 未中譯，同頁導讀（:8）同目標用「Emulated 委託（order）」——同頁兩形（order_emulated.md:32 同款）；登記 corpus 層調和項。 |
| 🟢 | 精準（表格欄寬） | 22 | col3 顯示寬 50>41——CJK 顯示寬度溢出，cosmetic。 |

### 改善建議

1. （🟡）檔頭補寫：`最後對齊 55c0e82053`＋`EN blob: f9aa321d1c1afaf8b0c1dcc0979346b0f436950e`（值已機械求值，零內容變更）。
2. （🟢 登記）`Emulated orders` 連結文字譯形與導讀調和，corpus 層一併裁決。
3. （🟢 可選）22 行欄寬對齊（cosmetic）。

### 結論

六維全數通過、內容層面對 EN 當前版零 drift（blob 三方等值）；code block 1/1 逐位元組相同；corpus 雙 gate 全綠（本頁 0 findings）；orders-emulated 報告遗留的 :8/:42 舊「再走一次風控」語義已於 `808d47f8c6` 修正，本輪 rg 複掃零殘留。無 🔴、1 🟡（檔頭 metadata 缺口，可零內容修復）、2 🟢（連結文字譯形＋欄寬 cosmetic）。可過 gate（檔頭補寫後即全清）。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
