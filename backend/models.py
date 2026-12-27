"""models.py - Database tables (SCHEMA), allowed values (ENUMS) aur profile fields."""
FK = lambda t, d="CASCADE": f"INTEGER NOT NULL REFERENCES {t}(id) ON DELETE {d}"
SCHEMA = {  # table -> {column: sql type}. Column names yahin se aate hain (injection-safe).
 "students": {"roll_no": "TEXT NOT NULL UNIQUE", "name": "TEXT NOT NULL", "email": "TEXT", "department": "TEXT", "semester": "INTEGER", "gender": "TEXT", "cgpa": "REAL"},
 "teachers": {"name": "TEXT NOT NULL", "email": "TEXT", "department": "TEXT", "designation": "TEXT"},
 "courses": {"code": "TEXT NOT NULL UNIQUE", "title": "TEXT NOT NULL", "credit_hours": "INTEGER", "teacher_id": "INTEGER REFERENCES teachers(id) ON DELETE SET NULL"},
 "attendance": {"student_id": FK("students"), "course_id": FK("courses"), "date": "TEXT NOT NULL", "status": "TEXT NOT NULL"},
 "exams": {"course_id": FK("courses"), "title": "TEXT NOT NULL", "exam_date": "TEXT", "total_marks": "INTEGER"},
 "results": {"exam_id": FK("exams"), "student_id": FK("students"), "marks": "REAL NOT NULL"},
 "fees": {"student_id": FK("students"), "amount": "REAL NOT NULL", "due_date": "TEXT", "status": "TEXT NOT NULL"},
 "admissions": {"applicant_name": "TEXT NOT NULL", "email": "TEXT", "program": "TEXT", "status": "TEXT NOT NULL DEFAULT 'pending'"},
 "activity": {"text": "TEXT NOT NULL", "at": "TEXT DEFAULT CURRENT_TIMESTAMP"},
}
ENUMS = {("attendance", "status"): ("Present", "Absent", "Leave"), ("fees", "status"): ("Paid", "Pending"), ("admissions", "status"): ("pending", "approved")}
PROFILE = ["full_name", "avatar", "roll_no", "university", "department", "semester", "email", "bio", "skills", "github", "linkedin", "project_title", "about_university", "about_project"]
