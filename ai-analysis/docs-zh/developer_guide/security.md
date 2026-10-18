# 安全架構（Security Architecture）

> 原文：[docs/developer_guide/security.md](../../../docs/developer_guide/security.md) · 最後對齊 `55c0e82053` · EN blob: `400d28f6794be87040690c60677964a80452ccac`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁描述 NautilusTrader 發布 pipeline 的安全模型：安全目標、威脅模型（防什麼、不防什麼）、信任根（trust root）構成、發布流程、產物（artifact）紀錄，以及使用者驗證下載產物（artifact）的對照命令。後段涵蓋人工復原、事件回應與 SLSA 態勢，與[版本發布](../../../docs/developer_guide/releases.md)流程頁互補——想理解「為什麼 release 資產要先掛上草稿 GitHub release、Trusted Publishing 綁定了哪些身分」的讀者從本頁出發。

## 正文

本頁描述 NautilusTrader 發布 pipeline 的安全模型，說明發布產物（artifact）如何被建置、發布、證明（attest）與驗證。

本頁與以下文件搭配使用：

- [供應鏈政策](https://nautilustrader.io/security/supply-chain/)：說明公開的依賴與發布完整性承諾。
- [版本發布](../../../docs/developer_guide/releases.md)：記錄發布 workflow 與檢查清單。
- [安全政策](../../../SECURITY.md)：提供面向使用者的驗證命令。
- [GitHub Actions 總覽](../../../.github/OVERVIEW.md#security)：記錄 CI/CD 控制措施。

## 安全目標

發布 pipeline 有四個目標：

- 每個官方產物（artifact）都從經審查的 repo commit 建置。
- 發布 Python 與 Rust 套件，而不需長期的套件登錄表（registry）token。
- 在發布 GitHub release 之前，附加校驗和、manifest 與溯源（provenance）資訊。
- 給使用者足夠的公開資料，驗證下載的產物（artifact）與 release 一致。

GitHub release 是套件完整性的錨點。穩定版會在任何套件索引發布開始之前，先將 wheel 與 sdist 資產附加到 GitHub 草稿 release。pipeline 依序發布套件索引、以 GitHub release 資產驗證這些索引、附加最終完整性資產，然後才發布 GitHub release。

> The GitHub release anchors package integrity.

## 威脅模型

pipeline 防禦以下威脅：

- 第三方 GitHub Actions 遭入侵或內容可變——將 action 釘選（pin）到 commit SHA。
- 從錯誤的 workflow、分支或 environment 意外發布——將 OIDC 發布者綁定到 `nautechsystems/nautilus_trader`、`build.yml` 與 `release` environment。
- 長期套件登錄表（registry）token 被竊——改用 PyPI 與 crates.io Trusted Publishing。
- 登錄表（registry）傳播延遲或部分重跑——讓發布與驗證腳本冪等且容忍重試。
- 登錄表（registry）遭調包或上傳漂移（drift）——將 PyPI 與 crates.io 產物（artifact）與 release manifest 及登錄表（registry）metadata 比對。
- 靜默的手動 crate 救回——要求明確列出 `CRATES_IO_MANUAL_PUBLISH_EXCEPTIONS` 項目，並將這些例外記錄在 `crates-manifest.json`。

pipeline 不防禦：

- 有權變更發布 workflow 並核准 release 的惡意維護者。
- GitHub、PyPI、crates.io 或 Sigstore 本身被入侵，足以偽造使用者信賴的信任根（trust root）。
- 驗證執行前，終端使用者的機器已遭入侵。
- 交易所、經紀商、資料供應商或使用者交易策略的 runtime 遭入侵。
- wheel 與 sdist 的位元級一致重建漂移（drift）。目前提供的保證是溯源（provenance）與摘要（digest）驗證，而非可重現建置（reproducible builds）。

## 信任根（Trust Roots）

- GitHub repo 規則保護經審查的原始碼、發布分支與發布 tag。受保護的 `master` 與不可變的 `v*` 發布 tag 是相關紀錄。
- GitHub Actions OIDC 簽發者從 `https://token.actions.githubusercontent.com` 提供短期 workflow 身分。
- GitHub `release` environment 把關套件發布與 release 核准。該 environment 將部署限制在 `master`，並要求審查者核准。
- PyPI Trusted Publishing 不需持久 token 即可發布 wheel 與 sdist。它綁定 repo `nautechsystems/nautilus_trader`、workflow `build.yml` 與 environment `release`。
- crates.io Trusted Publishing 不需持久 token 即可發布 Rust crate。它綁定 owner `nautechsystems`、repo `nautilus_trader`、workflow `build.yml` 與 environment `release`。
- Sigstore 的 Fulcio、Rekor 與 TUF 將產物（artifact）綁定到 OIDC 身分與透明日誌（transparency log）。GitHub artifact 證明（attestation）、PyPI 發布證明（attestation）與 Docker cosign 簽名都依賴這條信任根（trust root）。
- GitHub release 不可變性防止發布後替換資產與 tag。已發布的 release 資產與 release tag 都變為不可變。

## 發布流程

```mermaid
flowchart TD
    source["Reviewed commit on master"]
    gates["Release gates<br/>Rust suite + cargo-deny + cargo-vet<br/>Cargo publish + docs/features preflights"]
    wheels["Build wheels"]
    draft["Create tag and draft GitHub release"]
    sdist["Build sdist"]
    assets["Attach wheels and sdist to draft release"]
    registries["Publish PyPI and crates.io<br/>Trusted Publishing"]
    verify["Verify registries against release assets"]
    integrity["Attach SHA256SUMS, manifests,<br/>Sigstore bundles, DSSE envelopes"]
    publish["Publish GitHub release"]
    release_attest["Verify GitHub release attestation"]
    docker["Build, sign, and attest Docker images"]

    source --> gates
    source --> wheels
    gates --> draft
    wheels --> draft
    draft --> sdist
    sdist --> assets
    wheels --> assets
    assets --> registries
    registries --> verify
    verify --> integrity
    integrity --> publish
    publish --> release_attest
    source --> docker
```

Docker workflow 與套件發布 workflow 是分開的，但使用相同的身分模型。映像檔簽名與 SBOM 證明（attestation）將映像檔摘要（digest）綁定到預期的 GitHub Actions workflow 身分。

## 產物（Artifact）紀錄

| 產物（artifact）      | 發布到                                              | 完整性紀錄                     | 溯源（provenance）紀錄                                 |
| --------------------- | --------------------------------------------------- | ------------------------------ | ------------------------------------------------------ |
| Python wheel          | GitHub Releases、PyPI 與 Nautech Systems 索引（`packages.nautechsystems.io`） | `SHA256SUMS`、每個資產的 `.sha256` 檔、`dist-manifest.json` | GitHub artifact 證明（attestation）、PyPI 發布證明（attestation）、`.sigstore` bundle、`.intoto.jsonl` 信封（envelope） |
| Python sdist          | GitHub Releases 與 PyPI                              | 與 wheel 相同                  | 與 wheel 相同                                          |
| Rust crate            | crates.io                                           | crates.io 校驗和、`crates-manifest.json` | crates.io `trustpub_data`，除非存在明確的手動例外      |
| Docker 映像檔         | GitHub Container Registry                           | 映像檔摘要（digest）           | Sigstore cosign 簽名、SPDX SBOM 證明（attestation）    |
| GitHub release 紀錄   | GitHub Releases                                     | 已發布的 release 資產、不可變 tag | GitHub release 證明（attestation）                     |

Nautech Systems 套件索引只發布 wheel。sdist 不會發布到那裡。

## 使用者驗證對照表

詳細命令見[驗證發布](https://github.com/nautechsystems/nautilus_trader/blob/develop/SECURITY.md#verifying-releases)。以下檢查列出每個使用者應驗證的公開資料。

### Python wheel 與 sdist

驗證：

- 產物（artifact）摘要（digest）與 `SHA256SUMS`、對應資產的 `.sha256` 檔或 `dist-manifest.json` 一致。
- GitHub artifact 證明（attestation）的身分符合 `master` 或 `nightly` 上的 `nautechsystems/nautilus_trader/.github/workflows/build.yml`。
- PyPI 發布證明（attestation）回報 repo `nautechsystems/nautilus_trader`、workflow `build.yml` 與 environment `release`。

範例：

```bash
: "${VERSION:?Set VERSION to the Python package version}"
: "${ARTIFACT:?Set ARTIFACT to the release asset filename}"
TAG="v$VERSION"
REPO=nautechsystems/nautilus_trader
ISSUER=https://token.actions.githubusercontent.com
IDENTITY='^https://github\.com/nautechsystems/nautilus_trader/\.github/workflows/build\.yml@refs/heads/(master|nightly)$'

gh release download "$TAG" --repo "$REPO" --pattern "$ARTIFACT" --pattern "$ARTIFACT.sha256"
sha256sum -c "$ARTIFACT.sha256"
gh attestation verify "$ARTIFACT" \
  --repo "$REPO" \
  --cert-identity-regex "$IDENTITY" \
  --cert-oidc-issuer "$ISSUER"
```

### PyPI 發布溯源（Provenance）

驗證：

- PyPI 檔案雜湊與 `dist-manifest.json` 一致。
- PyPI 溯源（provenance）揭露預期的 GitHub 發布者身分。
- `pypi-attestations verify` 接受下載檔案的 URL。

範例：

```bash
: "${VERSION:?Set VERSION to the Python package version}"
: "${ARTIFACT:?Set ARTIFACT to the release asset filename}"
PYPI_URL=$(curl -sS "https://pypi.org/pypi/nautilus_trader/$VERSION/json" | \
  jq -r --arg artifact "$ARTIFACT" '.urls[] | select(.filename == $artifact) | .url')

uv run --no-project --no-build --with pypi-attestations -- \
  pypi-attestations verify pypi \
  --repository https://github.com/nautechsystems/nautilus_trader \
  "$PYPI_URL"
```

### Rust crate

驗證：

- crates.io 版本校驗和與下載的 `.crate` 檔一致。
- `trustpub_data.provider` 是 `github`。
- `trustpub_data.repository` 是 `nautechsystems/nautilus_trader`。
- `published_by` 是 `null`，除非 `crates-manifest.json` 記錄了明確的 `manual_token_publish` 例外。

範例：

```bash
CRATE=${CRATE:-nautilus-core}
: "${VERSION:?Set VERSION to the crate version}"
REPO=nautechsystems/nautilus_trader
VERSION_JSON=$(curl -sS "https://crates.io/api/v1/crates/$CRATE/versions" | \
  jq -c --arg version "$VERSION" '.versions[] | select(.num == $version)')
CRATE_SHA256=$(printf '%s\n' "$VERSION_JSON" | jq -r '.checksum')

printf '%s\n' "$VERSION_JSON" | jq -e --arg repo "$REPO" \
  '.trustpub_data.provider == "github" and .trustpub_data.repository == $repo and .published_by == null'
curl -sSL "https://static.crates.io/crates/$CRATE/$CRATE-$VERSION.crate" -o "$CRATE-$VERSION.crate"
test "$(sha256sum "$CRATE-$VERSION.crate" | cut -d ' ' -f 1)" = "$CRATE_SHA256"
```

### Docker 映像檔

驗證：

- 可變 tag 解析到你要執行的摘要（digest）。
- cosign 簽名身分符合 Docker workflow。
- SPDX SBOM 證明（attestation）綁定到同一個映像檔摘要（digest）。

範例：

```bash
export IMAGE_BASE=ghcr.io/nautechsystems/nautilus_trader
export DIGEST=$(crane digest "$IMAGE_BASE:latest")
export IMAGE=$IMAGE_BASE@$DIGEST
export ISSUER=https://token.actions.githubusercontent.com
export IDENTITY='^https://github\.com/nautechsystems/nautilus_trader/\.github/workflows/docker\.yml@refs/heads/(master|nightly)$'

cosign verify "$IMAGE" --certificate-identity-regexp "$IDENTITY" --certificate-oidc-issuer "$ISSUER"
cosign verify-attestation \
  --type https://spdx.dev/Document/v2.3 \
  "$IMAGE" \
  --certificate-identity-regexp "$IDENTITY" \
  --certificate-oidc-issuer "$ISSUER"
```

## 人工復原態勢

正常發布只使用 Trusted Publishing。手動發布套件是部分發布失效後的最後手段。

手動復原規則：

- 登錄表（registry）或 Sigstore 驗證器失敗時，優先重跑失敗的 job 或 workflow。
- 發布後不得替換 release tag 或 GitHub release 資產。
- 不得靜默接受手動發布的 crate。
- 若必須以 token 救回某個 crate，在 `CRATES_IO_MANUAL_PUBLISH_EXCEPTIONS` 列出每個 `crate@version`。
- 在發布說明（release notes）與 `crates-manifest.json` 記錄該例外，並標 `release_status: "manual_token_publish"`。

> No routine release path depends on a long-lived PyPI or crates.io token.

## 事件回應態勢

- PyPI 發布者漂移（drift）由 PyPI 溯源（provenance）驗證器偵測。停止發布，修正 PyPI Trusted Publisher，再重跑驗證。
- crates.io 發布者漂移（drift）由 trusted-publishing 檢查或登錄表（registry）驗證器偵測。修正 crate 發布者設定並重跑；手動例外僅用於部分復原。
- GitHub release 資產不符由校驗和或 manifest 驗證偵測。在發布前停止 release；若資產已流出，則發布安全性通告。
- Sigstore、Rekor 或 TUF 延遲由可重試的透明日誌（transparency log）錯誤偵測。以有界退避重試；延遲持續時，暫停 release 收尾（sealing）作業。
- 當證明（attestation）驗證結果變得模糊時，浮現 Sigstore 信任根（trust root）疑慮。暫停發布、對照登錄表（registry）紀錄驗證，並在支援時輪替信任根（trust root）。
- workflow 身分不符由 GitHub、PyPI 或 cosign 身分檢查偵測。在審查完成前，視為配置漂移（drift）或入侵事件處理。
- 當 crates.io 顯示 `published_by` 而非 `trustpub_data` 時，偵測到手動 crate 發布例外。記錄明確的例外、記載受影響的 crate，並保留稽核軌跡。

## SLSA 態勢

Python 發布產物（artifact）透過 GitHub artifact 證明（attestation）與 PyPI 發布證明（attestation）攜帶建置溯源（provenance）。Docker 映像檔攜帶 Sigstore 簽名與 SPDX SBOM 證明（attestation）。Rust crate 依賴 crates.io Trusted Publishing 的 metadata 與 release 的 `crates-manifest.json`。

> This page does not assert a named SLSA level for all artifact classes.

本頁不對所有產物（artifact）類別宣稱特定的 SLSA 等級。未來的 SLSA 等級主張，必須引用本架構並指名涵蓋的產物（artifact）類別，且必須包含 CI 驗證——確認已發布的溯源（provenance）能以所宣稱的述詞型別解析。

## 譯註

1. 「態勢」：Manual recovery／Incident response／SLSA 三節標題的 "posture" 取資安領域 security posture（安全態勢）慣例譯「態勢」（C 類建議，不括注），指該主題下的一致立場與既有規則，非單一事件。
2. 機制與產物（artifact）名稱（Trusted Publishing、OIDC、attestation、provenance、SBOM、cosign、Fulcio／Rekor／TUF、`trustpub_data` 等）多為 crates.io／PyPI／Sigstore 生態的專有名詞，除 glossary／建議詞外保留原文；token 依 adapters.md 譯文先例保留英文。
3. 本頁無 v1 深 import 殘留。
4. glossary 詞況（2026-10-18 核實）：artifact（產物（artifact））、attestation（證明（attestation））、digest（摘要（digest））、trust root（信任根（trust root））、drift（漂移（drift））、transparency log（透明日誌（transparency log））、reproducible builds（可重現建置（reproducible builds））均已登錄 glossary B 表（每次括注）；threat model 譯「威脅模型」已登錄 C 表（自然化）；供應鏈、冪等（idempotent）、校驗和（checksum）自然化沿用既有慣例。原註「未登錄待裁決」狀態已過時，故改記現況。
