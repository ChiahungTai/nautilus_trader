#!/usr/bin/env python3
"""link_check G0 硬 gate 契約的 fixture 測試（stdlib unittest）。

以 TemporaryDirectory 造最小 git fixture（docs/concepts/{a,b}.md、
ai-analysis/docs-zh/concepts/{a,b}.md 帶「最後對齊」檔頭、README 索引表），
複製 link_check.py 進 fixture repo 後以 subprocess 執行，驗證：
--drift --en-ref 硬 gate 的退出碼（clean 0 / drift·missing·orphan 1 /
dirty·壞 ref·誤用 2）、--drift 單獨仍 advisory exit 0、--emit-blobs 輸出格式。
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "link_check.py")


def en_page(name: str) -> str:
    return f"# {name}\n\n{name} body.\n"


def zh_page(name: str, sha: str) -> str:
    return (
        f"# {name}（譯）\n\n"
        f"> 原文：[docs/concepts/{name}.md](../../../docs/concepts/{name}.md)"
        f" · 最後對齊 `{sha}`\n\n"
        f"{name} 譯文主體。\n"
    )


def readme(rows: list[str]) -> str:
    lines = [
        "# fixture",
        "",
        "## concepts",
        "",
        "| 頁 | 原文 | 譯文 | 狀態 |",
        "|---|---|---|---|",
    ]
    for name in rows:
        lines.append(
            f"| {name} | [docs](../docs/concepts/{name}.md)"
            f" | [譯文](docs-zh/concepts/{name}.md) | ✅ |"
        )
    return "\n".join(lines) + "\n"


class FixtureRepo:
    """fixture git repo：build() 造兩個 commit（EN 基準樹 → ZH+README 對齊樹）。"""

    def __init__(self, root: str) -> None:
        self.repo = os.path.join(root, "repo")

    def git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", "-c", "user.name=test", "-c", "user.email=test@test", *args],
            cwd=self.repo,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, f"git {args}: {result.stderr}"
        return result.stdout

    def write(self, rel: str, content: str) -> None:
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    def commit(self, *paths: str) -> None:
        self.git("add", *paths)
        self.git("commit", "-m", "fixture")

    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        script = os.path.join(self.repo, "ai-analysis", "scripts", "link_check.py")
        return subprocess.run(
            [sys.executable, script, *args],
            cwd=self.repo,
            capture_output=True,
            text=True,
            check=False,
        )


def build_fixture(root: str) -> FixtureRepo:
    fixture = FixtureRepo(root)
    os.makedirs(os.path.join(fixture.repo, "ai-analysis", "scripts"))
    fixture.git("init", "-q")
    shutil.copy(
        SCRIPT,
        os.path.join(fixture.repo, "ai-analysis", "scripts", "link_check.py"),
    )
    fixture.write("docs/concepts/a.md", en_page("a"))
    fixture.write("docs/concepts/b.md", en_page("b"))
    fixture.git("add", "docs")
    fixture.git("commit", "-m", "en baseline")
    baseline = fixture.git("rev-parse", "HEAD").strip()
    fixture.write("ai-analysis/docs-zh/concepts/a.md", zh_page("a", baseline))
    fixture.write("ai-analysis/docs-zh/concepts/b.md", zh_page("b", baseline))
    fixture.write("ai-analysis/README.md", readme(["a", "b"]))
    fixture.commit("ai-analysis/docs-zh", "ai-analysis/README.md")
    return fixture


class GateContractTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.fixture = build_fixture(tmp.name)

    def test_gate_clean_exit0(self) -> None:
        result = self.fixture.run_script("--drift", "--en-ref", "HEAD")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[OK] drift: 2 clean / 0 drifted / 0 manual", result.stdout)
        self.assertIn("[GATE] exit 0: 0 drifted / 0 manual / 0 missing / 0 orphan", result.stdout)

    def test_gate_drifted_exit1(self) -> None:
        self.fixture.write("docs/concepts/a.md", en_page("a") + "new section\n")
        self.fixture.commit("docs/concepts/a.md")
        result = self.fixture.run_script("--drift", "--en-ref", "HEAD")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[DRIFT] 原文已變動，譯文待校對：concepts/a.md", result.stdout)
        self.assertIn(
            "[GATE] exit 1: 1 drifted / 0 manual / 0 missing / 0 orphan", result.stdout
        )

    def test_gate_missing_exit1(self) -> None:
        os.remove(
            os.path.join(self.fixture.repo, "ai-analysis/docs-zh/concepts/b.md")
        )
        self.fixture.write("ai-analysis/README.md", readme(["a"]))
        self.fixture.commit("ai-analysis/docs-zh", "ai-analysis/README.md")
        result = self.fixture.run_script("--drift", "--en-ref", "HEAD")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[MISSING] EN 有而 ZH 無譯文：concepts/b.md", result.stdout)
        self.assertIn(
            "[GATE] exit 1: 0 drifted / 0 manual / 1 missing / 0 orphan", result.stdout
        )

    def test_gate_orphan_exit1(self) -> None:
        baseline = self.fixture.git("rev-parse", "HEAD~1").strip()
        self.fixture.write(
            "ai-analysis/docs-zh/concepts/c.md", zh_page("c", baseline)
        )
        self.fixture.commit("ai-analysis/docs-zh/concepts/c.md")
        result = self.fixture.run_script("--drift", "--en-ref", "HEAD")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[ORPHAN] ZH 有而 EN@HEAD 無對應：concepts/c.md", result.stdout)
        self.assertIn(
            "[GATE] exit 1: 0 drifted / 1 manual / 0 missing / 1 orphan", result.stdout
        )

    def test_universe_scope(self) -> None:
        # universe＝宣告範圍：api_reference/getting_started/how_to 非白名單頁不報
        # missing；範圍內（developer_guide 全量、how_to 白名單）EN 無譯文要報。
        self.fixture.write("docs/api_reference/x.md", en_page("x"))
        self.fixture.write("docs/getting_started/index.md", en_page("index"))
        self.fixture.write("docs/how_to/index.md", en_page("index"))
        self.fixture.write("docs/how_to/configure_live_trading.md", en_page("cfg"))
        self.fixture.write("docs/developer_guide/d.md", en_page("d"))
        self.fixture.write("docs/how_to/write_rust_actor.md", en_page("wra"))
        self.fixture.commit("docs")
        result = self.fixture.run_script("--drift", "--en-ref", "HEAD")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[MISSING] EN 有而 ZH 無譯文：developer_guide/d.md", result.stdout)
        self.assertIn("[MISSING] EN 有而 ZH 無譯文：how_to/write_rust_actor.md", result.stdout)
        for out_of_scope in (
            "api_reference/x.md",
            "getting_started/index.md",
            "how_to/index.md",
            "how_to/configure_live_trading.md",
        ):
            self.assertNotIn(out_of_scope, result.stdout)
        self.assertIn(
            "[GATE] exit 1: 0 drifted / 0 manual / 2 missing / 0 orphan", result.stdout
        )

    def test_gate_dirty_tree_exit2(self) -> None:
        self.fixture.write("docs/concepts/a.md", en_page("a") + "uncommitted\n")
        result = self.fixture.run_script("--drift", "--en-ref", "HEAD")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("[FAIL] working tree dirty", result.stdout + result.stderr)

    def test_gate_bad_ref_exit2(self) -> None:
        result = self.fixture.run_script("--drift", "--en-ref", "deadbeefdead")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("deadbeefdead", result.stdout + result.stderr)

    def test_en_ref_without_drift_exit2(self) -> None:
        result = self.fixture.run_script("--en-ref", "HEAD")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        missing_value = self.fixture.run_script("--drift", "--en-ref")
        self.assertEqual(missing_value.returncode, 2, missing_value.stdout + missing_value.stderr)

    def test_advisory_drift_still_exit0(self) -> None:
        self.fixture.write("docs/concepts/a.md", en_page("a") + "new section\n")
        self.fixture.commit("docs/concepts/a.md")
        result = self.fixture.run_script("--drift")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[DRIFT] 原文已變動，譯文待校對：concepts/a.md", result.stdout)

    def test_emit_blobs(self) -> None:
        result = self.fixture.run_script("--emit-blobs", "HEAD")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 2)
        a_repo, a_en, a_blob = lines[0].split("\t")
        self.assertEqual(a_repo, "ai-analysis/docs-zh/concepts/a.md")
        self.assertEqual(a_en, "docs/concepts/a.md")
        self.assertRegex(a_blob, r"^[0-9a-f]{40,64}$")
        # orphan ZH 頁（EN 在 ref 不存在）輸出 MISSING
        baseline = self.fixture.git("rev-parse", "HEAD~1").strip()
        self.fixture.write(
            "ai-analysis/docs-zh/concepts/c.md", zh_page("c", baseline)
        )
        self.fixture.commit("ai-analysis/docs-zh/concepts/c.md")
        result2 = self.fixture.run_script("--emit-blobs", "HEAD")
        self.assertEqual(result2.returncode, 0, result2.stdout + result2.stderr)
        c_line = [ln for ln in result2.stdout.splitlines() if ln.startswith(
            "ai-analysis/docs-zh/concepts/c.md\t"
        )]
        self.assertEqual(len(c_line), 1)
        self.assertTrue(c_line[0].endswith("\tMISSING"), c_line[0])


if __name__ == "__main__":
    unittest.main()
