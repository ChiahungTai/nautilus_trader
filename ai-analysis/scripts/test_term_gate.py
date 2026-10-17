#!/usr/bin/env python3
"""term_gate B 類 gate 的 fixture 測試（stdlib unittest）。

以 TemporaryDirectory 造最小 fixture（glossary.md B 表＋docs-zh 單頁），
複製 term_gate.py 進 fixture 後以 subprocess 執行，驗證 HTML 註釋豁免面：
`<!-- ... -->` 內的 bare B-term（單行＋跨行）不報；同一詞在正文裸出仍報；
註釋同列後續正文仍受檢；正文括注形式不報（既有行為回歸）。
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "term_gate.py")

GLOSSARY = """# glossary fixture

## B. 中譯＋每次括注

| EN | 譯名 |
|----|------|
| order | 委託（order） |

## C. 中譯（首現括注）

（fixture 無 C 詞）
"""

# 單行＋跨行註釋各含 bare 委託；正文僅括注形式 → 應 0 finding
PAGE_ALL_EXEMPT = """# 執行（fixture）

> 原文：fixture

<!-- TODO(W2a): 單行註釋內的委託 -->

<!-- TODO(W2a): 跨行註釋首行的委託
跨行第二行仍有委託 -->

正文首次提及委託（order）採括注形式，不應報。
"""

# 同上註釋，另加一行正文 bare 委託 → 應僅報該筆
PAGE_ONE_PROSE_BARE = PAGE_ALL_EXEMPT + "\n正文第二次裸出委託應報。\n"

# 註釋同列後續正文 bare 委託 → 正文部分仍應報
PAGE_SAME_LINE_PROSE = "<!-- 註釋內委託 --> 同列後續正文的委託應報。\n"


class TermGateFixture:
    """fixture ai-analysis 樹：scripts/term_gate.py＋glossary.md＋docs-zh/。"""

    def __init__(self, root: str) -> None:
        self.ai = os.path.join(root, "ai-analysis")
        scripts = os.path.join(self.ai, "scripts")
        os.makedirs(scripts)
        os.makedirs(os.path.join(self.ai, "docs-zh", "concepts"))
        shutil.copy(SCRIPT, os.path.join(scripts, "term_gate.py"))
        with open(os.path.join(self.ai, "glossary.md"), "w", encoding="utf-8") as f:
            f.write(GLOSSARY)

    def write_page(self, name: str, content: str) -> None:
        path = os.path.join(self.ai, "docs-zh", "concepts", name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    def run_gate(self) -> subprocess.CompletedProcess[str]:
        script = os.path.join(self.ai, "scripts", "term_gate.py")
        return subprocess.run(
            [sys.executable, script],
            capture_output=True,
            text=True,
            check=False,
        )


class CommentExemptionTest(unittest.TestCase):
    def _fixture(self, pages: dict[str, str]) -> TermGateFixture:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        fixture = TermGateFixture(tmp.name)
        for name, content in pages.items():
            fixture.write_page(name, content)
        return fixture

    @staticmethod
    def finding_lines(stdout: str) -> list[str]:
        return [ln for ln in stdout.splitlines() if "concepts/" in ln]

    def test_comment_terms_pass(self) -> None:
        fixture = self._fixture({"x.md": PAGE_ALL_EXEMPT})
        result = fixture.run_gate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            "[OK] term_gate: 1 strict B-pairs, 0 bare occurrences", result.stdout
        )

    def test_prose_bare_still_reported(self) -> None:
        fixture = self._fixture({"x.md": PAGE_ONE_PROSE_BARE})
        result = fixture.run_gate()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[FAIL] 1 bare B-term occurrence(s):", result.stdout)
        lines = self.finding_lines(result.stdout)
        self.assertEqual(len(lines), 1, result.stdout)
        self.assertIn("正文第二次裸出委託應報", lines[0])
        for comment_ctx in ("單行註釋內的委託", "跨行註釋首行的委託", "跨行第二行仍有委託"):
            self.assertNotIn(comment_ctx, result.stdout)

    def test_same_line_prose_after_comment(self) -> None:
        fixture = self._fixture({"x.md": PAGE_SAME_LINE_PROSE})
        result = fixture.run_gate()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        lines = self.finding_lines(result.stdout)
        self.assertEqual(len(lines), 1, result.stdout)
        self.assertIn("同列後續正文的委託應報", lines[0])
        self.assertNotIn("註釋內委託", lines[0])


if __name__ == "__main__":
    unittest.main()
