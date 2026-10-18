# R5 獨立對照：orders/advanced ＋ orders/index ＋ options

> 工單：docs-zh 對帳 EP R5——高風險執行語義節獨立對照（三頁抽查）· 2026-10-18
> EN 基準＝`git show 55c0e82053:<en path>`；ZH＝working tree（未提交，正常）。
> 本對照獨立執行：逐項先讀 EN 原句再讀 ZH 對應句；receipts（orders-advanced §2／orders-index §2／options §C）僅用於定位風險點，結論未抄襲。
> 檔案：`ai-analysis/docs-zh/concepts/orders/advanced.md`（352 行 EN ↔ working tree ZH）、`ai-analysis/docs-zh/concepts/orders/index.md`（316 行 EN）、`ai-analysis/docs-zh/concepts/options.md`（472 行 EN）。

## 逐項對照表

| 頁 | 項目 | EN 引文節錄 | ZH 行號 | 判定 | 備註 |
|---|---|---|---|---|---|
| orders/advanced | A1 Child sizing：cap 公式含「加上」 | "cap the total target at the child's filled quantity **plus** the current commission-adjusted position quantity"（EN 87-89） | ZH 103-105 | pass | 「約束在…已成交數量，**加上**目前經手續費調整的部位數量之內」——求和語義在場，非取小 |
| orders/advanced | A1 三步驟順序＋When configured 只限第三步 | 1. cap → 2. "Round the total target down to a multiple of the child instrument's size increment" → 3. "**When configured**, treat a rounded target below the minimum quantity as zero"（EN 87-91） | ZH 103-107 | pass | ①約束（103-105）→②無條件捨去至 size increment 整數倍（106）→③「有配置時」領句僅限第三條（107）；前兩步無條件限定 |
| orders/advanced | A1 殘餘部位保持開倉 | "the calculation does not round position or account state. A remaining position too small…stays open without reduce-only child coverage"（EN 93-95） | ZH 109-111 | pass | 「此計算不會捨入部位或帳戶狀態…會保持開倉，沒有 reduce-only 子委託覆蓋」＝殘餘開倉無覆蓋，非引擎拋棄 |
| orders/advanced | A2 僅部位 ID 衝突中止該父事件 | "A fill-event position ID that conflicts with cached ownership **stops processing for that parent event**. Other missing sizing state leaves the affected child unchanged, and processing continues…"（EN 110-112） | ZH 128-130 | pass | 「中止該父委託事件的處理」／「受影響的子委託保持不變，處理繼續進行其餘連結的子委託」——兩種失敗範圍分明 |
| orders/advanced | A2 四前提含正 size increment | "A positive size increment for the child instrument."（EN 106；四前提 EN 105-108） | ZH 122-126 | pass | 四 bullet 齊：商品在快取／「正的數量最小變動單位（size increment）」（123）／連結部位在快取／兩者皆在時部位 ID 一致 |
| orders/advanced | A3 lifecycle 表五列：spawn 兩列主語＋once | "Target is zero and **parent or execution spawn** stays active / …closes"（EN 121-122）；"The active-local emulator submits it **once**"（EN 124） | ZH 137-143 | pass | 五列齊；兩列主語＝「父委託（parent order）或執行衍生群組（execution spawn）」整體（140-141）；「提交它一次」（143）once 在場 |
| orders/advanced | A3 子單成交/更新不立即重算 | "A child fill or update does not recalculate the target immediately. The next parent event refreshes it."（EN 126-127） | ZH 145 | pass | 「不會立即重算目標；下一個父委託事件會刷新它」——重算由下一父事件觸發 |
| orders/advanced | A4 Parent capacity 兩態 | "Its quantity while it works. / Its filled quantity once it is canceled, expires, or is reduced to its filled quantity."（EN 146-149） | ZH 165-168 | pass | 「運作中，以它的數量計」／「一旦取消、到期，或被減量至已成交數量，以它的已成交數量計」 |
| orders/advanced | A4 FULL 兩路徑分明 | "Reducing the parent to its filled quantity completes it. Thus, OtoTriggerMode.FULL releases held children…" vs "Canceling or expiring the parent cancels held children…"（EN 156-159） | ZH 175-179 | pass | 減量至已成交→完結並釋出（release）（175-177）／取消・到期→取消持有子單、部分成交不留子單（178-179）——兩路徑不混 |
| orders/advanced | A4 quote→base 換算順序＋反向無換算 | "Conversion uses its price, then its trigger price if absent. If neither exists…best bid for a sell or the best ask for a buy…Inverse instruments have no quote conversion"（EN 163-170） | ZH 184-190 | pass | 「換算依序使用它的價格，缺漏時使用它的觸發價；兩者皆無時，賣方…最佳買價，買方…最佳賣價」；「反向金融商品沒有報價換算」（190） |
| orders/advanced | A5 傳播對象雙條件 | "siblings that meet **both** conditions. / Open and not active local. / Passive orders resting on the same instrument's book."（EN 233-237） | ZH 251-255 | pass | 「同時滿足以下兩個條件」＋「未成交且非本地活躍」＋「被動掛單掛在同一金融商品 book 上」 |
| orders/advanced | A5 兄弟數量三規則順序 | "Add…prior fills… / Apply…filled-quantity cap, when available. / Never reduce the total below…prior fills."（EN 239-244） | ZH 257-262 | pass | 先加自身歷史成交（260）→套父單已成交上限（261）→絕不低於自身歷史成交（262）；順序同 EN |
| orders/advanced | A5 傳播不觸發撮合・base 計量・不再換算 | "This propagation does not trigger matching itself…Resized quantities are in base…its trigger does not convert it again. Inverse instruments have no quote conversion…"（EN 246-251） | ZH 264-268 | pass | 「此傳播本身不觸發撮合」／「以基準（base）計」／「觸發時不會再次換算」／反向保留單位 |
| orders/advanced | A6 zero capacity 兩種取消 | "no remaining capacity, cancel it and its eligible siblings **without resizing the siblings**…" vs "exhausts only its own parent allowance, **resize it to its filled quantity, then cancel it**"（EN 255-259） | ZH 272-277 | pass | 第一種「取消它與符合條件的兄弟…且不調整兄弟數量」（274-275）；第二種「先把它調整為其已成交數量，再取消它」（276-277）——先調整後取消順序正確 |
| orders/advanced | A7 #11 warning 兩群斷言 | "reduce-only children with enforcement enabled **track** the available position quantity, subject to parent caps. **Other children** do not automatically track each partial fill."（EN 195-198） | ZH 213-218 | pass | 「啟用強制時，reduce-only 子委託會追蹤可用部位數量，並受父委託上限約束；其他子委託不會自動跟隨每次部分成交調整」——兩群分明，非籠統「子單不跟隨」 |
| orders/index | B1 六組狀態清單成員 | Aggressive/Passive/Active local(INITIALIZED,EMULATED,RELEASED)/In-flight(SUBMITTED,PENDING_UPDATE,PENDING_CANCEL)/Open(5)/Closed(6)（EN 23-47） | ZH 34-58 | pass | 六組齊、成員逐項核對無增減（active local 3／in-flight 3／open 5／closed 6） |
| orders/index | B1 active local 雙條件並列 | "an order that **stays within the local system boundary at** one of these **non-terminal** statuses"（EN 26-27） | ZH 37-38 | pass | 「停留在本地系統邊界內、處於下列非終態狀態之一的委託」——雙條件並列（、），非因果句 |
| orders/index | B2 每狀態圖中一次＝繪製約束 | "**Each status appears once**, so PENDING_UPDATE and PENDING_CANCEL are drawn under In-Flight although they are also open"（EN 65-67） | ZH 76-77 | pass | 「每個狀態**在圖中**只出現一次」——繪製約束在場；「雖然也屬於未成交（open）…畫在在途（in-flight）之下」與重疊分組段（ZH 62-63「同時是未成交且在途」）一致 |
| orders/index | B3 REJECTED 列無舊義 | "Order is terminal as rejected. `reconciliation` and `reason` provide the available provenance."（EN 154） | ZH 163 | pass | 「已進入終態：駁回。`reconciliation` 與 `reason` 提供可取得的來源（provenance）資訊」——無「被 venue 駁回」舊義（rg 全檔 0 hit）；ZH 29「由 venue 駁回」屬 Overview admonition 對應 EN 17 "the venue may reject it"，非本列 |
| orders/index | B3 CANCELED 否定句三面向 | "Status alone does not identify venue, local, or policy cause."（EN 155） | ZH 164 | pass | 「僅憑狀態無法辨別原因屬 venue、本地或政策」——否定句＋三面向齊 |
| orders/index | B3 狀態表 15 列 | EN 148-162（15 列） | ZH 157-171 | pass | `rg -c '^\| \`[A-Z_]+\`'` ＝ 15（見機械掃描節） |
| orders/index | B4 NO_TRIGGER/NO_TRAILING_OFFSET 舊 bullet 已刪 | EN 215/232 已改 "An absent trigger type is represented by `None`…"（舊 bullet 不在 EN） | ZH 226/242 | pass | rg `NO_TRIGGER|NO_TRAILING_OFFSET` 全檔 0 hit（exit 1）；`None` 反引號逐字（226、242） |
| orders/index | B4 「且」＝and 非因果 | "represented by `None` **and** is invalid for an order that requires one"（EN 215、232） | ZH 226、242 | pass | 「以 `None` 表示，**且**對需要觸發的委託無效」／「…且對追蹤委託無效」——並列非因果 |
| options | C1 首段無 first-class＋四能力 | "It provides option-specific instrument types, venue-provided Greeks streaming, option chain aggregation, and a local Black-Scholes Greeks calculator…"（EN 3-5） | ZH 13 | pass | 「第一級／first-class」全檔 0 hit（exit 1）；四項逐一對應：型別／greeks 串流／鏈彙總／本地 BS 計算器，無增刪 |
| options | C2 dynamic strike ranges 含 Delta | "For **dynamic strike ranges**, subscriptions are deferred until the ATM price is determined"（EN 182）；EN 377 明列 `AtmRelative`、`AtmPercent`、`Delta` | ZH 177、183、339 | pass | 「動態履約價範圍」通用語；ZH 183「Delta 與其他動態範圍一樣延後」＋ZH 339 三變體列舉——範圍擴及 Delta；舊語「以 ATM 為基準」全檔 0 hit（exit 1） |
| options | C2 forward price 殘留 | EN 全頁已改 reference price（EN 183-184 等） | 全檔 | pass | rg `forward price|遠期價格|forward_price|ForwardPrice` 僅 1 hit＝ZH 426 譯註（記述 EN 改稱事實的 meta 說明）；**正文 0 hit** |
| options | C2 後備三 bullet 時序條件 | "**Before ATM is known**…deferred / **After ATM is known**…falls back…including before any Greeks arrive…five strikes either side / **Before switching to selected delta strikes**…"（EN 191-197） | ZH 183-185 | pass | 「ATM 已知之前／之後／切換到選定的 delta 履約價之前」——時序非因果；「ATM 兩側各五個」對應 EN five strikes either side（crates 常數＝5，見取證節） |
| options | C3 DataEngine 三 bullet 職責 | **Subscription**／**Timer tick**／**Teardown**（EN 344-350） | ZH 316-318 | pass | 訂閱（解析商品＋請求系列參考價格＋建 manager＋訂閱＋計時器）／計時器觸發（再平衡＋快照＋佇列）／清理（teardown＋取消計時器＋退訂）——逐一對應不互換 |
| options | C3 單數系列參考價格請求 | "requests **a series reference price** for dynamic strike ranges"（EN 344-345） | ZH 316（另 344「向資料客戶端請求參考價格」） | pass | 「請求系列參考價格」——單數請求，無複數標記 |
| options | C4 publish_slice 兩種觸發 | "**Snapshot mode**: timer callbacks call `publish_slice()`. / **Raw mode**: each active quote or Greeks update calls `publish_slice()` immediately."（EN 358-359） | ZH 324-325 | pass | 快照模式＝計時器回呼；原始模式＝每筆更新立即——不互換 |
| options | C4 第一個 ATM 價格＝啟動條件 | "The manager bootstraps the active instrument set internally **on the first ATM price**."（EN 355-356） | ZH 322 | pass | 「在第一個 ATM 價格出現時，於內部完成…啟動程序」——事件條件，非時間副詞 |
| options | C5 舊括號註解 0 殘留＋HTTP 語義 | "pre-seeded from an HTTP reference price **for the option series**"（EN 372-373）；舊註解 "venue forward price for that expiry" 不在 EN | ZH 335 | pass | 「由**為該選擇權系列**經 HTTP 取得的參考價格預先播種」——為該系列取得；「venue 端遠期價格」隨全頁掃描 0 hit（遠期價格僅存譯註 426）；「以響應式方式推導」＝reactively |
| options | C6 deferred 五項條件 | "no matching client or cached option instrument, or the client reports no reference price. The request can also fail or time out after 30 seconds."（EN 391-392） | ZH 351 | pass | 五項齊：無相符客戶端／無快取選擇權商品／回報無參考價格／請求失敗／30 秒逾時 |
| options | C6 cached sample option 新語義 | "subscribes that sample's Greeks as the bootstrap source…The sample subscription **becomes part of the active set or is released**."（EN 394-401） | ZH 352-353 | pass | 「訂閱該樣本的 greeks 作為啟動來源」；結尾「樣本訂閱會成為活躍集合的一部分，或被釋放」——新語義在場 |
| options | C7 adapter 表新列＋OKX＋currently | Derive／Interactive Brokers 兩新列、OKX 選擇權鏈 `Yes`（EN 460-466） | ZH 410-416 | pass | Derive（414）、Interactive Brokers（415）在場；OKX 選擇權鏈＝「是」（416）；adapter 節無「目前」；全檔唯一「目前」在 ZH 391 `atm_strike` 列，對應 EN 439 "Current ATM strike"（EN 原文即有 Current，非已刪的 currently） |

## 機械掃描證據（rg 對單檔；exit code 併記）

| # | 命令（於 `ai-analysis/docs-zh/concepts/`） | 結果 |
|---|---|---|
| 1 | `rg -n 'NO_TRIGGER\|NO_TRAILING_OFFSET' orders/index.md` | 0 hit，exit=1（舊 bullet 已刪） |
| 2 | `rg -n '被 venue 駁回' orders/index.md` | 0 hit，exit=1（REJECTED 舊義 0 殘留） |
| 3 | `rg -c '^\| \`[A-Z_]+\`' orders/index.md` | 15（狀態表 15 列），exit=0 |
| 4 | `rg -n '第一級\|first-class' options.md` | 0 hit，exit=1 |
| 5 | `rg -n 'forward price\|遠期價格\|forward_price\|ForwardPrice' options.md` | 1 hit（ZH 426 譯註，記述 EN 改稱事實）；正文 0 hit，exit=0 |
| 6 | `rg -n '目前\|currently' options.md` | 1 hit（ZH 391 `atm_strike` 列「目前的 ATM 履約價」，對應 EN 439 "Current ATM strike"——EN 原文即有，非 adapter 節已刪的 currently），exit=0 |
| 7 | `rg -n '以 ATM 為基準\|以ATM為基準' options.md` | 0 hit，exit=1（舊語 0 殘留） |

## crates/ 取證（2 個語義點）

1. **OtoTriggerMode**：`crates/model/src/enums.rs:1318-1324`——`Partial = 0`（default，"Release child order(s) pro-rata to each partial fill"）、`Full = 1`（"Release child order(s) only once the parent is fully filled"）。與 EN/ZH 觸發模型表及 `OtoTriggerMode.FULL`「減量至已成交即完結並釋出」語義相容。
2. **OptionSideFilter／dynamic strike ranges**：`crates/model/src/enums.rs:1200-1210`——`OptionSideFilter`（Both/Calls/Puts/Otm；Otm＝"puts below the ATM strike, calls above it, both at the ATM strike"），對應 EN 92/ZH 92「價外翼，後者包含 ATM 的兩側」。`crates/model/src/data/option_chain.rs:140-157`——`StrikeRange` 四變體含 `Delta { target, tolerance }`；`option_chain.rs:169-170` "subscriptions are deferred until ATM is known"；`option_chain.rs:41` `DEFAULT_DELTA_FALLBACK_STRIKES: usize = 5`——佐證「動態範圍擴及 Delta」「延後至 ATM 已知」「後備窗口 ATM 兩側各五個」三點。

## 總結

**18/18 項 pass；fail 項清單：無。**

- A（orders/advanced.md）7 項全 pass。
- B（orders/index.md）4 項全 pass。
- C（options.md）7 項全 pass。
- 兩處掃描非零 hit 均已逐行歸因非殘留：options.md 426（譯註記述收斂事實）、options.md 391（EN 原文 "Current ATM strike" 的忠實對譯，非已刪的 currently）。

## READ-ONLY 聲明

本對照未修改任何既有檔案；唯一寫入＝本輸出檔 `ai-analysis/reports/docs-zh-reconciliation/consistency/r5-orders-options.md`。ZH 三頁與 working tree 其他並行未提交變更未觸碰。
