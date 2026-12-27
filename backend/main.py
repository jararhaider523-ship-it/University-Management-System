"""main.py - FastAPI app: CORS, router aur health check."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.api import router

app = FastAPI(title="University Management System API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["*"], allow_headers=["*"])
app.include_router(router)

@app.get("/")
async def root(): return {"status": "ok", "docs": "/docs"}
