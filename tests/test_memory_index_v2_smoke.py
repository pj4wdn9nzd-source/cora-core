"""Smoke tests for memory-index.py, the v2 fallback. Synthetic only.

v2 stays untouched as the fallback, so this is a smoke suite, not a
second full suite: it proves the fallback still builds, queries with
metadata, filters by as-of, and rebuilds with zero loss. Known v2
limits, recorded not fixed: no integrity check on read, and silent
encoding handling (UTF-16 Markdown builds as 0 notes, invalid bytes
become a replacement character). v3 carries both fixes.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).parent.parent / "tools" / "memory-index.py"


def run(*args):
    return subprocess.run([sys.executable, str(TOOL), *map(str, args)],
                          capture_output=True, text=True)


class T(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.notes = self.dir / "notes"
        self.notes.mkdir()
        self.db = self.dir / "index.db"
        (self.notes / "a.md").write_text(
            "[2026-01-05 | subject: kettle | scope: private | "
            "sensitivity: low | trust: high] the blue kettle whistles\n"
            "[2027-01-05 | subject: kettle | scope: private | "
            "sensitivity: low | trust: high] the future kettle sings\n"
            "- a plain bullet about toast\n")
        r = run("build", self.notes, self.db)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("built: 3 notes from 1 files", r.stdout)

    def test_query_carries_metadata(self):
        r = run("query", self.db, "blue", "kettle")
        self.assertEqual(r.returncode, 0, r.stderr)
        row = json.loads(r.stdout.splitlines()[0])
        self.assertEqual((row["date"], row["subject"], row["scope"],
                          row["trust"], row["status"]),
                         ("2026-01-05", "kettle", "private", "high",
                          "current"))

    def test_as_of_excludes_future_note_in_sql(self):
        r = run("query", self.db, "--as-of", "2026-06-01", "kettle")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("future", r.stdout)
        self.assertIn("blue", r.stdout)

    def test_earliest(self):
        r = run("earliest", self.db, "kettle")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("2026-01-05", r.stdout)

    def test_stats(self):
        r = run("stats", self.db)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("notes: 3", r.stdout)

    def test_rebuild_zero_loss(self):
        r = run("rebuild", self.notes, self.db)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("zero loss", r.stdout)

    def test_no_result_exit_1_and_usage_exit_2(self):
        self.assertEqual(run("query", self.db, "zebra").returncode, 1)
        self.assertEqual(run("query").returncode, 2)


if __name__ == "__main__":
    unittest.main()
