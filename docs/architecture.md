# Architecture
React (Vite, :5173) --/api proxy--> FastAPI (main.py, :8000) --> service.py --> database.py (SQLite, permanent) + dsa_engine.py (in-memory index).
- main.py: thin routes. service.py: business logic; keeps SQLite and the DSA index in sync.
- On startup the students table is loaded into Dynamic Array + Hash Table + BST, pending admissions into a Queue.
- Every student add/update/delete updates DB and index together; changes are pushed on the undo Stack.
- DB file `backend/university.db` is created and seeded automatically on first run.
