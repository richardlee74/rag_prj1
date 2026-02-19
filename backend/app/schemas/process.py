from pydantic import BaseModel
from typing import List, Dict, Optional, Any

class ProcessStep(BaseModel):
    id: str
    name: str
    tool: Optional[str] = None
    params: Dict[str, Any] = {}
    description: Optional[str] = None

class ProcessData(BaseModel):
    factory: str
    process_steps: List[ProcessStep]
    flow_image_path: Optional[str] = None

class ComparisonRequest(BaseModel):
    factory_a_id: str
    factory_b_id: str

class AnalysisRequest(BaseModel):
    file_path: str
    factory_name: str

class ChatRequest(BaseModel):
    question: str
    factory_a_id: str
    factory_b_id: str
