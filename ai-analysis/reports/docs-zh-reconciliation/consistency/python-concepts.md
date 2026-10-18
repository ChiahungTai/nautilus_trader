# 文檔品質檢查報告 — concepts/python.md

**檔案**: `ai-analysis/docs-zh/concepts/python.md`（116 行，working tree 未 commit 版本，W2b 新頁批）
**基準**: EN `docs/concepts/python.md`（152 行，blob `b80dfebf74ca15c1dccc624cbda90a31e2f4361e`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔（flash）· 新頁批複驗
**整體評分**: **98/100**（🔴 0／🟡 0／🟢 1）

工單重點（與 dg/python.md 分工清楚）驗證成立，見第 1 節末。

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `b80dfebf…`；EN 檔乾淨 → **對齊新鮮** |
| 標題對位 | 結構腳本（略過 導讀/譯註） | **9/9 同序同級**（H1＋Runtime model→Runtime 模型＋User components→使用者元件＋Async execution→非同步執行＋Public API contract→公開 API 合約＋Ownership and lifecycle→所有權（ownership）與生命週期＋Support boundaries→支援邊界＋Choosing Python or Rust→選擇 Python 或 Rust＋Related guides→相關指南） |
| code blocks | fence 抽取 | EN 0 組、ZH 0 組——vacuous pass |
| 行內 token | 腳本反查 | EN 46 個（36 uniq）**0 missing**（`nautilus_trader._libnautilus`、`dispose_on_completion=False`、`OrderSide.NO_ORDER_SIDE`、`PositionSide.NO_POSITION_SIDE`、`LiveNodeHandle.stop()`、`node.dispose()` 等） |
| 表格列 | pipe 行計數 | **15/15**（層職責表 5＋元件表 6＋執行模式表 4，各含表頭分隔）——receipt「pipe 行 15=15」宣稱複驗成立 |
| term_gate | corpus 跑法 | **exit 0**（330 strict B-pairs, 0 bare occurrences） |
| link_check | corpus 跑法 | **exit 0**（1968 links all resolve）——含 `../../../MIGRATION_V2.md`（repo 根重算）、live.md#hosted-event-loops、rust.md#capability-matrix 錨點 |
| admonition | `rg '^:::'` | 1 組 `:::warning[Side 列舉相容性別名]` 與 EN 同位，內容逐義 |
| v1 殘留 | `rg "nautilus_trader\.(model\|common)\."` | 0 命中（譯註-3 宣稱成立；`nautilus_trader._libnautilus` 為 v2 頂層擴充路徑） |

## 檢查結果

### 1. 自洽性 ✅

- B 詞全頁一致：控制介面（control surface）12 行、門面（facade）／繫結（binding）／包裝器（wrapper）／訊息匯流排（message bus）逐次括注（18-26 行）、所有權（ownership）密集節（79-87 行）、回呼（callback）每次括注；A 詞 coroutine／task／executor／stub／factory／no-op 保留。
- 執行模式表的關鍵對比保留：`run()`「**返回**（Returns）」 vs `run_async()`「**resolve**」（51-52 行）——future 語義的 resolve 未誤譯為「返回」（receipt 易錯點 1 複驗成立）。
- **分工清楚（工單重點）**：導讀（8 行）顯式劃界——dg/python.md「是貢獻者向的 Python 開發慣例（程式碼風格、docstring、測試命名）——那是開發指南、回答『怎麼寫』；本頁是概念頁，回答『Python 程式碼在哪裡執行、誰擁有狀態、什麼是受支援的公開合約』」；譯註-1（114 行）再以「回呼（callback）同步執行 ↔ Tokio worker 不變量」補同一邊界兩面的銜接。與 dg-python.md 成稿（97/100 前批）詞形無衝突。

### 2. 矛盾性 ✅

- 公開 API 合約方向句（71 行）：「未出現在產生 stub 的 runtime 屬性，不屬於受支援的合約」＝EN "absent from the generated stubs is not part of the supported contract"——缺席即排除，方向未反轉（receipt 易錯點 3 成立）；「`.pyi` 不是獨立的 API 定義」（73 行）呼應不矛盾。
- 所有權三 bullet 三事實不可互換且在位（84 行）：狀態存取**拋出例外**／`is_running` 與 `handle()` **持續可用**／運行中 `dispose()` 是 **no-op 而非延後請求**（receipt 易錯點 2 成立）；`del node` 先於重新賦值的理由句（85 行「直接重新賦值會在釋放舊節點之前，就先建構替代節點」）逐字。
- 託管四步（60-63 行）與表格完成語義（51-52 行）無衝突；「lifespan 會建構節點的 ASGI 應用程式」初讀有歧義但文法解析正確（＝「其 lifespan 會建構節點的」ASGI 應用程式），限定語義與 EN 一致。

### 3. 順序（對照 EN）✅

9 標題同序；託管清單 ordered list 起始碼 `1.1.1.1.` 與 EN 相同；相關指南 6 條同序（EN 頁題保留英文、描述中譯＝rust.md 慣例）。

### 4. 自包含 ✅

- 全部 20 條連結解析（link_check 全綠佐證）；兩個錨點（live.md#hosted-event-loops、rust.md#capability-matrix）在 EN 檔驗存在；`../../../MIGRATION_V2.md` 相對深度正確（docs-zh/concepts → repo 根）。
- 檔頭三鏈一致。

### 5. 精準度 ✅

- Runtime 模型三層表逐欄＝EN 16-20；元件表四列＝EN 32-37；「阻斷式 I/O、模型推論或冗長計算會延誤市場資料處理與委託（order）執行」（41 行）＝EN 44；訊號處理欄「完成後還原訊號處理器（handler）」＝EN 141。
- 託管執行（hosted runs）四步對位 EN 69-75：擷取→等 `Running`→`LiveNodeHandle.stop()`＋await→`node.dispose()`，「取消會在傳播之前，先請求同樣的優雅關閉（graceful shutdown）」因果在位。
- 支援邊界三段＝EN 123-133：`nautilus_trader.adapters` 路徑、`LiveNodeBuilder`／`LiveNode.build`、唯讀快取視圖＋佇列輸出、獨立套件指向 python_adapters 頁。

### 6. Signal/Noise ✅

- 導讀一段完成三層＋分工＋對蹠頁座標；譯註三條皆可操作（頁域區分＋邊界兩面、詞語處理現況清單、v1 殘留聲明）。
- 無 code block 冗餘、無 API 簽名堆砌；表格逐欄譯且識別字原樣。

## 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（glossary 覆蓋） | 51-52、56 | 協調式關閉（coordinated shutdown）／佇列輸出（queued output）為 corpus 新詞（receipt 已登記候補）；頁面用法本身無誤，屬覆蓋缺口。 |

## 改善建議

1. （🟢 可選）coordinated shutdown／queued output 候補 glossary C 表（receipt 待辦已有）；無需頁面改動。
