"""
Core Agent 4: Analysis Planner Agent
Decides which statistical, exploratory, and specialist analytics routes are required.
"""
from typing import Dict, Any, List
from Agents.state import AnalysisState

class AnalysisPlannerAgent:
    """Decides what analysis to perform and which specialist workers to activate."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        question = state.get("question", "").lower()
        dataset_info = state.get("dataset_info", {})
        
        num_cols = dataset_info.get("numeric_columns", [])
        cat_cols = dataset_info.get("categorical_columns", [])
        date_cols = dataset_info.get("date_columns", [])
        
        active_workers = ["stats_eda", "visualization", "report"]
        
        # Rule-based dynamic router
        if "churn" in question or "predict" in question or "classify" in question:
            active_workers.append("ml_worker")
            
        if len(date_cols) > 0 or "trend" in question or "forecast" in question or "time" in question or "sales" in question:
            active_workers.append("time_series_worker")
            
        if "cluster" in question or "segment" in question or "group" in question or len(cat_cols) > 2:
            active_workers.append("clustering_worker")
            
        if "anomaly" in question or "unusual" in question or "outlier" in question or "drop" in question or "dip" in question:
            active_workers.append("anomaly_worker")
            
        if "cause" in question or "why" in question or "impact" in question:
            active_workers.append("causal_worker")

        # Deduplicate active workers
        active_workers = list(dict.fromkeys(active_workers))

        analysis_plan = {
            "core_tasks": ["Descriptive Statistics", "Correlation Matrix", "Group Aggregation Analysis"],
            "active_specialist_workers": active_workers,
            "execution_strategy": "Parallel Execution of Core + Activated Specialist Workers"
        }
        
        log_entry = {
            "agent": "Analysis Planner",
            "step": 5,
            "status": "completed",
            "message": f"Generated plan with {len(active_workers)} active workers: {', '.join(active_workers)}."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["analysis_plan"] = analysis_plan
        state["current_step"] = "analysis_planner"
        state["logs"] = logs
        return state

analysis_planner_agent = AnalysisPlannerAgent()
