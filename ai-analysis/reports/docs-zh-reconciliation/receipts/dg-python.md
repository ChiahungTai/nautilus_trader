# Receipt：developer_guide/python.md（W2b 最終批）

> 對齊基準：EN ref `55c0e82053` · EN blob `1259742c05e272a17a6ea67140a2223ee5de6595`（原對齊 `4a842ceb46`，drift 55 行＝27+/28-）
> 目標頁：`ai-analysis/docs-zh/developer_guide/python.md` · 完成日 2026-10-17

## 逐節分類→處置表

| EN 節（55c0e82053） | 分類 | 處置 |
|---|---|---|
| 開場段（L3-4） | C | 整段重譯 |
| PEP-8 兩段（L10-11、L13-15） | C | 整段重譯；note 塊與「歡迎回饋」句無 drift 不動 |
| Type hints（L25-51） | 無 drift | 不動（code sample 逐字核對一致） |
| Docstrings 兩段（L55-59） | C | 整段重譯 |
| Private methods 首段＋末段（L63-65、L72-73） | C | 整段重譯；三 bullet 併入首段 prose |
| Properties vs methods（L75-90） | A（三 bullet 標點 `):`→`**:`）＋C（intro L77-78）→ 節級就高 **C** | intro 重譯；bullet 譯文不變（zh 原已採 `**：` 形＝A 已反映；八個範例識別字逐字核對一致） |
| Python live callback routing 前半（L94-101） | 無 drift | 不動；頁內 EN 引句塊（Tokio worker...）仍對應存在 |
| Live routing「This path...」段（L103-107，一段拆兩段） | C | 整段重譯；頁內 EN 引句塊同步換為新句 "Do not move adapter, provider, data, or execution logic into Python to use it." |
| When adding Python-aware live code（L109-114） | 無 drift | 不動 |
| Test naming 第三範例（L127） | A | 機械套用：`test_backend_session_rejects_zero_chunk_size` → `test_streaming_feather_writer_rejects_unregistered_custom_data`（逐字） |
| Ruff（L130-133） | 無 drift | 不動（zh 側既有缺陷修復見偏差記錄 1） |

分類統計：hunk 4 個；C 類 6 段（開場／PEP-8×2／Docstrings／Private methods／Properties intro／live routing）、A 類 2 處（bullet 標點、test 名）、其餘節無 drift。

## C 類重譯要點（每節最易錯三件事）

1. **開場段**：「majority of→most」等價勿譯「絕大多數」；「making it ideal for→supports」是語義降級，勿保留舊譯「非常適合」。
2. **PEP-8**：否定詞掛在「使用」上（"does not always use truthiness to check non-collection values"）非掛在集合範圍；新句以冒號收尾引出引文（舊句為句號）；"Its truthiness" 的 its 指「預期外的物件」非函式本體。
3. **Docstrings**：EN 描述句改祈使（"Follow..."），zh 對「一致遵循…，文件才能正確建置」；`**Python**` 粗體位置保留。
4. **Private methods**：三 bullet 併一句後三個資訊點（產生公開文件／錯誤暗示公開 API／實作細節）不得流失；末段三短句順序（偏好行內註解→放邏輯附近→偏好於 docstring）照 EN。
5. **Properties intro**：EN 拆兩句（select…＋Base the choice on…）；「不是值是否會變化」對比勿漏；範例識別字清單逐字不動。
6. **Live routing**：「is a boundary for→handles」＝邊界陳述改功能陳述；新增目的片語 "to use it"（為了使用它）勿省；「belongs in the live runner 的特定事件型別」改複合名「特定的 live runner 事件型別」；頁內引文塊須同步換新句（舊句已不存在於 EN）。

## 新術語待辦

- 無新詞入頁。既存未裁決：imperative mood（祈使語氣）與 indicative mood（陳述語氣，rust.md 先例）仍未收 glossary——建議一併裁決（B 類括注或語法術語自然化），本頁沿 corpus 慣例首現括注。

## 待分流清單

- 無（EN 無內容移往他頁）。

## 未涵蓋變更＝零聲明

`4a842ceb46..55c0e82053` 對 `docs/developer_guide/python.md` 的全部變更即上表四個 hunk（diff stat 27+/28-），除此無其他變更未處置。

## 偏差記錄（zh 側既有缺陷修復，非 drift）

1. **Ruff 殘留括注**：原譯「ignore 的理由通常以註解說（Tutorial / How-to guide / Explanation / Reference）明」——EN 兩版（4a842ceb46／55c0e82053）此句皆無 Divio 詞；git 考古＝5128f45eca（術語 gate 正規化）把原句「以註解說明」拆斷插入括注，實為閃避「註**解說**明」內含「解說」子字串的 term_gate 誤中。本次改為「以註解形式說明」：還原句意且無「解說」子字串（解形／形式／式說／說明）。
2. **譯註 3 過時**：原宣稱 truthiness／type hint／free function「未登錄 glossary 待裁決」，三者實已入 glossary B 類（glossary.md B 表）——改寫為現況並全詞括注。首次重跑曾因縮寫裸形產生 3 筆本頁 findings，已修正至 0。

## 驗證輸出節錄

- v1 殘留複查：`rg 'nautilus_trader\.(model|common)\.' <頁>` exit 1（無命中；譯註 2 主張成立）
- link_check（最終）：`[OK] link_check: 1838 link(s) all resolve` exit 0
- term_gate（最終）：`[OK] term_gate: 324 strict B-pairs, 0 bare occurrences` exit 0（本頁 0 findings）
- 迭代過程：首次 term_gate exit 1（5 findings＝本頁 4＋order_fill_voided 1）→ 修 Ruff 句式＋譯註 3 括注 → 0 findings
- 依模板約定未跑 `--drift --en-ref`（dirty tree fail-closed，commit 後主 session 統一驗）

## 並行變更聲明

工作期間平行工單修改：`data-and-venues.md`、`order_fill_voided.md`、`concepts/index.md`、`synthetics.md`、`benchmarking.md`（＋三份新 receipt）。首次 term_gate 的 order_fill_voided「作廢（void）」finding 為該 worker 中間態，第二次跑已消失＝非本頁處置；link_check 兩次皆 1838 links 計數穩定。

## 模板反饋

- Divio 詞對 zh 成分「解說」會誤中「註解說明」類日常複合（「參考」已入 SKIP_ZH，「解說」未入）——本案以句式改寫繞過，建議「解說」入 SKIP_ZH 或 term_gate 加詞邊界判定。
- 模板未明示「頁內 zh 側既有 defect」處置授權：本案兩處（Ruff 殘留括注、過時譯註）都在目標頁內且其中一處阻礙 gate 全綠，採「修＋記偏差」；若往後要限縮為只動 hunk，建議模板明示規則。
