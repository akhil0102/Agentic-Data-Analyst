"""
LangGraph Workflow Engine & SSE Runner
Executes multi-agent graph pipeline with SQLite persistence and real-time streaming updates.
"""
import json
import asyncio
from typing import Dict, Any, AsyncGenerator

from Agents.state import AnalysisState
from Agents.orchestrator.agent import orchestrator_agent
from Agents.business_analyst.agent import business_analyst_agent
from Agents.data_intelligence.agent import data_intelligence_agent
from Agents.data_quality.agent import data_quality_agent
from Agents.analysis_planner.agent import analysis_planner_agent
from Agents.stats_eda.agent import stats_eda_agent
from Agents.advanced_router.agent import advanced_router_agent
from Agents.insight_recommendation.agent import insight_recommendation_agent
from Agents.validator.agent import validator_agent

from Agents.ml_worker.worker import ml_worker
from Agents.time_series_worker.worker import time_series_worker
from Agents.clustering_worker.worker import clustering_worker
from Agents.anomaly_worker.worker import anomaly_worker
from Agents.causal_worker.worker import causal_worker
from Agents.visualization_worker.worker import visualization_worker
from Agents.report_worker.worker import report_worker

from database.repository import repo

class DataAnalystGraphRunner:
    """Manages sequential/parallel multi-agent workflow execution."""
    
    @staticmethod
    async def run_analysis_stream(session_id: str, question: str, dataset_path: str, dataset_info: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """Stream JSON event objects to client via Server-Sent Events (SSE)."""
        state: AnalysisState = {
            "session_id": session_id,
            "question": question,
            "dataset_path": dataset_path,
            "dataset_name": dataset_info.get("filename", "dataset.csv"),
            "dataset_info": dataset_info,
            "business_context": {},
            "data_quality_report": {},
            "analysis_plan": {},
            "code_blocks": [],
            "results": {},
            "visualizations": [],
            "insights": [],
            "recommendations": [],
            "validation": {},
            "current_step": "init",
            "final_report": {},
            "logs": [],
            "retry_count": 0
        }
        
        # Helper event emitter
        def make_event(event_type: str, step_name: str, message: str, payload: Dict[str, Any] = None):
            return f"data: {json.dumps({'type': event_type, 'step': step_name, 'message': message, 'state': payload or {}})}\n\n"

        yield make_event("status", "init", "Analysis session initialized.")
        await asyncio.sleep(0.3)

        # 1. Orchestrator
        yield make_event("step_start", "orchestrator", "Orchestrator Agent starting...")
        state = orchestrator_agent.run(state)
        repo.log_agent_run(session_id, "Orchestrator", 1, "completed", {"question": question}, state["logs"][-1])
        yield make_event("step_complete", "orchestrator", "Orchestrator Agent complete.", {"logs": state["logs"]})
        await asyncio.sleep(0.3)

        # 2. Business Analyst
        yield make_event("step_start", "business_analyst", "Business Analyst Agent framing objectives...")
        state = business_analyst_agent.run(state)
        repo.log_agent_run(session_id, "Business Analyst", 2, "completed", {}, state["business_context"])
        yield make_event("step_complete", "business_analyst", "Business Analyst Agent complete.", {"business_context": state["business_context"]})
        await asyncio.sleep(0.3)

        # 3. Data Intelligence
        yield make_event("step_start", "data_intelligence", "Data Intelligence Agent profiling dataset...")
        state = data_intelligence_agent.run(state)
        repo.log_agent_run(session_id, "Data Intelligence", 3, "completed", {}, state["dataset_info"].get("intelligence", {}))
        yield make_event("step_complete", "data_intelligence", "Data Intelligence Agent complete.", {"intelligence": state["dataset_info"].get("intelligence")})
        await asyncio.sleep(0.3)

        # 4. Data Quality
        yield make_event("step_start", "data_quality", "Data Quality Agent verifying integrity & cleaning...")
        state = data_quality_agent.run(state)
        repo.log_agent_run(session_id, "Data Quality", 4, "completed", {}, state["data_quality_report"])
        yield make_event("step_complete", "data_quality", "Data Quality Agent complete.", {"data_quality": state["data_quality_report"], "code_blocks": state["code_blocks"]})
        await asyncio.sleep(0.3)

        # 5. Analysis Planner
        yield make_event("step_start", "analysis_planner", "Analysis Planner selecting analytical strategy...")
        state = analysis_planner_agent.run(state)
        repo.log_agent_run(session_id, "Analysis Planner", 5, "completed", {}, state["analysis_plan"])
        yield make_event("step_complete", "analysis_planner", "Analysis Planner complete.", {"analysis_plan": state["analysis_plan"]})
        await asyncio.sleep(0.3)

        # 6. Statistical & EDA Analyst
        yield make_event("step_start", "stats_eda", "Statistical & EDA Analyst running stats & correlations...")
        state = stats_eda_agent.run(state)
        repo.log_agent_run(session_id, "Statistical & EDA", 6, "completed", {}, state["results"].get("stats_eda", {}))
        yield make_event("step_complete", "stats_eda", "Statistical & EDA Analyst complete.", {"code_blocks": state["code_blocks"]})
        await asyncio.sleep(0.3)

        # 7. Advanced Analytics Router
        yield make_event("step_start", "advanced_router", "Advanced Analytics Router dispatching specialist workers...")
        state = advanced_router_agent.run(state)
        repo.log_agent_run(session_id, "Advanced Router", 7, "completed", {}, {})
        yield make_event("step_complete", "advanced_router", "Advanced Router complete.", {})
        await asyncio.sleep(0.3)

        # 8. Dynamic Specialist Workers
        active_workers = state.get("analysis_plan", {}).get("active_specialist_workers", [])
        
        if "ml_worker" in active_workers:
            yield make_event("step_start", "ml_worker", "ML Specialist Worker training feature models...")
            state = ml_worker.run(state)
            repo.log_agent_run(session_id, "ML Worker", 8, "completed", {}, state["results"].get("ml_worker", {}))
            yield make_event("step_complete", "ml_worker", "ML Specialist Worker complete.", {"code_blocks": state["code_blocks"]})
            await asyncio.sleep(0.3)

        if "time_series_worker" in active_workers:
            yield make_event("step_start", "time_series_worker", "Time-Series Specialist Worker calculating trends & forecasts...")
            state = time_series_worker.run(state)
            repo.log_agent_run(session_id, "Time Series Worker", 8, "completed", {}, state["results"].get("time_series_worker", {}))
            yield make_event("step_complete", "time_series_worker", "Time-Series Worker complete.", {"code_blocks": state["code_blocks"]})
            await asyncio.sleep(0.3)

        if "clustering_worker" in active_workers:
            yield make_event("step_start", "clustering_worker", "Clustering Worker segmenting data records...")
            state = clustering_worker.run(state)
            repo.log_agent_run(session_id, "Clustering Worker", 8, "completed", {}, state["results"].get("clustering_worker", {}))
            yield make_event("step_complete", "clustering_worker", "Clustering Worker complete.", {"code_blocks": state["code_blocks"]})
            await asyncio.sleep(0.3)

        if "anomaly_worker" in active_workers:
            yield make_event("step_start", "anomaly_worker", "Anomaly Worker flagging unusual observations...")
            state = anomaly_worker.run(state)
            repo.log_agent_run(session_id, "Anomaly Worker", 8, "completed", {}, state["results"].get("anomaly_worker", {}))
            yield make_event("step_complete", "anomaly_worker", "Anomaly Worker complete.", {"code_blocks": state["code_blocks"]})
            await asyncio.sleep(0.3)

        if "causal_worker" in active_workers:
            yield make_event("step_start", "causal_worker", "Causal Worker testing driver sensitivity...")
            state = causal_worker.run(state)
            repo.log_agent_run(session_id, "Causal Worker", 8, "completed", {}, state["results"].get("causal_worker", {}))
            yield make_event("step_complete", "causal_worker", "Causal Worker complete.", {"code_blocks": state["code_blocks"]})
            await asyncio.sleep(0.3)

        if "visualization" in active_workers:
            yield make_event("step_start", "visualization_worker", "Visualization Worker rendering charts...")
            state = visualization_worker.run(state)
            repo.log_agent_run(session_id, "Visualization Worker", 9, "completed", {}, {"visualizations_count": len(state["visualizations"])})
            yield make_event("step_complete", "visualization_worker", "Visualization Worker complete.", {"visualizations": state["visualizations"], "code_blocks": state["code_blocks"]})
            await asyncio.sleep(0.3)

        # 9. Insight & Recommendation
        yield make_event("step_start", "insight_recommendation", "Insight Agent framing business recommendations...")
        state = insight_recommendation_agent.run(state)
        repo.log_agent_run(session_id, "Insight Recommendation", 10, "completed", {}, {"insights": state["insights"], "recommendations": state["recommendations"]})
        yield make_event("step_complete", "insight_recommendation", "Insight Agent complete.", {"insights": state["insights"], "recommendations": state["recommendations"]})
        await asyncio.sleep(0.3)

        # 10. Critic / Validator
        yield make_event("step_start", "validator", "Critic / Validator Agent running quality checks...")
        state = validator_agent.run(state)
        repo.log_agent_run(session_id, "Validator", 11, "completed", {}, state["validation"])
        yield make_event("step_complete", "validator", "Validator Agent complete.", {"validation": state["validation"]})
        await asyncio.sleep(0.3)

        # 11. Report Worker
        yield make_event("step_start", "report_worker", "Report Worker assembling final executive & technical outputs...")
        state = report_worker.run(state)
        repo.log_agent_run(session_id, "Report Worker", 12, "completed", {}, {})
        yield make_event("step_complete", "report_worker", "Report Worker complete.", {"final_report": state["final_report"]})
        await asyncio.sleep(0.3)

        # Save code executions to database repository
        for cb in state.get("code_blocks", []):
            repo.save_code_execution(
                session_id=session_id,
                agent_name=cb.get("agent", "Agent"),
                code=cb.get("code", ""),
                stdout=cb.get("stdout", ""),
                stderr=cb.get("stderr", ""),
                plots=cb.get("plots", []),
                status=cb.get("status", "success")
            )

        yield make_event("done", "finished", "Multi-Agent Data Analyst Pipeline Execution Finished Successfully!", {"full_state": state})
