# Receipt：concepts/order_book.md（docs-zh 對帳——單頁）

> 工單：docs-zh 對帳——單頁 · 2026-10-18
> 對照組：`docs/concepts/order_book.md` @ `a369dfd5b2` → `55c0e82053`（`git diff a369dfd5b2..55c0e82053`，101 insertions／45 deletions，drift 146 行）
> 譯文：`ai-analysis/docs-zh/concepts/order_book.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: edbbd75312777a1b6e432e4dc43bdec280ea622f`

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | Intro＋:::note（Rust model API 說明） | A | 分號→句號斷句 reflow＋U+2011 連字符清理，語義不變，沿用 |
| 2 | Book types（L3／L2／L1 bullets＋note） | C | L3 bullet 語義改寫：「re-adding an ID at a different price」→「A repeated ID at a different price」（冒號改句號＋措辭從動作改狀態）——定義面從寧認定；整節按 C 處置（L3 重譯，L2/L1 僅連字符、沿用） |
| 3 | Subscribing to book data（兩 code block） | C | API 改名同步：`OrderBookDepth10`→`OrderBookDepth`、`subscribe_book_depth10`→`subscribe_book_depth`（新增 `managed=False` 參數）、handler 簽名同步、註解「up to 10 levels」→「adapter default; venue limits apply」（本頁 code comment 慣例保留英文，逐字核對） |
| 4 | Managed books and shared subscriptions（新節） | B | 全新翻譯：資料引擎每商品一份快取 book、managed 訂閱選更新來源、managed 深度與 managed delta／間隔訂閱衝突拒絕、`depth=None` 非萬用字元、消費端一致性與退訂保留、間隔交付不收 `OrderBookDepth`、重放兩模式、feed 中斷續發布 |
| 5 | Accessing the book | A | 僅 U+2011→ASCII 連字符，沿用 |
| 6 | Analysis methods | A | EN 無 diff，沿用 |
| 7 | Integrity checks | C | ①「a delta with `NoOrderSide`」→「a delta whose side is `None`」（條件描述改寫，重譯該句）；② **explicit check** 加粗（prose＋既有 EN 引用 blockquote 同步）；③ 新增三段：亂序 delta／深度快照「套用而不是拒絕」（`ts_last`／`sequence` 永不回退＋完整清空例外）、過時警告頻率三 bullet、venue 清空時序號重置三 bullet＋快照回報＋`L1_MBP` 由 quote／trade 驅動的例外（B 元件併入 C 節） |
| 8 | Pretty printing | A | 僅 U+2011→ASCII，沿用 |
| 9 | Own order book（intro） | C | 資格條件新增第三項「不由 order emulator 持有」；終態事件句移入 bullet；新增 emulated 委託／quote-quantity 委託兩 bullet；原 EN 引用 blockquote 因內容已成 bullet 移除（zh 专属排版決策，內容無損） |
| 10 | Order lifecycle | C | 散文重構為加入／更新／移除三 bullet；新增「送往外部執行客戶端的委託（order）在第一個 order event 加入」；整節重譯 |
| 11 | Each `OwnBookOrder` carries | A | 僅 `ts_last` bullet U+2011→ASCII（zh 譯文用「own book 委託」無連字符，不受影響），沿用 |
| 12 | Auditing | C | 「removed and logged as an audit error」→「removed with a warning」（記錄層級語義變更）；集合來源擴為 open＋in-flight＋active-local 三類；「submitted orders are not removed」→「non-terminal entries stay」且窗口擴為「事件處理＋venue 延遲」——重譯 |
| 13 | Querying | A | EN 無 diff，沿用 |
| 14 | Filtered views（含 `filtered_view` 段） | A | 句構改寫（giving access→The net book supports）語義不變，沿用 |
| 15 | Status and time filtering | A | 段落拆分（時間檢查句獨立成段）＋U+2011→ASCII；zh 同步拆段 |
| 16 | Binary markets | A | 尾段加 `:::warning` 容器（內容不變）；zh 同步容器 |
| 17 | （zh 專屬）導讀／譯註 | — | 導讀補「訂閱（managed book／共享訂閱）」「完整性檢查（亂序套用／序號高水位）」；譯註補本版新暫譯清單＋API 改名與高水位詞族註記 |

統計：A 9 節（#1、5、6、8、11、13、14、15、16）；B 1 節（#4，嵌於 #3 的 ## 節內）；C 6 節（#2、3、7、9、10、12）。EN 全域 U+2011 連字符清理不影響 zh 譯文（zh 原用 ASCII 連字符）。新 EN 新增 1 個 ### 節（#4）與完整性檢查 3 段全部譯出。

## 2. C 類重譯要點（每節最易錯三件事）

- **#2 Book types**：① L3 不變量句從「重新加入同一 ID」（動作）改為「同一 ID 在不同價格重複出現」（狀態）——觸發面放寬，譯回「重新加入」會窄化語義；② 冒號改句號＝兩個獨立命題（ID↔檔位對應＋搬移行為），不宜譯成因果複句；③ every→each 不改變「每檔位每筆」的逐筆追蹤語義（沿用原譯即可）。
- **#3/#4 訂閱**：① `OrderBookDepth` 是型別改名且「固定十檔」語義已棄——`up to 10 levels` 在 55c0e82053 全 docs/ 零命中，譯文不得殘留「十檔」字樣；② code comment 依本頁慣例保留英文且逐字核對（`# Depth snapshots (adapter default; venue limits apply)`）；③ 不能並存的組合是「managed 深度 vs managed delta／間隔訂閱」——unmanaged 深度（`managed=False`）可並存但不更新快取 book，漏譯會過度禁止。
- **#7 Integrity checks**：① 「套用而不是拒絕」與 `L1_MBP` 例外（過時 `QuoteTick`/`TradeTick` 跳過）是主規則＋例外結構，須一起落地；② 三種清空的方向差異——不帶 `F_SNAPSHOT` 的完整清空會把「清空的序號」設為新高水位（且先對照舊高水位檢查），帶快照旗標的清空與單側清空都保留現值，方向譯反即錯；③ 「`sequence` never regresses except across the full clears」的回退許可是「跨清空事件」，不是「除了被清空的欄位」。
- **#9 Own order book**：① 資格條件第三項「不由 order emulator 持有」與 emulated bullet「只在釋出（release）時加入」互為因果——emulated 委託不掛公開 book；② quote-quantity 委託加入時點＝數量轉為基準（base）單位的那次更新，非提交時；③ 終態事件清理是「仍可能」不是「一定」。
- **#10 lifecycle**：① 新增句主詞是「送往外部執行客戶端」的委託——與 #9 的 order emulator（本地）相對，譯成泛指「外部 client」會失對舉；② 加入時點＝該委託自己的第一個 order event（非提交動作本身）；③ Update 4 狀態／Removal 6 狀態清單逐項核對（與舊版相同，搬移進 bullet 未增減）。
- **#12 Auditing**：① 移除行為從「記為稽核錯誤」改為「附警告移除」——log 層級語義變更，不可沿用「稽核錯誤」；② 集合來源新增 active-local 委託共三類；③ 保護對象從「已提交委託」擴為「非終態條目」、窗口從 venue 延遲擴為「事件處理＋venue 延遲」——範圍擴大屬條件變更。

## 3. 新術語待辦（glossary 未收；本頁首現已括注或保留英文，禁自改 glossary）

| 新術語 | 本頁譯名 | 建議 |
|---|---|---|
| managed book／managed subscription | managed book／managed 訂閱（保留英文複合） | 沿 spec_data_testing.md 先例；建議 glossary A 表補條目明示保留 |
| interval delivery | 間隔交付（interval delivery） | 升 B 入表（`subscribe_book_at_interval` 家族） |
| full clear／snapshot-flagged clear／side clear | 完整清空（full clear）／帶快照旗標的清空／單側清空 | 升 B 入表（book 清空語境；與 cache 的清除（purge）區分） |
| snapshot report | 快照回報（snapshot report） | 可入表（report 泛指已 C 化） |
| active-local order | active-local 委託（order）（保留英文複合） | 建議 A 表補條目 |
| quote-quantity order | quote-quantity 委託（order）（保留英文複合） | 建議 A 表補條目 |
| high-water（序號語境） | 高水位（high-water） | 沿既有 B 詞「高水位（high-watermark）」詞族，無需新條（拼法差異已於譯註註記） |
| delta-managed book | 由 delta 管理的 book（描述性） | 不入表 |

## 4. 待分流清單

**無**。本輪 EN 刪除／改寫的語句——"logged as an audit error"、"Aggregated depth snapshots (up to 10 levels)"、"up to 10 levels"——在 `55c0e82053` 全 `docs/` 樹 `git grep` 零命中，屬原址改寫非移往他頁；譯文隨重譯同步，無需分流。

## 5. 未涵蓋變更

**零**。101+/45− diff 的每個 hunk 均已逐節處置（重譯／新譯／沿用不變義）；無略過、無「只改 hash」段。新節（Managed books and shared subscriptions）與完整性檢查三段新內容全數譯出。

## 6. 驗證節錄（2026-10-18）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1823 link(s) all resolve`，exit=0（corpus 全綠；本頁無新增連結，錨點連結維持原樣）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  首跑 → exit=1，1 finding：本頁譯註「見對帳 receipt」裸用 B 詞「對帳」；改為「見本頁 receipt」後重跑
  → `[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`，exit=0。本頁 0 findings（硬要求達成），corpus 亦全綠。
- 硬 gate `--drift --en-ref` 未跑（模板禁令：dirty tree fail-closed，設計行為；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作開始時 working tree 已有批次五 12 頁與並行工單未提交變更（`git status --short`：`docs-zh/concepts/` 下 actors、architecture、backtesting/execution-flow、events/index、instruments/index、options、orders/advanced、orders/index、positions、rust，`developer_guide/` 下 design_principles、testing，加上 `glossary.md`、`scripts/term_gate.py`、`scripts/test_term_gate.py` 修改與多份 `reports/docs-zh-reconciliation/` 未追蹤 receipt／consistency 檔）——屬工單宣告的已知狀態，非本工單所動。本工單僅改 `ai-analysis/docs-zh/concepts/order_book.md` ＋新增本 receipt。§6 兩 gate 在此背景下跑出 corpus 全綠（1823 links／312 B-pairs）。

## 8. 模板反饋

一項：term_gate 的 B 詞「對帳」會打到譯註裡對「docs-zh 對帳流程」的指稱（如「見對帳 receipt」）——本頁以「見本頁 receipt」規避。建議工單模板在譯註注意事項加一句：譯註內指稱對帳流程時避免裸用 B 詞「對帳」（用「receipt」「本頁 receipt」或補括注）。
