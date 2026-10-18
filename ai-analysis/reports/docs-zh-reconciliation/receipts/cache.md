# Receipt：concepts/cache.md（單頁對帳）

> 工單：docs-zh 對帳——單頁 cache · 2026-10-18
> 對照組：`docs/concepts/cache.md` @ `77ca77bd8d` → `55c0e82053`（`git diff 77ca77bd8d..55c0e82053`，94 insertions／49 deletions＝143 變更行，與派工「drift 143 行」相符；18 hunks）
> 譯文：`ai-analysis/docs-zh/concepts/cache.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: a27a9b1867f05d8f8daada3206edf3e53efc4caa`

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | 導言（# Cache＋"The cache:" 三 bullet） | A | U+2011→ASCII（in‑memory／application‑defined／caller‑serialized）；zh 側無對應字符，照舊 |
| 2 | ## How caching works | A | "when the engine processes an event" 加粗（zh 正文＋blockquote echo 同步加粗）；"published directly; `BookUpdater`" 分號改句號（zh「；」→「。」）；step‑by‑step 連字符 |
| 3 | ### Basic example | —（無 diff） | 照舊 |
| 4 | ## Configuration（含 :::tip） | A＋B | A：per‑instrument 連字符。B：新增句 "Set each capacity to a value in `[1, 1_000_000]`"——譯「將每個容量設為 `[1, 1_000_000]` 範圍內的值」（API 參數範圍） |
| 5 | ### Configuration options | A | 1‑minute／5‑minute 連字符，照舊 |
| 6 | ### Database configuration | **C** | 整節重譯（要點見 §2.1）：可恢復紀錄清單新增 instrument closes＋新增商品收盤持久化段；load_cache 段升 `:::warning`＋`LiveExecEngineConfig`→`LiveExecutionEngineConfig` 改名＋新增 Postgres 清除範圍句；新增 Postgres trader 範圍三 bullet＋資料庫遷移 `:::warning`（含 `nautilus database init`／`assign-account` bash block）；既有語義不變段（`CacheConfig` 職責、backing 本質、Rust/Python 代碼、dispose warning）對照新 EN 全節語境重核後沿用 |
| 7 | ### Accessing market data（導言） | A | "most recent entry sits at index 0" 加粗（zh＋echo 同步）；market‑data 連字符 |
| 8 | #### Bar access | B | code block 後新增去重語義段：newest-first 加粗總句＋Time bars／Non-time bars／Internal request aggregation 三 bullet＋quotes/trades 同戳累積句 |
| 9 | #### Quote ticks～#### Simple example（六小節） | —（無 diff） | 照舊 |
| 10 | ### Trading objects＋#### Orders（三小節） | —（無 diff） | 照舊 |
| 11 | #### Positions | A | retains→keeps（譯文「保留」已同義），照舊 |
| 12 | #### Accounts | B | code block 後新增 venue 查找唯一性段（`account_for_venue`／`account_id` 多帳戶時回傳 `None`，改用 ID） |
| 13 | #### Instruments | —（無 diff） | 照舊 |
| 14 | ### Purging cached data（導言） | A | Long‑running 連字符，照舊 |
| 15 | #### Targeted purges | **C** | 整節重譯（要點見 §2.2）：purge_instrument 刪除範圍改寫（transient per-instrument maps＋instrument status and close）＋新增尾句（cached orders/positions 保持索引、保留歷史查詢與已實現損益（PnL））；purge_order／purge_position 僅 reflow，對照後沿用；同節 :::warning 僅連字符清理，沿用 |
| 16 | #### Bulk purges | B | 新增 `:::warning`：`HEDGING` 虛擬翻轉（virtual flip）已關閉來源部位的保留（刪除歷史→後續成交（fill）可能被引擎拒絕） |
| 17 | #### Automatic purging in live trading | A | `LiveExecEngineConfig`→`LiveExecutionEngineConfig` 機械改名 ×3（prose＋import＋constructor，code block 內逐字）；remain→stay protected（譯文「仍受保護」已同）；live‑trading 連字符 |
| 18 | ### Custom data | A | application‑defined 連字符，照舊 |
| 19 | ### Cache vs. portfolio usage | A | Retains→Keeps（譯文「保留」已同），照舊 |
| 20 | ### Cache vs. strategy variables | A | Remains→Stays；execution‑engine／strategy‑specific／live‑trading 連字符，照舊 |
| 21 | ## Related guides | —（無 diff） | 照舊 |
| 22 |（zh 專屬）導讀 | — | 更新：容量補 `[1, 1_000_000]`；backing 配置補 Postgres 以 trader ID 為範圍共用資料庫與 `assign-account` 遷移；查詢 API 補 bar `ts_event` 去重語義與 venue 帳戶唯一查找；清除（purge）補 HEDGING 虛擬翻轉（virtual flip）來源部位（position）保留 |
| 23 |（zh 專屬）譯註 | — | 更新：容量條補範圍；backing 條補商品收盤持久化（不受 `save_market_data` 約束）＋Postgres trader 隔離清單／共用清單＋遷移順序；新增 bar 去重條、venue 帳戶查找條；purge_instrument 條改寫（暫態 map＋含收盤＋委託（order）／部位（position）保持索引）＋補 HEDGING 保留；v1 殘留檢查條照舊 |

統計（節級）：**C 類 2**（Database configuration／Targeted purges）、含新增內容 4（Configuration A＋B、Bar access B、Accounts B、Bulk purges B）、A 10、無 diff 照舊 4 群（Basic example；Quote ticks～Simple example；Trading objects/Orders；Instruments；Related guides 計入第 21 行）＋zh 專屬 2。EN 全域 U+2011 連字符清理遍布全頁，zh 側譯文除三處 blockquote EN echo（已逐一同步為新 EN 文字，含加粗與分號→句號）外無需動。

## 2. C 類重譯要點（每節最易錯三件事）

1. **Database configuration**：① "instrument closes" 是**新增**進「可恢復紀錄」清單的持久化類別（位置在 instruments 之後、accounts 之前），不是任何既有詞的改名——漏譯或併入 instruments 都會改變恢復範圍的定義；② 新段兩個條件缺一不可：「只要配置 backing 就持久化」（whenever，非「啟動時」）＋「`save_market_data` 不會約束它們」（does not gate＝否定的閘控關係，譯成「不持久化」即反義），理由子句「恢復用的快照而非有界市場資料歷史」正是它不受容量與 `save_market_data` 管的原因；③ Postgres trader 範圍的隔離清單（委託（order）／部位（position）／快照／帳戶，keyed by trader，兩 trader 可重用相同 client order/position ID）與共用清單（幣別／金融商品（instrument）／金融商品（instrument）收盤／市場資料／一般資料）**不可互換**；`flush_on_start` 只刪該 trader 的資料列；遷移順序固定＝先 `nautilus database init` 再 `assign-account`，`<ACCOUNT_ID>`／`<TRADER_ID>` 佔位符與 bash 命令逐字；warning 內 "see below" 前向引用指向同節下方 trader 範圍塊。
2. **Targeted purges**：① 刪除範圍從 "every per-instrument map" 改為 "its **transient** per-instrument maps"，且清單內 "instrument status" 擴為 "instrument status **and close**"——「暫態」限定詞與「收盤」漏任一即改變刪除範圍（暫態＝非終態運行資料，與下句保持索引的委託（order）／部位（position）相對）；② 新尾句是行為變更宣告：「已快取的委託（order）與部位（position）會保持索引，直到被另行清除（purge）」——商品清除**不再**隱含清掉歷史查詢與已實現損益（PnL）所需資料，重譯時不可把 until purged separately 譯成「永久保留」；③ 非終態列舉（initialized、submitted、accepted、emulated、released、inflight）與 :::warning（退訂再清除（purge））逐字不變——整節重譯時這兩處只核對不改寫。

## 3. 新術語待辦（glossary 未收；本頁處置如下，禁自改 glossary）

| 術語 | 本頁譯名 | 建議 |
|---|---|---|
| time bar / non-time bar | 時間 bar／非時間 bar（自然化，未括注） | 不入表——data/index.md 已有「時間 bar」自然化先例（時間 bar 配置節） |
| Renko bricks | Renko 磚（自然化） | 不入表——corpus 先例為「Renko bar」（data/index.md），磚義自明 |
| recovery snapshot | 恢復用的快照（自然化） | 不入表——「快照」已在 glossary C 表（snapshot 自然化） |
| internal request aggregation | 內部請求聚合（自然化） | 不入表——沿「bar 聚合」C 表慣例 |
| trader rows | 該 trader 名下的資料列（自然化） | 不入表 |
| trader scoping | 以 trader 為範圍的快取（trader-scoped caching）（B 表既有詞全形借用一次） | 無需新詞——glossary B 表已收 trader-scoped caching |

本頁**無建議升 B 的新詞**；instrument close（金融商品（instrument）收盤）與 virtual flip（虛擬翻轉（virtual flip））glossary 均已收錄，直接沿用。

## 4. 待分流清單

**無**。EN 本頁無內容整塊移往他頁：purge_instrument 語義改寫留在原位；`LiveExecEngineConfig`→`LiveExecutionEngineConfig` 為改名非搬移；新增段落（trader 範圍、遷移、bar 去重、venue 查找、HEDGING 保留）皆本頁新增。無「### 待分流」小節遺留。

## 5. 未涵蓋變更

**零**。18 hunks 的每個 hunk 均已逐節處置（重譯／新譯／機械套用／沿用不變義）。機械核對全部通過：code fence 內容 EN↔zh 逐位元組比對 `True`（28:28 全同，含改名後的 `LiveExecutionEngineConfig` import/constructor 與新增 bash block）；關鍵 token 計數——`LiveExecutionEngineConfig` EN=ZH=4、`LiveExecEngineConfig` EN=ZH=0（殘留零）、`[1, 1_000_000]` EN=1／ZH=3（差額＝導讀＋譯註複述，正文 1:1）、`assign-account` EN=1／ZH=3（同前）、`nautilus database init` EN=1／ZH=2（差額＝譯註）、`BINANCE-001`／`10_000`／`5_000`／`10,000` EN=ZH、`ts_event` EN=2／ZH=4（差額＝導讀＋譯註）、已實現損益（PnL）ZH=2 對 EN "realized PnL"=1（差額＝譯註）、虛擬翻轉（virtual flip）ZH=3 對 EN "virtual `HEDGING` flip"=1（差額＝導讀＋譯註）；全頁 U+2011 掃描零命中；可恢復紀錄清單新句、容量範圍句、三處加粗（引擎處理事件時／最新的條目位於索引 0／每個 bar 型別內最新在前）逐字在檔。

## 6. 驗證輸出節錄（2026-10-18）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1823 link(s) all resolve`，exit=0（corpus 全綠；編輯前後各跑一次計數一致，本頁未動任何連結）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → 首跑 exit=1：1 finding——**本頁 1**（導讀「來源部位的保留」裸用 B 詞「部位（position）」，新增句筆誤）；修復（補「部位（position）」括注）後重跑 → `[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`，exit=0。**本頁 0 findings 達成**（硬要求），corpus 同步全綠。
- 硬 gate `--drift --en-ref` 未跑（模板禁令：dirty tree fail-closed 為設計行為；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作開始時 working tree 已有批次五未提交變更（派工單明示為已知狀態）：`git status --short` 顯示 15 個 docs-zh 頁面修改（actors／architecture／backtesting/execution-flow／custom_data／events/index／instruments/index／options／order_book／orders/advanced／orders/index／positions／rust／developer_guide/design_principles／releases／testing）＋`glossary.md`＋`term_gate.py`／`test_term_gate.py`＋多份 consistency 報告與 receipts 未追蹤檔。本工單僅改 `ai-analysis/docs-zh/concepts/cache.md` ＋本 receipt，未觸及其他檔案；收尾時除這兩檔外狀態與開始時相同。term_gate 兩次執行（1 finding→0）均只涉及本頁，結論不受並行狀態影響。

## 8. 模板反饋

無新反饋。本頁確認兩個既有慣例運作良好：① zh 專屬 blockquote EN echo 需隨 EN 加粗/標點變化逐一同步（本頁 3 處），建議後續工單在「機械核對」清單明列 echo 數量；② 術語密集的新增段（本頁 trader 範圍三 bullet）在 term_gate 首跑常暴露漏注——先跑 gate 再寫 receipt 的順序值得保持。
