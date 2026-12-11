#!/usr/bin/env python3
"""Automated unittest suite for Cora's Core tools. Invented data only.
Standard library only. Run: python3 -m unittest discover -s tests -v
"""
import json, shutil, sqlite3, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
FIXTURE = ROOT / "fixtures" / "notes"
TODAY = "2026-06-15"

def run(tool, *args):
    return subprocess.run([sys.executable, str(TOOLS / tool), *map(str, args)],
                          capture_output=True, text=True)

class IndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.db = Path(cls.tmp) / "index.db"
        r = run("memory-index-v3.py", "build", FIXTURE, cls.db)
        assert r.returncode == 0, r.stdout + r.stderr
        cls.build_out = r.stdout
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.tmp, ignore_errors=True)
    def query(self, term, *extra):
        r = run("memory-index-v3.py", "query", self.db, *extra, term)
        rows = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
        return r, rows
    def current(self, term): return self.query(term, "--today", TODAY)

    def test_torn_note_not_indexed(self):
        self.assertIn("9 notes", self.build_out)
        r, rows = self.current("zqxtorn"); self.assertEqual(rows, [])
    def test_current_note(self):
        r, rows = self.current("zqxcurrent"); self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["scope"], "private")
    def test_starts_today_included(self):
        self.assertEqual(len(self.current("zqxstartstoday")[1]), 1)
    def test_starts_tomorrow_excluded(self):
        self.assertEqual(self.current("zqxstartstomorrow")[1], [])
    def test_future_2099_excluded_regression(self):
        self.assertEqual(self.current("zqxfuture")[1], [])
        self.assertEqual(self.query("zqxfuture")[1], [])  # real today too
    def test_superseded_today_excluded(self):
        self.assertEqual(self.current("zqxsupersededtoday")[1], [])
    def test_superseded_tomorrow_included(self):
        self.assertEqual(len(self.current("zqxsupersededtomorrow")[1]), 1)
    def test_dateless_kept_normal_excluded_asof(self):
        self.assertEqual(len(self.current("zqxdateless")[1]), 1)
        self.assertEqual(self.query("zqxdateless", "--as-of", TODAY)[1], [])
    def test_malformed_date_kept_normal_excluded_asof(self):
        self.assertEqual(len(self.current("zqxmalformed")[1]), 1)
        self.assertEqual(self.query("zqxmalformed", "--as-of", TODAY)[1], [])
    def test_asof_sees_historical_window_marked_superseded(self):
        r, rows = self.query("zqxsupersededtoday", "--as-of", "2026-06-10")
        self.assertEqual(len(rows), 1); self.assertEqual(rows[0]["status"], "superseded")
    def test_asof_excludes_not_yet_started(self):
        self.assertEqual(self.query("zqxstartstoday", "--as-of", "2026-06-10")[1], [])
    def test_scope_metadata_carried_not_enforced_by_index(self):
        # Known boundary: the index carries scope metadata. Scope handling
        # depends on the gates and on procedure, not on the index.
        self.assertEqual(self.current("zqxshareable")[1][0]["scope"], "shareable")
        self.assertEqual(self.current("zqxdateless")[1][0]["scope"], "")
    def test_bad_today_rejected(self):
        r, _ = self.query("zqxcurrent", "--today", "tomorrow"); self.assertEqual(r.returncode, 2)
    def test_rebuild_zero_loss(self):
        r = run("memory-index-v3.py", "rebuild", FIXTURE, Path(self.tmp) / "r.db")
        self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("zero loss", r.stdout)

class CoreGateTests(unittest.TestCase):
    def setUp(self): self.tmp = Path(tempfile.mkdtemp())
    def tearDown(self): shutil.rmtree(self.tmp, ignore_errors=True)
    def test_at_ceiling_passes(self):
        f = self.tmp / "a.md"; f.write_bytes(b"x" * 13000)
        self.assertEqual(run("core-gate.py", "check", f).returncode, 0)
    def test_over_ceiling_rejected(self):
        f = self.tmp / "a.md"; f.write_bytes(b"x" * 13001)
        self.assertEqual(run("core-gate.py", "check", f).returncode, 1)
    def test_rejected_apply_leaves_target_unchanged(self):
        t = self.tmp / "t.md"; t.write_text("original invented core")
        p = self.tmp / "p.md"; p.write_bytes(b"x" * 13001)
        self.assertEqual(run("core-gate.py", "apply", p, t).returncode, 1)
        self.assertEqual(t.read_text(), "original invented core")

def write_notes(tmp, lines):
    d = Path(tmp) / "notes"; d.mkdir(exist_ok=True)
    (d / "n.md").write_text("\n".join(lines) + "\n"); return d

CLEAN = "[2026-06-01 | subject: harbour | scope: shareable | sens: low | trust: trusted] invented public market day"
MISCLASSIFIED = "[2026-06-01 | subject: harbour | scope: shareable | sens: low | trust: trusted] invented private access code 1234"
NO_SIGNAL = "[2026-06-01 | subject: harbour | scope: shareable | sens: low | trust: trusted] invented code 1234 for the side gate"

class GateTests(unittest.TestCase):
    def setUp(self): self.tmp = tempfile.mkdtemp()
    def tearDown(self): shutil.rmtree(self.tmp, ignore_errors=True)
    def test_checker_clean(self):
        d = write_notes(self.tmp, [CLEAN])
        self.assertEqual(run("classification-checker.py", d, "--strict").returncode, 0)
    def test_checker_flags_explicit_private_tagged_shareable(self):
        d = write_notes(self.tmp, [MISCLASSIFIED])
        r = run("classification-checker.py", d, "--strict")
        self.assertEqual(r.returncode, 1); self.assertIn("private_content_tagged_shareable", r.stdout)
    def test_checker_blind_spot_no_textual_signal(self):
        # Known limit, shown not hidden: no listed phrase, so not caught.
        d = write_notes(self.tmp, [NO_SIGNAL])
        self.assertEqual(run("classification-checker.py", d, "--strict").returncode, 0)
    def test_doctor_clean(self):
        d = write_notes(self.tmp, [CLEAN])
        self.assertEqual(run("quarantine-doctor.py", d, "--strict").returncode, 0)
    def test_doctor_excludes_unclassified_and_untrusted(self):
        d = write_notes(self.tmp, ["- invented plain bullet",
            "[2026-06-01 | subject: x | scope: private | trust: untrusted] invented untrusted note"])
        r = run("quarantine-doctor.py", d, "--strict")
        self.assertEqual(r.returncode, 1); self.assertIn("unclassified", r.stdout); self.assertIn("untrusted", r.stdout)
    def test_doctor_blind_spot_trusts_own_tag(self):
        # Known limit: doctor trusts the tag, checker is the content gate.
        d = write_notes(self.tmp, [MISCLASSIFIED])
        self.assertEqual(run("quarantine-doctor.py", d, "--strict").returncode, 0)
    def test_combined_clean_and_failure(self):
        d = write_notes(self.tmp, [CLEAN]); out = Path(self.tmp) / "g.json"
        run("run_gates.py", d, "--out", out)
        self.assertEqual(json.loads(out.read_text())["combined"]["excluded_notes_distinct"], 0)
        d = write_notes(self.tmp, [MISCLASSIFIED, "- invented plain bullet"])
        run("run_gates.py", d, "--out", out)
        self.assertGreaterEqual(json.loads(out.read_text())["combined"]["excluded_notes_distinct"], 2)

class OtherToolTests(unittest.TestCase):
    def setUp(self): self.tmp = Path(tempfile.mkdtemp())
    def tearDown(self): shutil.rmtree(self.tmp, ignore_errors=True)
    def test_lesson_gate_adoptable_and_weak(self):
        good = {"name": "invented", "episodes": [
            {"week": f"2026-W0{i%3+1}", "situation_kind": "a" if i % 2 else "b", "quote": "invented quote"}
            for i in range(5)], "counter_examples": ["x", "y"],
            "approval_wait_hours": 24, "behaviour_proof_attested": True}
        f = self.tmp / "p.json"; f.write_text(json.dumps(good))
        self.assertEqual(run("lesson-gate.py", f).returncode, 0)
        good["episodes"] = good["episodes"][:2]; f.write_text(json.dumps(good))
        self.assertEqual(run("lesson-gate.py", f).returncode, 1)
    def test_skim_clean_missing_duplicated(self):
        d = write_notes(self.tmp, ["> tags: subject: a | scope: private | trust: trusted", "invented key-alpha here"])
        m = self.tmp / "MANIFEST.md"; m.write_text("key-alpha\n")
        self.assertEqual(run("memory-skim.py", m, d, "--check-note-count").returncode, 0)
        m.write_text("key-missing\n"); self.assertEqual(run("memory-skim.py", m, d).returncode, 1)
        (d / "n.md").write_text("key-alpha key-alpha\n"); m.write_text("key-alpha\n")
        r = run("memory-skim.py", m, d); self.assertEqual(r.returncode, 1); self.assertIn("DUPLICATED", r.stdout)
    def test_hash_check_baseline_clean_changed(self):
        root = self.tmp / "root"
        (root / "workspace/memory-trial").mkdir(parents=True); (root / "memory/topics").mkdir(parents=True)
        (root / "MEMORY.md").write_text("invented core")
        for n in ("TRIAL.md", "TRIALS.md", "MANIFEST.md"):
            (root / "workspace/memory-trial" / n).write_text("invented")
        (root / "memory/topics/t.md").write_text("invented topic")
        args = ("--root", root, "--baseline", self.tmp / "b.json", "--log", self.tmp / "l.log")
        self.assertEqual(run("hash-check.py", *args).returncode, 0)  # baseline
        self.assertEqual(run("hash-check.py", *args).returncode, 0)  # clean
        (root / "MEMORY.md").write_text("changed invented core")
        r = run("hash-check.py", *args); self.assertEqual(r.returncode, 1); self.assertIn("CHANGED", r.stdout)

class SqliteMachineryLocalTests(unittest.TestCase):
    """Local machinery cases only, built in the test. No external
    database files are downloaded or claimed as tested."""
    def setUp(self): self.tmp = Path(tempfile.mkdtemp())
    def tearDown(self): shutil.rmtree(self.tmp, ignore_errors=True)
    def test_corrupted_index_detected_and_rebuilt_from_markdown(self):
        db = self.tmp / "i.db"
        self.assertEqual(run("memory-index-v3.py", "build", FIXTURE, db).returncode, 0)
        data = bytearray(db.read_bytes()); data[100:4000] = b"\xff" * 3900; db.write_bytes(bytes(data))
        detected = False
        try:
            conn = sqlite3.connect(db)
            result = conn.execute("PRAGMA integrity_check").fetchall()
            detected = result != [("ok",)]
            conn.execute("SELECT count(*) FROM notes").fetchone()
        except sqlite3.DatabaseError:
            detected = True
        self.assertTrue(detected, "corruption was not detected")
        r = run("memory-index-v3.py", "rebuild", FIXTURE, db)
        self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("zero loss", r.stdout)
    def test_multiline_and_json_bearing_notes(self):
        d = write_notes(self.tmp, [
            "> tags: date: 2026-06-01 | subject: multi | scope: private | trust: trusted",
            "zqxmultiline first invented line", "second invented line with harbour detail",
            '[2026-06-01 | subject: j | scope: private | trust: trusted] zqxjson {"boat": "invented", "berth": 7}'])
        db = self.tmp / "i.db"; run("memory-index-v3.py", "build", d, db)
        for term in ("zqxmultiline", "zqxjson"):
            r = run("memory-index-v3.py", "query", db, "--today", TODAY, term)
            self.assertEqual(r.returncode, 0, term + r.stdout + r.stderr)
    def test_utf8_indexed_and_utf16be_decodes_locally(self):
        text = "zqxunicode invented cafe\u0301 lighthouse north north"
        d = write_notes(self.tmp, [f"[2026-06-01 | subject: u | scope: private | trust: trusted] {text}"])
        db = self.tmp / "i.db"; run("memory-index-v3.py", "build", d, db)
        self.assertEqual(run("memory-index-v3.py", "query", db, "--today", TODAY, "zqxunicode").returncode, 0)
        # BOM-less UTF-16BE is not guessed by the tool. Byte order marked
        # UTF-16 indexing is covered in test_memory_index_v3.py.
        f = self.tmp / "u.txt"; f.write_bytes(text.encode("utf-16-be"))
        self.assertEqual(f.read_bytes().decode("utf-16-be"), text)

class SameDaySupersessionTests(unittest.TestCase):
    """Fix 1, 10 Dec 2026. Invented data only.

    A note superseded on the day it started is returned by an
    explicit --as-of that exact date, marked superseded, alongside
    its successor. Current queries are unchanged. As-of before or
    after that day does not return it.
    """
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        d = write_notes(cls.tmp, [
            "[2026-06-10 | subject: harbour | scope: private | sens: normal | trust: trusted | superseded_at: 2026-06-10] zqxsameday zqxharbourplan invented morning plan",
            "[2026-06-10 | subject: harbour | scope: private | sens: normal | trust: trusted] zqxsuccessor zqxharbourplan invented evening plan",
            "[2026-06-01 | subject: harbour | scope: private | sens: normal | trust: trusted | valid_from: 2026-06-10 | superseded_at: 2026-06-10] zqxvalidfromsame invented stamped plan",
            "[2026-06-01 | subject: harbour | scope: private | sens: normal | trust: trusted | superseded_at: 2026-06-12] zqxlater invented later superseded plan",
            "[2026-06-01 | subject: harbour | scope: private | sens: normal | trust: trusted | valid_from: 2099-01-01 | superseded_at: 2099-01-01] zqxfuturesame invented future plan",
            "[not-a-date | subject: harbour | scope: private | sens: normal | trust: trusted] zqxbad invented malformed plan",
            "- zqxnodate invented dateless plan"])
        cls.db = Path(cls.tmp) / "index.db"
        r = run("memory-index-v3.py", "build", d, cls.db)
        assert r.returncode == 0, r.stdout + r.stderr
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.tmp, ignore_errors=True)
    def query(self, term, *extra, tool="memory-index-v3.py"):
        if tool == "memory-index-v3.py":
            r = run(tool, "query", self.db, *extra, term)
        else:
            r = subprocess.run([sys.executable, str(tool), "query", str(self.db), *extra, term],
                               capture_output=True, text=True)
        return r, [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    def test_same_day_reachable_asof_that_date_marked_superseded(self):
        r, rows = self.query("zqxsameday", "--as-of", "2026-06-10")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "superseded")
        self.assertEqual(rows[0]["superseded_at"], "2026-06-10")
    def test_same_day_alongside_successor(self):
        r, rows = self.query("zqxharbourplan", "--as-of", "2026-06-10")
        self.assertEqual(len(rows), 2)
        self.assertEqual(sorted(x["status"] for x in rows), ["current", "superseded"])
    def test_same_day_excluded_current_that_day_and_after(self):
        for day in ("2026-06-10", "2026-06-15"):
            self.assertEqual(self.query("zqxsameday", "--today", day)[1], [])
            rows = self.query("zqxharbourplan", "--today", day)[1]
            self.assertEqual([x["status"] for x in rows], ["current"])
    def test_same_day_excluded_asof_before_and_after(self):
        self.assertEqual(self.query("zqxsameday", "--as-of", "2026-06-09")[1], [])
        self.assertEqual(self.query("zqxsameday", "--as-of", "2026-06-11")[1], [])
        rows = self.query("zqxharbourplan", "--as-of", "2026-06-11")[1]
        self.assertEqual([x["status"] for x in rows], ["current"])
    def test_valid_from_same_day(self):
        rows = self.query("zqxvalidfromsame", "--as-of", "2026-06-10")[1]
        self.assertEqual(len(rows), 1); self.assertEqual(rows[0]["status"], "superseded")
        self.assertEqual(self.query("zqxvalidfromsame", "--as-of", "2026-06-11")[1], [])
    def test_superseded_later_unchanged(self):
        self.assertEqual(len(self.query("zqxlater", "--as-of", "2026-06-11")[1]), 1)
        self.assertEqual(self.query("zqxlater", "--as-of", "2026-06-12")[1], [])
        self.assertEqual(self.query("zqxlater", "--today", "2026-06-15")[1], [])
    def test_future_same_day_not_current(self):
        self.assertEqual(self.query("zqxfuturesame", "--today", TODAY)[1], [])
        rows = self.query("zqxfuturesame", "--as-of", "2099-01-01")[1]
        self.assertEqual(len(rows), 1); self.assertEqual(rows[0]["status"], "superseded")
    def test_dateless_and_malformed_unchanged(self):
        for term in ("zqxnodate", "zqxbad"):
            self.assertEqual(len(self.query(term, "--today", TODAY)[1]), 1)
            self.assertEqual(self.query(term, "--as-of", "2026-06-10")[1], [])
    def test_current_never_returns_superseded_or_future(self):
        # Self contained form of the sandbox byte comparison: across
        # these dates and terms, current mode returns only notes whose
        # window covers that day, and never adds fallback fields.
        terms = ["zqxharbourplan", "zqxsameday", "zqxvalidfromsame", "zqxlater",
                 "zqxfuturesame", "zqxbad", "zqxnodate", "invented"]
        for day in ("2026-06-09", "2026-06-10", "2026-06-12", "2026-06-15"):
            for term in terms:
                r, rows = self.query(term, "--today", day)
                self.assertTrue(all(
                    (not x["date_iso"] or x["date_iso"] <= day) and
                    (not x["superseded_at"] or x["superseded_at"] > day)
                    for x in rows), (day, term))
                self.assertTrue(all("match_type" not in x for x in rows), (day, term))


class EmptyQueryFallbackTests(unittest.TestCase):
    """Fix 2, 11 Dec 2026. Invented data only.

    Fallback only on an empty exact AND query, identical date and
    scope filters, labelled, at least two terms and at least half.
    """
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        d = write_notes(cls.tmp, [
            "[2026-06-01 | subject: harbour | scope: private | sens: normal | trust: trusted] zqxalpha zqxbeta zqxgamma invented private plan",
            "[2026-06-01 | subject: market | scope: shareable | sens: low | trust: trusted] zqxalpha zqxdelta invented public market",
            "[2026-06-01 | subject: future | scope: private | sens: normal | trust: trusted | valid_from: 2099-01-01] zqxalpha zqxbeta zqxgamma zqxfutureonly invented future plan",
            "[2026-06-01 | subject: old | scope: private | sens: normal | trust: trusted | superseded_at: 2026-06-05] zqxalpha zqxbeta zqxgamma zqxoldonly invented old plan",
            "[2026-06-10 | subject: sameday | scope: private | sens: normal | trust: trusted | superseded_at: 2026-06-10] zqxmorning zqxplan invented morning state",
            "[2026-06-01 | subject: weak | scope: private | sens: normal | trust: trusted] zqxalpha invented weak coincidence"])
        cls.db = Path(cls.tmp) / "index.db"
        r = run("memory-index-v3.py", "build", d, cls.db)
        assert r.returncode == 0, r.stdout + r.stderr
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.tmp, ignore_errors=True)
    def query(self, *args):
        r = run("memory-index-v3.py", "query", self.db, *args)
        return r, [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    def test_exact_nonempty_unchanged_no_fallback_fields(self):
        r, rows = self.query("--today", TODAY, "zqxalpha", "zqxbeta")
        self.assertEqual(len(rows), 1)
        self.assertNotIn("match_type", rows[0]); self.assertNotIn("fallback", r.stderr)
    def test_fallback_labelled_with_matched_and_missing(self):
        r, rows = self.query("--today", TODAY, "zqxalpha", "zqxbeta", "zqxabsent")
        self.assertEqual(rows[0]["match_type"], "fallback")
        self.assertEqual(rows[0]["matched_terms"], ["zqxalpha", "zqxbeta"])
        self.assertEqual(rows[0]["missing_terms"], ["zqxabsent"])
        self.assertIn("zqxabsent", r.stderr); self.assertIn("not exact", r.stderr)
    def test_fallback_never_surfaces_future_or_superseded_current(self):
        r, rows = self.query("--today", TODAY, "zqxalpha", "zqxbeta", "zqxgamma", "zqxabsent")
        text = " ".join(x["text"] for x in rows)
        self.assertNotIn("zqxfutureonly", text); self.assertNotIn("zqxoldonly", text)
        self.assertTrue(all(x["status"] == "current" for x in rows))
    def test_fallback_asof_keeps_fix1_same_day(self):
        r, rows = self.query("--as-of", "2026-06-10", "zqxmorning", "zqxplan", "zqxabsent")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "superseded")
        self.assertEqual(rows[0]["match_type"], "fallback")
        self.assertEqual(self.query("--as-of", "2026-06-11", "zqxmorning", "zqxplan", "zqxabsent")[1], [])
    def test_threshold_two_and_half(self):
        # Weak one word note excluded; 2 of 5 also below half rounded up.
        r, rows = self.query("--today", TODAY, "zqxalpha", "zqxbeta", "zqxabsent")
        self.assertNotIn("weak", " ".join(x["subject"] for x in rows))
        self.assertEqual(self.query("--today", TODAY, "zqxalpha", "zqxdelta", "zqxx1", "zqxx2", "zqxx3")[1], [])
    def test_single_term_empty_stays_empty(self):
        r, rows = self.query("--today", TODAY, "zqxabsent")
        self.assertEqual((r.returncode, rows), (1, []))
    def test_ranked_by_matched_count_first(self):
        r, rows = self.query("--today", TODAY, "zqxalpha", "zqxbeta", "zqxgamma", "zqxdelta")
        self.assertGreaterEqual(len(rows), 2)
        self.assertEqual(rows[0]["matched_term_count"], 3)
        counts = [x["matched_term_count"] for x in rows]
        self.assertEqual(counts, sorted(counts, reverse=True))
    def test_multi_note_terms_both_retrievable(self):
        r, rows = self.query("--today", TODAY, "zqxbeta", "zqxgamma", "zqxdelta", "market")
        self.assertEqual({x["subject"] for x in rows} & {"harbour", "market"}, {"harbour", "market"})
        self.assertIn("no note matches all", r.stderr)
    def test_scope_filter_exact_and_fallback(self):
        r, rows = self.query("--today", TODAY, "--scope", "shareable", "zqxalpha")
        self.assertEqual([x["scope"] for x in rows], ["shareable"])
        r, rows = self.query("--today", TODAY, "--scope", "shareable", "zqxalpha", "zqxbeta", "zqxdelta")
        self.assertTrue(rows); self.assertTrue(all(x["scope"] == "shareable" for x in rows))
    def test_unknown_scope_rejected(self):
        r, _ = self.query("--today", TODAY, "--scope", "secret", "zqxalpha")
        self.assertEqual(r.returncode, 2); self.assertIn("bad --scope", r.stderr)
    def test_exact_and_empty_shapes_unchanged(self):
        # Self contained form of the sandbox byte comparison against
        # the previous tool: exact rows keep their shape, the same day
        # as-of case stays exact, and an absent single term stays empty.
        r, rows = self.query("--today", TODAY, "zqxalpha", "zqxbeta")
        self.assertEqual((r.returncode, len(rows)), (0, 1))
        self.assertNotIn("match_type", rows[0]); self.assertNotIn("fallback", r.stderr)
        r, rows = self.query("--as-of", "2026-06-10", "zqxmorning")
        self.assertEqual([x["status"] for x in rows], ["superseded"])
        self.assertNotIn("match_type", rows[0])
        r, rows = self.query("--today", TODAY, "zqxabsent")
        self.assertEqual((r.returncode, rows), (1, []))

class SuccessorPointerTests(unittest.TestCase):
    """Fix 3, 11 Dec 2026. Invented data only.

    Current mode only: a query matching a superseded pointed note,
    exact or at fix 2 fallback strength, returns its current
    successor labelled via_successor, never the old text. As-of,
    no pointer notes and old databases are unchanged.
    """
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        T = "scope: private | sens: normal | trust: trusted"
        d = write_notes(cls.tmp, [
            f"[2026-06-01 | subject: harbour | {T} | id: h1 | superseded_at: 2026-06-05 | superseded_by: h2] zqxoldharbour zqxredboat zqxmooring zqxshared zqxbothold invented old plan",
            f"[2026-06-01 | subject: harbour echo | {T} | id: h1b | superseded_at: 2026-06-05 | superseded_by: h2] zqxbothold invented echo plan",
            f"[2026-06-05 | subject: harbour | {T} | id: h2] zqxnewharbour zqxblueferry zqxshared invented new plan",
            f"[2026-06-01 | subject: chain | {T} | id: c1 | superseded_at: 2026-06-03 | superseded_by: c2] zqxchainold invented first",
            f"[2026-06-03 | subject: chain | {T} | id: c2 | superseded_at: 2026-06-06 | superseded_by: c3] zqxchainmid invented second",
            f"[2026-06-06 | subject: chain | {T} | id: c3] zqxchainnew invented third",
            f"[2026-06-01 | subject: cycle | {T} | id: y1 | superseded_at: 2026-06-03 | superseded_by: y2] zqxcycle invented loop",
            f"[2026-06-03 | subject: cycle | {T} | id: y2 | superseded_at: 2026-06-04 | superseded_by: y1] zqxcycleother invented loop",
            f"[2026-06-01 | subject: missing | {T} | id: m1 | superseded_at: 2026-06-03 | superseded_by: nope] zqxmissing invented dangling",
            f"[2026-06-01 | subject: future | {T} | id: f1 | superseded_at: 2026-06-03 | superseded_by: f2] zqxfutureold invented early",
            f"[2026-06-03 | subject: future | {T} | id: f2 | valid_from: 2099-01-01] zqxfuturenew invented later",
            f"[2026-06-01 | subject: scoped | {T} | id: s1 | superseded_at: 2026-06-03 | superseded_by: s2] zqxscopeold invented private old",
            f"[2026-06-03 | subject: scoped | {T} | id: s2] zqxscopenew invented private new",
            "[2026-06-01 | subject: cross | scope: shareable | sens: low | trust: trusted | id: x1 | superseded_at: 2026-06-03 | superseded_by: x2] zqxcrossold invented public old",
            f"[2026-06-03 | subject: cross | {T} | id: x2] zqxcrossnew invented private successor",
            f"[2026-06-10 | subject: sameday | {T} | id: d1 | superseded_at: 2026-06-10 | superseded_by: d2] zqxsamedayold invented morning",
            f"[2026-06-10 | subject: sameday | {T} | id: d2] zqxsamedaynew invented evening",
            f"[2026-06-01 | subject: plain old | {T} | superseded_at: 2026-06-03] zqxnopointer invented unpointed",
            f"[2026-06-01 | subject: dup | {T} | id: p1 | superseded_at: 2026-06-03 | superseded_by: dup] zqxdupold invented ambiguous",
            f"[2026-06-03 | subject: dup a | {T} | id: dup] zqxdupa invented one",
            f"[2026-06-03 | subject: dup b | {T} | id: dup] zqxdupb invented two",
            f"[2026-06-01 | subject: crowd direct | {T}] zqxcrowd invented direct note",
            f"[2026-06-01 | subject: crowd old | {T} | id: k1 | superseded_at: 2026-06-03 | superseded_by: k2] zqxcrowd invented old note",
            f"[2026-06-03 | subject: crowd new | {T} | id: k2] zqxcrowdnew invented successor",
            f"[2026-06-01 | subject: plain | {T}] zqxplain invented ordinary note",
            "> tags: date: 1 June 2026 | subject: topic old | scope: private | sensitivity: normal | trust: trusted | id: t1 | superseded_at: 2026-06-03 | superseded_by: t2",
            "- zqxtopicold invented topic format old",
            "> tags: date: 3 June 2026 | subject: topic new | scope: private | sensitivity: normal | trust: trusted | id: t2",
            "- zqxtopicnew invented topic format new"])
        cls.notes_dir = d
        cls.db = Path(cls.tmp) / "index.db"
        r = run("memory-index-v3.py", "build", d, cls.db)
        assert r.returncode == 0, r.stdout + r.stderr
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.tmp, ignore_errors=True)
    def query(self, *args):
        r = run("memory-index-v3.py", "query", self.db, *args)
        return r, [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    def cur(self, *terms): return self.query("--today", TODAY, *terms)
    def test_basic_pointer_exact_old_text_not_returned(self):
        r, rows = self.cur("zqxredboat")
        self.assertEqual(r.returncode, 0); self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], "h2")
        self.assertEqual(rows[0]["match_type"], "via_successor")
        self.assertEqual(rows[0]["via_match_type"], "exact")
        self.assertEqual(rows[0]["via_superseded"]["id"], "h1")
        self.assertNotIn("zqxoldharbour", r.stdout)
        self.assertNotIn("zqxredboat", rows[0]["text"])
    def test_fallback_match_pointer(self):
        r, rows = self.cur("zqxredboat", "zqxmooring", "zqxabsent")
        self.assertEqual([x["id"] for x in rows], ["h2"])
        self.assertEqual(rows[0]["via_match_type"], "fallback")
        self.assertEqual(rows[0]["matched_terms"], ["zqxredboat", "zqxmooring"])
        self.assertEqual(rows[0]["missing_terms"], ["zqxabsent"])
    def test_pointer_threshold_not_lowered(self):
        # One shared word of three is below the fix 2 threshold.
        self.assertEqual(self.cur("zqxredboat", "zqxx1", "zqxx2")[1], [])
    def test_chain_to_current_end(self):
        self.assertEqual([x["id"] for x in self.cur("zqxchainold")[1]], ["c3"])
        self.assertEqual([x["id"] for x in self.cur("zqxchainmid")[1]], ["c3"])
    def test_cycle_missing_and_duplicate_resolve_to_nothing(self):
        for term in ("zqxcycle", "zqxmissing", "zqxdupold"):
            r, rows = self.cur(term)
            self.assertEqual(rows, [], term)
            self.assertIn("did not resolve", r.stderr, term)
    def test_future_successor_never_leaked(self):
        r, rows = self.cur("zqxfutureold")
        self.assertEqual(rows, []); self.assertNotIn("zqxfuturenew", r.stdout)
    def test_scope_applies_to_old_chain_and_successor(self):
        self.assertEqual([x["id"] for x in self.query("--today", TODAY, "--scope", "private", "zqxscopeold")[1]], ["s2"])
        self.assertEqual(self.query("--today", TODAY, "--scope", "shareable", "zqxscopeold")[1], [])
        # Shareable old note, private successor: nothing leaks.
        r, rows = self.query("--today", TODAY, "--scope", "shareable", "zqxcrossold")
        self.assertEqual(rows, []); self.assertNotIn("zqxcrossnew", r.stdout)
    def test_same_day_pointer(self):
        for day in ("2026-06-10", TODAY):
            rows = self.query("--today", day, "zqxsamedayold")[1]
            self.assertEqual([x["id"] for x in rows], ["d2"], day)
    def test_dedupe_direct_and_several_old_notes(self):
        r, rows = self.cur("zqxshared")
        self.assertEqual(len(rows), 1); self.assertNotIn("match_type", rows[0])
        self.assertEqual(len(self.cur("zqxbothold")[1]), 1)
    def test_limit_direct_first_claim(self):
        rows = self.query("--today", TODAY, "--limit", "1", "zqxcrowd")[1]
        self.assertEqual([x["subject"] for x in rows], ["crowd direct"])
        rows = self.query("--today", TODAY, "--limit", "2", "zqxcrowd")[1]
        self.assertEqual([x["subject"] for x in rows], ["crowd direct", "crowd new"])
    def test_asof_unchanged_no_pointer_search(self):
        r, rows = self.query("--as-of", "2026-06-03", "zqxredboat")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "superseded")
        self.assertIn("zqxoldharbour", rows[0]["text"])
        self.assertNotIn("match_type", rows[0])
        self.assertEqual(self.query("--as-of", "2026-06-06", "zqxredboat")[1], [])
    def test_no_pointer_unchanged(self):
        self.assertEqual(self.cur("zqxnopointer")[1], [])
        r, rows = self.cur("zqxplain")
        self.assertEqual(len(rows), 1)
        self.assertNotIn("id", rows[0]); self.assertNotIn("match_type", rows[0])
    def test_topic_tag_format_pointer(self):
        self.assertEqual([x["id"] for x in self.cur("zqxtopicold")[1]], ["t2"])
    def test_old_database_and_no_fields_shape(self):
        # Self contained form of the sandbox byte comparison against
        # the previous tool: notes without the new fields keep their
        # shape, and a database with no pointer columns still queries.
        r, rows = self.cur("zqxplain")
        self.assertEqual((r.returncode, len(rows)), (0, 1))
        for k in ("id", "superseded_by", "match_type", "via_superseded"):
            self.assertNotIn(k, rows[0])
        self.assertEqual(self.cur("zqxnopointer")[1], [])
        self.assertEqual(self.cur("zqxabsent")[0].returncode, 1)
        db2 = Path(self.tmp) / "old.db"
        shutil.copy(self.db, db2)
        conn = sqlite3.connect(db2)
        conn.execute("ALTER TABLE notes DROP COLUMN stable_id")
        conn.execute("ALTER TABLE notes DROP COLUMN superseded_by")
        conn.commit(); conn.close()
        r = run("memory-index-v3.py", "query", db2, "--today", TODAY, "zqxplain")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len([l for l in r.stdout.splitlines() if l.startswith("{")]), 1)
        # No pointer columns means no pointer search, not an error.
        r = run("memory-index-v3.py", "query", db2, "--today", TODAY, "zqxredboat")
        self.assertEqual([l for l in r.stdout.splitlines() if l.startswith("{")], [])


if __name__ == "__main__":
    unittest.main()
