# Receipt：developer_guide/releases.md 對帳

- 目標頁：`ai-analysis/docs-zh/developer_guide/releases.md`（EN `docs/developer_guide/releases.md`）
- 對齊基準：`4a842ceb46` → `55c0e82053`（EN blob `951f5297b110398b80999a2925cc50fcfeab0fc7`）
- diff 規模：117+/40−（157 行 drift）；檔頭已寫入新基準＋blob
- 頁域說明：本頁為發布流程指南頁（非 root `RELEASES.md` 變更紀錄）；EN 中指涉 `RELEASES.md` 維護規則的內容照原文翻譯，本工單未觸碰 root `RELEASES.md`
- 日期：2026-10-18

## 逐節分類→處置

分類統計：A×7｜B×3｜C×1（12 個 hunk 對應 14 個節級處置單元，另有 3 個 zh-only 單元；節級就高原則已套用）。

| 節 | 類 | 處置 |
| -- | -- | ---- |
| 檔頭 | A | 基準 hash `4a842ceb46`→`55c0e82053`＋EN blob `951f5297b1…`（corpus 檔頭格式） |
| 導讀（zh-only） | – | 增列 `security-audit` 稽核與「遺失 release tag 時的手動救回程序」（呼應新節） |
| 正文 intro | – | EN 未變 |
| 總覽 | A | 分支 bullet 分號改句號；「合併後自動…」長句改 "pipeline 會自動："＋8 項清單（語義不變，格式重排） |
| 穩定版發布流程 | C | 整節對照新 EN 重譯：intro 拆短句（先建立草稿→上傳→才發布）；mermaid 新增 `security` 節點與 `push --> security`／`security --> tag` 邊（逐字複製 EN）；順序規則新增第 2 條（`tag-release` 必須依賴 `security-audit`）；`environment: release` bullet 分號改句號；immutability bullet「一旦（Once）」改「若（If）」條件句構 |
| 找回遺失的 release tag | B | 55c0e82053 全新節，全文翻譯：`Create git tag` 僅在版本相對 `HEAD~1` 變更時建立、重試 run 不建 tag 的成因、兩分案情況、三項可行機制（同規則跳過／`GITHUB_SHA` 對位／草稿建立冪等）、維護者四步手動程序（`./scripts/package-version.sh`、`git tag -s`、`git tag -v`＋`rev-parse 'v<version>^{commit}'`、Re-run failed jobs）、僅限定案時操作的警告 |
| 版本編號 | A | 分號改句號（pre-release；final → 兩句），語義不變 |
| Crates.io 發布 | A | 發布腳本段 prose 改 3 項 bullet（語義不變）；發布後驗證段拆三段＋新增 `**Manual recovery**:` 粗體標籤（譯「**手動救回**：」）；「記錄在」改「出現在」、「同樣會失敗」改「同樣會使驗證失敗」（EN recorded→appear、fail→fail verification） |
| 發布檢查清單—發布前 | B | 新增 2 項：本機對最終 release 候選版本執行 `make check-features`／`make check-docsrs` |
| 發布檢查清單—發布 | B | 新增 2 項：`security-audit` 通過 Zizmor 與供應鏈檢查；run 因 release tag 遺失而失敗時依[找回遺失的 release tag](#找回遺失的-release-tag)處理（EN 錨點 `#recovering-a-missing-release-tag` 依 corpus 中文錨點先例改指本頁中文標題錨點，greeks.md／execution-flow.md 同款） |
| 發布說明—增強（格式例） | A | 範例 code block 逐字同步 BitMEX→Bybit |
| 修正（Fixes） | A | EN "don't"→"do not" 僅風格；zh 描述句語義未變不動 |
| 棄用（格式例） | A | 範例 code block 逐字同步 behaviour→behavior |
| 範例（Examples） | A | 兩處 code block 逐字同步 BitMEX→Bybit |
| 譯註（zh-only） | – | 譯註 4 改寫為現況術語對照（原列「未登錄 glossary」的 7 詞已入 glossary B 表；補冪等／供應鏈／稽核 C 類與 tag／pipeline 生態詞）；新增譯註 5 記錄本輪新詞 |

## C 類重譯要點（每節最易錯三件事）

- **穩定版發布流程**：①「Once…is enabled → If…is enabled」不是同義改寫——從時間性（啟用之後）轉為條件式（若啟用了），照舊譯「一旦」會保留 EN 已調整的語構；②mermaid 的 `security` 節點標籤與兩條邊必須逐字複製 EN（`Zizmor + supply chain` 中的供應鏈雖為 C 詞，code fence 內不改動）；③新規則 bullet 的後果句是「讓打 tag **無法**在稽核失敗後繼續」——否定詞漏譯會把閘門方向反轉。

## B 類翻譯要點補充（找回遺失的 release tag）

- ①條件機制的三個要素不可互換：僅在「相對 `HEAD~1` 版本變更」時建 tag、「tag 已存在時永不建立」、「版本未變＋tag 遺失→重跑幾次都失敗」——這是整節推理的骨幹；②手動程序命令逐字核對（`git tag -s`、`'v<version>^{commit}'` 引號、`<run-commit-sha>` placeholder）；③結尾警告的否定鏈（不要移動／重新推送既有 tag→查明不符→失敗是設計行為）順序不可重排。

## 新術語待辦（glossary 未收，建議裁決）

- `annotated tag`／`signed annotated tag`：git 術語，本頁譯「標註 tag（annotated tag）」首現括注（B 類建議）；tag 依本頁先例保留英文。
- `Zizmor`：OSS 工具專名，依 glossary A 類 OSS 專名規則保留英文，無需新條（備查）。
- `security-audit`：workflow job 名，機械規則（識別符）保留英文，無需新條（備查）。
- `release candidate`：譯「release 候選版本」（自然化複合，備查；若未來他頁出現可一併裁決）。

## 待分流清單

無（EN 內容無移往他頁者；無刪除段落）。

## 未涵蓋變更＝零聲明

`git diff 4a842ceb46..55c0e82053 -- docs/developer_guide/releases.md` 全部 12 個 hunk 均已分類處置（對應上表 14 個節級處置單元＋3 個 zh-only 單元），無未分類 hunk。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1823 link(s) all resolve`，exit=0（corpus 全綠）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → `[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`，exit=0（corpus 0 findings，本頁 0 findings 硬要求達成）。
- 殘留檢查：`rg "BitMEX|behaviour|一旦 repo|視為阻斷項|記錄在 \`crates|將發布 commit 合併|以草稿形式建立"` 對本頁零命中（exit=1）；新內容錨點（`#找回遺失的-release-tag`）、`make check-features`／`make check-docsrs`、Bybit×3、behavior 均在位。
- 事實抽查（新節與新清單項對 repo 實物）：`scripts/package-version.sh`、`scripts/ci/publish-cargo-crates.sh`、`scripts/ci/check-crates-io-trusted-publishing.sh` 存在；`Makefile` L830 `check-features`、L660-662 `check-docsrs` target 存在；`.github/workflows/build.yml` L98 `security-audit` job（L103 Zizmor SARIF）、L1211 `tag-release` job 之 `needs:` 含 `security-audit`（L1223）、L1280 `Create git tag`（salsify/action-detect-and-tag-new-version，僅版本變更時建 tag）、L1286-1291 `Verify release tag`（比對 `${TAG_NAME}^{commit}` 與 `GITHUB_SHA`）均與譯文一致。
- 標題結構對照：zh 33 個標題 = EN 30＋zh-only（導讀／正文／譯註）3。
- 禁跑 `--drift --en-ref` 已遵守（dirty tree fail-closed，留給主 session commit 後統一驗）。

## 並行變更聲明

工作期間 working tree 有批次五 12 頁未提交變更（actors／architecture／backtesting/execution-flow／events／instruments／options／orders-advanced／orders-index／positions／rust／design_principles 等 docs-zh 頁面、`ai-analysis/glossary.md`、`ai-analysis/scripts/term_gate.py` 與 `test_term_gate.py`）及多份未追蹤 receipt——屬已知狀態，非本工單所為。本工單只動 `ai-analysis/docs-zh/developer_guide/releases.md` 與本 receipt；上述 gate 計數（1823 links／312 B-pairs）為含並行變更後的 corpus 總數。
