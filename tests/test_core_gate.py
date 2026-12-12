"""Tests for tools/core-gate.py v2. Synthetic only, invented data."""
import importlib.util, unittest
from pathlib import Path
s = importlib.util.spec_from_file_location("g", Path(__file__).parent.parent / "tools" / "core-gate.py")
g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
class T(unittest.TestCase):
    def test_ok(self): self.assertEqual(g.problems(b"- Boat: blue. Detail in topic file.\n"), [])
    def test_long(self): self.assertTrue(g.problems(("- " + "x" * 400 + "\n").encode()))
    def test_cap_boundary(self): self.assertEqual(g.problems(("- " + "x" * 338 + "\n").encode()), [])
    def test_cap_over_by_one(self): self.assertTrue(g.problems(("- " + "x" * 339 + "\n").encode()))
    def test_pr(self): self.assertTrue(g.problems(b"- Merged PR #99 today.\n"))
    def test_hash(self): self.assertTrue(g.problems(b"- At abc1234 now.\n"))
    def test_sha256(self): self.assertTrue(g.problems(b"- sha256 recorded.\n"))
    def test_tests(self): self.assertTrue(g.problems(b"- 64 tests passed.\n"))
    def test_score(self): self.assertTrue(g.problems(b"- Got 3 of 4.\n"))
    def test_ci(self): self.assertTrue(g.problems(b"- CI green.\n"))
    def test_em_dash(self): self.assertTrue(g.problems("- a \u2014 b\n".encode()))
    def test_dates_ok(self): self.assertEqual(g.problems(b"- Renewal until 9 Jul 2027, 15,000 miles, 13,000 bytes.\n"), [])
    def test_names_ok(self): self.assertEqual(g.problems(b"- Harbour Club, Unit-01, Radio 5AM.\n"), [])
    def test_ceiling(self): self.assertTrue(g.problems(b"x" * 13001))
    def test_heading_long_ok(self): self.assertEqual(g.problems(("## " + "x" * 400 + "\n").encode()), [])
if __name__ == "__main__": unittest.main()
