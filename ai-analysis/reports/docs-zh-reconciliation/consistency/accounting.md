# Consistency 六維單檔檢查：concepts/accounting.md

- ZH 頁：`ai-analysis/docs-zh/concepts/accounting.md`（全文完整讀取，非僅 diff）
- EN 對照：`docs/concepts/accounting.md`
- 對齊基準：檔頭 `55c0e82053`（v2.0.0rc7，upstream/master）／EN blob `86f912c607cdac6d4bb170045d65e19d72c41605`
- 檢查日期：2026-10-17 · 依 receipt `receipts/accounting.md`（C 類 9 節重譯／B 2／A 7／無 diff 6）聚焦重譯節與未動節銜接

## 總評

**9.3 / 10 — Gate PASS（0 🔴）**

高風險對帳後的品質良好：重譯節（Cash/Wallet/餘額模型/Margin scopes/Python binding boundary/Portfolio-level/HEDGING/EUR-USD）與未動節（Per-instrument／Account-wide 查詢、Totals、Worked examples、Default behavior）的術語與語義銜接乾淨，未發現任何矛盾陳述或算例錯誤。兩處 🟡 均為術語形式偏差（非語義錯誤），位於導讀與兩個 gloss 注記。

## 六維小節

### 1. 自洽性（9/10）

核心術語跨新舊節一致：

| 術語 | 本頁用法 | 單一源核對 |
| --- | --- | --- |
| 委託（order） | 全文 14 處 | glossary L55 一致 |
| 未成交委託（open order） | L52/L79（2 處標準形）；L90/L135 夾入 spurious（fill） | glossary L158＝未成交委託（open order）→ 見 🟡-2 |
| 逐倉（isolated margin）／全倉（cross margin） | L134/L139/L172/L190/L225/L232/L335-337 | glossary L220 一致 |
| 逐金融商品（instrument）／帳戶整體 | 全頁統一 | glossary L333（帳戶整體已收錄）；index.md:98、portfolio.md:85 同詞 |
| 鉗制 | L103/L327（2 處同詞） | fill-models.md:67 同詞（該處帶（clamp）gloss，本頁無）→ 見 🟢-1 |
| 鎖定 vs 保留 | 語義分工清楚：locked 譯「鎖定」，reserve 譯「保留」 | 與 corpus 一致 |
| 逐日盯市（mark-to-market） | L9/L122/L209 統一 | 譯註宣稱之 corpus 統一屬實：`rg '盯市' | rg -v '逐日盯市'` 全 corpus 0 hit |
| 二元選擇權 | L34/L42（2 處） | corpus 無「二元期權／二值選擇權」競爭變體（rg 0 hit） |
| 連動出場委託（contingent exit） | L46 | 與 orders/advanced.md:98「連動出場保護」同家族；glossary 補錄已在譯註聲明為待辦 |

重譯↔未動節銜接點逐項核過：未動的查詢小節（L172）用「全倉（cross margin）」與新譯 Margin scopes 節一致；未動的 Worked examples（L225/L232）「帳戶整體條目」與新譯範圍術語一致；未動的 Default behavior 與新譯 Margin models 節、backtesting/accounts-and-margin.md:84-85（「預設 `LeveragedMarginModel`…改傳入 `StandardMarginModel`」）三方一致。 receipt 要點 6 要求「鉗制敘述自表格移除」——L99-101 表格 cell 已確認無殘留鉗制語。

### 2. 矛盾性（10/10）

未發現矛盾。重點複核：

- **EUR/USD 算例**（L301-315）：$110,000 × 0.03 = $3,300（3.00%）；($110,000 ÷ 50) × 0.03 = $66（0.06%）；$1,000 帳戶 → 標準擋下／槓桿放行。算術與 EN 逐字一致，與說明文字無矛盾。
- **餘額不變量** `total == locked + free`（L93）與 Wallet 節 `free = total - locked`（L77）、locked 以 total 為上限且 free 為零（L81）、Adapter 慣例節（L327）四方一致。
- **live vs 回測邊界**：L38（live 不在本地追蹤庫存）與 L42（回測與 sandbox 送單檢查）範圍限定詞分明，非矛盾而是互補。
- **:::warning 取代語義**（L143-149）：整體取代 vs 「未攜帶任何餘額或保證金的事件保持不變」 vs 「餘額逐貨幣取代、未攜帶貨幣保留」三層敘述與 EN 逐句對應，內部自洽。
- **reduce-only note**（L61-63）：現金帳戶不計入 `balance_locked`／保證金帳戶不增加初始保證金兩個否定範圍對位清楚，與表格「引擎鎖定的內容」無衝突。

### 3. 順序（10/10）

32 個標題與 EN 一一映射、層級相同、無跳級：H2 帳戶類型 → H3 Cash → H4 模擬放空檢查 → H3 Margin/Betting/Wallet → H2 餘額模型 → H2 貨幣與估值合約 → H2 保證金範圍（H3×2）→ H2 Strategy 查詢 API（H3×6）→ H2 保證金模型（H3×6，含 H4×2）→ H2 Adapter 慣例（H3×2）→ 相關指南。ZH overlay 節（導讀／譯註）位置符合 corpus 慣例（portfolio.md、positions.md、adapters.md 同構）。

### 4. 自包含（10/10）

- 8 個外部連結目標全存在（ls 逐項驗）：`docs/concepts/{accounting,portfolio,positions,adapters}.md`、`docs/concepts/backtesting/{index,accounts-and-margin}.md`、`docs/integrations/blockchain.md`、`ai-analysis/{glossary,README}.md`。
- 3 個深連結 anchor 在源檔逐一定位：`portfolio.md:109 #equity-and-mark-to-market`、`accounts-and-margin.md:87 #margin-models`、`accounting.md:167 #margin-scopes`。
- 內部連結指向 EN 原文（非 ZH 姊妹頁）＝ corpus 明文慣例（positions.md:414、reports.md:458 譯註：「原文內部連結一律改指原文 `docs/` 路徑」），非本頁缺陷。
- 機械複驗：`uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → **exit 0**，`[OK] link_check: 1671 link(s) all resolve`。
- 導讀的互文宣稱查證屬實：overview.md:172 確有「## 帳戶類型」清單；backtesting/accounts-and-margin 頁與 portfolio 頁存在且內容對應。

### 5. 精準度（10/10）

- **新鮮度**：`git hash-object docs/concepts/accounting.md` = `86f912c607cdac6d4bb170045d65e19d72c41605` ＝檔頭 EN blob；`git rev-parse 55c0e82053:docs/concepts/accounting.md` 同 blob——檔頭記錄與工作樹 EN 內容完全一致（main 含 55c0e82053＝tag v2.0.0rc7）。
- **Code blocks**：EN/ZH 各 4 塊，awk 抽取 fence 內容 diff → **exit 0**（逐字元一致）；程式碼塊確無任何 import（譯註 L349 宣稱複核成立）。
- **API 簽名**：逐金融商品／帳戶整體／總計三組簽名、portfolio 層級 9 個簽名、Python binding boundary 的 6 個不暴露＋4 個暴露方法名，與 EN 逐字碼比對一致。
- **數字／幣別**：100,000 EUR／1.10000／$110,000／50x／3%／$3,300／$66／3.00%／0.06%／$1,000 全部與 EN 相同（receipt 要點 12 的 $10,000→$1,000 修訂已正確落地於 L315）。
- **Directives**：`:::note`（L61-63）、`:::warning`（L143-149）、`:::info`（L339-341）成對閉合，類型與 EN 三處一一對應（note/warning/info）。
- **關鍵語義抽查**（receipt C 類要點覆核）：「把 venue 回報的欄位鉗制於 `[0, total]`」（L103）＝新語義非舊「推導欄位」；Python binding「確實會暴露其他變動方法」（L194）＝反轉後宣稱；HEDGING「新部位 ID 的第一筆成交開立 `Position`」（L254）＝新開倉定義；三重等價前提（同模型／同槓桿／折算一致，L264）完整。

### 6. Signal/Noise（9/10）

- 導讀準確反映重譯後內容（四帳戶類型、Cash 鎖定語義、放空檢查、雙模型、HEDGING 淨額化），無過期宣稱。
- 譯註條目有據：新術語首現括注政策、glossary 補錄待辦、無 import 殘留聲明（機械驗證為真）、逐日盯市統一宣告（corpus rg 驗證為真）。
- 括注密度符合 corpus 慣例（機械規則：型別名保留原文；B 詞首現括注）。唯一小噪點：鉗制首現未括注（見 🟢-1），與 corpus 他頁形式不一。

## 問題清單

| # | 等級 | 位置 | 問題 | 證據 |
| --- | --- | --- | --- | --- |
| 1 | 🟡 | 導讀 L9 | 「Cash 帳戶**買賣單**的鎖定語義」——「買賣單」為 corpus 獨有名詞（全 corpus 僅此 1 處），glossary L55 標準＝委託（order），正文同概念用「買入／賣出委託（order）」（L25/L32） | `rg '買賣單' corpus` 僅本頁 1 hit；glossary L55 |
| 2 | 🟡 | L90、L135 | 「未成交**（fill）**委託（open order）」夾入多餘 （fill） gloss，偏離 glossary L158 標準形「未成交委託（open order）」；同頁 L52/L79 已用標準形（對應相同 EN 片語 "open orders"） | glossary L158；本頁四處同 EN 語兩種形 |
| 3 | 🟢 | L103 | 「鉗制」首現無 （clamp） 括注；corpus fill-models.md:67 形式為「鉗制（clamp）」 | rg 對照 |
| 4 | 🟢 | L135 vs L254 | `AccountsManager` 先以裸 code 出現（L135），中文「帳戶管理器」首現在其後（L254）；EN 原文同形（EN:177 裸 code、EN:334 prose），非譯文缺陷 | EN 對照 |
| 5 | 🟢 | L42、L48 | 「送單」為本頁局部動詞（EN "at submission"／"submission check"）；corpus 他處多用「提交」。語義無歧義 | `rg '送單'` 僅本頁＋spec_exec_testing 異義 1 筆 |
| 6 | 🟢 | （跨頁參照） | index.md:98 用「帳戶**型別**」描述本頁，本頁與 overview.md:172 用「帳戶**類型**」——corpus 層級變體，非本頁可修 | rg 三檔對照 |

無 🔴。

## 改善建議

1. （🟡-1）L9「買賣單」→「買入／賣出委託（order）」，與正文及 glossary 對齊。
2. （🟡-2）L90/L135 刪除「未成交（fill）委託」中的 （fill），統一為 glossary 形「未成交委託（open order）」。
3. （🟢，可留）L103 首現補「鉗制（clamp）」或在譯註新術語清單補列；送單可考慮改「提交」以貼近 corpus 主流。收單時一併處理 glossary 補錄（譯註既有待辦）。

## 機械驗證證據（命令＋exit code＋計數）

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1671 link(s) all resolve        exit 0

$ diff <(awk '/^```/{f=!f;next} f' docs/concepts/accounting.md) \
       <(awk '/^```/{f=!f;next} f' ai-analysis/docs-zh/concepts/accounting.md)
                                                   exit 0（4 code blocks 逐字一致）

$ git hash-object docs/concepts/accounting.md
86f912c607cdac6d4bb170045d65e19d72c41605           ＝檔頭 EN blob
$ git rev-parse 55c0e82053:docs/concepts/accounting.md
86f912c607cdac6d4bb170045d65e19d72c41605           ＝對齊基準同 blob

$ rg '盯市' | rg -v '逐日盯市'                      0 hit（統一宣稱屬實）
$ rg '二元期權|二值選擇權'                           0 hit（無競爭變體）
$ rg '買賣單'                                        僅本頁 L9 一處
```
