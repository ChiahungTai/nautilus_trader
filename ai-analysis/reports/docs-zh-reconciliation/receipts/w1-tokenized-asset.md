# Receipt: W1 tokenized_asset 對帳（1 頁）

- 頁：`ai-analysis/docs-zh/concepts/instruments/tokenized_asset.md`（EN：`docs/concepts/instruments/tokenized_asset.md`）
- 對齊區間：`b3fab0b184..55c0e82053`（檔頭 baseline `b3fab0b184`）
- EN blob @ `55c0e82053`：`2bea4a22a951d494061b8ec3a159762c23767cf2`（檔頭已記錄）
- 日期：2026-10-18

## 逐節分類→處置表

| Hunk（EN drift） | 分類 | 處置 |
|---|---|---|
| 正文首段重寫（一句拆兩句；"…where the trading venue exposes a token **but**…" 條件對比句 → "Use it for …. In these instruments, … a token **whose** economic reference…" 歸屬句） | C | 全段對照新 EN 重譯：「請用於……。在這類金融商品（instrument）中，交易場所掛出的代幣以外部資產為經濟參考。」 |
| 欄位表刪 `maker_fee`／`taker_fee` 兩列 | A | 機械刪除（家族共通項） |
| `*Note: …; …*` → `**Note**: …. ….**`（分號改句號分句） | A | `*註：…；…*` → `**註**：…。……。`（鏡像 A 批譯形） |
| Rust 範例刪 `use rust_decimal_macros::dec;` 與 `.maker_fee(dec!(-0.0002))`／`.taker_fee(dec!(0.001))` 兩行 | A | 機械刪除（fee 為殘留唯一使用處） |
| Python 範例刪 `from decimal import Decimal`（含其後空行）與 `maker_fee=`／`taker_fee=` 兩 kwarg | A | 機械刪除；`min_quantity` 行 trailing comma 依 EN 保留 |
| Adapters 節改敘述句（單 adapter：Kraken） | B | 套 A 批建立譯形：「[Kraken](…) adapter 會為 venue 有提供時的代幣化資產建立或消費 `TokenizedAsset` 金融商品（instrument）。」bullet 摺入句中 |

分類統計：A=4｜B=1｜C=1。

## C 類重譯要點（正文段最易錯三件事）

1. **句構重組非語義重寫**：新 EN 拆兩句——第一句列舉用途（代幣化股票／基金／類似 instrument）、第二句以 "In these instruments" 指代前句並將 "but" 對比改為 "whose" 歸屬（代幣的經濟參考＝外部資產）；沿用舊條件句結構會把歸屬語義譯回對比語義。
2. **指代需落地**："In these instruments" 必須譯出指代（「在這類金融商品（instrument）中」），不可直譯「在這些 instrument 中」造成 B 詞括注形式破壞。
3. **導讀（zh 自有層）不動**：EN 正文語義未變（venue 掛代幣、經濟參考外部資產），僅句構重組——導讀既有對比描述仍準確，不改。

## 譯註層處置

- 舊譯註「範例 `maker_fee=-0.0002` 為負值，即退佣（rebate）…」隨 EN 範例刪費率行而失準——替換為家族標準費率譯註行（currency_pair.md 模板去掉 `InstrumentAny` 尾句——本頁 Rust 範例無該包裹行）：「`maker_fee`／`taker_fee` 已自欄位表與範例移除：…（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。」
- AAPLx 建模示範譯註與 v2 import 譯註不變（描述內容仍在頁上）。

## 新術語待辦

無（本頁無 glossary 未收新詞）。

## 待分流清單

無（fee 內容為刪除，非移往他頁）。

## 未涵蓋變更＝零聲明

`git diff b3fab0b184..55c0e82053 -- docs/concepts/instruments/tokenized_asset.md` 全部 6 個 hunk 皆已套入；diff 之外既譯內容未動（導讀／譯註屬 zh 自有層）。殘留機械檢查：`rg 'rust_decimal_macros|from decimal import Decimal|dec!\('`＝0 命中；`rg 'maker_fee'` 本頁僅譯註歷史敘述 1 行。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit 0；尾行：`[OK] term_gate: 336 strict B-pairs, 0 bare occurrences`
- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0；尾行：`[OK] link_check: 1986 link(s) all resolve`
- 語義 0 findings（本頁在 corpus 全綠之下）。

## 並行變更聲明

本工單為 W1 補漏批：同一 worker 於同 session 另執行四類機械修（import 字母序復原 ×3、表格欄寬 ×4 頁、trailing 譯註 ×2、instruments A 批費率譯註 ×9），涉及檔案與本頁互不重疊（除 crypto_perpetual 同批兩改：表格欄寬＋費率譯註，皆在指名清單）。working tree 另有先前 W1 波次未 commit 變更在場（gate 以全 corpus 計數，兩 gate 皆 exit 0）。
