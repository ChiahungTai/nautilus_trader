# Receipt：developer_guide/environment_setup.md 對帳（W2a 批次四）

- 目標頁：`ai-analysis/docs-zh/developer_guide/environment_setup.md`（EN `docs/developer_guide/environment_setup.md`）
- 對齊基準：`4a842ceb46` → `55c0e82053`（EN blob `cb765901a57bd4c28c64408c6f40f50fd622c950`，已寫入檔頭）
- drift：213+/87−（497 行 diff）；EN 由 569 行增至 758 行，zh 由 569 行增至 674 行
- 頁域重點：環境建制——`python/.venv` 遷移（root `.venv` 廢止）、雙層工具目錄（`.nautilus-engineering/tools.toml` shared ＋ 本地 `tools.toml`）、新增 Cargo cooldown 閘門（gate）整節
- 處置原則：命令列與 code block 逐字核對（機械比對 39/39 block 逐字一致）；工具鏈敘述變更依工單從寧認 C

## 逐節分類→處置表

| 節 | 分類 | 處置 |
|----|------|------|
| 正文開頭（Rust 段＋Cap'n Proto 段） | C | Rust 敘述改寫（「使用越來越多 Rust」→「原始碼建置與 Rust crates 需要 Rust」）；Cap'n Proto 定義源 `tools.toml`（repo 根目錄）→ `.nautilus-engineering/tools.toml`；URL `capnproto.org/`→`capnproto.org`（照 EN 去尾斜線） |
| 快速設置腳本 | A | `source python/.venv/bin/activate`＋`PYO3_PYTHON="$PWD/python/.venv/bin/python"` 兩處路徑 |
| §1 安裝依賴 | A | 「根目錄 `.venv`」→「`python/.venv`」 |
| §2 安裝開發工具（清單） | C | 工具清單整段重譯：改兩層分組——共享 Cargo CLI（`.nautilus-engineering/tools.toml`：audit/deny/edit/llvm-cov/nextest/vet）＋NautilusTrader Cargo CLI（`Cargo.toml`：codspeed/fuzz/hawk/machete/cbindgen/flamegraph/lychee）＋`tools.toml` 的 `tokei`；uv 改「共享的釘選版本」；Cap'n Proto 釘選位置改 `.nautilus-engineering/tools.toml` |
| §2 docs.rs nightly 段 | B | 新增段：dated nightly 安裝命令 `rustup toolchain install "$(bash scripts/tool-version.sh nightly)" --profile minimal`（注意釘選在**本地** `tools.toml`，與共享目錄區分） |
| §2 單一真相來源節 | C | 開頭句反轉重譯（unless→if exists, do not copy）＋EN 引句同步；表格新增 `.nautilus-engineering/tools.toml` 列、`tools.toml` 定義改「NautilusTrader 專屬」；外部工具段改「共享工具目錄（shared catalog）＋本地目錄保留 docs.rs nightly／Miri／`pypi-attestations`」 |
| §3 Git hooks | A | 僅 EN 連字號正規化（commit‑message→commit-message），譯文無對應差異，no-op |
| §4 配置環境變數 | C | 整節重譯：新增 `python/.venv` 佈局說明＋uv 預設專案環境連結、`--project python` 指引；新增 `:::warning`（舊 root `.venv` 遷移：移除 `UV_PROJECT_ENVIRONMENT`、改 `PYO3_PYTHON` 指向）；bash block 加 tab 標籤＋路徑更新；新增 Fish code block（`set -gx`／`activate.fish`）逐字核 |
| 依賴管理（三設定 bullet） | C | `required-version` 釘選源改 `.nautilus-engineering/tools.toml`；`exclude-newer` 三形式改子 bullet list；`no-build-package` 拆兩段；語義事實不變、結構重排＋路徑變更 |
| 繞過冷卻期（cooldown） | C | 語氣 must→can（「必須立即拉入」→「可能需要立即更新…此時先審查」）；段落一分為二 |
| 更新 uv | C | 改 5 步編號清單；`[uv].version` 改隸 Nautilus Engineering＋「同步共享工具目錄（shared catalog）」步驟 |
| Rust 依賴冷卻期（cooldown） | B（全新大節，EN 約 60 行） | 全文翻譯：五個執行時點（建置/pre-commit/CI/按需/依賴更新）、`--locked`、`[workspace.metadata.cooldown.allow]`＋cargo-vet audit 雙條件、`.supply-chain/crate-dates.json` 離線信任、`trusted-base = "origin/develop"` 三情境 bullet、`--update-db` 校正、`.cargo-cooldown.json` 快取失效規則、閘門（gate）限制、繞過 Make 的風險段 |
| Builds 開頭 | A | root `.venv`→`python/.venv` |
| 拉取變更後刷新 | C | 表格：`make sync` 列產物改 `python/.venv`、Cap'n Proto 列改「共享目錄」；`source python/.venv/bin/activate`；新增 Fish 啟用段（`activate.fish`、啟用不刷新 `PYO3_PYTHON`） |
| Cap'n Proto 節 | C | 定義源兩處改 `.nautilus-engineering/tools.toml`／「共享目錄」；URL 去尾斜線 |
| 更快的建置（cranelift） | 無 diff | 零改動（diff patch block 機械比對通過） |
| 服務 | A | 僅連字號正規化，no-op |
| Nautilus CLI 節 | A | 連字號正規化 ×2，no-op |
| 資料庫命令 | A＋B | 連字號 no-op；新增 `nautilus database assign-account` 段（trader 範圍快取（trader-scoped caching）前持久化的帳戶事件指派＋SIM-001/TRADER-001 命令範例） |
| Rust analyzer 設定 | A | `python/.venv`；placeholder `<path-to-your-virtual-environment>/.venv`→`<path-to-nautilus-trader>/python/.venv` ×6（JSON ×3＋lua ×3） |
| 導讀／譯註（zh 自有） | — | 導讀同步（雙層 manifest、Fish、cooldown 閘門（gate）、`python/.venv`）；譯註 1 manifest 清單加 `.nautilus-engineering/tools.toml`；新增譯註 5（venv 遷移＋雙層目錄）、譯註 6（Cargo cooldown vs uv exclude-newer 兩機制對比） |

分類統計：A 機械 8 節（其中 4 節 no-op：純 EN 連字號正規化）｜B 新增 3 段（docs.rs nightly、Rust cooldown 整節、assign-account）｜C 整節重譯 9 節。

## C 類重譯要點（每節最易錯三件事）

1. **§2 工具清單**：共享與專屬清單**不可交錯**（`cargo-edit`/`cargo-llvm-cov`/`cargo-nextest` 已自 `Cargo.toml` 移到 shared；`cargo-codspeed`/`cargo-hawk`/`cbindgen`/`tokei` 是新的專屬工具）；`tokei` 是唯一釘在**本地** `tools.toml` 的 cargo CLI；uv 描述從「`tools.toml` 釘選的專案版本」改「共享的釘選版本」。
2. **單一真相來源**：表格 `tools.toml` 的定義從「無原生 manifest 的外部 CLI」變「NautilusTrader 專屬」——同一檔案語義變更，逐字套舊譯會錯；「shared catalog」與「local catalog」是相對概念；開頭句是 if-exists-do-not-copy（正面表述），不是 unless（否定表述）。
3. **§4 環境變數**：`PYO3_PYTHON` 指向 `python/.venv/bin/python`（root 前綴消失）；warning 兩個修正動作是「移除」與「改指向」（不是刪除變數）；Fish block 的 `LD_LIBRARY_PATH` 用 `string match -v` 模擬 bash 的 `${VAR:+:$VAR}` 條件附加——不可「翻譯」成 bash 語法。
4. **Rust cooldown 節（B 但高風險）**：「fail closed」譯「失敗封閉（fail closed）」（B 表每次括注）；「trusted base」＝信任基底；`trusted-base` 三 bullet 是 clone 無 origin/develop、shallow checkout、full-history 三種情境的**不同行為**（失敗/信任記錄/對照驗證）；「Gate limits」段的否定三連（不證明舊版安全/不 sandbox/不審查 Git 與路徑依賴）不可漏譯任何一項。
5. **拉取後刷新**：表格 Cap'n Proto 列的輸入從「`tools.toml` 中的版本」變「共享目錄中的版本」（命令不變）；Fish 段強調「啟用不等於刷新環境變數」。
6. **繞過冷卻期**：must→can 語氣變更要跟（「可能需要」），否則誤導為強制流程。

## 新術語待辦（glossary 未收，首現已括注）

- shared catalog → 共享工具目錄（shared catalog）——`.nautilus-engineering/tools.toml` 的概念名，本頁出現 3 次（首現括注）；建議 glossary 收錄時考慮與 data catalog 的「資料目錄」區分語境註記
- trusted base → 信任基底（trusted base）——cargo cooldown 的 `trusted-base = "origin/develop"` 設定，首現括注
- trader-scoped caching → 以 trader 為範圍的快取（trader-scoped caching）——首現括注（corpus 既有慣例「以 X 為範圍」）
- backdated → 回填日期（backdated）——首現括注

## 待分流清單

無（EN 本頁無內容移往他頁；「更快的建置」cranelift 節未動）。

## 未涵蓋變更＝零聲明

`git diff 4a842ceb46..55c0e82053 -- docs/developer_guide/environment_setup.md` 的全部 hunks 皆已分類處置（上表 22 列）；無遺漏 hunk。連字號正規化 hunks（PostgreSQL-backed、repository-dependent、x86-64、command-line、commit-message）屬 A 類 no-op——譯文為中文，無對應非斷行連字號文字。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0：`[OK] link_check: 1794 link(s) all resolve`（corpus 全綠）
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit 1，**本頁 0 findings（硬要求達成）**；corpus 剩餘 findings 均在並行變更中的他頁（見下節），非本頁
- 機械補充驗證（本工單自加）：code block 逐字比對 EN/ZH → 39/39 blocks identical；heading 骨架比對 → 21/21 對齊（層級一致）；殘留掃描（`repo 根目錄的 tools.toml`／`使用越來越多`／`path-to-your-virtual-environment`）→ 零命中
- 未跑 `--drift --en-ref`（dirty tree fail-closed，依模板禁跑；commit 後由主 session 統一驗）

## 並行變更聲明

工作期間 `ai-analysis/docs-zh/` 下另有 4 檔被其他 worker 修改中（git status 所見）：`concepts/event_sourcing.md`、`concepts/greeks.md`、`concepts/message_bus.md`、`concepts/portfolio.md`（本工單僅改 `developer_guide/environment_setup.md` 與本 receipt）。term_gate 兩輆跑訪之間 corpus findings 由 3 個變 2 個（message_bus 兩個 findings 消失、event_sourcing 出現「對帳」（reconciliation）新 finding）——為並行 worker 活躍寫入之直接證據；gate 計數差異全數歸因他頁，非本頁。
