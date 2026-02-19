from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
import json
import logging
from typing import Dict, List
from app.schemas.process import ProcessData, ProcessStep, ComparisonRequest, ChatRequest
from app.services.ollama_service import ollama_service
from app.services.docling_service import docling_service
from app.services.comparison_engine import comparison_engine

# Setup logging
LOG_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "debug.log")
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)
logger = logging.getLogger(__name__)
logger.info("Backend server starting/restarting...")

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
    logger.info(f"Upload request: factory={factory_name}, file={file.filename}")
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    logger.info(f"File saved to {file_path}. Starting Docling...")
    parsing_result = docling_service.convert_document(file_path)
    md_len = len(parsing_result.get("markdown", ""))
    logger.info(f"Docling finished. Markdown length: {md_len}")
    
    # Step 2: Extract structured process steps via LLM
    logger.info("Extracting steps from markdown...")
    raw_steps = await ollama_service.extract_process_steps_from_text(parsing_result["markdown"])
    logger.info(f"Extracted {len(raw_steps)} steps.")
    
    # Process steps safely
    process_steps = []
    for i, s in enumerate(raw_steps):
        try:
            # Ensure basic fields exist
            if not s.get("id"): s["id"] = f"Step_{i+1}"
            if not s.get("name"): s["name"] = "Unknown Process"
            process_steps.append(ProcessStep(**s))
        except Exception as e:
            logger.warning(f"Skipping malformed step {i}: {e}")
            continue

    process_data = ProcessData(
        factory=factory_name,
        process_steps=process_steps,
        flow_image_path=parsing_result["image_paths"][0] if parsing_result["image_paths"] else None
    )
    
    factory_id = f"{factory_name}_{file.filename}"
    session_store[factory_id] = process_data
    logger.info(f"Process data stored in session_store with ID: {factory_id}")
    
    return {
        "factory_id": factory_id,
        "status": "processed", 
        "steps_count": len(process_data.process_steps),
        "details": parsing_result
    }

@app.post("/compare")
async def compare_processes(request: ComparisonRequest):
    """Step 3: Compare two factories using ComparisonEngine."""
    logger.info(f"Comparison request: {request.factory_a_id} vs {request.factory_b_id}")
    data_a = session_store.get(request.factory_a_id)
    data_b = session_store.get(request.factory_b_id)
    
    if not data_a or not data_b:
        logger.error(f"Data not found for session IDs. Available: {list(session_store.keys())}")
        raise HTTPException(status_code=404, detail="Factory data not found. Please upload documents first.")
    
    result = await comparison_engine.compare_factories(data_a, data_b)
    logger.info("Comparison completed successfully.")
    return result

@app.post("/chat")
async def chat_with_ai(request: ChatRequest):
    """Q&A step: Answer questions about the processes."""
    logger.info(f"Chat request: {request.question}")
    data_a = session_store.get(request.factory_a_id)
    data_b = session_store.get(request.factory_b_id)
    
    if not data_a or not data_b:
        logger.error(f"Chat failed: data not found.")
        raise HTTPException(status_code=404, detail="Process data not found.")
    
    def format_steps(steps: List[ProcessStep]):
        return "\n".join([f"- {s.name}: {s.tool} ({s.params})" for s in steps]) if steps else "데이터 없음"
    
    context = f"### 공장 A ({data_a.factory}) 공정 정보:\n{format_steps(data_a.process_steps)}\n\n"
    context += f"### 공장 B ({data_b.factory}) 공정 정보:\n{format_steps(data_b.process_steps)}"
    
    logger.info(f"Q&A Context prepared. Length: {len(context)}")
    answer = await ollama_service.answer_process_question(request.question, context)
    logger.info("Q&A response generated.")
    return {"answer": answer}

@app.get("/result/{session_id}")
async def get_result(session_id: str):
    # In a real app, this would fetch from SQLite/DuckDB
    return {"status": "success", "session_id": session_id, "data": "..."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
