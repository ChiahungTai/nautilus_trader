# Receipt：concepts/execution/policies.md（W2a 新頁翻譯＋index 待分流搬移）

> 工單：docs-zh 新頁翻譯——execution/policies（W2a／execution family）· 2026-10-17
> 性質：新頁（EN `docs/concepts/execution/policies.md`@`55c0e82053` 為 W0 後新增頁，無 diff 分類面）；工作樹與 `55c0e82053` 零 drift（`git diff --stat 55c0e82053 -- <en>` 空輸出）
> 譯文：`ai-analysis/docs-zh/concepts/execution/policies.md` · 檔頭 `最後對齊 55c0e82053` ＋ `EN blob: 0c447da61f80f9422163f8104846f6d9ccf2fbae`（＝`git rev-parse 55c0e82053:docs/concepts/execution/policies.md`）· 無 W0 註記行

## 1. 節覆蓋表（EN 全節 → 已譯）

EN 13 個標題全數譯出（zh 另加 corpus 慣例三節：導讀／正文／譯註）；5 個 admonition、5 張表（7＋3＋4＋7＋5 行）逐欄對譯；數字／代碼／API 名逐字核對（`INFLIGHT_TIMEOUT`、`NOT_FOUND_AT_VENUE`、`UNKNOWN`、`ORDER_LIST_DENIED`、`SubmissionRecoveryPolicy::ResolveLocally`／`RetainUnresolved`、`generate_missing_orders`、`OrderCore::apply`、五步編號清單等）。

| # | EN 節 | 譯法 |
|---|---|---|
| 1 | # Execution Policies（導言＋兩條 See） | 新譯；venue 首現括注「（交易場所）」 |
| 2 | ## Policy summary | 新譯；7 行邊界表逐格對譯 |
| 3 | ## Order state | 新譯；「事件溯源（event sourcing）」等依 glossary |
| 4 | ### Ordering | 新譯；runner／channel／kernel 依 A 類保留 |
| 5 | ### Duplicate application | 新譯；`event_id` 非通用去重鍵、價格重述、作廢（void）四 bullet＋證據依賴段 |
| 6 | ## Command outcomes（骨架＋AC 併入） | 證據分類表／失敗事件表／未知結果 warning／在途三狀態復用 index rc7 前譯文去重併入（見 §2）；其餘（資格不符、派發記錄、批次回應）新譯 |
| 7 | ### Delivery and retry limits ＋ #### Safety test | 新譯；安全性三條件、session token 豁免、7 行重複效果表、conformance warning |
| 8 | #### Outcome | 新譯；安全重試 vs 結果不明分離 |
| 9 | ## Persistence before transport | 新譯；五步順序、Redis/PostgreSQL 非同步、持久化缺口 warning |
| 10 | ## Reconciliation authority | 新譯；三階段回報、strategy 啟動屏障、部位（position）回報即曝險（exposure）info 區塊、外部委託（external order） |
| 11 | ### Terminal reconciliation provenance | 新譯；5 行證據路徑表、`submission_recovery_policy`、兩 warning、`OrderCanceled.reason` 段 |
| 12 | ## Related guides | 新譯；7 條連結連 EN 原文（corpus 慣例） |
| 13 | （zh 專屬）導讀／譯註 | 導讀摘要＋譯註 3 條（併入出處、新術語、連結慣例） |

統計：EN 新增節＝全頁 13 節皆新譯；AC 指定復用舊譯四塊全數併入「命令結果」節；無略過、無待分流遺留。

## 2. index.md 待分流搬移處置（AC）

index.md 頁尾「## 待分流（policies/reconciliation 譯文完成後搬移）」小節內容塊逐項處置：

| 內容塊 | 處置 |
|---|---|
| 證據分類表（3 行） | 併入 policies「命令結果」表；列 2「確定的結果」→「確定的 venue 結果」（新 EN 措辭）、列 3 結果欄改「保持在途（in flight），等待串流更新、輪詢、查詢或對帳（reconciliation）判定」（新 EN 措辭；舊「不虛構駁回」語義已由節內他段承載） |
| 失敗事件表（4 行） | 原樣併入（EN 內容逐字相同） |
| 兩條 EN blockquote＋中譯（modify/cancel 準備、批次整體失敗） | 併入為 policies 正文兩段（新 EN 將 blockquote 平文化；譯文跟隨，主詞 Nautilus→NautilusTrader） |
| `:::note[未知的 live 結果]` | 併入為 `:::warning[未知的 live 結果]`（新 EN 改 note→warning 且僅保留首段——舊第二段「在途檢查於重試上限後套用終態事件」語義已在新 EN 的證據表列 3＋終態來源節承載，屬去重） |
| 在途（inflight）三狀態 | 併入；括注拼法跟隨新 EN「in-flight」 |
| 「live 對帳如何監控…見 runtime 檢查」連結行 | 不搬入 policies 該位置（新 EN 該處無此行）；其資訊由兩處既有指涉承載——index 正文 stub（「持續對帳（reconciliation）程序見 runtime 檢查」）與 policies 終態來源節尾「見 runtime 檢查」行，零資訊損失 |

小節刪除判定：全部內容歸位（上表最末行為單一連結句、非 reconciliation 段落，且目標指涉已存在於兩頁現行正文）→ **整節刪除**（index.md −46 行），無殘段保留。index.md 同步更新三處指涉：檔頭 W0/Pilot 註記行（「待分流段見頁尾」→「rc7 前命令結果譯文已併入 policies 譯文頁」）、「命令結果」節內 blockquote 譯註、譯註區待分流條目（改為已併入聲明，連 EN policies 頁）。

## 3. 新術語待辦（glossary 未收；首現已括注，禁自改 glossary）

| 術語 | 譯名 | 備註 |
|---|---|---|
| restatement / price restatement | 重述（restatement）／價格重述 | index.md 既有用法（價格重述（price restatement））先行一致 |
| session token | 工作階段權杖（session token） | 安全測試豁免語境 |
| flat（position/report） | 空倉（flat） | 對帳（reconciliation）部位（position）回報語境 |
| barrier（strategy-start barrier） | 屏障（barrier） | 恢復語境 |
| full-history order | 全歷史（full-history）委託（order） | 終態來源表語境 |
| fill window | 成交（fill）窗口 | 部位（position）回報權威性語境 |
| process-local / in-process | 行程內（process-local）／行程內（in-process） | 派發記錄／持久化語境 |
| origin（execution-client origin） | 保留原文 origin | 依 reconciliation 頁 W0 TODO 行既有慣例 |
| safety test | 安全測試 | 小節標題層級，正文自然化 |

## 4. 未涵蓋變更

**零**。本頁為新頁全譯；EN 13 節、5 表、5 admonition、全部連結與代碼識別字皆已覆蓋；index.md 僅動待分流小節與其三處註記指涉；README 僅動 policies 行。工單外檔案未動（algorithms.md 的 working tree 變更屬並行工單，見 §6）。

## 5. 驗證節錄（2026-10-17）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1697 link(s) all resolve`，exit=0（corpus 全綠；Pilot 時 1671，增量含本頁 23 條相對連結與並行 algorithms 變更）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → `[OK] term_gate: 256 strict B-pairs, 0 bare occurrences`，exit=0。本頁 0 findings（corpus 全綠——Pilot receipt 記錄的 algorithms／reconciliation 7 筆預存 findings 已不存在，歸因＝該等頁面後續波次處理，非本工單）。
- 結構核對：`rg "^#{1,4} "` 對照 `git show 55c0e82053:…`——EN 13 標題全對應；表行 36（＝7+3+4+7+5 資料行＋表頭分隔）、admonition 10 行（5 開＋5 閉）與 EN 一致。
- 硬 gate `--drift --en-ref 55c0e82053` 未跑（工作樹 dirty——本工單與並行工單產物未提交，fail-closed 為設計行為）；提交後由主 session 統一驗。

## 6. 並行變更聲明

工作期間 working tree 另有：`ai-analysis/docs-zh/concepts/execution/algorithms.md` 修改（+28/−20，未提交）與新receipt `receipts/execution-algorithms.md`——屬 W2a algorithms 工單並行產物，本工單未觸碰。gate 計數解讀：link_check 1697 與 term_gate 256 對（0 findings）皆為含並行變更後的 corpus 總值；本頁隔離判定＝term_gate 總 findings 0 ⇒ 本頁 0。
