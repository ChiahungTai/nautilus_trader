# 文檔品質檢查報告 — developer_guide/python.md

**檔案**: `ai-analysis/docs-zh/developer_guide/python.md`（129 行，working tree 未 commit 版本，W2b 批次）
**基準**: EN `docs/developer_guide/python.md`（133 行，blob `1259742c05e272a17a6ea67140a2223ee5de6595`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2b 對帳後複驗
**整體評分**: **97/100**（🔴 0／🟡 0／🟢 2）

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `1259742c…`，EN 檔乾淨 → **對齊新鮮** |
| code blocks | fence 抽取 byte diff | **4/4 IDENTICAL**（192/167/70/233 bytes；型別註解簽名、PEP 604 Preferred/Avoid、`first[T]` 泛型、三個測試函式名含新第三例 `test_streaming_feather_writer_rejects_unregistered_custom_data`） |
| 標題對位 | 腳本 `^#{1,6} `（略過包裹層） | **10/10 同序同級**（程式碼風格→PEP-8→型別提示（type hints）→Docstring→**私有方法（H4）**→Property 與方法（PyO3 繫結）→Python live 回呼（callback）路由→測試命名→Ruff）；`### Docstring` 單數 vs EN `Docstrings` 記 🟢-1 |
| directive | `:::` 行 | 1 組 `:::note`（空集合用 truthiness）同序同位，內容逐義 |
| inline code／數字 | 腳本反查 | **0 missing / 0 missing**（`#[getter]`、`Python::attach`、`LiveNode::py_run`、`python/pyproject.toml`、PEP 604、Python 3.12 等） |
| Private methods 併 prose（工單重點） | 逐句對照 | EN 三資訊點已併入 L66 單段 prose：「docstring 會產生面向公眾的 API 文件，並**錯誤暗示**這些實作細節屬於終端使用者的公開 API」——public-facing docs／incorrectly imply／implementation details 三點零流失；例外兩 bullet＋行內註解偏好段（L68-73）＝EN L67-73 逐義 |
| Ruff 括注修復（工單重點） | `rg "教學（Tutorial）\|How-to guide"` ＋目視 | **0 命中**——receipt 偏差 1 所述的 Divio 詞殘留括注（5128f45eca 遺留）已清除；L123 現句「其規則配置在 `python/pyproject.toml`，ignore 的理由通常以註解形式說明。」＝EN L132-133 逐義且無「解說」誤中形 |
| EN 引句塊同步 | 逐句比對 | L90＝EN L94-95（"Tokio worker threads do not run Python code during live trading."）；L98＝EN L103（"Do not move adapter, provider, data, or execution logic into Python to use it."——receipt 宣稱已同步換新句，復驗屬實） |
| v1 殘留 | `rg "nautilus_trader\.(model\|common)\."` | 0 命中（譯註 2 宣稱屬實） |
| 八個範例識別字 | 逐字核對 | Property／方法／灰色地帶三 bullet 的 Examples 全部逐字（`status`…`venue_order_id`；`apply(fill)`、`unrealized_pnl(price)`、`calculate_pnl(...)`；`events()`、`adjustments()`、`client_order_ids()`、`trade_ids()`） |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（324 strict B-pairs, 0 bare occurrences；receipt 記錄的本頁 4 筆中間態已歸零） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（1838 links all resolve；rust.md 相對連結＋四外部 URL） |
| glossary 收詞 | `rg` | truthiness＝B268 ✓、type hint＝B269 ✓、free function＝B270 ✓、predicate＝B275 ✓、allocation＝B296 ✓、binding＝B106 ✓、handler＝B70 ✓、docstring／GIL／factory／channel／worker＝A 表 L38/37/33 ✓——譯註 3 宣稱全數屬實；**imperative mood 未收**＝receipt 待辦屬實（首現括注已補償） |

## 檢查結果

### 1. 自洽性 ✅

回呼（callback）逐次括注（8 處）、live 依 A 類保留（live 節點／live runner／live 事件迴圈／Python live trading）、真值判定（truthiness）／型別提示（time hint）／自由函式（free function）／判斷述詞（predicate）B 詞對全頁一致；「配置（allocation）」記憶體語境與零配置語義不相交（本頁僅 allocation 一形）；譯註 1 的 Rust 陳述語氣 vs Python 祈使語氣對比與 rust.md 先例互證（非矛盾，屬分工說明）；導讀（L8）六要點（PEP-8 偏離／docstring 規格／PyO3 取捨／Tokio 不變量／測試命名／Ruff）與正文一一兌現。

### 2. 矛盾性 ✅

- PEP-8 節的細分規則無混用：非集合值的 `None` 檢查用 `is None`（不用真值判定）↔ `:::note` 空集合用真值判定（`if not my_list:`）——兩規則對象互斥（非集合值 vs 空集合），譯文限定詞在位（「非集合值」「空集合」）。
- （工單重點）Private methods 併 prose 後與 Docstring 節無矛盾：例外兩 bullet（非常複雜方法／需詳細參數回傳文件）與首段禁令的關係（預設不加、例外可加）清楚；行內註解偏好段三短句順序＝EN（偏好註解→放邏輯附近→偏好於 docstring）。
- Property vs methods 三 bullet 的判準一致（呼叫端語意：屬性式視圖 vs 動作/成本）——「即使它們在物件生命週期中會變化」讓步句在位，與 intro「不是值是否會變化」呼應不矛盾。
- live 路由節：不變量（worker 不執行 Python）→機制（事件 channel＋排空＋事件迴圈執行）→邊界（僅 unavoidable 回呼；不搬 adapter 邏輯進 Python；Rust 擁有 adapter 操作）→四條新增守則——層層收緊無衝突；「不要從 Tokio worker task 呼叫 `Python::attach`」與首段不變量直接對應。

### 3. 順序（對照 EN）✅

10 個內容標題與 EN 完全同序同級（機械比對），私有方法維持 H4 層級；包裹層（導讀/譯註）非偏差。

### 4. 自包含 ✅

檔頭 blob 三相一致（fresh）；rust.md 對版連結（導讀＋譯註 1）目標存在；外部 URL（python.org／Google style guide／numpydoc／ruff）可達（link_check 綠）；譯註 3 條附詞語處理現況與 glossary 狀態（經機械核驗屬實）——讀者無需額外資訊。

### 5. 內容精準度 ✅

- 4/4 code blocks 逐位元組一致（含 drift 新第三測試名）；「*必須*」斜體＝EN *must*；「**Python** docstring」粗體位置＝EN；祈使語氣例句 *"Return a cached client."* 原文引用。
- Google 引文（L22）逐字保留英文原文（引 English 風格指南原文的正確處置）；「這種物件的真值判定（truthiness）可能產生非預期結果並引發邏輯錯誤」——its 指涉（預期外物件）正確。
- live 路由節五段逐義：`LiveNode::py_run` 釋放 GIL 時點（Rust async runtime 運行期間）、計時器走時間事件 channel、啟動緩衝與主 select 迴圈排空、事件迴圈執行緒執行回呼——機制鏈完整；「為了使用它」（to use it）目的片語在位（receipt C#6 要點落地）。
- Ruff 節＝EN 逐義（lint 對象／規則配置位置／ignore 理由以註解說明）。

### 6. Signal/Noise Ratio ✅

High signal 充分：`is None` vs truthiness 邊界、NumPy 規格＋祈使語氣、私有方法不加 docstring 的理由（公開 API 暗示）、PyO3 property/方法取捨判準與成本示意、Tokio 不變量與回呼路由機制、測試命名原則——皆決策依據非描述；譯註 3 條為詞語現況＋語氣對比＋殘留聲明，無流水。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | — | — | 無 |
| 🟢 | 標題單複數 | L58 | `### Docstring`（單數）vs EN `### Docstrings`（複數）——A 類保留詞作標題，單複數未逐字鏡像；語義零影響，可選對齊 |
| 🟢 | 引文格式變體 | L22 | Google 風格指南引文作 blockquote（`> *"Always use…"*`），EN 原文為平面斜體段——與本頁另兩處 EN 引句塊體例一致化（皆 blockquote），內容逐字，屬格式選擇非缺陷 |

## 改善建議

1. 無必改項（🔴/🟡 皆零）。
2. （可選）L58 標題改 `### Docstrings` 逐字鏡像 EN；單字編輯。
3. （看板）imperative mood（祈使語氣）與 indicative mood（陳述語氣）照 receipt 待辦一併排 glossary 裁決（rust.md／python.md 兩頁同批）；本頁首現括注已補償。

## 複核聲明

本次為 **READ-ONLY** 檢查：僅寫入本報告；未修改任何頁面、glossary、receipt；未 commit。暫存輸出（`.agent-tmp/w2b-consistency/`）已清理。EN blob 驗證為當前值（三相一致），上游 `docs/developer_guide/python.md` 後續變動則新鮮度結論失效。機械驗證覆蓋：blob 三方一致、code block 逐位元組（4/4）、標題 10/10 與 directive 對位、inline token／數字零缺失、Private methods 三資訊點核對、Ruff 句殘留掃描（Divio 詞 0 命中）、EN 引句塊逐字同步（兩處）、v1 import 殘留掃描、八範例識別字逐字、term_gate／link_check 兩 gate、glossary 收詞查證（七詞對在位、imperative mood 未收）；receipt 關鍵宣稱（Ruff 括注修復、譯註 3 改寫、新測試名套用）經獨立復驗屬實。PyO3 繫結與 live runner 行為未實跑——屬測試套件範疇，本檢查以文檔對 EN 的一致性為界。
