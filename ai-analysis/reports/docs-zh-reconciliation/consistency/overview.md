# consistency 六維單檔檢查：overview.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/overview.md` | **評分**: 90/100

檢查基準：全文完整讀取（239 行，非 diff）；對照 EN 原文 `docs/concepts/overview.md`（273 行）；EN 對齊狀態以 `git hash-object`／`git rev-parse 55c0e82053:docs/concepts/overview.md`／`git diff 55c0e82053 HEAD` 機械確認；本輪重點宣稱（Introduction 新主張改寫、`OrderBookDepth` 新名、`Wallet` 列）逐項對照 git 歷史（`27dacca2c9`／`3628bc9e9a`／`e3bbb17d8a`）驗證；術語對照 `ai-analysis/glossary.md` 逐詞核；跨頁對照 ZH `live.md`（18-27 行）、ZH `accounting.md`、ZH `instruments/index.md`、ZH `execution/reconciliation.md`；mosaic 引用跨 repo 解析（mosaic_alpha／mosaic_ntv2）。code block 兩檔皆為 0（EN 亦無），逐位元組比對為 vacuous pass；兩張表格以 rg 抽取逐欄比對。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- `55c0e82053` 存在（完整 SHA `55c0e82053142bce3a5cba4de4221d3929c2d3bc`）。
- EN blob 宣稱與實算一致：`git hash-object docs/concepts/overview.md` ＝ `4ef802223453d700f003b837fab831990dd8f4ee`＝檔頭宣稱；且 `git rev-parse 55c0e82053:docs/concepts/overview.md` 同值、`git diff 55c0e82053 HEAD -- docs/concepts/overview.md` 為空——對齊 commit 以來 EN 零 drift，freshness 宣稱準確。
- `git status --porcelain docs/concepts/overview.md` 乾淨（無輸出）；ZH 頁本身為 ` M`（未 commit，屬工單預期狀態）。
- 舊語義殘留掃描（本檔全文 rg）：`OrderBookDepth10` 0 hits；`市場數據` 0 hits；`無需改 code`／`research-to-live` 僅 1 hit＝譯註 236 行的歷史引文（判定合法：該行明確標注為「舊命述」並陳述其已被 EN 撤回——HEAD 版 20 行確實殘留舊譯文「無需改 code…research-to-live 一致性」、122 行確實殘留 `OrderBookDepth10`，本輪均已替換，正文現零殘留）。

### 1. 自洽性 ✅（1 個 🟢）

- 頁內術語前後零混用：控制平面（control plane）（8、16、45 行）、事件驅動（event-driven）（16、41、45 行）、值型別（value type）（8、91、110、204、206 行）、執行演算法（execution algorithm）（20、77 行）、訊息匯流排（message bus）（33、70 行）、精度模式（precision mode）（206、212 行）、造市（market making）（36 行）、冰山單（iceberg）／連動委託（contingency order）／有效時間（time-in-force）（32 行）全部與 glossary 條目逐字一致（glossary.md:68/69/70/71/72/74/75/277/52）。
- 跨頁統一形驗證：市場資料——本頁唯一語境（70 行「schema 涵蓋的市場資料」）用「市場資料」，與 glossary.md:391 `market data → 市場資料` 一致，「市場數據」全檔 0 hits；執行對帳（reconciliation）——87 行用語與 `execution/reconciliation.md` 頁題（1 行「執行對帳（Execution Reconciliation）」）一致，20 行六差異面脈絡下單用「對帳（reconciliation）」與 live.md:27 詞形一致；金融商品（instrument）（34 行）與 instruments/index.md 詞形一致（glossary.md:61）；訂簿（34、127 行）與 glossary.md:20 一致；成交（fill）（34 行）為 glossary.md:60 固定配對（EN 原文用 "trades"，譯入語 corpus 固定形，可接受）。
- 導讀宣稱逐項屬實：「三大使用情境（backtest／sandbox／live）」↔49-57 行；「L0 core …→ L6 system」的分層編號有 corpus 源——ZH architecture.md:9 指向 `crates/AGENTS.md` L0-L7 分層，實查 crates/AGENTS.md:20-27（L0 core／L6 system／L7 backtest・live・event_store）屬實。
- 🟢-1（跨頁，非本頁缺陷）：同一 EN 句族的 "code"——本頁（20、236 行）保留英文「code」，live.md（12、20 行）譯「程式碼」；兩頁各自內部一致、六差異面詞形逐項對齊不受影響，屬 code-switching 邊界分歧，留供 glossary 裁決。

### 2. 矛盾性 ✅

- 本輪核心互證——Introduction 新主張（20 行）與 live.md 導讀差異節逐面對照：venue／傳輸／時序／持久化／外部活動／對帳（reconciliation）六面詞形與 ZH live.md:22-27 **逐項逐字相同**（EN 源 live.md:13 節同構）；「同一套…code 可以橫跨 backtest 與 live」與 live.md:12「相同的…程式碼可以同時在回測與 live 環境運行」語義同源、無矛盾。writer「詞形逐項對齊 live.md」宣稱獨立驗證成立。
- 頁內張力為 EN 原生、非譯文引入：20 行六面但書 vs 35 行 Features「**Live**：研究與 live 部署使用完全相同的策略實作」——EN 自身在 Introduction 加但書的同時保留 Features 的 "Identical strategy implementations" 措辭（EN:39），ZH 忠實鏡像，未加劇；但書句位於前，讀者以但書為準，可接受。
- `Wallet` 多貨幣列（188 行「區塊鏈錢包；執行客戶端開發中」）與 ZH accounting.md 互證不矛盾：帳戶型別表（28 行「區塊鏈錢包（DeFi）」）、Wallet 帳戶節（69-71 行「代表區塊鏈錢包」）、「尚未達生產等級」（21 行）與本頁「開發中」語義相容（各自 EN 源措辭不同，譯文均未越界）；instruments 語彙（金融商品（instrument））與 34 行一致。
- 時間戳節內部自洽：九位小數宣告（95、101 行）↔ 範例 `2024-01-05T15:30:45.123456789Z`（104 行）；UUID 節自洽：第三組 "4" 開頭／第四組 "8/9/a/b" 開頭宣告（116-117 行）↔ 範例 `2d89666b-1a1e-4a75-b193-4eb3b454c757`（4a75／b193 逐位吻合）。
- 值型別節自洽：「官方 Python wheel 恆高精度」（212 行）↔ 兩張規格表（i128/u128 列）不矛盾。

### 3. 順序 ✅

- EN 全部 17 個 H2 內容節＋2 個 H3 在本頁 1:1 存在且順序一致（機械抽取對照）：Introduction→簡介（12）、Features→功能（26）、Why NautilusTrader?→為什麼選 NautilusTrader？（39）、Use cases→使用情境（49）、Distributed→分散式（66）、Common core→共通核心（75）、Backtesting→回測（79）、Live trading→Live 交易（83）、Domain model→領域模型（89）、Timestamps→時間戳（93）、UUIDs→UUID（108）、Data types→資料型別（123）、Bar aggregations→Bar 聚合（152）、Account types→帳戶類型（179）、Order types→委託（order）類型（190）、Value types→值型別（204，含高精度模式 214／標準精度模式 224 兩個 H3 同序）。層級無跳級、無 H4。
- corpus 模板節（導讀 6、正文 10、譯註 234）位置與 sibling 一致（live.md 導讀 6／正文 10／譯註 456 同款）。
- `:::` directive 序列一致：EN 1 組 note（71-77 行）↔ ZH 1 組 note（59-64 行），兩條 bullet 內容逐項對應。

### 4. 自包含 ✅

- 17 個連結目標全數存在（逐一 `[ -e ]` 機驗）：檔頭自連結 EN overview.md、`../../glossary.md`→`ai-analysis/glossary.md`、`../../README.md`→`ai-analysis/README.md`、live.md、cache.md、message_bus.md、data/catalog.md、architecture.md、backtesting/、execution/reconciliation.md、value_types.md、orders/、positions.md、data/index.md、custom_data.md、getting_started/installation.md、accounting.md。工單指定驗證項——catalog 連結已改指 `data/catalog.md`（71 行 `../../../docs/concepts/data/catalog.md`）✓。
- 6 個帶錨點連結逐一對照 EN 實標題解析：`live.md#backtest-and-live-differences`→EN:13、`message_bus.md#encoding`→EN:519、`architecture.md#environment-contexts`→EN:148、`data/index.md#bar-types`→EN:161、`accounting.md#account-types`→EN:11、`installation.md#precision-mode`→EN:441。
- 4 個對外 URL 完整且格式良好（tokio crates.io、pyo3.rs、RFC 3339 datatracker、RFC 9562 rfc-editor）。
- 236 行譯註的跨 repo 引用見第 5 節 🟡-3（路徑解析失敗——非 markdown 連結、為反引號路徑字串，故不影響本節連結機驗計數，如實分列）。

### 5. 精準度 ⚠️（2 個 🟡；另 1 個 🟡 列於譯註路徑，見問題清單）

- 兩張值型別規格表逐欄比對（rg 抽取 + diff）：6 列的原始儲存／最大精度／最小值／最大值數值**全部相同**（-17,014,118,346,046／17,014,118,346,046／0／34,028,236,692,093；-9,223,372,036／9,223,372,036／0／18,446,744,073），僅欄寬 padding 因表頭中譯（型別／原始儲存）重新對齊而異——非內容差異。
- `OrderBookDepth` 新名＋新敘述對 EN 屬實：129 行「可變深度快照（depth snapshot），行內容量十檔」＝EN 現行 "variable-depth snapshots with inline capacity for ten levels"（EN:161；`e3bbb17d8a` 剛由 "ten levels stay inline" 改為現行措辭，ZH 跟的是新稿）；舊名 `OrderBookDepth10` 與舊敘述「每邊固定 10 檔深度」（HEAD:122）全檔 0 殘留。
- Introduction 重譯段對 EN 逐句屬實（見第 2 節）；舊命述的 git 溯源：`27dacca2c9` diff 明確顯示被刪原文 "Strategies deploy from research to production with **no code changes**, providing **research-to-live parity**…"——譯註 236 行對舊命述的轉述（「無需改 code、research-to-live 一致性」）準確。
- 🟡-1（37 行）：「以強化（hardening）學習（RL）…訓練」——EN 為 "reinforcement learning (RL)"，括注誤植 "hardening"。glossary.md:388 明訂 `reinforcement learning → 強化學習`；corpus 內 hardening 一律配「強化」僅出現於安全強化語境（developer_guide/releases.md:267 等 5 處），本頁將安全語境的配對誤帶入 ML 語義，中文詞「強化學習」本身正確、RL 縮寫在場，屬誤導性 gloss 而非誤譯。
- 🟡-2（183、185 行）：`Cash`／`Margin` 單一貨幣列的「基準貨幣（base / quote / cost currency）」——EN 本頁僅說 "(base currency)"（EN:220/222）；EN accounting.md 無此合併詞形（僅 145-146 行以 instrument cost currency 語境分述 base／settlement／quote），ZH accounting.md 的帳戶型別表亦無此擴充。此括注為 HEAD 版（176/178 行）攜入的越源擴充，本輪重對齊未修正，超出本頁 EN 背書範圍。
- 🟡-3（236 行譯註）：mosaic 引用路徑 `ai-analysis/v2/v2-system-architecture.md` **無法解析**——實查 mosaic_alpha 與 mosaic_ntv2 兩 repo，實際路徑均為 `ai-analysis/_projects/v2/v2-system-architecture.md`（缺 `_projects/` 段；HEAD:228 攜入、本輪改寫譯註時未修）。內容宣稱本身屬實：該檔 139 行確有「### 4.2 Indicator 四端等價（user 一等約束）」，四端含 Polars batch（research 入口）↔ NT v2 streaming（engine 內），與譯註「研究端（Polars batch）與引擎端（streaming）」對位正確。

### 6. Signal/Noise ✅

- High Signal 充分：導讀一段完成本頁定位（入口頁／三情境／規格總表）並以 crates/AGENTS.md L0-L7 分層錨定鳥瞰視角（分層經實查屬實）；譯註三條皆高價值——首條把 EN 宣稱降級（完全等價→同 code 可跑）對 mosaic 引用邊界的影響講清楚並改依 live 頁差異節界定（事實核見第 5 節），次條精度模式對 golden fixture 容差的消費點、末條 bar 聚合權威清單對 mosaic feed 決策的消費點均具體可查。
- 22 行 EN 原文 blockquote 非 noise：docs-zh corpus 既有慣例（reports.md:27、actors.md:63、adapters.md:252、value_types.md:25、continuous_futures.md:13 等同款），對已改寫的關鍵宣稱保留逐字 EN 錨點，與本輪「宣稱降級」主題直接相關。
- Low Noise 控制良好：表格逐欄譯且型別名／enum／feature flag 保留原文；列舉清單（18 個 BarAggregation、9 個 order type、13 個資料型別）與 EN 逐項同序同名；無重複段落、無投機括注（兩處越源括注已在第 5 節點名）。
- 引用語法：全部連結 `[描述](path)` 形，無裸 URL、無損壞語法。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準度 | 37 | 「強化（hardening）學習（RL）」括注誤植——EN 為 reinforcement learning；glossary.md:388 配對為 強化學習，hardening 在 corpus 僅用於安全強化語境（releases.md 5 處）。應改「強化學習（RL）」或「強化（reinforcement）學習（RL）」。 |
| 🟡 | 精準度 | 183、185 | 「基準貨幣（base / quote / cost currency）」越源擴充——EN 本頁僅 "(base currency)"，EN/ZH accounting 頁均無此合併詞形；HEAD 攜入、本輪未收斂。建議剪回「基準貨幣（base currency）」或改以 accounting 頁連結承接。 |
| 🟡 | 精準度（譯註路徑） | 236 | mosaic 路徑 `ai-analysis/v2/v2-system-architecture.md` 無法解析（mosaic_alpha／mosaic_ntv2 實際均為 `ai-analysis/_projects/v2/v2-system-architecture.md`）；§4.2 內容宣稱本身屬實（139 行「Indicator 四端等價（user 一等約束）」）。補 `_projects/` 段即修。 |
| 🟢 | 自洽（跨頁，非本頁缺陷） | 20、236（對 live.md:12、20） | "code" 譯法跨頁分歧：本頁保留「code」、live.md 譯「程式碼」；兩頁各自內部一致、六差異面詞形不受影響，留供 glossary 裁決。 |
| 🟢 | 自洽（glossary 覆蓋） | 37 | 「演化策略（ES）」無 glossary 條目（強化學習有，:388）；頁面用法本身無誤，屬覆蓋缺口。 |

### 改善建議
1. （🟡 應修，三處皆單點改動）37 行括注改 reinforcement／刪括注；183、185 行剪回（base currency）；236 行路徑補 `_projects/` 段。三處修完本頁可達全綠。
2. （🟢 可選）"code" vs "程式碼」跨頁分歧登記 glossary 裁決；「演化策略（ES）」候補 glossary C/B 表。

### 機械驗證證據表

| # | 驗證項 | 命令／方法 | 結果 |
| --- | --- | --- | --- |
| 1 | EN blob 宣稱 | `git hash-object docs/concepts/overview.md` | `4ef802223453d700f003b837fab831990dd8f4ee`＝檔頭宣稱 ✓ |
| 2 | EN 檔乾淨 | `git status --porcelain docs/concepts/overview.md` | 無輸出（clean）✓ |
| 3 | 對齊 commit 與零 drift | `git rev-parse 55c0e82053:docs/concepts/overview.md`＋`git diff 55c0e82053 HEAD -- <file>` | blob 同為 `4ef80222…`；diff 空 ✓ |
| 4 | code fence 逐位元組 | `rg -n '^```'`（兩檔） | EN 0 組、ZH 0 組——vacuous pass ✓ |
| 5 | directive 序列 | `rg -n ':::'`（兩檔） | EN 1 組（71/77）↔ ZH 1 組（59/64）✓ |
| 6 | 舊語義殘留 | `rg "OrderBookDepth10\|無需改 code\|research-to-live\|市場數據"` | 正文 0 命中；唯一命中＝譯註 236 歷史引文（判定合法，見第 0 節）✓ |
| 7 | 舊命述撤回屬實 | `git show 27dacca2c9 -- docs/concepts/overview.md` | 刪除行含 "no code changes, providing research-to-live parity" ✓ |
| 8 | 新名/新敘述變更屬實 | `git show e3bbb17d8a`／`git show 3628bc9e9a`（log 溯源） | OrderBookDepth 敘述與 Wallet 列措辭變更如 §5 所引 ✓ |
| 9 | H2-H4 1:1 | `rg -n "^#{1,4} "`（兩檔） | 17 H2＋2 H3 同序；ZH 另有模板節 3 個 ✓ |
| 10 | 連結目標存在 | 迴圈 `[ -e ]` 17 路徑 | 17/17 OK ✓ |
| 11 | 錨點解析 | `rg "^#+ …"` 於 6 個 EN 目標 | 6/6 對應實標題（EN live:13、message_bus:519、architecture:148、data/index:161、accounting:11、installation:441）✓ |
| 12 | 表格數值 | rg 抽取＋diff | 6 列數值全同，僅 padding 異 ✓ |
| 13 | 六面詞形對 live.md | `rg` 於 ZH live.md:22-27 | venue／傳輸／時序／持久化／外部活動／對帳（reconciliation）逐字相同 ✓ |
| 14 | glossary 配對 | `rg` glossary.md 18 詞 | 17 詞逐字一致；1 詞（reinforcement learning）與頁面括注不一致→🟡-1 |
| 15 | mosaic 引用解析 | `fd`＋`rg` 跨 mosaic_alpha／mosaic_ntv2 | 路徑不解析→🟡-3；§4.2 內容存在（139 行）✓ |

### 結論
六維中自洽／矛盾／順序／自包含／Signal-Noise 五維通過、精準度 3 個 🟡；無 🔴。工單指定重點全數查驗：Introduction 新主張（同一套 strategy 與執行演算法 code＋六差異面但書）與 EN 逐句、與 live.md 差異節逐面互證成立，舊命述（無需改 code／research-to-live parity）經 git 歷史逐字證實已撤回且譯文零殘留；`OrderBookDepth` 新名＋行內容量十檔敘述對 EN 屬實、舊名 0 殘留；catalog 連結已正確改指 data/catalog.md；對齊宣稱（blob＋commit＋零 drift）機械驗證全準。殘留三個 🟡 皆為單點低成本修正（一處誤植括注、一處越源括注、一處缺段路徑），建議修後即達全綠。

---
*READ-ONLY 聲明：本報告為 docs-zh 對帳 gate 第 7 項一致性檢查產物；檢查過程僅讀取頁面／glossary／git 歷史／mosaic repo 與既有報告，未修改任何頁面、glossary、README 或其他檔案；working tree 其他頁的並行未提交變更依工單不檢查、不觸碰。*
