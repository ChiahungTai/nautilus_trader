# consistency 六維單檔檢查：backtesting/accounts-and-margin.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/backtesting/accounts-and-margin.md`（134 行）| **評分**: 97/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/backtesting/accounts-and-margin.md`（working tree 版，經 hash 驗證 = pin `55c0e82053` blob）。依 receipt `receipts/w1-bt-tail.md`（本頁 Funding C／Accounts C／Margin models C 三節重譯＋3 個 code block fee_model 逐字同步）。corpus gate 證據：`link_check` exit=0（1986 links）、`term_gate` exit=0（336 B-pairs, 0 bare），2026-10-18。

### 1. 自洽性 ✅

- 檔頭（`accounts-and-margin.md:3`）blob 宣稱 `284dcc86953bbfb541a88422481e2c5409126c25`——pin 與 working tree hash 機械驗證同值。
- 導讀（`:8`）三主題＋fee_model 示範宣稱與正文三節結構 1:1 對應；「完整的帳戶模型與保證金公式在 Accounting 頁；本頁只談配置面」與正文（`:12-13`）連結一致。
- 譯註第三條（`:134`）宣稱「三個範例皆傳入 `fee_model=MakerTakerFeeModel(...)`：低階 `0.001`、兩個高階 `0`」——與三個 code block 實際值（`:67-70` 0.001/0.001、`:91-94` 0/0、`:120-123` 0/0）逐處吻合，宣稱機械可驗。

### 2. 矛盾性 ✅

- Funding 三條 bullets（`:19-22`）與 EN（`accounts-and-margin.md:10-13`）逐條對應，否定詞遞進（帶 `next_funding_ns`→沒有→不帶邊界）方向無反轉；「**正的資金費率（funding rate）**會借記多頭、貸記空頭」（`:41-42`）加粗與借貸方向皆保留（w1-bt-tail 點名的最易錯項）。
- 「高階配置不會從 class-path 字串載入」（`:127-128`）與譯註第二條「自訂保證金模型目前只能走低階 `add_venue()`」（`:133`）互洽（前者 EN 事實、後者推論且與 fill-models 頁 `:144` 的同款限制記述一致——交叉引用實存）。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro → Funding（bullets→mermaid→結算段→PositionAdjusted 段）→ Accounts（低階 code→高階 code）→ Margin models（文字→code→末段）；模板節（導讀/譯註）位置同 backtesting 群 sibling。
- mermaid 圖 8 節點流向（`FundingRateUpdate`→`FundingSettlement`→`PositionAdjusted: Funding`/`AccountState`→`Portfolio`）與 EN `:15-25` 逐行一致（節點標籤保留英文原詞，正確——圖內代碼詞不譯）。

### 4. 自包含 ✅

- 引用全數實存：`concepts/accounting.md`（`:13`）、events/ 子目錄指述（`:132` 為概念指向非連結）、fill-models 頁譯註（`:133`——目標內容 `fill-models.md:144` 實存）、glossary 條目（`:134`——`glossary.md:384` fee model 條含費率歸屬語境，實存）；link_check corpus 全綠。

### 5. 精準度 ✅

- 三個 Python code block 與 EN 逐字一致：import 序（`decimal`→`backtest`→`config`→`execution`→`model`…）、`Money.from_str("10_000 USDT")` vs `starting_balances=["10_000 USDT"]`（低階 model 型別 vs 高階字串的對比保留）、`margin_model=StandardMarginModel()`、三組費率值。
- 「若要保留金融商品（instrument）固定的初始與維持保證金百分比、而不依帳戶槓桿折減，改傳入」（`:100-101`）＝EN "To reserve…without account leverage reductions, pass"（目的句式＋accounting.md「折減」語彙，w1-bt-tail 語彙對照要求落地）。
- 「預設使用 `LeveragedMarginModel`」（`:100`）＝EN "by default" 無誤植為 Standard。

### 6. Signal/Noise ✅

- 譯註三條皆高信號：事件鏈收攏（mermaid 摘要＋events/ 指向）、自訂模型的低階/高階能力邊界（與 fill-models 同款限制並列）、fee_model 三範例費率差異的示範性質（防讀者當建議值）。
- 無引塊冗餘：僅 1 處 EN 關鍵句引塊（`:38-39` 結算時序句）；mermaid/表格無重複 prose。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自包含 | 132 | 「個別事件型別的說明在 events/ 子目錄」為文字指述、未給連結（EN 無對應連結可同步）；讀者需自行導航。與 corpus「連 EN 原文」慣例不衝突，屬可改善動線。 |

### 改善建議
1. （🟢 可選）`:132` 補 events/ 目錄連結（如 `../../../../docs/concepts/events/`），提高導航效率。

### 結論
六維全部通過，無 🔴／🟡。C 類三節重譯要點（bullets 否定遞進、bold 方向強調、三組費率逐字、目的句式）全數落地；交叉引用（fill-models/glossary/accounting）機械驗證實存；blob 吻合。可過 gate。
