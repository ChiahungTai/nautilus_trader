# Receipt: concepts/execution/reconciliation.md 對帳（W2a 最高風險頁）

- ZH 頁：`ai-analysis/docs-zh/concepts/execution/reconciliation.md`
- EN 頁：`docs/concepts/execution/reconciliation.md`（EN blob `7b168bfa09796cd69f9f798520860ab568dce7ec`）
- 對齊基準（雙基準，W0 混合頁）：
  - 主體：`1c9513641e:docs/concepts/reconciliation.md` → `55c0e82053:docs/concepts/execution/reconciliation.md`（跨路徑 diff：835 insertions / 248 deletions；EN 425 → 1,012 行）
  - 併入節族（w0-mapping #24-27）：`77ca77bd8d:docs/concepts/execution.md` 的 Reconciliation reports／When to use each variant／Order-only fill projection／External order creation 四節
- 風險等級：最高（EP 高風險頁——對帳域權威語義；C 類從寧認定：定義、否定詞、條件、預設值、API/參數、算例、費用/精度/捨入、跨節相依全按 C）
- 檔頭已寫入：`最後對齊 55c0e82053`＋`EN blob: 7b168bfa09796cd69f9f798520860ab568dce7ec`；W0 遷移行改記雙基準 provenance（舊 `1c9513641e` 主體＋`77ca77bd8d` 併入節），「內容未對齊 rc7」字樣移除

## 分類統計（以 EN 節為單位，主體基準 1c9513641e）

C 類 23 節／B 類 15 節／A 類 4 節／無 diff 1 節；併入節族（基準 77ca77bd8d）另計 A 2 節＋C 2 節。

## TODO(W2a) 處置統計

頁內原有 15 處註解，**15/15 全數翻譯後移除，0 位移入「待分流」**（無註解標的節實屬 policies/index——policies 僅為連結指向改變，非整段遷出）：

| # | 註解標的 | 處置（ZH 節名） |
|---|---|---|
| 1 | Component responsibilities | 譯入 `### 元件職責`（含 classDiagram UML） |
| 2 | Execution-client origins | 譯入 `### 執行客戶端來源（execution-client origin）` |
| 3 | Snapshot freshness and fill corrections | 譯入 `### 快照新鮮度與成交修正（fill correction）` |
| 4 | Reducing external positions（1 H3＋3 H4） | 譯入 `### 縮減外部部位（position）`＋3 H4 |
| 5 | Order ownership and tags | 譯入 `### 委託（order）所有權（ownership）與標籤`（認領敘述重排進新節） |
| 6 | Submission recovery（1 H3＋5 H4） | 譯入 `### 提交恢復`＋耗盡診斷／恢復預算／確認（acknowledgement）／註冊／恢復上限 |
| 7 | Event ordering | 譯入 `### 事件排序` |
| 8 | Synthetic orders | 譯入 `#### 合成委託（order）` |
| 9 | Replayed fills | 譯入 `#### 重放成交（fill）` |
| 10 | Startup position validation | 譯入 `#### 啟動部位（position）驗證` |
| 11 | Reported entry averages | 譯入 `#### 回報進場均價` |
| 12 | Recovery prerequisites and filters | 譯入 `#### 恢復前提與過濾器` |
| 13 | Position checks | 譯入 `### 部位（position）檢查`（原 note 內「部位回報失敗」bullet＋重試協調段落重組於此） |
| 14 | Runtime scenarios 節標題 | 補 `### runtime 情境` 標題（表保留）＋表後保留例外段 |
| 15 | 常見問題拆 7 H3 | 重排為 7 個 H3（缺少交易回報／部位不符／NETTING 分裂／重複 ID／無法解析商品／精度差異／亂序回報） |

## 逐節分類與處置

| EN 節 | 基準 | 分類 | 處置 |
|---|---|---|---|
| 頁首導言（3 段） | 1c95… | A | 連結改指 `policies.md#command-outcomes`，譯文同步改連結 |
| Reconciliation model（含新 :::info） | 1c95… | C | 整節重譯（見要點 1） |
| Component responsibilities（新） | — | B | 全新節翻譯（UML＋模組表＋啟動/持續路徑） |
| Execution-client origins（新） | — | B | 全新節翻譯 |
| Reconciliation reports | 77ca… | A | 既有併入譯文保留（文字零 diff，僅 H2→H3） |
| When to use each variant | 77ca… | A | 既有譯文保留（H3→H4） |
| Snapshot freshness and fill corrections（新） | — | B | 全新節翻譯 |
| Order-only fill projection | 77ca… | C | 整節重譯（見要點 2） |
| External order creation | 77ca… | C | 整節重譯＋大幅擴充（見要點 3） |
| Reducing external positions（新，3 H4） | — | B | 全新節翻譯 |
| Reconciliation configuration | 1c95… | C | 整節重譯（見要點 4） |
| Order ownership and tags | 1c95… | C | 重構為表格＋新敘述（見要點 4） |
| Submission recovery（新，5 H4） | — | B | 全新節翻譯 |
| Instrument availability | 1c95… | A | 僅 reword（every→each、句構拆分），語義不變，譯文微調 |
| Startup reconciliation（EN 改名，ZH 沿用「對帳（reconciliation）程序」） | 1c95… | C | mermaid 新增 Recovered/Abort 失敗分支（見要點 5） |
| Mass-status history contract | 1c95… | C | 末段重譯：可回傳權威「作用中委託＋部位回報」；不完整不妨礙明確部位回報恢復 |
| Report deduplication | 1c95… | B | 新增部位回報去重 bullet（`report_id`／`ts_init` 例外、`ts_last` 計數） |
| Order reconciliation | 1c95… | 無 diff | 不動 |
| Fill reconciliation | 1c95… | B | 新增捨棄無委託成交群組 bullet（`venue_position_id` 群組分流） |
| Event ordering（新） | — | B | 全新節翻譯 |
| Position reconciliation | 1c95… | C | 重譯（見要點 6）：金融商品精度→帳戶數量容差（tolerance）；價格階層清單刪除→H4 合成委託（order） |
| Synthetic orders（新 H4） | — | B | 全新節翻譯（**LIMIT→MARKET 反轉**，見要點 6） |
| Replayed fills（新 H4） | — | B | 全新節翻譯 |
| Startup position validation（新 H4） | — | B | 全新節翻譯（含三列身分表、0.01% 進場均價檢查） |
| Reported entry averages（新 H4） | — | B | 全新節翻譯（`MATCH`／`OPENING_ONLY`／`avg_px_open_precision`） |
| Recovery prerequisites and filters（新 H4） | — | B | 全新節翻譯 |
| Fill adjustment（EN 改名＋語義反轉） | 1c95… | C | 整節重譯＋ZH 標題改「成交（fill）調整」（見要點 7、偏差 1） |
| Bounded history safety | 1c95… | C | 整節重譯（見要點 8） |
| Failure handling | 1c95… | C | bullets 重譯（見要點 9） |
| Commission failures | 1c95… | C | 末段重譯：手續費失敗「本身」不停機，但範圍內明確部位回報未解決仍失敗 |
| Runtime checks（H2） | 1c95… | C | 刪「等啟動完成才開始」句（EN 移除）、補 runtime 情境連結句 |
| In-flight checks | 1c95… | C | 表格→bullets 重構＋提交保留（見要點 10） |
| Order consistency checks（含 4 個新 H4） | 1c95… | C | note 拆 H4＋新 :::info[完整歷史檢查]（見要點 10） |
| Position checks（新 H3） | — | B | 全新節（內容自舊 note bullet＋重試協調段遷移重組） |
| Retry coordination | 1c95… | C | 新增 `RetainUnresolved` 預算保留段；刪除原部位檢查段（遷至 Position checks） |
| Single-order query throttling | 1c95… | A | 文字零 diff，譯文不動 |
| Common scenarios 引言 | 1c95… | C | 補成交（fill）調整與有界歷史兩範圍 |
| Startup scenarios | 1c95… | C | 表格重譯（見要點 11） |
| Runtime scenarios（新 H3） | 1c95… | C | 補標題＋表後提交保留例外段（表本身零 diff 保留） |
| Fill adjustment scenarios | 1c95… | C | 改名＋適用範圍反轉＋2 列系統行為擴充（見要點 7） |
| Bounded history scenarios | 1c95… | C | 表格整個替換為「部位回報×歷史回報」四列新表（見要點 12） |
| Common reconciliation issues（拆 7 H3） | 1c95… | C | 重排；「精度差異」語義改（見要點 13） |
| Reconciliation invariants | 1c95… | C | 5→6 條，第 2 條「證據把關經濟數字」替換為「明確部位回報」＋「缺少部位回報」兩條；收尾 blockquote（EN 已刪）移除 |
| Related guides | 1c95… | A＋B | 路徑修正＋新增「執行政策（Execution policies）」條目 |

ZH overlay 節：導讀——改寫以反映新骨架（權威部位回報裁決、來源繫結、提交恢復）；譯註——重寫（`LiveExecutionEngineConfig` 改名、標題更動清單、新詞清單、金句 blockquote 條移除——新 EN 已無獨立 blockquote）。

## C 類節重譯要點（每節最易錯三件事）

1. **Reconciliation model＋:::info[部位回報是市場曝險]**：① 開宗句反轉——舊「只有 `LiveExecutionEngine` 執行對帳」→ 新「live 執行以 venue 回報對帳；回測同時控制委託執行與結果狀態故不需要」，不得保留舊句；② :::info 粗體句為本版核心裁決——「不是在容差（tolerance）內對齊就是失敗封閉（fail closed）」的二元結構逐字保留；③ 「Not evidence of a flat position」三清單（缺回報／null 數量／不發布部位的 venue）是否定列舉，譯為「不構成 FLAT 部位（position）的證據」，禁止轉為肯定句。
2. **Order-only fill projection**：① 觸發條件改寫——舊「有界回報無法證明成交屬於當前生命週期」→ 新「金融商品（instrument）沒有範圍內明確部位（position）回報」，且新增「缺席不是一筆 FLAT 回報」；② 明確回報（開倉或 FLAT）是數量目標——三個結果（套用可用成交／已配置時產生差異／保持未解決）不可合併；③ `filter_position_reports` 連有大量狀態（mass status）含部位回報時也強制僅委託（order）——讓步子句「即使…也」必須在。
3. **External order creation**：① 命名二分——`external_order_instrument_ids`（可序列化配置意圖）vs 外部委託（external order）認領（作用中快取條目，`InstrumentId`→`StrategyId` 映射），兩者不可互換指稱；② 兩個操作語義相反——`register_external_order_claims` 加法且嚴格（拒絕重複與任何既有認領），`set_external_order_claims` 是完整期望作用集（可保留／釋放／取得、不可搶走）——「additive and strict」與「complete desired active set」逐字對應；③ 跨 strategy 交接非原子——釋放與取得之間的回報歸 `EXTERNAL`，時間窗語義不可譯成先後順序保證。
4. **Reconciliation configuration／Order ownership and tags**：① 主詞變更——舊「執行引擎對每個 venue 對帳」→ 新「live 節點對每個執行客戶端執行啟動對帳」，且 `reconciliation_lookback_mins` 是「透過執行引擎」請求；② tip 語義軟化——舊「不要設定（請求最大歷史）」→ 新「保持未設定＝使用 adapter 文件記載預設（許多最大、其他有界）」——刪除舊的絕對宣稱；③ warning 大幅縮短且指向 model 節規則——「明確回報仍是數量目標」回指句必須在；認領標籤改為二維表（未認領／已認領×venue 委託／部位對帳委託）——已認領的部位對帳委託（order）**保留** `RECONCILIATION` 標籤（與舊版「已認領不帶標籤」不同，逐 cell 核對）。
5. **Startup reconciliation（mermaid）**：① 新增 `Recovered` 判斷節與 `Abort` 終點——「In-scope reports match within tolerances?」→ Yes=Done／No=「actors and strategies do not start」；② mermaid 節點文字依 corpus 慣例保留英文，僅新增三行；③ 舊圖 `Gen --> Done` 直連已不存在，不可保留。
6. **Position reconciliation＋Synthetic orders**：① **比對基準變更**——「金融商品精度」→「帳戶的數量容差（tolerance）」；② **委託類型反轉**——舊價格階層（計算價→中間價→均價→市價最後手段＋LIMIT 保 PnL 精度）整段刪除，新 H4 明言「合成 MARKET 委託（order）回報與成交（fill）帶已知價格」——情境表四列 LIMIT 全改 MARKET（rg 驗證限價委託殘留＝0）；③ 五種定價情境（FLAT 開倉用 `avg_px_open`／增加用計算價／減少用回報均價退回快取均價且不改剩餘均價／平倉用快取均價／翻轉先關後開）逐條對譯，不可概括。
7. **Fill adjustment（改名＋反轉）**：① 適用範圍反轉——舊「未宣告 `lookback_start` 才走此路徑」→ 新「已宣告的 `lookback_start` **不會**跳過調整」＋情境表適用條件同步改「無論是否宣告」——此為標題改名的根據；② 新增兩個防護條件——無 `avg_px_open` 時保留原始委託（order）與成交（fill）不捏造價格、`filter_position_reports` 對兩種窗口都跳過；③ 容差（tolerance）定義改寫——從「部位比對用可配置價格容差（預設 0.0001）」→「成交調整用相對進場價格容差 0.0001（0.01%）＋啟動驗證同價格容差與帳戶自身的數量容差＋`avg_px_open_precision` 加一單位」——三層容差不可合併。
8. **Bounded history safety**：① 整節權威語義反轉——舊版「五項證據條件全成立才套用經濟數字（NETTING 生命週期推斷）」清單**整個刪除**，新版以「明確部位（position）回報是權威（無論開倉或 FLAT）、引擎不重放有界窗口來裁決權威」取代——沿用舊清單即錯；② 「Disabling `generate_missing_orders` does not allow a mismatch to stand」雙重否定＝停用也不容許差異留下；③ 相容例外的邊界——未宣告窗口＋無部位回報仍可套用歷史成交，但「此例外不把缺少回報當作 FLAT」，且保留成交去重與舊生命週期投影「兩條路徑都」適用。
9. **Failure handling／Commission failures**：① 「不完整」的效力反轉——舊「標記不完整使不受支援成交僅投影」→ 新「不完整否決不了明確部位回報；沒有明確部位回報的有界成交不改變部位」；② 推斷手續費失敗的啟動後果改為條件式——「本身不中止啟動，**但**範圍內明確部位回報未解決仍失敗；否則擱置」——三段式不可壓縮；③ 其餘（adapter 手續費失敗即停機、外部委託整筆延後、client 失聯同 fail-closed）語義不變、句構重排。
10. **In-flight checks／Order consistency checks**：① 逾時解析從表格改 bullets，且新增「除非該委託（order）從未被接受且提交保留適用」的例外前置——`SUBMITTED` 以 `INFLIGHT_TIMEOUT` 駁回（rejected）、`PENDING_*` 解析為 `CANCELED`；② 舊 :::note 五 bullet 拆為 4 個 H4（僅開倉模式／近期委託保護／定向查詢防護／已完成委託），「部位回報失敗」bullet 遷至新 ### 部位（position）檢查——內容大致原樣但位置變更，逐 bullet 對位；③ 新 :::info[完整歷史檢查] 併入提交保留例外——「未確認（acknowledgement）的 `SUBMITTED` 保持未解決」。
11. **Startup scenarios**：① LIMIT→MARKET 四列（BUY／SELL／反向／翻轉）＋內部對帳委託（order）列改為「標籤 `RECONCILIATION` 前置」語序；② 新增 2 列——缺少 client 來源（彙總警告＋計數與樣本 ID＋照回報 client 對帳）／client 來源衝突（彙總棄用警告＋相容期照常對帳）——與 Execution-client origins 節對應；③ 「不完整的有界歷史」「模糊的有界生命週期」兩列系統行為改為明確部位回報優先（「對齊明確部位回報，或讓它保持未解決」）——沿用舊「只投影不影響」即錯。
12. **Bounded history scenarios**：① 表格從「證據×經濟行為」8 刄改為「部位回報×歷史回報」4 刄——舊表（孤立 reduce-only／相關前身等）整個替換；② 「明確開倉／明確 FLAT」兩列的阻擋條件不同——前者「數量**與進場平均**」恢復、後者「數量」＋「關閉殘餘曝險（exposure）」；③ 「被過濾」列區分兩種過濾器效果——部位回報過濾讓成交僅及委託、金融商品（instrument）過濾連委託（order）與部位（position）都排除。
13. **Common reconciliation issues（精度差異）**：① 舊「以金融商品精度處理微小的小數差異」→ 新「對帳（reconciliation）容差（tolerance）吸收微小的數量**與進場價格**差異」——比對機制改述；② 其餘六小節內容與舊清單逐句等值，重排為 H3 時逐句搬移核對；③ :::tip（先檢視再出清）從節尾移至節首，內容不變。

## 新術語待辦（glossary 補錄建議，本單未動 glossary）

| EN | 本頁暫譯 | 備註 |
|---|---|---|
| execution-client origin | 執行客戶端來源（execution-client origin） | 新域概念（write-once 繫結），建議收錄 |
| companion trades | 伴隨交易（companion trades） | 快照新鮮度節 |
| bundled fills | 綁送成交（fill） | 重放成交缺口清單 |
| hosted runs | 託管執行（hosted runs） | 提交恢復節 |
| allowance | 寬限（allowance） | 進場均價精度寬限 |
| inventory | 庫存（inventory） | 與 accounting 頁 receipt 已列待辦一致 |
| Execution policies（頁名） | 執行政策（Execution policies） | 與並行建立的 policies.md 頁一致 |
| submission recovery | 提交恢復（自然化） | 配套詞：耗盡診斷／恢復預算——自然化複合，可不收錄 |

## 待分流清單

無——EN 內容無整段移往 policies/index（僅連結指向改變：命令結果→`policies.md#command-outcomes`、終態溯源→`policies.md#terminal-reconciliation-provenance`，皆為本頁對他頁的引用，非本頁內容遷出）。

## 未涵蓋變更聲明

**零**——跨路徑 diff 4 個 hunk 全數落入上表節次；EN 節結構與 ZH 節結構一一映射（heading 對照：EN 62 個 heading＝ZH 62 個＋3 個 ZH overlay 節〔導讀／正文／譯註〕），無未知去向。兩個基準（`1c9513641e` 主體、`77ca77bd8d` 併入節）已分開標注於處置表。

## 偏差記錄

1. **「成交（fill）調整」標題改名**（舊「無明確回報下界的成交（fill）調整」）：W0 註明沿用舊譯，但新 EN 明言「已宣告的 `lookback_start` 不會跳過調整」——舊標題與新義直接矛盾，故改名並於譯註記錄（情境表標題同步）。屬 EP「C 類從寧」授權範圍。
2. **「在途（in-flight）檢查」標題改名**（舊「在途（in-flight）委託（order）逾時解析」）：EN 重構為 In-flight checks（表格改 bullets＋提交保留），舊標題只涵蓋逾時解析子集。
3. **導讀改寫**：ZH overlay 節非 EN 鏡像，但其清單描述（有界歷史「證據條件」等）已與新 EN 矛盾，改寫以反映新骨架——無語義宣稱超出 EN 內容。
4. **「對帳（reconciliation）程序」標題維持舊譯**（EN 改名 Startup reconciliation）：依 w0-mapping #37 既有決策，非偏差，僅記錄。

## 驗證證據（命令＋exit code＋節錄）

```
基線（本單動工前）：
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1671 link(s) all resolve        ← 含並行 wave 已落地的 policies.md 等頁
exit 0
$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[OK] term_gate: 256 strict B-pairs, 0 bare occurrences
exit 0

完成後：
$ rg -n 'TODO\(W2a\)' ai-analysis/docs-zh/concepts/execution/reconciliation.md
（零輸出）                                        ← 15 處註解全數移除（rg exit 1＝無匹配）
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1714 link(s) all resolve
exit 0
$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 10 bare B-term occurrence(s):   ← 首跑：10 筆全在本頁（複合詞「成交作廢」剝離後裸「成交」×7、執行回報/繫結/委託/譯註各 1），已修
exit 1（首跑）→ 修後復跑：
$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 1 bare B-term occurrence(s):    ← 「合成交易」含子串「成交」誤觸，改「合成的交易」
exit 1（次跑）→ 再修後終跑：
$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[OK] term_gate: 256 strict B-pairs, 0 bare occurrences
exit 0
```

（未跑 `--drift --en-ref`——模板明定禁跑：dirty tree fail-closed 為設計行為，commit 後由主 session 統一驗。）

## 數字與識別字核對（rg 機械核對，ZH vs EN）

- `0.01%`／`0.0001`／`N - 1`：4 行（EN 4 行，一致）；五單位作廢算例、100/150、-100/-150、150/100、100/50 逐字保留。
- MARKET 反轉：ZH「市價委託（market order）」5 處（情境表 4 列＋回報變體表 1 處）＝EN 5 處；「限價委託」殘留 **0**（EN 亦 0）。
- config/識別字計數與 EN 逐項一致：`submission_recovery_policy` 1／`ResolveLocally` 2／`RetainUnresolved` 4／`register_submission` 1／`register_inflight` 1／`check_open_orders` 1／`filter_position_reports` 2／`avg_px_open_reconciliation` 1／`avg_px_open_precision` 3／`OPENING_ONLY` 5／`purge_closed_orders_buffer_mins` 1／`delay_post_stop` 1／`SubmissionRecoveryExhausted` 2（同行 2 次）／`set_external_order_instrument_ids` 1／`set_external_order_claims` 1／`external_order_instrument_ids` 3／`LiveNode::stop` 1／`ts_init` 2／`ts_last` 2／`ts_event` 2／`report_id` 1／`matchedDate` 2。
- 新增錨點目標全數存在（EN heading 實查）：`#reported-entry-averages`／`#fill-adjustment`／`#in-flight-checks`／`#submission-recovery`／`#startup-scenarios`／`#runtime-scenarios`／`#external-order-creation`＋既有 `#order-only-fill-projection`／`#bounded-history-safety`／`#mass-status-history-contract`；跨檔目標 `policies.md#command-outcomes`、`policies.md#terminal-reconciliation-provenance`、`events/order_fill_voided.md`、`strategies.md#claiming-external-orders`、`live.md#submission-recovery-at-shutdown` 均在 pin `55c0e82053` 樹內（heading rg 實查）。

## 並行變更聲明

工作期間同一 execution family 有並行 W2a 工單落地（非本單所為）：`ai-analysis/docs-zh/concepts/execution/policies.md` 新建（untracked）、`index.md` 與 `algorithms.md` 修改、`README.md` 修改，及 `receipts/execution-policies.md`、`receipts/execution-algorithms.md` 兩份收據。本單只動 `concepts/execution/reconciliation.md`＋本 receipt（＋`.agent-tmp/` 暫存）。gate 計數差異：link_check 基線 1671 → 完成後 1714（＋43 淨增，全來自本頁改寫的新連結；兩次皆 exit 0，無他頁歸因問題）；term_gate 全程 corpus 0 findings（本頁首跑 10→1→0 已收斂）。

## 殘留與待辦

- consistency 六維單檔檢查（gate 第 7 項）與 C 類節獨立對照（EP R5）屬主 session/reviewer 流程，本單未執行（writer 不自評）。
- 新術語 8 項待 glossary 補錄（上表）；`提交恢復`／`耗盡診斷`／`恢復預算` 為自然化複合，建議不收錄。
- 本頁 drift 歸零待 commit 後由主 session 跑 `--drift --en-ref` 硬 gate 機械確認（本單依模板禁跑）。
