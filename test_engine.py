"""Offline tests for the chat engine (no MongoDB needed).  Run:  python -m unittest discover tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import engine
import seed_data


class FakeRepo:
    def college(self): return seed_data.COLLEGE
    def courses(self): return seed_data.COURSES
    def schemes(self): return seed_data.SCHEMES
    def locations(self): return seed_data.LOCATIONS
    def student(self, roll): return next((s for s in seed_data.STUDENTS if s["roll_no"] == roll.upper()), None)
    def result(self, roll, sem): return next((r for r in seed_data.RESULTS if r["roll_no"] == roll.upper() and r["semester"] == int(sem)), None)
    def results_for(self, roll): return [r for r in seed_data.RESULTS if r["roll_no"] == roll.upper()]


def ask(msg, lang="en", state=None, **kw):
    return engine.respond(msg, lang, state or {}, FakeRepo(), **kw)


class EngineTests(unittest.TestCase):
    def test_fees_ug_cs(self):
        r, _ = ask("what is computer science fees in ug")
        self.assertIn("B.Sc. Computer Science", r["text"]); self.assertIn("Rs.32,000", r["text"])
        self.assertNotIn("M.Sc.", r["text"])

    def test_fees_tanglish(self):
        r, _ = ask("CS fees evlo?")
        self.assertIn("Computer Science", r["text"])

    def test_fees_ai_bba(self):
        self.assertIn("Artificial Intelligence", ask("ai fees")[0]["text"])
        self.assertIn("B.B.A.", ask("bba fees")[0]["text"])

    def test_fees_multiple(self):
        t = ask("cs fees and ai fees ug")[0]["text"]
        self.assertIn("Computer Science", t); self.assertIn("Artificial Intelligence", t)

    def test_fees_ai_pg_not_offered(self):
        self.assertIn("not offered", ask("ai fees pg")[0]["text"])

    def test_fees_lists(self):
        self.assertIn("B.C.A.", ask("ug fees")[0]["text"])
        self.assertIn("M.Com.", ask("pg fees")[0]["text"])

    def test_fees_unverified_note(self):
        self.assertIn("approximate", ask("bba fees")[0]["text"])

    def test_timing_tanglish(self):
        self.assertIn("Shift I", ask("college timing enna?")[0]["text"])

    def test_blocks_strength_schemes(self):
        self.assertIn("12 blocks", ask("how many blocks")[0]["text"])
        t = ask("how many students, boys and girls")[0]["text"]
        self.assertIn("5,600", t); self.assertIn("3,100", t); self.assertIn("2,500", t)
        self.assertIn("Pudhumai Penn", ask("government schemes")[0]["text"])

    def test_map_pins(self):
        r, _ = ask("canteen enga irukku")
        self.assertEqual(r["action"], {"type": "open_map", "focus": "canteen"})
        self.assertEqual(ask("where is library")[0]["action"]["focus"], "library")
        self.assertEqual(ask("campus map")[0]["action"]["type"], "open_map")

    def test_tamil(self):
        r, _ = ask("CS கட்டணம்")
        self.assertEqual(r["lang"], "ta"); self.assertIn("கட்டண", r["text"])

    def test_result_flow(self):
        r, st = ask("result")
        self.assertEqual(st["stage"], "roll")
        r, st = ask("24CS001", state=st)
        self.assertIn("Arun Kumar", r["text"]); self.assertEqual(st["stage"], "semester")
        r, st = ask("2", state=st)
        self.assertIn("Semester 2", r["text"]); self.assertIn("Data Structures: 84/100", r["text"])
        self.assertIn("Apr/May 2025", r["text"]); self.assertIn("DEMO", r["text"])
        r, st = ask("5", state=st)
        self.assertIn("not available", r["text"])          # never invents marks

    def test_result_unknown_roll(self):
        r, st = ask("99XX999")
        self.assertIn("No student found", r["text"]); self.assertEqual(st["stage"], "roll")

    def test_result_roll_in_sentence(self):
        r, st = ask("marks for 24BA001 please")
        self.assertIn("Karthik Raj", r["text"])

    def test_results_disabled(self):
        r, _ = ask("result", results_enabled=False)
        self.assertIn("switched off", r["text"])

    def test_login_gate(self):
        r, _ = ask("student details")
        self.assertEqual(r["action"], {"type": "open_login"})
        r, _ = ask("my details", logged_in_roll="24CS001")
        self.assertIn("arun.demo@example.com", r["text"])

    def test_cancel_and_fallback(self):
        _, st = ask("result")
        r, st = ask("cancel", state=st)
        self.assertEqual(st, {})
        self.assertIn("did not understand", ask("zzzz qqqq")[0]["text"])


if __name__ == "__main__":
    unittest.main()
