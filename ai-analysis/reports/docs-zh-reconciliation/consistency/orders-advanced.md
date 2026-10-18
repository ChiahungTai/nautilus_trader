# Consistency 檢查報告：concepts/orders/advanced.md（docs-zh）

**檔案**: `ai-analysis/docs-zh/concepts/orders/advanced.md`（388 行，W2a 對帳後 working tree 版本）
**對照**: `docs/concepts/orders/advanced.md` @ `55c0e82053`（EN blob `1a6fbc942d1b145041380ed25a830159b4dd8cf7`，兩者均機械驗證相符）
**依據**: W2a receipt `receipts/orders-advanced.md`（A 8 節／B 7 節／C 3 節）＋ consistency skill 六維
**檢查日期**: 2026-10-17 · **整體評分**: **92/100**

## 檢查範圍（依工單四個重點）

1. 連動類型（OTO/OCO/OUO）語義節互相一致、兄弟成交更新規則
2. 7 個 B 類新節（#4 Strategy-managed／#6 Child sizing／#7 Required sizing state／#8 Child lifecycle／#10 support_contingent_orders 段落群／#14 reduce-only resizing／#15 zero capacity）與 C 類節銜接
3. reduce-only 子單追蹤語彙 vs `strategies.md` market exit 語彙
4. bracket example 頁內去重後無重複段落

## 六維結果

### 1. 自洽性 ⚠️（輕微）

- OTO/OCO/OUO 三定義（57–62 行）與各展開節一致：OTO「釋放」語義貫穿觸發模型表（149–159）、FULL 生命周期兩路徑（175／178）；OCO「請求取消」與 best-effort＋race 提醒（224–230）一致；OUO「請求數量更新」與目標／傳播規則（236–268）一致。
- 兄弟更新規則鏈無矛盾：OUO 兄弟目標（236–240）→ reduce-only 傳播三規則（257–262）→ 零容量兩路徑（272–277）；「絕不低於兄弟先前成交」（262）正是「調整為其已成交數量再取消」（276）的下界，規則鏈自洽。
- 「未成交（open）且非本地活躍（active local）」資格條件在 OTO（94）、OCO（227）、OUO（243）、reduce-only 傳播（254）四處措辭完全一致。
- 導讀「五項注意事項」＝實際 5 個 bullet（41–53），計數相符。
- **🟡 「resting order」兩形**：248 行「掛單（resting order）」vs 255 行「被動掛單（resting order）」——括注相同、中文兩形，讀者可能誤認兩個概念。EN 原文本身兩形（"resting reduce-only orders" vs "Passive orders resting"），譯文未反映此差異反而用同一括注。
- 🟢 「open」兩種括注（71 行 仍有效（open）關係 vs 78 行 未成交（open）委託）——名詞類別不同（關係 vs 委託），gloss 已消歧，屬合理區分。

### 2. 矛盾性 ✅

- 父委託容量兩態（167–169）、減量至已成交＝完結並 FULL 釋放（175）、取消／到期＝取消子單（178）三條路徑互補不衝突。
- quote→base 換算順序（價格→觸發價→book 最佳買賣價、賣用買價／買用賣價，184–187）與 OUO 端「調整後以 base 計、觸發不再換算」（266–268）一致。
- 全量 warning（214–217）與 OTO reduce-only 追蹤段（199–202）斷言相同（誰追蹤什麼），無新舊語義殘留——receipt #11 指出的舊語義回歸風險未發生。
- vs `strategies.md`（focus 3）：本锣 EN 從未出現 "market exit"，譯文正確未用「市場退出（market exit）」；reduce-only 兩頁同採英文保留慣例；denied／rejected 映射（本頁 47 行 拒絕（denied）＝execution engine 否決、303／361 行 駁回（rejected）＝venue 端）與 strategies.md（720 行 自動拒絕（denied））及 glossary 273–274 條目（NT 刻意區分）一致。無矛盾。
- `oto_trigger_mode`／`OtoTriggerMode`（本頁，BacktestVenueConfig）與 accounting.md 的 `oto_full_trigger`（sandbox adapter）為不同層配置，兩者皆存在於 codebase，非同名衝突。

### 3. 順序（對照 EN）✅

- 章節骨架與 EN 逐節對齊：Order lists → Contingency types（Strategy-managed → OTO[Child sizing → Required sizing state → Child lifecycle → Trigger models → full-fill strategy] → OCO → OUO[sibling fill → reduce-only resizing → zero capacity]）→ Constructing → Bracket → Related guides，7 個 B 節全部在 EN 對應位置。
- B/C 接縫無斷裂：B#4 引入的「strategy 管理＋非本地活躍」概念被 C#12／C#13 的分支正確消費；B#6–#8 以「目標」一詞串接（計算→前提→套用）；B#10 的 FULL 引用依賴 A#9 觸發模型表已先行定義；B#10 尾段（196–197）以同頁錨點指向 B#14，錨點可解析。
- ZH 專屬結構（導讀／正文／譯註）為 corpus 慣例（positions／overview／synthetics／architecture／live／rust 皆設 `## 正文`）。
- 編號清單、標題層級無跳級；OTO sequence 兩項同用 `1.` 與 EN 一致。

### 4. 自包含 ✅

- 8 個檔案連結全部存在（機械驗證）：EN advanced.md、glossary.md、README.md、positions.md、bar-execution.md、orders/index.md、emulated.md、execution/index.md。
- 3 個錨點全部成立：`#base-currency-commissions`（EN positions.md:155 `### Base-currency commissions`）、`#ohlc-price-simulation`（bar-execution.md:53）、同頁中文錨點 `#回測-reduce-only-數量調整`（指 246 行標題，GitHub 錨點規則相符）。
- 對齊 metadata 相符：`55c0e82053` 可解析為 commit；`git hash-object docs/concepts/orders/advanced.md` ＝ 檔頭聲稱的 blob hash（逐字相同）。
- 譯註聲稱的三個先例全部查證為真：execution/index.md:414 `## Own order books`（標題保留先例）、live.md:24/157（同頁中文錨點先例）、strategies.md:28/36/148（跨頁 EN 路徑＋錨點先例）。
- 🟢 譯註「glossary 待辦見 receipt」未附路徑（實體＝`receipts/orders-advanced.md` §3）——專案內可解，外部讀者需自行查 reports 目錄。

### 5. 精準度 ✅

- 兩個 code block（Rust／Python）與 EN **byte-identical**（機械比對：block 0 IDENTICAL、block 1 IDENTICAL）。
- API／配置名全部存在於 codebase：`OtoTriggerMode`、`manage_contingent_orders`、`support_contingent_orders`、`exec_spawn_id`、`OrderFactory.bracket`。
- receipt §2 列的「最易錯三件事」逐項複核無誤：cap 公式「已成交**加上**經手續費調整部位」（103–105）、三步驟順序與 "When configured" 只限第三步（106–107）、失敗範圍兩級（ID 衝突中止該父事件 128 vs 其他缺失只凍結該子單 129–130）、resize-then-cancel 順序（276–277）、換算鏈與「一經換算即持有 base」（184–187）。
- 停損單（stop order）（189／267）＝ glossary:159 條目；連動委託／父子兄弟連結委託／進出場委託＝ glossary:71/192/193 條目。

### 6. Signal/Noise ✅

- High signal 保留完整：元件決定行為的核心提醒、失敗範圍分級、換算鏈、容量兩態——語義密度與 EN 等價。
- 雙語 EN 引文（16–20、300–305）為本頁既有慣例（W2a 僅同步 every→each，非新增重複）；code 範例逐字鏡射為翻譯專案慣例——均不扣分。
- 去重確認（focus 4）：全檔無重複內容行（機械 uniq -d 僅命中 `:::`／fence 等結構標記）；Example 段（321–322）不含 defaults 重述（defaults 資訊僅在節首 309–313），receipt #17 的頁內去重屬實。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | 自洽／跨頁詞彙 | 197 等（釋放）vs accounting.md:46（釋出（release）） | OTO「release」語境跨頁兩詞：本頁譯「釋放」並記 glossary 待辦；同期對帳的 accounting.md 對同一 OTO 機制（`oto_full_trigger` 語境 exit 釋出）譯「釋出（release）」。glossary:194 現行條目未涵蓋 OTO 語境，兩頁各自合於現行條文但彼此分歧 |
| 🟡 | 自洽（術語） | 248 vs 255 | 「掛單（resting order）」與「被動掛單（resting order）」並存：括注相同、中文兩形；EN 原文兩處本有差異（resting／passive resting），譯文同括注反而抹平了差異 |
| 🟢 | 自洽（術語） | 202 | "matching price" 譯「匹配價」，其餘 matching 語境譯「撮合」（19／192／264）——同源詞兩譯，語境可辨 |
| 🟢 | 自洽（摘要詞） | 9 | 導讀用「定量」概述，正文 Child sizing 節名用「數量計算」——摘要與節名未對齊（receipt §3 建議 sizing 入表用「定量（sizing）」，入表前導讀宜從節名） |
| 🟢 | 自包含 | 379／387 | 譯註「見 receipt」未附相對路徑 |
| 🟢 | 自洽（合理差異） | 71 vs 78 | 「open」關係譯「仍有效」、委託譯「未成交」——類別不同，gloss 消歧，無需改 |

## 改善建議

1. **（🟡 跨頁）** 待 glossary release 條目補訂 OTO 釋放語境後，統一本頁「釋放」與 accounting.md「釋出（release）」；本頁 receipt §3 已列待辦，執行時需兩頁同步（single-source drift 防護：改 glossary 條目時 rg 全 corpus 引用）。
2. **（🟡 術語）** 統一 resting order 譯形，或讓括注反映 EN 差異（如被動掛單標 （passive resting）），二擇一。
3. **（🟢）** 導讀「定量與取消行為」改「數量計算與取消行為」對齊節名；譯註「見 receipt」補路徑 `../../reports/docs-zh-reconciliation/receipts/orders-advanced.md`。
4. 無需變更項：雙語引文、code 逐字鏡像、`## 正文` 結構均為 corpus 慣例，維持現狀。

## 機械驗證證據

| 檢查 | 命令 | 結果 |
|---|---|---|
| 對齊 commit | `git rev-parse 55c0e82053^{commit}` | 解析為 `55c0e82053142bce3a5cba4de4221d3929c2d3bc` |
| EN blob hash | `git hash-object docs/concepts/orders/advanced.md` | `1a6fbc942d...` 與檔頭聲稱逐字相同 |
| 連結存在 | 迴圈 `[ -f ]` 8 檔 | 全 EXISTS |
| 錨點 | rg 標題文本 | positions.md:155／bar-execution.md:53 成立；同頁錨點指 246 行標題 |
| code block 逐字 | python 比對 fenced blocks | EN 2／ZH 2，皆 IDENTICAL |
| 重複段落 | `sort \| uniq -d` | 僅結構標記（`:::`／fence），無內容重複 |
| API 存在 | rg python package | `OtoTriggerMode`／`manage_contingent_orders`／`support_contingent_orders`／`exec_spawn_id` 全命中 |
| 譯註先例 | rg corpus | execution/index.md:414／live.md:24／strategies.md:28 全為真 |
| W2a diff | `git diff HEAD -- <zh>` | 僅本檔 M＋receipt 新增；blockquote every→each 已同步 |

> 註：本報告為 READ-ONLY 檢查（僅寫本報告檔）；term_gate／link_gate 以 receipt §7 最終輸出為準（exit 0／1818 links／302 pairs），未重跑。
