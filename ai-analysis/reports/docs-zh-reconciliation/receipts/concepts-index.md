# Receipt：concepts/index.md（W2b）

> 對齊：`a369dfd5b2` → `55c0e82053`（EN blob `86b709359a27ae8d1f903fa931992bf20e344db0`）
> 頁域：concepts 索引頁（頁清單/連結）；execution/ 拆頁與 behavioral_models/python 新頁加入後的清單同步。
> 日期：2026-10-17

## 逐節分類→處置表

diff `a369dfd5b2..55c0e82053 -- docs/concepts/index.md` 全 hunk 分類：

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | `## Continuous futures`→`## Continuous Futures` | A | ZH 括注原即 "Continuous Futures"，零變更 |
| 2 | `## Value types`→`## Value Types` | A | 同上，零變更 |
| 3 | `## Event sourcing`→`## Event Sourcing` | A | 同上，零變更 |
| 4 | `## Custom data`→`## Custom Data` | A | 同上，零變更 |
| 5 | `## Order book`→`## Order Book` | A | 同上，零變更 |
| 6 | `## Message bus`→`## Message Bus` | A | 同上，零變更 |
| 7 | Architecture（描述改寫＋加連結） | C | 整節重譯：「architecture 頁說明 NautilusTrader 的元件、runtime 邊界與資料流。」（詞組對齊 architecture.md:13 成稿；連結不跟進，見偏差 2） |
| 8 | Continuous Futures（描述改寫） | C | 整節重譯：主詞換位＋「The guide covers」→「指南涵蓋」 |
| 9 | Greeks（描述重構） | C | 整節重譯：破折號列舉改獨立句「本地計算支援…」；via→through 兩處統一「透過」 |
| 10 | Execution（描述改寫） | C | 整節重譯：新四項（元件與訊息流、venue 邊界政策、執行演算法（execution algorithm）、對帳（reconciliation））——對應 execution/ 拆頁 |
| 11 | Accounting（描述改寫，+wallet） | C | 整節重譯：型別清單補 Wallet；兩句結構（"；指南另涵蓋…"） |
| 12 | `## Behavioral Models`（新節） | B | 新譯：行為模型（Behavioral Models）＋描述句（詞組對齊 design_principles.md:131 成稿） |
| 13 | Visualization（via→through reflow） | A | 語義不變；ZH「透過」已對應，零變更 |
| 14 | Live Trading（標題 case＋描述改寫） | C | 節級就高：整節重譯描述（六差異面對齊 live.md 成稿）；標題括注原即 title case |
| 15 | Execution Reconciliation（整節移除） | 移除 | 刪節＋譯註記錄（見偏差 1） |
| 16 | `## Python`（新節） | B | 新譯：Python＋描述句（詞組對齊 rust.md/live.md 的 python.md linktext 成稿） |
| 17 | DST（標題縮寫＋描述重構） | C | 整節重譯描述；ZH 標題維持「確定性模擬測試（DST）」（見偏差 3） |
| 18 | 結尾 note（discrepancies→disagree） | A | 語義等值；ZH「有出入…以 API 參考為準」零變更 |
| — | 檔頭/導讀/譯註 | meta | 檔頭寫入對齊 hash＋blob；導讀連結語句更新；譯註 5 條同步（清單頁已譯狀態、execution 併條目、roll 入 C 表、DST 標題） |

分類統計：A 8｜B 2｜C 7｜移除 1｜meta 1。EN H2×34 ↔ ZH H2×37（−3＝導讀/正文/譯註），逐一對位零缺漏。

## C 類重譯要點（每節最易錯三件事）

1. **Architecture**：舊譯「原則、結構與設計」全刪勿殘留；「components, runtime boundaries, and data flows」逐詞對齊 architecture.md:13 成稿「元件、runtime 邊界與資料流」；EN 連結句主詞在無連結譯文改「architecture 頁」。
2. **Continuous Futures**：主詞換位（被拼接→合約透過 roll table 拼接成）勿留舊語序；"form" 沿 continuous_futures 導讀「拼接」成稿勿改「形成」；「The guide covers」＝「指南涵蓋」與舊「涵蓋」區分。
3. **Greeks**：句尾「——含」列舉改獨立句「本地計算支援…」；"via"→"through" 兩處皆「透過」勿混「用」；"Local computation supports" 主詞是本地路徑勿擴成整頁。
4. **Execution**：舊三項（命令結果/涉及元件/訊息流動）整組替換勿留「命令結果」；"venue-boundary policies"＝「venue 邊界政策」（execution/index.md:21 成稿）；reconciliation 併入本條目須與移除的獨立條目同步，否則清單兩端不一致。
5. **Accounting**：帳戶型別漏加 Wallet（第四類，accounting.md 成稿四類型）即錯；EN 兩句結構以「；指南另涵蓋」重現；account-wide 保證金語境＝「帳戶整體」（C 表），勿用 cancel_all 語境「帳戶級」。
6. **Live Trading**：舊「不經改碼部署＋兩模式差異」整句棄用；六差異面逐詞對齊 live.md 成稿（venue／傳輸／時序／持久化／外部活動／對帳（reconciliation））；形容詞 live 保留英文（A 表），勿寫「即時市場」。
7. **DST**：EN 標題縮 "DST"、全稱移描述句首——ZH 標題維持全稱（dst.md 檔題一致性優先），描述句首不重複全稱；四項清單改「合約＋接縫；另涵蓋 hook＋邊界」兩段；"seed-replayable"＝「種子可重放」沿用。

## 新術語待辦

- **行為模型（Behavioral models）**：glossary 未收；corpus 已有三處一致用法（本頁、architecture.md:732、design_principles.md:131），建議收詞（主 session 裁量，本工單未動 glossary）。
- Wallet 僅以帳戶型別名（機械詞）出現，無中譯需求、無待辦。

## 待分流清單

無。Execution Reconciliation 條目刪除、無「### 待分流」殘段——理由見偏差 1。

## 未涵蓋變更＝零聲明

`git diff a369dfd5b2..55c0e82053 -- docs/concepts/index.md` 全部 hunk 均已於上表處置；無未分類/未處置變更。

## 驗證輸出節錄

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1838 link(s) all resolve          # exit 0

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 1 bare B-term occurrence(s):                 # exit 1
  concepts/events/order_fill_voided.md: 「作廢」（void）…（該檔:110 譯註）
```

- link_check corpus 全綠（1838 連結、exit 0）。
- term_gate exit 1：唯一 finding 位於 `concepts/events/order_fill_voided.md:110`（並行工作者的未提交變更）——**非本頁**；本頁（concepts/index.md）findings＝0，硬要求達標。
- 依模板約定未跑 `--drift --en-ref`（dirty tree fail-closed，設計行為）。

## 並行變更聲明

工作期間 working tree 另有並行修改（皆非本工單所動）：`ai-analysis/docs-zh/concepts/backtesting/data-and-venues.md`、`ai-analysis/docs-zh/concepts/events/order_fill_voided.md`、`ai-analysis/docs-zh/concepts/synthetics.md`、`ai-analysis/docs-zh/developer_guide/benchmarking.md`、`ai-analysis/docs-zh/developer_guide/python.md`；untracked：`receipts/data-and-venues.md`。term_gate 的 1 個 finding 即落在並行修改中的 order_fill_voided.md，歸因＝非本頁。

## 偏差記錄

1. **未設「### 待分流」**（模板「EN 內容移往他頁者」條款）：Execution Reconciliation 條目的去向頁 `docs-zh/concepts/execution/reconciliation.md` 已譯畢並對齊 `55c0e82053`（W2a 完成），條款前提「去向頁譯完後搬移」已滿足、無可搬內容，逕刪並記譯註。
2. **EN 兩節新連結未跟進**：EN 於 Architecture/Behavioral Models 加 sibling 連結；譯文依本頁既有無連結慣例（模板「文體對照同頁現有譯文」）不加，且 behavioral_models、python 兩頁 ZH 譯文尚不存在，sibling 連結會令 link_check 破功。
3. **DST 描述句首不重複全稱**：EN 以 "Deterministic simulation testing (DST):" 開頭，ZH 標題已帶全稱（與 dst.md 檔題一致），重複即冗餘。

## 模板反饋

- 清單/索引型頁面「節」僅單行描述，C 類「整節重譯」負擔極小，模板可照用。
- 建議「EN 內容移往他頁者」條款補例外子句：「去向頁已譯畢並對齊者，得逕刪並記譯註」，避免無意義待分流殘段（本頁即案例）。
