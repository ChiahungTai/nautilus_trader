#!/usr/bin/env python3
"""term_gate B 類 gate 的 fixture 測試（stdlib unittest）。

以 TemporaryDirectory 造最小 fixture（glossary.md B 表＋docs-zh 單頁），
複製 term_gate.py 進 fixture 後以 subprocess 執行，驗證 HTML 註釋豁免面：
`<!-- ... -->` 內的 bare B-term（單行＋跨行）不報；同一詞在正文裸出仍報；
註釋同列後續正文仍受檢；正文括注形式不報（既有行為回歸）；
B 詞與括注間僅容至多一個換行（含 CRLF）＋前後空白（硬換行譯文仍是已括注詞；
多空行或非空白字元仍判裸用）；
碰撞詞複合：C 複合詞「強化學習」含 B 詞「強化」子字串，隨複合詞剝除（縱無括注），
同頁裸「強化」仍報。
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

# B 詞與括注間為硬換行：渲染上跨行仍是一個已括注詞 → 不應報
PAGE_HARDWRAP_ANNOTATED = "譯文採硬換行時可出現外部委託\n（external order）形式，不應報。\n"

# B 詞與括注間為句號（非空白字元）：不容許誤吞 → 仍屬裸用應報
PAGE_PERIOD_GAP = "正文提及外部委託。其他（external order）間有句號，仍應報。\n"

# B 詞與括注間為多空行（兩個換行）：非單一硬換行 → 仍屬裸用應報
PAGE_MULTI_BLANK_GAP = "譯文以多空行分離時出現外部委託\n\n（external order）仍應報。\n"

# B 詞與括注間為 CRLF 斷行：單一換行（含 CRLF）→ 已括注，不應報
PAGE_CRLF_ANNOTATED = "譯文採 CRLF 斷行時可出現外部委託\r\n（external order）形式，不應報。\n"

# 碰撞詞 fixture：B 表含 hardening「強化（hardening）」；其子字串「強化學習」為 C 複合詞
GLOSSARY_HARDENING = """# glossary fixture (hardening)

## B. 中譯＋每次括注

| EN | 譯名 |
|----|------|
| hardening | 強化（hardening） |

## C. 中譯（首現括注）

| reinforcement learning | 強化學習 |
"""

# C 複合詞「強化學習（RL）」非裸用「強化」→ 不應報
PAGE_RL_COMPOUND = "高吞吐模擬支援以強化學習（RL）訓練 AI 交易代理之類的工作負載。\n"

# 複合詞前後有其他字元（需…能力）且無括注：「強化」仍隨「強化學習」剝除 → 不應報
# （既有 tradeoff 行為鎖定：複合詞剝除優先於 B 詞強制括注）
PAGE_RL_COMPOUND_EMBEDDED = "模型上線前需強化學習能力，之後再評估部署。\n"

# 同 fixture 譯文另含裸「強化」（非複合詞，僅一筆）→ 應報該筆
PAGE_RL_AND_BARE = PAGE_RL_COMPOUND + "部署後仍需持續強化，此筆裸用應報。\n"


class TermGateFixture:
    """fixture ai-analysis 樹：scripts/term_gate.py＋glossary.md＋docs-zh/。"""

    def __init__(self, root: str, glossary: str = GLOSSARY) -> None:
        self.ai = os.path.join(root, "ai-analysis")
        scripts = os.path.join(self.ai, "scripts")
        os.makedirs(scripts)
        os.makedirs(os.path.join(self.ai, "docs-zh", "concepts"))
        shutil.copy(SCRIPT, os.path.join(scripts, "term_gate.py"))
        with open(os.path.join(self.ai, "glossary.md"), "w", encoding="utf-8") as f:
            f.write(glossary)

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


class _FixtureGateTest(unittest.TestCase):
    def _fixture(
        self, pages: dict[str, str], glossary: str = GLOSSARY
    ) -> TermGateFixture:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        fixture = TermGateFixture(tmp.name, glossary)
        for name, content in pages.items():
            fixture.write_page(name, content)
        return fixture

    @staticmethod
    def finding_lines(stdout: str) -> list[str]:
        return [ln for ln in stdout.splitlines() if "concepts/" in ln]


class CommentExemptionTest(_FixtureGateTest):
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


class AnnotationGapTest(_FixtureGateTest):
    def test_newline_between_term_and_paren_passes(self) -> None:
        fixture = self._fixture({"x.md": PAGE_HARDWRAP_ANNOTATED})
        result = fixture.run_gate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            "[OK] term_gate: 1 strict B-pairs, 0 bare occurrences", result.stdout
        )

    def test_non_whitespace_between_term_and_paren_reported(self) -> None:
        fixture = self._fixture({"x.md": PAGE_PERIOD_GAP})
        result = fixture.run_gate()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(len(self.finding_lines(result.stdout)), 1, result.stdout)
        self.assertIn("外部委託", self.finding_lines(result.stdout)[0])

    def test_multiple_blank_lines_between_term_and_paren_reported(self) -> None:
        fixture = self._fixture({"x.md": PAGE_MULTI_BLANK_GAP})
        result = fixture.run_gate()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(len(self.finding_lines(result.stdout)), 1, result.stdout)
        self.assertIn("外部委託", self.finding_lines(result.stdout)[0])

    def test_crlf_between_term_and_paren_passes(self) -> None:
        fixture = self._fixture({"x.md": PAGE_CRLF_ANNOTATED})
        result = fixture.run_gate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            "[OK] term_gate: 1 strict B-pairs, 0 bare occurrences", result.stdout
        )


class CollisionWordTest(_FixtureGateTest):
    def test_rl_compound_not_reported(self) -> None:
        fixture = self._fixture({"x.md": PAGE_RL_COMPOUND}, glossary=GLOSSARY_HARDENING)
        result = fixture.run_gate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            "[OK] term_gate: 1 strict B-pairs, 0 bare occurrences", result.stdout
        )

    def test_rl_compound_without_annotation_not_reported(self) -> None:
        fixture = self._fixture(
            {"x.md": PAGE_RL_COMPOUND_EMBEDDED}, glossary=GLOSSARY_HARDENING
        )
        result = fixture.run_gate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            "[OK] term_gate: 1 strict B-pairs, 0 bare occurrences", result.stdout
        )

    def test_bare_hardening_alongside_rl_compound_reported(self) -> None:
        fixture = self._fixture({"x.md": PAGE_RL_AND_BARE}, glossary=GLOSSARY_HARDENING)
        result = fixture.run_gate()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(len(self.finding_lines(result.stdout)), 1, result.stdout)
        self.assertIn("此筆裸用應報", self.finding_lines(result.stdout)[0])
        self.assertNotIn("強化學習", self.finding_lines(result.stdout)[0])


if __name__ == "__main__":
    unittest.main()
