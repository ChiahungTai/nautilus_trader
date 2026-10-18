# Receipt：concepts/custom_data.md（W2a 單頁對帳）

> 工單：docs-zh 對帳——單頁 custom_data · 2026-10-18
> 對照組：`docs/concepts/custom_data.md` @ `a369dfd5b2` → `55c0e82053`（`git diff a369dfd5b2..55c0e82053`，78 insertions／69 deletions＝147 變更行，與派工「drift 147 行」相符）
> 譯文：`ai-analysis/docs-zh/concepts/custom_data.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 5fa74a9912744c97f120819ec6e981e73e1e3543`

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | 導言（# Custom Data、兩種形式句） | A | 僅 `built‑in`→`built-in`（U+2011→ASCII）連字符正規化；zh blockquote echo 本就用 ASCII 連字符，譯文照舊 |
| 2 | ## Goals | A | U+2011 連字符清理（custom‑data／Rust‑defined／user‑facing／data‑engine）；zh 無對應字符，照舊 |
| 3 | ## High-level model | A | "There are two supported authoring modes"→"NautilusTrader supports two authoring modes"（主詞明示、語義不變——同 message_bus receipt MPSC 段 A 判例）；譯文補主詞「NautilusTrader 支援兩種撰寫模式」；表格 U+2011 清理 |
| 4 | ## End-to-end flow（mermaid） | —（無 diff） | 照舊（code fence 與 EN 逐位元組相同） |
| 5 | ### Registry module | A | every→each＋reflow；blockquote EN echo 更新；譯文「每個型別」同時涵蓋 each/every，照舊 |
| 6 | ### `CustomData`（含 #### JSON envelope） | A | remains→stays、therefore→thus（同義詞替換）＋reflow；譯文「保持一致」「因此」已同義，照舊 |
| 7 | ### `DataType` | A | 段落重排：identifier 句（catalog 路徑＋PG/Redis 篩選）獨立成第二段；「Equality, hashing, and topic routing」加粗——機械套用（加粗＋拆段），語義不變 |
| 8 | ## Registration architecture（導言＋mermaid） | —（無 diff） | 照舊 |
| 9 | ### Pure Python registration | A＋B | A：retains→keeps（譯文「保留」已同）。B：新增段——catalog 用途須於註冊前以 `_schema`／`arrow_schema_py()` 提供 Arrow schema 或用 `@customdataclass`；無 schema 的 class 可註冊供 JSON 與訊息匯流排（message bus）用途；catalog 寫入強制 schema 要求（錨點連結指 EN 原文路徑＋`#catalog-write-flow`，譯文標題中文、GitHub 式錨點不匹配，同 message_bus／networking 慣例） |
| 10 | ### Same-binary Rust registration | A | U+2011 清理（process‑wide／PyO3‑exposed），照舊 |
| 11 | ### Registration precedence | **C** | 整節重譯末段：「既有的**原生**處理器」→「既有的處理器」（限定詞刪除＝範圍放寬）＋新增三句規範行為——①對每個型別名稱，第一個 Arrow 註冊保留其 schema／編碼器／解碼器；②在 PyO3 暴露 Rust 型別（如 `YieldCurve`）名下註冊不同 class 引發 `ValueError`；③修正已註冊 Python class 的 Arrow schema 後須重啟行程才能再註冊（從寧：條件／API 行為）。前兩步驟清單無 diff 照舊 |
| 12 | ## Wrapper backends（兩小節） | A | U+2011 清理（same‑binary），照舊 |
| 13 | ### Why dynamic Arrow registration is needed | A | reflow＋therefore→thus；譯文照舊 |
| 14 | ### Catalog write flow | **C** | 整節重譯：寫入步驟新增第 2 步——驗證已註冊 Arrow schema 含 `ts_init`，且任何 `ts_event`／`ts_init` 欄位皆為 `timestamp("ns", tz="UTC")`（從寧：精度／API 參數條件）；其餘六步逐字核對後照舊 |
| 15 | ### Catalog read flow | **C** | 整節重譯（本頁最大改動，含語義反轉）：①「Feather 串流持久化不可用」warning 刪除，改 `:::info`——`StreamingFeatherWriter.write()` **接受**已註冊且具 Arrow 能力型別的 `CustomData`、`convert_stream_to_data` **會**轉換暫存串流（與舊譯「以 `OSError` 拒絕／不會轉換」完全相反）；②新增 Feather 轉 Parquet 兩 bullet——資料 class 以 `custom/{TypeName}` 傳入（型別名稱逐字）、Feather session 存於 `data/custom/{TypeName}` 而非 snake_case 目錄；`promote_on_close=False` 供手動轉換、關閉時升級（promotion on close）為預設、轉換已升級 session 會以不同檔名重寫同一 `ts_init` 區間而遭 catalog 以非不相交（non-disjoint）拒絕；③新增段——讀取只用 `data/custom/{TypeName}`，舊版 Python 寫入 `data/custom_<snake_case>` 布局（例 `data/custom_binance_bar`）以 [nautilus catalog migrate-parquet] 轉換（連結指 EN how_to 頁，同 strategies.md 慣例） |
| 16 | ## The Arrow C FFI bridge（三小節） | A | via→through ×2（譯文「透過」已同）；U+2011 清理，照舊 |
| 17 | ## Reconstruction on query | A | U+2011 清理，照舊 |
| 18 | ## Runtime integration | A | **路徑變更**：`crates/data/src/engine/mod.rs`→`crates/data/src/engine/dispatch.rs`（機械套用）；U+2011 清理（data‑engine‑delivered／exchange‑routed） |
| 19 | ## Cache database integration | A | reflow＋via→through＋分號改句號；譯文已同形，照舊 |
| 20 | ## Practical implications | A | remain→stay（譯文「仍是」已同），照舊 |
| 21 |（zh 專屬）導讀 | — | 更新：持久化描述補「讀取只認 `data/custom/{TypeName}`、catalog 寫入驗證 schema、Feather 暫存可轉換、舊版 snake_case 布局以 migrate-parquet 遷移」 |
| 22 |（zh 專屬）譯註 | — | extractor 條改為「已收錄 glossary」（glossary 現有 312 B-pairs 含 extractor）；「9 檔 40 行」過時計數改「多檔」；新增本次新詞條（promotion on close／non-disjoint／staging／session 保留）；「本次對帳」措辭改「本次對齊」避免裸 B 詞「對帳（reconciliation）」觸 gate |

統計（節級）：**C 類 3**（Registration precedence／Catalog write flow／Catalog read flow）、A＋B 1（Pure Python registration）、A 14、無 diff 照舊 2（End-to-end flow／Registration architecture 導言）＋zh 專屬 2。EN 全域 U+2011（U+2011 non-breaking hyphen）連字符清理遍布全頁，zh 側譯文本就用 ASCII 連字符或不含該複合詞，除兩處 blockquote EN echo（已核對為 ASCII）外無需動。

## 2. C 類重譯要點（每節最易錯三件事）

1. **Registration precedence**：①「不覆寫既有**原生**處理器」的「原生」已刪——再譯「原生的處理器」即回歸舊語義（現在 Python callback 處理器也在不可覆寫之列）；②「第一個 Arrow 註冊保留其 schema、編碼器與解碼器」的主詞是「第一個註冊」（first-wins），不是「每個註冊各自保留」；③ `ValueError` 的觸發條件是「在 **PyO3 暴露之 Rust 型別**的型別名稱下註冊**不同的** class」——三個限定（PyO3 暴露／Rust 型別／不同 class）缺一即錯；重啟行程的時機是「修正已註冊 class 的 schema 之後、再次註冊之前」。
2. **Catalog write flow**：① 新步驟插入位置＝取 `type_name`/`metadata`/`identifier` 之後、查找 Arrow 編碼器之前（驗證先於編碼）；②「contains `ts_init`」與「any `ts_event` or `ts_init` fields use `timestamp("ns", tz="UTC")`」是兩個條件——前者是欄位存在性、後者是欄位型別，`timestamp("ns", tz="UTC")` 須逐字（含雙引號與 `tz=`）；③ 「any」涵蓋「任何一個 `ts_event` 或 `ts_init` 欄位」，不是僅 `ts_init`。
3. **Catalog read flow**：① warning→info 為**語義反轉**而非容器改名——舊譯「以 `OSError` 拒絕」「不會轉換」「未來版本將可支援」三個否定句全數刪除，殘留任一即錯譯；接受範圍有兩個限定——「已註冊」且「具 Arrow 能力」的型別；② `custom/{TypeName}` 的 `{TypeName}` 是「逐字使用已註冊的名稱」（verbatim），`promote_on_close=False` 是「打算手動轉換時」才設，預設是關閉時升級（promotion on close）；③ 拒絕理由是「非不相交（non-disjoint）」——已升級 session 重寫同一 `ts_init` 區間時用了不同檔名，與既有檔案重疊；讀取只認 `data/custom/{TypeName}`，舊布局（`data/custom_<snake_case>`，底線連接、snake_case）須以 migrate-parquet 轉換。

## 3. 新術語待辦（glossary 未收；本頁首現已括注，禁自改 glossary）

| 新術語 | 本頁譯名 | 建議 |
|---|---|---|
| promotion on close | 關閉時升級（promotion on close） | 升 B 入表（Feather session→Parquet 升級語境；`promote_on_close` 參數名依機械規則保留） |
| non-disjoint | 非不相交（non-disjoint） | 升 B 入表（catalog `ts_init` 區間重疊拒絕語境；與 data/index.md「重疊保護 `OSError`」同族） |
| staging / staged | 暫存（自然化，未括注） | 維持自然化即可 |
| Arrow-capable | 具 Arrow 能力（描述性，未括注） | 不入表 |
| Feather session | 保留 session（corpus 慣例——execution/policies.md 裸用先例） | 不入表（session 單獨形維持保留） |

## 4. 待分流清單

**無**。EN 本頁唯一整塊刪除＝舊 `:::warning`（Feather 串流持久化不可用），其語義被同位置的 `:::info` 反轉吸收（StreamingFeatherWriter 改為接受 `CustomData`），屬本頁內改寫、非移往他頁；migrate-parquet 相關內容為本頁**新增**（EN how_to 頁早已存在、非自本頁移出），連結直接指 EN 頁。無「### 待分流」小節遺留。

## 5. 未涵蓋變更

**零**。78+/69− diff 的每個 hunk 均已逐節處置（重譯／新譯／沿用不變義）；無略過、無「只改 hash」段。機械核對全部通過：code fence 內容 EN↔zh 逐位元組 diff exit 0（兩個 mermaid 圖全同）；inline backtick token 集合 EN-only＝0（zh-only 僅檔頭 hash×2＋zh 專屬節引用 `OSError`／`crates/model`／`nautilus catalog migrate-parquet`）；關鍵 token 逐一計數——`timestamp("ns", tz="UTC")`／`promote_on_close=False`／`YieldCurve`／`ValueError`／`dispatch.rs`／`custom_binance_bar`／`ts_init_020`／`@customdataclass`／`arrow_schema_py()` 各 EN=ZH=1，`_schema` EN=ZH=2，`custom/{TypeName}` EN=3／ZH=4、`data/custom_<snake_case>` EN=1／ZH=2（差額皆 zh 導讀複述，正文 1:1）；標題 28:1 對應（zh 另加導讀／正文／譯註三個 corpus 慣例節）。

## 6. 驗證輸出節錄（2026-10-18）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1823 link(s) all resolve`，exit=0（編輯前後各跑一次，計數一致；corpus 全綠，含本頁新增 2 個連結：`docs/concepts/custom_data.md#catalog-write-flow` 錨點連結與 `docs/how_to/migrate_parquet_catalog.md`）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → 首跑 exit=1：2 findings——**本頁 1**（譯註「本次對帳新引入」裸用 B 詞「對帳（reconciliation）」）＋developer_guide/releases.md 1（並行批次五頁面）；修復（「本次對帳」→「本次對齊」）後重跑 → exit=1：1 finding——**本頁 0**，餘 releases.md「閘門」1 處（並行工單頁面）。**本頁 0 findings 達成**（硬要求）。收尾再跑 → `[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`，exit=0（corpus 全綠——releases.md 所屬並行工單於期間修復其 finding；該檔 diff 由 86→88 insertions 可證並行落地）。
- 硬 gate `--drift --en-ref` 未跑（模板禁令：dirty tree fail-closed 為設計行為；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作開始時 working tree 已有批次五未提交變更（派工單明示為已知狀態）：`git status --short` 顯示 14 個 docs-zh 頁面修改（actors／architecture／backtesting/execution-flow／events/index／instruments/index／options／orders/advanced／orders/index／positions／rust／developer_guide/design_principles／releases／testing）＋`glossary.md`＋`term_gate.py`／`test_term_gate.py`＋多份 consistency 報告未追蹤檔；收尾時狀態相同（本工單未新增其他變更）。本工單僅改 `ai-analysis/docs-zh/concepts/custom_data.md` ＋本 receipt。§6 的 term_gate 演進（首跑 2 findings → 修復後 1（releases.md）→ 收尾 corpus 全綠 312 B-pairs exit 0）反映並行工單期間持續落地（releases.md diff 86→88 insertions）；本頁兩次複驗均 0 findings，結論不受並行狀態影響。

## 8. 模板反饋

無新反饋。單頁流程（節級就高＋C 類禁 hunk 貼補）可行。一點供參考：zh 專屬「譯註」若引用對帳流程本身，注意「對帳」是 B 詞「對帳（reconciliation）」的中文形——描述文件對齊工作時建議統一用「對齊」以避免誤觸 gate（本頁即此例，已改）。
