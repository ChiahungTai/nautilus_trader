# consistency 六維單檔檢查：reports.md（concepts）

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/reports.md` | **評分**: 96/100

檢查基準：全文完整讀取（471 行，非 diff）；對照 EN 原文 `docs/concepts/reports.md`（455 行）@ `55c0e82053`（blob `cc6e611baca2bf9353ede39fca940a432bd560da`）；14 個 code fenced block 以正則抽取逐位元組比對（14/14 相同）；真實 markdown 標題（排除 code fence）機械抽取比對（EN 21 ↔ ZH 24，含 3 個 ZH 專屬節）；`:::` directive 序列比對；頁內所有相對連結與錨點以腳本解析（17 個連結實例／13 個唯一目標全數存在）；舊語義殘留掃描 rg 機械執行（ZH 本檔＋docs-zh corpus＋EN 三面）；R5 五項對 receipt（`receipts/reports-concepts.md` §C 類）逐項獨立複核，禁抄結論、全部自行對 EN 驗證；crates/ 取證 `AccountType` enum 與 `PortfolioStatistic` 分類機制碼。跨頁對照對象：`ai-analysis/docs-zh/concepts/positions.md`（快照節 218-233）、`execution/index.md`（快照邊界 160）、`portfolio.md`（統計類別 231-242）、`cache.md`（統計語彙 415/478）、`glossary.md`，EN 對應節同步對照。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `cc6e611baca2bf9353ede39fca940a432bd560da`（4 行）：`git hash-object docs/concepts/reports.md` 實算完全一致（exit=0）；`git status --porcelain docs/concepts/reports.md` 零輸出（working tree 乾淨）；`git ls-tree 55c0e82053` 與 `HEAD` 的 blob 同為該 hash——對齊以來 EN 零 drift，freshness 宣稱準確（indexed identity 對比，非 HEAD-only）。
- code fenced blocks：EN 14 ↔ ZH 14（python×13、bash×1），逐一 byte diff **14/14 IDENTICAL**（247/179/167/318/269/477/680/436/313/183/351/54/820/752 bytes）——`uv pip install --pre "nautilus_trader[visualization]"`、五個 `stats_*` 統計鍵（`"PnL (total)"`、`"Win Rate"`、`"Sharpe Ratio (252 days)"`、`"Profit Factor"`、`"Long Ratio"`）、`# Needed for NETTING OMS totals` 註解全部逐字隨塊保真。
- 舊語義殘留掃描（rg，本檔 0 命中＝過，exit=1）：`不使用快照|永不重開|恰好歸屬一個類別|SPOT` 本檔 0 命中；前三舊短語擴及 `ai-analysis/docs-zh/` 全 corpus 亦 0 命中；EN 獨立掃 `not used|never reopened|exactly one category|SPOT` 於 `docs/concepts/reports.md` 0 命中——雙語兩面皆無舊語義殘留。變體補掃 `恰好|唯一 ID|唯一ID` 本檔 0 命中（表中「唯一…識別碼」為 unique identifier 直譯，非舊「唯一 ID 永不重開」語義）。
- 標題骨架：真實 markdown 標題 EN 21 ↔ ZH 24——ZH 增設 導讀（7）、正文（11）、譯註（458）三節，其餘 21 節與 EN 1:1 且順序全同（見第 3 節）。
- `:::` directive 序列：EN `[warning, info, info]` ↔ ZH `[warning(224), info(329), info(444)]`，順序一致。

### 1. 自洽性 ✅

- **報表語彙貫穿**：五種報表名稱在 H3、導讀（9 行「五種報表（委託（order）／委託（order）成交（fill）／成交（fill）／部位（position）／帳戶）」）與正文互指（87 行「欄位與**委託（order）報表**相同」回指 H3）全頁單一用名；「報表（report）」與「結單（broker statement）」語彙分明——本頁 EN 無 "statement"，ZH 無「結單」（rg 0 命中），帳戶報表（account report）正確歸 report 家族。
- **損益（PnL）語彙**：已實現損益（PnL）／未實現損益（PnL）／歷史損益（PnL）與表格欄位 `realized_pnl`／`realized_return` 譯述（158-159 行）介面一致；成本貨幣（cost currency）在 158、220、235、240 行四處單一用名。
- **快照語彙**：快照（C 表自然化，無需括注）、歸檔週期（archived cycle，glossary.md:393-394 C 表詞對）本頁自洽——167-168、259、260 行三處「歸檔」家族一致；`is_snapshot` 欄位名保留原文。
- **統計類別語彙**：323 行「已實現損益（PnL）、報酬或部位（position）」三類別與 318-320 行 `stats_pnls`／`stats_returns`／`stats_general` 及 331 行 portfolio 連結的敘事閉環；「投資組合（portfolio）統計」（309 行 H3）與 portfolio.md 頁名家族一致。
- OMS 首現模式與 corpus 慣例一致：導讀（9 行）裸用「兩種 OMS」、正文首現（226 行）採全稱「委託（order）管理系統（order management system，OMS）」——與 positions.md 完全同款（該頁導讀 9 行裸用、正文 13 行全稱），譯註 463 行宣稱屬實。

### 2. 矛盾性 ✅（工單 #10 跨頁互證過關）

- **#10 warning 與快照考量節的表面張力實為 EN 刻意結構**：warning（224-229 行）「已平倉的部位（position）以同一 ID 重開（reopen）時，部位（position）快照會保留歷史損益（PnL）——無論 `NETTING` 或 `HEDGING`…皆適用」是**通用保留語義**（兩種 OMS）；快照考量節（259 行）「在 `NETTING` OMS 下，準確的**金融商品（instrument）總計**需要…加總」與整合節（456 行）「在 `NETTING` OMS 下準確的損益（PnL）報表所必需」是**NETTING 特定的總計需求**——範圍詞（總計／報表）精確區分兩層，EN 218-222 ↔ 251-253 ↔ 448 逐點同構，非矛盾。
- **跨頁與 positions.md 成稿同源互證**：ZH positions.md:222「當一筆成交（fill）以同一 ID 重開（reopen）已關閉的部位（position）時，執行引擎（execution engine）會在開啟下一個週期前封存已關閉狀態。**這同時適用於 `NETTING` 與 `HEDGING` 兩種 OMS**」↔ 本頁 warning「無論 `NETTING` 或 `HEDGING`…皆適用」——條件（同一 ID 重開已關閉部位）、結果（快照保留歷史 PnL）、適用範圍（兩種 OMS）三要素同源一致；EN 兩源（positions.md:260-261 "This applies to both `NETTING` and `HEDGING` OMS" ↔ reports.md:218-219 "in either `NETTING` or `HEDGING` OMS"）亦同構。導讀（9 行）括注已同步新語義（「同一 ID 重開（reopen）時快照保留歷史損益（PnL），兩種 OMS 皆適用」）。
- **與 execution/index.md 快照邊界語彙互證**：該頁 160 行「觸及較早週期的作廢（void）會跨越週期邊界重建部位（position），移動其封存快照所描述的邊界……已實現損益（PnL）對每個週期只計一次」與本頁快照語義相容（本頁不涉及作廢更正，介面由 positions.md:233 承接），「只計一次」原則兩頁同向。
- **與 cache.md／portfolio.md 統計語彙互證**：portfolio.md:231「`stats_pnls`、`stats_returns` 與 `stats_general`」三類別名與本頁 318-320 逐字同族；portfolio.md:235「統計只在覆寫了對應方法之處貢獻值」與本頁 323 行「計入所有它有實作計算的類別」同一機制兩面表述，語義等價（見 R5 #2 碼源佐證）；cache.md:415/478「委託（order）統計／部位（position）統計」為快取計數語境（`orders_open_count()` 等），與投資組合統計不同概念、無語彙衝突。
- 頁內無自相矛盾；帳戶報表 190-191 行 venue/`account_id` 優先序與丟棄欄位清單（123、168-169 行）敘事封閉。

### 3. 順序 ✅

- EN 全部 21 個真實標題（1 H1＋9 H2＋11 H3）在本頁 1:1 存在且順序一致：Reports→報表（Reports）、Overview→總覽（15）、Available reports→可用報表（32）、Orders report→委託（order）報表（37）、Order fills report→委託（order）成交（fill）報表（75）、Fills report→成交（fill）報表（90）、Positions report→部位（position）報表（125）、Account report→帳戶報表（174）、PnL accounting considerations→損益（PnL）會計考量（211）、Position-based PnL→基於部位（position）的損益（PnL）（215）、Multi-currency accounting→多幣別會計（231）、Snapshot considerations→快照考量（257）、Backtest post-run analysis→回測執行後分析（285）、Accessing backtest results→存取回測結果（289）、Portfolio statistics→投資組合（portfolio）統計（309）、Visualization→視覺化（334）、Report generation patterns→報表產生模式（378）、Live trading→即時交易（live trading）（380）、Performance analysis→績效分析（412）、Integration with other components→與其他元件整合（449）、Related guides→相關指南（466）。
- ZH 增設節位置與 sibling 頁模板一致：導讀（7）、正文（11，承載 EN intro 段）、譯註（458，倒數第二 H2）。
- `:::` directive 序列兩側完全相同：warning（224↔EN 217）→ info（329↔EN 319）→ info（444↔EN 434）。

### 4. 自包含 ✅（writer 宣稱新增連結驗證通過）

- 同頁/跨頁錨點 3 條全數存在於 EN 目標頁：`#position-snapshotting`（**writer 宣稱新增**；228、261 行兩處 → `docs/concepts/positions.md:247` `## Position snapshotting`）、`#supported-conversions`（239 行 → `docs/concepts/portfolio.md:12`）、`#portfolio-statistics`（331 行 → `docs/concepts/portfolio.md:289` `## Portfolio statistics`）。
- 相對路徑全數解析（腳本機械驗證，17 個連結實例 exists=True）：檔頭 `../../glossary.md`、`../../README.md` 實存；正文/相關指南/譯註全部指向 `../../../docs/concepts/...` EN 路徑（reports.md 自指、visualization.md、portfolio.md、positions.md、cache.md、backtesting/ 目錄），譯註 460 行宣示此改寫規則。
- 對外 URL：本頁 **0 條**（rg `https?://` 0 命中），無不完整外連問題。
- 讀者無需外部資訊即可理解：五種報表欄位、PnL 三因子（部位計算/幣別/快照）、統計三類別均在本頁或明確連結的 EN 頁閉環。

### 5. 精準度 ✅（R5 #2/#3/#4 全過）

- **#8 `account_type` 例舉**：199 行「帳戶類型（例如 CASH、MARGIN）」逐字對 EN 191 行 "Type of account (for example, CASH, MARGIN)"；`SPOT` 全檔 0 命中；譯註 463 行列舉值清單同步含 `CASH`／`MARGIN`。碼源佐證：`crates/model/src/enums.rs:79` `pub enum AccountType { Cash = 1, Margin = 2, Betting = 3, Wallet = 4 }`——CASH／MARGIN 為有效例舉、無 SPOT 變體。
- **條件句逐字**：87 行 `filled_qty > 0` 與 EN 81 行逐字相同（含運算子兩側空格）。
- **丟棄欄位名**：123 行 `type`（成交（fill）報表）；168-169 行 `signed_qty`、`base_currency`、`quote_currency`、`settlement_currency`（部位（position）報表）——四欄位名逐字對 EN 163 行。
- **#9 PnL intro 新句**：213 行「損益（PnL）會計取決於部位（position）計算、幣別與快照。」＝ EN 206 行 "PnL accounting depends on position calculations, currencies, and snapshots."——三因子對應下文三小節，無舊「審慎考量」框架殘留。
- **#14 統計類別新語義**：323-324 行「每個統計量會計入所有它有實作計算的類別：已實現損益（PnL）、報酬或部位（position）；自訂統計量可計入多個類別。」兩句齊備、語序對 EN 316-317；金句 blockquote（326-327 行）ws-normalized 逐字對 EN。碼源佐證：`python/nautilus_trader/analysis/statistic.py:33-35` docstring "override the calculation methods for the input categories the statistic supports … a statistic contributes a value only where it overrides the matching method"，三個分類方法 `calculate_from_returns`（:64）／`calculate_from_realized_pnls`（:80）／`calculate_from_positions`（:96）——譯文語義與機制碼吻合。
- **API 名抽查**：`ReportProvider` 五個 `generate_*_report` 靜態方法、`Position.unrealized_pnl(last)`（218 行）、`Portfolio.realized_pnls(target_currency=...)`（237 行）、`Order.to_dict()`（73）/`OrderFilled.to_dict()`（123）/`Position.to_dict()`（168）、`cache.get_xrate()`、`Money.from_decimal`、`create_tearsheet`／`create_equity_curve`、`DataActor`／`TimeEvent`——正文 API 名與 EN 逐字同、code block 內者隨 14/14 byte diff 保真；譯註 464 行「僅使用 v2 頂層 import（`nautilus_trader.analysis`／`.model`／`.common`）」逐塊核實屬實。
- 譯註五條宣稱逐條核實：連結改寫規則（460）、索引欄清單（461——`client_order_id` 55、`position_id` 144、`ts_event` 197 三處均標「索引——」）、統計鍵保留（462）、列舉值保留＋OMS 全稱慣例（463）、v2 import 查證（464）——全數屬實。
- 金句 blockquote 三處（27、171-172、326-327 行）ws-normalized 逐字對 EN 現文（"Each method…"／"Snapshot rows are indexed…"／"Each statistic contributes…"）。

### 6. Signal/Noise ✅

- High Signal 充分：本頁承載不可從 API 簽名推得的行為契約——快照保留語義（#10 反轉後的正確條件：**已平倉**＋**同一 ID** 重開）、NETTING 總計需加總歸檔週期、統計貢獻機制（有實作才計入、自訂可跨類別）、pandas 惰性 import 邊界、`venue`/`account_id` 優先序——全為 high signal。
- 導讀（9 行）一段完成本頁定位且與實際節構逐項對映（五種報表→PnL 會計→回測執行後分析→產生模式→整合），#10 新語義括注已同步。
- Low Noise 控制良好：四張欄位表逐欄譯且欄位名/enum/統計鍵保留原文；code block 為 EN 逐字鏡像；譯註五條皆為可稽核裁決紀錄（見第 5 節逐條核實）；無重複段落、無空洞修飾。
- 引用語法：全部 `[描述](path)` 形，無裸 URL、無損壞語法。

### R5 獨立對照（對 receipt §C 類要點逐項自行對 EN 複核）

| # | receipt 要點 | 結果 | 獨立證據 |
| --- | --- | --- | --- |
| 1 | #10 warning 反轉（新語義在場＋與 positions.md 同源＋舊否定句 0 殘留） | **PASS** | ZH 225-228 新語義三要素齊備（已平倉部位／同一 ID 重開／兩種 OMS 皆適用）＋粗體指令「**請在報表中納入快照**」＋新增連結 `#position-snapshotting`（228、261 行→EN positions.md:247）；同源互證 positions.md:222（條件/結果/範圍三要素一致）；舊否定句 `不使用快照`／`永不重開` 本檔與 corpus 皆 0 命中（rg exit=1），EN 面 `not used`／`never reopened` 亦 0 命中 |
| 2 | #14 統計類別反轉（兩句在場） | **PASS** | ZH 323「每個統計量會計入**所有它有實作計算的類別**」＋324「**自訂統計量可計入多個類別**」兩句齊備；舊語義 `恰好歸屬一個類別` 0 命中；碼源 `python/nautilus_trader/analysis/statistic.py:33-35`（"contributes a value only where it overrides the matching method"）機制吻合 |
| 3 | #8 `account_type` SPOT→CASH＋譯註清單同步 | **PASS** | ZH 199「例如 CASH、MARGIN」＝EN 191 "for example, CASH, MARGIN"；`SPOT` 全檔 0 命中；譯註 463 列舉值清單含 `CASH`／`MARGIN`；`crates/model/src/enums.rs:79-88` enum 變體 Cash/Margin（無 SPOT） |
| 4 | #9 PnL intro 新句（取決於部位計算、幣別與快照） | **PASS** | ZH 213 三因子句＝EN 206，對應下文三小節（215/231/257），舊框架 0 殘留 |
| 5 | crates/ 取證一點 | **PASS** | `crates/model/src/enums.rs:79` `pub enum AccountType`（Cash=1、Margin=2、Betting=3、Wallet=4）；另佐 `python/nautilus_trader/analysis/statistic.py:29-96` 分類方法三入口 |

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（跨頁） | 167、259、260（vs positions.md、execution/index.md） | EN "archive(s)" 動詞/形容詞兩譯：本頁「歸檔（週期）」（名詞隨 glossary.md:393-394 C 表詞對「歸檔週期＝archived cycle」），positions.md（3 處）/execution/index.md:160/cache.md/visualization.md 用「封存」。本頁頁內一致（3 處同家族）、名詞有 glossary 依據；動詞面跨頁字面分歧屬 glossary 層家族調和項（與 positions.md 報告 🟢「封存快照 vs 已儲存快照」同批）。 |
| 🟢 | 自洽（跨頁） | 225（vs positions.md:222） | EN "closed position"（reports.md:218 ↔ positions.md:254/260 同詞）兩譯：本頁「已平倉的部位（position）」、positions.md「已關閉的部位（position）」（positions.md 自身 218 行亦以「平倉（成為 `FLAT`）」作動詞）。本頁平倉家族全頁自洽（156、163、225）；跨頁形容詞分歧無語義風險，登記調和。 |

### 改善建議

1. （🟢 可選）「歸檔／封存」與「已平倉／已關閉」兩組跨頁字面變體登記為 glossary 層家族調和項，與 positions.md 報告既登記的「封存快照/已儲存快照」同批處理；未裁決前現狀無語義風險（本頁各自頁內自洽、名詞有 glossary 詞對依據）。
2. 無需改動本頁任何內容即可過 gate；兩項 🟢 均為跨頁字級調和、非本頁錯誤。

### 機械驗證證據表

| # | 驗證項 | 命令/方法 | 結果（exit code） |
| --- | --- | --- | --- |
| 1 | EN blob 宣稱 | `git hash-object docs/concepts/reports.md` | `cc6e611baca2bf9353ede39fca940a432bd560da`＝宣稱（exit=0） |
| 2 | EN 檔乾淨 | `git status --porcelain docs/concepts/reports.md` | 零輸出（exit=0） |
| 3 | ref blob 一致 | `git ls-tree 55c0e82053 -- docs/concepts/reports.md` | blob 同 hash（exit=0） |
| 4 | code blocks 逐位元組 | 正則抽取＋逐一 byte diff（uv run python） | 14/14 IDENTICAL、計數相等 14=14 |
| 5 | 舊語義殘留（ZH 本檔） | `rg '不使用快照\|永不重開\|恰好歸屬一個類別\|SPOT' <本檔>` | 0 命中（exit=1） |
| 6 | 舊語義殘留（ZH corpus） | `rg -c '不使用快照\|永不重開\|恰好歸屬一個類別' ai-analysis/docs-zh/` | 0 命中（exit=1） |
| 7 | 舊語義殘留（EN 面） | `rg 'not used\|never reopened\|exactly one category\|SPOT' docs/concepts/reports.md` | 0 命中（exit=1） |
| 8 | 變體補掃 | `rg '恰好\|唯一 ID\|唯一ID' <本檔>` | 0 命中（exit=1） |
| 9 | 標題骨架 | 真實 markdown 標題抽取（排除 code fence） | EN 21 ↔ ZH 24（21 內容節 1:1 同序＋3 ZH 專屬節） |
| 10 | directive 序列 | `rg '^:::(\w+)'` 兩檔 | `[warning, info, info]` 兩側相同 |
| 11 | 連結/錨點解析 | 腳本 normpath＋exists | 17 實例/13 唯一目標全存在；錨點 3 條對 EN 標題實存（positions.md:247、portfolio.md:12/289） |
| 12 | 對外 URL | `rg 'https?://' <本檔>` | 0 條 |
| 13 | 金句 blockquote | ws-normalized 對 EN 本文比對 | 3/3 逐字（27、171-172、326-327 行） |
| 14 | AccountType 碼源 | `rg 'enum AccountType' crates/` + 讀檔 | `crates/model/src/enums.rs:79`（Cash=1/Margin=2，無 SPOT） |
| 15 | 統計分類碼源 | `rg 'class PortfolioStatistic'` + 讀檔 | `python/nautilus_trader/analysis/statistic.py:29`，分類方法 :64/:80/:96，docstring :33-35 |

### 結論

六維全數通過；無 🔴、無 🟡、2 🟢（皆跨頁字級調和項，本頁頁內各自自洽）。R5 五項獨立對照全 PASS：#10 warning 反轉（新語義三要素＋粗體指令＋新增錨點連結在場，positions.md:222 同源互證，雙語舊否定句 0 殘留）、#14 統計類別反轉（兩句齊備＋statistic.py:33-35 機制碼吻合）、#8 SPOT→CASH（逐字對 EN＋譯註同步＋crates enum 佐證）、#9 PnL intro 新句（三因子對三小節）、crates 取證（enums.rs:79）。機械基礎紮實：EN blob 宣稱實算一致且 working tree/ref 三面同 hash、14/14 code block 逐位元組相同、四組舊語義掃描 ZH 本檔/ZH corpus/EN 三面全零、17 個連結實例全解析、譯註五條宣稱逐條屬實。可過 gate。

---

*本報告由 READ-ONLY 檢查者產出：僅寫入本報告檔，未修改任何頁面/glossary/README；working tree 其他頁的並行未提交變更未檢查、未觸碰。*
