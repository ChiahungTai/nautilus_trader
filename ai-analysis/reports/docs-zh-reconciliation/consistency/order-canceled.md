# consistency 六維單檔檢查：concepts/events/order_canceled.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_canceled.md` | **評分**: 93/100

檢查基準：全文完整讀取（50 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_canceled.md`（41 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+18/−9，與 wave-plan 底冊一致）逐 hunk 核對；W1 events-A 批 receipt（`receipts/w1-events-a.md`）order_canceled 列（A=1/B=4/C=2）逐項獨立複核（未抄 receipt 結論）；欄位表 4 列逐 cell 程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行；譯註宣稱對 crates/（re-close 路徑）、execution/policies.md（終態對帳來源表）取證；跨頁對照 events/index.md 轉移表與 orders/index.md。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `18840224a1184efa438e7776226a789f8a6f5b8e`：`git hash-object docs/concepts/events/order_canceled.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——working tree＝對齊 ref＝宣稱 hash 三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**0 單格溢出**（本頁表格全欄對齊，事件家族中最乾淨）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 10 條）；`term_gate.py` 330 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 首段 C（終態語義＋對帳來源句） | PASS | EN diff 確認舊句 "records a confirmed cancellation" → 新句 "records an order reaching the terminal `CANCELED` state"＋新增 "Reconciliation can create it from a venue report or from a local timeout or missing-order policy"；ZH 13 行「記錄委託（order）進入終態 `CANCELED`」＋「可以依 venue 回報建立它，也可以依本地逾時或失蹤委託（order）政策建立」雙句俱在，無舊「已確認的取消」殘留 |
| 2 | 轉移清單擴增 | PASS | ZH 15 行＝典型轉移 `PENDING_CANCEL`／`ACCEPTED` -> `CANCELED`＋外部與恢復路徑七狀態（`INITIALIZED`、`EMULATED`、`RELEASED`、`SUBMITTED`、`PENDING_UPDATE`、`TRIGGERED`、`PARTIALLY_FILLED`）逐字同 EN 9-10 行；斜線密合形 `PENDING_CANCEL`／`ACCEPTED` 鏡像 EN 新密合形（舊 EN 有空格） |
| 3 | re-close 段 B | PASS | ZH 17 行「重新結案（re-close）可以在委託（order）已取消的狀態下附加另一個 `CANCELED`」＝EN "A re-close can append `CANCELED` while the order is already canceled"；條件句「當一筆遲到的成交（fill）在…先前的取消之後抵達時」語序正確 |
| 4 | 欄位表 reason 新列＋reconciliation 說明改寫 | PASS | ZH 27 行「`reason`｜`str` 或 `None`｜`None`｜venue 提供的取消原因。」＝EN 新列；28 行「事件是否由對帳（reconciliation）產生。這不代表 venue 已確認。」＝EN "If reconciliation generated the event. This does not imply venue confirmation." 雙句制同步 |
| 5 | 相關指南＋1 連結 B | PASS | 43 行[執行政策]連結帶 `#terminal-reconciliation-provenance` 錨點（corpus link_check 驗證存在）；描述「venue 證據與合成的終態政策」＝EN "Venue evidence and synthetic terminal policies" |

**碼源／跨頁取證**：

- re-close 語義：`crates/model/src/orders/mod.rs:901-910`——`is_reclose_after_fill = self.status == OrderStatus::Canceled && matches!(event, OrderEventAny::Canceled(_))` 且上次 `Canceled` 之後存在 `Filled`（`take_while(...).any(...)` 反向掃描），`new_status` 維持 `Canceled`——「已取消狀態下再附加 `CANCELED`」與碼一致；譯註 3 所指 `CancelAction::RecloseAfterFill` 亦實存（`crates/adapters/betfair/src/execution.rs:3867`）。
- 終態對帳來源：`execution/policies.md` ZH 196 行「在途（in-flight）重試耗盡→`OrderCanceled`，`reconciliation=true`，`reason=None`」、198 行「全歷史（full-history）…失蹤→同」、208 行「`OrderCanceled.reason` 可承載 venue 回報的取消原因，但兩條合成的對帳（reconciliation）路徑讓它保持未設」——譯註 4 的交叉引證全部成立；「失蹤」用詞與 policies 頁同形。
- events/index.md:71 轉移表列 `PendingCancel/Accepted -> Canceled`＋`on_order_canceled`——與本頁 15 行互證一致。

### 1. 自洽性 ✅

- 「重新結案（re-close）」首現括注（17 行）＋譯註 3 展開，頁內單一譯名；與 order_updated.md「以 `FILLED` 結案」构成 events 家族「結案」語義場，無第二說法。
- 「取消被確認／已成功確認」（導讀 9 行）vs「這不代表 venue 已確認」（28 行）：前者描述事件本身語義（venue 回報路徑）、後者是 reconciliation 欄位的限定——與 EN "confirmed cancellation"（舊）已刪、新 EN 首句改終態語義後，導讀「取消被確認後」的「確認」指 venue 路徑，與 28 行不衝突（兩種建立路徑在 13 行並列）。
- 譯註 2 與 order_cancel_rejected.md 分工宣稱：該頁存在且承擔「請求被駁回」語境（corpus 語彙對照組），分工成立。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：15 行七狀態外部/恢復路徑 vs events/index.md 轉移表——轉移表僅列 `PendingCancel/Accepted -> Canceled` 主要轉移，兩頁各自宣稱非窮盡（index 頁「還支援額外轉移」），本頁「外部與恢復路徑也允許…」正是補充面，互補而非矛盾。
- 28 行「不代表 venue 已確認」vs policies.md:26「政策解析不是 venue 確認的駁回（rejected）或取消」——同源警示（譯註 4 宣稱核實），零矛盾。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（11）、Fields→欄位（19）、Example→範例（30）、Related guides→相關指南（39）。re-close 段落位置＝EN（轉移句之後、Fields 之前）。
- ZH 增設節位置與 sibling 事件頁模板一致：導讀（7）、正文（11）、譯註（45，倒數第二 H2）；相關指南 3 條 1:1（41-43 行，含新 policies 連結居尾＝EN 版序）。

### 4. 自包含 ✅

- 10 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 3 條——`events/index.md#common-python-order-event-fields`（21 行）、`execution/policies.md#terminal-reconciliation-provenance`（43、50 行）——錨點皆存在於 EN 目標頁標題集。
- 檔頭 `../../../glossary.md`、`../../../README.md` 實存；正文 EN 全路徑慣例貫徹；對外 URL 0 條；code block 自包含。

### 5. 精準度 ✅

- 欄位表 4/4 列欄位名、型別、必填/預設與 EN 逐列對應；表格欄寬零溢出（程式量測）。
- 數字/列舉：七狀態清單逐字；`PENDING_CANCEL`／`ACCEPTED` 密合斜線鏡像 EN。
- 譯註宣稱逐條核實：①「若已知」與取消先於 venue 確認的場景解說＝欄位表＋EN 語境支撐；②OrderCancelRejected 分工＝該頁在場；③re-close 譯法＋Rust 路徑＝碼源雙證（mod.rs:901＋betfair:3867）＋glossary 未收錄屬實（全文 0 命中）；④policies 交叉引證＝該頁 196/198/208 行逐項吻合。四條全真。

### 6. Signal/Noise ✅

- High Signal 充分：終態語義、七狀態外部/恢復路徑、re-close（遲到成交後再結案）、reason 欄位的 venue-only 語義＋合成路徑不設值、reconciliation 欄位≠venue 確認——皆為行為契約層知識。
- Low Noise 控制良好：譯註 4 條皆可稽核且各有獨立證據；無重複解釋、無 v1 殘留句構。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（跨頁） | 13、47（vs order_updated.md:13） | 同一 EN 短語 "local order emulator"（泛稱）兩頁兩形：本頁「本地 `OrderEmulator`」（類別名反引號）、order_updated.md「本地 order emulator」（泛稱英文）。分屬 events-A／events-C 兩批的批次級變體；語義均可辨，登記 corpus 層調和項。 |
| 🟢 | 精準（譯註歸屬） | 49 | 譯註 3 將 Rust 路徑指向 `CancelAction::RecloseAfterFill`（betfair adapter 專屬決策 enum）；核心狀態機的對應實作在 `crates/model/src/orders/mod.rs:901-910`（`is_reclose_after_fill`）。宣稱本身真（該路徑實存），唯核心取證點更宜指向 model 層——供後續引用者參考，非缺陷。 |

### 改善建議

1. （🟢 登記）"local order emulator" 譯形（類別名 vs 泛稱）登記 corpus 層調和項，與 events 家族一併裁決；本頁不動。
2. （🟢 可選）譯註 3 補 `crates/model/src/orders/mod.rs:901` 核心取證（`is_reclose_after_fill`），使碼源引證與 adapter enum 並列。

### 結論

六維全數通過、精準度乾淨（表格零溢出）；無 🔴、無頁內 🟡、2 🟢（跨頁譯形變體＋譯註取證歸屬建議）。對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 五項全 PASS——終態語義改寫、七狀態擴增、re-close 新段、reason/reconciliation 欄位、policies 連結全部落地，且 re-close 與終態來源兩處譯註獨立碼源/跨頁取證成立。可過 gate（本抽樣七頁中品質最高）。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
