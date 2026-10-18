# Receipt：concepts/adapters.md（rc7 單頁對齊）

> 工單：docs-zh 對帳——單頁 adapters（concepts）· 2026-10-18
> 基準：檔頭舊「最後對齊 `6eb86259e5`」→ 新 `55c0e82053`；EN diff `6eb86259e5..55c0e82053 -- docs/concepts/adapters.md` = 116 行（94 insertions(+)/22 deletions(-)，與派工 drift 116 行相符）
> 譯文：`ai-analysis/docs-zh/concepts/adapters.md` · 檔頭 `最後對齊 55c0e82053 · EN blob: 96678f80704cabf61bbe977539482a874a91ee92`（＝`git rev-parse 55c0e82053:docs/concepts/adapters.md`）
> 譯文變更量：60 insertions(+)/10 deletions(-)

## 1. 逐節分類→處置表

| EN 節（@55c0e82053） | 分類 | 處置 |
|---|---|---|
| 導言（# Adapters 首段） | A | 句拆分（`;`→`.`）；ZH 同步「；」→「。」；語義不變 |
| 組件 mermaid | —（無 diff） | 譯文照舊 |
| 組件表格（`WebSocketClient` 列） | A | 僅 Unicode 連字符正規化（Real‑time→Real-time）；譯文無變更 |
| ## Configuration and routing | A | 僅連字符正規化（venue‑specific→venue-specific）；譯文無變更 |
| :::note（v1 對等 API 預告） | 真刪除（B 取代） | EN 移除 note、原地展開為新 ## Custom adapters 節；ZH 譯文隨 EN 移除（頁內取代、非跨頁搬移→不入待分流） |
| ## Custom adapters（本體） | **B** | 新增整節全譯：獨立 Python 套件不重建即用、與內建 adapter 同職責共構 `LiveNode`、Python 實作或委派自有 Rust/PyO3 擴充模組、[Python client 介面] 連結、獨立擴充套件經 PyO3＋GIL 交換已安裝 wheel 物件（免共享 Rust ABI／第二份 model 型別）、以相異 client 名稱註冊 factory 與配置、可 import 配置自套件路徑載入 factory、[確定性 Python 範本] 連結 |
| ### Cache and state ownership | **B** | 新增全譯：唯讀快取視圖（可檢視不可更動）、回傳物件=快照、同步核心邊界外提交型別化資料、新增金句 blockquote（"Thus, an adapter's output call…"）、快取更動與狀態轉換歸核心所有權（ownership）、存取綁定節點執行緒與生命週期、單靠 GIL 不允許跨執行緒/釋放後存取 |
| ### Running and stopping | **B** | 新增全譯：`node.run()`／`node.run_async()` 兩啟動模式、連線前綁定迴圈＋一般啟動對帳關閉程序、建構子不啟動網路/背景任務、受理順序（admission order）、慢命令延後＋滿載佇列拒絕不靜默丟棄、關託管事件迴圈前先等關閉、請求取消≠工作結束、Client 實例單次節點運行專用、Redis/PostgreSQL 快取後備不支援、v1 Cython 需遷移、`#migration-from-v1`／`#independent-rustpyo3-packages` 兩錨點連結 |
| ## Instrument providers（導言）＋### Live trading | A | 連字符正規化＋`reconciliation.md`→`execution/reconciliation.md` 連結（ZH 原譯已用 execution/ 形，無變更） |
| ### Research and backtesting | **C** | "public Python v2 API"→"public Python API"（API 版本限定移除、涉 API 表述→從寧認定 C）；整節對照新 EN 重譯（結果＝導言句去「v2」；code 逐字不變） |
| ## Data clients（含 Requesting／Subscribing 兩小節） | A | via→through（語義不變）＋連字符正規化×2；譯文無變更 |
| ## Execution clients（合約段） | **C** | 句拆分（"…without applying…"→"…state. It does not apply…"）觸否定詞結構＋連結 path——從寧認定 C，整節對照新 EN 重譯；金句 blockquote EN 換新句式、譯文同步「；它不會套用…」（成對更新） |
| ### Reduce-only execution contract | **B** | 新增小節全譯：**絕不可靜默丟棄** `reduce_only=true` 金句、送出有據 venue 指令或傳輸前拒絕、venue 三駁回原因 bullets、close-all 條件單例（Nautilus 留 `reduce_only=true`、送 `closePosition=true` 不帶 `reduceOnly`）、binance.md#close-position 連結、回測/sandbox 撮合引擎隨 `use_reduce_only` 啟停、送出否則駁回（send-or-reject）合約收尾 |
| ## Related guides | A | `execution.md`→`execution/`（ZH 原譯已用 index.md 形，無變更） |
|（zh 專屬）導讀／譯註 | — | 導讀補自訂 adapter 覆蓋面與 python_adapters.md 指引；譯註 4→7 條（note 移除說明／send-or-reject 詞形出處／admission order 等新詞出處） |

統計（節區級）：**B 4 節**（Custom adapters 本體／Cache and state ownership／Running and stopping／Reduce-only execution contract）、**C 2 節**（Research and backtesting／Execution clients）、A 6 處、真刪除 1（:::note）、無 diff 照舊 1（mermaid）、zh 專屬 2（導讀／譯註）。

## 2. C 類重譯要點（每節最易錯三件事）

1. **Research and backtesting**：① EN 刪除 "v2" 限定——舊譯「公開的 Python v2 API」不得殘留（殘留即虛假版本宣稱）；② 刪 "v2" 的語境＝自訂 adapter 介面已於 v2 落地（同 diff 另移除 v1 對等 note），非「API 改名或換軌」；③ code block 逐字不變（`load_ids=["BTCUSDT-PERP.BINANCE"]` 等），已機械比對 6/6 IDENTICAL。
2. **Execution clients**：① 合約段 EN 由「without applying…」單句改為「. It does not apply…」兩句——金句 blockquote 的 EN 原文與 ZH 譯文須成對換新（只改一處即不同步）；② 新 Reduce-only 小節插在合約段之後、非同步段之前（EN 新語序），誤放節尾會改變「送出否則駁回合約」與非同步語義的從屬層級；③ 「不會套用**現有證據無法支持的**歷史部位（position）或投資組合（portfolio）經濟數字」否定範圍限定於 "that the available evidence cannot support"，勿擴大為「不套用任何歷史經濟數字」。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

| 術語 | 譯名 | 備註 |
|---|---|---|
| admission order | 受理順序（admission order） | 首現括注；"execute in admission order" 語境 |
| send-or-reject contract | 送出否則駁回（send-or-reject）合約 | execution/index.md:252 既有譯法沿用（該頁以連結文字先行）；建議 glossary 收錄統一 |
| close-all（conditional order） | 全部平倉（close-all） | 首現括注；Binance `closePosition` 語境 |
| Rust/PyO3 extension／independent extension | 擴充模組／獨立擴充套件 | 自然化；testing.md「extension module」保留英文先例並存，建議後續統一 |
| read-only cache view | 唯讀快取視圖 | developer_guide/adapters.md「唯讀的 `CacheView`」先例延伸 |
| launch mode／cache backing | 啟動模式／快取後備 | 自然化複合（live 頁「快取資料庫後備」家族） |

另註：reduce-only 沿 execution/index、accounting 既有用法保留英文（非本頁新詞）。「Python client 介面」為本頁 EN 連結文字 "Python client interface" 直譯；同一目標頁在 developer_guide/adapters.md 以頁題形「Python adapter 介面」出現（兩頁 EN 用詞本即不同，譯文各自跟隨）。

## 4. 待分流清單

無。被移除的 :::note（「Python v2 will eventually provide a custom-adapter API that matches Python v1」）為**頁內取代**——新 Custom adapters 節明言介面已存在且 v1 Cython adapter 需遷移而非原樣相容，非移往他頁；其餘 EN 變更無跨頁搬移。

## 5. 未涵蓋變更＝零聲明

EN diff `6eb86259e5..55c0e82053`（116 行＝94+/22-）的每個 hunk 均已對應上表處置；無略過、無部分套用的 hunk。

## 6. 驗證輸出節錄

- 程式碼塊逐字核對：`uv run --project python --no-sync python .agent-tmp/check_adapters_codeblocks.py` → exit 0；`zh blocks: 6, en blocks: 6 / RESULT: IDENTICAL`（mermaid＋python 全部 6 塊 vs EN@55c0e82053 逐字一致）。
- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0；`[OK] link_check: 1829 link(s) all resolve`（corpus 全綠；本頁新增 5 個連結＝python_adapters.md ×3、examples/live/_template/README.md、integrations/binance.md#close-position）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → 第一次 exit 1：1 finding 在本頁（新寫譯註「rc7 對帳新增」裸用 B 詞）→ 改「對齊」後重跑 exit 0；`[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`（本頁 0 findings 硬要求達標，corpus 亦全綠）。
- 錨點人工核對：`#migration-from-v1`／`#independent-rustpyo3-packages` 對應 docs/developer_guide/python_adapters.md 既有 H2；`#close-position` 對應 docs/integrations/binance.md「### Close position」（link_check 不驗錨點，此為人工腿）。
- 未跑 `--drift --en-ref`（dirty tree fail-closed 設計行為，依模板禁跑；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作期間 working tree 另有大量同波其他 worker 的變更（20+ 個 docs-zh 頁面、`glossary.md`、`term_gate.py`／`test_term_gate.py`、`reports/…/consistency/` 新檔等）——本單未觸碰。term_gate 的 B-pairs 基數 312 來自當時 working tree 的 glossary（並行批次已擴表）。本單僅變更 `ai-analysis/docs-zh/concepts/adapters.md`、新增本 receipt、與 `.agent-tmp/` 暫存輸出（check_adapters_codeblocks.py＋三個 gate 輸出檔）。

## 8. 模板反饋

- 「譯註避免裸 B 詞」陷阱實測命中：新寫譯註「rc7 對帳新增」隨即被 term_gate 抓（B 詞「對帳（reconciliation）」）——建議模板在「譯註避免裸用 B 詞中文形」加半句因果（「『對帳』是 B 詞，故用『對齊』」），writer 端可少一次 gate 往返。
- 跨頁詞形先例檢索值得列為標準步驟：本頁 "send-or-reject contract" 若未先 rg execution/index.md，極易自創「送出或拒絕」類分歧詞形——模板可提示「新合約類複合詞先 rg 全 corpus 再定形」。
