# Receipt: W1 dg 雜項＋how_to 對帳（7 頁一批，接手補完）

- 波次：W1 dg-misc＋how_to（spawn 工單 2026-10-18）；模板＝per-page-workorder.md 多頁版。
- **接手聲明**：前任 worker 因額度中斷；本批 7 頁在接手時 working tree 已有部分編輯
  （內文 hunk 大多已落地、檔頭已寫 `55c0e82053`＋EN blob）。本次逐頁盤點後：5 頁零內文
  動作（缺口僅譯註層）、2 頁補完譯註詞況＋1 處空格（見逐頁表）。未觀察到殘留的半套
  hunk——dg/index 裸「回呼」中間態已收斂（見 §殘留檢查）。
- 對齊區間（各頁檔頭原 baseline → EP EN ref `55c0e82053`）：dg/docs、dg/security 為
  `4a842ceb46..55c0e82053`；dg/ffi、dg/index、dg/plugins 為 `709d414aa8..55c0e82053`；
  how_to 兩頁為 `acda73b3e2..55c0e82053`。
- EN diff numstat 與 wave-plan 底冊一致：docs 20/15、security 15/24、ffi 17/13、
  plugins 14/13、run_rust_live_trading 10/12、run_rust_backtest 8/6；dg/index 4/1
  （底冊未列，低於收錄門檻）。

## 逐頁盤點與處置

「WT 接手態」＝接手時 working tree 已有的前任編輯；「本次動作」＝本 worker 增量。

| # | 頁 | EN diff | 分類 | WT 接手態 | 本次動作 |
|---|---|---|---|---|---|
| 1 | developer_guide/docs.md | +20/−15 | A=5／B=1／C=2 | 完整：正文句改寫（概述句、"uses"語態、原則 4→3 條、例外段拆 bullets、`index.md` 標題例外段新增、admonition 句號化＋EN 引句同步）＋檔頭已寫 | 譯註 5 過時詞況改寫（admonition B:293、symbology B:267 已登錄；fence 為 A 表群組行 glossary.md:34；tab／onboarding／render 仍未收錄保留原宣稱） |
| 2 | developer_guide/ffi.md | +17/−13 | A=5／B=1／C=1 | 完整：CVec 段句構重譯（短句化）、opaque pointers 段改 bullets＋「例如：」、EN@55c0 連字號正規化 zh 無感＋檔頭已寫 | 譯註 4 過時詞況改寫（double free B:178、memory leak B:171、sentinel B:179、opaque pointer B:180、exactly-once B:181、dereference B:182 全數已登錄；補列 guest（客端）仍為未收錄詞） |
| 3 | developer_guide/index.md | +4/−1 | A=1／B=3 | 完整："uses…architecture"→"has"（採用→具有）、新增 3 連結（callback dispatch／runtime conformance／Python adapters）、導讀 18→21 計數＋設計原則列舉＋檔頭已寫 | 零動作（盤點通過：3 新連結詞形＝glossary B:361 註冊形／兩目標頁自身 H1；清單 21 項與 EN@55c0 同序 1:1） |
| 4 | developer_guide/plugins.md | +14/−13 | A=2／C=3 | 完整：intro 拆兩段、manifest 相容性句拆短句、邊界規則分號→句號＋檔頭已寫 | 譯註 3 過時詞況改寫（plug-in 已入 C 表群組行 glossary.md:424、target triple 已入 B:183；entry symbol／manifest／cdylib／ABI／alpha 仍未收錄保留原宣稱）＋行 17「插件ABI」→「插件 ABI」空格（corpus 中英間距慣例） |
| 5 | developer_guide/security.md | +15/−24 | A=1／C=2 | 完整：Docker 句 follows→uses、產物紀錄 bullets→表格＋尾二句、SLSA 段重構句、譯註 4 已由前任改寫為核實版＋檔頭已寫 | 零動作（前任譯註 4 的宣稱本次逐詞核驗為真：7 詞 B:257-266、threat model C:426） |
| 6 | how_to/run_rust_backtest.md | +8/−6 | A=6／B=1 | 完整：版本 0.61→0.65×5、`stubs`→`test-support` feature、`fee_model` import＋ builder 行新增（逐字同步）、`backend::catalog`→`backend::parquet::catalog`、譯註 stubs→test-support 更新＋檔頭已寫 | 零動作 |
| 7 | how_to/run_rust_live_trading.md | +10/−12 | A=7／C=1 | 完整：intro 連結重定向（execution.md#command-outcomes→execution/policies.md、譯「執行政策（execution policies）」）、版本 0.65×5、`OKXExecClientConfig`→`OKXExecutionClientConfig`＋`.trader_id()` 行移除、BitMEX 列刪除＋檔頭已寫；:::warning 的 reconciliation 連結已由 commit `45e69d440b`（10-17）先行修正於 baseline | 零動作 |

分類統計（EN hunk 歸類，節級就高）：A=27／B=6／C=10。

## C 類重譯要點

- **docs「一般原則」＋「語氣」**：① EN 4 條原則濃縮為 3 條——「簡單結構＋精簡行文」合併條不可漏「可讀」語義；② 導讀與正文的第一句「Use this guide for…」是祈使句，不可譯回「本指南概述…」；③ 標題例外段（`index.md` 用目標文件確切 H1）是新增規則，位置在 title case 句與專有名詞句之間。
- **security「產物紀錄」**：① bullets→表格後「Nautech Systems index」是簡稱（原 `package index` 全稱只在尾句出現）——表格用「索引」、尾句用「套件索引」不可互換；② sdist 行「Same as wheels」×2 譯「與 wheel 相同」不可展開成完整列舉；③ 尾二句是獨立陳述（wheels only／sdists not published there），不可併回表格。
- **security「SLSA」**：① "It must also include…"是獨立句（且＝and→also＋斷句），「必須包含 CI 驗證」是第二義務非附加說明；② "name the artifact classes that it covers"的 "that it covers"限定語不可省。
- **plugins／ffi 句構 hunk**：EN 長句拆短句（"；"→"。"）屬 A/C 邊界——zh 需同步斷句否則與 EN 句界失準；opaque pointers 段由冒號列舉改 bullets＋"For example:"，zh 補「例如：」不可省。

## 新術語待辦（禁自改 glossary——交主 session 裁定）

- guest（客端（guest），ffi／plugins 兩頁用形一致）——未收錄，逐處括注中。
- entry symbol（進入點符號）——未收錄，括注中（plugins）。
- tab（頁籤）、onboarding（入門）、render（保留英文）——docs 頁從寬處理，未收錄。
- manifest／cdylib／alpha——plugins 頁依生態詞保留英文，未收錄（A 類候選群組）。

## 待分流清單

無——diff 區間內無 EN 內容移往他頁（live_trading 的 execution 連結屬路徑重定向，非內容搬移）。

## 未涵蓋變更聲明

**未涵蓋變更＝零**：各頁 `git diff <baseline>..55c0e82053 -- <en>` 產生的每個 hunk 均已分類
並處置（上表）；hunk 外 EN 內容零變更、對應既有譯文未動。EN@55c0 docs.md 表格
`How‑to guide` 連字號一節經 byte 核對（EN 與 zh 皆 ASCII `2d`，U+2011 形在
`4a842ceb46` 側非 55c0 側）——非偏差，無需處置。

## 檔頭更新（7 頁）

- `最後對齊` 全數 → `55c0e82053`，單行附 `EN blob: <sha>`：docs `f8877627…`、ffi
  `589c8f1e…`、index `bda18139…`、plugins `91980d24…`、security `400d28f6…`、
  run_rust_backtest `17050fa6…`、run_rust_live_trading `de7100e7…`（皆經
  `git rev-parse 55c0e82053:<en>` 對照無誤；前任已寫入，本次核驗）。

## ffi ↔ dg/rust.md 語彙對照（工單指定項）

- 一致（不動）：繫結（binding）、呼叫端、不變量（invariant）、建構子、所有權（ownership）、
  恰好一次（exactly-once）、配置器（allocator）、借用（borrow，C 表自然化不括注）；
  rust.md:724 的 FFI 段確連結本頁（ffi 導讀宣稱核實）。
- 分歧（家族調和池，後續對帳統一，本批不動）：consumer 一詞 ffi 譯「消費端」、
  rust.md FFI 段譯「消費者」——corpus 既有分裂（adapters／architecture／message_bus
  等頁兩形並存，各頁內部自洽）。
- symbology 詞形分裂（另記）：docs／instruments 群用疊注形「代號（symbol）體系
  （symbology）」、options 頁用 glossary 註冊形「代號體系（symbology）」——兩形皆過
  term_gate，調和留待主 session。

## 譯註 boilerplate 過時宣稱處理（工單第 2 項）

工單指「security 頁 boilerplate 譯註（wall-clock 標未登錄——實已收 B 表）」。核實結果：
security 譯註 4（原宣稱 artifact 等 7 詞未登錄）已由前任改寫為核實版，逐詞驗證為真；
security 頁本文與譯註從未出現 wall-clock。同款過時 boilerplate 在本批另見 3 處，本次
比照 security 改寫形修正：docs 譯註 5、ffi 譯註 4、plugins 譯註 3（各註明
「glossary 詞況（2026-10-18 核實）」＋過時聲明改記現況）。wall-clock「標未登錄實已收
B 表（glossary.md:172）」的實際案例在 **testing.md:356**——非本批 7 頁，未動，留交
主 session 排程修正。

## 驗證證據

| gate | 指令 | exit code | 輸出尾行 |
|---|---|---|---|
| term_gate（corpus 全量） | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 0 | `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences` |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | 0 | `[OK] link_check: 1986 link(s) all resolve` |

- 首輪即雙綠（本批 0 findings 硬要求達成；輸出存 `.agent-tmp/w1-term-gate.log`／`.agent-tmp/w1-link-check.log`）。
- 🔴 依模板禁跑 `--drift --en-ref`（dirty tree fail-closed 設計行為）；commit 後由主 session 統一驗。
- 殘留機械檢查：`grep -rn -e '0\.61' -e 'OKXExecClientConfig' -e 'concepts/reconciliation\.md' -e 'concepts/execution\.md#' -e '18 個子頁' -e 'backend::catalog::ParquetDataCatalog' -e 'features = \["stubs"\]'` 於 7 頁——命中＝0（exit=1）；dg/index「回呼」僅 1 處且為 glossary B:361 註冊全形（逐次括注），裸詞中間態已收斂。

## 併行變更聲明

工作期間 working tree 另有他批 W1 worker 的未提交變更（非本工單產物、無檔案重疊）：
docs-zh 共 64 檔 Modified（本批 7 頁＋events／instruments／data／bt-tail 等 57 頁，
mtime 至 10-18 11:03）＋receipts `w1-bt-tail.md` 等 5 份 untracked。上述 gate 計數
（1986 links／330 pairs）為含併行變更的合併 working tree 狀態下量測——全綠，無歸因
爭議；本批自身 7 頁 diff 統計＝75 insertions／57 deletions（含前任接手態編輯）。

## 模板反饋

- 「未登錄 glossary（建議已列於翻譯報告，待裁決）」boilerplate 譯註會隨 glossary 收詞
  過時——本批 4 頁遇到（security 前任已改、本次補 3 頁）。建議後續工單對含此款譯註的
  頁面加一步「詞況核實」（grep glossary 逐詞），或由主 session 對 corpus 一次掃描收斂。
- 接手盤點實務：檔頭 blob 可直接對 `git rev-parse <ref>:<en>` 機械核驗，比逐 hunk 比對
  快——建議接手型工單把「檔頭 blob 核驗」列為盤點第一刀。
