# Receipt：developer_guide/testing.md 對帳（W2a 尾批 B）

- 目標頁：`ai-analysis/docs-zh/developer_guide/testing.md`（EN `docs/developer_guide/testing.md`）
- 對齊基準：`709d414aa8` → `55c0e82053`（EN blob `eac2fdeca8f3039c98646622792f13d1cb541d24`）
- diff 規模：108+/85−（193 行 tier）；檔頭已寫入新基準＋blob
- 頁域要求：測試語彙與 spec_exec／spec_data 成稿對照——本輪新引入詞經 glossary 核對（fixture=夾具（fixture）、loopback=回送（loopback）皆 B 類每次括注；訂閱／退訂、機密 C 類自然化；worker／channel／pytest-xdist／transcript 生態詞保留英文），無結論不明項；一次性詞已入 glossary 者全部沿用
- 日期：2026-10-17

## 逐節分類→處置

分類統計：A×14｜B×3｜C×7（共 24 個 hunk/處置單元；節級就高原則已套用）。

| 節 | 類 | 處置 |
| -- | -- | ---- |
| 開頭段落＋EN 引文 | C | EN 棄 "Our"、"A healthy suite"、"living examples that clarify"；zh 重譯（刪「活的範例／釐清」）；引文塊同步為新句 "They document intended behavior, ..." |
| 測試政策 intro | A | 僅斷行重排（where possible; → .），譯文不變 |
| 機制階梯 intro | C | prose 改 1./1. 四項偏好順序清單；「下一層不再能偵測」修為「該層」（EN the layer below → that layer 修正）；zh 照原文保留 `1.` 標記 |
| 機制階梯表 | A | U+2011 不連字號正規化＋Behaviour→Behavior，zh 無對應詞，不變 |
| 形式驗證段落 | – | EN 未變 |
| 投影規則 intro | A | reword（warrants→do not need；at module granularity→to each module），語義不變，既有譯文相容 |
| 何時不該加覆蓋 | A | 首 bullet 分號改句號，語義不變 |
| DST 準備（兩 hunk） | A | 斷行／句式重排，語義不變 |
| 屬性測試／模糊測試 bullet | A | `**Use cases:**` 冒號移位，zh 不變 |
| 模糊測試 publish=false 段 | C | 「保留給需要…的 fuzz target」改「僅保留給『其依賴不得進入…』的 fuzz target」（EN 加 only）；LighterPornin 例句獨立成句 |
| 執行測試 intro | B | 新段全文翻譯：`check_test_network.py` 經 `make test-scripts` 的 CI 網路檢查＋**檢查限制**（啟發式邊界） |
| Python 測試 | B＋A | 新翻 pytest-xdist 平行段（worker/CPU 上限 32＋`PYTEST_XDIST_AUTO_NUM_WORKERS`）；debug/release 段 reword 語義不變；引文塊 Those→These 同步 |
| Rust 測試 | B＋A | 新翻「執行完整套件前先準備大型測試夾具（fixture）」前置行（連結 test_datasets.md#dataset-categories）；`--features` 字面清單改 `"$(bash scripts/cargo-features.bash)"`；info 塊刪「nextest 的」＋段落分裂同步 |
| Rust doctests | A＋C | features 命令同步（A）；「CI 在觸及 Rust 的 PR 上執行＋pre-flight 包含」改「排程的 `nightly-tests` workflow 以 Python 3.13 與 3.14 執行」（C，事實變更；對照 `.github/workflows/nightly-tests.yml` L142-149 doctests matrix 屬實） |
| 以可選 feature 測試／IDE 整合 | – | EN 未變 |
| 測試風格／一般（log bullets） | C | 「不要擷取日誌」絕對禁令改為兩 bullet：行為測試斷言回傳值／狀態／副作用；僅當日誌本身是合約才擷取（排機密＋保留診斷脈絡＋序列化＋join 發射 task＋避免整份 transcript 斷言）；舊 EN 引文塊（"Log capture in tests is fragile…"）隨句消失移除 |
| Python 測試風格／Rust 風格 | – | EN 未變 |
| 等待非同步效果 | C | 整節重寫：wait_until_async 優先 → 通知 channel／測試擁有事件優先＋兩步驟（先訂閱再讀權威狀態／每次通知後重查）＋wait_until_async 為無訊號退路＋固定 sleep 僅限時間窗口本身受測 |
| mock | A | reword（when you need→only to；you're actually testing→you test），語義不變 |
| 程式碼覆蓋率 | C | 刪 codecov 上傳句（EN 隨 f207a69 移除）；「測試誘發的傷害（test induced damage）」表述改「只為了測試而改變架構」；三段併兩段 |
| 排除於覆蓋率之外 | – | EN 未變 |
| 對 Rust 測試除錯 | A | behaviour→behavior，zh 不變 |
| 對 Python 與 Rust 除錯 | A | code block 刪 `UV_PROJECT_ENVIRONMENT=../.venv \` 行；「啟動＋附接」prose 改 1./1. 清單 |
| 測試層矩陣 | A | `crates/data/tests/engine.rs` → `crates/data/tests/integration/engine/` ×2（路徑已驗存在）；Python Actor 兩列分號改句號 |
| 新增資料型別 | A | DataEngine 路徑同步 ×1 |
| 譯註（zh-only） | – | 譯註 1 擴及全部 `1.` 清單；譯註 3 刪 test induced damage／limit order（已不在頁面）、新增 worker／pytest-xdist、channel（通知語境）、transcript（日誌語境） |

## C 類重譯要點（每節最易錯三件事）

- **開頭段落**：①「活的範例（living examples）」已被 EN 刪除，照舊譯會多出 EN 沒有的宣稱；②引文塊須換成新 EN 句，否則引的是不存在的原文；③"before production" 不是「到達 production 之前攔截」的舊結構，改併入三連句。
- **機制階梯**：①清單四項的先後順序是偏好順序（type system 最優），不可重排或併句；②「該層」vs 舊譯「下一層」——EN 修正了指涉對象，照舊譯會保留 EN 已修掉的歧義；③四項各自的限定語（API 邊界／內部／健全性關鍵或常開）逐項對位，不可串接。
- **模糊測試 publish=false 段**：①「僅保留給」的 only 是新加的排他條件，漏譯會放寬套件用途；②限定對象從「需要此類依賴的 target」改為「其依賴不得進入已發布圖的 target」——修飾方向反轉；③Lighter 例句獨立成句，語氣是例證（就是這樣一個依賴）而非列舉尾巴。
- **Rust doctests 段**：①舊譯兩個事實（PR 觸發、pre-flight 包含）已全部失效，保留任一都是錯的；②新事實是「排程的 nightly-tests workflow＋Python 3.13/3.14 兩版」——版本數字逐字核對（nightly-tests.yml L147-149 實證）；③「排程的」對應 scheduled（rust.md 先例「排程的夜間測試」），workflow 名 `nightly-tests` 保留原文。
- **測試風格 log bullets**：①EN 從絕對禁令轉為條件式許可——「只有當日誌本身是合約時才擷取」，把禁令譯成絕對會與新政策矛盾；②「機密不存在」是斷言標的（secret absence），不是「不存在的機密」；③transcript 是日誌逐字記錄語境（glossary 的 wire 記錄（transcript）是 spec 語境，不同義），保留英文。
- **等待非同步效果**：①新首選是通知 channel／測試擁有的事件，wait_until_async 降為退路——主從對調，照舊譯開頭會把退路譯成首選；②兩步驟有嚴格順序（先訂閱再讀；每次通知後重查），順序是避免遺漏轉移的關鍵；③固定 sleep 的例外條件是「時間窗口本身是被測對象」，不可譯成「測試逾時」。
- **程式碼覆蓋率**：①codecov 句是刪除不是改寫——zh 須刪句而非改譯；②「測試誘發的傷害（test induced damage）」是 EN 已棄用的引語，須整個表述換成「只為了測試而改變架構」；③"sacrificing error handling" 的修飾對象從「恰當的錯誤處理」收緊為「錯誤處理」。

## 新術語待辦（glossary 未收，建議裁決）

- `check_test_network.py`／`fork-RPC`／`live 測試開關`（live-test switches）：一次性 CI 檢查語彙，建議隨 CI 語彙條目一併裁決。
- `transcript`（日誌逐字記錄語境）：glossary 既有 "wire 記錄（transcript）" 為 spec 語境；本頁 log 語境保留英文，建議 glossary 該條加註語境區分。
- `notification channel`（通知 channel）：channel 已入 A 類生態詞，此複合詞無需新條，僅備查。
- `pytest-xdist`／`worker`：生態詞保留英文（worker 已入 A 類），無需新條，備查。

## 待分流清單

無（EN 內容無移往他頁者；codecov 句屬刪除，非搬移）。

## 未涵蓋變更＝零聲明

`git diff 709d414aa8..55c0e82053 -- docs/developer_guide/testing.md` 全部 20 個 hunk 均已分類處置（對應上表 24 個處置單元），無未分類 hunk。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1821 link(s) all resolve`，exit=0（corpus 全綠）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → `[OK] term_gate: 302 strict B-pairs, 0 bare occurrences`，exit=0（corpus 0 findings，含本頁 0 findings 硬要求達成）。
- 殘留檢查：`rg "pre-flight|codecov|test induced|測試誘發|arrow,ffi,python,high-precision|UV_PROJECT_ENVIRONMENT|A healthy suite|Log capture in tests is fragile|任意 sleep|tests/engine.rs"` 對本頁僅命中 line 28「下一層」（Testing policy intro 未變區，EN 原文即 "the layer below cannot reach"，正當保留），其餘零命中。
- 事實抽查：`nightly-tests.yml` L142-149（doctests job，Python 3.13/3.14 matrix）、`Makefile` L1405-1408（xdist worker 上限）、`crates/data/tests/integration/engine/`（目錄存在）、`scripts/cargo-features.bash`（存在）、commit f207a69（codecov 移除）均與新譯文一致。
- 禁跑 `--drift --en-ref` 已遵守（dirty tree fail-closed，留給主 session commit 後統一驗）。

## 並行變更聲明

工作期間 working tree 有其他 W2a 並行工單的修改：多個 docs-zh 頁面（actors／architecture／backtesting／events／options／orders／positions／rust／design_principles）、`ai-analysis/scripts/term_gate.py` 與 `test_term_gate.py` 本身、以及多份未追蹤 receipt。上述 gate 計數（1821 links／302 B-pairs）是含並行修改後的 corpus 總數；本工單只動 `ai-analysis/docs-zh/developer_guide/testing.md` 與本 receipt，gate 結果若與其他 receipt 數字不同，歸因於並行變更的計數漂移。
