# wheel 建置鏈：cargo → 可 import 的 nautilus_trader（ops-1）

> **讀者**：跑 `make build` 失敗、stub 生成出錯、或被 `check-generated-drift` 擋下來，需要定位「建置／安裝失敗去哪查」的人。
> **定位**：callstack-plan ops-1——從 cargo build 到可 import 的 nautilus_trader：stub 生成→fixup→drift gate 全鏈（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[crates/AGENTS.md](../../../crates/AGENTS.md)（pyo3＝PyO3 shell 來源）、[nautilus-cli.md](nautilus-cli.md)（ops-4：另一顆 Rust binary）、docs/getting_started/installation.md（官方安裝路徑）。

## 1. 入口總表

| 入口 | 形態 | 觸發 |
|---|---|---|
| `make build` | 開發主建置 | py-stubs（stamp 判斷）→ maturin develop --release 裝進 venv（Makefile:310） |
| `make build-debug` | 開發除錯建置 | 同上但 --profile nextest（Makefile:315） |
| `make build-wheel` | wheel 發佈 | sync → maturin build --release --out ../dist（Makefile:320） |
| `make install`／`install-debug` | 依赖＋安裝 | 等於 sync＋build 組合（Makefile:302） |
| `make py-stubs` | 單獨重生成 stub | stamp 過期才重跑 generate_stubs.py（Makefile:345） |
| `make check-generated-drift` | drift gate | git diff 比對 committed 生成物（Makefile:348） |
| `python generate_stubs.py [stubs\|build\|all]` | 直跑 | 開發者手動重生成 stub／建置（python/generate_stubs.py:3208） |
| `cargo run --bin python-stub-gen` | 直跑 Rust | 只跑 stub binary 本體（crates/pyo3/Cargo.toml:178） |

**環境警語**：
- ⚠ 官方建議安裝在獨立 virtual environment 隔離 dependencies（docs/getting_started/installation.md:30）；source build 需 `PYO3_PYTHON`，Linux 另需 `LD_LIBRARY_PATH`、跑 Rust 測試需 `PYTHONHOME`（installation.md:277-284）。
- ⚠ examples／任何 `import nautilus_trader` 在跑之前需先 `make build`——Rust 變更後重編譯是 README 明載的工作流（README.md:580）。
- ⚠ Makefile target 行本身無 `.py`/`.rs` 錨，tour 工具會跳過 Makefile 幀（設計）——本文幀以鏈上真實 `.rs`/`.py` 為錨，Makefile target 名進本表與敘事。
- ⚠ `make build`「什麼都沒做」多半不是壞了：stamp 檔 `target/.py-stubs.stamp`（Makefile:145）判斷輸入未變即跳過 stub 重生成。

## 2. 主 call stack

### 場景 1：make build 主鏈（stamp → docstring/stub 前置 → maturin 編譯）

stamp rule 以無參呼叫 `python generate_stubs.py`（Makefile:337-342，`NAUTILUS_STUB_PROFILE=nextest`），action 預設 `stubs`——先 docstring 再 stub，不建 extension：

```
main python/generate_stubs.py:3208  # action 預設 stubs：docstring→stub 兩段前置（build/all 才建 extension）
├── main python/generate_docstrings.py:478  # 掃各 crate src/python：底層 Rust 文檔→回寫 PyO3 doc comments
├── generate_stubs python/generate_stubs.py:293  # stub 生成總編排：組 cargo 命令→執行→七大後處理
│   ├── load_pyproject python/generate_stubs.py:265  # 讀 python/pyproject.toml（module-name／maturin features）
│   ├── resolve_python_stub_root python/generate_stubs.py:274  # maturin python-source 決定 .pyi 落地根目錄
│   ├── stub_generator_command python/generate_stubs.py:367  # 組 cargo run --bin python-stub-gen --profile nextest
│   ├── python_libdir_env python/generate_stubs.py:240  # 注 DYLD/LD_LIBRARY_PATH 讓 binary 找 libpython
│   └── run_command python/generate_stubs.py:212  # subprocess 執行 cargo；非零碼 raise CalledProcessError
│       └── main crates/pyo3/bin/stub_gen.rs:18  # python-stub-gen binary：stub_info()?.generate()? 兩步
│           └── stub_info crates/pyo3/src/lib.rs:316  # StubInfo::from_pyproject_toml（讀 ../python/pyproject.toml）
└── build_extension python/generate_stubs.py:3196  # 僅 action=build/all：maturin develop --release
```

（`make build` 的 maturin 步驟在 Makefile:312——stamp 前置完成後另起 `maturin develop --release` 編譯 cdylib 並裝進 venv；`generate()` 本體在上游 crate pyo3-stub-gen，非本 repo。）

### 場景 2：.pyi 後處理／fixup 管線（generate_stubs 的 Python 側第二階段）

pyo3-stub-gen 的原生輸出不合用——此管線逐 `.pyi` 修 header／改名／語義回填／格式化，是「生成物壞了」最常見的查修面：

```
generate_stubs python/generate_stubs.py:293  # .pyi 落地後依序跑七大後處理（333-340 行）
├── write_config_stub python/generate_stubs.py:380  # 用 ast 從 config/__init__.py 導出 facade stub（驗 __all__）
├── post_process_stubs python/generate_stubs.py:458  # 逐 .pyi 的十六步文字轉換主體
│   ├── collect_rust_class_fixups python/generate_stubs.py:748  # 掃 crates/**/*.rs 收 getter／staticmethod／signature 元資料
│   ├── collect_renamed_enums python/generate_stubs.py:777  # 收 rename_all=SCREAMING_SNAKE_CASE 的 enum 清單
│   ├── collect_renamed_enum_variants python/generate_stubs.py:820  # 收這些 enum 的 Rust variant 名
│   ├── fix_stub_header python/generate_stubs.py:2005  # 統一 stub header＋ruff noqa
│   ├── rename_enum_variants python/generate_stubs.py:893  # variant PascalCase→SCREAMING_SNAKE_CASE
│   ├── rename_methods python/generate_stubs.py:2223  # py_new→__init__ 等方法改名
│   ├── apply_rust_class_fixups python/generate_stubs.py:1611  # @property／@staticmethod 語義回填
│   ├── rename_stub_classes python/generate_stubs.py:1647  # #[pyclass(name=...)] 的 Rust 名→Python 公開名
│   ├── remove_final_from_subclassable_classes python/generate_stubs.py:1667  # #[pyclass(subclass)] 拔 @typing.final
│   ├── strip_docstrings python/generate_stubs.py:2311  # 拔 stub 內 docstring（runtime __doc__ 為單一來源）
│   ├── add_optional_defaults python/generate_stubs.py:2495  # Optional 參數補 = None 預設
│   ├── apply_signature_defaults python/generate_stubs.py:2534  # #[pyo3(signature)] 的 Rust 預設值→Python 語法
│   ├── add_missing_model_imports python/generate_stubs.py:2737  # 補未加限定詞 model 符號的 import
│   ├── inject_reexports python/generate_stubs.py:432  # 手寫 Python 符號 re-export 回注入（EXTRA_REEXPORTS 表）
│   └── normalize_stub_content python/generate_stubs.py:2887  # 格式正規化＋清孤兒裝飾器／空 __all__
├── relocate_classes_from_libnautilus python/generate_stubs.py:2030  # _libnautilus stub 類搬遷到目標模組（MODULE_FIXUPS）
├── inject_module_constants python/generate_stubs.py:3028  # Rust 常數注入模組 stub 並補 __all__
├── sync_adapter_all_exports python/generate_stubs.py:3086  # stub __all__ 對齊 runtime __init__.py（不齊即 raise）
├── format_stub_files python/generate_stubs.py:3183  # ruff check --fix＋ruff format 全部 .pyi
└── remove_stale_top_level_adapter_stubs python/generate_stubs.py:523  # 清舊平面布局殘留的頂層 adapter stub
```

### 場景 3：wheel 編譯與可 import 終點

`make build-wheel`（Makefile:320-322）與 `make build` 的 maturin 步驟最終都落到同一顆 cdylib；`import nautilus_trader` 時的載入邊界：

```
import _libnautilus python/nautilus_trader/__init__.py:27  # 薄 PyO3 shell：star-import 觸發 cdylib 載入
└── _libnautilus crates/pyo3/src/lib.rs:76  # #[pymodule] init：各子模組逐一註冊進 sys.modules
```

（`#[pymodule]` 函式名必須等同 Cargo.toml `lib.name`（lib.rs:75 註解明言）；`__version__` 取自 distribution metadata 而非硬編碼。）

### 場景 4：drift gate（check-generated-drift 比對 committed 生成物）

gate 本體是純 shell（git diff 五類目標＋untracked 檢查，drift 即 exit 1）；修復路徑＝重跑生成器後 stage／commit：

```
check-generated-drift scripts/ci/check-generated-drift.bash:16  # git diff --quiet 五類目標＋untracked；drift→exit 1（shell 幀無錨）
main python/generate_stubs.py:3208  # 修 drift＝make py-stubs 重跑（路徑同場景 1）
└── generate_stubs python/generate_stubs.py:293  # 重寫 .pyi；stage／commit 後 gate 轉綠
```

## 3. 分層敘事

- **Makefile 層**：stamp 機制是本鏈的調度核心——`target/.py-stubs.stamp` 的輸入清單（Makefile:148-154）涵蓋 Cargo.lock／Makefile／兩個生成器／pyproject.toml／uv.lock／`crates/**/*.rs`＋Cargo.toml／`patches/pyo3-stub-gen`／`python/nautilus_trader/**` 的 `.py` 與 `.pyi`；任何一項變動都觸發重生成，生成完 touch stamp（Makefile:342）。所有 recipe 前綴 `VIRTUAL_ENV=`（清空）＋`CARGO_TARGET_DIR=$(TARGET_DIR)`——刻意讓 uv 全權管理 interpreter，並讓 stub 生成與 maturin 共用 `target/`（首次 stub 生成的 cargo 編譯與後續 extension 編譯共享快取，也意味首次跑最慢）。
- **docstring 層**：`generate_stubs.py` 的 main 先以 subprocess 跑 `generate_docstrings.py`（generate_stubs.py:3223-3228）——方向是**回寫 Rust source**：把底層 Rust 文檔轉成 PyO3 doc comments 寫進 `crates/**/src/python/**` 的 `.rs` 檔（`--dry-run` 可預覽）。這解釋了 drift gate 為何盯 `.rs` 檔（check-generated-drift.bash:9）：docstring 生成會改 Rust 檔案。
- **stub 生成層**：`stub_generator_command` 跑的是 `cargo run --bin python-stub-gen --profile nextest`（CARGO_CI_PROFILE 預設 nextest，Makefile:140）——**stub 生成本身就是一次 cargo 編譯**，pyo3-stub-gen 的 `StubInfo` 讀的是同一份 `python/pyproject.toml`（lib.rs:316-324），`module-name = "nautilus_trader._libnautilus"`（pyproject.toml:48）決定 stub 樹根。生成器 feature 面＝pyproject features 減 `extension-module` 再**硬編碼追加** `nautilus-interactive-brokers/gateway`（generate_stubs.py:308-313）。
- **fixup 層**：pyo3-stub-gen 原生輸出只有骨架——`@property`／`@staticmethod` 語義、SCREAMING_SNAKE_CASE variant、signature 預設值全靠 Python 側掃 Rust source 補回（collect_rust_class_fixups 等）。手寫 Python 符號（如 `ReportProvider`）每次重生成都會被 generator 丟掉，靠 `EXTRA_REEXPORTS` 表回注入（generate_stubs.py:163-207 註解明言此機制）。
- **錯誤路徑**：cargo 失敗→`run_command` raise `CalledProcessError`→`main` 接住回 1（generate_stubs.py:3240-3245）；無 `.pyi` 產出→`generate_stubs` 回 False→main 回 1（:326-328）；uv CPython shared build 下 binary 找不到 libpython→靠 `python_libdir_env` 注入 `DYLD_LIBRARY_PATH`（macOS）救（:240-262）。gate 端 drift→exit 1 並印 `Run make py-stubs` 提示（check-generated-drift.bash:21-22）。
- **IO 副作用**：本鏈會**改動 source tree 三處**——回寫 `.rs` doc comments、改寫 `python/nautilus_trader/**/*.pyi`、maturin 裝 extension 進 venv＋產出 `dist/` wheel（build-wheel）。這也是 drift gate 存在的原因：生成物是 committed 的，本地重跑必定產生 diff。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| pyproject.toml → StubInfo | maturin 設定（module-name／features）餵 stub 生成 | crates/pyo3/src/lib.rs:324 |
| maturin features → cargo features | 剝 extension-module＋硬編碼追加 IB gateway | python/generate_stubs.py:308 |
| Rust 文檔 → PyO3 doc comments | 底層 Rust 文檔轉換回寫 `.rs`（`--dry-run` 可預覽） | python/generate_docstrings.py:478 |
| Rust source → fixup 元資料 | 掃 `#[pyclass]`／`#[pymethods]`／`#[pyo3(signature)]` 屬性 | python/generate_stubs.py:748 |
| Rust 預設值 → Python 語法 | `true→True`／`Some(x)→x`／`Decimal::ZERO→decimal.Decimal(0)` 等 | python/generate_stubs.py:2534 |
| variant 命名 | PascalCase→SCREAMING_SNAKE_CASE（heck 同款切詞演算法） | python/generate_stubs.py:893 |
| runtime `__init__.py` → stub | config facade 用 ast 導出；adapter `__all__` 對齊 runtime | python/generate_stubs.py:380／:3086 |
| cdylib → sys.modules | `#[pymodule]` init 把子模組註冊進 `sys.modules` | crates/pyo3/src/lib.rs:76 |

## 5. 不變量與陷阱

- 🟡 **stub 生成的 feature 面與 wheel 不完全同源**（generate_stubs.py:311-313）：`extension-module` 被剝掉後靠硬編碼補 `nautilus-interactive-brokers/gateway`——pyproject features 改動時這條隱式追加不會跟著動，stub API 面可能與實際編譯面脫節。
- 🟡 **生成器修改 source tree 而非只產出產物**：docstring 階段回寫 `.rs`、stub 階段改寫 `.pyi`——以為「只是跑個建置」的開發者會發現 working tree 出現非預期 diff；`.pyi` 又在 stamp 輸入清單內（Makefile:153），手改 `.pyi` 會觸發下次重生成並被覆蓋（生成物不可手改的雙重保護：stamp＋drift gate）。
- 🟡 **libpython 定位靠隱式 env 注入**（generate_stubs.py:240-262）：uv-managed CPython（shared build）下 `python-stub-gen` 無 rpath，症狀是 dyld linker 錯誤而非 Python 錯誤——排查者容易誤判成 cargo 壞了；只在非 Windows＋`Py_ENABLE_SHARED` 生效。
- 🟢 **fail-loud 密集的生成管線**：無 `.pyi` 產出即回 1（:326-328）；config facade imports 與 `__all__` 不一致 raise ValueError（:412-418）；runtime `__all__` 有 stub 缺的名字 raise ValueError（:3144-3158）——寧崩潰不 silently shipping broken stub（3144 註解原話）。
- 🟢 **drift gate 連 untracked 都擋**（check-generated-drift.bash:14-16）：忘 commit 的新生成 `.pyi` 一樣被抓——生成物落地即須進版控的 invariant 由機械保證。
- 🟢 **stamp 輸入清單含 Makefile 與 Cargo.lock**（Makefile:149-150）：工具鏈版本變動也會觸發 stub 重生成，避免「換機器後 stub 悄悄過期」。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| 編排入口 | `main`／`generate_stubs`／`build_extension` | python/generate_stubs.py:3208／:293／:3196 |
| 編排入口 | `main`（docstring 前置） | python/generate_docstrings.py:478 |
| 命令組裝 | `stub_generator_command`／`run_command`／`python_libdir_env` | python/generate_stubs.py:367／:212／:240 |
| pyproject 讀取 | `load_pyproject`／`resolve_python_stub_root` | python/generate_stubs.py:265／:274 |
| Rust stub binary | `main` | crates/pyo3/bin/stub_gen.rs:18 |
| Rust stub 設定 | `stub_info` | crates/pyo3/src/lib.rs:316 |
| cdylib 入口 | `_libnautilus`（#[pymodule]） | crates/pyo3/src/lib.rs:76 |
| fixup 收集 | `collect_rust_class_fixups`／`collect_renamed_enums`／`collect_renamed_enum_variants` | python/generate_stubs.py:748／:777／:820 |
| fixup 轉換 | `fix_stub_header`／`rename_enum_variants`／`rename_methods`／`apply_rust_class_fixups` | python/generate_stubs.py:2005／:893／:2223／:1611 |
| fixup 轉換 | `rename_stub_classes`／`remove_final_from_subclassable_classes`／`strip_docstrings` | python/generate_stubs.py:1647／:1667／:2311 |
| fixup 轉換 | `add_optional_defaults`／`apply_signature_defaults`／`add_missing_model_imports` | python/generate_stubs.py:2495／:2534／:2737 |
| fixup 轉換 | `inject_reexports`／`normalize_stub_content` | python/generate_stubs.py:432／:2887 |
| 後處理編排 | `write_config_stub`／`post_process_stubs` | python/generate_stubs.py:380／:458 |
| 後處理編排 | `relocate_classes_from_libnautilus`／`inject_module_constants`／`sync_adapter_all_exports` | python/generate_stubs.py:2030／:3028／:3086 |
| 後處理編排 | `format_stub_files`／`remove_stale_top_level_adapter_stubs` | python/generate_stubs.py:3183／:523 |
| drift gate | `check-generated-drift.bash`（shell） | scripts/ci/check-generated-drift.bash:16 |
| shell 入口 | `import _libnautilus`（模組層） | python/nautilus_trader/__init__.py:27 |
