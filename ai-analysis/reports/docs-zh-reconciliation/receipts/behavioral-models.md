# behavioral_models 新頁翻譯 receipt

- 頁：`ai-analysis/docs-zh/concepts/behavioral_models.md`（EN：`docs/concepts/behavioral_models.md`）
- 工單：docs-zh 新頁翻譯（per-page-workorder 步驟 2-5 套用於新頁）· 執行日期：2026-10-18
- EN ref：`55c0e82053` · EN blob：`fd7066bd275d3d0802d2e01e04e5b34a31aae513`
- 性質：範圍內新增頁（EP「7 範圍內新增 EN 頁」之一），無既有譯文——整頁屬模板 B 類（新增段落→翻譯），無 A/C hunk 分類。

## 節覆蓋統計（7/7 EN 節全譯）

| EN 節 | 形態 | 處置 |
|---|---|---|
| H1 引言（3 段） | prose | 全譯（含 `#native-extension-boundary` 同頁錨點改指中文錨點，見譯註） |
| Model families（表＋5 段） | 表格＋prose | 全譯；家族表 4 列、內建範例 code 名逐一保留 |
| Simulation modules（1 段） | prose＋連結 | 全譯；FX rollover 譯「FX 展期（rollover）」（沿 simulation-modules 頁成稿，非「轉倉」——roll/rollover 兩詞分流） |
| Supplying implementations（段＋表＋段） | 表格＋prose | 全譯；兩條 Python 配置路徑欄位逐格對譯 |
| Model family structure（段＋4 bullets＋3 段） | prose＋bullets | 全譯；`<Family>Model`／`<Family>ModelAny`／`<Family>ModelHandle` 代號原樣 |
| Dispatch boundary（表＋2 段） | 表格＋prose | 全譯；派發形式三列（靜態／enum 匹配／trait 物件） |
| Native extension boundary（2 段） | prose＋連結 | 全譯 |

zh 專屬新增：導讀（1 段）、譯註（6 條）。行數：EN 112 → ZH 106（含導讀/譯註/檔頭）。

## 全譯易錯點（新頁版「C 類重譯要點」）

1. **家族表 Fee 列**：EN「Commission calculated from an order, fill, instrument, and optional pricing context」——四個輸入一個不能少（委託（order）／成交（fill）／金融商品（instrument）／定價情境），commission 譯手續費（C 詞）不括注，fee model 譯手續費模型（fee model）（B 詞逐次括注）。
2. **派發邊界節**：三種形式（具體型別／`<Family>ModelAny`／`<Family>ModelHandle`）與三種派發（靜態／enum 匹配／trait 物件）不可錯位；「vtable 先跨過、再做 enum 匹配」的因果順序（converted from the enum into a handle）不可倒置。
3. **原生擴充邊界節**：三個否定/排除語義逐字保真——「模型註冊與載入宿主（host）**不屬於本 repo**」「開源發布**不提供** runtime 原生模型插件」「原生模型是**在編譯期**組合」；與引言的「runtime 載入原生函式庫是另一項獨立的能力」呼應。

## 新術語待辦（glossary 未收，禁自改——待裁決）

| 詞 | 本頁處置 | 建議 |
|---|---|---|
| pluggable | 可插拔（pluggable）首現括注 | C 類自然化（與 simulation-modules 頁導讀「可插拔」一致） |
| simulation module | 模擬模組 | C 類；simulation-modules 頁已同譯名成稿，建議收錄定案 |
| pricing context | 定價情境 | C 類自然化 |
| market-hours（行為形容詞） | 市場時段 | C 類自然化（`MarketHoursFillModel` code 名保留） |
| fast path | 快速路徑 | C 類自然化 |
| CFD swap | 保留英文 | swap 未入表；CFD swap module 為模組家族名，建議保留 |
| FX rollover | FX 展期（rollover） | 沿 simulation-modules 頁；與 roll（轉倉，continuous futures 語境）分流 |

## 術語一致性對帳

- 頁題「行為模型（Behavioral Models）」＝concepts/index.md 先行定案譯名（index 譯註明言後續翻譯沿用）；prose 逐次括注行為模型（Behavioral models）。
- 成交（fill）模型（fill model）用 fill 內嵌複合形（glossary fill model 條目「後續頁沿用內嵌形」）；fill-eligible 家族譯「成交（fill）資格」沿 fill-models 頁。
- 「錄製的 book」「可選的合成流動性」「依帳戶槓桿折減」沿 fill-models／accounts-and-margin 成稿用語。
- 「型別 stub 註解」「產生的 Python 產物」連結文字＝rust.md zh 對應節標題（錨點指 EN 原文，已驗存在）。
- 確認（acknowledgement）括注跟隨原文英式拼法（glossary 拼法註記）。
- 產物（artifact）為 SKIP_ZH 碰撞詞，沿 plugins.md 先例不逐次括注（人工把關）。

## 待分流清單

無（新頁，無既有譯文內容移出）。

## 未涵蓋變更＝零聲明

`git diff --stat 55c0e82053..HEAD -- docs/concepts/behavioral_models.md` 輸出為空（EN@ref 與 HEAD 完全一致），無未翻譯的 EN 變更。

## 驗證輸出節錄（收尾最終跑）

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1966 link(s) all resolve        # exit 0（corpus 全綠）

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 7 bare B-term occurrence(s):              # exit 1
  concepts/data/catalog.md: 「資料目錄」（data catalog）…×1
  developer_guide/callback_dispatch.md: …×6（所有權/對帳/惰性/回呼×2/信封）
```

- 本頁 0 findings（硬要求達成）：本頁定稿後四次 corpus 掃描，findings 恆不含 `concepts/behavioral_models.md`。
- corpus exit 1 歸因：全部位於並行翻譯中的 `data/catalog.md` 與 `callback_dispatch.md`（非本頁、非預存），見下節。
- `--drift --en-ref` 依工單禁跑（dirty tree fail-closed），commit 後由主 session 統一驗。

## 並行變更聲明

- 工作期間並行 worker 同步翻譯其餘新頁：`concepts/python.md`、`concepts/backtesting/simulation-modules.md`、`developer_guide/python_adapters.md`、`developer_guide/runtime_conformance.md`、`developer_guide/callback_dispatch.md`、`concepts/data/catalog.md`（進行中），並修改 `concepts/data/index.md`（M）。本 receipt 的 gate 計數隨其進度變動：link_check 1917→1924→1966 link、term_gate findings 4（python_adapters.md）→1（data/catalog.md）→7（data/catalog＋callback_dispatch）——均非本頁，已逐次歸因。
- `ai-analysis/README.md` 為共享檔：本人僅改 behavioral_models 列（⬜→譯文＋✅），兩次 Edit 因並行寫入檔案狀態過期重試後成功；同段其他列（python、simulation-modules、runtime_conformance）為並行 worker 所改。
- 術語對齊動作：本頁初稿「FX 轉倉」已改「FX 展期（rollover）」以隨 simulation-modules 頁成稿（跨頁一致性）。

## 模板反饋（新頁工單）

- 模板步驟 1（hunk A/B/C 分類）對新頁不適用——新頁整頁即 B 類；本 receipt 以「節覆蓋統計＋全譯易錯點」替代，建議新頁工單派工時明示。
- 同頁錨點兩種先例並存（zh 標題錨點＝live/greeks；EN 路徑＋錨點＝logging/networking/event_sourcing）。本頁選 zh 錨點（頁內導航可用）＋譯註記錄原錨點；建議 Final 波收斂為單一慣例。
