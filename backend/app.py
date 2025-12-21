import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pipeline.process_query import process_user_query, serve_next_job

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "backend", "frontend")

# Serve static files (CSS, JS)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

# Serve index.html manually
@app.get("/")
def serve_frontend():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

class QueryRequest(BaseModel):
    query: str

@app.post("/api/process")
def process_query(req: QueryRequest):
    process_user_query(req.query)
    job = serve_next_job()

    return {
        "query": job["query"],
        "domain": job["domain"],
        "urgency": job["urgency"],
        "response": job["response"]
    }
