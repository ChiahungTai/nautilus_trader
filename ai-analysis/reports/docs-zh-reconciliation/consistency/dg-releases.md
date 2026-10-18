# 文檔品質檢查報告（consistency 六維／flash 層）

**檔案**: `ai-analysis/docs-zh/developer_guide/releases.md`（W2a 對帳後）
**對照 EN**: `docs/developer_guide/releases.md` @ `55c0e82053`
**整體評分**: 94/100

## 檢查基準

whole-document 全文檢查（非 diff hunk）：六維（自洽／矛盾／順序／自包含／精準／Signal-Noise）＋工單指定機械驗證（blob 宣稱、fenced blocks 逐位元組、舊語義殘留、順序規則↔mermaid 邊對應表）＋writer receipt 事實抽查（5 項抽 4 項，rg 實檔引 file:line）。

## 第 0 節：對齊宣稱機械驗證

- 頁首宣稱 EN blob `951f5297b110398b80999a2925cc50fcfeab0fc7`；`git hash-object docs/developer_guide/releases.md` → `951f5297b110398b80999a2925cc50fcfeab0fc7`（exit 0）——**一致**。
- `git rev-parse 55c0e82053:docs/developer_guide/releases.md` → `951f5297b110398b80999a2925cc50fcfeab0fc7`：ref blob＝工作樹 blob；`git cat-file -t 55c0e82053` → commit（exit 0）。EN 檔 `git status --porcelain` 無輸出（乾淨）。譯文與 EN 同步、無 stale。
- 舊語義殘留掃描：`rg "BitMEX|behaviour|一旦 repo"` → **0 命中**（exit 1）——通過。

## 工單重點項結論

| 重點項 | 結論 | 證據 |
| --- | --- | --- |
| Fenced blocks／mermaid 逐位元組 | **PASS** | Python 抽取兩檔各 17 個 fence（1 mermaid＋3 bash＋13 markdown），逐 block byte diff 全部 `identical=True`（mermaid 37 行、範本 19 行在內），`ALL_IDENTICAL=True` |
| Inline code spans 無漂移 | **PASS** | 剝除 fence 後計數：EN 52 unique／83 total，ZH 缺漏或減弱 **NONE**；ZH 多出 11 個計數（`55c0e82053`、blob hash、`develop`/`nightly`/`master`/`build`/`security-audit`×2、`RELEASES.md`×2、`nautilus_trader.analysis...`）全數歸因頁首宣告、導讀與譯註 |
| 順序規則 vs mermaid vs 檢查清單三方互證 | **PASS** | 7 條順序規則（:79-88）逐條對上 mermaid 邊（下表），檢查清單 :187-197 子項與規則/圖一一對應，無矛盾 |
| Writer receipt 事實抽查（抽 4 項，超出要求 3 項） | **PASS** | `security-audit` job＝`.github/workflows/build.yml:98`；`tag-release`（:1211）`needs:`（:1212）含 `- security-audit`＝build.yml:1223；`Create git tag`＝build.yml:1280、`Verify release tag`＝build.yml:1286；`check-docsrs` recipe 起行＝Makefile:660、`check-features`＝Makefile:830——四項宣稱行號全中 |

順序規則↔mermaid 邊對應表（mermaid 兩檔逐位元組相同，邊行號引 ZH :53-74）：

| 順序規則 | mermaid 邊／節點 | 判定 |
| --- | --- | --- |
| 1. 草稿 release 先於任何上傳/登錄表發布 | `tag --> wheel_assets/build_sdist/sdist_asset`（:59/:61/:62）＋ `wheel_assets/sdist_asset --> crates/wheel_pypi/sdist_pypi`（:65-68）：所有上傳與發布節點皆在 tag 下游 | 一致 |
| 2. `tag-release` 依賴 `security-audit` | `security --> tag`（:58）；build.yml:1223 實證 | 一致 |
| 3. wheel/sdist 附加先於套件索引發布 | `wheel_assets --> crates`（:66）、`wheel_assets --> wheel_pypi`（:65）、`sdist_asset --> sdist_pypi`（:68） | 一致 |
| 4. PyPI/crates job 留 `environment: release`＋`id-token: write` | `crates`/`wheel_pypi`/`sdist_pypi` 節點標 "release env"（:47-49） | 一致 |
| 5. 非 OIDC job 避免 release env（除非需要機密/核准） | `wheel_assets`（:44）亦標 "release env"——R2 上傳屬「除非」逃生口 | 相容 |
| 6. `publish-release-integrity` 在 PyPI/crates 之後 | `crates/wheel_pypi/sdist_pypi --> integrity`（:69-71） | 一致 |
| 7. `publish-github-release` 為最後 job | `integrity --> publish_release`（:73）、`tag --> publish_release`（:74）；`publish_release` 無出邊 | 一致 |

## 六維檢查結果

### 1. 自洽性 (Self-Consistency) ⚠️（僅 🟢 級）

- 🔴／🟡 無。
- 通過面：發布語彙全頁一致——「發布說明（release notes）」（:8/:12/:88/:214/:435/:437 每次括注）、「預發布（pre-release）」（:19×2/:142）、「預檢（preflight）」（:191）、「證明（attestation）」（:88/:196）、「強化（hardening)」（:267×2/:280/:372/:373/:375）、「登錄表（registry）」（:35/:79/:87/:193/:196 五處全部括注，與 glossary.md:98 B 類相符）；C 類自然化（稽核 :8/:83、校驗和、冪等 :105、供應鏈 :190）與生態詞保留英文（tag/workflow/manifest/wheel/sdist/sparse index/token/pipeline）用法統一；「遞增」一致對應 bump（:94/:98/:142/:207/:208）；「簽署的標註 tag（signed annotated tag）」:115 首現括注與譯註 5 宣稱相符。
- 🟢 :140 表格英文值 `Rust crate` 與 EN `Rust crates`（EN:156）單複數不一致；表格值為保留英文，宜逐字鏡像。
- 🟢 譯註 4 術語對照清單漏列 registry→「登錄表（registry）」（glossary B 類、頁內 5 處皆括注，實作其實合規），卻列了頁內未出現的「回歸（regression）」（rg 僅 :438 譯註自身命中）——清單與頁面詞彙集有出入。

### 2. 矛盾性 (Contradiction) ✅

- 全頁無矛盾。三方互證（規則 :79-88／mermaid :37-75／檢查清單 :187-197）見第 0 節對應表，7 條規則全數一致。
- 易生疑義處均相容：規則 5「非 OIDC job 應避免 release env」vs 圖中 `publish-wheels-master` 標 release env——規則帶「除非需要 release environment 機密或核准」逃生口，R2 上傳合於例外，非矛盾；「找回遺失的 release tag」節內部邏輯（版本未變→重跑不建 tag→手動 tag→`Verify release tag` 要求解析到 `GITHUB_SHA`→草稿建立冪等）自洽，且 :198 檢查清單正確回指該節。

### 3. 順序 (Order/Structure) ✅

- `rg '^#{1,4} '` 機械抽取：兩檔各 13 個 H2＋11 個 H3（無 H4），一一同序（Releases→Overview→…→Release notes template 全對應）；ZH 僅加掛 corpus 標準包裝（頁首 導讀／正文、頁尾 譯註）。範本 code block 內的 `#`/`###` 行屬 fence 內容，兩檔逐位元組相同。
- `:::` directive：兩檔皆無（rg exit 1）。mermaid 節點/邊與 prose 規則對應見第 0 節表。
- 段落順序忠實：EN 將 pipeline 自動步驟清單（EN:13-22）置於 Overview、順序規則置於 mermaid 後，譯文 :22-31、:77-88 照原位保留。

### 4. 自包含 (Self-Contained) ✅

- 引用路徑全數存在（ls 逐項驗證，13/13）：`ai-analysis/glossary.md`、`ai-analysis/README.md`、`docs/developer_guide/releases.md`、`docs/developer_guide/markdown_style.md`（譯註 2 連結）、`docs/concepts/rust.md`、`docs/how_to/run_rust_backtest.md`、`docs/how_to/run_rust_live_trading.md`、`scripts/package-version.sh`、`scripts/ci/publish-cargo-crates.sh`、`scripts/ci/check-crates-io-trusted-publishing.sh`、`.github/workflows/{build,docker,build-docs}.yml`。
- 同頁錨點 `#找回遺失的-release-tag`（:198）→ 標題「## 找回遺失的 release tag」（:90），GitHub slug 規則（小寫、空格轉連字號、CJK 保留）解析正確。
- 對外 URL：本頁（與 EN）皆無 http(s) 連結，無完整性問題。

### 5. 內容精準度 (Accuracy) ⚠️（1 🟡）

機械逐字項全過（17 個 fence 逐位元組相同、inline code spans 無缺漏，見第 0 節）。命令／make target／workflow 名／版本號（`1.90.0`、`pyo3` v0.26.0、#2955/#3006）逐字對 EN。

事實抽查（writer receipt 5 項抽 4 項＋bonus）：

- `security-audit` job：`.github/workflows/build.yml:98`（`  security-audit:`）——宣稱 L98 命中。
- `tag-release` needs：job 在 build.yml:1211、`needs:` :1212、`- security-audit` :1223——宣稱 L1223 命中。
- `Create git tag` :1280／`Verify release tag` :1286（`Create draft GitHub release` :1295 在宣稱範圍 1280-1291 外，無溢判）——宣稱 L1280-1291 命中。
- Makefile：`check-docsrs` recipe 起行 :660（export DOCS_RS=1，target 定義 :662）、`check-features` :830——宣稱 L660/L830 命中。
- （bonus）三腳本存在，且 `bash scripts/ci/publish-cargo-crates.sh` 真跑調用在 build.yml:1622（:1158/:1161 為 `--check`/`--dry-run` preflight、`./scripts/package-version.sh` 在 :1258/:1284）；`CRATES_IO_MANUAL_PUBLISH_EXCEPTIONS` 由 build.yml:1783 注入、`previously_published` 在 scripts/ci/verify-published-registries.bash:483、`release_status: "manual_token_publish"` 與 `crates-manifest.json` 記錄行為見 scripts/ci/test-verify-published-registries-crates.bash:613/:618——:165/:167 宣稱全數有實體支撐。

🟡 :146「`build` workflow 由 `publish-cargo-crates` job 發布 Cargo crate。」——「由」把 job 標為施事後，主詞 `build` workflow 在表面讀法落入受事（「workflow 被 job 發布」）；EN 原文主詞是 workflow（"The `build` workflow publishes Cargo crates **from** the `publish-cargo-crates` job"）。語義可由上下文恢復，但句構傳導錯誤的主受事方向，應改「透過」（同段 :146 後句「該 job 透過 GitHub Actions OIDC」已有正確用法）。

🟢 :196 EN "attestation siblings" 譯為「證明（attestation）附檔」，「siblings」（各資產的兄弟證明檔）細節未顯；mermaid 節點（:50）保留原文 "Attestation siblings and cleanup" 可對照，語義損失輕微。

### 6. Signal/Noise Ratio ✅

- 增值訊號明確：導讀（流程總論定位：三分支／順序規則／tag 救回／雙版本號／檢查清單，與內文結構相符）、譯註 1（`RELEASES.md` 字面章節名保留理由）、譯註 2（sentence case 譯法先例）、譯註 3（深 import 檢查結論）、譯註 4-5（術語決策＋本次對帳新增詞彙）。
- 3 處 EN blockquote（:81、:355、:379）為 corpus 保留 EN 規範句慣例（與 dg-testing 報告所記同源），屬可接受冗餘。
- 表格與命令區塊為上游鏡像，是本頁功能（release 操作依據）必要內容；無填充段落。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟡 | 精準 | :146 | 「`build` workflow 由 `publish-cargo-crates` job 發布 Cargo crate」——「由」施事結構使主詞 workflow 表面落入受事，主受事方向與 EN 相反；應改「透過」 |
| 🟢 | 精準 | :140 | 表格英文值 `Rust crate` ≠ EN `Rust crates`（單複數） |
| 🟢 | 精準 | :196 | "attestation siblings" 譯「證明（attestation）附檔」，siblings 細節未顯（mermaid :50 保留原文可對照） |
| 🟢 | 自洽 | :438（譯註 4） | 術語清單漏列 registry→登錄表（B 類，頁內 5 處皆括注），反列頁內未出現的「回歸（regression）」 |
| 🟢 | 樣式 | :109-129 | 重複 `1.` 編號清單未如 family 先例（testing.md 譯註）加註說明，讀者可能誤判編號錯誤（EN 原樣鏡像，非錯誤） |

## 改善建議

1. :146「由」改「透過」：「`build` workflow 透過 `publish-cargo-crates` job 發布 Cargo crate。」——唯一 🟡，一行修正。
2. :140 表格值改 `Rust crates` 與 EN 逐字一致。
3. 可選：譯註 4 補列 registry、移除未出現的 regression；:196 可改「證明（attestation）兄弟檔（siblings）」之類顯化術語；:109-129 重複 `1.` 加一句慣例註記。

## 機械驗證證據

| 項 | 命令（節錄） | 結果 |
| --- | --- | --- |
| EN blob 宣稱 | `git hash-object docs/developer_guide/releases.md` | `951f5297b110398b80999a2925cc50fcfeab0fc7`（=頁首宣告，exit 0） |
| ref blob 一致 | `git rev-parse 55c0e82053:docs/developer_guide/releases.md` | 同上 blob；`git cat-file -t 55c0e82053` → commit |
| EN 工作樹乾淨 | `git status --porcelain -- docs/developer_guide/releases.md` | 無輸出（exit 0） |
| Fenced blocks | Python 抽取 17+17 fence 逐 block byte diff | `ALL_IDENTICAL=True`（mermaid 37 行、bash 1/2/2 行、markdown 13 塊） |
| Inline code spans | Python 剝 fence 後 multiset 對比 | EN 52 unique/83 total；缺漏 NONE；ZH +11 全歸因頁首/導讀/譯註 |
| 殘留掃描 | `rg "BitMEX\|behaviour\|一旦 repo"` 於 ZH 頁 | 0 命中（exit 1） |
| 標題結構 | `rg '^#{1,4} '` 兩檔 | 各 13 H2＋11 H3（+ZH 包裝 導讀/正文/譯註），一一同序 |
| `:::` directive | `rg '^:::'` 兩檔 | 皆 0 命中 |
| 對外 URL | `rg "https?://"` 於 ZH 頁 | 0 命中 |
| 事實抽查 | `rg` 於 build.yml/Makefile/scripts | security-audit=build.yml:98；tag-release needs -security-audit=build.yml:1223；Create/Verify git tag=build.yml:1280/:1286；check-docsrs=Makefile:660、check-features=Makefile:830；publish-cargo-crates.sh 真跑=build.yml:1622；CRATES_IO_MANUAL_PUBLISH_EXCEPTIONS=build.yml:1783；previously_published=verify-published-registries.bash:483 |
| 連結/腳本/workflow 存在 | `ls` 13 項 | 全部存在（清單見「自包含」節） |

_檢查層級：L1 靜態全文＋機械字串比對＋repo 實體抽查；產出時間：2026-10-18；檢查範圍：單檔內部一致性＋與 EN 之結構／逐字對照（flash 層）。READ-ONLY 檢查：本報告為唯一寫入產物，未修改任何頁面/glossary/README。_
