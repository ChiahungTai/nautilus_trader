# Receipt：developer_guide/callback_dispatch（新頁全譯）

- 日期：2026-10-18
- 譯文：`ai-analysis/docs-zh/developer_guide/callback_dispatch.md`
- EN：`docs/developer_guide/callback_dispatch.md` @ `55c0e82053`（EN blob `8dc99cea1fef417167741603c3ea844499ac3a52`）
- 工單形態：新頁翻譯（非對帳）——照 `per-page-workorder.md` 步驟 2-5 套用（步驟 1 hunk 分類不適用新頁）

## 逐節分類與處置

新頁：EN 全部段落一律「B 新增段落（翻譯）」，無 A/C 分類、無待分流。

| 統計項 | EN | ZH | 備註 |
| ---- | -- | -- | ---- |
| 總行數 | 766 | 535 | CJK 密度差 |
| 標題 | 52（H1×1＋H2×14＋H3×25＋H4×12） | 55（＝EN 52 全覆蓋＋導讀／正文／譯註三個 house 節） | 逐節 1:1 對應已核（paste 對照） |
| 表格列 | 58 | 58 | 術語 8、實作限制 8、邊界圖 10、排空結果 5、ComponentAccessError 3、CallbackDispatchError 8、跨執行緒銷毀 2（各＋表頭分隔） |
| admonition | 12 行（6 個） | 12 行（6 個） | info×3／tip×1／warning×3；標題行含 B 詞者已括注（如 `:::warning 命令傳輸不是回呼（callback）預算`） |
| code fence | 1 塊（```text 序列圖） | 1 塊 | 圖內註釋中譯、識別符（S1/S2/S3/A/B/C/R）與箭頭保留 |

## 高風險段落要點（新頁版「C 類重譯要點」）

- **回呼序列實例（text 圖）**：三個不變量最易錯——S3(B) 排在 S2(A) 之後（巢狀發布不越前）；三次完成遞送計入 R；C 本身不消耗遞送預算。數字（三趟次、根 R）與箭頭結構逐字保留。
- **排空邊界設計（邊界圖 10 列）**：每列「既有整合／保留所有權與釋放／啟用證據」三欄語義不可互換——既有≠已驗證；「保持排隊」（queued）與「結算」（settles）的對比逐列保留。
- **CallbackDispatchError 表**：`Active` 是操作拒絕、不閂 fatal；`Stalled` 才閂。訊息欄為 runtime 逐字輸出，含 `{resource}`／`{operation}` 佔位符，保留原文不譯。
- **數字**：65,536（保留單位）、64 MiB（已知儲存）、1,048,576（每根鏈上限）逐字核對。
- **API／識別符**：`actor::drain_callbacks(budget)`、`run_with_mode`、`LiveNode::dispose`、`finish_startup_trader`、`publish_any`／`try_publish_any`、`with_chain`、`EventSender<T>`／`DispatchSender<T>`／`DispatchMessage<T>`、`abort_run`、`end_impl` 等保留原文。

## 詞彙決策（與 corpus 對照）

- dispatch＝派發、delivery＝遞送、handler＝處理器（handler）——依 actors.md 頁尾詞彙聲明（與 live／execution 家族一致）；callback＝回呼（callback）每次括注（本頁 105 次）。
- cleanup＝「清理」、teardown＝「清理（teardown）」——對映 EN 兩詞的區分（teardown 18 次逐次括注）。
- unwind／panic／abort／guard／runner／channel／future／task 依 glossary A 類保留英文（ffi.md 先例）。
- 已登錄詞沿用：排空（drain）、沖刷（flush）、啟用準則（activation criterion）、扇出（fan-out）、託管執行（hosted runs）、託管＝hosted、宿主（host）、重入自然化、繫結（binding）、在途（inflight）、惰性（lazy）、型別化發布（typed publish）、可失敗（fallible）。

## 新術語待辦（glossary 回補建議——本工單禁自改 glossary）

1. **queued callback dispatch requirements → 佇列回呼（callback）派發要求**（design_principles 節題；architecture receipt 曾提「待 callback_dispatch 頁定稿後回補」——本頁已定稿，回補條件滿足）。
2. admission→受理、ordinal→序號、slot→槽位、capture→捕獲（本頁域核心四詞；admission 與 glossary 既有「受理順序（admission order，adapter 語境）」同詞根不同義，建議分條）。
3. root→根（因果所有權語境；與 symbology「根代碼（root）」分條）。
4. retained work→保留工作、safe boundary→安全邊界、busy head→忙碌佇列頭、ancestry→譜系。
5. latch→閂住、runaway→失控、stalled→停滯、fatal→致命（dispatch 診斷家族）。
6. abandonment→棄置（hosted-run 語境）、standalone→standalone（獨立執行）、admission ticket→受理票券、quiescence→靜默、parity→一致性（後端語境）。
7. delivery＝「遞送」在 design_principles「佇列回呼（callback）派發要求」節正文有一處舊形「傳遞」（design_principles.md:135），與 actors.md 頁尾聲明及本頁不一致——待統一（他頁，本工單未動）。

## 待分流清單

無（新頁全譯，EN 內容無移出）。

## 未涵蓋變更＝零聲明

本工單僅動三檔：新頁 `ai-analysis/docs-zh/developer_guide/callback_dispatch.md`、`ai-analysis/README.md` 第 194 行（callback_dispatch ⬜→譯文✅）、本 receipt。EN 原文、glossary、其他頁零改動。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit 1＝corpus 預存 1 筆：`concepts/data/catalog.md: 「資料目錄」（data catalog）`（並行 worker 之 untracked 新頁，非本頁；首轮即在）。**本頁 findings＝0（硬要求達標）**；修正輪（本頁 5 處補注：邊界圖表頭所有權、譯註對帳改寫、惰性（lazy）、回呼（callback）排空、信封（envelope）情境）後複驗僅餘該他頁 1 筆。
- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0：`[OK] link_check: 1966 link(s) all resolve`。
- 原文同頁錨點全部改指 `../../../docs/developer_guide/callback_dispatch.md#<en-anchor>`（14 個 EN 錨點，含 `#callback-roots-and-budgets` 等；跨頁錨點 `design_principles#queued-callback-dispatch-requirements`、`architecture#cache`、`actors#lifecycle`、`rust#dataactornative-methods`、`plugins#boundary-rules` 已逐一在 EN 檔驗存在）。
- 依工單禁跑 `--drift --en-ref`（dirty tree fail-closed，commit 後由主 session 統一驗）。

## 並行變更聲明

工作期間 working tree 另有並行 worker 產物（未提交）：`ai-analysis/docs-zh/developer_guide/runtime_conformance.md`、`ai-analysis/docs-zh/concepts/python.md`、`ai-analysis/docs-zh/concepts/backtesting/simulation-modules.md`、`ai-analysis/docs-zh/concepts/data/catalog.md`、`receipts/python-concepts.md`，以及 `ai-analysis/README.md` 三列 ⬜→✅（python／simulation-modules／runtime_conformance）。README 編輯兩度撞並行寫入，重讀後第三度套用成功（僅動 callback_dispatch 列，無接觸其餘）。term_gate 尾端 1 筆 findings 來自上述 catalog.md（gate 掃全 corpus，計數差異歸因＝該並行新頁）。

## 模板反饋

- 新頁工單沿用對帳模板時，步驟 1（hunk 分類）整段不適用——建議派工模板為「新頁」形態時明示跳過步驟 1、檔頭直接寫 ref＋blob。
- term_gate 對 admonition 標題行（`:::warning <標題>`）視為正文——含 B 詞的標題需括注，本次靠 gate 首輪 findings 抓出（表格表頭 cell 同理）。可考慮寫進 per-page-workorder 的注意事項。
