# Receipt：concepts/backtesting/trade-execution.md

> 工單：docs-zh 對帳——單頁 · 2026-10-18
> 對照組：`docs/concepts/backtesting/trade-execution.md` @ `77ca77bd8d` → `55c0e82053`（`git diff 77ca77bd8d..55c0e82053`，99 insertions／27 deletions，11 hunks）
> 譯文：`ai-analysis/docs-zh/concepts/backtesting/trade-execution.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 567c25b4c06207caf052d2592e0122d9f2b0225d`

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | Intro 首段（Trade ticks trigger matching…） | A | EN 無 diff，沿用（含 EN 引文 blockquote） |
| 2 | Intro `trade_execution=False` 句＋第一 code block | C | 重譯：「不讓它們觸發撮合」→「不把它們視為**普通**掛單（resting order）的執行流動性」；code block 增 `Decimal` import＋`MakerTakerFeeModel`（逐字複製，機械核對＝byte-identical） |
| 3 | When trade execution is disabled | C | 整節重譯：單段概括 → L1／L2-L3 兩分支（L1 跳過撮合維護；L2/L3 推進 `LastPrice`、對所有觸發類型執行追蹤停損維護、可觸發 `LastPrice` 停損單（stop order）、執行已啟用的 GTD 與金融商品（instrument）到期檢查） |
| 4 | Trade-driven matching 三 bullets | A | EN 無 diff，沿用 |
| 5 | Trade-driven matching 收尾段 | C | 重譯：「歷史 order book 保持不變」→「L1 trade 更新模擬最佳報價層（top of book）兩側層級至 trade 價格與數量；L2 與 L3 深度 book 保持不變」 |
| 6 | Fill determination | C | 整節重譯：編號清單 → L1／L2-L3 bullets（L1 用 trade 的量、maker 以限價成交（fill）、taker 限價規則；L2/L3 對交叉層級成交（fill））；`liquidity_consumption` 改導句＋兩 bullets；新增 **L1 trade 預算（trade budget）** 段（每筆 trade 新預算、跨撮合輪與結算輪、耗盡不退回 book 流動性）；例子加「在 L2 或 L3 資料下」限定 |
| 7 | Matching-state restoration | A | remain→stay／there is no→no exists 同義改寫，語義不變，沿用 |
| 8 | Aggressor sides | C | 重譯：**aggressor** 加粗；末句兩個具體例（BUY/SELL 各一句）→ 一句否定概括「已知的主動方（aggressor side），不為同側的被動（passive）委託（order）提供證據」；舊 EN 引文 blockquote 隨原句刪除（就地改寫，非移頁——不入待分流） |
| 9 | Combining book and trade data | A | EN 無 diff，沿用（僅修既存「（order）（order）」重複括注 artifact，見 §6） |
| 10 | Queue position tracking 導句＋code block | A＋B | 導句沿用；code block 增 `Decimal`＋`MakerTakerFeeModel` import 與 `fee_model` 參數（逐字複製） |
| 11 | Sandbox configuration（新節） | B | 全新翻譯：sandbox paper trading（保留英文，A 表）共用撮合引擎（matching engine）旗標、`SandboxExecutionClientConfig` code block（byte-identical）、venue 需與資料客戶端之金融商品（instrument）的 venue 一致＋訂閱 trade（深度時加 L2/L3 delta） |
| 12 | Queue lifecycle | A | EN 無 diff，沿用 |
| 13 | Book changes（L2／聚合 L3） | A＋B | 沿用 DELETE／UPDATE bullets；新增兩 bullets：完成 book 快照重定基準（rebase）（前方數量以快照量為上限、新流動性不後推既有模擬委託、`F_SNAPSHOT` 清除起頭＋`F_LAST` delta 結尾）；`BookDepth` 替換套用同一重定基準（rebase）規則 |
| 14 | Book changes（L3 MBO）＋尾段 | A＋B | 沿用四 bullets；新增「完成 book 快照前方僅保留仍存續受追蹤委託（order）ID、各以先前數量為上限」；尾段 retains→keeps 同義，沿用 |
| 15 | L1 queue tracking | A＋B | 沿用三 bullets；新增兩 bullets：報價位於委託（order）價位時以同側顯示量（displayed size）為上限、顯示量（displayed size）增加保留佇列進度；remains→stays 同義，沿用 |
| 16 | Limitations | A＋B | 前三 bullets 沿用；`NO_AGGRESSOR` bullet 遷入 `:::warning[未知的主動方（aggressor side）]` 提示區塊（admonition）（內容不變）；every→all（每個→所有） |
| 17 | （zh 專屬）導讀／譯註 | — | 導讀補「停用 trade 執行時的行為」「L1 trade 預算（trade budget）」「sandbox 配置」「快照重定基準（rebase）」；譯註新增「停用行為隨 book 類型分裂」條、bullet 2 註明 EN 已移入 warning、bullet 4 補 L1 預算與 `liquidity_consumption` 關係 |

統計：C 5 個（#2、#3、#5、#6、#8）；B 新節 1 個（#11）＋B 元件 4 個（#10、#13、#14、#15）；A 8 節（#1、#4、#7、#9、#12、#16 的 A 元件、#14/#15 的同義改寫）。三個 code block 與 EN 逐字一致（機械驗證 IDENTICAL×3）；EN 全部 inline code token 與數字在 zh 零缺失（機械清單比對 none/none）。

## 2. C 類重譯要點（每節最易錯三件事）

- **#2 intro 句**：① 新語義是「不視為**普通（ordinary）**掛單的執行流動性」——限定詞漏譯會與 #3 的 L2/L3 維護行為矛盾；② 舊譯「不讓它們觸發撮合」已不再成立，沿用舊句＝回歸舊語義；③ `fee_model` 為新增配置示範，屬 code 逐字複製非意譯。
- **#3 停用行為**：① L1 與 L2/L3 行為對立——L1 跳過一切，L2/L3 仍推進 `LastPrice` 並執行維護；② 「for all trigger types」修飾追蹤停損維護，但只有 `LastPrice` 停損單（stop order）會被觸發、其他觸發類型的停損單（stop order）不觸發——兩處「觸發類型」語境不同；③ 「runs **enabled** GTD expiry」＝執行**已啟用的** GTD 到期（配置開啟才跑），非「啟用」動作。
- **#5 撮合參考段**：① 舊句「歷史 order book 保持不變」已分割——L1 trade 會**更新**模擬 top-of-book 兩側層級（新行為，漏譯即錯）；② 「both simulated top-of-book levels」＝bid／ask 兩側層級，不是同一側多層；③ 不變範圍從「歷史 order book」收緊為「L2 與 L3 的深度 book」。
- **#6 成交判定**：① L1「即使 book 含該 trade 價格仍用 trade 的量」與 L2/L3「對交叉層級成交（fill）」是相反取徑，混用即錯；② maker 以限價成交（fill）／taker 在 trade 價滿足限價時用 trade 價／不滿足保留限價後備——三條件缺一不可；③ L1 trade 預算（trade budget）跨撮合輪與結算輪持續、**耗盡不退回 book 流動性**——否定詞最易漏；④ 例子限「在 L2 或 L3 資料下」，L1 已由前述規則覆蓋。
- **#8 主動方**：① 末句改為否定概括——關鍵限定是「**同側**」，正面證據（對側可成交（fill））隱含在前述 bullets，不可自行補回舊的兩句具體例；② 舊 EN 引文 blockquote 隨原句消失而刪除；③ 本節含既存「（order）（order）」重複括注 artifact，重譯時一併消除。

## 3. 新術語待辦（glossary 未收；本頁已括注，禁自改 glossary）

| 新術語 | 本頁譯名 | 建議 |
|---|---|---|
| trade budget（L1 trade budget） | L1 trade 預算（trade budget） | 升 B 入表（L1 流動性消耗語境；與 fill-prices-and-matching 頁 `liquidity_consumption` 家族相鄰；本頁 3 處全括注） |
| rebase | 重定基準（rebase） | 升 B 入表（book 快照／`BookDepth` 替換後佇列重基準語境；本頁 3 處全括注） |
| completed book snapshot | 完成的 book 快照（描述性；快照＝C 詞自然化） | 不入表 |
| matching and settlement passes | 撮合輪與結算輪（描述性） | 不入表；與 execution-flow 頁結算點（settlement point）語彙相容 |

**glossary 反饋（模板反饋）**：① C 表「檔位＝book level」與回測群既譯「層級」（fill-prices-and-matching、fill-models、本頁）不一致——本頁依同群文體慣例沿用「層級」，建議 glossary owner 裁決全 corpus 統一向；② 「paper trading」於 positions receipt 已建議 A 表補條，本頁 sandbox paper trading 再現一處，同案併辦。

## 4. 待分流清單

無——EN 內容無移往他頁者（aggressor 末句為就地改寫；`NO_AGGRESSOR` bullet 為就地遷入 admonition）。

## 5. 未涵蓋變更＝零聲明

EN diff `77ca77bd8d..55c0e82053`（99 insertions／27 deletions，11 hunks）已全數處置；無遺漏 hunk，無 EN 變更未落入 §1 表。

## 6. 非 EN 驅動修復（既存 artifact，僅本頁內）

| 位置（舊檔行） | artifact | 處置 |
|---|---|---|
| L71-72 | 「最佳報價層（top of book）（top of book）」跨行重複括注（撮合狀態還原 A 節） | 手動修復為單一括注 |
| L87 | 「委託（order）（order）」重複括注（aggressor 節） | C 重譯時消除 |
| L101-102 | 「委託（order）（order）」重複括注（Combining 節，EN 無 diff） | 手動修復 |
| L169 | 「委託（order）（order）」重複括注（Limitations） | 隨 admonition 遷移修復 |

## 7. 驗證輸出節錄

- baseline（編輯前實跑）：`link_check.py` exit 0 → `[OK] link_check: 1823 link(s) all resolve`；`term_gate.py` exit 0 → `[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`
- after（編輯後實跑）：
  - `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0，`[OK] link_check: 1823 link(s) all resolve`
  - `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → 首次跑 exit 1，唯一 1 條 finding：`concepts/cache.md: 「部位」（position）…tual flip）來源部位的保留）…`——**非本頁**（本頁 `concepts/backtesting/trade-execution.md` 0 findings；以 term_gate 同邏輯孤立重跑本頁＝`page findings: 0`）。歸因：cache.md 工作樹有並行工單未提交變更（`git diff --stat`＝58 insertions／23 deletions），其導讀「來源部位的保留」裸「部位」為該並行工單的中間態（baseline 為 0 可佐證係編輯期間落地）。
  - 最終重跑（receipt 寫入後）：`term_gate.py` → exit 0，`[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`——cache.md 該條已由並行工單修復，corpus 全綠。
  - code block 機械核對：EN/ZH 各 3 個 python block 全部 `IDENTICAL`；EN 全部 inline code token 與數字在 ZH 缺失數＝none。
- `--drift --en-ref` 依工單禁跑（dirty tree fail-closed 為設計行為；commit 後由主 session 統一驗）。

## 8. 並行變更聲明

working tree 於本 session 開始時已有批次五＋並行工單未提交變更（`ai-analysis/docs-zh/` 下 actors、architecture、cache、positions 等 17 檔 M 狀態），屬已知狀態。本工單僅變更 `ai-analysis/docs-zh/concepts/backtesting/trade-execution.md`（97 insertions／29 deletions）＋本 receipt 兩檔；未動 EN、README、glossary、其他頁。
