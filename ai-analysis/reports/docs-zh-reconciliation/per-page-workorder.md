# docs-zh 對帳——單頁工單模板（Pilot 定稿 v1，2026-10-17）

> 適用：W2a/W1/W2b 各波次單頁對帳工單。Pilot 三頁（funding_rate_update／accounting／execution/index）實測校準後定稿；回饋來源＝三份 pilot receipt §模板反饋＋term_gate 修復單。

## 模板本文（派工時整段複製＋填 <角括號>）

```
[work order] docs-zh 對帳——單頁。Repo：/Users/ctai/Github/nautilus_trader
目標頁：<zh 路徑>（EN 對應 <en 路徑>；EN ref=55c0e82053；drift <N> 行）
〔搬移頁加註：跨路徑 diff 形態 git diff <hash>:<舊en> 55c0e82053:<新en>；先讀 w0-mapping.md 相關列消歧「拆走節」的整段刪除假象〕

1. 讀檔頭「最後對齊」hash；git diff <hash>..55c0e82053 -- <en 路徑> 逐 hunk 分類：
   A 機械（路徑/格式/語義不變）｜B 新增段落（翻譯）｜C 語義改寫（整節重譯）。
   🔴 節級就高不就低：一節內混合 A+C 者整節按 C 處理。
   🔴 C 類從寧認定：定義、否定詞、條件、預設值、API/參數、算例、金額/費用/精度/舍入/負值、跨節相依敘述。
2. 套入譯文：A 套用；B 翻譯；C 對照新 EN 全節語境整節重譯（禁 hunk 貼補）。
   術語依 ai-analysis/glossary.md；首次出現括注；文體對照同頁/同群現有譯文。
   數字、幣別、公式、code sample、API 名逐字核對 EN（偏差＝錯誤）。
   新術語（glossary 未收）首現括注＋記入 receipt 待辦（禁自改 glossary）。
   EN 內容移往他頁者：既有譯文移頁尾「### 待分流」小節＋譯註，不刪（去向頁譯完後搬移）。
   連結錨點 URL 避免裸 B 詞（term_gate 不剝錨點）。
3. 檔頭最後寫入：最後對齊 55c0e82053＋EN blob: <git rev-parse 55c0e82053:<en>> 。
4. 驗證（貼尾行＋exit）：
   uv run --project python --no-sync python ai-analysis/scripts/link_check.py（corpus 全綠）
   uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
   （語義：本頁 0 findings 為硬要求；corpus 若因他頁預存 findings exit 1，記錄並歸因＝非本頁。）
   🔴 禁跑 --drift --en-ref（dirty tree fail-closed，設計行為；commit 後由主 session 統一驗）。
5. Receipt 寫 ai-analysis/reports/docs-zh-reconciliation/receipts/<頁名>.md：
   逐節分類→處置表｜C 類重譯要點（每節最易錯三件事）｜新術語待辦｜
   待分流清單（如有）｜未涵蓋變更＝零聲明｜驗證輸出節錄｜並行變更聲明
   （工作期間其他檔案被改之狀態——gate 計數差異先歸因再解讀）。

約束：只動目標頁＋該 receipt；禁 commit/push；Edit/Write 工具（禁 sed）；
不動 EN/README/glossary/其他頁。回報：分類統計、C 類清單、驗證輸出、模板反饋（如有）。
```

## Pilot 實測備註（派工者參考，不進工單本文）

- 輕度頁（≤10 行）：模板全流程可行；「禁 hunk 貼補」在小頁無感，屬大頁約束。
- 高風險頁：C 類「重譯要點」欄位實渠有效（accounting 9 節 C 類全數落地、獨立對照待 R5 收線）。
- 搬移頁：跨路徑 diff 會把拆走節整段當刪除——必須配 w0-mapping 列號消歧，否則分類失真。
- consistency（gate 第 7 項）與 R5 獨立對照由主 session 驗收段派發，不進單頁工單（writer 不自評）。
- term_gate HTML 註釋豁免、跨行括注容錯（至多單一換行）、強化學習碰撞詞 strip 皆已落地（test_term_gate.py 10 測例）；錨點 URL 豁免未做——以工單約定代。
