# Receipt：concepts/execution/algorithms.md（W2a 搬移頁）

> 工單：docs-zh 對帳 W2a——execution family 單頁 · 2026-10-17
> 對照組：舊 `docs/concepts/execution.md`@`77ca77bd8d`（執行演算法節族）→ 新 `docs/concepts/execution/algorithms.md`@`55c0e82053`
> diff 形態：`git diff 77ca77bd8d:docs/concepts/execution.md 55c0e82053:docs/concepts/execution/algorithms.md`（654 行 diff；拆走節的整段刪除依 w0-mapping 列 11／28-32 消歧，非本頁遺漏）
> 譯文：`ai-analysis/docs-zh/concepts/execution/algorithms.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 57ce2908503f28292892b064f3d0f43389d3be25`

## 1. 逐節分類與處置（以新 EN algorithms.md 節骨架為序）

分類依 EP 已決策 3：A＝機械變換；B＝機械定位＋人工翻譯；C＝人工重判重譯（定義／條件／預設值／否定詞／數量語義）。

| # | 新 EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | 頁首導言 | A＋B | 前兩句沿用（EN 零變更）；新句 "Use this page to configure TWAP..." 新譯；元件路由連結行 W0 已有、沿用 |
| 2 | TWAP | A | EN 文字零變更（僅 re-wrap＋deny 句拆為獨立段落）；譯文對應拆段，文字不動 |
| 3 | Custom execution algorithms（rc7 前 Writing execution algorithms） | **C** | 節內混合 A（前半文字不變、validate 段移出 `:::warning`、primary／spawned 加 bold）＋C（新增衍生結果數量語義 4 段，且舊「venue 接受即承諾」句語義被改寫），就高不就低整節按 C：對照新 EN 全節重譯、未變處復用舊譯；節標題同步新 EN 名；`TODO(W2a)`#1 翻譯後移除 |
| 4 | Spawned orders | A | EN 僅 Every→Each（語義不變）；譯文「每筆」已涵蓋，不動 |
| 5 | Execution algorithm order queries（rc7 前 Managing execution algorithm orders） | A | 內文 EN 零變更；節標題同步新 EN 名；順手修 W0 遷移產生的重複括注（「（instrument）（instrument）」與「主委託（primary order）（primary order）」各 1 處） |
| 6 | Related guides | B | 補「執行政策（execution policy）」條（EN 頁直連，同 index 頁先例）、Orders 描述更新為「型別、指示與狀態轉換」、排序照新 EN（Execution／Execution policies／Orders）；`TODO(W2a)`#2 移除 |
| 7 | （zh 專屬）導讀／譯註 | — | 導讀補數量語義描述（還原／再扣除／換算捨入／作廢（void）回補）；譯註改 4 條（標題改名對照、refused 詞義、W2a 對齊紀錄、既有 import 檢查）；檔頭 hash＋blob 寫入、w0-mapping 連結移除（對齊後比照 index 頁慣例） |

統計：A 3 節（#2、4、5）；B 元件 2 節（#1、6）；C 1 節（#3）。`TODO(W2a)` 2 處全數移除（均屬本頁：#1 新增節翻譯、#2 相關指南補 policies 條——無「屬他頁」案例）。

## 2. C 類重譯要點（#3 自訂執行演算法——最易錯三件事）

1. **承諾條件改寫**：舊 EN「衍生委託被 venue 接受後，扣減即承諾」→ 新 EN「主委託（primary order）移交提交後，數量即承諾」——主詞與條件雙換（衍生委託的 venue 接受→主委託的提交移交），舊句若殘留即語義錯誤；本頁舊譯句已由新譯整段取代（同頁就地改寫，非移往他頁，不入待分流）。
2. **還原觸發集合擴充**：denied／rejected 之外新增 canceled／expired／refused（refused＝`submit_order` 拒收帶 `emulation_trigger` 的衍生委託，見 `crates/trading/src/algorithm/mod.rs` doc comments），且全部限定「主委託仍留在本地」期間；漏任一動詞或漏本地限定即漂移。
3. **換算與沖抵方向**：報價數量（quote quantity）衍生委託以主委託數量單位按比例還原；剩餘未成交數量由累計成交（fill）計算並無條件捨去至數量精度、總扣除量與成交事件筆數無關；遲到成交（fill）再扣除、已重用部分自該衍生委託自身還原淨額沖抵、作廢（void）回補先沖抵無法扣除的遲到數量——還原↔再扣除↔沖抵三方向不可顛倒。

## 3. 新術語待辦（glossary 未收，禁自改——列此待主 session 處置）

| 術語 | 本頁譯名 | 備註 |
|---|---|---|
| refused | 拒送（refused） | `submit_order` 對帶 `emulation_trigger` 衍生委託的提交前拒收；reconciliation.md EN 亦有 "refused fill"（L123），建議入表時一併考量 |
| quote quantity | 報價數量（quote quantity） | spec_exec_testing.md 用「報價貨幣數量」（quote currency quantity 語境）；建議統一 |
| base quantity | 基準數量（base quantity） | index.md（風控節）已同譯名，未入 glossary |
| late fill | 遲到的成交（fill） | corpus 先例「遲到的確認（acknowledgement）」（adapters.md）；orders/advanced.md EN 亦有相關語境待後續波次統一 |
| unfilled quantity | 未成交數量 | term_gate STRIP_WORDS 已含「未成交」（機械豁免），仍首現括注（unfilled quantity） |
| release（釋出） | 釋出（release） | trailing_stop_limit.md 譯註已建議入表；本頁 1 處沿用同式括注 |

## 4. 待分流清單

**無**。跨路徑 diff 的整段刪除（Own order books／Overfills／Fill corrections／Reconciliation reports 節族）依 w0-mapping 列 12-27 屬 index／reconciliation 頁既有內容，非本頁持有；本頁無 EN 內容移往他頁，零搬出。

## 5. 未涵蓋變更

**零**。654 行 diff 中屬本頁 scope 的每個 hunk 均已逐節處置（翻譯／重譯／沿用不變義／標題同步）；scope 外刪除段經 mapping 表消歧歸屬他頁。無略過、無「只改 hash」段。

## 6. 驗證節錄（2026-10-17，working tree＝僅本頁＋本 receipt 變更）

- `rg -c 'TODO\(W2a\)' ai-analysis/docs-zh/concepts/execution/algorithms.md` → 無匹配（exit 1）＝2 處全數處置。
- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1672 link(s) all resolve`，exit=0（corpus 全綠；時點＝本頁完成、並行 policies.md 尚未出現，見 §7）。
  計數對帳：本工單 +2 連結（policies 相關指南、order_fill_voided 正文）−1（檔頭 w0-mapping 連結移除）＝淨 +1；pilot 收線時點 1671 → 1672。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → `[OK] term_gate: 256 strict B-pairs, 0 bare occurrences`，exit=0。初跑曾 3 findings（皆本工單新增文字：emulated 衍生委託未括注 ×2、釋出未括注 ×1），修正後歸零；無他頁預存 findings（pilot receipt 所記 3＋4 筆導讀 findings 已由先前 term_gate 修復單清零，本工單 baseline 即 exit 0）。
- 收線覆核（並行 policies.md 出現後再跑一次）：link_check `[OK] 1695 link(s) all resolve` exit=0、term_gate `[OK] 0 bare occurrences` exit=0——+23 連結全數來自並行新檔 policies.md（歸因見 §7），本頁相關計數不變。
- 硬 gate `--drift --en-ref 55c0e82053` 依模板禁跑（working tree dirty fail-closed 設計行為）；提交後由主 session 統一驗。預期本頁自 drifted 轉入 clean（檔頭 baseline 55c0e82053 對 HEAD `docs/concepts/execution/algorithms.md` 零差）。

## 7. 並行變更聲明

工作窗前期 `git status --porcelain` 僅 `ai-analysis/docs-zh/concepts/execution/algorithms.md` 一筆（本工單變更；W0 與 pilot 成果已於本工單前提交）。工作窗尾段出現並行工單產物 `?? ai-analysis/docs-zh/concepts/execution/policies.md`（全新譯頁，檔頭已對齊 55c0e82053、0 個 TODO(W2a)、引用本頁 1 次）——非本工單所動，未觸碰。gate 計數差異歸因：§6 首次 run（1672）時點該檔尚未存在；收線覆核（1695）的 +23 全數來自該檔新增連結，兩次 gate 均 exit 0，本頁 findings 恆為 0。

## 8. 模板反饋

1. **節標題改名的 W0 註記 vs W2a 骨架權威**：w0-mapping 對 EN 改名節標註「ZH 標題沿用舊譯」（W0 原則：結構遷移不重翻），但 W2a 模板「新 EN 骨架為準」與 spawn prompt 同語義——本頁據後者將 2 個改名節標題同步新 EN 名並在譯註留下新舊對照。若後續波次（reconciliation 頁有多處同名況）有不同裁定，本頁譯註對照可無痛回改；建議 EP 或模板明示「改名節標題於重對齊波次同步新 EN 名」。
2. **同頁就地改寫 vs 待分流**：模板僅定義「EN 內容移往他頁」的待分流機制；本頁遇到的形態是「舊句被同頁新內容取代且語義反轉」（承諾條件），採直接取代＋receipt 記錄。此形態與「移往他頁」的判準差異建議進模板 A/C 定義（現行 C 類定義已隱含，明示更穩）。
