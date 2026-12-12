#!/usr/bin/env python3
"""Invented-data tests for narrow-query-route.py. No personal notes.

Covers the thin rule, candidate labelling, caps, clause threshold,
scope filtering including fail closed baseline scope, successor via
labelling with no old text, and current window behaviour.
"""
import importlib.util
import json
import pathlib
import tempfile
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent.parent / "tools"
spec = importlib.util.spec_from_file_location(
    "nqr", TOOLS / "narrow-query-route.py")
nqr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nqr)
INDEX = TOOLS / "memory-index-v3.py"
TODAY = "2026-12-11"


def note(text, scope="private", date="2026-01-01", extra=""):
    return (f"> tags: date: {date} | subject: invented | scope: {scope} "
            f"| sensitivity: low | trust: stated{extra}\n{text}\n\n")


class T(unittest.TestCase):
    def build(self, notes):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        root = pathlib.Path(d.name)
        (root / "notes.md").write_text("# Invented\n\n" + "".join(notes))
        tool = nqr.Tool(INDEX)
        db = root / "index.db"
        tool.mod.build_index(root, db)
        return tool, db, len(notes)

    def run_narrow(self, notes, question, baseline=(), scope=None):
        tool, db, n = self.build(notes)
        return nqr.narrow(tool, db, question, list(baseline), n,
                          today=TODAY, scope=scope)

    def test_fires_on_empty_and_labels_candidate(self):
        out = self.run_narrow([note("harbour lantern festival")],
                              "harbour lantern plans")
        self.assertTrue(out["fired"])
        self.assertEqual([r["match_type"] for r in out["notes"]],
                         ["candidate"])

    def test_fires_on_one_baseline_first_no_duplicate(self):
        tool, db, n = self.build([note("harbour lantern festival"),
                                  note("harbour lantern market")])
        base = tool.query(db, ["festival"], today=TODAY)
        self.assertEqual(len(base), 1)
        out = nqr.narrow(tool, db, "harbour lantern", base, n, today=TODAY)
        self.assertTrue(out["fired"])
        self.assertEqual(out["notes"][0], base[0])
        self.assertEqual(len(out["notes"]), 2)
        self.assertEqual(out["notes"][1]["match_type"], "candidate")

    def test_two_baseline_notes_unchanged(self):
        base = [{"file": "a.md", "note_id": "a-0", "scope": "private"},
                {"file": "a.md", "note_id": "a-1", "scope": "private"}]
        out = self.run_narrow([note("harbour lantern festival")],
                              "harbour lantern", base)
        self.assertFalse(out["fired"])
        self.assertEqual(out["notes"], base)

    def test_scope_shareable_excludes_private(self):
        out = self.run_narrow(
            [note("harbour lantern secretword", "private"),
             note("harbour lantern publicword", "shareable")],
            "harbour lantern", scope="shareable")
        self.assertEqual([r["scope"] for r in out["notes"]], ["shareable"])
        self.assertNotIn("secretword", json.dumps(out))

    def test_scope_private_excludes_shareable(self):
        out = self.run_narrow(
            [note("harbour lantern secretword", "private"),
             note("harbour lantern publicword", "shareable")],
            "harbour lantern", scope="private")
        self.assertEqual([r["scope"] for r in out["notes"]], ["private"])

    def test_baseline_outside_scope_refused(self):
        base = [{"file": "a.md", "note_id": "a-0", "scope": "private"}]
        with self.assertRaises(ValueError):
            self.run_narrow([note("harbour lantern")], "harbour lantern",
                            base, scope="shareable")

    def test_at_most_six_added_cap_twelve(self):
        notes = [note(f"harbour lantern item{i}") for i in range(9)]
        out = self.run_narrow(notes, "harbour lantern")
        self.assertEqual(out["diagnostics"]["added"], 6)
        self.assertLessEqual(len(out["notes"]), 12)

    def test_two_concepts_must_share_a_clause(self):
        out = self.run_narrow([note("harbour lantern festival")],
                              "harbour, lantern")
        self.assertEqual(out["notes"], [])

    def test_single_concept_not_enough(self):
        out = self.run_narrow([note("harbour festival")],
                              "harbour lantern")
        self.assertEqual(out["notes"], [])

    def test_via_superseded_date_only_no_old_text(self):
        notes = [
            note("zephyr quill oldsecret", extra=(
                " | id: cc-1101 | superseded_at: 2026-02-01 "
                "| superseded_by: cc-1102")),
            note("current replacement wording", date="2026-02-01",
                 extra=" | id: cc-1102"),
        ]
        out = self.run_narrow(notes, "zephyr quill")
        self.assertEqual(len(out["notes"]), 1)
        row = out["notes"][0]
        self.assertEqual(row["match_type"], "candidate")
        self.assertIs(row["via_superseded"], True)
        self.assertIn("via_superseded_date", row)
        self.assertNotIn("oldsecret", json.dumps(out))
        self.assertNotIn("zephyr", row["text"])

    def test_future_and_unpointed_superseded_excluded(self):
        notes = [note("harbour lantern futureword", date="2027-01-01"),
                 note("harbour lantern oldword",
                      extra=" | superseded_at: 2026-02-01")]
        out = self.run_narrow(notes, "harbour lantern")
        self.assertEqual(out["notes"], [])

    def test_common_term_discarded(self):
        notes = [note(f"commonword harbour item{i}") for i in range(5)]
        notes += [note(f"commonword filler{i}") for i in range(6)]
        notes.append(note("harbour lantern target"))
        out = self.run_narrow(notes, "commonword harbour lantern")
        texts = [r["text"] for r in out["notes"]]
        self.assertEqual(texts, ["harbour lantern target"])

    def test_baseline_parsing(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "b.json"
            p.write_text("")
            self.assertEqual(nqr.read_baseline(p), [])
            p.write_text('{"note_id": "a"}\n{"note_id": "b"}\n')
            self.assertEqual(len(nqr.read_baseline(p)), 2)
            p.write_text('[{"note_id": "a"}]')
            self.assertEqual(len(nqr.read_baseline(p)), 1)

    def test_no_expansion_or_synonyms(self):
        out = self.run_narrow([note("vehicle driving commute")],
                              "car journey")
        self.assertEqual(out["notes"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
