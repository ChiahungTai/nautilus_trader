# consistency 六維單檔檢查：execution/index.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/execution/index.md` | **評分**: 93/100

檢查基準：全文完整讀取（604 行，非 diff）；對照 EN 原文 `docs/concepts/execution/index.md`（667 行）；待分流小節依工單以「已知暫態＋譯註標示」基準檢查其內部自洽；技術宣稱（config 欄位、enum 值、事件主題、API import）逐項對照 Rust/Python 原始碼機械驗證；連結與錨點逐條解析。檢查日期：2026-10-17。

### 0. 對齊宣稱機械驗證（前置）

- `55c0e82053` 存在（`Release Rust crates 0.66.0 and Python package 2.0.0rc7`）。
- EN blob 宣稱 `d67d969fe7…` 與實算一致：`git hash-object docs/concepts/execution/index.md` = `d67d969fe7a7df53e993bdf695c0393dac832347`，且等於 `git cat-file blob 55c0e82053:docs/concepts/execution/index.md | git hash-object --stdin`——工作樹 EN 與對齊 commit 零 drift，freshness 宣稱準確。
- 待分流段的來源宣稱屬實：`git show 27dacca2c9^:docs/concepts/execution.md`（restructure 前）確有 `## Command outcomes` 完整節，停放譯文與該來源逐段吻合（含「For modify or cancel preparation…」開頭句與兩句合成的批次回應段）。

### 1. 自洽性 ✅

- glossary 術語全篇落實且零變體：`委託（order）`／`部位（position）`／`成交（fill）`／`金融商品（instrument）`／`對帳（reconciliation）`／`超額成交（overfill）`／`作廢（void）`／`執行演算法（execution algorithm）`／`撮合引擎（matching engine）`（glossary 55-58、115、274-275、281）；`持倉`／`倉位`／`訂單`／`對賬`／`執行用戶端`／`風險引擎`／`成交單` 掃描均 0 次。
- denied/rejected 二分（glossary 270-271「NT 的刻意區分」）全篇嚴格維持：主文、GENERATED 表說明欄、失敗事件表（停放段）均用「拒絕（denied）」＝本地、`OrderDenied`；「駁回（rejected）」＝venue 端、`OrderRejected`／`OrderModifyRejected`／`OrderCancelRejected`；第 544 行譯註明文宣示此區分，與用例一致。
- W0 搬移內容（OMS／風控／超額／作廢族）與 Pilot 新譯節（全數取消路由、whole-position、跨週期重放）用詞銜接無縫：帳戶選擇順序表（risk engine 節）與全數取消解析順序（cancel-all 節）各自獨立成文，未混用「所選帳戶」語義——兩處 `[所選帳戶](#帳戶選擇account-selection)` 回指一致。
- 「在途」英文註記三形並存：主文 `in flight`（325 行，述語）／`in-flight`（312 行，形容詞）各對應 EN 同位置同形態（EN 372 `in-flight states`／389 `in flight`），屬忠實映射；停放段 `inflight`（572、595、598 行）為 rc7 前譯文原樣保留（見 🟢-1）。

### 2. 矛盾性 ✅

- 語義敏感節交叉核對無矛盾：OMS 表（四策略×venue 組合）↔ `UNSPECIFIED` 定義 ↔「所有權缺失時 fill 用 `NETTING`」；交易狀態表 `ACTIVE=1`/`REDUCING=2`/`HALTED=3` 與 `crates/model/src/enums.rs:2115-2121`（Active=1, Reducing=2, Halted=3）一致，且 `TRADING_HALTED`／`TRADING_STATE_REDUCING` GENERATED 說明與表行為一致。
- whole-position 豁免表（8 列）與資格條件清單（8 條）逐項對應無遺漏；`REDUCING` 資格條件與 `TRADING_STATE_REDUCING` 代碼說明（「僅允許符合資格的 reduce-only 提交」）互證一致。
- 超額成交：`allow_overfills` 表、數量提高規則（452 行）、`overfill_qty` 追蹤、重複成交偵測四欄比較、價格重述不動數量——五段互不矛盾，且與 EN 逐句對齊；`allow_overfills` 預設 `False` 與 `crates/execution/src/engine/config.rs:65`（`#[builder(default)] pub allow_overfills: bool`）一致。
- 作廢成交：`OrderFillVoided` 只更正數量、價格調整走同 `trade_id` 新 `OrderFilled`（517 行）與重複成交偵測的「新價格＝價格重述」規則（458、469 行）語義銜接一致；`LiveExecutionEngineConfig` 永遠攜帶重放日誌（154 行）與 `crates/live/src/node/config.rs:548`（`carry_replay_events_on_reopen: true` 無條件轉換）一致。
- 停放段 vs 主文 stub 無矛盾：「重試耗盡後套用合成終態對帳事件」（325 行）＝停放段「配置的重試上限之後套用終態對帳事件」（595 行）；停放段失敗事件表與主文「委託（order）拒絕（denied）原因」節的 denied/rejected 歸屬一致。
- 停放段 EN blockquote（583-584、588-589 行）＋中譯的成對形態＝corpus「金句 blockquote」慣例（`ai-analysis/README.md` 連結與錨點慣例節：原文關鍵句以 `>` 保留）；blockquote 僅引關鍵句、譯文含完整句，屬慣例內的非對稱，非矛盾。

### 3. 順序 ✅（含 1 個 🟡）

- 章節層級與新 EN 骨架 1:1：EN 全部 27 個標題（Execution flow → OMS → OMS configuration → Custom position IDs → Position replay → Risk engine → Account selection → Whole-position exits → Trading state → Execution algorithms → Cancel-all routing → Command outcomes → Order denied reasons → Own order books → Safe cancellation queries → Overfills → How overfills occur → System behavior → Duplicate fill detection → Core engine path / Reconciliation path → Declined fill notification → Configuration → Fill corrections → How voided fills occur → Venue references → Related guides）在譯文中全數存在、順序一致；`###`／`####` 無跳級（#### 僅出現於 ### 之下：460-471、564 行）。
- corpus 模板節（導讀／正文／譯註／相關指南）位置與 sibling 一致；「譯註→相關指南」順序在 corpus 內兩式並存（synthetics/actors 同序；options/live/data/index 反序），非違反單一慣例。
- 待分流小節位於頁尾不阻斷主流程，位置合理；惟以 `###` 巢狀於 `## 相關指南` 之下，outline 上停放內容隸屬於「相關指南」，語義失準（見 🟡-2）。

### 4. 自包含 ✅

- 39 個 `docs/` 原文連結目標全數存在；15 個帶錨點連結逐一對照標題實測解析：`policies.md#command-outcomes`（`## Command outcomes`，72 行）、`policies.md#terminal-reconciliation-provenance`（256 行）、`reconciliation.md#reducing-external-positions`（305 行）、`reconciliation.md#runtime-checks`（768 行）、`orders/index.md#order-state-flow`（63 行）、`orders/advanced.md#order-lists`（12 行）、`positions.md#position-snapshotting`（247 行）、`adapters.md#reduce-only-execution-contract`（276 行）、`order_book.md#own-order-book`（184 行）、`configure_live_trading.md#continuous-reconciliation`（357 行）、`binance.md#futures-hedge-mode`（1661 行）、`binance.md#close-position`（562 行 `### Close position`）、`betfair.md#voided-fills`（665 行）、`polymarket.md#trades`（1190 行）、`order_fill_voided.md#contract`（19 行）——特別是頁尾待分流段與主文指向 policies 的兩個錨點均為實標題。
- 檔頭 `../../../glossary.md`→`ai-analysis/glossary.md`、`../../../README.md`→`ai-analysis/README.md` 存在；相對前綴深度符合 corpus 成文慣例（`ai-analysis/README.md` 連結與錨點慣例節：子目錄鏡像頁連原文 `../../../../docs/...`、連 glossary/README `../../../`）。
- 譯文內部連結一律連 EN 原文路徑＝README 明文慣例（「譯文內容中的內部連結一律連原文 docs/ 路徑」），本頁 39 連結全數合規。
- GENERATED 表完整：`BEGIN/END GENERATED: order-denied-reasons` 標記齊全，ZH 46 列＝EN 46 列，代碼欄逐列 diff 相同（`CODES-IDENTICAL`）；重產指令註解保留。
- 頁內錨點：`#執行流程`（導讀表）、`#帳戶選擇account-selection`（207、243 行，兩處）依 GitHub slug 規則對 `### 帳戶選擇（Account selection）` 求值相符；corpus 內譯文互連一律走 EN 路徑（sibling reconciliation.md 同款），無 inbound-ZH-錨點依賴。
- 譯註所指 receipts 檔 `ai-analysis/reports/docs-zh-reconciliation/receipts/execution-index.md` 存在。

### 5. 精準度 ✅（含 1 個 🟡）

逐項對照原始碼驗證，全部吻合：

- `from nautilus_trader.config import LiveExecutionEngineConfig`：`python/nautilus_trader/config/__init__.py:40` 確有 re-export 且列於 `__all__`——code sample import 路徑有效，與 EN sample 逐字同構。
- `RiskEngineConfig`/`LiveRiskEngineConfig` 的 `full_position_exit_venues`：`crates/risk/src/engine/config.rs:64` 存在，「預設為空」與同檔測試（`test_default_config_is_valid` 斷言 empty）一致。
- `OmsType` 三變體（`crates/model/src/enums.rs:1112-1118`：Unspecified=0/Netting=1/Hedging=2）與文檔「三個變體」敘述一致；`TradingState` 值見第 2 節。
- `Order.is_duplicate_fill()`：`crates/model/src/orders/mod.rs:404` 存在；比較欄位清單（trade_id/order_side/last_px/last_qty）與文檔一致。
- `events.order_fill_declined.{instrument_id}` 主題：`crates/common/src/msgbus/switchboard.rs:509`（`"events.order_fill_declined.{}"`）一致。
- `:::` directive 5 組（225、251、422、495、592 行）開閉成對（`:::` 行數 10=5 對）；code fence 6=3 對（1 Python＋2 mermaid，mermaid 內容與 EN 逐字相同）。
- 外部連結 8 條與 EN 完全相同（nasdaqtrader/nyse/cboe/cmegroup/betfair/polymarket/onixs＋nautilustrader.io API 參考）；站內絕對連結改寫為完整 URL 有譯註（542 行）且改寫事實核對屬實（EN 303 行 `/docs/python-api-latest/...` → ZH 255 行同 path 完整 URL）。
- 對齊宣稱見第 0 節；停放段忠實性見第 0 節。
- 🟡-1：譯註 547 行「對尚未翻譯頁面（execution/policies.md、concepts/live.md、orders/index.md 等）的連結指向 EN 原文」——事實過時：`ai-analysis/docs-zh/concepts/live.md`（對齊 `6eb86259e5`）與 `ai-analysis/docs-zh/concepts/orders/index.md`（對齊 `a878206761`）譯文已存在；且「未翻譯才連 EN」的因果表述與 corpus 實際慣例（一律連原文）不符。連結本身合規，僅譯註理由失準（見問題清單）。

### 6. Signal/Noise ✅

- High Signal 充分：導讀一段完成本頁定位（元件路由→風控清單→OMS→own book→overfill/void）並預告互補頁分工；denied/rejected 區分譯註（544 行）對讀者防混淆價值高且為 glossary 背書的刻意區分；停放段以譯註完整交代上游去向與回收計畫（546、562 行），暫態透明。
- Low Noise 控制良好：表格逐欄譯且欄位名/型別/代碼保留原文；mermaid 節點標籤、程式碼塊原樣不譯（README 慣例）；括注密度（委託（order） 等）屬 glossary 首現括注慣例的全篇機械化形態，與 sibling 一致。
- 引用語法：全部連結為 `[描述](path)` 形，無裸 URL（外部 URL 均為表格參考欄或譯註引文的正當承載）；無損壞語法。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準度 | 547 | 譯註「尚未翻譯頁面（execution/policies.md、concepts/live.md、orders/index.md 等）的連結指向 EN 原文」事實過時：`docs-zh/concepts/live.md` 與 `docs-zh/concepts/orders/index.md` 譯文已存在（各有對齊 commit）；且表述暗示「已翻譯頁應連 ZH 版」，與 corpus 慣例（`ai-analysis/README.md`：譯文內部連結一律連原文 `docs/` 路徑）不符。連結本身合規，僅譯註理由失準——非正文誤導，不阻 gate。 |
| 🟡 | 順序 | 560 | 待分流小節以 `###` 巢狀於 `## 相關指南` 之下：頁尾定位合理、不阻斷閱讀，但在頁面 outline 中 45 行停放內容隸屬「相關指南」，語義歸屬失準；建議升為 `##` 同級節置於相關指南之後（或之前）。暫態已知（譯註標示），policies 搬移時自然消除。 |
| 🟢 | 自洽 | 572, 595, 598 | 停放段「在途（inflight）」註記與主文 `in flight`／`in-flight` 並存：主文兩形各自跟隨 EN 同位形態（述語 vs 形容詞），停放段為原樣保留；598 行同一術語同時出現 `inflight`／`in-flight` 兩注。搬移併入 policies 時統一即可。 |
| 🟢 | 自洽 | 143 等 | 「委託（order）清單（order list）」全篇一致，惟 glossary 複合詞形為「委託清單（order list）」——頁式為 glossary 兩詞目的機械組合，語義相同。 |
| 🟢 | 順序 | 546, 560, 562 | 待分流回收條件表述不一：標題「policies/reconciliation 譯文完成後」、兩處譯註「policies 譯文完成後」——相容讀法（標題較保守，涵蓋段尾 reconciliation 連結依賴），非矛盾。 |
| 🟢 | 精準度 | 180 | EN 以 link `[reason code](#order-denied-reasons)` 交叉引用，譯文改為文字指稱「見下方『委託（order）拒絕（denied）原因』節」——可導航性略降，指稱目標明確無誤。 |
| 🟢 | 順序 | 539-549 | 譯註→相關指南 順序：corpus 內兩式並存（synthetics/actors 同序；options/live/data/index 反序），非單一慣例違反。 |
| 🟢 | 精準度 | 21 | 「執行政策（execution policy）」單數括注 vs EN 頁題 "Execution policies" 複數——路徑與錨點正確，僅括注形態差異；algorithms 節標題同款情形。 |

### 改善建議
1. （🟡 應修）547 行譯註改寫為如實版本：「譯文內部連結一律連 EN 原文（corpus 慣例，見 docs-zh README 連結與錨點慣例節）；目前無 ZH 對應頁的目標為 execution/policies.md、how_to/configure_live_trading.md 與 integrations/* 系列」，移除已翻譯的 live.md／orders/index.md 與因果暗示。
2. （🟡 應修）待分流小節升為 `## 待分流（…）` 同級節（置於 `## 相關指南` 之後），使停放內容不再隸屬相關指南 outline；或維持現狀並在 policies 搬移時一併消除（暫態可接受，惟 outline 語義於存續期間失準）。
3. （🟢 可選）停放段併入 policies 譯文時：統一「在途」英文註記形態（跟隨新 EN policies 用詞）、拆除 blockquote-中譯重複或依金句慣例保留、並以 policies 實際標題重校錨點。
4. （🟢 可選）180 行文字指稱可還原為 markdown 連結（`[#委託order拒絕denied原因]` 錨點形態），恢復 EN 原文的頁內導航。

### 結論
六維全部通過，無 🔴 問題；2 個 🟡（譯註事實過時、待分流 outline 歸屬）均屬 metadata／結構暫態，非正文語義誤導。譯文與 EN 原文（blob `d67d969fe7`，與 WT 零 drift）逐節對齊；所有技術宣稱（config 鍵與預設值、enum 值、事件主題、API import 路徑）經原始碼機械驗證屬實；39 個原文連結與 15 個錨點全數解析；GENERATED 表 46/46 列與 EN 逐碼相同；停放段與 rc7 前上游來源逐段吻合。可過 gate，建議先修 🟡-1（一句譯註改寫，成本最低）。
