# consistency 六維單檔檢查：how_to/write_rust_strategy.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/how_to/write_rust_strategy.md` | **評分**: 94/100

檢查基準：全文完整讀取（ZH 207 行、EN 193 行，非 diff）；對照 EN 原文 `docs/how_to/write_rust_strategy.md`；本頁為 wave-plan 底冊 **0 drift 頁**（0/0）——freshness 以三方 blob 對比機械驗證（§0）；5 個 code fence 逐位元組比對（5/5 相同）；ZH 12 標題＝EN 9 內容標題＋導讀／正文／譯註模板層；1 條內容 EN echo blockquote whitespace-normalized 比對（verbatim）；方法清單三組（order factory 13 項／native handle 7 項／管理方法表 9 列）逐項對照；U+2011／NBSP 掃描。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱最後對齊 `acda73b3e2`（無 EN blob 行，與 write_rust_actor 同為 blob 慣例前格式）：`git rev-parse acda73b3e2:docs/how_to/write_rust_strategy.md`＝`f66d301e4004bf155519aee925b3c4d498b244fd`；`55c0e82053:…`＝同值；`git hash-object docs/how_to/write_rust_strategy.md`＝同值——**三方一致，零 drift**，freshness 宣稱準確。
- code fence：5/5（rust×5）與 EN **逐位元組相同**——含 `nautilus_strategy!(MyStrategy, { … })` hook block。
- U+2011／NBSP 0 命中；corpus gate link_check 1986（exit=0）／term_gate 336 pairs 0 bare（exit=0）。

### 1. 自洽性 ✅（L166-168 重複括注 ×2 除外）

- 「strategy＝actor＋委託（order）管理」二分貫穿：導讀 8、正文 12、DataActor 節（91「資料處理與 actor 完全相同」）、hook 節分工（`Strategy` hook 一個 block／`DataActor` handler 另一個 impl block，167-168）——與 actor 頁三層分工敘事銜接一致。
- 門面（facade）詞形 6 處全形一致；order factory 方法 13 項清單（115-127）與管理方法表 9 列（184-192）識別字（`submit_order`/`submit_order_list`/`modify_order(s)`/`cancel_order(s)`/`cancel_all_orders`/`close_position`/`close_all_positions`）兩處無變體。
- 譯註 2 條（order_id_tag 連字號因果；macro 不 deref 設計意圖）與正文 48-50、73 互證一致。

### 2. 矛盾性 ✅

- order_id_tag 敘事鏈封閉：「tag 附加到所有客戶端委託（order） ID（client order ID）避免碰撞」（44-46）→「不能含連字號，因為 runtime 之後會從 strategy ID 中以連字號分隔的最後一段把它讀回來」（48-49）→「無效 tag 讓 `StrategyCore::new` panic；`new_checked` 當錯誤處理」（49-50）——EN 35-42 同構；譯註 1 重述無漂移。
- 「macro 不會讓你的 strategy 或其 `StrategyCore` deref 到 runtime 內部」（73↔EN 66）與原生 handle 七項「暴露的是借用的 runtime 狀態，只留在 engine、runtime、註冊、PyO3、testkit 或明確對延遲敏感的原生程式碼」（156-157↔EN 150-151）互補不矛盾；與譯註 2（強制走門面保可攜性）三方一致。
- 與 actor 頁銜接：正文 13-14「請先閱讀 Write an Actor (Rust)」＝EN 5；兩頁 native-traits 錨點（`#native-traits`／`#dataactornative-methods`）共用，本頁多 `#strategynative-methods`。

### 3. 順序 ✅

- EN 9 個內容標題在 ZH 1:1 同序：定義 struct→實作建構子→接上 core 並實作 Debug→實作 DataActor trait→原生 runtime 存取→覆寫 Strategy hook→委託（order）管理方法→完整範例；加導讀／正文／譯註模板層，無跳級。
- 無 directive（兩側皆 0）。

### 4. 自包含 ✅

- 連結全解析：`write_rust_actor.md`（正文＋導讀兩處）、`concepts/strategies.md`、`concepts/rust.md` 三錨點（#native-traits／#dataactornative-methods／#strategynative-methods）、`run_rust_backtest.md`（導讀）、`EmaCross`/`GridMarketMaker` GitHub 絕對 URL——corpus gate 1986 覆蓋。
- 完整範例兩條各附一行定位（雙 EMA 交叉含指標整合／網格造市層數與重新報價（requote）可配置）＝EN 190-193。

### 5. 精準度 ✅（L166-168 重複括注 ×2 除外）

- code fence 5/5 逐位元組（第 0 節）；`MY_STRAT-001`／`order_id_tag: Some("001".to_string())`／`Quantity::from("1.0")`／`self.order().market(...)` 七個 `None` 參數／`submit_order(order, None, None, None)` 逐字。
- `nautilus_strategy!` 段（71-74↔EN 63-68）：原生接線供註冊與 `Strategy` trait impl／預設委派 `core` 欄位＋第二引數例外／不 deref／加 `config()` 回傳原 `StrategyConfig`——四要素逐點。
- 管理方法表 9 列（184-192↔EN 178-186）逐列：動作欄譯文（送出/修改價格數量或觸發價/取消特定/取消經篩選一組/取消某商品所有/市價平掉部位/平掉所有未平倉）要素齊；連動委託（contingency order）＝B:78、造市（market making）＝B:79、重新報價（requote）＝B:132。
- EN echo ×1（153-154）verbatim MATCH；譯文（142-143）要素齊。
- 導讀宣稱（學習軸 actor 之後回測之前；hook 覆寫 block；方法表）逐一有正文對應節。

### 6. Signal/Noise ✅

- High Signal 充分：order_id_tag 連字號限制的因果與 panic/checked 二擇、macro 不 deref 的隔離設計、hook 與 DataActor handler 分 block 的接線規則、native handle 的適用域列舉——譯文未稀釋。
- Low Noise 控制良好：fence 為 EN 逐字鏡像；三組方法清單為參考核心；譯註 2 條可稽核。
- 引用語法全部 `[描述](path)` 形。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（字面） | 166-168 | 「…事件的處理器（handler）<br>（handler）），請以一個 block 傳入…`DataActor` 的處理器（handler）<br>（handler）請留在…」——**同一節內兩處**換行重複括注「處理器（handler）（handler）」，渲染可見；EN 無對應物，屬編輯殘留（與 run_rust_backtest L47-48、write_rust_actor L103-104 同一族系，本頁是唯一雙發頁）。修法＝各刪行首「（handler）」（兩行編輯）。 |
| 🟢 | 精準（檔頭格式） | 3 | 檔頭僅「最後對齊 `acda73b3e2`」無 `EN blob:` 行（blob 慣例前格式）；本檢查已機械補驗三方 blob 一致（§0）。可隨下批統一補寫。 |

### 改善建議

1. （🟡 待修）L167 刪「（handler））」中的重複項收斂為「（handler））」單層（即刪行首「（handler）」）；L168 行首刪「（handler）」——兩處一行編輯。
2. （🟢 可選）檔頭補 `EN blob: f66d301e…` 行（本報告已代驗值）。

### 結論

六維通過（自洽／精準各帶字面層項）；無 🔴、1 🟡（雙發）、1 🟢。0 drift 頁 freshness 以三方 blob（acda73b3e2＝55c0e82053＝working tree）機械證實。機械基礎：5/5 fence 逐位元組、9:9 標題同序、echo verbatim、三組方法清單逐項、U+2011/NBSP 零命中、link_check 1986／term_gate 336 雙綠。🟡 與另兩頁屬同族系編輯殘留（三頁四處），建議主 session 單一 fix 批一次收斂後複驗。

### 機械驗證證據表

| # | 項目 | 命令 | 結果 | exit |
| --- | --- | --- | --- | --- |
| 1 | 0 drift 三方 blob | `git rev-parse acda73b3e2:…`／`55c0e82053:…`／`git hash-object docs/how_to/write_rust_strategy.md` | 三值同＝`f66d301e…` | 0 |
| 2 | code fence 逐位元組 | pagecheck 腳本 | 5/5 相同 | 0 |
| 3 | 標題序列 | fence 排除枚舉 | 9:9 同序＋3 模板層 | 0 |
| 4 | EN echo blockquote | whitespace-normalized 子串比對 | 1/1 MATCH | 0 |
| 5 | U+2011／NBSP | `rg $'\u2011'`／`rg $'\u00a0'` | 0 命中 | 1 |
| 6 | corpus 連結 | `link_check.py` | `[OK] 1986 link(s) all resolve` | 0 |
| 7 | corpus 術語 | `term_gate.py` | `[OK] 336 strict B-pairs, 0 bare occurrences` | 0 |

---

*READ-ONLY 聲明：本報告僅寫入 `ai-analysis/reports/docs-zh-reconciliation/consistency/howto-write-rust-strategy.md` 一檔；未修改任何頁面、glossary、README、receipt 或其他檔案（🟡 項依工單 READ-ONLY 約束不代修，回報主 session）。暫存輸出位於 `.agent-tmp/final-cons/`。*
