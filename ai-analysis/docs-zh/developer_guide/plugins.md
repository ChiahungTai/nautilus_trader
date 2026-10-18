# 插件（Plugins）

> 原文：[docs/developer_guide/plugins.md](../../../docs/developer_guide/plugins.md) · 最後對齊 `55c0e82053` · EN blob: `91980d242d5fb53eb1c4c0935c530d46cab3d816`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁說明 `nautilus-plugin` crate 定義的插件產物合約：獨立編譯的 Rust `cdylib`、以版本化 manifest 表明身份、並跨 C-ABI 邊界交換值。該 crate 只定義產物身份與邊界原語，不負責載入或執行——載入端屬 Nautilus 內部部署。與 [FFI 記憶體合約](../../../docs/developer_guide/ffi.md)（`nautilus-core`／`nautilus-model` 的 C FFI）互不相干；ABI 目前為早期 alpha。

## 正文

`nautilus-plugin` crate 定義 NautilusTrader 插件的產物合約。插件是一個獨立編譯的 Rust `cdylib`，以版本化 manifest 表明自身身份，並跨 C-ABI 邊界交換值。

該 crate 只涵蓋產物身份與邊界原語，不載入、註冊或執行插件。載入端（host）是 Nautilus 內部部署細節，不在本 repo 之內。

:::warning
插件 ABI 處於早期 alpha，合約不穩定。將插件建置釘在相符的 `nautilus-plugin` 版本上。
:::

## 產物合約（Artifact contract）

插件是一個匯出單一進入點符號（entry symbol）`nautilus_plugin_init` 的 Rust `cdylib`。`nautilus_plugin!` 巨集（macro）會產生該符號，連同承載建置身份的靜態 manifest：

```rust
nautilus_plugin::nautilus_plugin! {
    name: "example-plugin",
    vendor: "Nautech",
    version: env!("CARGO_PKG_VERSION"),
}
```

`name` 與 `version` 為必填，`vendor` 預設為空字串。每個產物在模組作用域叫用巨集（macro）一次，在產物的 `Cargo.toml` 中設 `crate-type = ["cdylib"]`，並依賴相符的 `nautilus-plugin` 版本。

## Manifest 相容性（Manifest compatibility）

`nautilus_plugin_init` 接收一個不透明的宿主（host）指標。它回傳保存在行程生命週期儲存中的 `PluginManifest`。若宿主（host）指標為 null 或呼叫 panic，則回傳 null。`PluginManifest::validate` 檢查宿主（host）在註冊前依賴的不變量（invariant）。它會回報找到的每個結構性問題，並在以下情況失敗：

- `abi_version` 不等於 `NAUTILUS_PLUGIN_ABI_VERSION`，或 `build_id.schema_version` 不等於 `PLUGIN_BUILD_ID_VERSION`。
- `plugin_name` 或 `plugin_version` 為空。
- 任何 manifest 字串格式錯誤：非零長度搭配 null 指標，或位元組不是有效的 UTF-8。
- `build_id.precision_mode` 或 `build_id.fixed_precision` 與宿主（host）建置不一致。

之所以驗證精度模式（precision mode），是因為它會改變跨邊界的 model 型別佈局。其餘的建置身份欄位（`nautilus-plugin` 版本、`rustc` 版本、目標三元組（target triple）與建置 profile）僅供診斷。

## 邊界規則（Boundary rules）

只有 `nautilus_plugin::boundary` 中的 `#[repr(C)]` 型別、以及由它們構建的 `#[repr(C)]` 型別，才能出現在跨越邊界的簽名中。`String`、`Vec` 與 `Box<dyn Trait>` 依賴 Rust 不穩定的 ABI，絕不能跨越邊界。panic 同樣不得 unwind 跨越邊界。產生的進入點符號（entry symbol）會捕捉它們並回傳 null。

在現行 ABI 下，插件不會被卸載，因此 manifest 儲存在整個行程生命週期內保持有效。

邊界與 manifest 型別見[該 crate 文件](https://docs.rs/nautilus-plugin)。

## 譯註

1. host／guest 譯作「宿主（host）／客端（guest）」：host 於本頁為插件載入端程式，與 benchmarking 頁「主機（量測用的實體機）」語境不同。
2. 本頁為 v2 原生頁面，無 v1 殘留。
3. glossary 詞況（2026-10-18 核實）：plug-in 已登錄 C 表群組行（自然化譯「插件」，不括注）；target triple（目標三元組（target triple））已登錄 B 表（每次括注）；entry symbol（進入點符號）已登錄 C 表（正文逐處括注，本譯註反序形待對齊後升 B）。manifest、cdylib、alpha 已列 A 表群組行（Rust 產物與版本生態詞，保留英文）；ABI 仍為 glossary 尚未收錄的詞（與生態詞綁定保留英文）。
