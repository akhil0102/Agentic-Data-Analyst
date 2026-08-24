"""
Pydantic Request & Response Schemas for FastAPI API.
"""
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class CreateSessionRequest(BaseModel):
    title: Optional[str] = "Data Analysis Session"
    dataset_name: Optional[str] = "ecommerce_sales.csv"

class AnalyzeQueryRequest(BaseModel):
    session_id: str
    question: str
    dataset_path: Optional[str] = None

class CodeExecutionRequest(BaseModel):
    session_id: str
    code: str
    dataset_path: Optional[str] = None
