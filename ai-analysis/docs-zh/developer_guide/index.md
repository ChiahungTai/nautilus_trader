# 開發者指南（Developer Guide）

> 原文：[docs/developer_guide/index.md](../../../docs/developer_guide/index.md) · 最後對齊 `55c0e82053` · EN blob: `bda18139474a665fa564629b848dd6f510e5f967`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 developer_guide 的導覽：說明 NautilusTrader「Rust 核心＋Python 繫結（binding）」的雙語架構與分工（Rust 負責效能關鍵路徑、Python 提供使用者 API、PyO3 搭橋），並列出全部 21 個子頁連結——從環境設定、設計原則、編碼標準、測試、效能基準到 FFI 與插件。想系統性了解 NT 開發與貢獻流程的讀者由此進入。

## 正文

開發與擴展 NautilusTrader、或回饋貢獻本專案的指引。

NautilusTrader 具有 **Rust 核心＋Python 繫結（binding）**：

- **Rust** 負責網路、資料解析、委託（order）撮合與其他效能關鍵操作。
- **Python** 提供面向使用者的 API，用於策略開發、配置與系統整合。
- **PyO3** 在兩者之間搭橋，以最小的開銷把 Rust 功能暴露給 Python。

> This approach combines Python's simplicity and ecosystem with Rust's performance and memory safety.

此作法結合了 Python 的簡潔與生態系，以及 Rust 的效能與記憶體安全。

## 目錄（Contents）

- [環境設定（Environment Setup）](../../../docs/developer_guide/environment_setup.md)
- [設計原則（Design Principles）](../../../docs/developer_guide/design_principles.md)
- [回呼（callback）派發合約（callback dispatch contract）](../../../docs/developer_guide/callback_dispatch.md)
- [runtime 符合規範（conformance）合約（Runtime Conformance Contract）](../../../docs/developer_guide/runtime_conformance.md)
- [編碼標準（Coding Standards）](../../../docs/developer_guide/coding_standards.md)
- [Shell](../../../docs/developer_guide/shell.md)
- [Rust](../../../docs/developer_guide/rust.md)
- [Python](../../../docs/developer_guide/python.md)
- [測試（Testing）](../../../docs/developer_guide/testing.md)
- [測試資料集（Test Datasets）](../../../docs/developer_guide/test_datasets.md)
- [文件風格（Docs Style）](../../../docs/developer_guide/docs.md)
- [Markdown 風格（Markdown Style）](../../../docs/developer_guide/markdown_style.md)
- [版本資訊（Release Notes）](../../../docs/developer_guide/releases.md)
- [安全架構（Security Architecture）](../../../docs/developer_guide/security.md)
- [Adapters](../../../docs/developer_guide/adapters.md)
- [Python adapter 介面（Python Adapter Interface）](../../../docs/developer_guide/python_adapters.md)
- [資料測試 Spec（Data Testing Spec）](../../../docs/developer_guide/spec_data_testing.md)
- [執行測試 Spec（Execution Testing Spec）](../../../docs/developer_guide/spec_exec_testing.md)
- [效能基準（Benchmarking）](../../../docs/developer_guide/benchmarking.md)
- [FFI 記憶體合約（FFI Memory Contract）](../../../docs/developer_guide/ffi.md)
- [插件（Plugins）](../../../docs/developer_guide/plugins.md)
