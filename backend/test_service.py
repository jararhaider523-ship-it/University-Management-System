import os, tempfile, unittest
import database as db
from service import UMS

class T(unittest.TestCase):
    def setUp(self): self.p = tempfile.mktemp(suffix=".db"); self.u = UMS(self.p)
    def tearDown(self): self.u.conn.close(); os.path.exists(self.p) and os.remove(self.p)
    def test_autoinit_seed(self): self.assertEqual(len(self.u.list("students")), 6); self.assertEqual(self.u.ix.array.size, 6)
    def test_create_validate(self):
        s = self.u.create("students", dict(roll_no="BS-X-9", name="Test", email="t@x.com", cgpa="3.5", semester="2"))
        self.assertEqual(s["cgpa"], 3.5)
        for bad in (dict(roll_no="BS-X-9", name="Dup"), dict(name="NoRoll"), dict(roll_no="R1", name="E", email="bad"), dict(roll_no="R2", name="C", cgpa=9), dict(roll_no="R3", name="N", semester="abc")):
            with self.assertRaises(ValueError): self.u.create("students", bad)
    def test_search_methods_agree(self):
        self.u.create("students", dict(roll_no="BS-Z-77", name="Zed"))
        for m in ("linear", "binary", "hash", "bst"):
            r = self.u.search(m, "BS-Z-77"); self.assertTrue(r["found"], m); self.assertEqual(r["student"]["name"], "Zed")
            self.assertFalse(self.u.search(m, "NOPE")["found"], m)
        with self.assertRaises(ValueError): self.u.search("magic", "x")
    def test_update_syncs_index(self):
        s = self.u.list("students")[0]; self.u.update("students", s["id"], dict(roll_no="BS-NEW-1", name="Renamed"))
        self.assertTrue(self.u.search("hash", "BS-NEW-1")["found"]); self.assertFalse(self.u.search("bst", s["roll_no"])["found"])
        self.assertEqual(self.u.search("linear", "BS-NEW-1")["history"], ["Record updated"])
        self.u.undo(); self.assertTrue(self.u.search("hash", s["roll_no"])["found"]); self.assertEqual(self.u.list("students")[0]["name"], s["name"])
    def test_delete_and_undo_stack(self):
        n = len(self.u.list("students")); s = self.u.list("students")[2]; self.u.delete("students", s["id"])
        self.assertEqual(len(self.u.list("students")), n - 1); self.assertFalse(self.u.search("hash", s["roll_no"])["found"])
        self.assertTrue(self.u.undo_stack()[0].startswith("delete")); self.u.undo()
        self.assertEqual(len(self.u.list("students")), n); self.assertTrue(self.u.search("bst", s["roll_no"])["found"])
    def test_undo_add_and_empty(self):
        self.u.create("students", dict(roll_no="BS-U-1", name="U")); self.u.undo(); self.assertFalse(self.u.search("hash", "BS-U-1")["found"])
        with self.assertRaises(ValueError):
            while True: self.u.undo()
    def test_admission_queue_fifo(self):
        self.assertEqual([a["applicant_name"] for a in self.u.queue()], ["Rabia Anwar", "Saad Mehmood", "Laiba Sheikh"])
        r = self.u.process_admission(); self.assertEqual(r["admission"]["applicant_name"], "Rabia Anwar"); self.assertEqual(r["student"]["semester"], 1)
        self.assertEqual(len(self.u.queue()), 2); self.assertEqual(len(self.u.list("students")), 7)
        self.u.create("admissions", dict(applicant_name="New App")); self.assertEqual(self.u.queue()[-1]["applicant_name"], "New App")
        [self.u.process_admission() for _ in range(3)]
        with self.assertRaises(ValueError): self.u.process_admission()
    def test_sorting_all_algos(self):
        ref = sorted(s["cgpa"] for s in self.u.list("students"))
        for a in ("bubble", "selection", "insertion", "merge"):
            r = self.u.sort_students(a, "cgpa"); self.assertEqual([s["cgpa"] for s in r["students"]], ref); self.assertGreater(r["comparisons"], 0)
        self.assertEqual(self.u.sort_students("merge", "name", True)["students"][0]["name"], "Usman Ali")
        with self.assertRaises(ValueError): self.u.sort_students("quick")
    def test_fk_cascade_crud_other_modules(self):
        with self.assertRaises(ValueError): self.u.create("fees", dict(student_id=999, amount=1, status="Paid"))
        with self.assertRaises(ValueError): self.u.create("fees", dict(student_id=1, amount=1, status="Maybe"))
        c = self.u.create("teachers", dict(name="T1")); self.u.update("teachers", c["id"], dict(designation="Prof"))
        self.assertEqual(self.u.list("teachers", "T1")[0]["designation"], "Prof"); self.u.delete("teachers", c["id"])
        with self.assertRaises(LookupError): self.u.delete("teachers", c["id"])
        with self.assertRaises(LookupError): self.u.list("users")
        s = self.u.list("students")[0]; self.u.delete("students", s["id"])
        self.assertTrue(all(a["student_id"] != s["id"] for a in self.u.list("attendance")))
    def test_dashboard_real(self):
        d = self.u.dashboard(); self.assertEqual(d["students"], 6); self.assertEqual(d["pending_fees"], 3 * 45000.0)
        self.assertEqual(sum(d["attendance"].values()), 12); self.assertEqual(len(d["performance"]), 2)
        self.u.create("students", dict(roll_no="BS-D-1", name="D")); self.assertEqual(self.u.dashboard()["students"], 7)
    def test_profile_and_demo_and_restart(self):
        self.assertEqual(self.u.profile()["avatar"], "female-1")
        p = self.u.set_profile(dict(full_name="Me", bio="hi", skills="Python")); self.assertEqual(p["full_name"], "Me")
        with self.assertRaises(ValueError): self.u.set_profile(dict(email="bad"))
        self.assertGreaterEqual(len(self.u.demo()), 11)
        self.u.create("students", dict(roll_no="BS-P-1", name="Persist")); u2 = UMS(self.p)  # restart: SQLite se index dobara
        self.assertTrue(u2.search("hash", "BS-P-1")["found"]); self.assertEqual(u2.profile()["full_name"], "Me")

if __name__ == "__main__": unittest.main(verbosity=1)
