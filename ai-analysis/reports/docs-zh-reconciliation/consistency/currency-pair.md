# consistency 六維單檔檢查：concepts/instruments/currency_pair.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/currency_pair.md` | **評分**: 95/100

檢查基準：全文完整讀取（145 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/currency_pair.md`（134 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+10/−17，與 wave-plan 底冊一致）逐 hunk 核對——費率兩列/範例費率行/`InstrumentAny` import 與尾行刪除、:::warning→:::note、Behavior 條件句式化全數在 diff 中確認；W1 instruments-B 批 receipt F1/F2/F3 家族模式＋逐頁差異 hunk 逐項複核；欄位表 22 列逐 cell 程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行；跨頁對照 crypto_perpetual.md（F2/F3 同形、lot_size 型別差異）與 instruments/index.md。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `ceca8f8aab62b360f1f0b295a775a2d66eebead6`：`git hash-object docs/concepts/instruments/currency_pair.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）——Rust 範例 `instruments::CurrencyPair` 單一 import、無費率行、無尾行 `InstrumentAny` 包裹；Python 7 行 v2 頂層 import 逐序同 EN。
- 表格欄寬程式量測：**0 單格溢出**——instruments 家族抽樣兩頁中唯一全欄對齊者（B 批重排品質）。
- 殘留掃描：`maker_fee`/`taker_fee` 僅 144 行譯註 1 處（v2 變更說明文字，非表格/範例殘留）；BitMEX 0 命中；U+2011/NBSP/零寬 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 14 條）；`term_gate.py` 330 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-B 批 receipt 逐頁差異 hunk 複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| F1 | 費率兩列刪除＋譯註補 v2 說明 | PASS | EN diff 確認兩列＋範例 4 行費率刪除；ZH 22 列欄位表 1:1；144 行譯註「`maker_fee`／`taker_fee` 已自欄位表與範例移除：費率屬手續費模型（fee model）與 venue 成交（fill）…（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）」——B 批家族慣例完整落地（與 equity/futures_contract 等 8 頁同款） |
| F2 | `*Note:*`→`**Note**:` | PASS | 43 行「**註**：Python 建構子使用 `instrument_id`。Rust 將同一值儲存為 `id`。」——與 crypto_perpetual.md:46 逐字同形（家族統一） |
| F3 | adapters 導語粗體化、刪 Representative | PASS | 125 行「**建立或消費 `CurrencyPair` 金融商品（instrument）的 adapter 包括**：」——與 crypto_perpetual.md:141 同形 |
| Behavior 斷句 | 「；否則為 `FX`」→條件句式化 | PASS | 48 行「任一貨幣屬加密型別時，資產類別為 `Cryptocurrency`。若兩種貨幣都不屬加密型別，則為 `FX`。」＝EN "when either…If neither…"兩句制 |
| :::warning→:::note（C） | 正面命令改寫 | PASS | 53-55 行 `:::note`「有日期期貨、交換合約與選擇權請使用對應的衍生性商品型別。如此可讓成本貨幣（cost currency）、結算貨幣、到期日與名目金額（notional）計算與 venue 保持一致——即使代號（symbol）看起來像貨幣對也一樣。」＝EN 47-51 正面祈使句語序；導讀 8 行「本文附註的重點對比」＋譯註 1「v1 為 :::warning」同步收斂，無舊否定命令殘留 |
| Rust 範例（C code） | import 簡化＋刪費率/尾行 | PASS | code block 逐位元組同 EN＝三項變更俱落地（機械 diff） |
| Related guides | `../execution.md`→`../execution/` | PASS | 137 行連 `execution/index.md`（receipt 註明 zh 提前常態化、目標存在——link_check 覆核） |

### 1. 自洽性 ✅

- 貨幣三詞組：計價貨幣（quote currency）（8、12、23、50、54 行）／基準貨幣（base currency）（8、12、22 行）／成本貨幣（cost currency）（50、54 行）——glossary.md:207 家族形貫徹，頁內零混用。
- 「絕不採用反向計價」（50 行）與 Behavior bullet 2 的 `FX`/`Cryptocurrency` 分類、:::note 的衍生型別導流——三處職責分明無重疊矛盾。
- 導讀（8 行）與正文（12 行）對 BASE/QUOTE 定義完全一致；「現貨或現金市場」雙處同詞。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：50 行「結算貨幣與成本貨幣（cost currency）都是計價貨幣（quote currency）」vs 欄位表無 `settlement_currency` 列——EN 同構（CurrencyPair 無該欄位、行為節說明隱含結算幣＝quote），非譯文矛盾。
- 跨頁 crypto_perpetual.md lot_size `Quantity` vs 本頁 `Option<Quantity>`——EN 兩頁型別本就不同（衍生 vs 現貨），譯文各忠實其源（正向確認，非抄襲鄰頁）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（10）、Fields→欄位（16）、Behavior→行為（45）、Example→範例（57）、Adapters→Adapters（123）、Related guides→相關指南（134）。
- :::note 位於行為節尾＝EN；5 條 behavior bullet 次序＝EN（類別→資產類別→無衍生欄位→絕不反向→使用範圍）。
- ZH 增設節位置與家族模板一致：導讀（6）、譯註（140，倒數第二 H2）；Adapters 6 bullet＋相關指南 3 條 1:1。

### 4. 自包含 ✅

- 14 條連結程式全驗（corpus link_check 1986/1986）：無錨點連結；導讀 cross-link `equity.md`／`crypto_perpetual.md`、Adapters 6 條 integrations EN 路徑、相關指南 3 條（data/execution/value_types）全部存在。
- 檔頭 glossary/README 解析；對外 URL 0 條；code block 自包含。

### 5. 精準度 ✅

- 欄位表 22/22 列：欄位名、Rust/Python 型別、必填/預設與 EN 逐列對應；`lot_size` `Option<Quantity>`/`None` 精確區別於 crypto_perpetual 的 `Quantity`/`1`（None 語義家族模式落地）。
- 實例列舉 `EUR/USD.SIM`、`BTCUSDT.BINANCE`、`ETH/USD.KRAKEN` 逐字；範例數值（`0.000001`/`10.00 USDT`/`1000000.00`/`0.01`/`0.001`）經 code 逐位元組比對覆核。
- 譯註宣稱核實：①:::note 建模警示（BTCUSDT vs BTCUSDT-PERP）＝頁內 53-55 行＋crypto_perpetual 導讀互證；②BASE/QUOTE 慣例解說＝正文 12 行同源；③費率移除 v2 說明＝EN diff＋總覽頁指向屬實；④頂層 import 無 v1 殘留＝code diff 屬實。「`InstrumentAny` 包裹行亦隨之簡化」的歸屬略寬（EN 尾行刪除為獨立 hunk、非費率變更直接後果），語義無損。

### 6. Signal/Noise ✅

- High Signal 充分：何時用 CurrencyPair vs 衍生型別（:::note 正面命令）、資產類別判定規則、絕不反向＋結算/成本幣歸屬、FX 現貨與加密現貨同型別——皆為建模決策契約。
- Low Noise 控制良好：表格機械保留、code 逐字鏡像、表格欄寬零溢出；譯註 4 條皆有資訊量（建模警示為 corpus 級增值）。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準（譯註歸屬） | 144 | 「Rust 範例的 `InstrumentAny` 包裹行亦隨之簡化」——EN diff 中尾行刪除與費率行刪除為同段範例改寫的相鄰 hunk（非因果），歸屬語「隨之」略寬。語義無損，不需動。 |

### 改善建議

1. （🟢 免動）本頁為抽樣七頁中家族模式落地最完整者（F1 譯註＋F2/F3 同形＋欄寬零溢出＋code 逐字）；可作為 A 批 9 頁補譯註時的對照模板。

### 結論

六維全數通過、精準度乾淨（表格零溢出）；無 🔴、無 🟡、1 🟢（譯註歸屬措辭）。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同；殘留掃描乾淨（fee 命中僅譯註說明文字）；corpus 雙 gate 全綠（本頁 0 findings）。R5 七項全 PASS——F1（含 B 批家族譯註慣例）、F2/F3 家族同形、Behavior 條件句式化、:::warning→:::note 整段重譯、Rust 範例簡化、execution 連結常態化全部落地。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
