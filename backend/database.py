"""database.py - SQLite schema, validation, generic CRUD, seed data. SQLite = permanent storage."""
import sqlite3, os
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "university.db")
from models import FK, SCHEMA, ENUMS, PROFILE

def connect(path=None):
    c = sqlite3.connect(path or DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row; c.execute("PRAGMA foreign_keys=ON"); return c

def rows(conn, sql, args=()): return [dict(r) for r in conn.execute(sql, args)]

def clean(table, data, partial=False):
    """Validation: required fields, number types, email, enums, ranges."""
    out = {}
    for col, typ in SCHEMA[table].items():
        if col not in data or data[col] in (None, ""):
            if "NOT NULL" in typ and "DEFAULT" not in typ and (not partial or col in data):
                raise ValueError(f"{col} is required")
            if col in data: out[col] = None
            continue
        v = data[col]
        try: v = int(v) if typ.startswith("INTEGER") else float(v) if typ.startswith("REAL") else str(v).strip()
        except (TypeError, ValueError): raise ValueError(f"{col} must be a number")
        if col == "email" and "@" not in v: raise ValueError("invalid email address")
        if col == "cgpa" and not 0 <= v <= 4: raise ValueError("cgpa must be between 0 and 4")
        if col in ("marks", "amount", "total_marks", "credit_hours", "semester") and v < 0: raise ValueError(f"{col} cannot be negative")
        if (table, col) in ENUMS and v not in ENUMS[(table, col)]: raise ValueError(f"{col} must be one of {ENUMS[(table, col)]}")
        out[col] = v
    return out

def _friendly(e):
    m = str(e)
    return "duplicate value: record already exists" if "UNIQUE" in m else "related record does not exist" if "FOREIGN KEY" in m else m

def list_(conn, table, q=""):
    cols = [c for c, t in SCHEMA[table].items() if t.startswith("TEXT")]
    if q: return rows(conn, f"SELECT * FROM {table} WHERE " + " OR ".join(f"{c} LIKE ?" for c in cols) + " ORDER BY id", [f"%{q}%"] * len(cols))
    return rows(conn, f"SELECT * FROM {table} ORDER BY id")

def get(conn, table, id):
    r = rows(conn, f"SELECT * FROM {table} WHERE id=?", (id,))
    if not r: raise LookupError(f"{table} #{id} not found")
    return r[0]

def create(conn, table, data):
    d = clean(table, data)
    try: cur = conn.execute(f"INSERT INTO {table} ({','.join(d)}) VALUES ({','.join('?' * len(d))})", list(d.values()))
    except sqlite3.IntegrityError as e: raise ValueError(_friendly(e))
    conn.commit(); return get(conn, table, cur.lastrowid)

def update(conn, table, id, data):
    get(conn, table, id); d = clean(table, data, partial=True)
    try:
        if d: conn.execute(f"UPDATE {table} SET " + ",".join(f"{k}=?" for k in d) + " WHERE id=?", list(d.values()) + [id])
    except sqlite3.IntegrityError as e: raise ValueError(_friendly(e))
    conn.commit(); return get(conn, table, id)

def delete(conn, table, id):
    get(conn, table, id); conn.execute(f"DELETE FROM {table} WHERE id=?", (id,)); conn.commit()

def restore(conn, table, row):  # undo ke liye purani row wapas
    cols = ["id"] + list(SCHEMA[table])
    conn.execute(f"INSERT OR REPLACE INTO {table} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", [row.get(c) for c in cols]); conn.commit()

def get_profile(conn): return rows(conn, "SELECT * FROM profile WHERE id=1")[0]

def set_profile(conn, data):
    d = {}
    for k in PROFILE:
        if k in data:
            v = str(data[k] or "")
            if len(v) > (400000 if k == "avatar" else 2000 if k.startswith("about_") else 1000): raise ValueError(f"{k} is too long")
            if k == "email" and v and "@" not in v: raise ValueError("invalid email address")
            d[k] = v
    if d: conn.execute("UPDATE profile SET " + ",".join(f"{k}=?" for k in d) + " WHERE id=1", list(d.values())); conn.commit()
    return get_profile(conn)

def init(conn):
    for t, cols in SCHEMA.items():
        conn.execute(f"CREATE TABLE IF NOT EXISTS {t} (id INTEGER PRIMARY KEY AUTOINCREMENT," + ",".join(f"{c} {y}" for c, y in cols.items()) + ")")
    conn.execute("CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY CHECK(id=1)," + ",".join(f"{c} TEXT" for c in PROFILE) + ")")
    have = {r[1] for r in conn.execute("PRAGMA table_info(profile)")}
    for c in PROFILE:  # migrate older databases
        if c not in have: conn.execute(f"ALTER TABLE profile ADD COLUMN {c} TEXT")
    conn.execute("INSERT OR IGNORE INTO profile (id, full_name, avatar, roll_no, university, department, project_title) VALUES (1, 'Muneeba Rubab', 'female-1', 'BSAI_A_25_39', 'University of Layyah', 'Computer Science', 'University Management System')")
    conn.commit()
    if not conn.execute("SELECT 1 FROM students LIMIT 1").fetchone(): seed(conn)

def seed(conn):
    S = [("BS-AI-01", "Ayesha Khan", "Artificial Intelligence", 3, "Female", 3.82), ("BS-AI-02", "Bilal Ahmad", "Artificial Intelligence", 3, "Male", 2.95),
         ("BS-CS-03", "Hira Fatima", "Computer Science", 5, "Female", 3.64), ("BS-CS-04", "Usman Ali", "Computer Science", 5, "Male", 3.10),
         ("BS-AI-05", "Sana Malik", "Artificial Intelligence", 3, "Female", 3.91), ("BS-SE-06", "Hamza Raza", "Software Engineering", 1, "Male", 2.71)]
    for r, n, d, s, g, c in S: create(conn, "students", dict(roll_no=r, name=n, email=n.split()[0].lower() + "@demo.edu", department=d, semester=s, gender=g, cgpa=c))
    for n, d, t in [("Dr. Farhan Siddiqui", "Computer Science", "Professor"), ("Ms. Nadia Hussain", "Artificial Intelligence", "Lecturer"), ("Mr. Kamran Yousaf", "Software Engineering", "Assistant Professor")]:
        create(conn, "teachers", dict(name=n, email=n.split()[-1].lower() + "@demo.edu", department=d, designation=t))
    for i, (c, t, h) in enumerate([("CS-201", "Data Structures", 3), ("AI-301", "Machine Learning", 3), ("CS-205", "Database Systems", 3), ("SE-101", "Programming Fundamentals", 4)]):
        create(conn, "courses", dict(code=c, title=t, credit_hours=h, teacher_id=i % 3 + 1))
    for sid in range(1, 7):
        for day, st in (("2026-12-14", "Present"), ("2026-12-15", "Absent" if sid % 3 == 0 else "Present")): create(conn, "attendance", dict(student_id=sid, course_id=1, date=day, status=st))
    create(conn, "exams", dict(course_id=1, title="DSA Midterm", exam_date="2026-12-20", total_marks=50)); create(conn, "exams", dict(course_id=2, title="ML Quiz 1", exam_date="2026-12-22", total_marks=20))
    for sid, m in zip(range(1, 7), (44, 36, 41, 33, 47, 28)): create(conn, "results", dict(exam_id=1, student_id=sid, marks=m))
    for sid, m in zip(range(1, 5), (17, 12, 15, 9)): create(conn, "results", dict(exam_id=2, student_id=sid, marks=m))
    for sid in range(1, 7): create(conn, "fees", dict(student_id=sid, amount=45000, due_date="2026-12-31", status="Paid" if sid % 2 else "Pending"))
    for n, p in [("Rabia Anwar", "BS Artificial Intelligence"), ("Saad Mehmood", "BS Computer Science"), ("Laiba Sheikh", "BS Software Engineering")]:
        create(conn, "admissions", dict(applicant_name=n, email=n.split()[0].lower() + "@mail.com", program=p))
