# FFI 記憶體合約（FFI Memory Contract）

> 原文：[docs/developer_guide/ffi.md](../../../docs/developer_guide/ffi.md) · 最後對齊 `55c0e82053` · EN blob: `589c8f1e1fd4f1df63f4c872ed414ee9398c23ec`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 對外 C FFI 的記憶體安全規則：只有 `nautilus-core` 與 `nautilus-model` 暴露 `ffi` feature；Rust panic 不得 unwind 跨越 `extern "C"`；`CVec` 的恰好一次（exactly-once）釋放、型別專屬 drop 函式、借用的外部緩衝區與不透明指標（opaque pointer）的所有權（ownership）規則，最後附審查清單。[Rust 開發慣例](../../../docs/developer_guide/rust.md)的 FFI 段落即連結本頁；與 [插件（Plugins）](../../../docs/developer_guide/plugins.md)（`nautilus-plugin` 的客端（guest）ABI）是兩套互不相干的合約。

## 正文

NautilusTrader 僅從 `nautilus-core` 與 `nautilus-model` 暴露 C 外部函式介面（FFI）。兩個 crate 都以各自的 `ffi` Cargo feature 閘控該介面，並把匯出模組放在 `crates/core/src/ffi/` 與 `crates/model/src/ffi/` 之下。

其他 workspace crate 使用 Rust API 或 PyO3 繫結（binding）。獨立的 `nautilus-plugin` crate 定義公開的客端（guest）插件 ABI，不共用這份記憶體合約。

以下規則是嚴格的。違反它們可能造成未定義行為（undefined behavior），包括雙重釋放（double free）、記憶體洩漏（memory leak）與無效指標存取。

> The rules below are strict. Violating them can cause undefined behavior, including double frees, memory leaks, and invalid pointer access.

## Panic 處理（Panic handling）

Rust panic 絕不能 unwind 跨越 `extern "C"` 函式。可能 panic 的匯出函式，其實作必須經由 `nautilus_core::ffi::abort_on_panic` 路由——它會記錄該 panic 並在 unwinding 跨越 C 邊界之前中止行程。

## `CVec` 所有權（`CVec` ownership）

`CVec` 以 C 相容的形式表示 Rust vector 配置 metadata。從 `Vec<T>` 建立的 `CVec`，把該配置的唯一所有權（ownership）移交給外部呼叫端。它在 Rust 中刻意既非 `Copy` 也非 `Clone`。但 C 仍可複製其欄位。因此，呼叫端必須強制同一條恰好一次（exactly-once）擁有規則。

| 步驟 | 擁有者 | 動作                                                                       |
| ---- | ------ | -------------------------------------------------------------------------- |
| 1    | Rust   | 把 `Vec<T>` 轉成 `CVec`，將配置移交給呼叫端。                              |
| 2    | 外部   | 讀取元素而不變動 `ptr`、`len` 或 `cap`。                                   |
| 3    | 外部   | 恰好一次（exactly-once）呼叫對應的型別專屬 `vec_drop_*` 函式，釋放該配置。 |

忘記 drop 會洩漏配置；對同一配置 drop 超過一次，可能損壞配置器（allocator）並使行程崩潰。

空的 `CVec` 值具有 `len == 0` 與 `cap == 0`。其指標是不透明的哨兵值（sentinel），不得提領（dereference）。Rust 消費端必須使用 `CVec::into_vec`——它會在檢查指標之前處理空案例。借用消費端基於相同理由必須使用 `CVec::as_slice`。

兩個方法都是 unsafe，因為公開的 metadata 無法證明配置的溯源（provenance）、對齊、初始化或獨佔所有權（ownership）。任何接受呼叫端提供之 `CVec` 並叫用其中任一方法的匯出函式，都必須：

- 是 `unsafe extern "C" fn`。
- 在 `# Safety` 區段記載呼叫端義務。
- 在重構或借用資料之前，驗證 `len`、`cap` 與空指標不變量（invariant）。
- 使用與原始 `Vec<T>` 配置相符的具體元素型別。

## 型別專屬 drop 函式（Type-specific drop functions）

沒有泛型的 `cvec_drop`。把每個配置都重構為 `Vec<u8>`，會給配置器（allocator）錯誤的元素佈局。每個跨越邊界的持有 vector，都需要其精確元素型別對應的 drop 函式，如 `vec_drop_book_levels`、`vec_drop_book_orders` 或 `vec_drop_fills`。

把 drop 函式放在產生者旁邊，讓審查能成對驗證。測試必須涵蓋空哨兵值（sentinel），以及消費端實作的任何 metadata 檢查。

## 借用的外部緩衝區（Borrowed foreign buffers）

在 Rust 之外配置的記憶體，不得重構為 `Vec<T>`。以 `CVec::as_slice` 借用它；當 Rust 需要自有儲存時，以 `to_vec()` 複製。外部呼叫端保留所有權（ownership），且必須以建立該緩衝區的配置器（allocator）釋放原始緩衝區。

## 不透明指標（Opaque pointers）

佈局並非 `repr(C)` 的 model 物件，以不透明指標（opaque pointer）的形式跨越 ABI。產生的標頭對該型別做前向宣告，因此外部呼叫端只能透過匯出函式操作它：

- 建構子回傳來自 `Box::into_raw` 的持有型 `*mut T`。
- 純存取器取 `&T` 或 `&mut T` 參考。
- 每個建構子都必須有對應的 drop 函式。

例如：

```rust
#[unsafe(no_mangle)]
pub extern "C" fn orderbook_new(id: InstrumentId, book_type: BookType) -> *mut OrderBook {
    Box::into_raw(Box::new(OrderBook::new(id, book_type)))
}

/// # Safety
///
/// `book` must be a live owning pointer returned by [`orderbook_new`], and must not
/// be used after this call.
///
/// # Panics
///
/// Panics if `book` is null.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn orderbook_drop(book: *mut OrderBook) {
    abort_on_panic(|| {
        assert!(!book.is_null(), "`book` was NULL");
        // SAFETY: Caller guarantees `book` was allocated by `orderbook_new`
        drop(unsafe { Box::from_raw(book) });
    });
}
```

外部擁有者必須恰好一次（exactly-once）呼叫 drop 函式。它不得複製該指標、消耗兩份副本、或在 drop 之後繼續使用該指標。

## 審查清單（Review checklist）

對每個新增或變更的 FFI 匯出：

- 實作保持在 `nautilus-core` 或 `nautilus-model`。
- 佈局會跨越邊界的每個型別都使用 `repr(C)`。
- 防止 panic unwind 跨越邊界。
- 每個持有的配置都配對一條型別專屬的釋放路徑。
- 在 `# Safety` 文件中完整陳述指標與所有權（ownership）義務。
- 為所有權（ownership）與驗證規則加上聚焦測試。

## 譯註

1. unwind／unwinding 為 Rust panic 生態詞，依 glossary A 類精神保留英文（同 panic／abort）。
2. 「foreign」在本文指 Rust 之外的語言／呼叫端（C 端），譯作「外部」；「Foreign」首字母大寫的 `Foreign` 欄（表格中的擁有者）同此。
3. 本頁為 v2 原生頁面，無 v1 殘留。
4. glossary 詞況（2026-10-18 核實）：double free（雙重釋放（double free））、memory leak（記憶體洩漏（memory leak））、sentinel（哨兵值（sentinel））、opaque pointer（不透明指標（opaque pointer））、exactly-once（恰好一次（exactly-once））、dereference（提領（dereference））均已登錄 glossary B 表（每次括注）；`vec_drop_*`、`ptr`／`len`／`cap` 等欄位名依機械規則保留原文；客端（guest）已登錄 glossary B 表——host／guest 詞對「宿主（host）／客端（guest）」（插件語境，每次括注）。
