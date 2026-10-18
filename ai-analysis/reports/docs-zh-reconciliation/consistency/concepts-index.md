# 文檔品質檢查報告 — concepts/index.md

**檔案**: `ai-analysis/docs-zh/concepts/index.md`（164 行，working tree 未 commit 版本，W2b 批次）
**基準**: EN `docs/concepts/index.md`（171 行，blob `86b709359a27ae8d1f903fa931992bf20e344db0`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2b 對帳後複驗
**整體評分**: **98/100**（🔴 0／🟡 0／🟢 3）

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `86b70935…`，EN 檔乾淨 → **對齊新鮮** |
| H2 對位（工單重點） | 腳本抽取 `^#{1,6} `（略過 導讀/正文/譯註 包裹層） | **EN H2×34 ↔ ZH H2×37**（37＝34 內容節＋導讀/正文/譯註三包裹層），34 個內容標題**逐一 1:1 同序同級零缺漏**（機械比對全清單） |
| Execution Reconciliation 併入（工單重點） | `rg` 於 ZH／EN | EN 已無獨立 "Execution Reconciliation" 節（僅 Execution 條目末項 "and reconciliation"）；ZH 正文同無獨立節，Execution 條目（L78）列「……執行演算法（execution algorithm）與對帳（reconciliation）」——**清單兩端同步**；ZH 殘留掃描僅譯註 L160 記述句（合規） |
| 新節在位 | 標題清單 | EN 新增 `## Behavioral Models`／`## Python` → ZH `## 行為模型（Behavioral Models）`（L116）／`## Python`（L144），插位＝EN 原序（Backtesting 之後、Visualization 之前） |
| directive | `:::` 行 | 1 組 `:::note` 同位（頁尾），內容＝EN "If these guides and the API reference disagree, the API reference is correct." |
| 數字／token | 腳本反查 | 0 missing（無 code block 頁） |
| 條目描述逐則對照 | 全 34 條目人工逐句對 EN | 全部語義等值（見檢查結果第 5 節要點）；Continuous Futures「四種調整模式、請求與訂閱流程、bar 內轉倉邊界政策」＝EN three covers 項；Events 三 covers 項（處理器派發／因果鏈／追蹤）；Greeks「衝擊情境、beta 加權、投資組合聚合」＝EN 三項 |
| receipt 宣稱復驗 | `ls`／`head` | 去向頁 `docs-zh/concepts/execution/reconciliation.md` 存在且檔頭對齊 `55c0e82053` ✓（偏差 1「逕刪不設待分流」前提成立）；`behavioral_models.md`／`python.md` ZH **不存在** ✓（偏差 2 sibling 連結不跟進的 link_check 理由成立）；`actors.md` H1＝`# Actor（Actors）`、`execution/index.md` H1＝`# 執行（Execution）`——節標題譯名與已譯頁檔題一致（譯註 L159 宣稱屬實） |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（324 strict B-pairs, 0 bare occurrences） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（1838 links all resolve） |
| glossary 收詞 | `rg` | roll／轉倉＝C 表 L409 ✓（譯註 L161 宣稱屬實）；**行為模型（Behavioral models）未收**＝receipt 待辦屬實 |

## 檢查結果

### 1. 自洽性 ✅

索引頁一詞一義：34 條目各一段、無重複條目；Execution 條目併入 reconciliation 後，全頁「對帳（reconciliation）」僅出現於 Execution 與 Live Trading 兩條目（＝EN 分佈）；Order Book 節標題依 A 類保留英文、譯註 L163 宣稱「訂簿不出現於譯文」經掃描屬實（本頁 0 命中）；節標題譯名與已譯各頁檔題一一對上（Actor（Actors）＝actors.md、執行（Execution）＝execution/index.md、合成商品（Synthetics）＝synthetics.md 等，抽查三頁全中）。

### 2. 矛盾性 ✅

（工單重點）Execution Reconciliation 併入後清單完整且兩端一致：條目清單（34）與描述內容（Execution 條目含 reconciliation）同步，無「清單刪了、描述還留獨立條目」的斷腿；DST 條目標題帶全稱＋描述句首不重複（譯註 L162 記錄），與 dst.md 檔題一致不矛盾；頁尾 note（API 參考為準）與導讀 L8 預告一致；Accounting 條目四型別（Cash、Margin、Betting、Wallet）與 accounting.md 頁內四型別清單（Cash／Margin／Betting／Wallet）完全一致。

### 3. 順序（對照 EN）✅

34 個內容 H2 與 EN 完全同序同級（機械比對）：Overview→Architecture→…→Backtesting→**Behavioral Models**→Visualization→Configuration→Live Trading→Adapters→Networking→Rust→**Python**→DST。兩新節與一移除節（Execution Reconciliation）插位/消失位置正確；包裹層（導讀/正文/譯註）非偏差。

### 4. 自包含 ✅

檔頭 blob 三相一致（fresh）；正文依本頁慣例零連結（EN 僅 Architecture／Behavioral Models 兩節帶 sibling 連結，譯註 L158 記錄不跟進的三點理由：本頁既有無連結慣例＋兩目標頁 ZH 不存在＋中文導航走 README——經 `ls` 復驉屬實）；導讀指名的 ai-analysis README 進度表存在；link_check 全綠。

### 5. 內容精準度 ✅

- 逐條目對照 EN：名詞清單零漏項——Events（order／position／account／time 四類＋三 covers）、Event Sourcing（五項：擷取邊界／關聯標頭／重放模式／恢復錨點／驗證器）、Accounting（＋Wallet 第四型別＋三「另涵蓋」項）、Live Trading（六差異面：venue／傳輸／時序／持久化／外部活動／對帳）、Configuration（`T` vs `Option<T>` 慣例）、Python（所有權／非同步執行／公開 API 邊界）、DST（合約＋接縫＋hook＋邊界）。
- 修飾詞在位：Execution「（每個實例）」＝"(per instance)"；Continuous Futures「明確的轉倉表（roll table）」＝"explicit roll table"、「bar 內轉倉邊界政策」＝"mid-bar roll boundary policy"；Synthetics「成分金融商品（instrument）」＝"component instrument prices"（與 synthetics.md 詞形一致）。
- （工單重點）H2 34↔37 對位經機械比對成立。

### 6. Signal/Noise Ratio ✅

索引頁本體即高信號低噪訊形態（一節一行）；導讀一段講清三件事（頁面性質＝側邊欄鏡像、連結慣例差異、頁尾 note 定位）；譯註 7 條全為決策記錄（連結不跟進理由、檔題一致性承諾、併入條目處置、roll 詞對、DST 標題、Order Book A 類、無 code block 聲明），無流水。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | — | — | 無 |
| 🟢 | 記述偏差（已記錄） | L150 vs EN L163-167 | DST 描述句省略 EN 句首全稱 "Deterministic simulation testing (DST):"（標題已帶全稱故不重複）——receipt 偏差 3 記錄在案，與 dst.md 檔題一致，非缺陷 |
| 🟢 | 大小寫形式 | L98 vs EN L102 | 帳戶型別 ZH 作「Cash、Margin、Betting、Wallet」（大寫），EN index 原文小寫 "cash, margin, betting, and wallet"——ZH 對齊去向頁 accounting.md 的四型別大寫慣例，跨頁一致性優先於逐字鏡像，可保留 |
| 🟢 | 大小寫形式 | L62 vs EN L57 | 「greeks 串流」小寫 vs EN index "Greeks streaming" 大寫——corpus A 類 greeks 慣例（greeks.md 全頁小寫 prose），條目標題 L64 仍 `## Greeks` 鏡像 EN，非缺陷 |

## 改善建議

1. 無必改項（🔴/🟡 皆零）。
2. （看板）「行為模型（Behavioral models）」照 receipt 待辦排 glossary 裁決（corpus 已有三處一致用法）；本頁無動作。
3. behavioral_models、python 兩頁譯出後，記得回頭履行譯註 L159 的「後續翻譯時應沿用本頁譯名」承諾（檔題一致性），避免新頁另起譯名。

## 複核聲明

本次為 **READ-ONLY** 檢查：僅寫入本報告；未修改任何頁面、glossary、receipt；未 commit。暫存輸出（`.agent-tmp/w2b-consistency/`）已清理。EN blob 驗證為當前值（三相一致），上游 `docs/concepts/index.md` 後續變動則新鮮度結論失效。機械驗證覆蓋：blob 三方一致、H2 34↔37 全清單對位、Execution Reconciliation 併入兩端同步掃描、新節插位、directive 對位、34 條目逐句對照（含名詞清單計數與修飾詞）、receipt 三項宣稱獨立復驗（去向頁存在且已對齊／兩新頁 ZH 不存在／檔題一致）、term_gate／link_check 兩 gate、glossary 收詞查證。索引頁無 code block／公式，精準度以條目文字對照為界。
