"""
Core Agent 3: Data Intelligence Agent
Profiles dataset structure, column semantics, data types, missing values, and anomalies.
"""
from typing import Dict, Any
from Agents.state import AnalysisState

class DataIntelligenceAgent:
    """Profiles dataset schema and column properties."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        dataset_info = state.get("dataset_info", {})
        
        rows = dataset_info.get("rows", 0)
        cols = dataset_info.get("cols", 0)
        columns = dataset_info.get("columns", [])
        
        numeric_cols = dataset_info.get("numeric_columns", [])
        categorical_cols = dataset_info.get("categorical_columns", [])
        date_cols = dataset_info.get("date_columns", [])
        
        high_cardinality = [c["name"] for c in columns if c.get("unique_count", 0) > rows * 0.8 and c.get("type") == "categorical"]
        constant_cols = [c["name"] for c in columns if c.get("unique_count", 0) == 1]
        
        intelligence_report = {
            "rows": rows,
            "cols": cols,
            "numeric_count": len(numeric_cols),
            "categorical_count": len(categorical_cols),
            "date_count": len(date_cols),
            "numeric_cols": numeric_cols,
            "categorical_cols": categorical_cols,
            "date_cols": date_cols,
            "high_cardinality_columns": high_cardinality,
            "constant_columns": constant_cols,
            "total_missing": dataset_info.get("total_missing_values", 0),
            "duplicates": dataset_info.get("duplicate_rows", 0)
        }
        
        log_entry = {
            "agent": "Data Intelligence",
            "step": 3,
            "status": "completed",
            "message": f"Dataset profiled: {rows} rows x {cols} cols ({len(numeric_cols)} numeric, {len(categorical_cols)} categorical, {len(date_cols)} dates)."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["dataset_info"]["intelligence"] = intelligence_report
        state["current_step"] = "data_intelligence"
        state["logs"] = logs
        return state

data_intelligence_agent = DataIntelligenceAgent()
