# Receipt: developer_guide/rust.md 對帳（W2a 批次二）

- ZH 頁：`ai-analysis/docs-zh/developer_guide/rust.md`
- EN 頁：`docs/developer_guide/rust.md`
- 對齊基準：`acda73b3e2` → `55c0e82053`（EN blob `7524c831dcd01d434861fe4568a393575c84146a`）
- diff 規模：417+ / 169−（diff 檔 893 行）
- 分類統計（以 EN 節/子節為單位）：C 類 16 節／B 類 7 項／A 類 16 節／無 diff 5 節
- 頁域特性：Rust authoring 規格書——本頁變更以「結構重排（新節＋節搬移）」為最大宗，其次為語義改寫；16 個 code block 全數機械比對（見驗證節）。

## 逐節分類與處置

| EN 節 | 分類 | 處置 |
|---|---|---|
| 導言（H1 下 3 段） | C | 整段重譯（見要點 1） |
| H2 Sources of truth | 無 diff | 不動 |
| H2 Module layout（新節引言） | B | 全新翻譯 |
| H3 Module roots and declarations | C | 舊「模組宣告」搬移＋改寫，整節重譯（見要點 2） |
| H3 Imports | A | 舊「項目擺放」首條搬移，語義不變 |
| H3 Constants and global state | B | 全新翻譯 |
| H3 Primary types and implementations | A | 舊「項目擺放」條搬移，語義不變 |
| H3 Enums | B | 全新翻譯 |
| H3 Supporting definitions | A | 舊「項目擺放」條搬移合併，語義不變 |
| H3 Box-style banner comments | C | 搬移＋新增例外句重譯（見要點 2） |
| H3 Dependencies and sections | C | A+B+C 混合→就高（見要點 3） |
| H3 Package fields | C | readme 政策反轉重譯＋TOML 同步（見要點 4） |
| H3 Features | C | 末條 feature 記錄規則重譯 |
| H3 Targets | A | 連字號正規化，ZH 不動 |
| H2 File header requirements | A | H3 升階 H2（舊「原始碼佈局」H2 拆除），內容不變 |
| H2 Formatting and attributes | C | 大幅擴充整節重譯（見要點 5） |
| H2 Type qualification | A | 表格兩格 ；→。，ZH 套用 |
| H2 Error handling and contracts（改名＋吸納 Design by contract） | C | 節級重譯（見要點 6） |
| H3 Error boundaries | C | code sample `BitMEX`→`Bybit` 逐字同步，餘不變 |
| H3 Panic policy | B | 全新節翻譯 |
| H3 Failure contract examples | B | 全新節翻譯（含 code sample） |
| H2 Logging | A | H3 升階 H2＋log-period-ok 語序對調，語義不變 |
| H2 Async code | A | 句讀與語序調整，語義不變 |
| H2 Runtime ownership and access（新節） | B | 全新節（收容兩個搬移子節） |
| H3 Cache order access | C | 自舊 Collections 搬移＋重構 bold 條列，整節重譯（見要點 7） |
| H3 Runtime invariants | A | 自舊 Unsafe Rust 逐字搬移 |
| H3 Constructor patterns | C | bon builder 政策變更重譯（見要點 8） |
| H3 Conversion patterns | 無 diff | 不動 |
| H3 Domain numeric types | 無 diff | 不動 |
| H2 Identifier storage（新節，4 個 H3） | B | 全新翻譯，數字逐字核對（見要點 9） |
| H2 Collections | C | 迭代順序兩段全面改寫，整節重譯（見要點 10）；Cache order access 移出 |
| H3 Coverage and tone | A | 連字號 |
| H3 Rustdoc sections | C | lead-in 規則＋hook 檢查段重譯（見要點 11） |
| H3 Doc examples | A | 連字號＋分號改句點 |
| H3 PyO3 names and errors | A | 連字號 |
| H3 PyO3 enums | C | 主詞變更重譯（見要點 12） |
| H3 Type stub annotations | 無 diff | 不動 |
| H3 Generated Python artifacts | C | 路徑變更（見要點 13） |
| H3 Rust-Python object ownership | A | 連字號 |
| H2 Testing conventions（引言） | A | NO_TEST_CRATES 改條列，語義不變 |
| H3 Test specs | C | 路徑＋feature 名變更（見要點 14） |
| H3 Property-based tests | 無 diff | 不動 |
| H2 Unsafe Rust | A | Send/Sync 證明句改巢狀條列，語義不變；Runtime invariants 移出 |
| H3 FFI bindings and precision | B | 新增 `make check-cbindgen-abi` 段翻譯 |
| H3 Cap'n Proto schemas | A | 連字號 |

ZH overlay 節（非 EN 鏡像）：導讀——coverage 清單更新（原始碼佈局→模組佈局；加入 panic 政策、runtime 所有權與存取、識別碼儲存；design by contract 併入錯誤處理與合約不再單列）；譯註——新增第 4 條記錄本次對齊新詞。EN 引言引句（blockquote）2 處更新至新 EN 措辭（導言、Collections 首句），1 處刪除（Unsafe Send/Sync 舊句已在新 EN 中重構為條列，引句無對應來源）。

## C 類節重譯要點（每節最易錯三件事與處理）

1. **導言**：① 開場從「Rust 優點→天然選擇」改為「本頁定義…慣例」的範圍宣告句——先宣告範圍再述理由，順序不可逆；② 「natural fit」→「because the language combines」因果反轉，譯「以 Rust 承擔關鍵任務核心，因為這門語言兼具…」；③ EN 分號句拆兩句（prevents…；unsafe must…→。），ZH 譯文與引句 blockquote 同步改標點。
2. **Module roots and declarations／Box banner**：① 新增首句「新增子模組時保持周圍模組根樣式」——新規則不得漏；② 第 4 項從「feature 閘控」收緊為「非測試的 `#[cfg(...)]` 閘控」——測試 gated 模組被排除，限定詞逐字；③ 「external modules」→「out-of-line module declarations in a `mod.rs` file」範圍變更；Box banner 補「標準版權與授權標頭是唯一例外」。
3. **Dependencies and sections**：① 豁免範圍收縮——「僅為 CI 與頂層 workspace package」→「僅為 CI」，頂層 package 豁免刪除不得殘留；② 兩條全新規則（未繼承的 `[workspace.package]` 欄位移除；`members` 字面路徑＋hook 不展開 glob）；③ 新增「可選 crate 自成空行群組（群組全為 `nautilus-*` 除外）」；區段順序 prose→編號清單屬機械。
4. **Package fields**：① readme 政策反轉——「`readme` 為可選」→「Cargo 自動推斷 manifest 旁 `README.md`，因此省略 `readme`」；② TOML 範本刪 `readme = "README.md"` 行（code block 機械 diff 全等確認）；③ 其餘欄位順序不變。
5. **Formatting and attributes**：① 空行規則新增 3 條（多行大括號 `let` 前／多行 struct literal 與限定 `Type::new(...)` 前／含多行大括號敘述後）；② 新增格式化 hook 行為 5 條（對 `HEAD` 或 `CHANGED_BASE_SHA` merge base、CI base 缺失退全檔、不改檔案）與「仍屬審查慣例」3 條——機械檢查與審查慣例的邊界不可混；③ `#[allow]` 範本整換（`missing_panics_doc`/mutex poisoning → `missing_errors_doc`/API compatibility）＋新增 `try_update` 取代 `fetch_update` 且 hook 拒絕後者。
6. **Error handling and contracts／Design by contract**：① `debug_assert!` 列情境從「編譯器無法證明的內部不變量（invariant）」改為「在 release build 中可安全省略的內部不變量（invariant）」——判準從可證性改為省略安全性；② 區段自檔尾搬入錯誤處理下，斷言放置與 `Invariant:` 前綴語義不變隨搬；③ 節名從「錯誤與日誌」改「錯誤處理與合約」、Logging 升階 H2 分立。
7. **Cache order access**：① prose 改 bold 標籤條列（作用域讀取／獨佔寫入借用／跨邊界快照）——三個存取語意對應不可錯置；② 新增引導句「使用這些生命週期限定的存取器」；③ drop-before-reentry 規則（先 drop `OrderRef`／`OrderRefMut` 再查找事件後狀態）語義不變隨搬。
8. **Constructor patterns**：① bon builder 政策變更——舊「也可另外提供 builder；`new()`/`new_checked()` 為唯一驗證路徑」→新「不要公開位置式 `new()`/`new_checked()`；finish 委派私有驗證函式或直接驗證；維持單一驗證與預設路徑」——沿用舊譯會宣稱錯誤 API 合約；② 尾句比對對象從 `new_checked()` 改為「內部驗證路徑」；③ 首段 code sample 不變（逐字核對）。
9. **Identifier storage（B 類但數字密集）**：① Polymarket 數字鏈 66／77-78／144-145／`ustr` 1.1.0／600,000／150 MiB／約 300,000 markets／300 MiB 逐字核對（token 計數 EN=ZH，見驗證節）；② 保留原因三件套（`Copy`、穩定直接存取、全域去重）不可漏項；③ 回收邊界四個設計選項與「全快取重置只在證實靜默點（quiescent point）安全、屆時無 task/執行緒持有」條件句逐項對譯。
10. **Collections**：① 迭代順序段因果重寫——舊「AHash 迭代因行程而異」→新「預設實例隨機化 hasher 狀態故順序不穩定」＋四個結果改條列；② 排序取捨判準變更——舊「查找或移除是熱點時優先排序（因 `shift_remove` O(n)）」→新「有序遍歷不頻繁或保序移除是熱點時優先排序」，複雜度改「平均時間」且 `swap_remove` 補「可能移動最後一個條目」；③ 不需穩定化判準從「沒有 production 呼叫端消費」放寬為「沒有呼叫端觀察」；末段主詞從 AHashMap/AHashSet 改為 `AHash` 本身（「並非密碼學安全」）。
11. **Rustdoc sections**：① 新增 lead-in 規則（`Returns an error if`／``Returns `None` if``／`Panics if`；不重複簽名錯誤型別；保留可重試 vs 永久區別）；② 多條件格式擴為「同引導語緊接冒號＋大寫開頭＋句號結尾＋換行句號在末行」＋新 `# Panics` code sample；③ 新增文件 hook 檢查範圍段（跳過 fenced code block、在下一區段標題或區塊尾停止、抑制標記不豁免措辭標點檢查）。
12. **PyO3 enums**：① 主詞從「暴露給 Python 的整數列舉」改為「Nautilus 領域的整數列舉」——適用範圍宣稱變更；② 屬性清單與 `__hash__` 判別值（discriminant）回傳規則不變（逐字核對）。
13. **Generated Python artifacts**：① `tools.toml`→`.nautilus-engineering/tools.toml` 路徑逐字；② stub generator 段句構重排但語義不變（僅透過 `extension-module` 啟用的 feature 須明確加進 `cargo_features`，否則型別從 stub 消失）；③ 其餘（`.pyi` 提交位置、`make py-stubs`、doc sync 四條）不變。
14. **Test specs**：① 路徑 `events/<event>/spec/`→`events/order/spec/` 逐字；② `feature = "stubs"`→`feature = "test-support"` 逐字（cfg code span 內）；③ 其餘 spec 規則（`finish_fn = into_spec`、`test_uuid()` 預設、釘住每個預設值）不變。

## 新術語待辦（glossary 補錄由主 session 裁決）

字串駐留（string interning）、常駐集（resident set）、靜默點（quiescent point）、行外（out-of-line）、模組根（module root）、引導語（lead-in）、建構間距（construction spacing）——皆以首現括注處理（譯註第 4 條已記錄）。

## 待分流清單

無——EN 內容無移往他頁者；所有搬移皆為本頁內部區段重排（Design by contract→錯誤處理與合約；Cache order access→Runtime 所有權與存取；Runtime invariants→Runtime 所有權與存取）。

## 未涵蓋變更聲明

**零**——diff（417+/169−）全數落入上表節次；EN/ZH 標題結構機械對照 1:1（ZH 僅多導讀／正文／譯註三個 overlay 節，屬既有 ZH 頁慣例）。

## 驗證證據（命令＋exit code＋節錄）

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1732 link(s) all resolve
exit 0
（修後復跑）[OK] link_check: 1739 link(s) all resolve  exit 0   ← 並行 worker 增改他頁致連結總數變動，非本頁斷鏈

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py   # 首跑
[FAIL] 4 bare B-term occurrence(s):
  developer_guide/adapters.md ×2（閘門）  ← 他頁
  developer_guide/rust.md ×2（導讀「所有權」漏括注；「Clippy 閘門」漏括注）  ← 本頁，已修
exit 1

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py   # 修後復跑
[FAIL] 4 bare B-term occurrence(s):
  concepts/networking.md ×1（回送）／ developer_guide/adapters.md ×3（所有權 ×1、閘門 ×2）
exit 1   ← 本頁 0 findings；4 筆全在並行工單檔案（見並行變更聲明），兩跑集合不同＝並行寫入進行中

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py   # 收單前終跑
[FAIL] 8 bare B-term occurrence(s):（全數 developer_guide/adapters.md：伴隨交易/符合規範/所有權 ×2/閘門 ×2/容差/作廢）
exit 1   ← rg 複核 developer_guide/rust.md＝0 findings（本頁硬要求達成）；link_check 終跑 1746 links all resolve exit 0

code block 機械比對：EN 16 = ZH 16，逐一內容全等（difflib，零輸出＝零差異）
token 計數 EN=ZH：66／77／78／144／145／600,000／150 MiB／300,000／300 MiB／36／1.1.0／50_000／TRADE-1／
  Bybit／test-support／events/order/spec/／.nautilus-engineering/tools.toml／try_update／fetch_update／
  check-cbindgen-abi／CHANGED_BASE_SHA／spawn_local／spawn_blocking／panic = "abort" 等
舊措辭殘留掃描（rg）：BitMEX／feature="stubs"／events/<event>／天然選擇 等＝0 hit
```

## 殘留與待辦

- 本頁檔頭已寫入 `最後對齊 55c0e82053`＋`EN blob: 7524c831dcd01d434861fe4568a393575c84146a`。
- 新術語 7 個如上，glossary 補錄由主 session 統一辦理（本單僅限目標頁＋receipt）。
- consistency 六維單檔檢查（每頁 gate 第 7 項）與 C 類節獨立對照（R5）由主 session 驗收段派發，未在本單執行。
- `--drift --en-ref` 硬 gate 依模板約定未跑（dirty tree fail-closed 設計行為）；commit 後由主 session 統一驗。

## 並行變更聲明

工作期間 `git status` 顯示 `ai-analysis/docs-zh/` 下另有 4 檔為 modified：`concepts/data/index.md`、`concepts/networking.md`、`developer_guide/adapters.md`、`developer_guide/spec_exec_testing.md`（W2a 並行工單所致）。term_gate 兩跑 findings 集合變化（首跑 adapters ×2 → 復跑 networking ×1＋adapters ×3）與 link_check 連結總數變化（1732→1739）皆由此而來，已歸因＝並行寫入進行中，非本單行為；本單只動 `developer_guide/rust.md` 與本 receipt。
