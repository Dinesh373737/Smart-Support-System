import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pipeline.process_query import process_user_query, serve_next_job, get_scheduler_statistics
from scheduler.performance_analyzer import performance_analyzer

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

# Serve analysis.html
@app.get("/analysis")
def serve_analysis():
    return FileResponse(os.path.join(FRONTEND_DIR, "analysis.html"))

class QueryRequest(BaseModel):
    query: str

@app.post("/api/process")
def process_query(req: QueryRequest):
    """Process a user query through the ML pipeline and priority queue"""
    process_user_query(req.query)
    job = serve_next_job()
    
    # Update performance analyzer with new user query (incremental growth)
    performance_analyzer.add_user_query(req.query)

    return {
        "query": job["query"],
        "domain": job["domain"],
        "urgency": job["urgency"],
        "response": job["response"]
    }

@app.get("/api/statistics")
def get_statistics():
    """Get real-time statistics from the scheduler"""
    return get_scheduler_statistics()

@app.get("/api/performance")
def get_performance():
    """Get performance analysis data for graphs"""
    return performance_analyzer.get_graph_data()

@app.post("/api/reset-stats")
def reset_statistics():
    """Reset all statistics (for testing/demo purposes)"""
    from pipeline.process_query import reset_scheduler_statistics
    reset_scheduler_statistics()
    performance_analyzer.reset()
    return {"message": "Statistics reset successfully"}

