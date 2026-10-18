# Receipt：concepts/orders/advanced.md（W2a 尾批 A）

> 工單：docs-zh 對帳——單頁（W2a 尾批 A）· 2026-10-17
> 對照組：`docs/concepts/orders/advanced.md` @ `a878206761` → `55c0e82053`（`git diff a878206761..55c0e82053`，225 insertions／69 deletions）
> 譯文：`ai-analysis/docs-zh/concepts/orders/advanced.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 1a6fbc942d1b145041380ed25a830159b4dd8cf7`
> 頁域提示覆核：工單「進階委託——post-only/reduce-only/iceberg/trailing-stop」為 orders 群描述；本頁實際內容＝order list／連動（OTO/OCO/OUO）／bracket，post-only/reduce-only 僅以執行指令身分出現（bracket 預設 `post_only`／exit 腿 `reduce_only`），iceberg/trailing-stop 不在本頁（屬 orders 群其他頁）。

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低；條件與觸發語義從寧認 C。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | Intro ＋ `OrderList`/`ContingencyType` warning | A | every→all（「每個」→「所有」）；EN 引言句無 diff，blockquote 引文＋譯文沿用 |
| 2 | Order lists（含 Mixed-instrument caveats 五 bullet） | A | 語義不變，僅結構化：段落切分（代表 `instrument_id` 獨立成段）、bullet 加粗 lead-in（**交易前檢查**／**累計風控檢查**／**快取查詢**／**部位（position）ID**／**adapter 批次**）、分號改句號；譯文套用新結構 |
| 3 | Contingency types（三定義＋FIX info） | A | 加粗與冒號位置調整＋U+2011→ASCII 連字符，沿用 |
| 4 | Strategy-managed contingencies（新節） | B | 全新翻譯：`StrategyConfig.manage_contingent_orders`、命令先走正常執行路徑再呼叫特定／彙總 handler、`OrderEmulator` 永遠擁有 active-local 委託、不新增原生支援也不提交非 active-local OTO 子單 |
| 5 | OTO intro（**OTO sequence**＋handler 段） | A | 加 lead-in 標籤「**OTO 序列**」；handler 段逗號改句點，沿用 |
| 6 | OTO > Child sizing（新節） | B | 全新翻譯（見 §2 #1） |
| 7 | OTO > Required sizing state（新節） | B | 全新翻譯（見 §2 #2） |
| 8 | OTO > Child lifecycle（新節，含五列表） | B | 全新翻譯（見 §2 #3） |
| 9 | OTO > Trigger models（info admonition＋表） | A | 分號改句點；`OtoTriggerMode` 語義不變，沿用 |
| 10 | OTO > `support_contingent_orders` 段落群（Parent capacity／Child lifecycle bullets／Quantity units 四 bullet／reduce-only 追蹤＋OHLC bar 內成交） | B | 全新翻譯（見 §2 #4） |
| 11 | OTO > Enforcing a full-fill trigger（lead-in＋四步驟＋warning） | C | 節內混合 A（四步驟不變）＋C（warning 語義改寫）→ 整節重譯：舊「目前回測模式不保證子單數量跟隨每次部分成交」改為「回測中啟用強制的 reduce-only 子單會追蹤可用部位數量（受父單上限約束）；其他子單不自動跟隨」——誰追蹤什麼的斷言改變 |
| 12 | OCO | C | 整節重譯：段落重構為「**取消歸屬**」三 bullet（回測本地撮合／本地 order manager／啟用 strategy 管理）＋新增非 active-local 取消條件；舊句語義保留但呈現重組，屬取消觸發語義從寧 |
| 13 | OUO > Updates after a sibling fill | C | 整節重譯：舊段落重構為「**兄弟目標**」＋兩 bullet＋新增 strategy 管理句；取消／更新觸發條件從寧 |
| 14 | OUO > Backtest reduce-only resizing（新節） | B | 全新翻譯（見 §2 #5） |
| 15 | OUO > Backtest cancellation at zero capacity（新節） | B | 全新翻譯（見 §2 #6） |
| 16 | Constructing contingent orders | A | 結構化：**分組既有委託（order）**（Rust／Python bullet）＋**驗證限制** lead-in；「目前的模型」→「模型」、every→all/each；舊 standalone EN blockquote（These grouping paths…）併入 lead-in 句（EN 已不再單獨引出，見 §6 偏差） |
| 17 | Bracket orders（含 Example 與 code） | A | U+2011→ASCII；Example 段縮短＝頁內去重（defaults 資訊保留於節首段，非移往他頁）；code block 逐字核對不變 |
| 18 | Related guides | A | EN `../execution.md`→`../execution/`；zh 原已指 `execution/index.md`，沿用 |

統計：A 8 節（#1、2、3、5、9、16、17、18）；B 7 節（#4、6、7、8、10、14、15——皆全新段落）；C 3 節（#11、12、13——節內混合或觸發語義從寧）。新 EN 新增節 7 個全部譯出（#4、6、7、8、10、14、15）；EN 全域 U+2011 連字符清理不影響 zh（zh 原用 ASCII）。

## 2. C 類重譯要點／B 類高風險節最易錯三件事

- **#6 Child sizing（B，條件＋捨入）**：① cap 公式是「子單已成交數量 **加上** 經手續費調整的部位數量」——漏「加上」會變成取小；② 三步驟有先後（cap→捨去至 size increment 倍數→低於最小量視為零），且「When configured」只限定第三步；③ 「the calculation does not round position or account state」＝計算不動部位／帳戶狀態，殘餘部位保持開倉無覆蓋——不是引擎拋棄殘餘。
- **#7 Required sizing state（B，失敗分級）**：① 只有「部位 ID 衝突」中止**該父事件**處理；其他缺失只讓**該子單**不變、其餘子單繼續——兩種失敗範圍不同；② 「cached ownership」譯「快取中的歸屬」（自然化），不用 B 詞「所有權（ownership）」（Rust 語境）；③ 四個前提條件中「positive size increment」是正性檢查。
- **#8 Child lifecycle（B，表五列）**：① 「parent or execution spawn」兩列的主語是父單或執行衍生群組（execution spawn）整體仍在運作／關閉；② 「submits it once」的 once 不可漏（防重複提交）；③ 子單成交或更新不立即重算目標——重算由下一個父事件觸發。
- **#10 support_contingent_orders（B，容量與單位換算）**：① Parent capacity 兩態：運作中＝自身數量；取消／到期／減量至已成交後＝已成交數量；② `OtoTriggerMode.FULL` 下「父單減量至已成交數量即完結並釋放」與「父單取消／到期則取消持有子單」是兩條不同路徑，後者使部分成交父單的成交不留下子單；③ quote→base 換算順序：自身價格→觸發價→父單 book 最佳買／賣價；一經換算即持有 base 數量，之後換算不得超過父單成交；反向金融商品無換算。
- **#14 reduce-only resizing（B，傳播規則）**：① 傳播對象需同時滿足「未成交且非 active-local」＋「同金融商品 book 上的被動掛單」；② 兄弟數量三規則（先加自身歷史成交→套父單已成交上限→不得低於自身歷史成交）；③ 傳播本身不觸發撮合、調整後數量以 base 計且觸發時不再換算。
- **#15 zero capacity（B，兩種取消）**：① 「無剩餘容量」＝連兄弟一起取消且**不**調整兄弟數量（含接受事件未送達者）；② 「只耗盡自身父單配額」＝先調整至已成交數量再取消——順序不可倒。
- **#11 warning（C）**：新斷言分兩群——啟用強制的 reduce-only 子單「會」追蹤可用部位數量（受父單上限約束）；其他子單不自動跟隨。譯成籠統「子單不跟隨」即回歸舊語義錯誤。
- **#12/#13（C）**：OCO／OUO 的 strategy 管理分支只作用於「未成交且非 active-local」的兄弟；OUO 等量同儕不保比例的舊語義保留。

## 3. 新術語待辦（glossary 未收；本頁譯法如下，禁自改 glossary）

| 新術語 | 本頁譯名 | 建議 |
|---|---|---|
| execution spawn | 執行衍生群組（execution spawn） | 升 B 入表（`exec_spawn_id` 綁聚主委託＋衍生委託群組；execution/algorithms.md 語境相鄰） |
| sizing（child sizing） | 數量計算（描述性，未括注） | 可維持自然化；若入表建議「定量（sizing）」 |
| resize／resizing | 調整數量／數量調整（描述性） | 與 sizing 同族，維持自然化 |
| strategy management | strategy 管理（strategy 為 A 詞，未另括注） | 維持現狀即可 |
| reduce-only enforcement | reduce-only 強制（對應 `use_reduce_only`） | 維持現狀（reduce-only 沿 corpus 保留英文慣例） |
| parent allowance | 父委託（parent order）配額（描述性） | 不入表（與 C 表「寬限（allowance）」不同語境） |
| release（OTO 釋放語境） | 釋放（沿用本頁既有） | glossary release 條目目前僅列 emulation／execution algorithm 數量（釋出）與資源（釋放）兩語境，建議補註 OTO 釋放語境譯「釋放」 |
| best bid／best ask | 最佳買價／最佳賣價（自然化，同 order_book.md） | 已有慣例，無需入表 |

## 4. 待分流清單

無。EN 內容無移往他頁者；Example 段刪除的 defaults 句為頁內去重（資訊仍在同節首段）。

## 5. 未涵蓋變更＝零聲明

`git diff a878206761..55c0e82053 -- docs/concepts/orders/advanced.md` 所有 hunk 皆已處置（§1 表 #1–#18）；無未譯 hunk、無略譯節。

## 6. 偏差記錄

- **#16 blockquote 併入**：舊譯以 standalone EN blockquote 引出「These grouping paths do not create parent or linked-order relationships」；新 EN 已將該句併入「**Validation limits**:」lead-in，譯文跟隨新結構（blockquote 移除、句子保留為 lead-in），非內容刪減。
- **同頁錨點**：EN `[Backtest reduce-only resizing](#backtest-reduce-only-resizing)` 改指譯文自身中文標題錨點 `#回測-reduce-only-數量調整`（live.md 先例；networking/event_sourcing/logging 採「指 EN 路徑」先例——兩慣例並存，本頁因目標節就在同頁譯文內，取 live.md 形）。已寫入譯註。
- **跨頁錨點**：positions.md `#base-currency-commissions` 與 bar-execution.md `#ohlc-price-simulation` 指 EN 原文路徑＋EN 錨點（strategies.md 先例）；ZH bar-execution.md 的對應節「OHLC 價格模擬」存在，鏈結文字用中文名。

## 7. 驗證輸出節錄

- baseline（工作前）：`uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0，`[OK] link_check: 1795 link(s) all resolve`；`term_gate.py` → exit 0，`[OK] term_gate: 302 strict B-pairs, 0 bare occurrences`
- 初版譯文：link_check exit 0（1818 links all resolve）；term_gate exit 1（22 findings，全在本頁：B 詞與括注之間換行 12、裸「成交」語句 3、裸「連動委託」2、譯註裸「執行演算法」／「釋出」等 5）→ 逐處修正（換行重排、補括注、譯註改寫）
- 最終：`uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → **exit 0**，`[OK] term_gate: 302 strict B-pairs, 0 bare occurrences`；`uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → **exit 0**，`[OK] link_check: 1818 link(s) all resolve`
- 連結數 1795→1818（+23）：本頁新增 3 個錨點連結（positions.md／bar-execution.md／同頁中文錨點）＋並行頁面新增連結（見 §8；gate 計數為 corpus 全量）
- 語義 gate 硬要求：本頁 0 findings ✓（corpus 0 findings）；未跑 `--drift --en-ref`（dirty tree fail-closed，設計行為；commit 後由主 session 統一驗）

## 8. 並行變更聲明

工作期間（2026-10-17）其他 docs-zh 頁面同時被平行工單修改：`concepts/actors.md`、`concepts/architecture.md`、`concepts/options.md`、`concepts/positions.md`、`concepts/rust.md`、`developer_guide/design_principles.md`（各自 receipt：actors／options／positions／rust-concepts／dg-design-principles 等）。本 receipt §7 的 gate 計數（1818 links／302 pairs）為含平行頁面的 corpus 全量快照；本頁對計數的貢獻＝新增 3 個連結、0 個 term findings。gate 計數差異先歸因平行頁再解讀。
