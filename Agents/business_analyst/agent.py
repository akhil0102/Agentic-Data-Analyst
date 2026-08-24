"""
Core Agent 2: Business Analyst Agent
Translates raw user questions into structured business objectives, KPIs, and analysis goals.
"""
from typing import Dict, Any
from Agents.state import AnalysisState

class BusinessAnalystAgent:
    """Translates user query into business objectives and KPIs."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        question = state.get("question", "General Dataset Analysis")
        dataset_info = state.get("dataset_info", {})
        cols = [c["name"] for c in dataset_info.get("columns", [])]
        
        # Analyze key intent
        q_lower = question.lower()
        
        if "churn" in q_lower or "leave" in q_lower or "retention" in q_lower:
            problem_type = "Customer Retention & Churn Analysis"
            primary_kpi = "Churn Rate / Retention Percentage"
            questions = [
                "Which customer segments exhibit highest churn risk?",
                "What key features correlate most with churn?",
                "What intervention recommendations reduce churn?"
            ]
        elif "sales" in q_lower or "revenue" in q_lower or "dip" in q_lower or "drop" in q_lower:
            problem_type = "Revenue & Sales Performance Diagnostics"
            primary_kpi = "Total Revenue / Average Order Value (AOV)"
            questions = [
                "When did sales or revenue fluctuations occur?",
                "Which categories, regions, or customer groups drove the change?",
                "Are there anomalies or trend reversals in sales performance?"
            ]
        elif "predict" in q_lower or "forecast" in q_lower:
            problem_type = "Predictive & Time-Series Forecasting"
            primary_kpi = "Forecast Accuracy (MAPE / RMSE)"
            questions = [
                "What is the historical growth trend and seasonality?",
                "What is the expected forecast for future periods?",
                "What confidence intervals surround the predictions?"
            ]
        else:
            problem_type = "Comprehensive Exploratory Data Analysis & Diagnostics"
            primary_kpi = "Distribution Stats & Core Segment Metrics"
            questions = [
                "What are the central tendencies and distributions of key variables?",
                "What strong correlations or relationships exist in the dataset?",
                "Which segments contribute most significantly to overall metrics?"
            ]

        business_context = {
            "problem_statement": question,
            "problem_type": problem_type,
            "primary_kpi": primary_kpi,
            "analytical_questions": questions,
            "target_variable_candidates": [c for c in cols if any(k in c.lower() for k in ["revenue", "sales", "churn", "target", "price", "amount"])]
        }
        
        log_entry = {
            "agent": "Business Analyst",
            "step": 2,
            "status": "completed",
            "message": f"Formulated business objective: '{problem_type}' targeting KPI '{primary_kpi}'."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["business_context"] = business_context
        state["current_step"] = "business_analyst"
        state["logs"] = logs
        return state

business_analyst_agent = BusinessAnalystAgent()
