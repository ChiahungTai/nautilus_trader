# Receipt: W1 events 家族 B（6 頁）對帳

- 頁清單：`order_modify_rejected`、`order_pending_cancel`、`order_pending_update`、`order_rejected`、`order_submitted`、`order_triggered`
- ZH 目錄：`ai-analysis/docs-zh/concepts/events/`；EN 目錄：`docs/concepts/events/`
- 對齊區間：`b3fab0b184..55c0e82053`（各頁原檔頭 baseline → EP EN source pin）
- 日期：2026-10-18
- 家族特性落實：全部 vs `b3fab0b184`；與 events/index.md 轉移表及 orders/index.md 語彙對照（見「語彙對照」節）

## 總覽

| 頁 | EN diff | hunks | 節級分類 | zh 動作 |
|---|---|---|---|---|
| order_modify_rejected | +5/−1 | 2 | 正文 B（新段）、欄位 A（EN 連字號） | 新段翻譯；檔頭 |
| order_pending_cancel | +4/−5 | 2 | 正文 C、欄位 A | 全段重譯；檔頭 |
| order_pending_update | +4/−5 | 2 | 正文 C、欄位 A | 全段重譯；檔頭 |
| order_rejected | +12/−7 | 3 | 正文 C、欄位 C、相關指南 B（新增連結） | 全段重譯＋表格兩列改譯＋新連結；導讀改寫＋譯註新增；檔頭 |
| order_submitted | +3/−4 | 1 | 正文 C | 全段重譯；導讀拼法跟隨；檔頭 |
| order_triggered | +2/−2 | 2 | 全頁 A（EN 連字號） | 零內容編輯；僅檔頭 |

節級統計（6 頁合計）：A=3（modify_rejected 欄位、pending_cancel 欄位、pending_update 欄位——後三者為 EN `venue‑assigned` U+2011 連字號正規化，zh 譯文零編輯；triggered 全頁 A）｜B=2（modify_rejected 正文新段、rejected 相關指南新連結）｜C=4（pending_cancel 正文、pending_update 正文、rejected 正文＋欄位、submitted 正文）。

## 逐頁明細

### 1. order_modify_rejected（+5/−1）

| # | hunk | 分類 | 變更 | 處置 |
|---|---|---|---|---|
| 1 | 正文（典型轉移行之後） | B | 新增段落：`SUBMITTED`/`ACCEPTED`/`TRIGGERED`/`PARTIALLY_FILLED` 下駁回保留狀態與條款（含 `OrderUpdated` 已套用的修改）；`PENDING_CANCEL` 下保留待決取消 | 翻譯：「駁回（rejected）會保留委託（order）的狀態與條款，包括已由 `OrderUpdated` 套用過的任何修改；在 `PENDING_CANCEL` 狀態下，則保留待決的取消。」 |
| 2 | 欄位表 `venue_order_id` | A | `venue‑assigned`（U+2011）→ `venue-assigned` | EN 內部排版正規化，譯文不受影響，零編輯 |

B 段翻譯要點：①「條款（terms）」沿 accounting.md:81「請求的條款」先例；②「待決的取消」沿 orders/index.md「尚有修改或取消請求待決」先例（不用「等待中的取消」變體）；③列舉連接詞用「與」（EN "and"，四狀態列舉），末項不省略。

### 2. order_pending_cancel（+4/−5）

| # | hunk | 分類 | 變更 | 處置 |
|---|---|---|---|---|
| 1 | 正文首段 | C | 「represents a `CancelOrder` **command** having been sent」＋獨立「It fires when...」句 → 「records that the system has sent a `CancelOrder` **request** ... and awaits acknowledgement」（fires 句併入首句後刪除） | 全段重譯：「`OrderPendingCancel` 記錄系統已將一個 `CancelOrder` 請求送往交易 venue，且正在等待確認（acknowledgement）。`ExecutionEngine` 會將它套用……」（原「它在系統派送取消請求……時觸發」句隨 EN 刪除） |
| 2 | 欄位表 `venue_order_id` | A | `venue‑assigned` → `venue-assigned` | 零編輯 |

C 段重譯要點：①**命令→請求**（command→request）詞形必須跟隨，殘留「命令」即語義 drift；②EN 已刪「It fires when...」句——譯文若保留舊觸發句即多譯；③`acknowledgement` 英式拼法跟隨原文（glossary 拼法註記），不作 `acknowledgment`「修正」。

### 3. order_pending_update（+4/−5）

與 order_pending_cancel 同構（`ModifyOrder`／修改）：hunk 1 C（同款重譯）、hunk 2 A（零編輯）。要點同上三條；另譯註第二條（account_id 原文一致性瑕疵）EN 未變，保留。

### 4. order_rejected（+12/−7）

| # | hunk | 分類 | 變更 | 處置 |
|---|---|---|---|---|
| 1 | 正文首段＋轉移行 | C | ①事件定義改寫：「代表被 venue 駁回」→「記錄抵達終態 `REJECTED`」；②新增兩條對帳（reconciliation）建立路徑（venue 回報／本機逾時或失蹤委託（order）政策到期）；③轉移行擴充：外部與對帳（reconciliation）路徑也允許 `INITIALIZED`、`ACCEPTED`、`PENDING_UPDATE`、`PENDING_CANCEL`、`TRIGGERED` -> `REJECTED` | 全段重譯（見 zh 正文）；五個額外來源狀態逐一列出 |
| 2 | 欄位表 | C（節級就高：reason／reconciliation 語義變更＋due_post_only 連字號 A 混雜） | `reason`：「被駁回的原因」→「venue 端原因或本機對帳（reconciliation）政策的原因」；`reconciliation`：「是否於對帳期間產生」→「是否由對帳（reconciliation）產生此事件；這不代表 venue 已確認」；`due_post_only` 僅 EN 連字號 | reason／reconciliation 兩列改譯；due_post_only 列逐字核對後零編輯（禁順手重寫） |
| 3 | 相關指南 | B | 新增第三條：Execution policies（`../execution/policies.md#terminal-reconciliation-provenance`） | 譯：「[執行政策（execution policy）](...) — venue 證據與合成的終態政策。」（連結依 corpus 慣例指向 EN 原文） |
| 4 | Example | 無變更 | — | 未動（code sample 逐字核對一致） |
| 5 | 導讀／譯註（zh 專有節） | — | — | 導讀改寫：舊句「它發生在 `SUBMITTED` 之後」已過窄（新 EN 允許五個額外來源狀態），改為「典型時序：`SUBMITTED` 之後」並補對帳（reconciliation）建立路徑摘要；譯註新增一條：轉移擴充與 events/index 轉移表／orders 狀態表的一致性、`reconciliation=true` 不區分 venue 回報或本地政策解析（連到 policies 頁終態對帳（reconciliation）來源表） |

C 段重譯要點（正文）：①事件定義從**來源**（被 venue 駁回）改為**結果狀態**（抵達終態 `REJECTED`）——主詞互換易譯反；②「missing-order policy」的限定詞「失蹤委託（order）」不得漏（沿 policies.md「解決失蹤或逾時的委託（order）」語彙）；③「normally／also」的分級語氣（通常來自 venue；對帳也可以）不可譯成並列。

C 段重譯要點（欄位）：①reason 歸屬二分（venue 端 vs 本機政策）——不是「venue 與本機混合原因」；②reconciliation 否定句「This does not imply venue confirmation」＝「不代表 venue 已確認」（沿 policies.md:26「政策解析不是 venue 確認的……」句式），不得譯成「不代表 venue 接受」；③節級 C 下 due_post_only／account_id 未變列仍逐字核對、零編輯。

### 5. order_submitted（+3/−4）

| # | hunk | 分類 | 變更 | 處置 |
|---|---|---|---|---|
| 1 | 正文首段 | C | 與 pending 兩頁同款：「represents an order having been submitted」＋fires 句 → 「records that the system has sent an order ... and awaits acknowledgement」 | 全段重譯：「`OrderSubmitted` 記錄系統已將一張委託（order）送往交易 venue，且正在等待確認（acknowledgement）。`ExecutionEngine` 將它套用……」 |
| 2 | 導讀（zh 專有節） | — | — | 一致性跟隨：`acknowledgment` → `acknowledgement`（EN 本版為英式拼法；非 EN diff 項，屬拼法註記跟隨） |

### 6. order_triggered（+2/−2）

| # | hunk | 分類 | 變更 | 處置 |
|---|---|---|---|---|
| 1 | 正文首段 | A | `limit‑style`（U+2011）→ `limit-style` | 零編輯 |
| 2 | 欄位表 `venue_order_id` | A | `venue‑assigned` → `venue-assigned` | 零編輯 |

本頁僅 EN 連字號正規化，zh 譯文語義零影響；唯一編輯＝檔頭。

## 語彙對照（spawn 要求：events/index 轉移表＋orders/index 語彙）

- events/index.md 轉移表（zh 已對齊 `55c0e82053`）：`OrderRejected` 列維持「Submitted -> Rejected」主要轉移——與本批 rejected 頁擴充句**不衝突**：index 表前的說明句「部分成交（fill）、外部與已觸發的委託（order）還支援額外轉移，詳見完整的委託（order）狀態流」涵蓋外部／對帳（reconciliation）擴充（已寫入 rejected 譯註）。其餘五頁的 index 列（PendingUpdate/PendingCancel＝Accepted -> PendingX；ModifyRejected＝PendingUpdate -> 先前狀態；Submitted＝Initialized/Released -> Submitted；Triggered＝Accepted -> Triggered）與各頁「典型轉移」行一致，零調整。
- orders/index.md 語彙沿用：終態（terminal）、失蹤（missing）、待決（pending）、駁回（rejected）／拒絕（denied）分流、「`REJECTED` 已進入終態：駁回（rejected）。`reconciliation` 與 `reason` 提供可取得的來源（provenance）資訊」——rejected 頁新譯文與此狀態表逐詞相容。
- execution/policies.md 語彙沿用：「本機逾時或失蹤委託（order）政策」（對應 local timeout / missing-order policy）、「合成的終態政策」（synthetic terminal policies）、「終態對帳（reconciliation）來源」（terminal reconciliation provenance 錨點，execution/index.md:346 同款連結）、「明確的 venue 駁回」（explicit venue rejection，對齊「明確的 venue 狀態回報」句式）。

## 新術語待辦（禁自改 glossary）

- 「執行政策（execution policy）」：rejected 頁相關指南新連結文字。沿 orders/index.md:141 既有先例（該頁亦括注）；glossary 未收——建議收錄或裁決為自然化，後續批次統一。
- 「條款（terms）」：modify_rejected 新段「狀態與條款」。沿 accounting.md:81「請求的條款」先例；plain word 非 jargon，不建議入表（記此備查）。

## 待分流清單

無——EN 區間內無內容移往他頁（rejected 頁新增的 policies 連結為新增引用，非內容搬移）。

## 未涵蓋變更＝零聲明

**未涵蓋變更＝零**：6 頁 × 全部 hunks（2+2+2+3+1+2＝12 hunks）全數處置（見逐頁明細）；各頁 Example 節、未列欄位、zh 專有節非本次維護目標者皆於區間內零語義變更。

## 檔頭更新（6 頁同款）

`最後對齊` `b3fab0b184` → `55c0e82053`，追加 `· EN blob: <sha>`：

| 頁 | EN blob @ `55c0e82053` |
|---|---|
| order_modify_rejected | `658321c376fb8596cb41100c2c98b0658741e9c3` |
| order_pending_cancel | `18b2b651531bf1b1ea8e95a1d40dc13de09e9b50` |
| order_pending_update | `83a3bc9081e620361d15d69df6b30cc32b749df7` |
| order_rejected | `3d7ee32b5e117bb54bb0434ad25a61bc3971999b` |
| order_submitted | `e74ed93264f31b831dcd913bb624373717b7874d` |
| order_triggered | `3f82a8affe111fa6037f8f1b93e39172ee527018` |

## 驗證輸出節錄

命令（模板指定，未跑 `--drift --en-ref`——dirty tree fail-closed 為設計行為）：

```
uv run --project python --no-sync python ai-analysis/scripts/link_check.py   → exit 0
uv run --project python --no-sync python ai-analysis/scripts/term_gate.py    → exit 0
```

尾行（最終輪，2026-10-18）：

```
[OK] link_check: 1979 link(s) all resolve
[OK] term_gate: 330 strict B-pairs, 0 bare occurrences
```

過程記錄（歸因用）：

- 第 1 輪：link_check exit 1（`order_updated.md -> .../order_fill_voided` 缺 `.md`）＋term_gate exit 1（order_updated.md 2 個裸 B 詞）——**皆非本批 6 頁**，屬並行 session 對 order_updated.md 的在途變更（HEAD 版無 `毛額` 內容，可證為工作樹新增）；該 worker 隨後自癒。
- 第 2 輪：link_check 全綠（1980 links）；term_gate exit 1（`concepts/data/quote_tick.md` 2 個裸 B 詞）——**非本批頁**，data 家族並行在途；亦隨後自癒。
- 最終輪（上表尾行）：雙 gate exit 0。
- 本批 6 頁在每一輪輸出中均為 0 findings（findings 清單只出現 order_updated.md／quote_tick.md）。

## 並行變更聲明

工作期間工作樹存在大量其他未提交修改（data 家族、instruments、`account_state`、`order_filled`、`order_updated`、position 三頁等）——其他 W1 並行 session 在途。gate 計數差異（link_check 1979 → 1980 → 1979）先歸因再解讀：連結總數隨並行編輯移動，非本批頁貢獻。本 receipt 僅覆蓋上列 6 頁＋本檔。
