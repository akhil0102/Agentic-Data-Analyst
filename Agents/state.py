"""
LangGraph Shared AnalysisState Definition
The single source of truth passed across all 15 agents and specialist workers.
"""
from typing import TypedDict, List, Dict, Any, Optional

class AnalysisState(TypedDict, total=False):
    session_id: str
    question: str
    dataset_path: str
    dataset_name: str
    dataset_info: Dict[str, Any]
    business_context: Dict[str, Any]
    data_quality_report: Dict[str, Any]
    analysis_plan: Dict[str, Any]
    code_blocks: List[Dict[str, Any]]
    results: Dict[str, Any]
    visualizations: List[Dict[str, Any]]
    insights: List[str]
    recommendations: List[str]
    validation: Dict[str, Any]
    current_step: str
    final_report: Dict[str, Any]
    logs: List[Dict[str, Any]]
    retry_count: int
