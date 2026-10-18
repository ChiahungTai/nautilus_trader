# 文檔品質檢查報告 — concepts/behavioral_models.md

**檔案**: `ai-analysis/docs-zh/concepts/behavioral_models.md`（106 行，working tree 未 commit 版本，W2b 新頁批）
**基準**: EN `docs/concepts/behavioral_models.md`（112 行，blob `fd7066bd275d3d0802d2e01e04e5b34a31aae513`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔（flash）· 新頁批複驗
**整體評分**: **96/100**（🔴 0／🟡 1／🟢 0）

工單重點（fee model／roll 語彙）逐項驗證成立，見第 1 節與證據表。

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `fd7066bd…`；EN 檔乾淨 → **對齊新鮮** |
| 標題對位 | 結構腳本（略過 導讀/譯註） | **7/7 同序同級**（H1＋Model families→模型家族＋Simulation modules→模擬模組＋Supplying implementations→供給實作＋Model family structure→模型家族結構＋Dispatch boundary→派發邊界＋Native extension boundary→原生擴充邊界） |
| code blocks | fence 抽取 | EN 0 組、ZH 0 組——vacuous pass |
| 行內 token | 腳本反查 | EN 31 個（19 uniq）**0 missing**（`DefaultFillModel`…`TieredNotionalOptionFeeModel` 全部模型類別名、`<Family>Model` 三代號、`get_commission`／`get_commission_with_context`） |
| 表格列 | pipe 行計數 | **17/17**（家族表 6＋供給矩陣 7＋派發表 5，各含表頭分隔） |
| term_gate | corpus 跑法 | **exit 0**（330 strict B-pairs, 0 bare occurrences）；receipt 記錄之本頁 0 findings 硬要求現況維持 |
| link_check | corpus 跑法 | **exit 0**（1968 links all resolve）——fill-models（×2 含 `#configuration` 錨點）、accounts-and-margin#margin-models、simulation-modules（×2）、rust.md 兩錨點、plugins.md 全解析 |
| fee model 語彙（工單重點） | glossary 對照＋全文掃 | `fee model → 手續費模型（fee model）`＝glossary B 表 L381；本頁全部出現（10、17、28、36、39、61 行）逐次括注；commission 譯「手續費」C 詞不括注（20 行家族表 Fee 列、17 行）；家族表 Fee 列四輸入（委託（order）／成交（fill）／金融商品（instrument）／可選定價情境）與 EN "an order, fill, instrument, and optional pricing context" 逐項對位 |
| roll 語彙（工單重點） | 跨頁機械掃 | 「FX 展期（rollover）」47 行（與 simulation-modules 頁 8/73/76 行同形）；「轉倉」本頁 0 命中、continuous_futures 8 命中（期貨 roll 語境）——**兩詞族分流零交叉**，receipt「roll/rollover 兩詞分流」宣稱成立 |

## 檢查結果

### 1. 自洽性 ✅

- 頁題「行為模型（Behavioral Models）」＝concepts/index.md 定案譯名；prose 逐次括注「行為模型（Behavioral models）」（16、20、65 行）一致。
- 成交（fill）模型（fill model）內嵌複合形全頁一致（10、16、27、32-33 行）；「錄製的 book」（33 行）沿 fill-models 成稿；手續費模型（fee model）詞對統一（見證據表）；「確認（acknowledgement）」英式拼法括注（47 行）與 simulation-modules 頁同款。
- 代號三件組 `<Family>Model`／`<Family>ModelAny`／`<Family>ModelHandle`（67-71、83-87 行）與派發表三列（靜態／enum 匹配／trait 物件）不錯位——receipt 易錯點 2 宣稱複驗成立。

### 2. 矛盾性 ✅

- vtable 因果順序（89 行）：「由 enum 轉換為 handle 的內建模型，在其 enum 匹配之前會先跨過一次 vtable」＝EN "crosses a vtable before its enum match"——順序未倒置。
- 原生擴充邊界三否定（95 行）與引言（20-21 行）「runtime 載入原生函式庫是另一項獨立的能力」呼應不矛盾：「模型註冊與載入宿主（host）不屬於本 repo」「開源發布不提供 runtime 的原生模型插件」「原生模型是在編譯期組合」逐一在位——receipt 易錯點 3 宣稱複驗成立。
- 「fill 與延遲模型控制模擬執行；不決定 live venue 是否成交」（41-42 行）與供給矩陣「延遲／保證金僅接受內建」（58-59、79 行）語境互補不衝突。

### 3. 順序（對照 EN）✅

7 標題同序；家族表→四段補充→模擬模組→供給矩陣→協定段→結構四 bullet→三段→派發表→兩段→原生擴充邊界兩段＝EN 段序；結構節四 bullet 順序（trait→具體型別→Any→Handle）與 EN 69-74 全等。

### 4. 自包含 ✅

- 全部 13 個連結解析；同頁錨點 `#原生擴充邊界`（21 行）→ 93 行 `## 原生擴充邊界`（GitHub CJK 錨點成立，corpus 內 live/greeks 先例）；rust.md 兩個錨點（type-stub-annotations／generated-python-artifacts）與 fill-models `#configuration` 均在 EN 檔驗存在（link_check 全綠佐證）。
- 檔頭三鏈一致。

### 5. 精準度 ⚠️（1 個 🟡；對照 EN 正文零偏差）

- 逐句對照 EN 112 行：家族表四列譯文、`StaticLatencyModel` 基礎延遲句、保證金槓桿折減句、供給矩陣 4×2 欄位、PyO3 stub↔產物鏈（73 行）、adapter crate 反向依賴句（75-76 行）、handle 無快速路徑句（91 行）全部逐義；「Latency and margin configuration accept built-in models only from Python」→「延遲與保證金配置在 Python 端僅接受內建模型」（79 行）限定詞在位。
- 🟡-1（102 行譯註-2）：「simulation-modules 頁尚未翻譯，後續該頁應沿用」——**現況已過時**：`ai-analysis/docs-zh/concepts/backtesting/simulation-modules.md` 已於同日（2026-10-18）並行落地且確實沿用「模擬模組」譯名（H1 與全文），README 兩列皆 ✅。被指向事實（譯名沿用）已兌現，但「尚未翻譯」的現況描述為假，誤導讀者對 corpus 狀態的判斷；單行改寫即修（如「simulation-modules 頁已同批譯出並沿用此譯名」）。

### 6. Signal/Noise ✅

- 導讀一段完成四家族＋結構＋派發＋邊界總覽與三個互補頁座標；譯註六條皆可操作（pluggable 待裁決、譯名定案宣告、錨點慣例選擇理由、swap 保留理由、錄製 book／acknowledgement 沿用、artifact 碰撞詞處理）。
- 表格逐欄譯且類別名原樣；無投機括注；「可插拔（pluggable）」首現括注（14 行）後自然化（20 行）——節奏正確。

## 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準度（譯註現況宣稱） | 102 | 譯註-2「simulation-modules 頁尚未翻譯」已過時（該頁同日並行譯出、譯名確被沿用、README ✅）；宣稱與 corpus 現況不符。改為完成式敘述即修。 |

## 改善建議

1. （🟡 應修，單點）102 行譯註-2 改寫為「simulation-modules 頁已譯出並沿用此譯名」，或直接刪去現況子句僅保留譯名宣告；修後本頁全綠。
