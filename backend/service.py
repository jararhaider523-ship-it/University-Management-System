"""service.py - Application logic: SQLite (permanent) + DSA Engine (in-memory index) ko sync rakhta hai."""
import time
import database as db
from dsa_engine import *

class UMS:
    def __init__(self, path=None):
        self.conn = db.connect(path); db.init(self.conn); self.load()

    def load(self):
        """DB se Dynamic Array + Hash Table + BST + Queue banao (startup par)."""
        self.ix = StudentIndex()
        for s in db.list_(self.conn, "students"): self.ix.add(s, record=False)
        self.reload_queue()

    def reload_queue(self):
        self.ix.admissions = Queue()
        for a in db.rows(self.conn, "SELECT * FROM admissions WHERE status='pending' ORDER BY id"): self.ix.admissions.enqueue(a)

    def log(self, text):
        self.conn.execute("INSERT INTO activity(text) VALUES (?)", (text,)); self.conn.commit()

    def _t(self, table):
        if table not in db.SCHEMA or table == "activity": raise LookupError(f"unknown module '{table}'")

    @staticmethod
    def _label(r): return r.get("name") or r.get("applicant_name") or r.get("title") or r.get("code") or f"#{r['id']}"

    # ---------- CRUD (students DSA index ke saath sync) ----------
    def list(self, table, q=""): self._t(table); return db.list_(self.conn, table, q)

    def create(self, table, data):
        self._t(table); r = db.create(self.conn, table, data)
        if table == "students": self.ix.add(r)
        if table == "admissions": self.reload_queue()
        self.log(f"Added {table.rstrip('s')}: {self._label(r)}"); return r

    def update(self, table, id, data):
        self._t(table); old = db.get(self.conn, table, id); r = db.update(self.conn, table, id, data)
        if table == "students":
            self.ix.remove(old["roll_no"], record=False); self.ix.add(r, record=False)
            self.ix.undo.push(("update", old)); self.ix.history.setdefault(r["roll_no"], LinkedList()).append("Record updated")
        if table == "admissions": self.reload_queue()
        self.log(f"Updated {table.rstrip('s')}: {self._label(r)}"); return r

    def delete(self, table, id):
        self._t(table); old = db.get(self.conn, table, id); db.delete(self.conn, table, id)
        if table == "students": self.ix.remove(old["roll_no"])
        if table == "admissions": self.reload_queue()
        self.log(f"Deleted {table.rstrip('s')}: {self._label(old)}"); return {"deleted": id}

    # ---------- Stack: undo ----------
    def undo(self):
        op = self.ix.undo.pop()
        if not op: raise ValueError("nothing to undo")
        kind, p = op
        if kind == "add":
            r = db.rows(self.conn, "SELECT * FROM students WHERE roll_no=?", (p,))
            if r: db.delete(self.conn, "students", r[0]["id"])
            self.ix.remove(p, record=False); msg = f"Undo: removed student {p}"
        elif kind == "delete":
            db.restore(self.conn, "students", p); self.ix.add(p, record=False); msg = f"Undo: restored student {p['roll_no']}"
        else:
            cur = db.get(self.conn, "students", p["id"]); self.ix.remove(cur["roll_no"], record=False)
            db.restore(self.conn, "students", p); self.ix.add(p, record=False); msg = f"Undo: reverted changes of {p['roll_no']}"
        self.log(msg); return {"message": msg}

    def undo_stack(self): return [f"{k}: {p if isinstance(p, str) else p['roll_no']}" for k, p in self.ix.undo.to_list()]

    # ---------- Queue: admissions (FIFO) ----------
    def queue(self): return self.ix.admissions.to_list()

    def process_admission(self):
        a = self.ix.admissions.dequeue()
        if not a: raise ValueError("admission queue is empty")
        db.update(self.conn, "admissions", a["id"], {"status": "approved"})
        n = self.conn.execute("SELECT COALESCE(MAX(id),0)+1 FROM students").fetchone()[0]
        while self.ix.find_fast(f"BS-{n:03d}"): n += 1
        s = self.create("students", dict(roll_no=f"BS-{n:03d}", name=a["applicant_name"], email=a["email"], department=a["program"], semester=1))
        self.log(f"Admission approved (FIFO): {a['applicant_name']}"); return {"admission": a, "student": s}

    # ---------- DSA Lab ----------
    def sort_students(self, algo, by="cgpa", desc=False):
        if algo not in SORTS: raise ValueError(f"algorithm must be one of {list(SORTS)}")
        if by not in db.SCHEMA["students"] and by != "id": raise ValueError("invalid sort field")
        key = (lambda s: s[by] or 0) if by in ("id", "semester", "cgpa") else (lambda s: (s[by] or "").lower())
        t = time.perf_counter(); out, c, sw = SORTS[algo](self.ix.array.to_list(), key); ms = (time.perf_counter() - t) * 1000
        if desc: out.reverse()
        return {"algorithm": algo, "by": by, "comparisons": c, "swaps": sw, "time_ms": round(ms, 4), "students": out}

    def search(self, method, roll):
        roll = (roll or "").strip(); arr = self.ix.array.to_list(); key = lambda s: s["roll_no"]
        if method == "linear": i, steps = linear_search(arr, roll, key); s = arr[i] if i >= 0 else None
        elif method == "binary":
            srt, _, _ = merge_sort(arr, key); i, steps = binary_search(srt, roll, key); s = srt[i] if i >= 0 else None
        elif method == "hash": s, steps = self.ix.find_fast(roll), 1
        elif method == "bst": s, steps = self.ix.bst.search(roll)
        else: raise ValueError("method must be linear, binary, hash or bst")
        hist = self.ix.history[roll].to_list() if s and roll in self.ix.history else []
        return {"method": method, "found": s is not None, "student": s, "steps": steps, "history": hist}

    def demo(self):
        st = Stack(); [st.push(x) for x in (10, 20, 30)]; top = st.pop()
        q = Queue(); [q.enqueue(x) for x in "ABC"]; first = q.dequeue()
        ll = LinkedList(); [ll.append(x) for x in ("Admitted", "Fee paid", "Result added")]
        ht = HashTable(4); [ht.put(k, v) for k, v in (("BS-1", "Ali"), ("BS-2", "Sara"))]
        bst = BST(); [bst.insert(k, k) for k in (50, 30, 70, 20, 40)]
        data = [5, 2, 9, 1, 7]; D = lambda n, i, o, e: {"name": n, "input": i, "output": o, "explain": e}
        out = [D("Stack (LIFO)", "push 10, 20, 30 → pop", f"popped {top}, remaining {st.to_list()}", "The last item added is removed first (LIFO). Undo is implemented with a stack."),
               D("Queue (FIFO)", "enqueue A, B, C → dequeue", f"served {first}, waiting {q.to_list()}", "The first request received is processed first (FIFO). Admission requests are processed this way."),
               D("Linked List", "append 3 events", " → ".join(ll.to_list()), "Each node points to the next node. Student history is stored this way."),
               D("Hash Table", "put BS-1, BS-2 → get BS-2", f"{ht.get('BS-2')}", "The key is hashed to reach its bucket directly: O(1) average time."),
               D("BST", "insert 50,30,70,20,40 → inorder", str([k for k, _ in bst.inorder()]), "Smaller values go left and larger values go right; in-order traversal always returns sorted order."),
               D("Linear Search", f"find 7 in {data}", f"index {linear_search(data, 7)[0]}, comparisons {linear_search(data, 7)[1]}", "Checks each element one by one: O(n)."),
               D("Binary Search", "find 7 in [1,2,5,7,9]", f"index {binary_search([1, 2, 5, 7, 9], 7)[0]}, comparisons {binary_search([1, 2, 5, 7, 9], 7)[1]}", "In sorted data, each step eliminates half of the remaining elements: O(log n).")]
        for n, f in SORTS.items():
            o, c, s = f(data); out.append(D(f"{n.title()} Sort", str(data), f"{o} (comparisons {c}, swaps/writes {s})", "Compare how many comparisons each algorithm needs."))
        return out

    # ---------- Dashboard (sab real DB se) ----------
    def dashboard(self):
        n = lambda t: self.conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        att = {r[0]: r[1] for r in self.conn.execute("SELECT status, COUNT(*) FROM attendance GROUP BY status")}
        return {"students": n("students"), "teachers": n("teachers"), "courses": n("courses"),
                "pending_fees": self.conn.execute("SELECT COALESCE(SUM(amount),0) FROM fees WHERE status='Pending'").fetchone()[0],
                "pending_admissions": self.ix.admissions.size,
                "recent_admissions": db.rows(self.conn, "SELECT * FROM admissions ORDER BY id DESC LIMIT 5"),
                "attendance": {k: att.get(k, 0) for k in ("Present", "Absent", "Leave")},
                "performance": db.rows(self.conn, "SELECT c.code AS course, ROUND(AVG(r.marks*100.0/e.total_marks),1) AS avg_percent FROM results r JOIN exams e ON e.id=r.exam_id JOIN courses c ON c.id=e.course_id WHERE e.total_marks>0 GROUP BY c.id"),
                "activity": db.rows(self.conn, "SELECT * FROM activity ORDER BY id DESC LIMIT 8")}

    def profile(self): return db.get_profile(self.conn)
    def set_profile(self, d): return db.set_profile(self.conn, d)
