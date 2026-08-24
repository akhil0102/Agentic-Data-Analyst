"""
Core Agent 1: Orchestrator Agent
Controls high-level workflow state and manages transition from user input to final report.
"""
from typing import Dict, Any
from Agents.state import AnalysisState

class OrchestratorAgent:
    """Orchestrator Agent managing high-level system routing and lifecycle."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        session_id = state.get("session_id", "default")
        question = state.get("question", "")
        
        log_entry = {
            "agent": "Orchestrator",
            "step": 1,
            "status": "completed",
            "message": f"Orchestration initialized session {session_id} with query: '{question}'"
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["current_step"] = "orchestrator"
        state["logs"] = logs
        return state

orchestrator_agent = OrchestratorAgent()
