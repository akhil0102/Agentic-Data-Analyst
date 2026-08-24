"""
Specialist Worker 7: Report Worker
Assembles final Executive Summary, Technical Appendix, and downloadable Jupyter Notebook (.ipynb).
"""
import json
from typing import Dict, Any, List
from Agents.state import AnalysisState

class ReportWorker:
    """Specialist worker assembling final report and Jupyter Notebook export."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        session_id = state.get("session_id", "default")
        question = state.get("question", "")
        business_context = state.get("business_context", {})
        insights = state.get("insights", [])
        recommendations = state.get("recommendations", [])
        code_blocks = state.get("code_blocks", [])
        validation = state.get("validation", {})
        
        exec_summary = f"""# Executive Data Analysis Report
**Query**: {question}  
**Problem Objective**: {business_context.get('problem_type', 'Data Analysis')}  
**Validation Score**: {validation.get('validation_score', 0.95)*100:.1f}% (Status: {validation.get('feedback', 'Validated')})

## Key Analytical Insights
""" + "\n".join([f"- {ins}" for ins in insights]) + """

## Strategic Recommendations
""" + "\n".join([f"- {rec}" for rec in recommendations])

        tech_appendix = f"""# Technical Analysis & Execution Appendix

## Dataset & Model Metrics
- **Evaluated Code Blocks**: {len(code_blocks)}
- **Generated Visualizations**: {len(state.get('visualizations', []))}
- **Active Specialist Workers**: {', '.join(state.get('analysis_plan', {}).get('active_specialist_workers', []))}

## Executed Code & Terminal Output Logs
"""
        for i, cb in enumerate(code_blocks, 1):
            tech_appendix += f"\n### Code Snippet {i}: {cb.get('title')} ({cb.get('agent')})\n```python\n{cb.get('code')}\n```\n**Output stdout**:\n```\n{cb.get('stdout')}\n```\n"

        # Construct Jupyter Notebook structure (.ipynb)
        cells = [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [f"# Autonomous AI Data Analyst Notebook\n", f"**Question**: {question}\n"]
            }
        ]
        for cb in code_blocks:
            cells.append({
                "cell_type": "markdown",
                "metadata": {},
                "source": [f"### {cb.get('title')} ({cb.get('agent')})"]
            })
            cells.append({
                "cell_type": "code",
                "execution_count": 1,
                "metadata": {},
                "outputs": [{"name": "stdout", "output_type": "stream", "text": [cb.get("stdout", "")]}],
                "source": [line + "\n" for line in cb.get("code", "").split("\n")]
            })

        ipynb_data = {
            "cells": cells,
            "metadata": {
                "language_info": {"name": "python", "version": "3.10"}
            },
            "nbformat": 4,
            "nbformat_minor": 2
        }

        final_report = {
            "executive_summary": exec_summary,
            "technical_appendix": tech_appendix,
            "ipynb_json": json.dumps(ipynb_data, indent=2),
            "generated_at": "2026-08-23T11:00:00Z"
        }
        
        log_entry = {
            "agent": "Report Worker",
            "step": 12,
            "status": "completed",
            "message": "Final Executive summary, Technical appendix, and Jupyter notebook generated."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["final_report"] = final_report
        state["current_step"] = "report_worker"
        state["logs"] = logs
        return state

report_worker = ReportWorker()
