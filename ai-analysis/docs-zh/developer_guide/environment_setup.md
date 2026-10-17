# 環境設定（Environment Setup）

> 原文：[docs/developer_guide/environment_setup.md](../../../docs/developer_guide/environment_setup.md) · 最後對齊 `55c0e82053` · EN blob: `cb765901a57bd4c28c64408c6f40f50fd622c950`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 開發環境的建立指南：從平台工具與 rustup／uv／prek／Cap'n Proto 等釘選工具鏈，到 `make sync`／`make build-debug` 等 Makefile target、PyO3 相關環境變數（含 Fish shell 版本）、Docker 開發服務（PostgreSQL／Redis／pgAdmin）、Nautilus CLI、Rust 依賴冷卻期（cooldown）閘門（gate），以及 rust-analyzer 的 IDE 設定。核心紀律是所有開發工具版本都由 repo manifest 釘選（`Cargo.toml`、`python/pyproject.toml`、共享的 `.nautilus-engineering/tools.toml` 與本地 `tools.toml` 為版本的單一真相來源（single source of truth）），確保貢獻者與 CI 執行完全相同的版本；uv 管理的環境位於 `python/.venv`（不再是 repo 根目錄 `.venv`）。對 rust-study 軌道而言，這是開工前的環境頁——`make build-debug` 能起來，後續 indicator → strategy → catalog → adapter 的練習才有底座。

## 正文

使用具備當前 Rust 與 Python 語言支援的編輯器，如 PyCharm 或 Visual Studio Code。

[uv](https://docs.astral.sh/uv) 是管理所有 Python 虛擬環境與依賴的首選工具。

[prek](https://github.com/j178/prek) 用於在 commit 時自動執行各種 pre-commit 檢查、自動格式化工具與 lint 工具。

原始碼建置與 Rust crates 需要 [Rust](https://www.rust-lang.org)（[安裝指南](https://www.rust-lang.org/tools/install)）。

序列化 schema 編譯需要 [Cap'n Proto](https://capnproto.org)。所需版本定義在 `.nautilus-engineering/tools.toml`。Ubuntu 的預設套件通常太舊，可能需要從原始碼安裝（見下方）。

:::info
NautilusTrader *必須*能在 **Linux、macOS 與 Windows** 上編譯並執行。請謹記可移植性：程式碼中使用 `std::path::Path`，腳本則遵循 [shell 可移植性政策](../../../docs/developer_guide/shell.md#define-the-portability-target)。
:::

> NautilusTrader *must* compile and run on **Linux, macOS, and Windows**. Please keep portability in mind: use `std::path::Path` in code and follow the shell portability policy for scripts.

## 設置

以下步驟適用於 UNIX 類系統，只需完成一次。

### 快速設置

把這段當作新 Linux 或 macOS 開發機的精簡設置路徑。下方各詳細小節會解釋每個步驟並涵蓋替代方案。

先安裝平台工具：

```bash tab="Ubuntu"
sudo apt-get update
sudo apt-get install -y build-essential clang lld curl git make pkg-config
```

```bash tab="macOS"
xcode-select --install
```

然後 clone repository 並安裝釘選的專案工具：

```bash
git clone --branch develop https://github.com/nautechsystems/nautilus_trader
cd nautilus_trader

curl https://sh.rustup.rs -sSf | sh
source "$HOME/.cargo/env"

curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

cargo install cargo-binstall --locked
make install-tools
./scripts/install-capnp.sh

make sync
source python/.venv/bin/activate

export PYO3_PYTHON="$PWD/python/.venv/bin/python"

if [ "$(uname -s)" = "Linux" ]; then
  PYTHON_LIB_DIR="$("$PYO3_PYTHON" -c 'import sysconfig; print(sysconfig.get_config_var("LIBDIR"))')"
  export LD_LIBRARY_PATH="$PYTHON_LIB_DIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi

export PYTHONHOME="$("$PYO3_PYTHON" -c 'import sys; print(sys.base_prefix)')"

prek install
make build-debug
```

Windows 使用者應遵循[安裝指南](../../../docs/getting_started/installation.md#from-source)中的原始碼安裝步驟，然後使用本指南中對應的命令。

### 1. 安裝依賴

遵循[安裝指南](../../../docs/getting_started/installation.md)，然後從 repo 根目錄同步開發與測試依賴：

```bash
make sync
```

若經常開發，將套件的 debug build 安裝進 `python/.venv`：

```bash
make install-debug
```

### 2. 安裝開發工具

NautilusTrader 把每個開發工具都釘選版本，讓所有貢獻者與 CI 執行相同版本。單一 Makefile target 即可安裝整套：

```bash
make install-tools
```

> NautilusTrader pins every development tool so that all contributors and CI run identical versions.

這會安裝：

- **共享 Cargo CLI**，釘選在 `.nautilus-engineering/tools.toml`：`cargo-audit`、`cargo-deny`、`cargo-edit`、`cargo-llvm-cov`、`cargo-nextest` 與 `cargo-vet`。
- **NautilusTrader 專屬 Cargo CLI**，釘選在 `Cargo.toml` 的 `[workspace.metadata.tools]`：`cargo-codspeed`、`cargo-fuzz`、`cargo-hawk`、`cargo-machete`、`cbindgen`、`flamegraph` 與 `lychee`。
- **NautilusTrader 專屬 Cargo CLI**，釘選在 `tools.toml`：`tokei`（行數統計器）。
- **預建 binary**，釘選在 `.nautilus-engineering/tools.toml`：`prek`（pre-commit runner）與 `osv-scanner`（漏洞掃描器）。
- **uv**，安裝在共享的釘選版本。支援的本地 uv minor 系列定義在 `python/pyproject.toml`。

Cap'n Proto 也釘選在 `.nautilus-engineering/tools.toml`，但需另行安裝；見下方 [Cap'n Proto](../../../docs/developer_guide/environment_setup.md#capn-proto) 一節。

fuzz target 在執行時還需要 Rust nightly 工具鏈，因為 `cargo-fuzz` 使用 `libfuzzer-sys` 與不穩定的編譯器旗標：

```bash
rustup toolchain install nightly
```

docs.rs 相容性檢查使用 `tools.toml` 釘選的指定日期 nightly：

```bash
rustup toolchain install "$(bash scripts/tool-version.sh nightly)" --profile minimal
```

#### 一次性前置：cargo-binstall

`make install-tools` 使用 [`cargo-binstall`](https://github.com/cargo-bins/cargo-binstall) 以預建 binary 形式取得 `prek`，而不是從原始碼編譯。每台機器只需安裝一次 `cargo-binstall`：

```bash
cargo install cargo-binstall --locked
```

這是一次性步驟。後續執行 `make install-tools` 會重用已安裝的 `cargo-binstall`。

#### 版本的單一真相來源（single source of truth）

Repository manifest 是依賴與工具版本的權威來源。只要存在以 manifest 為後盾的版本號讀取方式，就不要把當前版本號複製進文檔、runner image 或腳本。

> The repository manifests are the canonical source for dependency and tool versions. If a manifest-backed way to read current version numbers exists, do not copy them into docs, runner images, or scripts.

| 來源檔案或區段                             | 定義                                        |
| ------------------------------------------ | ------------------------------------------- |
| `rust-toolchain.toml`                      | Rust 工具鏈。                               |
| `Cargo.toml` 與 `Cargo.lock`               | Rust workspace 依賴與精確解析結果。         |
| `Cargo.toml` `[workspace.metadata.tools]`  | NautilusTrader 專屬的 Cargo 工具。          |
| `python/pyproject.toml`                    | Python 依賴與支援的 Python 及 uv 範圍。     |
| `python/uv.lock`                           | 精確的 Python 依賴解析。                    |
| `.nautilus-engineering/tools.toml`         | 共享的工程工具。                            |
| `tools.toml`                               | 無原生 manifest 的 NautilusTrader 專屬工具。 |

共享工具目錄（shared catalog）收錄 uv、`prek`、`pip-audit`、`osv-scanner`、Cap'n Proto 與常用 Cargo 工具。本地目錄保留 docs.rs nightly、Miri 工具鏈與 `pypi-attestations` 的釘選。

Makefile 透過 `scripts/cargo-tool-version.sh`、`scripts/tool-version.sh` 與 `scripts/uv-version.sh` 讀取這些版本，因此更動版本只需修改源頭檔案。要對照 crates.io 檢查釘選的 cargo 工具版本，執行：

```bash
make outdated
```

### 3. 設置 Git hook

設置檔案與 commit 訊息 hook，它們會在 commit 時自動執行：

```bash
prek install
```

拉取到已配置 hook 類型的變更後，重新執行 `prek install`。

開 pull request 之前，先在本地執行格式化與 lint 套件，讓 CI 第一次嘗試就通過：

```bash
make format
make pre-commit
```

確認 Rust 編譯器回報**零錯誤**——壞掉的建置會拖慢所有人。

> Make sure the Rust compiler reports **zero errors** -- broken builds slow everyone down.

### 4. 配置環境變數

NautilusTrader 將其 uv 管理的環境放在 `python/.venv`，與 `python/pyproject.toml` 相鄰。這遵循 [uv 的預設專案環境佈局](https://docs.astral.sh/uv/concepts/projects/layout/#the-project-environment)，也是 uv 與 Python 編輯器預期發現環境的位置。

直接的 uv 專案命令要從 `python/` 執行，或從 repo 根目錄傳入 `--project python`。Make target 與 CI 會自行選擇專案。

:::warning
若此 checkout 先前使用根目錄 `.venv`，請更新你的 shell 啟動檔與目前 shell。在執行 Make 或 uv 之前先完成這些變更：

- 移除任何 `UV_PROJECT_ENVIRONMENT` export。此覆寫的優先順序高於 uv 的專案探索。
- 將任何指向根目錄 `.venv/bin/python` 的 `PYO3_PYTHON` export 改為此 checkout 的 `python/.venv/bin/python`。

編輯啟動檔不會更新既有的 shell 或執行中的應用程式。請在每個 shell 重複這些 export，並重新啟動繼承了舊環境的應用程式。
:::

**Rust/PyO3 必要（Linux 與 macOS）**：

若 `uv` 在 Linux 或 macOS 上安裝了 Python，先執行 `make sync`，然後從 repo 根目錄設定以下環境變數：

使用適合你 shell 的命令。Bash 與 Zsh 使用 `export` 與 `activate`；Fish 使用 `set -gx` 與 `activate.fish`。Fish 腳本只能在 Fish 中 source。

```bash tab="Bash / Zsh"
# Set the Python executable path for PyO3
export PYO3_PYTHON="$PWD/python/.venv/bin/python"

# Linux only: Set the library path for the uv-managed Python runtime
PYTHON_LIB_DIR="$("$PYO3_PYTHON" -c 'import sysconfig; print(sysconfig.get_config_var("LIBDIR"))')"
export LD_LIBRARY_PATH="$PYTHON_LIB_DIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

# Set the Python home path (required for Rust tests)
export PYTHONHOME="$("$PYO3_PYTHON" -c 'import sys; print(sys.base_prefix)')"
```

```fish tab="Fish"
set -gx PYO3_PYTHON "$PWD/python/.venv/bin/python"

if test (uname -s) = Linux
    set -l python_lib_dir ("$PYO3_PYTHON" -c 'import sysconfig; print(sysconfig.get_config_var("LIBDIR"))')
    set -gx LD_LIBRARY_PATH "$python_lib_dir" (string match -v "" -- $LD_LIBRARY_PATH)
end

set -gx PYTHONHOME ("$PYO3_PYTHON" -c 'import sys; print(sys.base_prefix)')
```

:::note
`LD_LIBRARY_PATH` 的 export 僅適用 Linux，macOS 與 Windows 不需要。

- `PYO3_PYTHON` 告訴 PyO3 使用哪個 Python 直譯器，減少不必要的重新編譯。
- 以 `uv` 安裝的 Python 執行 `make cargo-test` 時需要 `PYTHONHOME`。沒有它，依賴 PyO3 的測試可能找不到 Python runtime。

:::

驗證環境配置正確：

```bash
python -c "import sys; print('Python:', sys.executable, sys.version)"
echo "PYO3_PYTHON: $PYO3_PYTHON"
echo "PYTHONHOME: $PYTHONHOME"
```

## 依賴管理

Python 依賴由 [uv](https://docs.astral.sh/uv) 管理。`python/pyproject.toml` 的 `[tool.uv]` 區段強制三項供應鏈安全設定：

- **`required-version`**：本地 uv 命令接受支援 minor 系列內的任意 patch 版本。若本地 uv 超出該範圍，`uv lock` 與 `uv sync` 會因版本不符而失敗。`.nautilus-engineering/tools.toml` 另行釘選 CI、Docker、pre-commit 與 `make update-uv` 使用的精確版本。stub 相關 target 經 `make sync` 執行，因此強制同一支援範圍；見[產生的 Python 產物](../../../docs/developer_guide/rust.md#generated-python-artifacts)。
- **`exclude-newer = "7 days"`**：`uv lock` 忽略最近 7 天內發布的套件版本。這讓社群有時間在套件進入 lockfile 前偵測並隔離被入侵的發布。此值接受以下形式：

  - RFC 3339 時間戳（`"2026-03-30T00:00:00Z"`）。
  - 友好期間（`"7 days"`、`"1 week"`、`"24 hours"`）。
  - ISO 8601 期間（`"P7D"`、`"P1W"`、`"PT24H"`）。

  uv 0.11.8+ 會把友好／ISO 形式以 `exclude-newer-span` 存進 `python/uv.lock`，並在該欄位旁發出一個哨兵值（sentinel）`exclude-newer` 時間戳以向下相容。`python/uv.lock` 使用該格式。
- **`no-build-package`**：`python/uv.lock` 中鎖定之所有第三方套件的明確清單。`uv` 拒絕從原始碼建置其中任何一個。正常運作下 uv 偏好 wheel，因此該設定形同 no-op。只有當清單中的套件停止為目標平台發布 wheel 時才會觸發——此時 `uv lock` 會失敗，而不是默默從 sdist 建置。

  本地 workspace 套件刻意不在清單中，因為它必須由 workspace 自己的 build backend 建置。該清單由 `scripts/check-no-build-packages.sh` 與 `python/uv.lock` 保持同步，該腳本也會在 lockfile 或 manifest 變更時作為 pre-commit hook 執行。

### 繞過冷卻期（cooldown）

安全修補或關鍵 bug 修復可能需要立即更新。此時先審查該發布，再針對該次 lock 操作覆寫 `exclude-newer`。優先使用套件範圍的覆寫，讓無關套件仍受 7 天預設約束。不要在 `python/pyproject.toml` 加入持久性的套件覆寫。

所有形式都接受時間戳、友好期間或 ISO 期間；套件覆寫額外接受 `false`，可讓單一套件完全豁免於冷卻期（cooldown）。

```bash
# Shorten the cooldown for a single package (friendly duration)
uv lock --project python --exclude-newer-package "somepackage=1 day"

# Pin a single package to an absolute cutoff
uv lock --project python --exclude-newer-package "somepackage=2026-03-30T00:00:00Z"

# Exempt a single package from the cooldown entirely
uv lock --project python --exclude-newer-package "somepackage=false"

# Disable the cooldown for the whole resolution after reviewing every newly eligible package
uv lock --project python --exclude-newer "0 seconds"
```

CLI 旗標僅對該次調用覆寫 `python/pyproject.toml` 的值。後續執行的配置保持不變。

### 更新 uv

要支援新的 uv minor 系列，修改 `python/pyproject.toml` 的 `required-version`。要在該範圍內更新精確的專案版本：

1. 更新 Nautilus Engineering 的 `[uv].version`。
1. 同步共享工具目錄（shared catalog）。
1. 更新 `.pre-commit-config.yaml` 中的 `rev`。
1. 更新每個以 digest 釘選的 uv Docker image。
1. 執行 `make update-uv` 在本地安裝專案版本。

### Rust 依賴冷卻期（cooldown）

Cargo 冷卻期（cooldown）檢查會拒絕發布時間落在 `Cargo.toml` 中 `[workspace.metadata.cooldown]` 所設窗口內的已解析登錄表（registry）版本。它在依賴 build script 或 procedural macro 執行之前，檢查每個受追蹤的 `Cargo.lock` 檔，包括已 commit 或從其他分支拉入的版本。

檢查在這些時點執行：

- **建置**：每個能編譯 Rust 的 Make target 都依賴 `check-cargo-cooldown`。涵蓋 build、stub、check、Clippy、test、coverage、documentation、benchmark、Docker 與本地 CLI 安裝 target。編譯會等待該檢查完成，包括在平行 Make 之下。
- **Pre-commit**：當 commit stage 了 `Cargo.toml` 或 `Cargo.lock` 檔、`.supply-chain/crate-dates.json` 或 `scripts/check-cargo-cooldown.sh` 時，`cargo-cooldown` hook 會執行。
- **CI**：pre-commit job 執行 `prek run --all-files`，而透過 Make target 建置的 job 會先執行該檢查。
- **按需**：`make check-cargo-cooldown` 執行相同的完整檢查。
- **依賴更新**：`make cargo-update` 會把每個不被允許的新升級還原回先前的版本。

Make 編譯 target 另外傳入 `--locked`，因此 Cargo 會直接失敗，而不是解析出檢查未見過的版本。

冷卻期（cooldown）窗口內的版本需要 `[workspace.metadata.cooldown.allow]` 中的精確條目，以及相符的 cargo-vet audit。不支援的登錄表（registry）會使檢查失敗。發布日期來自 commit 進 repo 的資料庫 `.supply-chain/crate-dates.json`。已記錄的日期在離線時受信任。資料庫中缺少的版本會向 crates.io 查詢，且當登錄表（registry）無法連線時失敗封閉（fail closed）。乾淨的 Git diff 並不能證明依賴夠舊。

某分支可能在自己引入的版本旁新增一筆回填日期（backdated）的資料庫條目。`trusted-base = "origin/develop"` 設定封閉此缺口：檢查會對 `origin/develop` 缺少的每筆資料庫條目重新向 crates.io 驗證，然後快取通過結果。只有在該分支或 `origin/develop` 變更時，分支才會重複這些請求，而不是每次建置都重複。

- **沒有 `origin/develop` 的 clone**：在 fetch 它之前檢查會失敗。
- **淺層 CI checkout**：檢查無法解析信任基底（trusted base），改為信任已記錄的日期。
- **完整歷史的 pre-commit job**：檢查會對照信任基底驗證。

`make cargo-update` 會為它接受的每個變更記錄日期。手動編輯 lockfile 之後，執行 `bash scripts/check-cargo-cooldown.sh --update-db` 校正資料庫，這也會修剪不再被任何受追蹤 lock 解析的條目。依賴更新命令會另行對新增的日期向 crates.io 重新驗證。例行的 pre-commit 與完整檢查離線使用已 commit 的資料庫。

pre-commit hook 與 `make check-cargo-cooldown` 會把成功的完整檢查快取為 `CARGO_TARGET_DIR` 中的 `.cargo-cooldown.json`。未設定 Cargo target 目錄時，hook 使用 repo 根目錄的 `target/`，Make 使用其 `TARGET_DIR`。CI 使用其設定的 Cargo target 目錄，讓常駐 runner 在 job 之間保留快取。

任何受檢 lockfile、政策、audit、資料庫、檢查腳本，或信任基底的資料庫與 lockfile 變更，都會使快取失效。失敗的檢查不會被快取。將此檔案視為本地驗證狀態，不要從不受信任的來源還原它。

**閘門（gate）限制**：冷卻期（cooldown）降低對新發布之惡意登錄表（registry）版本的暴露。它不證明較舊的發布安全、不對 build script 做 sandbox 隔離、也不審查 Git 與本地路徑依賴。`make install-tools` 等開發工具 bootstrap 命令安裝外部套件時使用各自獨立的依賴解析，不在這個 repo lockfile 閘門（gate）的涵蓋範圍內。

直接的 Cargo 與 Maturin 調用會繞過 Make。rust-analyzer 等編輯器整合可能在 lockfile 一變更就執行 build script。在編輯器中開啟不受信任的分支之前，先執行 `make check-cargo-cooldown`。直接建置 repo 程式碼時傳入 `--locked`，並在檢查與編譯之間保持 manifest 與 lockfile 不變。

## 建置

Python 套件與獨立的 Nautilus CLI 是不同的建置產物。`make build-debug` 與 `make build` 會把 Python 套件安裝進 `python/.venv`；兩者都不會更新 Cargo binary 目錄中的 `nautilus` binary。變更或使用 CLI 時，見 [Nautilus CLI 開發者指南](../../../docs/developer_guide/environment_setup.md#nautilus-cli-developer-guide)。

變更 Rust 繫結（binding）或 Python 套件程式碼後，日常開發使用 debug build。它跳過 release 最佳化與 LTO，縮短建置時間並降低峰值記憶體用量：

```bash
make build-debug
```

需要最佳化建置時使用 `make build`。release profile 使用 fat LTO 與單一程式碼產生單元，會增加峰值記憶體用量。當建置能用上完整記憶體配置與足夠的 swap 時，fat LTO 可以在 16 GB 機器上完成。適用時請檢查 VM 或容器的記憶體限制。

連結器記憶體不足時，改用 ThinLTO 做本地最佳化建置：

```bash
CARGO_PROFILE_RELEASE_LTO=thin make build
```

此覆寫僅適用於該命令。效能測量請使用預設的 fat LTO profile。

### 拉取變更後刷新

使用能更新受影響產物的命令。建置 target 會呼叫其必要前置，因此 `make build-debug` 也會同步 Python 依賴並重新產生 Python 型別 stub。

| 變更的輸入                                        | 命令                         | 更新的產物                                 |
| ------------------------------------------------- | ---------------------------- | ------------------------------------------ |
| `python/pyproject.toml` 或 `python/uv.lock`       | `make sync`                  | `python/.venv` 中的依賴。                  |
| Rust 繫結（binding）、Python 套件程式碼或 stub 原始碼 | `make build-debug`           | Debug Python 套件與產生的型別 stub。       |
| CLI 程式碼、SQL 初始化程式碼或 `schema/sql`        | `make install-cli`           | Cargo bin 路徑中獨立的 `nautilus` binary。 |
| Cargo、uv、`prek` 或 OSV Scanner 工具釘選版本      | `make install-tools`         | 釘選的開發工具。                            |
| 共享目錄中的 Cap'n Proto 版本                     | `./scripts/install-capnp.sh` | Cap'n Proto 編譯器。                        |

[配置環境變數](../../../docs/developer_guide/environment_setup.md#4-configure-environment-variables)中的環境變數含特定 checkout 的路徑。切換 checkout、變更選定的 Python 版本或重建 `python/.venv` 之後，啟用該 checkout 的環境並重新 export 這些變數。驗證 shell 從預期的 checkout 解析 Python：

```bash
source python/.venv/bin/activate
command -v python
python --version
```

在 Fish 中，使用 `source python/.venv/bin/activate.fish` 啟用。單是啟用並不會刷新 `PYO3_PYTHON`。請為選定的 checkout 重複上述環境變數命令。

## Cap'n Proto

序列化 schema 編譯需要 [Cap'n Proto](https://capnproto.org)。所需版本定義在 `.nautilus-engineering/tools.toml`。

為你的平台安裝正確版本：

```bash tab="Script (Linux/macOS)"
./scripts/install-capnp.sh
```

```bash tab="macOS (Homebrew)"
brew install capnp
```

```bash tab="Linux (source)"
CAPNP_VERSION=$(bash scripts/tool-version.sh capnp)
cd ~
wget https://capnproto.org/capnproto-c++-${CAPNP_VERSION}.tar.gz
tar xzf capnproto-c++-${CAPNP_VERSION}.tar.gz
cd capnproto-c++-${CAPNP_VERSION}
./configure
make -j$(nproc)
sudo make install
sudo ldconfig
```

```bash tab="Windows (Chocolatey)"
choco install capnproto
```

驗證安裝的版本與共享目錄一致：

```bash
capnp --version
```

安裝腳本會確保裝上釘選版本。若 Homebrew 或 Chocolatey 提供的版本較舊，請從原始碼安裝，或見 [Cap'n Proto 安裝指南](https://capnproto.org/install.html)。

## 更快的建置

Cranelift 程式碼產生後端可以縮短開發、測試與 IDE 檢查的本地建置時間。它需要 nightly Rust 工具鏈與對 `Cargo.toml` 的本地修改：

```bash
rustup toolchain install nightly --component rust-analyzer
```

儲存下方的 patch，然後以 `git apply <patch>` 套用。推送變更前以 `git apply -R <patch>` 移除。

:::warning
不要 commit 這些變更。cranelift patch 僅供本地開發使用，推送後會弄壞 CI。
:::

> Do not commit these changes. The cranelift patch is for local development only and will break CI if pushed.

```diff
diff --git a/Cargo.toml b/Cargo.toml
--- a/Cargo.toml
+++ b/Cargo.toml
@@ -1,3 +1,5 @@
+cargo-features = ["codegen-backend"]
+
 [workspace]
 resolver = "2"
 members = [
@@ -424,6 +426,7 @@
 lto = false
 panic = "unwind"
 incremental = true
+codegen-backend = "cranelift"

 # Compile third-party deps at opt-level=1 in dev/test profiles. Workspace
 # members keep opt-level=0 (fast iteration); deps recompile rarely so the
@@ -444,6 +447,7 @@
 strip = false
 lto = false
 incremental = true
+codegen-backend = "cranelift"

 [profile.test.package."*"]
 opt-level = 1
@@ -452,6 +456,7 @@
 inherits = "test"
 debug = false # Improves compile times
 strip = "debuginfo" # Improves compile times
+codegen-backend = "cranelift"

 [profile.ci-pr]
 inherits = "test"
```

以 `RUSTUP_TOOLCHAIN=nightly` 執行本地建置命令，例如：

```bash
RUSTUP_TOOLCHAIN=nightly make build-debug
```

使用此本地 patch 時，請在 [rust-analyzer 設定](../../../docs/developer_guide/environment_setup.md#rust-analyzer-settings)中設置相同的工具鏈。

## 服務

從 repo 根目錄初始化 PostgreSQL、Redis 與 pgAdmin：

```bash
make init-services
```

這會啟動容器並初始化 NautilusTrader 資料庫 schema。只啟動容器而不重新初始化 schema，執行 `make start-services`。只啟動單一服務時，直接使用 Compose 檔：

```bash
docker compose -f .docker/docker-compose.yml up -d postgres
```

開發服務有：

- `postgres`：PostgreSQL，預設 `POSTGRES_USER=nautilus`、`POSTGRES_PASSWORD=pass`、`POSTGRES_DB=nautilus`。
- `redis`：Redis 伺服器。
- `pgadmin`：用於資料庫管理與維護的 pgAdmin 4。

:::info
請僅將此作為開發環境。正式環境請使用更妥善且更安全的設置。
:::

> Please use this as development environment only. For production, use a proper and more secure setup.

使用 `make stop-services` 停止容器但不刪除其資料。`make purge-services` 僅在你要刪除開發 volume 時使用。

PostgreSQL 後端的測試各自可能維持多個連線。在高核心工作站上，本地 nextest 並行度可能超過開發容器的連線上限。使用 CI profile 以對齊 CI 較低的並行度：

```bash
NEXTEST_PROFILE=ci make cargo-test-extras
```

要保留更多本地並行度，設定明確的有界 worker 數，例如：

```bash
NEXTEST_TEST_THREADS=8 make cargo-test-extras
```

## Nautilus CLI 開發者指南

Nautilus CLI 是用於 PostgreSQL 管理與其他 repository 操作的獨立 Rust binary。它與 `make build-debug` 或 `make build` 安裝的 Python 套件相互獨立。

### 建置並選擇 CLI

從當前 checkout 安裝 CLI：

```bash
make install-cli
```

此 target 執行 `cargo install --locked --force`，把 `nautilus` 放進 Cargo 的 binary 目錄，通常是 `~/.cargo/bin`。拉取 `crates/cli`、SQL 初始化程式碼或 `schema/sql` 的變更後請重新安裝。否則已安裝的 CLI 可能比 checkout 舊，卻又從中讀取較新的 schema 檔。

執行依賴 repository 的命令之前，確認 shell 解析到哪個 binary 及其版本：

```bash
command -v nautilus
nautilus --version
```

要直接從 checkout 建置並執行 CLI 而不取代已安裝的 binary，使用：

```bash
cargo run --locked --package nautilus-cli --bin nautilus -- --help
```

:::warning
在含 GNOME 的 Linux 系統上，`/usr/bin/nautilus` 通常是 GNOME 檔案管理器。用以下方法之一選擇 NautilusTrader CLI：

- 把 `~/.cargo/bin` 放在 `PATH` 中 `/usr/bin` 之前。
- 明確執行 `~/.cargo/bin/nautilus`。
- 在 shell 配置加入 `alias nautilus="$HOME/.cargo/bin/nautilus"`。

:::

Windows 原始碼安裝需要透過 MSYS2 或 WSL 取得 GNU Make。Nightly workflow 也會發布 Windows x86-64 CLI 封存檔。

執行 `nautilus --help` 查看可用的命令群組。

### 資料庫命令

資料庫命令以命令列參數、或透過當前工作目錄（或其父目錄）中的 `.env` 檔接受連線設定。CLI 也接受對應的環境變數。

| 旗標         | 環境變數             | 用途                                                         |
| ------------ | -------------------- | ------------------------------------------------------------ |
| `--host`     | `POSTGRES_HOST`      | 資料庫主機。                                                 |
| `--port`     | `POSTGRES_PORT`      | 資料庫埠。                                                   |
| `--username` | `POSTGRES_USERNAME`  | 連線的管理者，通常是 `postgres` 角色。                       |
| `--password` | `POSTGRES_PASSWORD`  | 管理者密碼與應用程式角色的密碼。                             |
| `--database` | `POSTGRES_DATABASE`  | 資料庫名稱與 `init` 時建立的應用程式角色。                   |
| `--schema`   | `SCHEMA_DIR`         | 存放 SQL schema 檔的目錄。                                   |

例如：

```dotenv
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USERNAME=postgres
POSTGRES_PASSWORD=pass
POSTGRES_DATABASE=nautilus
```

`nautilus database init` 會從 SQL 檔建立或更新角色與 schema。明確傳入 schema 目錄，讓改名後的 clone 與 worktree 不依賴 checkout 路徑偵測：

```bash
nautilus database init --schema "$PWD/schema/sql"
```

使用與這些 schema 檔相同 checkout 建置的 CLI。初始化設計為可重複執行，包括在前次執行中途停止之後。

`nautilus database assign-account` 把在以 trader 為範圍的快取（trader-scoped caching）之前持久化的帳戶事件指派給某個 trader。存在這類事件時 Postgres 快取會拒絕連線，因此對該錯誤列出的每個帳戶執行此命令：

```bash
nautilus database assign-account --account-id SIM-001 --trader-id TRADER-001
```

:::danger
`nautilus database drop` 會移除目標 schema、權限、角色與儲存的資料。僅對可拋棄的資料庫使用，或在確認資料可刪除之後使用。
:::

執行 `nautilus database --help` 查看完整的命令語法。

## Rust analyzer 設定

Rust analyzer 是流行的 Rust 語言伺服器，與許多 IDE 整合。把它的 `VIRTUAL_ENV` 配置為 `python/.venv`。若 PyO3 分析找不到 Python，再提供[配置環境變數](../../../docs/developer_guide/environment_setup.md#4-configure-environment-variables)中的 `PYO3_PYTHON` 與 `PYTHONHOME` 值。以下範例涵蓋 VS Code 與 AstroNvim。其他設定見 [rust-analyzer configuration](https://rust-analyzer.github.io/book/configuration.html)。

```json tab="VSCode"
{
    "rust-analyzer.restartServerOnConfigChange": true,
    "rust-analyzer.linkedProjects": [
        "Cargo.toml"
    ],
    "rust-analyzer.cargo.features": "all",
    "rust-analyzer.check.workspace": false,
    "rust-analyzer.check.extraEnv": {
        "VIRTUAL_ENV": "<path-to-nautilus-trader>/python/.venv",
        "CC": "clang",
        "CXX": "clang++"
    },
    "rust-analyzer.cargo.extraEnv": {
        "VIRTUAL_ENV": "<path-to-nautilus-trader>/python/.venv",
        "CC": "clang",
        "CXX": "clang++"
    },
    "rust-analyzer.runnables.extraEnv": {
        "VIRTUAL_ENV": "<path-to-nautilus-trader>/python/.venv",
        "CC": "clang",
        "CXX": "clang++"
    },
    "rust-analyzer.check.features": "all",
    "rust-analyzer.testExplorer": true
}
```

```lua tab="Neovim (AstroLSP)"
config = {
  rust_analyzer = {
    settings = {
      ["rust-analyzer"] = {
        restartServerOnConfigChange = true,
        linkedProjects = { "Cargo.toml" },
        cargo = {
          features = "all",
          extraEnv = {
            VIRTUAL_ENV = "<path-to-nautilus-trader>/python/.venv",
            CC = "clang",
            CXX = "clang++",
          },
        },
        check = {
          workspace = false,
          command = "check",
          features = "all",
          extraEnv = {
            VIRTUAL_ENV = "<path-to-nautilus-trader>/python/.venv",
            CC = "clang",
            CXX = "clang++",
          },
        },
        runnables = {
          extraEnv = {
            VIRTUAL_ENV = "<path-to-nautilus-trader>/python/.venv",
            CC = "clang",
            CXX = "clang++",
          },
        },
        testExplorer = true,
      },
    },
  },
}
```

## 譯註

1. 本頁所有版本釘選的權威是 repo manifest（`rust-toolchain.toml`／`Cargo.toml`／`python/pyproject.toml`／`python/uv.lock`／`.nautilus-engineering/tools.toml`／`tools.toml`）。譯文中出現的版本字串（如 uv 0.11.8+）照原文保留——實際版本以 manifest 為準，不要從譯文（或任何文檔）複製版本號。
2. `exclude-newer = "7 days"` 的 7 天冷卻期（cooldown）是供應鏈安全機制：新發布的套件版本 7 天內不進 lockfile，讓社群有時間偵測並隔離被入侵的發布。`python/pyproject.toml` 的 `exclude-newer-package` 持久覆寫僅有一個例外：ruff 的釘選（pin-sync 例行調整，效果是把該套件的冷卻拉得更長而非繞過）。其餘無持久覆寫是刻意的——套件範圍覆寫只用 CLI 旗標一次性傳入，緊急安全修補才繞過冷卻期（cooldown）。
3. 與 rust-study 的銜接：`make build-debug`（跳過 release 最佳化與 LTO，建置快、記憶體省）＋三個環境變數（`PYO3_PYTHON`；Linux 另需 `LD_LIBRARY_PATH`；`PYTHONHOME`）是 Python↔Rust 混合開發的最小環境。`make cargo-test` 找不到 Python runtime 時，先檢查 `PYTHONHOME` 是否已 export。
4. 「快速設置」的單一大腳本與下方分節步驟等價：腳本前半安裝平台工具與 rustup／uv／cargo-binstall，後半 `make install-tools`／`./scripts/install-capnp.sh`／`make sync`／環境變數 export／`prek install`／`make build-debug` 依序對應第 1-4 節的詳細說明。
5. uv 管理的環境位於 `python/.venv`（uv 預設專案環境佈局），不再是 repo 根目錄 `.venv`；舊 checkout 的 `UV_PROJECT_ENVIRONMENT` export 或指向根目錄 `.venv` 的 `PYO3_PYTHON` export，需照第 4 節開頭的 warning 清理。工具釘選分兩層：共享的 `.nautilus-engineering/tools.toml`（Nautilus Engineering 的共享工具目錄（shared catalog）：uv、`prek`、`pip-audit`、`osv-scanner`、Cap'n Proto 與共享 cargo 系列）與本地 `tools.toml`（NautilusTrader 專屬：docs.rs nightly、Miri 工具鏈、`pypi-attestations`、`tokei`）。
6. 「Rust 依賴冷卻期（cooldown）」一節是 55c0e82053 新增的 Cargo 供應鏈閘門（gate）：Make 編譯 target 一律先跑 `check-cargo-cooldown`，發布日期資料庫在 `.supply-chain/crate-dates.json`，通過的完整檢查快取在 `CARGO_TARGET_DIR` 的 `.cargo-cooldown.json`。它與 uv 的 `exclude-newer` 冷卻期（cooldown）是兩個獨立機制——前者管 Cargo（`Cargo.lock`），後者管 Python（`python/uv.lock`）。
