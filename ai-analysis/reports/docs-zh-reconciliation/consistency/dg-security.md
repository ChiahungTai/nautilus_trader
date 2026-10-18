# consistency 六維單檔檢查：developer_guide/security.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/developer_guide/security.md` | **評分**: 97/100

檢查基準：全文完整讀取（ZH 248 行、EN 275 行，非 diff）；對照 EN 原文 `docs/developer_guide/security.md`（working tree 與 `55c0e82053` hash 相等＝零 drift）；5 個 code fence 逐位元組比對（5/5 相同）；ZH 17 標題＝EN 14 內容標題＋導讀／正文／譯註模板層；3 條 EN echo blockquote whitespace-normalized 比對（3/3 verbatim）；產物紀錄表逐 cell 對照；receipt `w1-dg-howto.md` security 列（A=1/C=2）逐項獨立複核（含「產物紀錄」三要點與 SLSA 兩要點）；譯註 4 詞況對 glossary 逐詞取證；U+2011／NBSP 掃描。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `400d28f6794be87040690c60677964a80452ccac`：`git hash-object docs/developer_guide/security.md` 實算完全一致；EN 檔 `git status --porcelain` 零輸出——零 drift。
- code fence：5/5（mermaid×1 發布流程圖、bash×4 驗證命令）與 EN **逐位元組相同**——含四段 gh/curl/jq/cosign 命令與 IDENTITY regex。
- U+2011 0 命中；NBSP 0 命中；corpus gate link_check 1986（exit=0）／term_gate 336 pairs 0 bare（exit=0）。

### R5 獨立對照（receipt security 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | Docker 句 follows→uses | PASS | EN 105 "is separate from the package release workflow, **but uses** the same identity model"；ZH 95「**是分開的，但使用**相同的身分模型」——uses 語態落地 |
| C | 產物紀錄 bullets→表格：表格用「索引」、尾句用「套件索引」不可互換 | PASS | 表 cell（101）「Nautech Systems **索引**（`packages.nautechsystems.io`）」＝EN "the Nautech Systems index"；尾句（107）「Nautech Systems **套件索引**只發布 wheel」＝EN 118 "The Nautech Systems **package index** publishes wheels only"——兩形各安其位 |
| C | sdist 行 "Same as wheels" ×2 譯「與 wheel 相同」不展開 | PASS | ZH 102 兩 cell 均為「與 wheel 相同」，無展開列舉 |
| C | 尾二句獨立陳述不併回表格 | PASS | ZH 107 兩句獨立成段（wheel only／sdist 不發布到那裡）＝EN 118 兩句 |
| C | SLSA "It must also include…" 獨立句＋"that it covers" 限定語 | PASS | ZH 241「且**必須包含** CI 驗證——確認已發布的溯源（provenance）能以所宣稱的述詞型別解析」為獨立義務句；「指名**涵蓋的**產物（artifact）類別」＝"name the artifact classes **that it covers**" 限定語在 |
| A | 譯註 4 前任核實版逐詞複驗 | PASS | 7 詞（artifact/attestation/digest/trust root/drift/transparency log/reproducible builds）＝glossary B:258、262-267 逐一實存；threat model＝C:432「威脅模型」——receipt 行號引（B:257-266／C:426）已隨 glossary 增行漂移，頁內未引行號無影響 |

### 1. 自洽性 ✅

- B 詞對全篇統一：產物（artifact）18 處、證明（attestation）12 處、溯源（provenance）8 處、摘要（digest）7 處、信任根（trust root）6 處、漂移（drift）5 處、透明日誌（transparency log）2 處、登錄表（registry）7 處、對帳（reconciliation）導讀 1 處——無裸用無變體。
- 「態勢」三節題（人工復原／事件回應／SLSA 態勢）與譯註 1 的 posture 譯名宣告一致；「收尾（sealing）」（230）＝release sealing 語境單處用形。
- 導讀（8）六個宣稱主題（安全目標／威脅模型／信任根／發布流程／產物紀錄／驗證對照＋後段三態勢）逐一有正文對應節。

### 2. 矛盾性 ✅

- 「防禦」六威脅 vs「不防禦」五項兩清單互斥：不防禦清單的「位元級一致重建漂移（drift）。目前保證是溯源（provenance）與摘要（digest）驗證，而非可重現建置（reproducible builds）」（51）與 SLSA 節「不宣稱特定 SLSA 等級」（241）同一保守口徑，跨節互證。
- 發布流程 mermaid 節點鏈（source→gates/draft→assets→registries→verify→integrity→publish→release_attest；source→docker）與 prose「依序發布套件索引、驗證、附加完整性資產、然後發布 release」（30）同構；與安全目標「在發布 GitHub release **之前**附加校驗和…」（27）時序一致。
- 人工復原五規則與事件回應七條偵測項分工（規則=處置、回應=偵測+處置）不重疊；`CRATES_IO_MANUAL_PUBLISH_EXCEPTIONS`／`crates-manifest.json`／`release_status: "manual_token_publish"` 三識別字在兩節＋表格＋驗證四處用法一致。

### 3. 順序 ✅

- EN 14 個內容標題在 ZH 1:1 同序：安全目標→威脅模型→信任根→發布流程→產物紀錄→使用者驗證對照表→（Python wheel/sdist→PyPI 溯源→Rust crate→Docker 四 H3）→人工復原→事件回應→SLSA；加導讀／正文／譯註模板層，無跳級。
- 驗證對照表四小節皆「驗證：bullets → 範例：bash fence」結構，與 EN 三段式同構。

### 4. 自包含 ✅

- 連結 7 條全解析：供應鏈政策／GitHub SECURITY.md 驗證段（絕對 URL）／releases.md（相對）／`.github/OVERVIEW.md#security`（相對＋錨點，ZH 前綴 `../../../` 多一層＝docs-zh 鏡像位置正確）／docs.rs 等——corpus gate 1986 覆蓋。
- 四段驗證命令自含（VERSION/ARTIFACT 環境變數前置檢查、gh/crane/cosign/pypi-attestations 全命令在 fence 內），讀者可直接執行。

### 5. 精準度 ✅

- code fence 5/5 逐位元組；表格 5 列 ×4 欄逐 cell 對 EN 112-116（wheel 五完整性紀錄識別字／四溯源紀錄識別字、crate 兩紀錄、Docker 摘要+cosign+SPDX、release 不可變 tag）。
- 信任根七條（55-61↔EN 55-71）：OIDC issuer URL、PyPI 綁定 triple（repo/workflow/environment）、crates.io 綁定 quadruple（owner 加一）、Fulcio/Rekor/TUF、release 不可變性——逐項要素齊。
- 驗證 bullets：wheel 三條（117-119↔EN 130-135）、PyPI 三條（143-145↔EN 159-161）、crate 四條（165-168↔EN 181-185，含 `published_by` null 除非 `manual_token_publish` 例外）、Docker 三條（190-192↔EN 207-209）。
- 事件回應七條（227-233↔EN 247-264）逐條：偵測機制＋處置動作對位（bounded backoff＝有界退避；pause release sealing＝暫停 release 收尾（sealing））。
- EN echo ×3（32／223／239）verbatim MATCH；譯文隨行（30／213 尾／241）要素齊。
- 譯註 4 詞況全部屬實（R5 末行）；譯註 2 的 token 保留英文宣稱＝adapters.md 先例（receipt §語彙對照確認）。

### 6. Signal/Noise ✅

- High Signal 充分：信任根清單（誰簽什麼）、先草稿 release 再發索引的順序保證、不可變性邊界、Trusted Publishing 綁定、手動救回的 fail-closed 規則、不宣稱 SLSA 等級的保守立場——全為安全決策必需資訊，譯文未稀釋。
- Low Noise 控制良好：四段命令為可直接執行的驗證腳本非裝飾；EN echo ×3 為 corpus 慣例。
- 引用語法全部規範形式。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（字面） | 113、161、104 | EN 表列/節題用複數（"Python wheels and sdist"／"Rust crates"／"Docker images"），ZH 用單數形「Python wheel 與 sdist」／「Rust crate」／「Docker 映像檔」——中文無複數屈折，語義零差，登記為字面對照項。 |
| 🟢 | 精準（receipt 引用行號） | —（receipt 側） | receipt 記「7 詞 B:257-266、threat model C:426」，glossary 增行後實際為 B:258、262-267／C:432——頁內譯註未引行號，僅 receipt 引用過時。 |

### 改善建議

1. （🟢 免動）複數/單數屬中文語言特性，維持現狀；receipt 行號過時隨 receipt 生命週期處理。

### 結論

六維全數通過；無 🔴、無 🟡、2 🟢（複數字面＋receipt 行號，均零語義風險）。R5 六項獨立對照全 PASS（Docker uses 語態、索引/套件索引兩形各安其位、Same as wheels 不展開、尾二句獨立、SLSA 獨立義務句＋限定語、譯註 7 詞逐詞 glossary 實存）。機械基礎：EN blob 實算一致零 drift、5/5 fence（mermaid＋四段命令）逐位元組、14:14 標題同序、3/3 echo verbatim、表格逐 cell、U+2011/NBSP 零命中、link_check 1986／term_gate 336 雙綠。可過 gate。

### 機械驗證證據表

| # | 項目 | 命令 | 結果 | exit |
| --- | --- | --- | --- | --- |
| 1 | EN blob 宣稱 | `git hash-object docs/developer_guide/security.md` | `400d28f679…`＝宣稱 | 0 |
| 2 | EN 零 drift | `git status --porcelain docs/developer_guide/security.md` | 空輸出 | 0 |
| 3 | code fence 逐位元組 | pagecheck 腳本 | 5/5 相同 | 0 |
| 4 | 標題序列 | fence 排除枚舉 | 14:14 同序＋3 模板層 | 0 |
| 5 | EN echo blockquote | whitespace-normalized 子串比對 | 3/3 MATCH | 0 |
| 6 | U+2011／NBSP | `rg $'\u2011'`／`rg $'\u00a0'` | 0 命中 | 1 |
| 7 | 譯註詞況取證 | `rg '^\| (artifact\|attestation\|digest\|trust root\|drift\|transparency log\|reproducible builds\|registry\|provenance) '` glossary.md | 9/9 實存（105/135/258/262-267） | 0 |
| 8 | corpus 連結 | `link_check.py` | `[OK] 1986 link(s) all resolve` | 0 |
| 9 | corpus 術語 | `term_gate.py` | `[OK] 336 strict B-pairs, 0 bare occurrences` | 0 |

---

*READ-ONLY 聲明：本報告僅寫入 `ai-analysis/reports/docs-zh-reconciliation/consistency/dg-security.md` 一檔；未修改任何頁面、glossary、README、receipt 或其他檔案。暫存輸出位於 `.agent-tmp/final-cons/`。*
