# Receipt: concepts/accounting.md 對帳（Pilot 高風險 C 類案例）

- ZH 頁：`ai-analysis/docs-zh/concepts/accounting.md`
- EN 頁：`docs/concepts/accounting.md`
- 對齊基準：`1c9513641e` → `55c0e82053`（EN blob `86f912c607cdac6d4bb170045d65e19d72c41605`）
- diff 規模：147+ / 108−（16 hunks）
- 分類統計（以 EN 節為單位）：C 類 9 節／B 類 2 節／A 類 7 節（另有 6 節 EN 無 diff）
- 風險等級：高（會計域＝EP 高風險 C 類，從嚴判定——涉及金額／鎖定語義／負值／捨入鉗制的敘述一律 C）

## 逐節分類與處置

| EN 節 | 分類 | 處置 |
|---|---|---|
| （檔頭導言，無標題） | A | 純 rewrap（every→each），ZH 語義等值不動 |
| H2 Account types | C | 整節重譯（見要點 1） |
| H3 Cash accounts | C | 整節重譯＋大幅擴充（見要點 2） |
| H4 Simulated short-selling checks | C | **全新節**全文翻譯（見要點 3） |
| H3 Margin accounts | C | 重譯範圍句＋reduce-only note（否定條件重構，見要點 4） |
| H3 Betting accounts | A | 僅句讀（；→。）與 specialised→specialized，ZH 標點套用 |
| H3 Wallet accounts | C | 重構為條列＋bold；負值／上限語句逐句核對（見要點 5） |
| H2 Balance model | C | 重譯（見要點 6） |
| H2 Currency and valuation contracts | A | retain→keep／remains→stays 語義等值，ZH 不動 |
| H2 Margin scopes | C | note→warning＋取代語義重譯（見要點 7） |
| H3 Per-instrument queries | 無 diff | 不動 |
| H3 Account-wide queries | 無 diff | 不動 |
| H3 Totals | 無 diff | 不動 |
| H3 Python binding boundary | C | 重譯（見要點 8） |
| H3 Portfolio-level queries | C | 新增段落翻譯＋改寫句重譯（見要點 9） |
| H3 Worked examples | 無 diff | 不動（code sample 逐字核對＝一致） |
| H2 Margin models | C | 重譯（見要點 10） |
| H3 Overview | B | TD Ameritrade 移除、for example 改寫——新增語句翻譯 |
| H3 HEDGING-mode netting | C | 整節重譯（見要點 11） |
| H3 Available models（含兩個 H4） | A | 僅 bold 強調，ZH 套用 bold；公式／code 不變 |
| H3 Default behavior | 無 diff | 不動 |
| H3 Worked example: EUR/USD | C | 金額變更（見要點 12） |
| H3 Python model selection | A | 「目前的」刪除（current dropped），ZH 套用 |
| H2 Adapter convention／H3 Building AccountBalance | B | helpers→constructors 措辭，ZH「衍生輔助建構子」→「衍生建構子」 |
| H3 Building MarginBalance | A | 表格連字號＋:::note→:::info，ZH directive 套用 |
| H2 Related guides | A | 連字號，ZH 不受影響 |

ZH overlay 節（非 EN 鏡像）：導讀——補入 Cash 買賣單鎖定語義與模擬放空檢查描述；譯註——新增「本次對齊引入術語暫以首現括注、詞表補錄待辦」條，v1 殘留聲明（無 `nautilus_trader.` import）複核仍成立。

## C 類節重譯要點（每節最易錯三件事與處理）

1. **Account types（表格＋Wallet 段）**：① Cash 列鎖定物從「每個部位的名目金額」改為「買單鎖名目、賣單鎖基準資產數量」——逐 cell 重譯，非局部改字；② Wallet 執行客戶端狀態從「仍在開發中」改為「支援本地簽署 Uniswap V3 市價交換（market swap）但尚未達生產等級」——狀態宣稱反轉，不得沿用舊否定句；③ 第四種帳戶類型的引入句從「pick one of three…A fourth account type」改為兩個獨立句——ZH 拆句重組，保留三選一＋Wallet 例外並存的語義。
2. **Cash accounts（擴充段落）**：① 「locks nothing」為粗體否定——譯「**不鎖定任何東西**」保留強調與否定範圍（僅限 `base_currency()` 為 None 的商品）；② 「deny a sale for lack of the very balance it credits」自指結構——譯為「缺少『這筆賣出本身就會入帳的餘額』而否決賣出」，避免把 credits 誤譯為手續費；③ live 邊界段的三重否定（not tracked／not checked／including across concurrent sells）——以「不在本地追蹤或檢查，跨多筆併發賣出亦然」單句承載，不拆成「不追蹤」與「不檢查」兩個獨立範圍。
3. **Simulated short-selling checks（新節）**：① 檢查時點＝提交時（at submission）且對象僅 Cash 帳戶股票／二元選擇權賣單——時點與標的限定詞逐字保留；② 上限基準＝「其所選部位中的多頭庫存，含已執行待部位更新的成交」——including 子句修飾庫存而非數量，譯文以逗號附掛保持修飾對象；③ `oto_full_trigger` 預設 `false` 與 `true` 效果方向相反——譯文兩處明寫「預設…為 false」「設為 true 可讓…只在完全成交後釋出（release）」，default 值與釋出時機皆逐字核對 EN。
4. **Margin accounts（reduce-only note）**：① 因果方向反轉——舊版「因為只能減少曝險，所以不計入」；新版「只能減少曝險；因此不計入或不增加」——重譯保持「只能減少曝險」為前提句；② 兩個否定（不計入 `balance_locked`／不增加初始保證金）範圍分屬現金帳戶與保證金帳戶——譯文以「在現金帳戶上…在保證金帳戶上…」對位，禁止合併為單一否定；③ Wallet 例外句不變——僅隨句構調整位置。
5. **Wallet accounts（重構＋負值）**：① 回報狀態三值改條列——`free = total - locked` 保持等式逐字；② 「contribute totals only」加粗——譯「**只提供總額**」，忽略輸入值／保留本地保留量／重新推導 free 三動作順序不變；③ 負值總額「rejected rather than applied」＝負值處理——保留「會被拒絕，不會被套用」的強對比；amendment pending 時「保留全部觀察餘額」與 locked 上限至 total、free 為零的條件鏈逐項核對。
6. **Balance model**：① **鉗制對象變更**——舊「clamp the derived field」→ 新「clamps the venue-reported field into `[0, total]`」；譯文從「把推導欄位鉗制」改為「把 venue 回報的欄位鉗制」，此為本節最關鍵語義差異；② 表格 cell 從「推導值並鉗制於 [0, total]」簡化為「由兩者推導」——鉗制敘述自表格移除，譯文不得在表格殘留舊鉗制語；③ 表頭「Rust helper」→「Rust constructor」——全文「輔助建構子」統一改「建構子」（含 Adapter 慣例節）。
7. **Margin scopes（:::warning）**：① directive 從 note 升級 warning——ZH 同步改 `:::warning`；② 新增條件「未攜帶任何餘額或保證金的事件讓先前儲存保持不變」——為取代語義的例外子句，譯為獨立句；③ 餘額處理從「清單同樣被取代」改為「事件攜帶的餘額逐貨幣取代、未攜帶的貨幣保留」——新舊語義不同（整體取代 vs 逐貨幣部分保留），譯文按新義重寫。
8. **Python binding boundary**：① 宣稱反轉——舊「既有的 Python 方法…保持不變」→ 新「Python 確實會暴露其他變動方法」；若沿用舊句會宣稱錯誤的 API 合約，整句重譯；② 六個不暴露的 Rust 方法名與四個暴露的 Python 方法名逐字保留 code span；③ 「mutation methods」兩處統一譯「變動方法」。
9. **Portfolio-level queries**：① 新規則「僅帶 venue 的查詢只在該 venue 恰好發行一個帳戶時才能解析」——exactly-one 條件為新增解析契約，譯文「只有在…恰好發行一個帳戶時才能解析」逐字對應；② 回傳語義從「否則回傳 None」改為「若無保證金帳戶可解析，則回傳 None」——條件主體從查詢改為帳戶解析；③ detached snapshot 加粗＋首現括注「分離快照（detached snapshot）」。
10. **Margin models（節引言）**：① 儲存名稱從私有 `_account_margins`／`_margins` 改為帳戶的 `margins`／`account_margins` 儲存——API 名稱合約變更，譯文更換 code span 並補「帳戶的」限定；② 「不經過模型」的旁路語義不變——僅換儲存名。
11. **HEDGING-mode netting**：① **開倉定義變更**——舊「每筆成交都會開立自己的 Position」→ 新「新 position ID 的第一筆成交開立 Position，後續成交可更新該部位」；沿用舊譯會陳述錯誤的行為，整句重譯；② 重放規則改條列——三規則（同側加權／反側部分平倉／穿越零採翻轉價）逐條對譯，順序不動；③ 等價宣稱改條件化——舊「對同一成交序列算出相同維持保證金」→ 新「相同模型與槓桿下，若折算後淨數量與均價一致則一致」；三重前提（同模型／同槓桿／折算結果一致）缺一不可，譯文完整列出。
12. **Worked example: EUR/USD**：① **金額 $10,000→$1,000**（1000→500 需求誤差重算後的算例修訂）——譯文數字逐字更換；② 其餘數值（100,000 EUR／1.10000／$110,000／50x／3%／$3,300／$66／3.00%／0.06%）逐項 rg 核對一致；③ 句讀從分號改句號（blocks／allows 分立兩句）。

## 未涵蓋變更聲明

**零**——diff 16 個 hunk 全數落入上表節次；EN 節結構與 ZH 節結構一一映射（H4 新節已建），無未知去向或重複節。

## 驗證證據（命令＋exit code＋節錄）

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1659 link(s) all resolve
exit 0

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 9 bare B-term occurrence(s):   ← 首跑；其中 1 筆在本頁（「追蹤委託」漏括注），已修
exit 1（首跑）→ 復跑本頁 0 筆：

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py   # 修後復跑
[FAIL] 8 bare B-term occurrence(s):   ← 全部位於 execution/{index,algorithms,reconciliation}.md
exit 1（8 筆皆 W0 遷移頁既有 findings，git status 證實本單未觸及該三檔；accounting.md rg 計數＝0）

$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py --drift --en-ref 55c0e82053
[FAIL] working tree dirty（docs/、ai-analysis/docs-zh/、ai-analysis/README.md 有未提交變更；硬 gate 只對已提交樹生效）
exit 2   ← G0 fail-closed 設計使然（本頁＋funding_rate_update.md 皆未提交）；本頁 drift 歸零待 commit 後跑硬 gate 機械確認
```

## 殘留與待辦

- 本頁 `最後對齊 55c0e82053`＋`EN blob: 86f912c607cdac6d4bb170045d65e19d72c41605` 已寫入檔頭（內容覆蓋後最後寫入，依 EP 已決策 2）。
- 新術語「基準資產（base asset）」「庫存（inventory）」「放空（short-selling）」「連動出場委託（contingent exit）」「分離快照（detached snapshot）」暫以首現括注處理；glossary 補錄待主 session 統一辦理（本單僅限目標頁＋receipt）。
- consistency 六維單檔檢查（每頁 gate 第 7 項）屬主 session/reviewer 流程，未在本單執行；C 類節獨立對照（EP R5）待獨立 reviewer 抽查。
