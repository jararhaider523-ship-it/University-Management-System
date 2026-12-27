"""routes/api.py - saare API endpoints (/api/...). Logic service.py mein hai."""
from fastapi import APIRouter, HTTPException
from service import UMS

router = APIRouter(prefix="/api")
ums = UMS()  # DB khud ban jata hai (pehli run par) aur demo data seed hota hai

def run(fn, *a, **k):
    try: return fn(*a, **k)
    except ValueError as e: raise HTTPException(400, str(e))
    except LookupError as e: raise HTTPException(404, str(e))

@router.get("/dashboard")
async def dashboard(): return ums.dashboard()
@router.get("/profile")
async def profile(): return ums.profile()
@router.put("/profile")
async def set_profile(data: dict): return run(ums.set_profile, data)
@router.get("/dsa/demo")
async def demo(): return ums.demo()
@router.get("/dsa/sort")
async def sort(algo: str = "merge", by: str = "cgpa", desc: bool = False): return run(ums.sort_students, algo, by, desc)
@router.get("/dsa/search")
async def search(method: str = "hash", roll: str = ""): return run(ums.search, method, roll)
@router.get("/admissions/queue")
async def queue(): return ums.queue()
@router.post("/admissions/process")
async def process(): return run(ums.process_admission)
@router.post("/undo")
async def undo(): return run(ums.undo)
@router.get("/undo/stack")
async def undo_stack(): return ums.undo_stack()
@router.get("/{table}")
async def list_(table: str, q: str = ""): return run(ums.list, table, q)
@router.post("/{table}")
async def create(table: str, data: dict): return run(ums.create, table, data)
@router.put("/{table}/{id}")
async def update(table: str, id: int, data: dict): return run(ums.update, table, id, data)
@router.delete("/{table}/{id}")
async def delete(table: str, id: int): return run(ums.delete, table, id)
