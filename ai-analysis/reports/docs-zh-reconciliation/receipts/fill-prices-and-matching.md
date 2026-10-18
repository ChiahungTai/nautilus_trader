# Receipt：concepts/backtesting/fill-prices-and-matching.md

> 工單：docs-zh 對帳——單頁 · 2026-10-18
> 對照組：`docs/concepts/backtesting/fill-prices-and-matching.md` @ `77ca77bd8d` → `55c0e82053`（`git diff 77ca77bd8d..55c0e82053`，68 insertions／33 deletions，11 hunks）
> 譯文：`ai-analysis/docs-zh/concepts/backtesting/fill-prices-and-matching.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: ce19a6564f53a88335626fd144ad033c6a537737`
> 風險等級：中高——本頁高密度價格/費用/精度計算（殘餘成交價規則、`FIXED_PRECISION` 兩層驗證、`fee_model` 算例），C 類從寧認定、逐字核對

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | Intro 首段（immutable 句） | A | 「不可變」加粗＋句號改冒號（`. Simulated`→`: simulated`），語義等值；EN 引文 blockquote 逐字同步新 EN；清理跨行重複括注 artifact（見 §6） |
| 2 | Fill price determination 導句＋L2/L3 表 | A | 表內 `limit‑style` 連字符正規化（U+2011→U+002D）×4，語義不變，ZH 不動 |
| 3 | L1 books（表＋殘餘規則＋trade 規則） | C | 整節對照重譯（見 §2 要點 1）；表四列 EN 無 diff 沿用 |
| 4 | Triggered market-order fills with bars | 無 diff | 不動 |
| 5 | Price protection（含 code block） | A＋B | 首詞 **Price protection** 加粗；code block 增 `from decimal import Decimal`＋`from nautilus_trader.execution import MakerTakerFeeModel`＋`fee_model=MakerTakerFeeModel(Decimal("0"), Decimal("0"))`（逐字複製，機械核對＝IDENTICAL）；`remain`→`stay` 同義（維持→保持）；兩句邊界時點改 bullets＋`price_protection_points=0` 停用句獨立成段（格式重排，語義不變） |
| 6 | Order book immutability（含 code block） | B | code block 同上新增 Decimal／`MakerTakerFeeModel`／`fee_model`（逐字複製＝IDENTICAL）；prose 無 diff 沿用 |
| 7 | L1 passive fills 表＋例子 | A | 連字符正規化＋`remain open`→`stay open` 同義，ZH 不動 |
| 8 | Trade consumption | A | `every order`→`each order` 同義，ZH 沿用（每張） |
| 9 | Limitations | A | **available size**／**order priority** 加粗（ZH 可用量／優先序同步加粗；EN 引文 blockquote 逐字同步）；`remained`→`stayed` 同義 |
| 10 | Precision requirements | C | 整節重譯（見 §2 要點 2）：首段概括句→`FIXED_PRECISION` 兩層規則；表頭「不匹配的後果」→「無效精度的後果」；表六列內容 EN 無語義變更（僅 Generated fill 列分號改句點）沿用；「連續 20 次」加粗；`Bar.volume` 段加 **Bar volume** 粗體標籤 |
| 11 | （zh 專屬）導讀／譯註 | — | 導讀補「L1 殘量差一 tick 帶三個防護條件」「`FIXED_PRECISION` 兩層規則」兩處括注；譯註新增殘餘規則三條件、精度兩層規則兩條，既有三條保留 |

統計：C 2 節（#3、#10）；B 元件 3 個（#5/#6 code block 增量＋#10 新語境段落隨 C 重譯）；A 6 節（#1、#2、#7、#8、#9＋#5 的加粗/bullets 元件）；無 diff 1 節（#4）。三個 python code block 與 EN 逐字一致（機械驗證 IDENTICAL×3）；EN 全部 34 個 inline code token 在 ZH 零缺失（機械清單比對＝none）；EN 數字字面值全數在 ZH（含 1.0000／0.500／17／18／20／970／100.10／100.05／100.00 等）。

## 2. C 類重譯要點（每節最易錯三件事）

- **#3 L1 books**：① 殘餘規則語義變更——舊「價格保護可阻止該殘餘成交」→新「引擎將殘量以差一 tick 較差價格成交（fill），**除非**該價格會」觸發三條件之一（越過價格保護邊界／越過 `min_price` 或 `max_price`／觸及金融商品（instrument）不允許的零或負價格）——沿用舊譯單條件句＝漏掉兩個新防護條件；② trade 規則句拆兩句且限定詞收緊——「以該 trade 的量作為數量上限」→「**該次成交（fill）的**數量，以該筆 trade 的量為上限」（上限作用於單次 fill 非 order 剩量）；③ `displayed L1 size` 括注從 display quantity 校正為 displayed size（EN 用詞如此，B 詞對精確匹配）。
- **#10 Precision requirements**：① 兩層規則不可混——未超過建置 `FIXED_PRECISION`：接受**較低或相等**精度、拒絕較高（補零亦然，`1.0000` 對精度 3 無效）；DeFi 建置（可高於 `FIXED_PRECISION`）：委託（order）欄位要求**精確精度（exact precision）**（要求 18 時 17 與 0 皆拒）、市場資料欄位恆須完全相符——層別＋方向（較低/較高/精確）任一錯置即規則反轉；② 非整數成交精確值例——數量 `1` 部分成交（fill） `0.500` 回報 `0.500` 已成交（fill）＋`0.500` 剩餘（兩個 0.500 缺一即錯）；③ 舊首段「價格與數量必須使用…`price_precision` 與 `size_precision`」已被刪除改寫——不可保留舊概括句（對 DeFi 商品已不成立）。

## 3. 新術語待辦（glossary 未收；本頁已括注，禁自改 glossary）

| 新術語 | 本頁譯名 | 建議 |
|---|---|---|
| exact precision | 精確精度（exact precision） | 升 B 入表（DeFi 建置委託欄位驗證語境；與 B 詞「精度模式（precision mode）」家族相鄰；本頁 2 處全括注） |
| deterministic residual rule | 確定性的殘餘規則（描述性複合；確定性＝C 詞） | 不入表 |
| Bar volume | Bar 成交量（描述性標籤） | 不入表 |

**glossary 反饋（模板反饋）**：無新衝突；`displayed size`／`display quantity` 兩詞對同譯「顯示量」、括注分流，本頁依 EN 原詞逐處匹配（殘餘規則段用 displayed size、精度表用顯示數量）——後續頁若有同形情境依此先例。

## 4. 待分流清單

無——diff 無 EN 內容移往他頁（殘餘規則三條件為就地改寫；精度新段為就地展開）。

## 5. 未涵蓋變更＝零聲明

EN diff `77ca77bd8d..55c0e82053`（68 insertions／33 deletions，11 hunks）已全數處置；無遺漏 hunk，無 EN 變更未落入 §1 表。

## 6. 非 EN 驅動修復（既存 artifact，僅本頁內）

| 位置（舊檔行） | artifact | 處置 |
|---|---|---|
| L13-14 | 「模擬委託（order）（order）」跨行重複括注（intro） | 隨 #1 A 類編輯修復 |
| L64-65 | 「委託（order）（order）」跨行重複括注（L1 trade 規則段） | C 重譯時消除 |
| L116-117 | 「部分成交（fill）（fill）」跨行重複括注（價格保護） | 隨 #5 A 類編輯修復 |
| L191 | 「成交（fill）量」誤注——bar volume 誤套 fill 括注 | C 重譯時校正為「成交量」（呼應新 EN **Bar volume** 標籤） |
| L60 | `displayed L1 size` 括注誤用 display quantity | C 重譯時校正為 displayed size（見 §2） |

## 7. 驗證輸出節錄

- baseline（編輯前實跑）：`link_check.py` exit 0 → `[OK] link_check: 1832 link(s) all resolve`；`term_gate.py` exit 0 → `[OK] term_gate: 319 strict B-pairs, 0 bare occurrences`
- after（編輯後實跑）：
  - `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0，`[OK] link_check: 1832 link(s) all resolve`
  - `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit 0，`[OK] term_gate: 319 strict B-pairs, 0 bare occurrences`（corpus 全綠；本頁硬要求＝0 findings）
  - 頁級孤立複驗（term_gate 同邏輯單頁重跑）→ exit 0，`page findings: 0`
  - code block 機械核對：EN/ZH 各 3 個 python block 全部 `IDENTICAL`（含新增 Decimal／MakerTakerFeeModel／fee_model 三處）
  - inline token／數字核對：EN 34 個 inline code token 在 ZH 缺失＝none；EN 數字字面值（0／0.01／0.500／1／1.0000／1.00／100／100.00／100.05／100.10／102／17／18／2／20／3／30／50／90／970／98）全數在 ZH（6 個帶句點誤捕項已以 rg 逐項複核命中）
- `--drift --en-ref` 依工單禁跑（dirty tree fail-closed 為設計行為；commit 後由主 session 統一驗）。

## 8. 並行變更聲明

working tree 於本 session 開始時已有同波次多頁未提交變更（`ai-analysis/docs-zh/` 下 actors、architecture、cache、positions、trade-execution 等 17+ 檔 M 狀態；`ai-analysis/glossary.md` 亦有並行未提交變更——paper trading 補條、provenance 語境分化等，本 session 讀到的已是該版本，非本單所為），屬已知狀態。本工單僅變更 `ai-analysis/docs-zh/concepts/backtesting/fill-prices-and-matching.md`（50 insertions／25 deletions）＋本 receipt 兩檔；未動 EN、README、glossary、其他頁。
