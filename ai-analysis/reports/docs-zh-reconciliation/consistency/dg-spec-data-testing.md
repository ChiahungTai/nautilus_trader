# 文檔品質檢查報告（consistency 六維／flash 層）

**檔案**: `ai-analysis/docs-zh/developer_guide/spec_data_testing.md`（W2a 對帳後）
**對照 EN**: `docs/developer_guide/spec_data_testing.md`
**整體評分**: 95/100（零 🔴、零 🟡、4 項 🟢）

## 新鮮度宣告（機械驗證）

- EN 當前 blob = `ce1c234cf5c084c07d7757945202da6d4e6f94a4`（`git hash-object`，與譯文頁首 :3 宣告**一致**）；對齊 commit `55c0e82053` 存在（`git cat-file -t` = commit）。譯文與 EN 同步、無 stale。

## 工單重點項結論

| 重點項 | 結論 | 證據 |
| --- | --- | --- |
| 1. Order book conformance 新七小節內部一致＋TC 卡呼應 | **PASS** | 七小節 h3（訂簿串流契約／驗證層級／故障目錄／強制技術／Oracles／壓力 harness／帶內驗證，:103-:233）與 EN :109-:282 順序、數量完全對應。L0-L4 表 5 行、故障目錄 7 行、強制技術 6 行與 EN 行數相同且交叉引用自洽：L1 方法「重跑壓力 harness 或既有 oracle」↔ Oracles／壓力 harness 兩小節；L2「調校極值」↔ 強制技術表第 4 行；L3「訂閱攪動（churn）」↔ 第 1 行；L4＝「L1-L3 加上 soak」；L2 驗收「耗盡的預算會觸及上限值」↔ 故障目錄「重試預算耗盡…在上限值持續重試」。「暗訂簿（dark book）」定義（:101）與 L1/L3 驗收「零暗訂簿（dark book）」、強制技術「40+ 強制恢復，零暗訂簿」用語一致；「事件段（episode）」全部 3 處出處（:110、:135、:162）每次括注，與譯註 4 宣告一致。與 Group 2 TC 卡呼應無矛盾：時間戳節「book deltas 與 book 深度」檢查範圍（:89）與「不檢查 `on_book` 中重建的訂簿」（:93）對應 TC-D10/D12（檢查）與 TC-D11/D14（`on_book` 重建，不檢查）；TC-D12「`book_depth` 套用於所有啟用的 book 訂閱以及 book 快照請求」（:420）與配置表 `book_depth` 影響群組 2 及 TC-D11/D13 的 `book_depth=10` 一致 |
| 2. TC-D12 `managed=False` 條件反轉 | **PASS（含源碼佐證）** | 兩條敘述（:422-:423）與 EN :477-:479 逐點對應：「深度與 deltas 或間隔 book 並行時，以 `managed=False` 訂閱深度」＋「只啟用深度時，managed 設定跟隨 `manage_book`」。**源碼佐證**：`crates/testkit/src/testers/data/actor.rs:138-140` 傳入條件為 `manage_book && !subscribe_book_deltas && !subscribe_book_at_interval`——並行時恆為 False、只深度時＝`manage_book`，與文檔兩分支逐字同構；`crates/testkit/src/testers/data/config.rs:226` 預設 `manage_book: true` 與配置表（:1197）`True` 一致 |
| 3. 時間戳尺度節與 spec_exec_testing 同族頁四點對齊 | **PASS** | 四要點逐一對齊：①`10^16` 低值＋「約為 1970-01-01 之後 116 天」（本頁 :80 ≡ exec 頁 :89 逐字）；②秒級 `000000000` 結尾仍通過＋「那是粗精度，不是尺度錯誤」（:81 ≡ exec :90，僅多一「會」字）；③live `ts_event` 近掛鐘＋「可能較舊，只要尺度是奈秒就仍有效」（:82；exec :91 為「對帳（reconciliation）回報可能較舊」——各頁依其 EN 原文之領域變體，方向一致）；④`ts_init` 本地時鐘＋`ts_event` > `ts_init` 偏斜（:83；exec :92）。小節標題「時間戳尺度（timestamp scale）」兩頁同形 |
| 4. TC-D73/74/75 新卡斷言方向 | **PASS** | D73（:1107-:1123）：「第一次退役保持共享資料活躍。最終的退役釋放保留的路由，且不留任何已退役 actor 的處理器」方向＝EN :1172；`on_dispose` 失敗保持註冊、`on_stop`/`on_fault` 失敗不阻擋退役兩條注意事項齊。D74（:1125-:1144）：「pool 事件持續送達剩餘的 actor 與 profiler，直到最終的釋放。之後不再流動」＝EN :1194；三項重疊涵蓋（同型別任一順序／`SubscribePool`×較窄型別雙順序／雙 client 同 pool）與重複退訂不得釋放他人需求齊。D75（:1146-:1159）：「引擎捨棄第一個回應。只有當前請求的回應會安裝 profiler」＝EN :1218；延遲回應前提與引擎重置／斷線取消擱置啟動程序齊。摘要表跳過條件（不適用／無 DeFi 支援×2）與卡內一致且與 EN 同構 |
| 5. label 樣式全頁統一 | **PASS** | `**Python 配置**`×21＝EN `**Python config**`×21；`**Rust 配置**`×22＝EN 22；`**注意事項**`×11＝EN `**Considerations**`×11；單發項（自檢／harness 文件／Python node 設置／Rust node 設置）一一對應，全部同形（bold＋全形冒號）。半形冒號變體 `rg '\*\*: '` → 0 命中；全形冒號後帶半形空格 → 0 命中。卡片欄位 label 28×5（前置條件／操作／事件序列／通過準則／跳過條件）＝EN 28×5（Prerequisite／Action／Event sequence／Pass criteria／Skip when） |

## 六維檢查結果

### 1. 自洽性 (Self-Consistency) ✅

- 🔴/🟡 無。
- 導讀（:8）宣稱全部經機械驗證為真：「共 9 個群組」（Group 1-9 齊）、「每張測試卡附前置條件、事件序列、通過準則與跳過條件」（28 卡×5 欄位實測 28×5）、「頁尾並附 `DataTesterConfig` 全參數速查表」（Python 33 列＋Rust 3 列）、「兩個驗證專節」（時間戳尺度＋conformance）。對照同族 exec 頁的導讀過度宣稱問題，本頁無此缺陷。
- 譯註 2 編號主張核實：D60-D63 連續（G7 佔 D60/D61、G8 佔 D62/D63）、D70-D75 連續填滿、各群組十位數跳號——與實際 TC-ID 分佈一致。
- 譯註 3 與配置表 `request_book_deltas` 列「影響群組＝未實作」（:1189）及 TC-D14 尾註（:514）三方一致。
- 譯註 4「遠期價格（forward price）一詞隨 EN 改寫自本頁消失」核實：EN 全文 0 命中、ZH 僅譯註自述 1 命中。
- 🟢 :8 「資金費率（funding rate）——、狀態與收盤事件」：破折號收尾後接頓號「——、」非標準標點（全頁唯一）。

### 2. 矛盾性 (Contradiction) ✅

- 全頁無互相矛盾陳述。張力點檢查過均相容：時間戳節「秒級精度＋奈秒尺度＝通過」vs TC 卡各行為準則；TC-D12「並行時 `managed=False`」vs TC-D14「`manage_book=True` 建構本地 book」（並行場景即 D14 語境，`managed=False` 保護的正是 delta 管理簿）；L2/L3/L4 驗收門檻與故障目錄七行結果；`Coverage::Episodes`（OKX）／`Coverage::Samples`（Binance）兩模式敘述（:162）與 SHUTDOWN 行「oracle 覆蓋率」（:223）。

### 3. 順序 (Order/Structure) ✅

- h2 順序與 EN 完全對應：前置條件→時間戳尺度→conformance→Group 1-9→配置參考；ZH 加掛導讀／正文（頁首）與譯註（頁尾）為 corpus 標準包裝（h2/h3 總數 51＝EN 48＋3，恰為加掛數）。
- conformance 七小節順序與 EN 逐一同位（契約→層級→故障→技術→Oracles→harness→帶內）。
- h3 卡片逐群組數值遞增無跳級；配置表 33＋3 列排列順序與 EN 逐列相同（`actor_id`→`log_commands`；`book_type`→`request_params`）。

### 4. 自包含 (Self-Contained) ✅

- 連結目標 6 個全存在：EN 原文、spec_exec_testing、glossary、README、adapters.md、betfair.md、polymarket.md。
- 三個 anchor 全可解析：`#order-book-recovery-ownership`→`docs/developer_guide/adapters.md:904`；`#live-recovery-validation`→`docs/integrations/betfair.md:142`；`#book-snapshot-validation`→`docs/integrations/polymarket.md:2044`。
- conformance 節提及的 repo 路徑／target 全存在：`crates/live/src/book/sync.rs`（含 `schedule_keeps_sync_contract` 符號，sync.rs:523）、`crates/live/tests/book/stress/`、`scripts/strip-adapter-env.bash`、`crates/adapters/deribit/examples/node_data_tester.rs`、`crates/adapters/okx/tests/stress/book_stress.rs`、`okx-book-stress` target（`crates/adapters/okx/Cargo.toml:197`）。

### 5. 內容精準度 (Accuracy) ✅

機械逐字項全數通過（證據見文末）：

- TC-ID 集合 EN/ZH 各 28 個 `sort -u` 後 `diff` 無輸出；配置表參數列（`^\| \`` 形式）33＋3 列 `sort` 後 `diff` 無輸出且順序相同。
- **全部 code fence 內容 byte-identical**（awk 剝離 fence 後 `diff` 無輸出）——涵蓋所有 Python kwargs、Rust builder 呼叫、toml/bash/rust 範例。
- inline code span 多重集差異全數歸因：頁首 blob/commit 宣告 2、導讀 5（`DataTester`/`DataTesterConfig`/`BookStreamChecker`/`ts_event`/`ts_init` 各 +1）、譯註 5（含 `ExecTester` +1）、雙語 blockquote（:516）3、`rho` +1；body 範圍限縮 diff 僅餘 4 個 +1 且逐一定位歸因（:516 blockquote×3＋:953 明確主詞×1），零漂移。
- B 表五術語（指數價格／size increment／strike／throttling／derivatives data，glossary:239-244）每次括注覆蓋率 100%；金融商品／資金費率／標記價格／回呼／履約價／主動方裸用 0 命中。
- 數字全對：`10^16`、116 天、`000000000`、20 秒 tick、10-15 分鐘、40+、約 40 秒、2-3 次、6k+、4-5 分鐘、5+、100 倍、`--timeout 10`、`--rounds 18`、狀態 1、7 天回看、一小時回看。

偏差項（皆 🟢）：

- 🟢 :953 TC-D62 注意事項「venue 不提供 `rho` 時，`rho` 可能為零」將 EN 代名詞 "it" 補出為明確主詞，反引號 `rho` 計 2（EN 1）；語義等價，無誤導。
- 🟢 :83「可能出現**輕微的** `ts_event` > `ts_init` 偏斜」vs exec 頁 :92「可能出現**小的**…」——EN 兩處均為 "Small"，譯文跨頁選詞微差（對齊方向正確、無語義影響）。

### 6. Signal/Noise Ratio ✅（附註）

- 譯文側增值訊號明確：導讀（測試矩陣全景＋與 exec 頁成對關係）、譯註 1-4（ExecTester/DataTester 成對說明、跳號與 D6x/D7x 共段解釋、`request_book_deltas` 未實作三方呼應、未登錄詞處理清單）皆為查證後的可复核陳述。
- 5 處雙語 blockquote（:16、:20、:24、:516、:991）重複緊鄰譯文（保留 EN 規範句），屬 corpus 既有譯者慣例、非本次缺陷；日後慣例改變可一次清除。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟢 | 樣式 | :8 | 「——、狀態與收盤事件」破折號後接頓號，非標準標點（全頁唯一） |
| 🟢 | 樣式 | :83 | 「輕微的」與 exec 頁同句「小的」選詞微差（EN 均為 "Small"） |
| 🟢 | 樣式 | :953 | `rho` 反引號 2 次（EN 1 次，代名詞補出主詞所致），語義等價 |
| 🟢 | S-N | :16、:20、:24、:516、:991 | 雙語 blockquote 與緊鄰譯文重複（既有慣例，非本次缺陷） |

## 改善建議

1. :8 「——、」改「——」刪頓號，或改寫該插入語為括號形式以消除雙重破折號巢套。
2. :83 「輕微的」改「小的」與 exec 頁 :92 統一（或反向統一，二擇一即可）。
3. :953 可保留（語義較 EN 更明確），無需動作；若求計數對稱可改「venue 不提供時，`rho` 可能為零」。

## 機械驗證證據

- `git hash-object docs/developer_guide/spec_data_testing.md` → `ce1c234cf5c084c07d7757945202da6d4e6f94a4`（= 譯文頁首宣告，exit 0）；`git cat-file -t 55c0e82053` → commit（exit 0）。
- TC-ID 集合：EN/ZH 各 28 個 `sort -u` 後 `diff` 無輸出（exit 0）。
- 配置表參數列：EN/ZH 各 33 列（Python）`sort` 後 `diff` 無輸出（exit 0）；Rust 表 3 列同；人工全文比對順序相同。
- code fence 內容：`awk '/^```/{f=!f;next} f'` 兩檔 `diff` 無輸出（exit 0，FENCES-SAME）。
- inline code span：全檔多重集 `diff` 差異 8 項全歸因（頁首 2、導讀 5、譯註 5、blockquote 3、rho 1，總計 +16 全數定位）；body 限縮（sed 10,1211）`diff` 僅餘 4 項（:516×3＋:953×1），逐行 rg 歸因完成，零未解釋差異。
- label 型錄：`rg -o '^\*\*[^*]+\*\*' | sort | uniq -c` → Rust 配置 22／Python 配置 21／注意事項 11＋單發項，與 EN（Rust config 22／Python config 21／Considerations 11＋單發項）計數全等；`rg '\*\*: '` → 0；全形冒號後空格 → 0。
- 卡片欄位 label：ZH 28×5＝EN 28×5（Prerequisite/Action/Event sequence/Pass criteria/Skip when）。
- glossary 術語括注：B 表五術語＋金融商品／資金費率／標記價格／回呼／履約價／主動方以 `rg -P '(?!…)'` 裸用掃描 → 0 命中；「事件段」3 處全括注。
- 連結與路徑：`ls` 6 個連結目標全存在；anchor 以 `rg '^#+ '` 對應（adapters.md:904／betfair.md:142／polymarket.md:2044）；repo 路徑 5 個＋`okx-book-stress` target（okx/Cargo.toml:197）＋`schedule_keeps_sync_contract`（sync.rs:523）全存在。
- TC-D12 源碼佐證：`crates/testkit/src/testers/data/actor.rs:132-143` `subscribe_book_depth` 呼叫之 managed 引數＝`manage_book && !subscribe_book_deltas && !subscribe_book_at_interval`；`config.rs:226` `manage_book: true`。
- 時間戳四點對齊：與 `ai-analysis/docs-zh/developer_guide/spec_exec_testing.md:85-94` 逐點比對（見重點項 3）。

_檢查層級：L1 靜態全文＋機械字串比對（含源碼交叉核對一項）；產出時間：2026-10-17；檢查範圍：單檔內部一致性＋與 EN 之結構／逐字對照（flash 層）。_
