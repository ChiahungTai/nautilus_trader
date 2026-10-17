# Receipt：concepts/execution/index.md（Pilot 搬移頁案例）

> 工單：docs-zh 對帳 Pilot（搬移頁）· 2026-10-17
> 對照組：舊 `docs/concepts/execution.md`@`77ca77bd8d` → 新 `docs/concepts/execution/index.md`@`55c0e82053`
> diff 形態：`git diff 77ca77bd8d:docs/concepts/execution.md 55c0e82053:docs/concepts/execution/index.md`（911 行 diff）
> 譯文：`ai-analysis/docs-zh/concepts/execution/index.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: d67d969fe7a7df53e993bdf695c0393dac832347`

## 1. 逐節分類與處置（以新 EN index.md 節骨架為序）

分類依 EP 已決策 3：A＝機械變換；B＝機械定位＋人工翻譯；C＝人工重判重譯（定義／條件／預設值／否定詞／表格）。

| # | 新 EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | 頁首導言＋路由表＋元件清單 | A＋B | 路由表（7 行問答）新譯，移除 `TODO(W2a)`#1；元件清單沿用（EN 僅改 "related components include"→"components are"，譯文不變義） |
| 2 | Execution flow | B | `modify_order` 路由 bullet 擴充（非 emulated＋`exec_algorithm_id` 且本地活動中→`ExecutionAlgorithm`）更新譯文；其餘沿用 |
| 3 | OMS 本體 | C＋B | `UNSPECIFIED` 定義變更（venue 的 OMS→所屬執行客戶端的 OMS）重譯；新增兩段（跨金融商品（instrument）快取部位（position）成交（fill）丟棄＋縮減外部部位（position）連結）；「虛擬部位（position）」blockquote 併入正文 bold |
| 4 | └ OMS configuration | C | 整節重寫（所有權（ownership）依操作識別：提交驗證／成交（fill）處理；歸屬缺失回退 `NETTING`；明確覆寫優先）——預設值與條件屬 C 級 |
| 5 | └ Custom position IDs and NETTING | B | 第二段句構改寫（must match…mismatch denies）；語義不變 |
| 6 | └ Position replay across NETTING cycles | B | 段落改三 bullet（live／回測／自訂客戶端）；`LiveExecEngineConfig`→`LiveExecutionEngineConfig` API 改名同步（文字＋程式碼） |
| 7 | Risk engine 本體 | B | 兩 bullet 更新：負價格允許清單加期貨＋反向（inverse）期貨與期貨價差要求正值句；notional bullet 加 `min_notional`／依名目金額（notional）大小比較 |
| 8 | └ Account selection（新節） | B | 新譯（帳戶選擇 5 步順序＋委託（order）清單（order list）單帳戶規則＋`VALIDATION_FAILED` 不回退）；移除 `TODO(W2a)`#2 |
| 9 | └ Whole-position conditional exits（新節） | B（含 C 級元素） | 新譯（8 條豁免資格條件＋9 行檢查處理表＋模擬交易所 warning）；移除 `TODO(W2a)`#3；表內「視為減倉／略過」逐格對譯 |
| 10 | └ Trading state | C | 3 bullet 改數值表（ACTIVE=1／REDUCING=2／HALTED=3）＋`REDUCING` 下 `SubmitOrder` 5 條資格條件＋bypass warning（reduce-only 合約連結）重譯 |
| 11 | Execution algorithms stub | A | 沿用（EN 未變） |
| 12 | Cancel-all routing（新節） | B（含 C 級元素） | 新譯（`strategy_only` 表、客戶端解析 3 步、子命令 3 類、mermaid 圖原樣、客戶端所有權（ownership）4 bullet、外部客戶端原樣透傳）；移除 `TODO(W2a)`#4 |
| 13 | Command outcomes | B＋分流 | 新 stub（3 句＋兩條 See 連結）新譯；rc7 前完整譯文移頁尾「待分流」（見 §2），`TODO(W2a)`#5 註解移除、留在節內加譯註指引 |
| 14 | Order denied reasons 本體 | B | "`OrderRejected` reasons depend on their source" 重構為兩 bullet（venue 確認駁回（rejection）／合成對帳（reconciliation）駁回（rejection）→policies 連結）；風控節的 in-page 原因碼連結因 term_gate 掃描 URL 內裸詞改為純文字指涉 |
| 15 | GENERATED 原因碼表 | B | 同步新 EN：−`INVALID_ORDER_SIDE`、＋`UNSUPPORTED_REDUCE_ONLY`、`TRADING_HALTED`／`TRADING_STATE_REDUCING`／`STREAM_RECONCILING` 三行描述更新 |
| 16 | Own order books／Safe cancellation queries | A | 沿用（EN 僅連結前綴改） |
| 17 | Overfills／How overfills occur | B | EN blockquote（This can represent…）併入正文段落；其餘沿用 |
| 18 | └ System behavior | C | 表格 `False` 列加「獨立的對帳（reconciliation）成交（fill）可能先提高數量」；新增整段（`allow_overfills=False` 且客戶端允許時引擎提高委託（order）數量；三種不適用來源） |
| 19 | └ Duplicate fill detection／Core engine path | C | 語義重譯：每 `trade_id` 僅一筆承載數量成交（fill）；同價重複＝重複拒絕、新價重複＝價格重述（price restatement）改寫 `avg_px` 不動數量；比較對象改為「該 trade_id 最近一筆成交（fill）」 |
| 20 | └ Reconciliation path | A | 沿用（EN 僅 therefore→thus） |
| 21 | └ Declined fill notification（新節） | B | 新譯（`events.order_fill_declined.{instrument_id}` 主題發布、事件不承載原因、投影不發布）；移除 `TODO(W2a)`#6 |
| 22 | └ Configuration | A | `LiveExecEngineConfig`→`LiveExecutionEngineConfig` 改名（文字＋code block） |
| 23 | Fill corrections 本體 | A | 沿用；EN blockquote（Without a local fill…）併入第三段 |
| 24 | └ How voided fills occur | B＋C | 四個原因 bullet 加 bold 導語（內容不變）；「價格調整不可表達為單一修正」句語義反轉重譯——新 EN：價格調整＝同 `trade_id` 新價格的新 `OrderFilled`（重述會計不動撮合數量），`OrderFillVoided` 只更正數量非價格 |
| 25 | └ Venue references | B | 表格沿用；尾段改「支援的 adapter 與來源」兩 bullet（Betfair `sv` 欄位／Polymarket user channel） |
| 26 | Related guides | B | 新增「執行演算法（execution algorithm）」與「執行政策（execution policy）」兩條並照新 EN 排序；移除 `TODO(W2a)`#7 |
| 27 | （zh 專屬）導讀／譯註 | — | 導讀改寫（加帳戶選擇／全部位（whole-position）條件出場／全數取消路由／政策頁指引）；譯註＋3 條（Pilot 對齊、待分流說明、未譯頁連結指向 EN）並更新 W0 條 |

統計：A 5 節（#11、16、20、22、23）；B 12 節（#1、2、5、6、7、8、12、13、14、15、17、21、25、26 中含 B 元件）；C 6 節（#3、4、10、18、19、24）。新 EN 新增節 5 個（#8、9、12、21＋路由表）全部譯出；EN 刪往他頁的內容全部入待分流，零刪除。

## 2. 待分流清單（policies/reconciliation 譯文完成後搬移）

頁尾小節「### 待分流（policies/reconciliation 譯文完成後搬移）」收錄，內容原樣保留、附譯註：

| 內容塊 | 去向 |
|---|---|
| 「命令結果（rc7 前版本）」整節：證據分類表、失敗事件表、2 條 EN blockquote＋譯文、`:::note[未知的 live 結果]`、在途（inflight）三狀態、runtime 檢查連結行 | `docs/concepts/execution/policies.md#command-outcomes`（EN 已擴充收錄）——policies 譯文完成後搬移併入該頁對應節，屆時刪除本小節 |

## 3. 未涵蓋變更

**零**。911 行 diff 的每個 hunk 均已逐節處置（翻譯／重譯／沿用不變義）或整段移入待分流；無略過、無「只改 hash」段。

## 4. 驗證節錄（2026-10-17，working tree＝W0 未提交＋本工單變更）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1671 link(s) all resolve`，exit=0。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → exit=1：7 findings 全數位於 `concepts/execution/algorithms.md`（3）與 `concepts/execution/reconciliation.md`（4）——兩頁導讀（W0 產物，本工單禁動）；本頁 index.md 初跑 13 筆裸 B 詞已全數修正，歸零。後續處置建議：該兩頁所屬 W2a 工單順手修正。
- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py --drift`（advisory，vs HEAD）
  → `[OK] drift: 8 clean / 121 drifted / 0 manual`；`execution/index.md` 不在 drifted／manual 清單＝clean（檔頭 baseline `55c0e82053` 對 HEAD 的 `docs/concepts/execution/index.md` 零 diff）。
- `rg -c 'TODO\(W2a\)' ai-analysis/docs-zh/concepts/execution/index.md` → 無匹配（exit 1）＝7 處全數處置；同目錄另兩頁剩 15＋2 處屬 W2a 待譯定位，預期。
- 硬 gate `--drift --en-ref 55c0e82053` 未跑：working tree dirty（W0 未提交）會 fail-closed exit 2（W0 §9 已記錄同因）；提交後預期本頁自 124 drifted 轉入 clean。

## 5. 模板反饋（Pilot 收斂用）

1. **term_gate 對 in-page zh 錨點連結誤傷**：markdown 連結 URL 內的中文錨點（如 `#委託order拒絕denied原因`）含裸 B 詞字元會成 finding——term_gate 的 strip 不剝連結 URL。建議二選一：term_gate 先剝 `[text](#anchor)` 的 anchor 部分（與 link_check 同式），或模板約定「同頁錨點用純文字指涉」。本頁採後者因應。
2. **跨路徑 diff 分類粒度**：搬移頁的 `git diff old new` 會把「拆走節」整段當刪除——分類時應先對 w0-mapping 的「併入去重」列消歧（本例 #24-27 已在 reconciliation 頁，非本頁遺漏），模板宜附 mapping 列號。
3. **「EN 已移往他頁」類的既有譯文**：不刪、移頁尾待分流＋譯註的做法可行；但 policies 譯文完成前，該段與新 stub 並存會有輕度重複閱讀面，建議 policies 工單把「搬移＋刪小節」列為其 AC。
4. **W0 遺留的 term_gate findings**：algorithms／reconciliation 導讀含裸 B 詞（共 7 筆）——W0 收線未跑 term_gate。建議後續波次工單把 term_gate 列為 W0 類結構遷移的必跑項。
