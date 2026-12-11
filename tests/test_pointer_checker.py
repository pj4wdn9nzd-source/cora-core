"""Invented-data tests for pointer-checker.py. No live notes."""
import importlib.util
import pathlib
import unittest

p = pathlib.Path(__file__).parent.parent / "tools" / "pointer-checker.py"
s = importlib.util.spec_from_file_location("c", p)
c = importlib.util.module_from_spec(s)
s.loader.exec_module(c)


def n(i, sa="", by="", scope="private"):
    return {"note_id": i or "x", "stable_id": i, "superseded_at": sa,
            "superseded_by": by, "scope": scope}


A, B, D, E, F = "cc-1001", "cc-1002", "cc-1003", "cc-1004", "cc-1005"


class T(unittest.TestCase):
    def test_clean_chain(self):
        self.assertEqual(
            c.check([n(A, "2026-01-01", B), n(B, "2026-01-02", D), n(D)]),
            ([], []))

    def test_missing_is_warning(self):
        e, w = c.check([n(A, "2026-01-01")])
        self.assertEqual((len(e), len(w)), (0, 1))

    def test_dangling(self):
        self.assertIn("dangling",
                      c.check([n(A, "2026-01-01", "cc-9999")])[0][0])

    def test_duplicate(self):
        self.assertTrue(any("duplicate" in x for x in c.check([n(A), n(A)])[0]))

    def test_cycle(self):
        e, _ = c.check([n(A, "2026-01-01", B), n(B, "2026-01-01", A)])
        self.assertTrue(any("cycle" in x for x in e))

    def test_self_unstamped_deadend(self):
        e, _ = c.check([n(A, "2026-01-01", A), n(B, "", D), n(D),
                        n(E, "2026-01-01", F), n(F, "2026-01-02")])
        self.assertTrue(all(any(k in x for x in e)
                            for k in ("self", "unstamped", "dead end")))

    def test_malformed(self):
        self.assertTrue(c.check([n("bad id!")])[0])
        self.assertTrue(c.check([n("cc-12")])[0])
        self.assertEqual(c.check([n("cc-10000")]), ([], []))

    def test_scope_mismatch(self):
        e, _ = c.check([n(A, "2026-01-01", B), n(B, scope="shareable")])
        self.assertTrue(any("scope mismatch" in x for x in e))

    def test_no_ids_is_clean(self):
        self.assertEqual(c.check([n(""), n("")]), ([], []))


if __name__ == "__main__":
    unittest.main(verbosity=2)
