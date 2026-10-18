# consistency 六維單檔檢查：concepts/events/order_rejected.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_rejected.md` | **評分**: 94/100

檢查基準：全文完整讀取（45 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_rejected.md`（38 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+12/−7，與 receipt 宣稱一致）逐 hunk 核對；W1 events-B 批 receipt（`receipts/w1-events-b.md`）order_rejected 明細（hunk1 正文 C＋五狀態擴充、hunk2 欄位 C、hunk3 相關指南 B、導讀/譯註維護）與 C 段重譯要點（主詞互換／失蹤委託限定詞／normally-also 分級語氣）逐項獨立複核（未抄 receipt 結論）；欄位表 4 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 execution/index.md（:358 due_post_only）、execution/policies.md（終態對帳來源）、orders/index.md（狀態表）取證；跨頁對照 events/index.md 轉移表（:64）與「額外轉移」涵蓋句。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `3d7ee32b5e117bb54bb0434ad25a61bc3971999b`（同行式）：`git hash-object docs/concepts/events/order_rejected.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，2 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**1 單格溢出**（24 行 col3 85>69，cosmetic）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中；舊定義「被 venue 駁回的代表事件」句式掃描 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 10 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | hunk1 正文 C：定義從來源（被 venue 駁回）改為結果狀態（抵達終態 `REJECTED`）；新增兩條對帳建立路徑；轉移行擴充五個額外來源狀態 | PASS | ZH 12 行「記錄一張委託（order）**抵達終態 `REJECTED`**」＝EN "records an order reaching the terminal `REJECTED` state"（主詞互換正確未譯反）；「它**通常**來自明確的 venue 駁回（rejection）；對帳（reconciliation）**也可以**從 venue 回報建立它，或在本機逾時或失蹤委託（order）政策到期後建立它」＝EN "normally…can also…" 分級語氣保留；14 行五狀態 `INITIALIZED`、`ACCEPTED`、`PENDING_UPDATE`、`PENDING_CANCEL` 或 `TRIGGERED` 逐一列出＝EN 8-9 行 |
| 2 | hunk2 欄位 C：`reason` 二分歸屬＋`reconciliation` 否定句；`due_post_only` 逐字核對零編輯 | PASS | ZH 23 行「venue 端原因，或本機對帳（reconciliation）政策的原因」＝EN "The venue reason or local reconciliation policy reason"（二分非混合）；25 行「是否由對帳（reconciliation）產生此事件；**這不代表 venue 已確認**」＝EN "If reconciliation generated the event. This does not imply venue confirmation."（否定句未弱化，同 order_canceled.md:28 雙句制）；24 行 due_post_only 列與 EN 逐字核對 |
| 3 | hunk3 相關指南 B：policies 新連結 | PASS | ZH 40 行「[執行政策（execution policy）](…policies.md#terminal-reconciliation-provenance) — venue 證據與合成的終態政策」＝EN 第三條；錨點存在（corpus link_check） |
| 4 | 導讀改寫＋譯註新增（轉移擴充一致性） | PASS | 導讀 8 行「典型時序：`SUBMITTED` 之後」＋對帳路徑摘要＝receipt 處置（舊「發生在 SUBMITTED 之後」已收窄為典型時序）；譯註 2 五狀態擴充＋「`reconciliation` 為 `true` 只表示事件由對帳產生，不區分 venue 回報或本地政策解析」與 policies 頁終態來源表宣稱互證 |

**跨頁取證**：

- 譯註 1 due_post_only 語義：execution/index.md:358「只有當 venue 證據證明 post-only 委託（order）會交叉或立即撮合時，`OrderRejected.due_post_only` 才為 `true`。其他 venue 駁回（rejection）則保持 `false`」——逐字吻合（譯註宣稱成立）。
- events/index.md:64 轉移表列 `Submitted -> Rejected`＋:73 後「部分成交（fill）、外部與已觸發的委託（order）還支援額外轉移」涵蓋句——與本頁 14 行五狀態擴充互補不矛盾（譯註 2 明示此關係）。
- orders/index.md 狀態表「`REJECTED` 已進入終態：駁回（rejected）」詞形相容。

### 1. 自洽性 ✅

- 「駁回（rejected）」＝venue 端語境貫穿；與 order_denied.md「拒絕（denied）＝本地」分工在導讀與譯註 1（隱含）兩處明示。
- 五狀態清單正文（14 行）與譯註 2 完全同序同形。

### 2. 矛盾性 ✅

- 頁內無矛盾；「這不代表 venue 已確認」（25 行）與 policies.md「政策解析不是 venue 確認的…」同源警示；轉移表（主要轉移）與本頁（擴充面）互補關係已在譯註 2 顯性化。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；相關指南 3 條 1:1（新連結居尾＝EN 版序，同 order_canceled.md 模式）。

### 4. 自包含 ✅

- 10 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 `events/index.md#common-python-order-event-fields`（18 行）、`execution/policies.md#terminal-reconciliation-provenance`（40、45 行）皆存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 4/4 列與 EN 逐列對應（程式比對 col0 簽名全等）；`due_post_only` 說明「是否因 post-only 委託（order）本會立即以 taker 身分成交（fill）而遭駁回（rejected）」＝EN "If rejected because it was post-only and would execute immediately as a taker"。
- 「missing-order policy」限定詞「失蹤委託（order）」未漏（12 行）；「explicit venue rejection」＝「明確的 venue 駁回（rejection）」。

### 6. Signal/Noise ✅

- High Signal：終態語義＋三種建立路徑、五狀態擴充、reason 二分歸屬、reconciliation≠venue 確認、due_post_only 證據條件。
- Low Noise：譯註 2 條皆有跨頁取證（execution:358／policies 錨點）；無重複解釋。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準（表格欄寬） | 24 | col3 顯示寬 85>69（`due_post_only` 說明欄）——CJK 顯示寬度溢出，cosmetic；內容與 EN 一致。 |

### 改善建議

1. （🟢 可選）24 行說明欄寬對齊（cosmetic，需全表重排）。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 四項全 PASS——終態定義主詞互換、五狀態擴增、欄位二分/否定句、policies 連結全部落地，且 due_post_only 與 policies 兩處譯註跨頁取證逐字成立（events-B 批 C 類難度最高頁，落地乾淨）。無 🔴、無 🟡、1 🟢（欄寬 cosmetic）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
