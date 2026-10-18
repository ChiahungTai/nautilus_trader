# consistency 六維單檔檢查：developer_guide/coding_standards.md

- ZH 頁：`ai-analysis/docs-zh/developer_guide/coding_standards.md`（177 行，全文完整讀取，非僅 diff）
- EN 對照：`docs/developer_guide/coding_standards.md`（211 行）
- 對齊基準：檔頭 `55c0e82053`／EN blob `c1cbfbd46d9059effd740d5bacac1d44e2a8d705`；前一版對齊 `4a842ceb46`（本次更新 delta 的 EN 端基準，經 `git show` 取出對照）
- 檢查日期：2026-10-18 · 聚焦本輪更新四個風險面：命名慣例新增第 4-6 點（Execution／Live qualifier／factory config）與 adapters.md:598-607 同規則雙頁譯法一致性、keep-thin 段範圍反轉（Never add 開放列舉→Do not add＋This includes 封閉清單）與 endpoint URL resolvers 改名、Conventional Commits 禁令段重構（含「儀式性前綴」隨 EN 刪除）、typos 規則擴充（`.typos.toml`／`prek` 命令）

## 總評

**95 / 100 — Gate PASS（0 🔴 / 1 🟡 / 5 🟢）**

本輪更新品質高：16 個 EN 本體標題一一映射（ZH 19 = EN 16 ＋導讀／正文／譯註 corpus 慣例）、層級零跳級、兩檔皆無 `:::` directive（序列 trivially 一致）；反引號識別字集合 diff EN-only = **0**（`prek run typos --all-files`、`.typos.toml`、`RUF022`、`_libnautilus`、`<Venue>ExecutionClientConfig`、`OkxExecType` 等全部在場逐字）；三個 code fence 與 EN byte-identical；blob hash 三方實算吻合（工作樹＝ref commit＝檔頭宣稱）；六條舊譯法（含 `額外的準則如下`／`偏好美式英文`／`端點輔助函式`／`儀式性前綴`／`絕不要`／`執行 client`）＋開放列舉殘留 `或其他內部物件` 掃描全部 0 命中；glossary B 類九詞（facade／hot path／gate／single source of truth／wrapper／free function／trailing comma／surface／eager-lazy）括注形與 glossary 條目逐字相符。R5-lite 三項獨立對照：keep-thin 封閉清單與 Conventional Commits 重構 PASS；命名規則 4-6 跨頁一致性發現一詞分歧——本頁 L70「執行客戶端配置」vs adapters.md L601「執行 client 配置」（EN 同為 execution client config），glossary L437 支持本頁形，分歧屬 sibling 頁面待收斂（🟡-1）。

## 0. 對齊宣稱機械驗證（前置）

- `git hash-object docs/developer_guide/coding_standards.md` = `c1cbfbd46d9059effd740d5bacac1d44e2a8d705`，等於檔頭宣稱，且等於 `git rev-parse 55c0e82053:docs/developer_guide/coding_standards.md`——工作樹 EN 與對齊 commit 零 drift，freshness 宣稱準確。
- `git status`：EN 檔乾淨（porcelain 無輸出）；ZH 檔 ` M`（未 commit 變更，符合「剛完成對帳」狀態）；working tree 其他頁的並行未提交變更與本檢查無關、未檢查未修改。
- 檔頭引用的 glossary（`../../glossary.md`）、目錄（`../../README.md`）存在；正文引用的 repo 路徑 `.typos.toml`、`python/generate_stubs.py`、`python/nautilus_trader/adapters/` 全部存在。
- 正文零 TODO／FIXME 殘留；譯註 2 宣稱的 v1 殘留掃描（rg `nautilus_trader\.(model|common)\.`）覆驗 0 命中。

## R5-lite 獨立對照（抽三項對 EN 自驗，未抄 receipt）

1. **keep-thin 段封閉清單——PASS**：EN 端演變經舊 ref 機械復原——`4a842ceb46` L95-96 為 "Never add raw HTTP or WebSocket clients, wire models, endpoint helpers (`get_*_url`, `*_HTTP_URL`), caches, **or other internals** to `__all__` merely for structural parity"（開放列舉）；現行 EN L117-119 為 "Do not add internals to `__all__` only for structural parity. **This includes** raw HTTP or WebSocket clients, wire models, endpoint URL **resolvers** (`get_*_url`, `*_HTTP_URL`), and caches."（一般禁令＋封閉清單）。ZH L96 逐項對齊新 EN：「不要只為了結構對等就把內部物件加進 `__all__`。這包括原始 HTTP 或 WebSocket client、wire 模型、端點 URL 解析器（`get_*_url`、`*_HTTP_URL`）與快取。」——四個成員（HTTP/WebSocket client、wire 模型、端點 URL 解析器、快取）逐一在場、識別字逐字、清單尾無「等」字開放化，且 `端點輔助函式`→`端點 URL 解析器` 與 EN `endpoint helpers`→`endpoint URL resolvers` 同步改名。venue 常數 4 bullet（資料供應商 databento/tardis、`blockchain` 資料 client、`sandbox` 執行客戶端、多 venue `interactive_brokers` broker）與 EN L121-124 逐條對應，且「因為這些常數對它們沒有意義」對 EN "because the constants would be meaningless for them"。
2. **命名慣例第 4-6 點與 adapters.md:598-607 兩頁譯法一致性——PARTIAL（規則 4、5 PASS；規則 6 一詞分歧）**：規則 4 共用句「內部實作型別可保留既有的 `Exec` 名稱」兩頁逐字相同、「協定專屬的 wire 模型依 venue 概念命名，如 `HyperliquidExchangeAction`」相同、「公開（且）專案擁有的 PascalCase 型別名稱」相同；`OkxExecType`（本頁）vs `ExecType`（adapters）之別為 EN 端原文即不同（EN adapters.md L759 確為 `ExecType`），非譯法 drift。規則 5「已連線的 client 就是預設」兩頁逐字相同，`SandboxExecutionClient`／`DatabentoHistoricalClient`、「限定詞」語族一致。規則 6「factory 配置包裝器（wrapper）」「直接消耗」一致，但本頁 L70「屬於**執行客戶端配置**」vs adapters.md L601「屬於**執行 client 配置**」——同一 EN 語詞 execution client config 兩頁分歧（glossary L437「execution client → 執行客戶端（泛指語境自然化）」支持本頁形；adapters.md 全頁 40+ 處慣用「執行 client」），見 🟡-1。
3. **Conventional Commits 禁令段重構——PASS**：EN 端演變經舊 ref 復原——`4a842ceb46` L160 "the type and scope **ceremony** duplicates what the subject already carries" → 現行 EN L188 "The type and scope repeat information that the subject already gives."（ceremony 概念刪除）。ZH L156 對齊新 EN：「type 與 scope 重複了主旨已經給出的資訊。」——`儀式性前綴`（及任何 `儀式` 語族）掃描 0 命中，句子序列（禁令→編輯器預設輸出→歷史零使用→type/scope 冗餘→PR 標題經 squash merge 成主旨）與 EN 五句一一對應，EN blockquote 禁令句（L154）位置保留於段首。

## 六維小節

### 1. 自洽性（10/10）

新詞族頁內一致且與 corpus 先例接軌：`包裝器（wrapper）`×1（L70）、`解析器`×1（L96，adapters.md L546/L550 同形）、`限定詞`語族×2（L66 標題「runtime 限定詞」、L68「命名限定」動詞用法，adapters.md L605 同形）、`門面（facade）`×3（L86/L88/L96）；glossary B 類九詞括注形與 glossary L103/L154/L169/L182/L262/L267/L268/L269/L270 逐字相符（`單一真相來源（single source of truth）`、`尾端逗號（trailing comma）`、`自由函式（free function）`、`介面（surface）`、`即時（eager）`／`惰性（lazy）`等）。規則條目編號連續：註解慣例 1-7、用詞與措辭 1-3、命名慣例 1-6、格式化 1-3，零跳號。L99「資料 client」與 L100「執行客戶端」的平行 bullet 不對稱為 glossary 規則驅動（L34 client＝生態詞保留英文 vs L437 execution client＝自然化），本頁處理正確（🟢-3 記錄觀察）。

### 2. 矛盾性（10/10）

頁內零矛盾，張力點均為 EN 原文同構且範圍標示完整：命名規則 1（內部欄位可縮寫）vs 2/3（公開 API 用全名）的對立以「私有／內部」vs「公開／面向使用者」範圍詞保留；規則 5 內「使用 `Live`」vs「省略 `Live`」以 runtime 型別 vs 一般 adapter client 家族劃界；commit 段「主旨不放編號」vs「內文引用 issue」以主旨／內文劃界；adapter 門面「暴露標準識別常數」vs「省略 venue 常數」以套件清單劃界。譯註 1 的 Rust 陳述語氣 vs Python 祈使語氣「非矛盾」宣稱經獨立覆驗屬實（EN python.md L58 "Write Python docstrings in the **imperative mood**"）。跨頁與 adapters.md 規則語義零矛盾（wrapper 禁令、Live 前綴規則、Execution 不縮寫兩頁同義）；唯一分歧為術語形（🟡-1，屬譯法非語義）。與 design_principles 頁無共用語彙衝突（`單一真相來源`／`熱路徑`／`陳述語氣`在該頁零出現）；testing 頁 `閘門（gate）` 括注形與本頁 L103 一致。

### 3. 順序（10/10）

ZH 19 個標題＝EN 16 ＋導讀／正文／譯註（corpus 慣例）；16 個本體標題與 EN 逐位一一映射、層級一致（`#`→`#`、H2/H3/H4 各就各位、`#### 資料載入 API`／`#### adapter 套件門面（facade）`兩個四級節位置正確）、零跳級。兩檔 `:::` directive 皆為 0 個，序列一致。內容級結構變更均與新 EN 同構：keep-thin 段 venue 常數句→4-bullet 清單（EN 同步變更）、命名慣例 4-6 為 EN 新增點（經舊 ref 復原確認 `4a842ceb46` 無此三點）、L62／L154 兩個 EN 原文 blockquote 位於各自不變量原位。

### 4. 自包含（10/10）

全部連結機械解析：8 條相對路徑連結（`../../../docs/developer_guide/coding_standards.md`、`../../glossary.md`、`../../README.md`、rust.md×2、python.md×2、shell.md）目標全存在；2 條外部 URL（`https://docs.pola.rs/api/python/stable/reference/io.html`、`https://www.conventionalcommits.org/`）格式完整。adapters.md ZH L607 指向本 EN 頁的跨頁錨點 `coding_standards.md#naming-conventions` 存在（EN L51 `### Naming conventions`）。正文引用的 repo 路徑 `.typos.toml`／`python/generate_stubs.py`／`python/nautilus_trader/adapters/` 實存。檔頭雙 provenance（commit＋blob hash）與實算吻合（見第 0 節）。

### 5. 內容精準度（10/10）⚠️（兩個 🟢 觀察，不扣等）

- **識別字逐字**：反引號 token 集合 diff——EN 獨有 **0 項**（92 個 EN token 全數在場）；ZH 獨有 7 項全數可解釋：4 個字串字面 `", got"`／`", was"`／`", received"`／`", found"`（ZH 加反引號、EN 為裸引號，字串本身逐字，🟢-1）、2 個檔頭 provenance hash、1 個譯註 rg pattern。`prek run typos --all-files`、`.typos.toml`、`RUF022`、`generate_stubs.py`、`m.add`、`get_*_arrow_schema_map`、`load_binance_order_book_deltas`、`BinanceOrderBookDeltaDataLoader.load`、`Resolves #4534`／`Related to #4547`、`Fix TWAP child-order sizing and interval validation (#4544)`、`#<number>` 等經 token diff 與全文比對零缺漏。
- **code fence**：3 個（python×1、text×2）逐 byte diff 全部 IDENTICAL（exit 0）。
- **數字與命令**：100 字元／10 個字元以上／60 字元／79 字元／PEP 8／兩三個引數逐字；`.typos.toml` enforcement 語義（「精確識別字例外」「逐字資料與產生的檔案排除在外」）對 EN "exact identifier exceptions"／"Exclude verbatim data and generated files" 逐句相符。
- **規則條目**：命名慣例 4-6 逐句對 EN（含規則 5 的兩段結構——runtime 型別用 `Live`／一般 client 家族省略——與規則 6 的四句結構）無增刪。

### 6. Signal/Noise Ratio（9/10）

導讀（L8）高訊號：宣稱的四大塊（通用格式化／註解命名／資料載入 API／門面 `__all__` 紀律／commit 格式）與正文核對屬實，「rust.md／python.md 為單一語言慣例、本頁為跨語言基準＋git 提交層」的分工描述準確。兩個 EN 原文 blockquote 保留雙語對照（corpus 慣例）。輕微噪音：L62 不變量句僅存 EN blockquote、無任何中譯（adapters.md L527-531 的 corpus 形態＝blockquote＋鄰近中譯並存），純中文讀者會漏讀 "The user should never see abbreviated terminology." 一句（🟢-4）；譯註 3「新詞待辦已列 receipt，待 glossary 裁決」為工作流狀態語而非文檔內容（與 sibling 頁報告同族噪音，🟢-5）。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟡 | 矛盾性（跨頁術語） | 本頁 L70、L100 vs adapters.md L601 | EN "execution client config(s)" 兩頁譯法分歧：本頁「執行客戶端配置」／「`sandbox` 執行客戶端」，adapters.md「執行 client 配置」（該頁 40+ 處慣用「執行 client」）。glossary L437「execution client → 執行客戶端（泛指語境自然化）」支持本頁形——本頁合規、分歧修復屬 adapters.md 頁或 glossary 裁決（「執行 client」是否為語境例外），非本頁缺失，但構成同規則雙頁譯法不一致，需立卡收斂。 |
| 🟢 | 精準度 | L44-46 | `", got"` 等 4 個字串字面 ZH 加反引號（EN 為裸引號）；字串逐字、屬格式增強，僅記錄與 EN 的非逐字格式差。 |
| 🟢 | 精準度 | L154 | EN 原文 blockquote 作 "Do not use Conventional Commits syntax..."，與 EN 現行首句 "Do **NOT** use [Conventional Commits](url) syntax..." 非逐字（NOT 大小寫、無連結）；承襲舊版未動，corpus 引句微小偏離。 |
| 🟢 | 自洽性（觀察） | L99 vs L100 | 平行 bullet「`blockchain` 資料 client」vs「`sandbox` 執行客戶端」不對稱；為 glossary L34（client 生態詞保留）與 L437（execution client 自然化）規則驅動，本頁依 glossary 正確，無需修改。 |
| 🟢 | S-N | L62 | "The user should never see abbreviated terminology." 僅存 EN blockquote、無中譯；adapters.md corpus 形態為 blockquote＋鄰近中譯並存，此句為該慣例下的漏譯句（EN 原文在場、資訊未滅失）。 |
| 🟢 | S-N | L177 | 譯註 3「新詞待辦已列 receipt，待 glossary 裁決」為工作流狀態語；與 sibling 頁報告（dg-adapters 🟢）同族噪音。 |

## 改善建議

1. **（🟡-1）跨頁術語收斂**：與 adapters.md 頁共同裁決「execution client」譯形——若依 glossary L437 則 adapters.md 的「執行 client」需批量調整（該頁 40+ 處，建議立卡一次性處理），若「執行 client」為 adapter 語境例外則補 glossary 條目註記；本頁無需變更。
2. **（🟢）小修批次**：L62 補一句中譯（如「使用者永遠不應看到縮寫術語。」）使 blockquote＋中譯並存對齊 corpus 形態；L154 blockquote 可順手對齊 EN "Do NOT"（非必須，承襲舊版）。
3. **（上游建議，非譯文缺失）**：EN 端主旨列「10 個字元以上」與「60 字元以內」兩門檻並存、無下限檢查 hook，可考慮上游釐清；本頁譯文如實保留。

## 機械驗證證據表

| # | 驗證項 | 命令／方法 | 結果 |
|---|--------|-----------|------|
| 1 | EN blob hash 三方對比 | `git hash-object` vs `git rev-parse 55c0e82053:...` vs 檔頭宣稱 | 均 = `c1cbfbd46d9059effd740d5bacac1d44e2a8d705` ✓ |
| 2 | EN 檔乾淨 | `git status --porcelain docs/developer_guide/coding_standards.md` | 空輸出（乾淨）✓；ZH 檔 ` M` 符合預期 |
| 3 | code fence byte diff | `diff` EN/ZH 各 fence 內容行 ×3 | 3/3 IDENTICAL（exit 0）✓ |
| 4 | 舊譯法殘留（writer 稱 6 條 0 命中，獨立覆驗） | `rg '額外的準則如下\|偏好美式英文\|端點輔助函式\|儀式性前綴\|絕不要\|執行 client\|或其他內部物件'`（6 條經 `git show HEAD:` diff 完整列舉） | 0 命中（exit 1）✓；新形（`端點 URL 解析器`等）在場 |
| 5 | 識別字集合 diff | `uv run --project python --no-sync python` 反引號 token 集合比較 | EN 92／ZH 99；EN-only = 0 ✓；ZH-only 7 全可解釋 |
| 6 | v1 殘留（譯註 2 宣稱覆驗） | `rg 'nautilus_trader\.(model\|common)\.'` | 0 命中 ✓ |
| 7 | TODO/FIXME | `rg 'TODO\|FIXME'` | 0 命中 ✓ |
| 8 | 標題映射 | `rg '^#{1,4} '` 兩檔 | EN 16 ↔ ZH 16（＋3 corpus 節），逐位 1:1 ✓ |
| 9 | `:::` directive | `rg '^:::'` 兩檔 | 兩檔皆 0 個，序列一致 ✓ |
| 10 | 連結目標存在 | 檔案系統逐路徑檢查 | 8 相對路徑＋3 repo 路徑全存在；跨頁錨點 `#naming-conventions` 存在 ✓ |
| 11 | EN 端變更史復原 | `git show 4a842ceb46:docs/developer_guide/coding_standards.md` | Never add 開放列舉（L95-96）／endpoint helpers／ceremony（L160）／命名規則 4-6 缺席——ZH 本輪變更全部對齊新 EN ✓ |
| 12 | glossary B 詞括注形 | `rg '^\| (surface\|hot path\|...)' ai-analysis/glossary.md` | 九詞條目形與頁內括注逐字相符 ✓ |

---

*本報告為 READ-ONLY 檢查產物：僅寫入本報告檔，未修改任何頁面／glossary／README；working tree 其他頁的並行未提交變更未檢查、未修改。*
