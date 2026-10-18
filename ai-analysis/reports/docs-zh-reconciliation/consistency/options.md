# 文檔品質檢查報告 — options.md

**檔案**: `ai-analysis/docs-zh/concepts/options.md`（430 行，working tree 未 commit 版本，W2a 尾批 A 剛完成對帳）
**基準**: EN `docs/concepts/options.md`（472 行，blob `cd0ea0659367284af37b98ca2dfb43994650bfd1`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2a 對帳後複驗
**整體評分**: **95/100**

## 機械驗證證據

| 檢查 | 命令 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object docs/concepts/options.md` | `cd0ea0659367284af37b98ca2dfb43994650bfd1` ＝ 檔頭記錄 blob → **對齊新鮮** |
| 對齊 commit | `git log -1 55c0e82053` | 存在（Release Rust crates 0.66.0 and Python package 2.0.0rc7） |
| 標題對位 | `rg '^#{2,4} '` 兩檔比對 | EN 10 `##`＋8 `###`＋4 `####` 共 22 個標題全 1:1 同序同級；ZH 僅增 導讀/正文/譯註（corpus 包裹層），無跳級 |
| forward 殘留 | `rg "forward\|遠期" <目標頁>` | 正文 **0 命中**；唯一 1 筆在譯註 L426（記述收斂事實，合規括注形式「遠期價格（forward price）」） |
| 參考價格分工 | `rg` 於 EN options／EN event_sourcing／glossary | EN options.md 全頁僅用 short form "reference price"（ZH 對應通用譯名「參考價格」，不加括注）✓；完整詞 "option-chain reference price" 僅出現在 EN event_sourcing.md L68（ZH event_sourcing.md L68 採完整詞對）✓；glossary B L341 已登錄完整詞對 ✓ |
| mermaid 收斂 | diff 兩檔 mermaid 區塊 | **IDENTICAL**——含 `ATM -- "reference price" --> AGG` 邊標籤（EN L331＝ZH L303），無 forward 標籤殘留 |
| code blocks | awk fence-state 機抽取＋diff | 9/9 個 python blocks 與 EN **逐字一致**（PYTHON_BLOCKS_IDENTICAL；獨立複驗 receipt 同項宣稱） |
| 數字核對 | 逐字檢視＋code block diff | `2026-03-20`、`30` 秒逾時（L351）、`2026 年 6 月 29 日（含）`（L84，on-or-after 語義）、`0.25/0.05`、`0.10`、`5/5`、`1000ms`、費率 `0.0003/0.0003/0.0002/0.0005` 全數與 EN 一致 |
| B 詞括注紀律 | `rg --pcre2` 負向預查 | `金融商品（instrument）` 30/30 括注、裸用 0；`履約價` 裸用 0；`隱含波動率` 5/5 括注；`遲滯（hysteresis）` L359 括注（glossary B L230 ✓） |
| 譯註宣稱核驗 | `rg` 於 glossary.md | greeks／ATM 在 A 表 L38 ✓；遲滯 B 表 L230 ✓；完整詞對 B 表 L341 ✓；rho 譯法「venue 回報的 rho；預設為零」與 greeks.md L38 逐字同構 ✓ |
| adapter 表 vs greeks.md | `rg` 於 greeks.md L349 | 五 venue 語彙完全一致：Deribit／Bybit／Derive／Interactive Brokers／OKX（兩頁英文原名、零中譯）；OKX 選擇權鏈＝是（EN Yes）✓；Derive／Interactive Brokers 新列在位 ✓ |
| deferred 五觸發條件 | 讀 L351 | ①無相符資料客戶端 ②無快取選擇權金融商品 ③客戶端回報無參考價格 ④請求失敗 ⑤30 秒逾時——五項俱全、無增刪（＝EN L391-392；＝receipt C6.① 清單） |
| 引文塊同步 | 三條 EN 引文塊逐句比對 | L209、L253、L357 三條與當前 EN 句級逐字同步（EN 為連續段落，ZH 按 corpus 慣例抽出為引文塊＋譯文；先例 continuous_futures.md L12/L204/L228） |
| 路徑存在性 | `[ -e ]` 逐一 | `examples/backtest/tardis_option_chain.py` ✓、`crates/backtest/examples/tardis_option_chain.rs` ✓、glossary／README／相關指南三連結 ✓ |
| 目錄索引 | `rg` 於 ai-analysis/README.md | L53 已索引 options（docs＋譯文＋✅） |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（全 corpus 0 findings；receipt 時期 design_principles.md 的 10 筆並行 findings 已消失）；本頁 0 hit |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**：`[OK] link_check: 1820 link(s) all resolve`（receipt 時 1817，corpus 增長仍全綠） |

## 檢查結果

### 1. 自洽性 ✅

**（工單重點 1）reference price 收斂全頁一致**：正文「參考價格」貫穿（L44／177×2／316／335／341／344／345／349／351），mermaid 邊標籤 `reference price` 與 EN 逐字相同；「衍生參考／其他參考」（L57-58）、「系列的價格參考」（L74）為 reference-instrument 語義的另一形，與 EN "reference／price reference" 兩形對位不混用。「遠期價格」正文 0 殘留。與 glossary 分工正確：完整詞對僅保留給 EN 用完整詞的 event_sourcing 頁，本頁 EN 全用 short form 故全頁用自然化「參考價格」不括注——譯註 L426 宣稱與機械掃描相符。

術語紀律全綠：金融商品（instrument）30/30、履約價（strike）0 裸用、隱含波動率 5/5、moneyness 首現括注一次（L247，如譯註宣稱）。導讀（L9）五型別、兩套 symbology、兩級訂閱、四元件、五 venue 矩陣等列舉與正文逐項對得上；rho 譯法與 greeks.md 逐字同構。譯註 5 條宣稱經機械核驗全部屬實。

### 2. 矛盾性 ✅

**（工單重點 4）deferred 五觸發條件完整**（L351，五項見證據表），且步驟 2「快取樣本選擇權 greeks 訂閱作為啟動來源」與步驟 3「樣本訂閱成為活躍集合一部分或被釋放」前後銜接，無舊譯「回應中找不到相符遠期價格」單一條件殘留。Delta 後備窗口「ATM 兩側各五個履約價」（L184）與 `atm_relative(5, 5)`（L173/L147）計數呼應；「引擎拒絕 `snapshot_interval_ms=0`」（L196）與快照/原始模式定義無衝突。

**（工單重點 2）兩新節與既有篩選節銜接無矛盾**：「選擇權篩選型別」收尾句「選擇權鏈訂閱 API 不接受這兩種型別」（L98）明確將 `OptionSideFilter`／`StrikeSearchProfile` 與後節 `StrikeRange`（鏈訂閱參數，L166-175）劃開——讀者不會誤將三者混為同一篩選家族；本地鏈探索需衍生參考（L70）與計算契約 ID「與系列的價格參考無關」（L74）各說各話不衝突。無跨節矛盾。

### 3. 順序（對照 EN）✅

22 個標題與 EN 完全同序同級（機械比對）：型別→識別碼（系列參考／計算契約 ID）→篩選型別→訂閱 greeks（逐商品／鏈訂閱／履約價範圍篩選／快照 vs. 原始）→回測→鏈架構（元件職責四項→啟動程序與再平衡）→兩資料型別表→adapter 支援→相關指南。兩新節落位（型別之後、訂閱之前）與 EN L31-99 完全一致。EN deferred 清單第三項標號誤植「1.」，譯文逕按 1／2／3（渲染等價）並記譯註 L427——處置正確。導讀／正文／譯註為 corpus 包裹層，非偏差。

### 4. 自包含 ✅

檔頭 blob 與當前 EN hash-object 相等（fresh）；對齊 commit 存在。link_check 1820 連結全綠；正文指名的兩個範例路徑實體存在；README L53 已索引。相關指南三連結走 EN 原文路徑（corpus 慣例，greeks.md L81 同構）。譯註自帶決策理由（收斂出處與分工、標號處置、ATM／moneyness 譯法、遲滯登錄狀態、greeks 族群保留理由），讀者無需額外資訊可理解。

### 5. 內容精準度 ⚠️

- 9/9 python code blocks 與 mermaid 逐字一致；序列化形式 `VENUE:UNDERLYING:SETTLEMENT:EXPIRY` 兩形、`<UNDERLYING>.<VENUE>` 佔位、根代碼清單（ES/NQ/RTY/MES/MNQ/SR3 SOFR/CL WTI）、Rust API 三列、`FeeModelAny` 兩形全逐字。
- **（工單重點 3）adapter 表與 greeks.md venue 語彙一致**：五 venue 英文原名兩頁完全相同（greeks.md L349「Bybit、Deribit、Derive、Interactive Brokers 與 OKX」＝EN greeks.md L404 原序；options.md 表序 Deribit 首位＝EN options.md L462 原序——各鏡像其 EN 源，語彙零漂移）；OKX 選擇權鏈由不支援改支援已正確落地，Derive／IB 新列逐格 Yes/是。
- 唯一精準缺口：L80「百分位」（見 🟡-1）。

### 6. Signal/Noise Ratio ✅

High signal 充分：五觸發條件、兩條啟動路徑（即時／延後）、Delta 三段時序（ATM 已知前／後／切換前）、撮合模型 taker/maker 語義、費用模型配置「不從 venue 名稱推斷」、識別碼兩套 symbology 規則與邊界（2026-06-29 MES/MNQ 截止）。EN 引文塊＋譯文並存為 corpus 慣例（continuous_futures.md 同構），非本頁噪訊；譯註 5 條皆為決策記錄非流水；導讀一段總覽與 corpus 各頁體例一致。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | 精準（數值單位詞） | L80 | 「SOFR 與 WTI 則使用**百分位**」譯 EN "hundredths"（L78）。「百分位」在中文數學慣例為 percentile（百分位數），此處實義為「百分之一單位」（SOFR/WTI 履約價報價精度）；且同頁 L82 譯 "thousandths" 為「千分之一」，形成同構詞的兩種譯法並存。語義可誤讀、與 L82 不對仗 |
| 🟢 | 精準（內部對仗） | L44 | 「作為**參考價格**的 `InstrumentId`」譯 EN "reference-price `InstrumentId`"——InstrumentId 是價格參考**商品**的識別碼而非價格本身；本頁 L74 同概念已用「系列的**價格參考**」。建議改「作為價格參考的 `InstrumentId`」與 L74 對仗（EN 兩形本身皆壓縮，屬可辯護直譯） |
| 🟢 | 精準（EN 側缺陷鏡像） | L102 | 「Deribit、Bybit 與 OKX 這類 venue 在其選擇權市場旁發布即時 greeks」僅列三 venue，而 adapter 表已五家——忠實鏡像 EN L103（EN 新增 Derive／IB 時未同步 intro 句）。非 ZH 缺陷，可回報 upstream |
| 🟢 | 自洽（括注策略待裁決） | L78/L82/L84/L92/L95 | 「根代碼（root）」「價外翼（wing）」「網格原點（grid origin）」採首現括注（receipt 待辦表明載策略），L82「覆寫根代碼」、L84「不支援的根代碼」為裸用——若日後 glossary 裁決收錄為 B 詞，需補逐次括注；目前與 receipt 宣稱一致，非違規 |
| 🟢 | 跨頁觀察（非本頁動作） | event_sourcing.md L556 | 該頁譯註稱完整詞對「glossary 尚未收錄，已列入 receipt 待辦」，glossary 現已收錄（B 表 L341）——過時宣稱在 event_sourcing 頁，本頁譯註（L426「已登錄」）為正確版本 |

## 改善建議

1. （🟡）L80「使用百分位」改「使用百分之一」——與 L82「精確到千分之一」對仗，消除 percentile 歧義；單詞修改。
2. （🟢，可選）L44 改「作為價格參考的 `InstrumentId`」，與 L74「系列的價格參考」內部對仗。
3. （🟢）根代碼（root）／價外翼（wing）照 receipt 待辦排入 glossary 裁決；若升 B 詞，補 L82/L84 括注。
4. （🟢）EN L103 intro 三 venue 欠列可透過 upstream 渠道回報；譯文維持鏡像不動。
5. （🟢）event_sourcing.md L556 過時宣稱由該頁次輪對帳順手更新，本頁無動作。

## 複核聲明

本次為 READ-ONLY 檢查（僅寫入本報告；term_gate／link_check 輸出暫存 .agent-tmp 已清理）；未修改目標文檔、未 commit。EN blob 驗證為當前值，若上游 `docs/concepts/options.md` 後續變動，本報告的新鮮度結論即失效。機械驗證覆蓋可靜態核對的宣稱（殘留掃描、code block／mermaid 逐字、標題對位、括注紀律、路徑存在性、glossary／greeks.md／event_sourcing.md 跨頁對照、兩個 corpus gate）；識別碼計算與鏈引擎的執行期行為未實跑（屬測試套件範疇）。工單四項重點（reference price 收斂＋glossary 分工、兩新節銜接、adapter 表與 greeks.md venue 語彙、deferred 五觸發條件）全部通過。
