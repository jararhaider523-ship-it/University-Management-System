# University Management System — University of Layyah (DSA Semester Project)
React + Vite frontend, FastAPI + SQLite backend, and a hand-written Python DSA engine (`backend/dsa_engine.py`).

**Modules:** Dashboard (University of Layyah hero + About section), Students, Teachers, Courses, Attendance, Examinations & Results, Fees, Admissions (Queue), DSA Lab (English explanations), About (university + project + editable profile). All with CRUD, search, validation and confirmations. White (light) and dark themes with a toggle in the top corner; the choice is remembered.

## Run (Windows)
Install Python 3.10+ and Node.js LTS, then double-click `run.bat`. First run installs everything once; later runs start directly. `stop.bat` stops both servers.
- Frontend http://localhost:5173 · Backend http://127.0.0.1:8000 · API docs http://127.0.0.1:8000/docs

## Run manually
```
python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt
cd backend && uvicorn main:app --port 8000
cd frontend && npm install && npm run dev
```
## Tests
`cd backend && python test_dsa_engine.py && python test_service.py` (no extra packages needed).

## GitHub
```
git init
git add .
git commit -m "University Management System"
git branch -M main
git remote add origin https://github.com/<username>/University-Management-System.git
git push -u origin main
```
Docs: `docs/architecture.md`, `docs/dsa-explanation.md`. Add your own screenshots to `screenshots/` after running the app.
