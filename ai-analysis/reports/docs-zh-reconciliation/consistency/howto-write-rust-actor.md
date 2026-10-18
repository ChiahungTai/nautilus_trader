# consistency 六維單檔檢查：how_to/write_rust_actor.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/how_to/write_rust_actor.md` | **評分**: 95/100

檢查基準：全文完整讀取（ZH 173 行、EN 159 行，非 diff）；對照 EN 原文 `docs/how_to/write_rust_actor.md`；本頁為 wave-plan 底冊 **0 drift 頁**（0/0）——freshness 以三方 blob 對比機械驗證（§0）；6 個 code fence 逐位元組比對（6/6 相同）；ZH 12 標題＝EN 9 內容標題＋導讀／正文／譯註模板層；2 條內容 EN echo blockquote whitespace-normalized 比對（2/2 verbatim）；錨點目標（rust.md#handler-methods 等）解析；U+2011／NBSP 掃描。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱最後對齊 `acda73b3e2`（無 EN blob 行——本頁未被 w1 批次觸發，檔頭為 blob 慣例前格式）：`git rev-parse acda73b3e2:docs/how_to/write_rust_actor.md`＝`5e0c6abdcd0cfc52000d098996bbedd3426f9d76`；`git rev-parse 55c0e82053:docs/how_to/write_rust_actor.md`＝同值；`git hash-object docs/how_to/write_rust_actor.md`＝同值——**三方一致，舊對齊基準至今零 drift**，freshness 宣稱準確（indexed identity 對比）。
- code fence：6/6（rust×6）與 EN **逐位元組相同**——含 `nautilus_actor!` 接線、`DataActorConfig`/`DataActorCore::new` 建構子、`impl DataActor` 兩 handler、BacktestEngine/LiveNode 註冊對。
- U+2011／NBSP 0 命中；corpus gate link_check 1986（exit=0）／term_gate 336 pairs 0 bare（exit=0）。

### 1. 自洽性 ✅（L103-104 重複括注除外）

- 三層分工敘事貫穿：使用者 struct（自有狀態）／`DataActorCore`（runtime 狀態）／`nautilus_actor!`（接線）——導讀 8、定義 struct 節（20-21）、接上 core 節（63-64）、譯註 2 四處同口徑。
- 門面（facade）詞形 7 處（8、21、65、103、108、122、172）全形一致；處理器（handler）詞形 5 處一致（除 🟡 重複括注處）；處理器（handler）＝glossary B 表詞（rust.md/concepts 家族同形）。
- guard 三規則（152-154）與譯註 1（guard 保留原文理由＋指向 Runtime invariants）互證；`ActorRef`／registry＝登錄表（registry）B 詞形一致（148、157）。

### 2. 矛盾性 ✅

- 「一般回呼（callback）不會呼叫產生的原生存取器；請在 `self` 上使用 `DataActor` 門面（facade）方法」（64-65）＝echo（67-68）＝原生 runtime 存取節（108「預設使用公開的 `DataActor` 門面（facade）。只有當…無法滿足、你需要一條明確的原生專用存取路徑時，才加上 `DataActorNative`」）——三處預設/例外方向一致。
- 唯讀屬性清單（112-115：config/actor_id/trader_id/is_registered）與 facade 方法清單（23-28：clock/cache/config/actor_id/trader_id/訂閱方法）劃分清晰——前者「唯讀屬性」、後者含訂閱，EN 16-21/106-109 同構不矛盾。
- 「這些型別不會跨過 Python 邊界，因此可攜的 actor 應使用門面（facade）方法，例如：clock()/cache()」（122-127）與 strategy 頁同款敘事（可攜性理由）家族一致。

### 3. 順序 ✅

- EN 9 個內容標題在 ZH 1:1 同序：定義 struct→實作建構子→接上 core 並實作 Debug→實作 DataActor trait→原生 runtime 存取→註冊 actor→guard 安全性→完整範例；加導讀／正文／譯註模板層，無跳級。
- 無 directive（兩側皆 0）。

### 4. 自包含 ✅

- 連結全解析：`concepts/actors.md`、`concepts/rust.md`（含 `#handler-methods`／`#native-traits`／`#dataactornative-methods` 三錨點）、`developer_guide/rust.md#runtime-invariants`、`BookImbalanceActor` GitHub 絕對 URL——corpus gate 1986 覆蓋。
- 譯註 2 封閉「完整適用性矩陣在 concepts/rust」的指向；讀者照 fence 序（struct→ctor→macro→handler→註冊）可完整走通。

### 5. 精準度 ✅（L103-104 重複括注除外）

- code fence 6/6 逐位元組（第 0 節）；`SPREAD_MON-001`、`DataActorConfig { actor_id: Some(...), ..Default::default() }`、`on_quote` 的 `ask_price.as_f64() - bid_price.as_f64()` 與 `log::info!("Spread: {spread:.5}")` 逐字。
- prose 對位：`nautilus_actor!`「預設委派給名為 `core` 的欄位；若欄位名不同，請傳入第二個引數」（63-64↔EN 56-58）；blanket `Actor`/`Component`＋Debug 手動或 derive（70-71↔EN 61-63）；handler 皆有 no-op 預設＋回傳 `anyhow::Result<()>`（85-86↔EN 77-79）。
- guard 三規則（152-154↔EN 145-147）逐條：以 ID 查找不快取 `ActorRef`／作用域結束前 drop 不存欄位／不跨 `.await`；「訂閱方法已正確處理：擷取 actor ID 並在回呼（callback）閉包內執行查找」（156-157↔EN 149-150）。
- EN echo ×2（67-68、127-128）verbatim MATCH。
- 導讀宣稱（不管理委託（order）的最小 actor；`SpreadMonitor` 訂閱 quote 記錄買賣價差（bid-ask spread）＝B:128；下一步 strategy）與正文 12-13 及 strategy 頁互連一致。

### 6. Signal/Noise ✅

- High Signal 充分：facade vs `DataActorNative` 取捨、Python 邊界可攜性、guard 三規則（併發安全）、macro 不提供 deref 的設計意圖（strategy 頁譯註同源）——譯文未稀釋。
- Low Noise 控制良好：fence 為 EN 逐字鏡像；EN echo ×2 為 corpus 慣例；譯註 2 條皆可稽核。
- 引用語法全部 `[描述](path)` 形。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（字面） | 103-104 | 「所有可用的處理器（handler）<br>（handler）請見…」——換行處**重複括注**「處理器（handler）（handler）」，渲染可見；EN 無對應物，屬編輯殘留（與 run_rust_backtest L47-48、write_rust_strategy L166-168 同一族系）。修法＝刪行首「（handler）」（一行編輯）。 |
| 🟢 | 精準（檔頭格式） | 3 | 檔頭僅「最後對齊 `acda73b3e2`」無 `EN blob:` 行——blob 慣例（模板步驟 3）導入前格式；本檢查已機械補驗三方 blob 一致（§0），freshness 實質成立。可隨下批統一補寫 blob 行。 |

### 改善建議

1. （🟡 待修）L104 行首刪「（handler）」。
2. （🟢 可選）檔頭補 `EN blob: 5e0c6abd…` 行，與 corpus 現行格式對齊（本報告已代驗值）。

### 結論

六維通過（自洽／精準各帶 1 項字面層）；無 🔴、1 🟡、1 🟢。0 drift 頁 freshness 以三方 blob（acda73b3e2＝55c0e82053＝working tree）機械證實。機械基礎：6/6 fence 逐位元組、9:9 標題同序、2/2 echo verbatim、U+2011/NBSP 零命中、link_check 1986／term_gate 336 雙綠。🟡 為一族系編輯殘留（三頁四處）的一處，建議主 session 一次 fix 批收斂；修後複驗路徑清晰。

### 機械驗證證據表

| # | 項目 | 命令 | 結果 | exit |
| --- | --- | --- | --- | --- |
| 1 | 0 drift 三方 blob | `git rev-parse acda73b3e2:…`／`55c0e82053:…`／`git hash-object docs/how_to/write_rust_actor.md` | 三值同＝`5e0c6abd…` | 0 |
| 2 | code fence 逐位元組 | pagecheck 腳本 | 6/6 相同 | 0 |
| 3 | 標題序列 | fence 排除枚舉 | 9:9 同序＋3 模板層 | 0 |
| 4 | EN echo blockquote | whitespace-normalized 子串比對 | 2/2 MATCH | 0 |
| 5 | U+2011／NBSP | `rg $'\u2011'`／`rg $'\u00a0'` | 0 命中 | 1 |
| 6 | corpus 連結 | `link_check.py` | `[OK] 1986 link(s) all resolve` | 0 |
| 7 | corpus 術語 | `term_gate.py` | `[OK] 336 strict B-pairs, 0 bare occurrences` | 0 |

---

*READ-ONLY 聲明：本報告僅寫入 `ai-analysis/reports/docs-zh-reconciliation/consistency/howto-write-rust-actor.md` 一檔；未修改任何頁面、glossary、README、receipt 或其他檔案（🟡 項依工單 READ-ONLY 約束不代修，回報主 session）。暫存輸出位於 `.agent-tmp/final-cons/`。*
