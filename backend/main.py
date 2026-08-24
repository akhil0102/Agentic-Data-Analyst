"""
FastAPI Server Entry Point for Autonomous AI Data Analyst Platform.
Provides REST & SSE Streaming endpoints, Sandbox execution, Scenario Simulation, SQL Connectors, Prompt Enhancer, and JWT Auth.
"""
import os
import uuid
import hashlib
import base64
import pandas as pd
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException, Header as HeaderParam
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, HTMLResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

import backend.config as config
from backend.services.dataset_service import DatasetService
from backend.services.sandbox_executor import SandboxExecutor
from backend.services.graph_service import DataAnalystGraphRunner
from database.models import init_db
from database.repository import repo

app = FastAPI(
    title="Autonomous AI Data Analyst",
    description="Autonomous AI Data Analyst Multi-Agent Platform API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

class SessionCreateRequest(BaseModel):
    title: str
    dataset_name: Optional[str] = None

class AnalyzeQueryRequest(BaseModel):
    session_id: str
    question: str
    dataset_path: Optional[str] = None

class CodeExecutionRequest(BaseModel):
    session_id: str
    code: str
    dataset_path: Optional[str] = None

class ScenarioSimulationRequest(BaseModel):
    session_id: str
    dataset_path: Optional[str] = None
    price_shift_pct: float = 0.0
    volume_shift_pct: float = 0.0
    discount_shift_pct: float = 0.0
    market_shock_pct: float = 0.0

class ExportHTMLReportRequest(BaseModel):
    session_id: str
    title: str = "Autonomous AI Data Analyst Executive Briefing"
    executive_summary: str
    insights: List[str] = []
    recommendations: List[str] = []
    technical_appendix: str = ""
    plots: List[Dict[str, str]] = []

class PromptEnhanceRequest(BaseModel):
    question: str

class SQLConnectRequest(BaseModel):
    connection_string: Optional[str] = "sqlite"
    table_name: Optional[str] = None
    query: Optional[str] = None
    session_id: Optional[str] = None

class UserRegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str

class UserLoginRequest(BaseModel):
    email: str
    password: str

DATASETS_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(DATASETS_DIR, exist_ok=True)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "app_name": "Autonomous AI Data Analyst",
        "llm_provider": "OpenRouter / OpenAI API",
        "version": "1.0.0"
    }

# 1. USER AUTHENTICATION ENDPOINTS
@app.post("/api/auth/register")
def register_user(req: UserRegisterRequest):
    existing = repo.get_user_by_email(req.email.lower().strip())
    if existing:
        raise HTTPException(status_code=400, detail="Email is already registered.")
    
    user_id = str(uuid.uuid4())
    pass_hash = hash_password(req.password)
    user = repo.create_user(user_id, req.email.lower().strip(), req.full_name.strip(), pass_hash)
    
    token = base64.b64encode(f"{user_id}:{req.email}".encode("utf-8")).decode("utf-8")
    return {
        "token": token,
        "user": {
            "user_id": user["user_id"],
            "email": user["email"],
            "full_name": user["full_name"]
        }
    }

@app.post("/api/auth/login")
def login_user(req: UserLoginRequest):
    user = repo.get_user_by_email(req.email.lower().strip())
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    
    if user["password_hash"] != hash_password(req.password):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    
    token = base64.b64encode(f"{user['user_id']}:{user['email']}".encode("utf-8")).decode("utf-8")
    return {
        "token": token,
        "user": {
            "user_id": user["user_id"],
            "email": user["email"],
            "full_name": user["full_name"]
        }
    }

# 2. AI PROMPT ENHANCER ENDPOINT
@app.post("/api/enhance-prompt")
def enhance_prompt(req: PromptEnhanceRequest):
    q = req.question.strip()
    if not q:
        return {"enhanced_prompt": q}
    
    enhanced = (
        f"Perform a deep analytical decomposition to answer: '{q}'.\n\n"
        f"1. Segment & Trend Breakdown: Decompose key metric variations across time, categories, and geographic cohorts.\n"
        f"2. Statistical Driver & Correlation Analysis: Identify key feature correlations, skewness, and statistical drivers.\n"
        f"3. Outlier & Anomaly Detection: Detect abnormal data spikes, dips, or pattern breaks using IQR and Isolation Forest.\n"
        f"4. Predictive & Counterfactual Modeling: Evaluate feature importances and scenario impacts.\n"
        f"5. Strategic Recommendations: Formulate 3 validated, data-backed business action items with risk mitigation strategies."
    )
    return {"enhanced_prompt": enhanced, "original_question": q}

# 3. SQL WAREHOUSE / DUCKDB CONNECTOR ENDPOINT
@app.post("/api/datasets/sql-connect")
def sql_connect(req: SQLConnectRequest):
    db_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "database.sqlite")
    
    try:
        if req.query and req.query.strip():
            sql_query = req.query.strip()
        elif req.table_name:
            sql_query = f"SELECT * FROM {req.table_name}"
        else:
            sql_query = "SELECT * FROM sessions"

        import sqlite3
        conn = sqlite3.connect(db_file)
        df = pd.read_sql_query(sql_query, conn)
        conn.close()

        filename = f"sql_query_{uuid.uuid4().hex[:6]}.csv"
        file_path = os.path.join(DATASETS_DIR, filename)
        df.to_csv(file_path, index=False)

        profile = DatasetService.profile_file(file_path)
        session_id = req.session_id or str(uuid.uuid4())
        
        if not repo.get_session(session_id):
            repo.create_session(session_id, f"SQL Query: {filename}", filename)

        dataset_id = str(uuid.uuid4())
        repo.save_dataset_meta(
            dataset_id=dataset_id,
            session_id=session_id,
            filename=filename,
            file_path=file_path,
            row_count=profile["rows"],
            col_count=profile["cols"],
            schema=profile,
            summary=profile
        )

        return {
            "session_id": session_id,
            "dataset_id": dataset_id,
            "filename": filename,
            "file_path": file_path,
            "profile": profile
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"SQL Query Execution Error: {str(e)}")

@app.get("/api/sessions")
def get_sessions():
    return repo.get_all_sessions()

@app.post("/api/sessions")
def create_session(req: SessionCreateRequest):
    session_id = str(uuid.uuid4())
    session = repo.create_session(session_id, req.title, req.dataset_name)
    return session

@app.post("/api/datasets/sample")
def load_sample_dataset(type: str = "sales"):
    file_path = DatasetService.create_sample_dataset(type)
    profile = DatasetService.profile_file(file_path)
    session_id = str(uuid.uuid4())
    repo.create_session(session_id, f"Sample Dataset ({type.capitalize()})", os.path.basename(file_path))
    
    dataset_id = str(uuid.uuid4())
    repo.save_dataset_meta(
        dataset_id=dataset_id,
        session_id=session_id,
        filename=os.path.basename(file_path),
        file_path=file_path,
        row_count=profile["rows"],
        col_count=profile["cols"],
        schema=profile,
        summary=profile
    )
    
    return {
        "session_id": session_id,
        "dataset_id": dataset_id,
        "filename": os.path.basename(file_path),
        "file_path": file_path,
        "profile": profile
    }

@app.post("/api/datasets/upload")
async def upload_dataset(file: UploadFile = File(...), session_id: Optional[str] = None):
    filename = file.filename
    file_path = os.path.join(DATASETS_DIR, f"{uuid.uuid4().hex[:8]}_{filename}")
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    profile = DatasetService.profile_file(file_path)

    if not session_id:
        session_id = str(uuid.uuid4())
        repo.create_session(session_id, f"Analysis: {file.filename}", file.filename)

    dataset_id = str(uuid.uuid4())
    repo.save_dataset_meta(
        dataset_id=dataset_id,
        session_id=session_id,
        filename=file.filename,
        file_path=file_path,
        row_count=profile["rows"],
        col_count=profile["cols"],
        schema=profile,
        summary=profile
    )

    return {
        "session_id": session_id,
        "dataset_id": dataset_id,
        "filename": file.filename,
        "file_path": file_path,
        "profile": profile
    }

@app.get("/api/datasets/{session_id}")
def get_dataset(session_id: str):
    meta = repo.get_dataset_meta(session_id)
    if not meta:
        raise HTTPException(status_code=404, detail="Dataset not found for session.")
    return meta

@app.get("/api/datasets/{session_id}/rows")
def get_dataset_rows(session_id: str, limit: int = 5000, offset: int = 0):
    meta = repo.get_dataset_meta(session_id)
    file_path = None
    if meta:
        file_path = meta.get("file_path")

    if not file_path or not os.path.exists(file_path):
        uploads = [os.path.join(DATASETS_DIR, f) for f in os.listdir(DATASETS_DIR) if f.endswith(('.csv', '.parquet', '.xlsx', '.xls'))]
        if uploads:
            file_path = max(uploads, key=os.path.getmtime)
        else:
            file_path = DatasetService.create_sample_dataset("sales")

    df = DatasetService.read_csv_smart(file_path)
    total_rows = len(df)
    total_cols = len(df.columns)

    sliced = df.iloc[offset:offset+limit].replace({np.nan: None})
    records = sliced.to_dict(orient="records")

    return {
        "filename": os.path.basename(file_path),
        "total_rows": total_rows,
        "total_cols": total_cols,
        "columns": df.columns.tolist(),
        "offset": offset,
        "limit": limit,
        "rows": records
    }

@app.post("/api/analyze/stream")
async def analyze_stream(req: AnalyzeQueryRequest):
    file_path = None
    profile = None

    if req.dataset_path and os.path.exists(req.dataset_path):
        file_path = req.dataset_path
        try:
            profile = DatasetService.profile_file(file_path)
        except Exception:
            profile = None

    if not file_path:
        meta = repo.get_dataset_meta(req.session_id)
        if meta:
            file_path = meta["file_path"]
            profile = meta["summary"]

    if not file_path:
        file_path = DatasetService.create_sample_dataset("sales")
        profile = DatasetService.profile_file(file_path)

    return StreamingResponse(
        DataAnalystGraphRunner.run_analysis_stream(
            session_id=req.session_id,
            question=req.question,
            dataset_path=file_path,
            dataset_info=profile
        ),
        media_type="text/event-stream"
    )

@app.post("/api/re-execute-code")
def re_execute_code(req: CodeExecutionRequest):
    file_path = req.dataset_path
    if not file_path:
        meta = repo.get_dataset_meta(req.session_id)
        if meta:
            file_path = meta["file_path"]
        else:
            file_path = DatasetService.create_sample_dataset("sales")

    exec_res = SandboxExecutor.execute_code(req.code, dataset_path=file_path)
    
    exec_id = repo.save_code_execution(
        session_id=req.session_id,
        agent_name="Interactive Code Workspace",
        code=req.code,
        stdout=exec_res.get("stdout", ""),
        stderr=exec_res.get("stderr", ""),
        plots=exec_res.get("plots", []),
        status=exec_res.get("status", "success")
    )
    
    exec_res["execution_id"] = exec_id
    return exec_res

@app.post("/api/simulate-scenario")
def simulate_scenario(req: ScenarioSimulationRequest):
    file_path = req.dataset_path
    if not file_path or not os.path.exists(file_path):
        meta = repo.get_dataset_meta(req.session_id)
        if meta:
            file_path = meta.get("file_path")
        else:
            uploads = [os.path.join(DATASETS_DIR, f) for f in os.listdir(DATASETS_DIR) if f.endswith(('.csv', '.parquet', '.xlsx'))]
            file_path = max(uploads, key=os.path.getmtime) if uploads else DatasetService.create_sample_dataset("sales")

    simulation_code = f"""# What-If Counterfactual Scenario Simulator
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

file_path = {repr(file_path)}
df = pd.read_csv(file_path, comment='#')
df.columns = [str(c).strip().lstrip('#').strip() for c in df.columns]

# Coerce numeric
for col in df.columns:
    if df[col].dtype == 'object':
        clean_s = df[col].astype(str).str.replace(r'[\$,%]', '', regex=True).str.replace(',', '', regex=False)
        num = pd.to_numeric(clean_s, errors='coerce')
        if num.dropna().count() > 0 and (num.dropna().count() / len(df)) >= 0.5:
            df[col] = num

numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
matched = [c for c in numeric_cols if any(k in c.lower() for k in ['close', 'price', 'revenue', 'sales', 'open', 'val', 'aapl', 'ibm', 'msft'])]
target_metric = matched[0] if matched else (numeric_cols[0] if numeric_cols else "")

if target_metric and target_metric in df.columns:
    baseline_series = df[target_metric].dropna()
    baseline_total = float(baseline_series.sum())
    baseline_mean = float(baseline_series.mean())
    
    # Calculate simulation multipliers
    p_multiplier = 1.0 + ({req.price_shift_pct} / 100.0)
    v_multiplier = 1.0 + ({req.volume_shift_pct} / 100.0)
    d_multiplier = 1.0 - ({req.discount_shift_pct} / 100.0)
    s_multiplier = 1.0 - ({req.market_shock_pct} / 100.0)
    
    combined_factor = p_multiplier * v_multiplier * d_multiplier * s_multiplier
    simulated_series = baseline_series * combined_factor
    
    simulated_total = float(simulated_series.sum())
    simulated_mean = float(simulated_series.mean())
    pct_impact = float(((simulated_total - baseline_total) / baseline_total) * 100.0) if baseline_total != 0 else 0.0
    
    print(f"=== WHAT-IF COUNTERFACTUAL SCENARIO RESULTS ===")
    print(f"Target Metric: '{{target_metric}}'")
    print(f"Baseline Aggregate Sum: {{baseline_total:,.2f}}")
    print(f"Simulated Aggregate Sum: {{simulated_total:,.2f}}")
    print(f"Net Projected Impact (%): {{pct_impact:+.2f}}%")
    print(f"Baseline Mean: {{baseline_mean:,.2f}} | Simulated Mean: {{simulated_mean:,.2f}}")
    
    # Plot Baseline vs Scenario
    sns.set_theme(style="darkgrid")
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(baseline_series.values, label=f"Baseline {{target_metric}}", color="#6366f1", linewidth=2)
    ax.plot(simulated_series.values, label=f"Simulated {{target_metric}} ({{pct_impact:+.1f}}%)", color="#10b981", linestyle="--", linewidth=2)
    ax.fill_between(range(len(baseline_series)), baseline_series.values, simulated_series.values, color="#10b981", alpha=0.15)
    ax.set_title(f"Counterfactual Forecast: Baseline vs. Simulated {{target_metric}}", fontsize=13, fontweight="bold")
    ax.set_xlabel("Record Index / Time Period", fontsize=10)
    ax.set_ylabel("Metric Value", fontsize=10)
    ax.legend(loc="upper left")
    save_current_plot(f"What-If Counterfactual Forecast ({{target_metric}})")
else:
    print("No numerical metric column found for simulation.")
"""

    exec_res = SandboxExecutor.execute_code(simulation_code, dataset_path=file_path)
    return {
        "status": exec_res.get("status", "success"),
        "stdout": exec_res.get("stdout", ""),
        "stderr": exec_res.get("stderr", ""),
        "plots": exec_res.get("plots", [])
    }

@app.post("/api/export-html-report")
def export_html_report(req: ExportHTMLReportRequest):
    plots_html = ""
    for plot in req.plots:
        plots_html += f"""
        <div style="background: rgba(15, 23, 42, 0.8); border: 1px solid #334155; border-radius: 12px; padding: 16px; margin-bottom: 20px;">
            <h4 style="color: #cbd5e1; font-size: 14px; margin-top: 0;">{plot.get('title', 'Visualization')}</h4>
            <img src="data:image/png;base64,{plot.get('image_b64', '')}" style="width: 100%; max-height: 400px; object-fit: contain; border-radius: 8px;" />
        </div>
        """

    insights_html = "".join([f"<li style='margin-bottom: 8px; color: #e2e8f0;'>{ins}</li>" for ins in req.insights])
    recs_html = "".join([f"<li style='margin-bottom: 8px; color: #10b981;'>{rec}</li>" for rec in req.recommendations])

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{req.title}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; background-color: #020617; color: #f8fafc; margin: 0; padding: 40px; line-height: 1.6; }}
        .container {{ max-width: 1000px; margin: 0 auto; background: rgba(15, 23, 42, 0.6); border: 1px solid #1e293b; border-radius: 20px; padding: 40px; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5); }}
        h1 {{ font-size: 24px; color: #818cf8; border-bottom: 1px solid #334155; padding-bottom: 12px; margin-top: 0; }}
        h2 {{ font-size: 18px; color: #38bdf8; margin-top: 28px; }}
        .card {{ background: rgba(30, 41, 59, 0.5); border: 1px solid #334155; border-radius: 12px; padding: 20px; margin-bottom: 20px; }}
        pre {{ background: #090d16; padding: 16px; border-radius: 10px; overflow-x: auto; color: #a5b4fc; font-family: monospace; font-size: 12px; }}
        .badge {{ background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); padding: 4px 10px; border-radius: 6px; font-size: 12px; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="container">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <h1>🤖 {req.title}</h1>
            <span class="badge">VALIDATED ANALYTICAL REPORT</span>
        </div>

        <div class="card">
            <h2>📊 Executive Summary</h2>
            <p style="color: #cbd5e1;">{req.executive_summary}</p>
        </div>

        <div class="card">
            <h2>💡 Core Analytical Insights</h2>
            <ul>{insights_html}</ul>
        </div>

        <div class="card">
            <h2>🎯 Strategic Business Actions</h2>
            <ul>{recs_html}</ul>
        </div>

        {f'<div class="card"><h2>📈 Visual Graphs & Charts</h2>{plots_html}</div>' if plots_html else ''}

        {f'<div class="card"><h2>⚙️ Technical Appendix & Metrics</h2><pre>{req.technical_appendix}</pre></div>' if req.technical_appendix else ''}
    </div>
</body>
</html>
"""
    return HTMLResponse(content=html_content)

@app.get("/api/session/{session_id}/history")
def get_session_history(session_id: str):
    runs = repo.get_agent_runs(session_id)
    code_execs = repo.get_code_executions(session_id)
    dataset_meta = repo.get_dataset_meta(session_id)
    return {
        "session_id": session_id,
        "runs": runs,
        "code_executions": code_execs,
        "dataset_meta": dataset_meta
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
