# consistency 六維單檔檢查：developer_guide/rust.md

- ZH 頁：`ai-analysis/docs-zh/developer_guide/rust.md`（759 行，全文完整讀取，非僅 diff）
- EN 對照：`docs/developer_guide/rust.md`（927 行）
- 對齊基準：檔頭 `55c0e82053`／EN blob `7524c831dcd01d434861fe4568a393575c84146a`
- 檢查日期：2026-10-17 · 聚焦 W2a（結構重排＋內容重對齊，diff 291+/96−）後的三個風險面：五個新節與重排後舊節的層級連貫、bon builder 政策反轉節的舊語義殘留、code sample 與敘述一致性

## 總評

**96 / 100 — Gate PASS（0 🔴 / 1 🟡 / 2 🟢）**

W2a 重對齊品質高：55 個本體標題與 EN 逐位一一映射、層級一致零跳級；16 個 fenced code block 與 EN byte-identical（機械 diff 零輸出）；EN 334 個唯一反引號 token 零缺漏（ZH 僅多 4 個，全在檔頭/導讀/譯註 overlay）；blob hash 與對齊 commit 實算吻合零 drift。五個新節（模組佈局／Panic 政策／失敗合約示例／Runtime 所有權與存取／識別碼儲存）層級與位置全部正確，兩個搬移節（Cache order access 自舊 Collections、Runtime invariants 自舊 Unsafe Rust）移入新家無重複殘留。bon builder 政策反轉節譯文為新政策（不公開位置式 `new()`／`new_checked()`），舊措辭掃描（BitMEX／天然選擇／`feature = "stubs"`／`events/<event>`／原始碼佈局／項目擺放／錯誤與日誌／`readme =`）全部 0 hit，跨頁 bon 相關敘述（configuration.md、orders/advanced.md）亦無矛盾。自包含面向：12 個 `.pre-commit-hooks/` 腳本、`scripts/ci/check-workspace-test-coverage.sh`、`.nautilus-engineering/tools.toml`、全部 8 個 make target（含 pattern rule `cargo-test-crate-%`）、7 條相對連結與 2 個跨檔錨點逐項實查存在；文件敘述的 30+ 個 API 識別字（存取器、建構子、hook 標記、Makefile 變數）全數在碼內驗證命中。唯一 🟡 是譯註第 3 條的「未登錄於 glossary」宣稱已過時（glossary 已於 2026-08-19 群組登錄該批詞），屬 W2a 之前就存在的註解層殘留，正文零影響。

## 0. 對齊宣稱機械驗證（前置）

- `git hash-object docs/developer_guide/rust.md` = `7524c831dcd01d434861fe4568a393575c84146a`，等於檔頭宣稱，且等於 `git rev-parse 55c0e82053:docs/developer_guide/rust.md` 與 `HEAD:` 同一路徑——工作樹 EN、對齊 commit、HEAD 三方零 drift，freshness 宣稱準確。
- 譯註 4 宣稱的 7 個新詞（字串駐留／常駐集／靜默點／行外／模組根／引導語／建構間距）經 `rg` 對 glossary 全查確實未收錄，與 receipt「新術語待辦」節清單逐一吻合；7 詞在本頁各出現恰 2 次（首現括注＋譯註 4 列舉），首現括注實查全部到位。
- 譯註 2 宣稱的機械強制來源（12 個 hook 腳本＋`scripts/ci/check-workspace-test-coverage.sh`）全部存在。
- 正文無工作流標記殘留：`rg "TODO|FIXME|W2a|W0|待補|待辦"` 僅命中譯註 4 自身的 glossary 待辦回指（合法，位於註解層）。

## 六維小節

### 1. 自洽性（9/10）⚠️

頁內術語高度統一（機械計數）：`委託（order）`／`金融商品（instrument）`／`繫結（binding）`／`所有權（ownership）`／`值型別（value type）`與 glossary B 條目逐條對得上且帶括注；`不變量（invariant）`10 處零裸用；譯註 3 後半宣稱中譯加括注的詞（健全性（soundness）／溯源（provenance）／接縫（seam）／夾具（fixture）／雜湊洪水（hash-flooding）／判別值（discriminant）／合約式設計（design by contract））實查全部有首現括注。`綁定`×2 與 `繫結（binding）`共存但語義有別（L275 pattern 綁定＝bind 動詞、L758 直接綁定＝比喻動詞，非 PyO3 binding 名詞），非違規。導讀 coverage 清單（模組佈局、panic 政策、runtime 所有權、識別碼儲存）與實際節結構一致。

一個 🟡：譯註 3 宣稱「本頁未登錄於 glossary 的詞：wire、spec、builder、stub、client、metadata、payload、production、fence、typestate 等保留英文（建議已列於翻譯報告，待裁決）」——但 `ai-analysis/glossary.md:34`（A 類群組條目 `guard / hook / wire / stub / spec / builder / client / production / payload / metadata / fence / typestate`，commit `5128f45eca` 2026-08-19 已在 HEAD）已將這批詞群組登錄為保留英文。宣稱的處置方式與 glossary 一致，僅「未登錄／待裁決」框架過時；經 diff 確認 W2a 未觸及此條（屬頁面初譯期殘留），正文零影響。

### 2. 矛盾性（10/10）

重點規則面逐項交叉複核，未發現矛盾：

- **bon builder 政策反轉（本檔風險面 2）**：L407「這類型別不要公開位置式的 `new()` 與 `new_checked()` 方法」＋ L416「必要欄位在 `bon` typestate 中維持必要…`build()` 回傳與內部驗證路徑相同的 `CorrectnessResult`」與 EN L480-493 逐句同構；與首段「已驗證的值型別將 `new_checked()` 與 `new()` 配成一對」（L391，EN 同構）不衝突——前者限定「欄位大多可選的長建構子」型別，後者為值型別配對模式，兩族互斥如 EN。Panic 政策 L291 重述同一合約（「遵循下方建構子模式…便利包裝只在呼叫端合約允許 panic 之處使用」）三方一致。舊政策措辭（builder 僅為補充、`new()`/`new_checked()` 為唯一驗證路徑等）掃描 0 hit。
- **panic vs Result 邊界**：合約式設計表（L249-256）／錯誤邊界表（L268-272）／Panic 政策（L287-299）／失敗合約示例（L303-327）四方互斥完備；`debug_assert!` 禁用範圍（健全性＋公開輸入）與 release build 移除語義三處同義；`panic = "abort"` 行為後果（L327）與Unsafe 節、日誌節「不終止行程」的邊界描述相容（library 不主動終止 vs panic 終止行程是兩個層次，EN 同構）。
- **runtime 存取契約**：`order_mut()` 需 `&mut Cache` → `CacheView` 不可變動委託（L377）與 adapter 職責敘述一致；drop-before-reentry 規則與 `thread_local!` 跨執行緒不可見（L381）、`LiveNodeHandle` 作為預期跨執行緒介面三方無矛盾。
- **識別碼儲存**：駐留不可回收論證鏈（`Copy` 複製不可觀察→參考計數不可行→四個設計選項的代價）與相容性例外（`ClientOrderId` 等維持 `Ustr`）及 Polymarket 有界成本取捨（L474「接受這個有界成本…無界的外部相異 ID 串流不在這個儲存模型之內」）自洽；`TradeId` 36 字元 `StackStr` 例外與「外部協定提供合適上限」條件呼應（程式碼 `crates/model/src/identifiers/trade_id.rs:34`「Maximum length is 36 characters」實證）。
- **機械 vs 審查邊界**：格式化 hook 檢查 5 條與「仍屬審查慣例」3 條（L194-198）清單互斥；文件 hook 檢查範圍與抑制標記豁免範圍（L555「只豁免合約檢查，不豁免措辭與標點檢查」）與 L217 `#[allow]` reason 要求不重疊。

### 3. 順序（10/10）

ZH 58 個標題 = EN 55 個本體標題 + 導讀／正文／譯註 3 個 overlay 節（corpus 慣例）。55 個本體標題與 EN 逐位一一映射：19 個 H2（EN 18 個 H2 + H1）+ 36 個 H3 兩兩相等，層級一致、零跳級。本檔風險面 1 逐項確認：

- **模組佈局**：H2 第 4 節（緊接權威依據），下轄 7 個 H3（模組根與宣告／Import／常數與全域狀態／主要型別與實作／列舉／支撐定義／箱型橫幅註解）與 EN Module layout 的 7 個 H3 順序逐位相同。
- **Panic 政策／失敗合約示例**：錯誤處理與合約的第 3、4 個 H3（EN Design by contract→Error boundaries→Panic policy→Failure contract examples 順序一致）。
- **Runtime 所有權與存取**：H2 位於 Async 程式碼與建構與轉換之間，下轄 Cache 委託存取／Runtime 不變量 2 個 H3，與 EN 位置相同；自舊 Collections 與舊 Unsafe Rust 搬入的兩節在原位置無殘留副本（標題計數即證）。
- **識別碼儲存**：H2 位於建構與轉換與集合之間，4 個 H3（原理／回收邊界／儲存邊界／Polymarket 示例）順序同 EN。

### 4. 自包含（10/10）

全部引用點逐項實查存在：

- **連結（7 條全解析）**：`../../../docs/developer_guide/rust.md`、`../../glossary.md`、`../../README.md`、`../../../docs/concepts/rust.md`、`dst.md#determinism-contract`（dst.md:127 `## Determinism contract` 錨點存在）、`ffi.md`、`environment_setup.md#capn-proto`（L442 `## Cap'n Proto` 錨點存在）。
- **Makefile target（8 個）**：`sync`（Makefile:304）、`build-debug`（:331）、`py-stubs`（:361）、`clippy-strict-audit`（:535）、`update-uv`（:586）、`check-cbindgen-abi`（:841）、`check-capnp-schemas`（:846）、`regen-capnp`（:867）、`cargo-test-doc`（:1006）逐一存在；`cargo-test-crate-nautilus-serialization` 由 pattern rule `cargo-test-crate-%`（Makefile:1139）滿足。`CORE_CRATES`／`ADAPTER_CRATES`／`NO_TEST_CRATES`（:266/:274/:284）存在。
- **工具與設定路徑**：`.nautilus-engineering/tools.toml` 存在；`rustfmt.toml`／`clippy.toml` 存在；12 個 `.pre-commit-hooks/` 腳本全在；`python/generate_stubs.py`（`gateway` feature 邏輯在 :379-380）存在；`crates/serialization/schemas/capnp/`、`crates/serialization/generated/capnp/`、`crates/model/src/python/`、`events/order/spec/`（12+ 檔）、crate `test_data/` 目錄均存在。
- **API 識別字碼內驗證**：`nautilus_core::correctness`（`FAILED` 常數 correctness.rs:38、`expect_display` :222、`check_valid_string_ascii` 命中）；`get_runtime`／`set_runtime`（crates/common/src/live/runtime.rs:145/:122）；`OrderLookupError`（cache/error.rs:200）＋ `order_ref`／`try_order_ref`／`order_mut`／`order_owned`／`try_order_owned`（cache/mod.rs）＋ `OrderRef`／`OrderRefMut`（cache/refs.rs）；`LiveNodeHandle`（live/src/node/state.rs:117）、`ActorRef`（common/src/actor/registry.rs:72）、`LiveNode::build`（node/builder.rs:576）；`TradeId(StackStr)` 36 字元上限；`ustr 1.1.0`（Cargo.toml:326）；`panic = "abort"`（Cargo.toml:496）；`finish_fn = into_spec`（spec/filled.rs:37 等）；`test_uuid`／`reset_test_uuid_rng`（model/src/stubs.rs:61/:79）；`Price::from_decimal_dp`／`Quantity::from_decimal_dp`／`Money::zero`（types/money.rs:305）／`Money::from_decimal`（:537）；`to_pyvalue_err` 等 6 個轉換器＋`clone_py_object`（core/src/python/mod.rs:181-216/:98）；`nautilus_trader._libnautilus`（pyo3/src/lib.rs）；`# Adapter dependencies`（Cargo.toml:332）；hook 標記 `tokio-import-ok`／`log-period-ok`／`panics-doc-ok`／`errors-doc-ok`／`nautilus-import-ok`／`CHANGED_BASE_SHA`／`fetch_update` 拒絕邏輯在對應 hook 內全部命中；common crate `tokio optional`（crates/common/Cargo.toml:104）；`check_nautilus_conventions.sh` 白名單存在。

### 5. 內容精準度（10/10）

- **code block 逐字**：以 awk 抽取全部 fenced block（16 個／91 行）`diff` EN＝ZH，零差異——含 TOML `[package]` 範本（無 `readme` 行，政策反轉已同步）、失敗合約三行示例（`Panics on overflow`／`Returns Err`／`Returns None`）、建構子 `new_checked`／`new` 對、bon `build_checked` 簽名、`get_runtime().spawn`、`#[allow]` reason 範本、兩個 Rustdoc 範本、`__hash__`、rstest 參數化、`OrderFilledSpec` builder、`cargo check -p` 兩行、`make py-stubs`。
- **token 逐字**：EN 334 個唯一反引號 token 全數存在於 ZH（`comm -23` 零輸出）；ZH 僅多 4 個（`*Spec`、`.pre-commit-hooks/`、`55c0e82053`、blob hash）全在 overlay 層。
- **數字鏈**：Polymarket 66／77、78／144、145／`ustr 1.1.0`／600,000／150 MiB／約 300,000 markets／300 MiB 與 EN 逐字一致且與碼內事實（ustr 版本、TradeId 36）吻合。
- **code sample 與敘述一致（本檔風險面 3）**：L317-323 三行示例的行內註解（panic／Err／None）與前文「無效操作如何失敗由 API 決定」及後文「貫徹於核心型別」敘述對應；L394-403 code sample 的 `expect_display(FAILED)` 與 L405 敘述（`CorrectnessResultExt::expect_display` 搭配共享 `FAILED` 常數→`Condition failed:` 前綴）一致，且與 L262（共享前綴標記呼叫端輸入違規）呼應；L410-414 builder 簽名 sample 與 L407「finish 方法委派給私有的驗證函式」及 L416「`build()` 回傳與內部驗證路徑相同的 `CorrectnessResult`」一致。

### 6. Signal/Noise Ratio（9/10）

翻譯 corpus 以 EN 全量對齊為約定，S-N 以「無自增生內容」衡量：正文零 TODO／工作流標記殘留；所有偏離 EN 之處（3 個 overlay 節、首現括注策略、EN 引言引句 blockquote 更新）集中於導讀與譯註可審計；receipt（`receipts/dg-rust.md`）的逐節分類、14 條 C 類要點與本檔獨立複核結果一致（code block 16=16 全等、token 計數、舊措辭掃描 0 hit 均獨立重現）。扣分點：譯註 3 的過時「未登錄／待裁決」宣稱本身已是 noise（見 🟡-1）；L427 標題括注引入 EN 標題不存在的詞（見 🟢-1）。

## 問題清單

**🔴（0）**——無。

**🟡-1 譯註 3「未登錄於 glossary」宣稱過時（註解層，W2a 前殘留）**
- 位置：`ai-analysis/docs-zh/developer_guide/rust.md:758`。
- 證據：glossary.md:34 A 類群組條目已含 `wire / stub / spec / builder / client / production / payload / metadata / fence / typestate`（commit `5128f45eca`，2026-08-19，HEAD 內）；ZH 頁 diff 確認 W2a 未改此條。
- 影響：讀者依譯註以為處置未定，實則 glossary 已裁定且與頁面用法一致；正文零影響。
- 建議修法：改寫為「wire／spec／builder／stub／client／metadata／payload／production／fence／typestate 等保留英文（glossary A 類群組條目已登錄）；soundness／provenance／…採中譯加括注」，刪去「建議已列於翻譯報告，待裁決」。

**🟢-1 L427 標題括注 `（value type）` 無 EN 對應詞（W2a 前既有）**
- EN 標題為 `Domain numeric types`，無 "value type"；ZH「領域數值型別（value type）」的括注把 numeric type 與 glossary 的 值型別（value type）（L71，Price/Quantity/Money 語境）混接。語義無害（該節講的正是這組型別），receipt 標此節「無 diff／不動」。可選修法：去括注或改為「領域數值型別」，非必改。

**🟢-2 `綁定`×2 與 `繫結（binding）` 共存**
- L275「pattern 綁定」（EN "bind error patterns"，動詞）與 L758「直接綁定」（比喻動詞）均非 PyO3 binding 名詞，與 glossary B 詞 `繫結（binding）` 不衝突。記錄備查，避免後續誤「統一」成繫結而引入錯詞。

## 建議

1.（🟡-1，優先）修譯註 3 過時宣稱——單行改寫，可併入下次碰此頁的工單，不必專開。
2.（🟢-1，可選）L427 標題括注正規化。
3.（既有待辦確認）receipt「新術語待辦」7 詞的 glossary 補錄仍待主 session 裁決——本檔複核確認 7 詞確實未收錄且首現括注到位，補錄前現狀可安全運作。
4. 無需回改正文：五個新節、bon 政策反轉、code sample 三個風險面全部通過獨立複核。
