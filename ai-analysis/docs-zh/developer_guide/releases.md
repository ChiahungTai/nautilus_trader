# 版本發布（Releases）

> 原文：[docs/developer_guide/releases.md](../../../docs/developer_guide/releases.md) · 最後對齊 `4a842ceb46`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 的版本發布流程總論：三分支模型（`develop`／`nightly`／`master`）、`build` workflow 的穩定版發布順序規則、雙版本號政策、crates.io Trusted Publishing 配置，以及發布前後的檢查清單。後半部定義 `RELEASES.md` 中發布說明（release notes）的章節結構與撰寫標準（安全分類、致謝、風格），是維護者執行 release 時的操作依據。

## 正文

本指南涵蓋版本發布流程，以及發布說明（release notes）的撰寫標準。

## 總覽

NautilusTrader 採用三分支模型：

- **`develop`**：活躍開發；每次 push 都將 dev wheel 發布到 Cloudflare R2。
- **`nightly`**：預發布（pre-release）測試；發布所有支援的預發布（pre-release）wheel 與 CLI 執行檔。
- **`master`**：穩定版發布；觸發完整的發布 pipeline。

將發布 commit 合併到 `master` 後，會自動從 `python/pyproject.toml` 的版本建立 tag、建立 GitHub 草稿 release、上傳 release 資產、將 Cargo crate 發布到 crates.io、將 wheel 與 sdist 發布到 PyPI、發布 GitHub release、建置 Docker 映像檔，並觸發文件重新建置。

## 穩定版發布流程

`build` workflow 以 GitHub release 作為穩定版發布的錨點。它會先以草稿形式建立 release、將 wheel 與 sdist 資產上傳到該草稿 release，之後才把這些套件發布到套件索引。只有在登錄表（registry）驗證與最終完整性資產都完成後，workflow 才會發布 GitHub release。

```mermaid
flowchart TD
    push["Push to master"]
    wheels["Build wheel artifacts<br/>Linux x86/ARM, macOS, Windows"]
    audits["Release gates<br/>Rust suite + cargo-deny + cargo-vet<br/>Cargo publish + docs/features preflights"]
    tag["tag-release<br/>Create tag and draft GitHub release"]
    wheel_assets["publish-wheels-master<br/>Upload wheels to GitHub release and R2<br/>release env"]
    build_sdist["build-sdist<br/>Build sdist workflow artifact"]
    sdist_asset["upload-sdist-release<br/>Upload sdist to GitHub release"]
    crates["publish-cargo-crates<br/>crates.io Trusted Publishing<br/>release env"]
    wheel_pypi["publish-wheels-pypi<br/>Attest and publish wheels to PyPI<br/>release env"]
    sdist_pypi["publish-sdist-pypi<br/>Attest and publish sdist to PyPI<br/>release env"]
    integrity["publish-release-integrity<br/>Checksums and registry verification<br/>Attestation siblings and cleanup"]
    publish_release["publish-github-release<br/>Publish draft release<br/>Verify release attestation"]

    push --> wheels
    push --> audits
    wheels --> tag
    audits --> tag
    tag --> build_sdist
    build_sdist --> sdist_asset
    tag --> sdist_asset
    tag --> wheel_assets
    wheels --> wheel_assets
    sdist_asset --> wheel_assets
    wheel_assets --> wheel_pypi
    wheel_assets --> crates
    wheel_pypi --> sdist_pypi
    sdist_asset --> sdist_pypi
    crates --> integrity
    wheel_pypi --> integrity
    sdist_pypi --> integrity
    tag --> integrity
    integrity --> publish_release
    tag --> publish_release
```

編輯 `.github/workflows/build.yml` 時，務必保持以下順序規則不變：

- 任何 release 資產上傳或套件登錄表（registry）發布之前，GitHub 草稿 release 必須已存在。

> The draft GitHub release must exist before any release asset upload or package registry publish.

- 套件索引發布（`packages.nautechsystems.io`、PyPI、crates.io）開始之前，wheel 與 sdist 資產必須已附加到 GitHub release。
- PyPI 與 crates.io Trusted Publishing job 必須保留 `environment: release` 與 `id-token: write`；這些註冊綁定於 `release` environment。
- 非 OIDC 的完整性與資產上傳 job 應避免 `environment: release`，除非它們需要 release environment 的機密或核准。
- `publish-release-integrity` 必須在 PyPI 與 crates.io 發布之後執行。它會先產生 release manifest，以該 manifest 驗證各登錄表（registry），驗證通過後才附加最終的完整性資產。
- `publish-github-release` 必須是穩定版發布的最後一個 job。GitHub 建議先建立草稿 release、附加所有資產，然後在啟用 release 不可變性之前發布草稿。一旦 repo 啟用 GitHub release 不可變性，已發布的 release 資產與 release tag 便無法變更；只有標題與發布說明（release notes）仍可編輯。這個 job 會在發布前驗證最終的草稿資產集，並在發布草稿後驗證 GitHub 的 release 證明（attestation）。

## 版本編號

專案維護兩個版本號：

| 檔案                    | 範圍          |
| ----------------------- | ------------- |
| `python/pyproject.toml` | Python 套件   |
| `Cargo.toml`（workspace） | Rust crate |

兩者各自獨立遞增。Python 版本決定 `v<python-version>` release tag。以 `aN`、`bN` 或 `rcN` 結尾的版本會建立 GitHub 預發布（pre-release）；正式版本則建立一般 release。

## Crates.io 發布

`build` workflow 由 `publish-cargo-crates` job 發布 Cargo crate。該 job 透過 GitHub Actions OIDC 使用 crates.io Trusted Publishing，因此不使用持久的 cargo token。在 crates.io 上為每個 crate 配置：

| 欄位        | 值                |
| ----------- | ----------------- |
| Owner       | `nautechsystems`  |
| Repository  | `nautilus_trader` |
| Workflow    | `build.yml`       |
| Environment | `release`         |

trusted publisher 配置完成後，才為 crate 啟用「Trusted Publishing Only」。從未發布過的 crate 仍需先手動發布一次，crates.io 才允許配置 trusted publisher。

CI 發布不得使用 `cargo publish --workspace`。發布 job 執行 `scripts/ci/publish-cargo-crates.sh`，該腳本會依依賴順序逐一發布 crate、跳過 crates.io 上已存在的版本，並等待每個新版本出現在 crates.io API 與 sparse index 後，才發布依賴它的 crate。若可發布的 crate 依賴某個 `publish = false` 且 crates.io 上不存在的本地 crate，腳本會在上傳前失敗。可選的本地依賴也視為阻斷項，因為把一個會解析到不存在 crate 的公開 feature 發布出去，會使該 feature 無法使用。

發布後驗證只有在 crates.io 顯示該版本是由本 repo 以 trusted publishing 發布時，才會將既有的 crate 版本視為 `previously_published`。對使用者自行發布的 crate 版本，驗證仍然會失敗——除非在 `CRATES_IO_MANUAL_PUBLISH_EXCEPTIONS` 中逐一列出每個要救回的 `crate@version` 項目，作為緊急 token 發布的救回路徑。被接受的手動項目會以 `release_status: "manual_token_publish"` 記錄在 `crates-manifest.json`；格式錯誤或未使用的例外項目會使 job 失敗。Trusted publishing 的 repo 配置錯誤、校驗和或 sparse index 不符，同樣會失敗。

## 發布檢查清單

### 發布前（於 `develop`）

- [ ] 定稿 `RELEASES.md`：檢視所有條目、移除空章節
- [ ] 確認 `python/pyproject.toml` 與 `Cargo.toml` workspace 中的版本已設好
- [ ] 確認 CI 會發布的每個 crate 都已配置 crates.io Trusted Publishing：
  `bash scripts/ci/check-crates-io-trusted-publishing.sh`
- [ ] 確認 `develop` 上所有 CI 檢查通過

### 發布

- [ ] 將 `develop` 合併進 `nightly`，確認 nightly CI 通過
- [ ] 將 `nightly` 合併進 `master`
- [ ] 確認 `build` workflow 完成：
  - 為 Linux x86/ARM、macOS、Windows 建置 wheel
  - `cargo-deny` 與 `cargo-vet` 通過
  - 打 tag 前通過 release docs/features 與 Cargo publish 預檢（preflight）
  - 建立 tag 與 GitHub 草稿 release
  - 套件登錄表（registry）發布前，wheel 與 sdist 已附加到 GitHub release
  - Cargo crate 已發布到 crates.io，或因版本已存在而跳過
  - wheel 與 sdist 已發布到 PyPI
  - 附加 release 校驗和、crates manifest 與證明（attestation）附檔前，登錄表（registry）驗證先通過
  - 所有 release 資產與完整性資產附加完成後，才發布 GitHub release
- [ ] 確認 `docker` workflow 完成（映像檔已建置並推送）
- [ ] 確認 `build-docs` workflow 完成（觸發文件重新建置）

### 發布後（於 `develop`）

- [ ] 更新 `RELEASES.md` 中已發布版本的發布日期
- [ ] 在完成的 release 下方加上水平分隔線 `---`
- [ ] 在 `RELEASES.md` 頂部加入下一個版本的範本（見下方）
- [ ] 將 `python/pyproject.toml` 版本遞增到下一個發布號
- [ ] 遞增教學（tutorial）與 how-to 中 `Cargo.toml` 片段的 crate 版本
  （`docs/concepts/rust.md`、`docs/how_to/run_rust_backtest.md`、
  `docs/how_to/run_rust_live_trading.md`）

## 發布說明（Release Notes）

本節記錄在 `RELEASES.md` 撰寫發布說明（release notes）的標準。

### 章節

依以下順序使用這些章節：

1. Enhancements
2. Breaking Changes
3. Security
4. Fixes
5. Internal Improvements
6. Documentation Updates
7. Deprecations

某次 release 沒有條目的章節則省略。

### 增強（Enhancements）

新功能與使用者可見的改進。

**格式**：

```markdown
- Added `subscribe_order_fills(...)` and `unsubscribe_order_fills(...)` for `Actor`
- Added BitMEX conditional orders support
- Added support for `OrderBookDepth10` requests (#2955), thanks @faysou
```

**準則**：

- 以 "Added" 開頭。
- 程式碼元素使用反引號。
- 具體說明加了什麼，而非怎麼加的。

### 破壞性變更（Breaking Changes）

可能破壞既有程式碼的變更。

**格式**：

```markdown
- Removed `nautilus_trader.analysis.statistics` subpackage - must import from `nautilus_trader.analysis`
- Renamed `BinanceAccountType.USDT_FUTURE` to `USDT_FUTURES`
- Changed `start` parameter to required for `Actor` data request methods
```

**準則**：

- 以 "Removed"、"Renamed" 或 "Changed" 開頭。
- 簡短說明遷移路徑。

### 安全（Security）

安全強化（hardening），以及防止崩潰、未定義行為（undefined behavior）或資料損壞的修正。包含從 Internal Improvements 升級上來的重大強化（hardening）改進。

**格式**：

```markdown
- Fixed divide-by-zero and overflow bugs in model crate that could cause crashes
- Fixed core arithmetic operations to reject NaN/Infinity values and improve overflow handling
```

**準則**：

- 包含溢位／下溢修正、記憶體安全改進、FFI guard、資料完整性（data integrity）修正。
- 聚焦使用者影響：可能發生什麼事。
- 排除例行性依賴更新、輕微強化（hardening）或僅測試相關的修正。
- 該次 release 沒有安全條目時，整節省略。

### 修正（Fixes）

提升正確性、但不構成安全問題的臭蟲修正。

**格式**：

```markdown
- Fixed reduce-only order panic when quantity exceeds position
- Fixed Binance order status parsing for external orders (#3006), thanks for reporting @bmlquant
```

**準則**：

- 以 "Fixed" 開頭。

### 內部改進（Internal Improvements）

實作細節與基礎設施變更。

**格式**：

```markdown
- Added ARM64 support to Docker builds
- Ported `PortfolioAnalyzer` to Rust
- Improved clock and timer thread safety
- Upgraded Rust (MSRV) to 1.90.0
- Upgraded `pyo3` crates to v0.26.0
```

**準則**：

- 使用 "Added"、"Implemented"、"Improved"、"Optimized"、"Upgraded"、"Refined"、"Standardized"。
- 依賴升級要附版本號。

### 文件更新（Documentation Updates）

指南與範例的變更。

**格式**：

```markdown
- Added rate limit tables with links to official docs
- Improved dark and light themes for readability
- Fixed broken links
```

### 棄用（Deprecations）

標記為將移除的功能。

**格式**：

```markdown
- Deprecated `some_config_option`; disable (`False`) to maintain consistent behaviour. Will be removed in future version
```

**準則**：

- 說明遷移路徑並提供替代方案。

## 致謝（Attribution）

- 對外部貢獻者致謝：`thanks @username` 或 `thanks for reporting @username`。
- 社群貢獻與複雜功能附上 issue／PR 編號：`(#1234)`。

## 風格

- 使用 sentence case（僅第一個單字大寫）。
- 結尾不加句號。
- 程式碼元素使用反引號。
- 聚焦**什麼**變了，而非怎麼變的。

> Focus on **what** changed, not how.

**要具體**：

```markdown
Bad:  Improved Binance adapter
Good: Improved Binance fill handling when instrument not cached
```

## 安全分類

變更涉及以下事項時，歸入 Security：

- 記憶體安全（威脅穩定性的溢位、下溢、除以零）。
- 可能損壞狀態的未定義行為（undefined behavior）或崩潰。
- 資料完整性（data integrity）（NaN／Infinity 傳播、導致損壞的競爭情況（race condition））。
- 防止注入或利用的輸入驗證（SQL 注入、命令注入、路徑遍歷（path traversal））。
- 建置強化（hardening）（non-exec stack、FFI guard）。
- 使用者應知道的重大強化（hardening）。

否則歸入 Fixes（邏輯臭蟲與 panic）或 Internal Improvements（輕微強化（hardening））。

注意：純邏輯 panic 歸入 Fixes，除非威脅系統穩定或造成資料損壞。

> Plain logic panics belong in Fixes unless they threaten system stability or data corruption.

## 範例

**Security**（可能導致崩潰／損壞）：

```markdown
- Fixed divide-by-zero in margin calculations that could crash the engine
- Fixed integer overflow in model arithmetic that could crash the process
```

**Fixes**（不正確但安全）：

```markdown
- Fixed Binance order status parsing for external orders
- Fixed position purge logic to prevent purging re-opened position
```

**Enhancements**（面向使用者）：

```markdown
- Added BitMEX conditional orders support
```

**Internal**（實作）：

```markdown
- Implemented BitMEX ping/pong handling
```

## 發布說明（Release Notes）範本

```markdown
# NautilusTrader <VERSION> Beta

Released on TBD (UTC).

### Enhancements

### Breaking Changes

### Security

### Fixes

### Internal Improvements

### Documentation Updates

### Deprecations

---
```

## 譯註

1. 「章節」清單、各節標題對照（Enhancements／Breaking Changes／Security 等）與結尾範本中的章節名，皆為 `RELEASES.md` 檔內的**字面章節名**，故保留英文不譯；各節內文的 "Added"、"Fixed" 等開頭動詞同理，它們是英文發布說明（release notes）的固定起始詞。
2. "sentence case" 依 [markdown_style](../../../docs/developer_guide/markdown_style.md) 譯文先例保留英文並附說明（僅首詞大寫、其餘小寫）；頁面標題的 "title case"（標題式大小寫）同為保留英文的排版術語。
3. 本頁無 v1 深 import 殘留（範例 code block 中的 `nautilus_trader.analysis...` 為歷史發布說明（release notes）原文，原樣保留）。
4. 未登錄 glossary 的詞本次處理（建議已列於翻譯報告，待裁決）：release notes 譯「發布說明（release notes）」、pre-release 譯「預發布（pre-release）」、preflight 譯「預檢（preflight）」、attestation 譯「證明（attestation）」、hardening 譯「強化（hardening）」、race condition 譯「競爭情況（race condition）」、path traversal 譯「路徑遍歷（path traversal）」採 B 類括注；校驗和（checksum，glossary C 類）、回歸（regression，C 類）沿用；token、workflow、manifest、wheel、sdist、sparse index 依生態詞慣例保留英文。
