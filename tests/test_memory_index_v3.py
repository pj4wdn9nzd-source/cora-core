"""Integrity and encoding tests for memory-index-v3.py.

11 Dec 2026. Synthetic notes only, no private
memory. The faults are pinned SQLite ones, reproduced with
invented data: a corrupt derived index trusted by the tool, UTF-16
Markdown building as 0 notes in silence, and an invalid byte stored
as a replacement character.
"""
import codecs
import importlib.util
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).parent.parent / "tools" / "memory-index-v3.py"
_spec = importlib.util.spec_from_file_location("v3", TOOL)
v3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v3)

NOTE = ("[2026-01-05 | subject: kettle | scope: private | "
        "sensitivity: low | trust: high] the blue kettle whistles\n")


def run(*args):
    return subprocess.run([sys.executable, str(TOOL), *map(str, args)],
                          capture_output=True, text=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.notes = self.dir / "notes"
        self.notes.mkdir()
        self.db = self.dir / "index.db"

    def build_many(self, count=300):
        (self.notes / "a.md").write_text("".join(
            NOTE.replace("whistles", f"whistles {i} " + "x" * 80)
            for i in range(count)))
        r = run("build", self.notes, self.db)
        self.assertEqual(r.returncode, 0, r.stderr)
        return self.db.read_bytes()

    def assert_refused(self, path):
        for cmd in (("query", path, "kettle"), ("stats", path),
                    ("earliest", path, "kettle")):
            r = run(*cmd)
            self.assertEqual(r.returncode, 1, (cmd, r.stdout, r.stderr))
            self.assertEqual(r.stdout, "", cmd)
            self.assertIn("ERROR: index failed quick_check", r.stderr)
            self.assertIn(str(path), r.stderr)
            self.assertIn("not trusted", r.stderr)
            self.assertNotIn("Traceback", r.stderr)


class Integrity(Base):
    def test_healthy_query_has_no_extra_output(self):
        (self.notes / "a.md").write_text(NOTE)
        self.assertEqual(run("build", self.notes, self.db).returncode, 0)
        r = run("query", self.db, "--today", "2026-06-01", "kettle")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stderr, "1 result(s)\n")
        self.assertEqual(json.loads(r.stdout)["subject"], "kettle")

    def test_zeroed_page_refused_by_every_read_command(self):
        data = bytearray(self.build_many())
        data[4096:8192] = b"\0" * 4096
        bad = self.dir / "zeroed.db"
        bad.write_bytes(bytes(data))
        self.assert_refused(bad)

    def test_truncated_refused(self):
        data = self.build_many()
        bad = self.dir / "truncated.db"
        bad.write_bytes(data[:len(data) // 2])
        self.assert_refused(bad)

    def test_not_a_database_refused(self):
        bad = self.dir / "text.db"
        bad.write_bytes(b"not a database " * 100)
        self.assert_refused(bad)

    def test_empty_file_refused_despite_passing_quick_check(self):
        bad = self.dir / "empty.db"
        bad.write_bytes(b"")
        self.assert_refused(bad)

    def test_fault_list_is_untrusted_not_only_exceptions(self):
        class Conn:
            def execute(self, sql):
                rows = ([("*** in database main ***",), ("row 1 missing",)]
                        if sql.startswith("PRAGMA") else [("notes",)])
                return type("C", (), {"fetchall": lambda s: rows,
                                      "__iter__": lambda s: iter(rows)})()
        with self.assertRaises(v3.LoudFailure) as caught:
            v3.verify_index(Conn(), Path("x.db"), "quick_check", ("notes",))
        self.assertIn("row 1 missing", str(caught.exception))

    def test_rebuild_recovers_a_corrupt_index(self):
        data = bytearray(self.build_many())
        data[4096:8192] = b"\0" * 4096
        self.db.write_bytes(bytes(data))
        r = run("rebuild", self.notes, self.db)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("rebuild clean: 300 notes", r.stdout)
        self.assertEqual(run("query", self.db, "kettle").returncode, 0)

    def test_read_command_deletes_nothing(self):
        bad = self.dir / "text.db"
        bad.write_bytes(b"not a database " * 100)
        before = bad.read_bytes()
        run("query", bad, "kettle")
        self.assertEqual(bad.read_bytes(), before)


class Encoding(Base):
    def build_one(self, data, name="a.md"):
        (self.notes / name).write_bytes(data)
        return run("build", self.notes, self.db)

    def stored_text(self):
        conn = sqlite3.connect(self.db)
        rows = conn.execute("SELECT text FROM notes").fetchall()
        conn.close()
        return [r[0] for r in rows]

    def test_utf16le_bom_decoded(self):
        r = self.build_one(codecs.BOM_UTF16_LE + NOTE.encode("utf-16-le"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("built: 1 notes", r.stdout)
        self.assertEqual(self.stored_text(), ["the blue kettle whistles"])

    def test_utf16be_bom_decoded_the_silent_case(self):
        r = self.build_one(codecs.BOM_UTF16_BE + NOTE.encode("utf-16-be"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("built: 1 notes", r.stdout)
        self.assertEqual(self.stored_text(), ["the blue kettle whistles"])

    def test_utf8_bom_leaves_no_bom_character(self):
        r = self.build_one(codecs.BOM_UTF8 + NOTE.encode())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.stored_text(), ["the blue kettle whistles"])

    def test_invalid_utf8_loud_and_named(self):
        r = self.build_one(b"- kettle \xff broken\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("ERROR: encoding error", r.stderr)
        self.assertIn("a.md", r.stderr)
        self.assertNotIn("built:", r.stdout)

    def test_utf16_without_bom_loud_not_guessed(self):
        r = self.build_one(NOTE.encode("utf-16-le"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("NUL byte", r.stderr)
        self.assertIn("a.md", r.stderr)

    def test_utf32_loud_not_read_as_utf16(self):
        r = self.build_one(codecs.BOM_UTF32_LE + NOTE.encode("utf-32-le"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("UTF-32 is not supported", r.stderr)

    def test_truncated_utf16_loud(self):
        r = self.build_one(codecs.BOM_UTF16_LE + NOTE.encode("utf-16-le")[:-1])
        self.assertEqual(r.returncode, 1)
        self.assertIn("encoding error", r.stderr)

    def test_no_replacement_character_is_ever_stored(self):
        (self.notes / "good.md").write_text(NOTE)
        (self.notes / "bad.md").write_bytes(b"- kettle \xff broken\n")
        r = run("build", self.notes, self.db)
        self.assertEqual(r.returncode, 1)
        self.assertFalse(self.db.exists())

    def test_previous_index_preserved_on_failed_build_and_rebuild(self):
        (self.notes / "a.md").write_text(NOTE)
        self.assertEqual(run("build", self.notes, self.db).returncode, 0)
        before = self.db.read_bytes()
        (self.notes / "bad.md").write_bytes(b"- kettle \xff broken\n")
        for cmd in ("build", "rebuild"):
            r = run(cmd, self.notes, self.db)
            self.assertEqual(r.returncode, 1, cmd)
            self.assertIn("bad.md", r.stderr)
            self.assertEqual(self.db.read_bytes(), before, cmd)

    def test_accented_utf8_unchanged(self):
        (self.notes / "a.md").write_text("- cafe kettle, creme brulee\n"
                                         .replace("cafe", "caf\u00e9"))
        self.assertEqual(run("build", self.notes, self.db).returncode, 0)
        self.assertIn("caf\u00e9", self.stored_text()[0])


if __name__ == "__main__":
    unittest.main()
