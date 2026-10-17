# consistency 六維單檔檢查：execution/reconciliation.md

- ZH 頁：`ai-analysis/docs-zh/concepts/execution/reconciliation.md`（736 行，全文完整讀取，非僅 diff）
- EN 對照：`docs/concepts/execution/reconciliation.md`（1012 行）
- 對齊基準：檔頭 `55c0e82053`／EN blob `7b168bfa09796cd69f9f798520860ab568dce7ec`
- 檢查日期：2026-10-17 · 聚焦 W2a 全頁重對齊後的三個風險面：併入節（對帳回報節族）與主體的去重銜接、五個情境節與正文規則的一致、與 policies.md（命令結果／終態來源）的分工邊界

## 總評

**93 / 100 — Gate PASS（0 🔴 / 3 🟡 / 4 🟢）**

W2a 重對齊品質高：62 個 EN 標題一一映射、90 個反引號識別字（config 鍵／事件／欄位／enum）逐字零缺漏、兩個 mermaid 區塊與 EN byte-identical、全部相對路徑與錨點存在、blob hash 與對齊 commit 實算吻合。核心規則面（部位回報權威裁決、mass-status 歷史合約、fill adjustment、bounded history、runtime checks、提交恢復）經逐節交叉比對未發現任何矛盾陳述，表格與正文互斥完備。3 個 🟡 全部是跨頁詞形／glossary 形態偏差（其中兩項修復點在 policies.md 側），無誤導性內容。

## 0. 對齊宣稱機械驗證（前置）

- `git hash-object docs/concepts/execution/reconciliation.md` = `7b168bfa09796cd69f9f798520860ab568dce7ec`，等於檔頭宣稱，且等於 `git rev-parse 55c0e82053:docs/concepts/execution/reconciliation.md`——工作樹 EN 與對齊 commit 零 drift，freshness 宣稱準確。
- 檔頭 W0 遷移註記引用的 `w0-mapping.md` 存在；譯註 L733 宣稱「庫存（inventory）與 accounting 頁暫譯一致」經查 `accounting.md:38` 屬實。
- 譯註 L736 宣稱「頁內 W2a 待辦註解全數移除」：`rg 'TODO|FIXME|待辦|待補'` 僅命中檔頭 W0/W2a 波次紀錄（corpus 慣例），正文無殘留。

## 六維小節

### 1. 自洽性（9/10）⚠️

頁內術語高度統一（機械計數）：`未成交（fill）委託（open order）` 11 處零變體、`大量狀態（mass status）` 19 處全部帶括注（無裸 mass status）、`acknowledgement` 10 處零 acknowledgment 變體、`開倉`（open position／opening fill 語境）全頁一致、`合成` 委託/成交語境統一。併入節與主體銜接乾淨：「對帳（reconciliation）回報」節（L137-157，舊 execution.md 併入）的變體表與「外部委託（external order）的建立」（L196）職責互補無重複敘述；與 policies.md 的分工邊界清楚——命令結果分類、終態事件與 `NOT_FOUND_AT_VENUE` 原因碼只在 policies.md，本頁只講狀態解析並以兩條連結（L16、L554）交棒；policies.md 亦反向連回本頁 `#runtime-checks`／`#external-order-creation`，無雙向重複。與 algorithms.md 同詞（主委託（primary order）／衍生委託（spawned order））、與 index.md 對本頁的職責描述一致。

三個 🟡 均為詞形層（見問題清單）：glossary L158 登錄 `未成交委託（open order）`，本頁 11 處全用 `未成交（fill）委託（open order）` 夾入（fill）；`flat` 本頁 19 處保留 `FLAT` 而 policies.md 譯 `空倉（flat）`（glossary 皆未收錄）；同一 EN info box 兩頁譯文分歧（是/即、開倉/未平倉回報）。

### 2. 矛盾性（10/10）

重點規則面逐項交叉複核，未發現矛盾：

- **權威裁決互斥完備**：info box（L29-48）「明確回報=數量目標，否則 fail closed；缺少≠FLAT」與 L190（投影節）、L509（bounded history 節）、L713（不變量 2）四方措辭一致；L47 過濾器涵蓋範圍與 L483（被排除的回報不檢查）、L484（停用對帳完全跳過）互補不衝突。`generate_missing_orders` 三處重述（L45/L482/L511）語義同一：停用不繞過啟動驗證、不容許差異留下。
- **mass-status contract**：L371-373 三種宣告（None／Some／reports_complete）與 L621-622（不完整 vs 明確回報）、L887-889（有界歷史情境表前兩行）一致；「不完整否決不了明確回報」三處同義。
- **fill adjustment**：L492-494 三條件（宣告不跳過／無 avg_px_open 保留原始／filter_position_reports 全跳）與情境表首行「無論是否宣告 lookback_start」（L654）一致；與投影節的 `filter_position_reports` 效果（L194 變僅委託）是兩個不同操作，EN 同構無混淆。
- **runtime vs 啟動邊界**：L184 明確限定時間戳界限保護只適用 `ExecutionEngine` runtime 處理、啟動用 `ExecutionManager` 不套用——與元件職責節的雙路徑描述（L101-108）一致。
- **提交恢復鏈**：耗盡→保留→不產生合成終態（L290/L317/L604）；確認→預算終結（L302/L310/L314）；兩鏈無交集。Polymarket 自動保留三處（L290/L292/L552）一致。
- **表格 vs 正文**：一致性檢查表 9 列與在途檢查節解析規則逐一對應；情境表 20 列（啟動）／6 列（runtime）／6 列（成交調整）／4 列（有界）行數與 EN 逐列相等。唯一寬鬆點見 🟢-3（EN 原文同構，非譯文引入）。

### 3. 順序（10/10）

ZH 67 個標題 = EN 62 個 + 導讀/正文/譯註（corpus 慣例），62 個本體標題與 EN 逐位一一映射、層級一致、零跳級。三處標題差異均在譯註 L732 記錄在案：EN「Startup reconciliation」沿用 W0 標題「對帳（reconciliation）程序」；EN「Fill adjustment」（自「Fill adjustment without an explicit report bound」改名反轉語義）譯「成交（fill）調整」；EN「In-flight checks」譯「在途（in-flight）檢查」。情境節家族內部命名不對稱見 🟢-1。

### 4. 自包含（10/10）

全部 25 條相對連結逐條解析：22 條 repo 內路徑全存在；10 個指向 EN reconciliation.md 的頁內錨點改連（譯註 L730 記錄的慣例）全對應 EN 現存標題 slug；跨檔錨點 `policies.md#command-outcomes`（EN L72）、`policies.md#terminal-reconciliation-provenance`（EN L256）、`live.md#submission-recovery-at-shutdown`（EN L94）、`strategies.md#claiming-external-orders`（EN L900）、`adapters.md#commission-failure-handling`（EN L1222）、`configure_live_trading.md#executionengine-configuration`（EN L318）全部存在。1 條外部 URL（nautilustrader.io API 參考）依譯註 L729 由站內絕對路徑改寫，目標相同。

### 5. 內容精準度（10/10）

- **識別字逐字**：EN 90 個唯一反引號 token（含 `ExecutionMassStatus.ts_init`、`FillReport.ts_event`、`avg_px_open_reconciliation`、`MATCH`／`OPENING_ONLY`、`INFLIGHT_TIMEOUT`、`SubmissionRecoveryPolicy::RetainUnresolved`、`GenerateOrderStatusReport`、六個 venue 名等）全數存在於 ZH，零缺漏；ZH 僅多 `LiveExecEngineConfig` 1 個——譯註 L729 記錄 API 改名的刻意提及。
- **22 個 config 鍵逐一計數 ZH=EN**：`generate_missing_orders` 7/7、`reconciliation_lookback_mins` 3/3、`load_ids` 4/4、`filter_position_reports` 2/2、`external_order_instrument_ids` 2/2、`position_check_threshold_ms` 2/2、`inflight_check_retries` 2/2、`open_check_missing_retries` 2/2、`load_all=True` 2/2、`avg_px_open_precision` 3/3（report 欄位另計），其餘（`reconciliation`、`reconciliation_startup_delay_secs`、`purge_closed_orders_buffer_mins`、`open_check_open_only=False`、`open_check_threshold_ms`、`max_single_order_queries_per_cycle`、`single_order_query_delay_ms`、`submission_recovery_policy`、`reconciliation_instrument_ids`、`filtered_client_order_ids`、`delay_post_stop`、`LiveExecutionEngineConfig`）各 1/1（`LiveExecutionEngineConfig` ZH 3 = EN 2 + 譯註 1）。
- **mermaid**：classDiagram 與 flowchart 兩區塊 `diff` 與 EN byte-identical（節點標籤刻意保留英文）；fence 各 4 個成對。
- **`:::` 成對**：14 個標記 = 7 個 admonition（info×2 帶標題、tip×4、warning×1），與 EN 7 個一一對應，全部閉合。
- **表格結構**：全頁表格線落於 3／4／5 個 pipe 三群，無畸形列；數值（0.01%、0.0001（0.01%）、N-1、0.01% 加一單位）與 EN 逐字一致。

### 6. Signal/Noise Ratio（10/10）

翻譯 corpus 以 EN 全量對齊為約定，S-N 以「無自增生內容」衡量：正文零 TODO 殘留；所有偏離 EN 之處（站內路徑改寫、錨點改連、標題更動、新詞處理、ownership 括注策略）全部集中於譯註可審計；併入舊 execution.md 的節族未留下重複段落；譯註本身的宣稱（receipts 存在、accounting 同詞、待辦移除）經抽驗屬實。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟡 | 自洽（glossary） | 全頁 11 處（L269、L339、L539 等） | `open order` 詞形偏離 glossary L158 登錄形 `未成交委託（open order）`：本頁一律作 `未成交（fill）委託（open order）`（夾入（fill）括注）；accounting.md 用登錄形。頁內一致、語義無歧義，屬形態偏差 |
| 🟡 | 自洽（跨頁） | 全頁 19 處 FLAT（L35、L190、L419 等） | `flat` 本頁保留 `FLAT`（EN 散文實為小寫 flat），policies.md 同概念譯 `空倉（flat）`（4 處）；glossary 未收錄該詞，corpus 呈現雙形。建議統一或補 glossary |
| 🟡 | 自洽（跨頁，修復點在 policies.md） | 本頁 L112-L135 vs policies.md L24/L161-180/L215 | 三點叢集：① execution-client origin 本頁譯「執行客戶端來源（execution-client origin）」，policies.md 仍用「執行客戶端 origin」且其譯註「依 reconciliation 頁 W0 慣例保留原文」已被 W2a 改名推翻（過時）；② 同一 EN info box「Position reports are market exposure」兩頁標題是/即、內文「開倉回報」/「未平倉回報」分歧；③ acknowledgement（本頁 10 處，EN policies 原文亦拼 acknowledgement）vs policies.md 括注 acknowledgment（2 處） |
| 🟢 | 順序（命名） | L614 | 情境節家族命名不對稱：`### 啟動對帳（reconciliation）` 缺「情境」後綴，其餘三兄弟（runtime 情境／成交（fill）調整情境／有界歷史情境）有；EN 原題為 Startup scenarios |
| 🟢 | 自洽（頁內微詞形） | L421/L456/L460/L736 vs 正文 | `進場均價`（標題與連結文字）與 `進場平均`（正文 11 處）、`平均進場價格`（L454，1 處）三形並存——EN 自身亦有 entry average／Average entry prices 變體，屬鏡像非偏差 |
| 🟢 | 精準（表格寬鬆語） | L635 | 啟動情境表「部位（position）縮減」行「以計算價格產生反向市價委託」與正文合成委託節「減少既有部位…使用回報的進場平均」（L417）用語寬鬆不一致——EN 該表同作 calculated price（L901），非譯文引入，不建議單方面改譯 |
| 🟢 | 精準（刻意多出） | L729 | `LiveExecEngineConfig` 於譯註出現（記錄 EN 改名為 `LiveExecutionEngineConfig`），致 token 計數 ZH 91 / EN 90——譯註已揭露，屬可留 |

## 改善建議

1. （🟡-1） 擇一收斂 `open order` 詞形：要麼本頁 11 處改回 glossary 登錄形 `未成交委託（open order）`，要麼在 glossary 補登 `未成交（fill）委託（open order）` 為 reconciliation 語境變體（若「未成交」需逐次括注 fill 是本頁機械 gate 慣例，後者較省）。
2. （🟡-2） flat 詞形裁決：建議在 glossary 補錄（policies.md 譯註已列為待辦），並統一兩頁呈現——reconciliation 頁多數語境（FLAT 回報／平倉到 FLAT）近狀態標籤，保留 FLAT 合理，但 policies.md 的 `空倉（flat）` 宜同步或改註。
3. （🟡-3） policies.md 側後續對齊：origin 譯名跟隨 W2a 改為「執行客戶端來源（execution-client origin）」並刪除過時的 W0 慣例譯註；重複的權威 info box 與 acknowledgement 括注一併對齊（修復屬 policies.md 工單，非本頁）。
4. （🟢-1） 情境首節可改名 `### 啟動對帳（reconciliation）情境` 對齊三兄弟命名（EN 錨點不受影響，譯文錨點本就连 EN）。
