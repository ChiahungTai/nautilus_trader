# consistency 六維單檔檢查：developer_guide/environment_setup.md

- ZH 頁：`ai-analysis/docs-zh/developer_guide/environment_setup.md`（663 行，全文完整讀取，非僅 diff）
- EN 對照：`docs/developer_guide/environment_setup.md`（758 行）
- 對齊基準：檔頭 `55c0e82053`／EN blob `cb765901a57bd4c28c64408c6f40f50fd622c950`
- 檢查日期：2026-10-17 · 聚焦 W2a（批次四對帳，工作樹 diff 140+/45−，receipt `receipts/dg-environment-setup.md`）後的四個風險面：`python/.venv` 遷移殘留、雙層工具釘選清單、Rust cooldown 新節（含 uv 繞過 must→can 語義）、命令列/版本號逐字

## 總評

**95 / 100 — Gate PASS（0 🔴 / 1 🟡 / 2 🟢）**

W2a 對帳品質高：21 個本體標題與 EN 逐位一一映射零跳級；39 個 fenced code block 與 EN byte-identical（機械 cmp 零差異，獨立重現 receipt 宣稱）；EN 137 個唯一反引號 token 零缺漏（ZH 僅多 3 個，2 個在檔頭、1 個在譯註）；tab 標籤 10/10 逐字相同；blob 宣稱三方實算吻合（worktree＝55c0e82053＝HEAD 零 drift）。四個風險面全部通過獨立複核：(1) root `.venv` 遷移零殘留——26 處 `.venv` 全數歸類，root 前綴僅出現於遷移清理語境（導讀／warning／譯註），所有可操作命令都是 `python/.venv`；(2) 雙層釘選清單與兩份 manifest 逐項機械吻合——shared `.nautilus-engineering/tools.toml` 的 cargo-* 恰六個、`Cargo.toml [workspace.metadata.tools]` 恰七個、`tokei` 在本地 `tools.toml`，頁內四處敘述（§2 bullet／SSOT 表／L153／譯註 5）互不交錯；(3) Rust cooldown 新節的機制宣稱全部在碼內實證（pre-commit hook id 與觸發檔案 regex、快取路徑 `CARGO_TARGET_DIR`、Make 編譯 target 的 `--locked`、`--update-db` 旗標、`[workspace.metadata.cooldown]` 與 `allow` 區段、`trusted-base` 設定），uv 繞過節 must→can 語義正確落地（「可能需要…此時先審查」，無「必須立即」殘留）；(4) 版本紀律完整——頁面零 manifest 版本號複製，「uv 0.11.8+」照 EN 保留為能力下限宣稱，與 dg/rust.md 成稿的命令面（`make update-uv`→`.nautilus-engineering/tools.toml`）一致。唯一 🟡 是譯註 2 的事實宣稱已被 manifest 演進證偽：`python/pyproject.toml:74` 自 2e0da04735（2026-10-05，對齊基準的祖先）起就有 `exclude-newer-package = { ruff = ... }`，「看不到任何持久覆寫」不成立；屬註解層單句可修，正文鏡像無誤。

## 0. 對齊宣稱機械驗證（前置）

- `git hash-object docs/developer_guide/environment_setup.md` = `cb765901a57bd4c28c64408c6f40f50fd622c950`，等於檔頭宣稱，且等於 `git rev-parse 55c0e82053:docs/developer_guide/environment_setup.md` 與 `HEAD:` 同路徑——工作樹 EN、對齊 commit、HEAD 三方零 drift。
- W2a 變更在工作樹未 commit（140+/45−）；receipt 的逐節處置表 22 列與「未涵蓋變更＝零」聲明在案。
- code block 逐字比對（awk 抽取＋cmp）：39/39 identical，獨立重現 receipt「39/39」宣稱。
- token 比對（`comm`）：EN 137 個唯一反引號 token 全數存在於 ZH；ZH 多 3 個＝`55c0e82053`、blob hash（檔頭）＋`exclude-newer-package`（譯註 2，見 🟡-1）。
- 工作流標記殘留掃描（TODO/FIXME/W2a/W0/待補/待裁決）：零命中。

## 六維小節

### 1. 自洽性（9/10）⚠️

術語機械計數全綠：`冷卻期（cooldown）`11/11 帶括注；`閘門（gate）`5 處語義一致；`共享工具目錄（shared catalog）`首現 L153 括注、L285/L662 重現同詞；`信任基底（trusted base）`首現 L306 括注；`失敗封閉（fail closed）`（L304）、`回填日期（backdated）`（L306）、`以 trader 為範圍的快取（trader-scoped caching）`（L573）首現括注全部到位，與 receipt「新術語待辦」4 詞清單吻合。

must→can 語義（本檔風險面 3 之一，receipt C 類要點 6）：L260「安全修補或關鍵 bug 修復**可能**需要立即更新。此時**先審查**該發布，再針對該次 lock 操作覆寫 `exclude-newer`」與 EN "can need an immediate update. For this case, review the release. Override `exclude-newer`" 逐句同構；全頁「必須」僅 2 處（L23 對應 EN *must* compile、L256 對應 EN must be built），無舊「必須立即拉入」語義殘留。

一個 🟡：譯註 2 宣稱「`python/pyproject.toml` 中看不到任何 `exclude-newer-package` 持久覆寫是刻意的」——與 manifest 事實矛盾，詳問題清單 🟡-1。

### 2. 矛盾性（10/10）

重點規則面逐項交叉複核，未發現頁內矛盾：

- **venv 遷移（風險面 1）**：26 處 `.venv` 全數歸類——root 前綴僅 4 處（L8 導讀、L189/L192 warning 兩個修正動作、L662 譯註 5），全部是遷移清理語境（描述要移除/改指向什麼），無任何可操作命令指向 root `.venv`；L184 的佈局說明與 uv 官方預設（`.venv` 在 project root＝`python/`）一致。
- **雙層釘選（風險面 2）**：§2 安裝清單（L107-111）、SSOT 表（L143-151）、目錄敘述（L153）、譯註 5（L662）四處對「哪個工具釘在哪層」的敘述互相一致，且與兩份 manifest 實際內容逐項吻合（見 §5）；`cargo-edit`/`cargo-llvm-cov`/`cargo-nextest` 在 shared、`tokei` 在本地——無交錯、無重複列。
- **uv cooldown vs Rust cooldown**：兩節（L242-278、L290-320）邊界互斥（Python `python/uv.lock` vs Cargo `Cargo.lock`），譯註 6 的兩機制對比與兩節內文一致；「繞過冷卻期」的政策宣稱（L260 不要持久覆寫）與「閘門限制」否定三連（L318：不證明舊版安全／不 sandbox build script／不審查 Git 與本地路徑依賴）完整不漏項。
- **trusted-base 三情境**（L308-310：無 origin/develop 失敗／淺層信任記錄／完整歷史對照驗證）與 L306 設定敘述、L312 資料庫校正、L316 快取失效規則無衝突。
- **快速設置腳本 vs 分節**：腳本與 §1-4 及建置節的命令逐字一致（code block 比對覆蓋）。

### 3. 順序（10/10）

ZH 24 個標題 = EN 21 個本體標題（1 H1＋8 H2＋10 H3＋2 H4）＋導讀／正文／譯註 3 個 overlay 節（corpus 慣例）。21 個本體標題與 EN 逐位一一映射、層級一致零跳級；新增的 `### Rust 依賴冷卻期（cooldown）`（L290）位於「更新 uv」與「建置」之間、`### 繞過冷卻期（cooldown）`（L258）與 `### 更新 uv`（L280）的相對位置全部同 EN。code block 內 `#` 開頭的 bash 註解（rg 誤報為標題）兩側各 3 處等量、位於 block 內。tab 標籤 10/10 逐字相同（Ubuntu／macOS／Bash-Zsh／Fish／Script／Homebrew／source／Chocolatey／VSCode／AstroLSP）。

### 4. 自包含（10/10）

全部引用點逐項實查存在：

- **檔案路徑（24 個全在）**：manifest 層——`rust-toolchain.toml`、`Cargo.toml`/`Cargo.lock`、`python/pyproject.toml`、`python/uv.lock`、`.nautilus-engineering/tools.toml`、`tools.toml`、`.pre-commit-config.yaml`；scripts——`install-capnp.sh`、`tool-version.sh`、`cargo-tool-version.sh`、`uv-version.sh`、`check-no-build-packages.sh`、`check-cargo-cooldown.sh`；`.supply-chain/crate-dates.json`、`.docker/docker-compose.yml`、`crates/cli`、`schema/sql`；跨頁——`docs/getting_started/installation.md`、`docs/developer_guide/shell.md`、`docs/developer_guide/rust.md`；corpus 導航——`ai-analysis/glossary.md`、`ai-analysis/README.md`（:198 追蹤表列本頁 ✅）、`developer_guide/index.md:26`。
- **make target（頁面提及 18 個全在）**：`sync`（Makefile:304）、`install-debug`（:321）、`install-tools`（:595）、`outdated`（:566）、`format`（:428）、`pre-commit`（:433）、`build`（:326）、`build-debug`（:331）、`install-cli`（:1451）、`init-services`（:1371）、`start-services`（:1379）、`stop-services`（:1387）、`purge-services`（:1392）、`cargo-test`（:961）、`cargo-test-extras`（:972）、`check-cargo-cooldown`（:729）、`cargo-update`（:733）、`update-uv`（:586）。
- **跨檔錨點（全存在）**：`rust.md#generated-python-artifacts`（EN rust.md:767）、`shell.md#define-the-portability-target`（EN shell.md:63 `## Define the portability target`）、`installation.md#from-source`（:201）；本頁 EN 自引用錨點 `#capn-proto`（EN :442）、`#nautilus-cli-developer-guide`（:588）、`#4-configure-environment-variables`（:189）、`#rust-analyzer-settings`（:685）。

### 5. 內容精準度（10/10）

- **code block 逐字**：39/39 以 `cmp` 零差異——含快速設置大腳本（`python/.venv` 兩處路徑）、Fish block（`string match -v` 模擬 bash 條件附加）、四個 `uv lock --exclude-newer(-package)` 覆寫範例、cranelift diff patch、dotenv 範例。
- **token 逐字**：EN 137 個唯一反引號 token `comm -23` 零輸出。
- **blob 宣稱**：三方實算吻合（見 §0）。
- **版本紀律（風險面 4）**：頁面零 manifest 版本號複製；「uv 0.11.8+」×2（L253、L658）照 EN 保留為 exclude-newer-span 功能的能力下限宣稱＋譯註 1「不要從譯文複製版本號」回指；與 dg/rust.md 成稿對照——rust.md:635（`required-version` 定義 minor 系列、`make update-uv` 裝 `.nautilus-engineering/tools.toml` 精確版本）與本頁 L111/L246/L282-288 同一事實三方一致，rust.md 無 uv 版本字串可衝突；shared uv 釘選（0.12.24）與 `python/pyproject.toml` `required-version = ">=0.12,<0.13"` 與 `.pre-commit-config.yaml` rev（0.12.24，註解明言須與 shared toml 一致）三處互證。
- **cooldown 機制宣稱碼內驗證**：`.pre-commit-config.yaml:454-466` hook id `cargo-cooldown`、觸發檔案 regex（`Cargo.(lock|toml)`、`.supply-chain/crate-dates.json`、`scripts/check-cargo-cooldown.sh`）與 L297 逐項對應；hook entry `--cache "${CARGO_TARGET_DIR:-target}/.cargo-cooldown.json"` 與 L314「未設定時 hook 用 repo 根目錄 `target/`」吻合；Make 編譯 target 傳 `--locked`（`build`/`build-debug`/`build-wheel` 經 maturin `--locked`、clippy 系列 `--locked`、`install-cli` recipe `cargo install --path crates/cli --bin nautilus --locked --force`＝L514 宣稱）支撐 L302；`scripts/check-cargo-cooldown.sh:136` 支援 `--update-db` 支撐 L312；`Cargo.toml:418-424` 有 `[workspace.metadata.cooldown]`（`trusted-base = "origin/develop"`）與 `[workspace.metadata.cooldown.allow]`（ibapi/rustls 條目）支撐 L292/L304/L306；「每個能編譯 Rust 的 Make target 都依賴 `check-cargo-cooldown`」由 Makefile 依賴邊實證（install/install-debug/build/build-debug/build-wheel/py-stubs/pre-commit/check-code*/clippy*/docs*/cargo-test*/install-cli 全掛）。
- **雙層清單 manifest 實證（風險面 2）**：shared `.nautilus-engineering/tools.toml` 的 cargo-* 條目恰為六個（cargo-audit/cargo-deny/cargo-edit/cargo-llvm-cov/cargo-nextest/cargo-vet）＝L107；`Cargo.toml [workspace.metadata.tools]`（:403-410）恰為七個（cargo-codspeed/cargo-fuzz/cargo-hawk/cargo-machete/cbindgen/flamegraph/lychee）＝L108；`tokei` 在本地 `tools.toml`（:26）＝L109；`prek`/`osv-scanner`/`uv`/`capnp`/`pip-audit` 在 shared＝L110/L111/L153。

### 6. Signal/Noise Ratio（9/10）

翻譯 corpus 以 EN 全量對齊為約定，S-N 以「無自增生內容」衡量：正文零 TODO／工作流標記殘留；所有偏離 EN 之處（3 個 overlay 節、4 處 EN 引言 blockquote）集中於導讀與譯註可審計。overlay 層的高信噪比補充到位：譯註 5（venv 遷移清理對策）、譯註 6（Cargo cooldown vs uv exclude-newer 兩機制分工——本頁最易混淆點）、譯註 1（版本單一源紀律）。扣分點：譯註 2 的事實宣稱已被 manifest 證偽（🟡-1，noise 且誤導）；譯註 4「依序對應」措辭鬆散（🟢-2）。

## 問題清單

**🔴（0）**——無。

**🟡-1 譯註 2「看不到任何 `exclude-newer-package` 持久覆寫」與 manifest 事實矛盾（註解層）**
- 位置：`ai-analysis/docs-zh/developer_guide/environment_setup.md:659`。
- 證據：`python/pyproject.toml:74` 有 `exclude-newer-package = { ruff = "2026-10-01T19:00:00Z" }`——由 commit `2e0da04735`（2026-10-05）引入，是對齊基準 `55c0e82053`（2026-10-15）的祖先（`git merge-base --is-ancestor` 通過），即 W2a 對帳當下已存在；HEAD 同狀態。ZH 額外 token `exclude-newer-package`（EN 無此裸 token）即由此條譯註引入。
- 影響：讀者以 `rg exclude-newer-package python/pyproject.toml` 即證偽，削弱譯註層可信度。注意該筆 ruff 釘選語義上是「截止日早於 7 天滾動窗」＝拉長冷卻而非繞過，與「緊急繞過只用 CLI 旗標」不衝突，但現行「看不到任何」的措辭容不下它。
- 建議修法：改寫為承認例外的版本，例如：「`python/pyproject.toml` 僅有的套件範圍釘選是 ruff 的較早截止日（拉長該套件冷卻、非繞過）；緊急繞過的套件範圍覆寫只用 CLI 旗標一次性傳入，不落進 manifest」。
- 註：EN 正文同節只說 "Do not add persistent package overrides"（政策宣稱，未宣稱不存在），ZH 正文鏡像無誤；EN↔manifest 的張力屬 upstream 議題非本頁責任。pre-W2a 的 HEAD 版本已含此句（W2a 未觸譯註 2，屬頁面既有殘留）。

**🟢-1 本地 `tools.toml` 的 `socket-cli`（1.5.0）未在任何清單出現**
- L153 與譯註 5 列舉本地釘選為 docs.rs nightly／Miri／`pypi-attestations`（＋`tokei`），未含 `socket-cli`；EN 原文同樣未列（EN 對齊優先，非翻譯錯誤）。記錄備查：日後若擴充雙層目錄敘述或 upstream 補列，需同步。

**🟢-2 譯註 4「依序對應第 1-4 節」順序措辭鬆散**
- 腳本後半實際順序是 §2（install-tools／capnp）→§1（sync）→§4（環境變數）→§3（prek install）→建置（build-debug，在 §1-4 之外）；「等價」宣稱正確、「依序」不準確。可選修法：刪「依序」二字。

## 建議

1.（🟡-1，優先）修譯註 2 單句改寫——可併入下次碰此頁的工單，不必專開。
2.（🟢-2，可選）譯註 4 刪「依序」。
3.（🟢-1）`socket-cli` 僅記錄備查，現狀（EN 鏡像）可安全運作。
4. 無需回改正文：venv 殘留／雙層清單／cooldown 自洽＋must→can／逐字四個風險面全部通過獨立複核。
