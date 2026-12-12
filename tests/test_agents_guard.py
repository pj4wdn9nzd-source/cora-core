"""Tests for agents-guard.py, warn only. Synthetic only."""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).parent.parent / "tools" / "agents-guard.py"
_spec = importlib.util.spec_from_file_location("ag", TOOL)
ag = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ag)


class T(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(ag.warnings(b"# AGENTS\n\n- Verify before stating.\n"), [])

    def test_clean_operating_file(self):
        text = ("# Operating rules\n\n- Verify before stating.\n"
                "- Retrieve before use, and keep the core tight.\n")
        self.assertEqual(ag.warnings(text.encode()), [])

    def test_total_over(self):
        self.assertTrue(any("warning line" in w
                            for w in ag.warnings(b"x" * 5001)))

    def test_total_boundary(self):
        self.assertEqual(ag.warnings(b"x" * 5000), [])

    def test_long_bullet(self):
        found = ag.warnings(("- " + "x" * 1300 + "\n").encode())
        self.assertTrue(any("bullet of 1302" in w for w in found))

    def test_bullet_boundary(self):
        self.assertEqual(ag.warnings(("- " + "x" * 1298 + "\n").encode()), [])

    def test_wrapped_bullet_does_not_evade(self):
        text = "- " + "x" * 700 + "\n  " + "y" * 700 + "\n"
        self.assertTrue(any("bullet of" in w for w in ag.warnings(text.encode())))

    def test_next_bullet_ends_the_block(self):
        text = "- " + "x" * 700 + "\n- " + "y" * 700 + "\n"
        self.assertEqual(ag.warnings(text.encode()), [])

    def test_detail_classes(self):
        for line, name in (("- Merged PR #14.\n", "PR number"),
                           ("- At 169b12e now.\n", "commit hash"),
                           ("- 64 tests passed.\n", "test count"),
                           ("- Got 66 of 72.\n", "score count"),
                           ("- sha256 recorded.\n", "hash"),
                           ("- CI green.\n", "CI status")):
            self.assertTrue(any(name in w for w in ag.warnings(line.encode())),
                            line)

    def test_operating_numbers_ok(self):
        text = ("- Ceiling 13,000 bytes, flag near 19,500 bytes, Guard 1, "
                "Rules 1 to 13, adopted 10 Dec 2026, Phase 5.\n")
        self.assertEqual(ag.warnings(text.encode()), [])

    def test_em_dash_and_bad_utf8(self):
        self.assertTrue(ag.warnings("- a \u2014 b\n".encode()))
        self.assertIn("is not valid UTF-8", ag.warnings(b"- \xff\n"))

    def test_warn_only_exit_0_and_file_untouched(self):
        path = Path(tempfile.mkdtemp()) / "AGENTS.md"
        path.write_bytes(b"- 64 tests passed.\n" + b"x" * 6000)
        before = path.read_bytes()
        r = subprocess.run([sys.executable, str(TOOL), "check", str(path)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("WARN:", r.stdout)
        self.assertIn("warn only, nothing changed", r.stdout)
        self.assertEqual(path.read_bytes(), before)

    def test_missing_file_exit_2(self):
        r = subprocess.run([sys.executable, str(TOOL), "check",
                            "/nonexistent/AGENTS.md"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
