from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
from typing import Dict
from app.schemas.process import ProcessData, ProcessStep, ComparisonRequest
from app.services.ollama_service import ollama_service
from app.services.docling_service import docling_service
from app.services.comparison_engine import comparison_engine

app = FastAPI(title="Fab Process Comparator API")

# Mock database to store extracted process data
session_store: Dict[str, ProcessData] = {}

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(BASE_DIR)
UPLOAD_DIR = os.path.join(BACKEND_DIR, "data", "uploads")
PROCESSED_DIR = os.path.join(BACKEND_DIR, "data", "processed")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

@app.get("/")
async def root():
    return {"message": "Fab Process Comparator API is running"}

@app.post("/upload")
async def upload_document(file: UploadFile = File(...), factory_name: str = "Unknown"):
    """Step 1: Upload and Parse with Docling."""
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    parsing_result = docling_service.convert_document(file_path)
    
    # Step 2: Extract structured process steps via LLM
    raw_steps = await ollama_service.extract_process_steps_from_text(parsing_result["markdown"])
    
    process_data = ProcessData(
        factory=factory_name,
        process_steps=[ProcessStep(**s) for s in raw_steps],
        flow_image_path=parsing_result["image_paths"][0] if parsing_result["image_paths"] else None
    )
    
    factory_id = f"{factory_name}_{file.filename}"
    session_store[factory_id] = process_data
    
    return {
        "factory_id": factory_id,
        "status": "processed", 
        "steps_count": len(process_data.process_steps),
        "details": parsing_result
    }

@app.post("/compare")
async def compare_processes(request: ComparisonRequest):
    """Step 3: Compare two factories using ComparisonEngine."""
    data_a = session_store.get(request.factory_a_id)
    data_b = session_store.get(request.factory_b_id)
    
    if not data_a or not data_b:
        raise HTTPException(status_code=404, detail="Factory data not found. Please upload documents first.")
    
    result = await comparison_engine.compare_factories(data_a, data_b)
    return result

@app.get("/result/{session_id}")
async def get_result(session_id: str):
    # In a real app, this would fetch from SQLite/DuckDB
    return {"status": "success", "session_id": session_id, "data": "..."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
