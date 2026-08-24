# 🤖 Autonomous AI Data Analyst Platform

> **An Agentic Analytics & Code-Based Data Science Platform built with LangGraph, FastAPI, SQLite, and React.**

The **Autonomous AI Data Analyst Platform** is designed specifically for code-based data analysts, data scientists, and business intelligence engineers. It implements a **Supervisor-Worker Multi-Agent Architecture** with **8 Core Agents** and **7 Dynamic Specialist Workers**, offering full transparency into AI-generated Python code, interactive execution sandboxing, data schema profiling, and reproducible Jupyter Notebook exports.

---

## 🌟 Key Features for Code-Based Data Analysts

* 📊 **Interactive Agent Execution DAG**: Watch real-time multi-agent graph execution (Orchestrator $\rightarrow$ Business Analyst $\rightarrow$ Data Intelligence $\rightarrow$ Data Quality $\rightarrow$ Planner $\rightarrow$ Parallel Analytics Workers $\rightarrow$ Validator $\rightarrow$ Report Worker).
* 🐍 **Python Subprocess Execution Sandbox**: Inspect, edit, and re-execute agent-generated Python (`pandas`, `numpy`, `scikit-learn`, `statsmodels`, `seaborn`) code directly in the browser with live stdout/stderr terminal output and base64 rendered Matplotlib/Seaborn plots.
* 🔍 **Dataset Profiler & Schema Inspector**: Automated statistical profiling, column data type classification, missing value imputation tracking, outlier candidates, and head preview table.
* 📓 **Jupyter Notebook Exporter**: Download full multi-agent analysis sessions as executable `.ipynb` notebooks or technical markdown reports.
* 💾 **SQLite Checkpoint & State Persistence**: Full graph state tracking, session audit logging, and code execution history saved in an embedded SQLite database.
* ⚡ **Server-Sent Events (SSE) Real-Time Streaming**: Real-time event streaming powered by FastAPI and React.

---

## 🏛️ System Architecture & 15-Agent Stack

The platform separates responsibilities into **8 Core Agents** that always govern the lifecycle and **7 Dynamic Specialist Workers** that are activated only when the dataset and business question require them:

```text
                               ┌──────────────────────┐
                               │     USER + DATASET   │
                               │ "Why did sales drop?"│
                               └──────────┬───────────┘
                                          │
                                          ▼
                               ┌──────────────────────┐
                               │ 1. ORCHESTRATOR      │
                               └──────────┬───────────┘
                                          │
                                          ▼
                               ┌──────────────────────┐
                               │ 2. BUSINESS ANALYST  │
                               └──────────┬───────────┘
                                          │
                                          ▼
                               ┌──────────────────────┐
                               │ 3. DATA INTELLIGENCE │
                               └──────────┬───────────┘
                                          │
                                          ▼
                               ┌──────────────────────┐
                               │ 4. DATA QUALITY & PREP│
                               └──────────┬───────────┘
                                          │
                                          ▼
                               ┌──────────────────────┐
                               │ 5. ANALYSIS PLANNER  │
                               └──────────┬───────────┘
                                          │
             ┌────────────────────────────┼────────────────────────────┐
             │                            │                            │
             ▼                            ▼                            ▼
      ┌──────────────┐             ┌──────────────┐             ┌──────────────┐
      │ 6. STATS/EDA │             │ SPECIALIST   │             │ VISUALIZATION│
      │   ANALYST    │             │ ROUTER       │             │   WORKER     │
      └──────┬───────┘             └──────┬───────┘             └──────┬───────┘
             │                            │                            │
             │           ┌────────┬───────┼────────┬────────┐          │
             │           ▼        ▼       ▼        ▼        ▼          │
             │        ┌─────┐  ┌─────┐ ┌─────┐  ┌─────┐  ┌─────┐       │
             │        │ ML  │  │TIME │ │CLUST│  │ANOM │  │CAUS │       │
             │        │WORK │  │SERI │ │ERING│  │ AL  │  │ AL  │       │
             │        └──┬──┘  └──┬──┘ └──┬──┘  └──┬──┘  └──┬──┘       │
             │           │        │       │        │        │          │
             └───────────┴────────┴───────┼────────┴────────┴──────────┘
                                          │
                                          ▼
                               ┌──────────────────────┐
                               │ 7. INSIGHT & ACTION  │
                               └──────────┬───────────┘
                                          │
                                          ▼
                               ┌──────────────────────┐
                               │ 8. CRITIC / VALIDATOR│
                               └──────────┬───────────┘
                                          │
                                     ┌────┴────┐
                                   PASS       FAIL (Retry Loop)
                                     │         │
                                     ▼         └──────► Re-Plan
                               ┌──────────────┐
                               │ REPORT WORKER│
                               └──────────────┘
```

### Core Agents (`Agents/`)
1. **Orchestrator** ([Agents/orchestrator/agent.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/orchestrator/agent.py)): Manages high-level workflow state and stage transitions.
2. **Business Analyst** ([Agents/business_analyst/agent.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/business_analyst/agent.py)): Translates raw business queries into structured KPIs, problem statements, and analytical goals.
3. **Data Intelligence** ([Agents/data_intelligence/agent.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/data_intelligence/agent.py)): Extracts column metadata, semantics, missing values, date columns, and cardinality.
4. **Data Quality & Prep** ([Agents/data_quality/agent.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/data_quality/agent.py)): Checks data hygiene, handles duplicates, and executes python cleaning scripts.
5. **Analysis Planner** ([Agents/analysis_planner/agent.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/analysis_planner/agent.py)): Determines the optimal analytical strategy and dynamically selects specialist workers.
6. **Statistical & EDA Analyst** ([Agents/stats_eda/agent.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/stats_eda/agent.py)): Executes summary statistics, skewness, correlation matrices, and distribution tests.
7. **Advanced Router** ([Agents/advanced_router/agent.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/advanced_router/agent.py)): Dispatches parallel execution to activated specialist workers.
8. **Insight & Recommendation** ([Agents/insight_recommendation/agent.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/insight_recommendation/agent.py)): Synthesizes data findings into executive insights and strategic business actions.
9. **Critic / Validator** ([Agents/validator/agent.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/validator/agent.py)): Performs quality control, checks code output correctness, and triggers evaluator-optimizer retry loops if needed.

### Dynamic Specialist Workers
1. **ML Worker** ([Agents/ml_worker/worker.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/ml_worker/worker.py)): Classification, regression, and feature importance extraction.
2. **Time Series Worker** ([Agents/time_series_worker/worker.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/time_series_worker/worker.py)): Resampling, trends, seasonality, and moving average forecasting.
3. **Clustering Worker** ([Agents/clustering_worker/worker.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/clustering_worker/worker.py)): K-Means segmentation, PCA, and silhouette score evaluation.
4. **Anomaly Worker** ([Agents/anomaly_worker/worker.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/anomaly_worker/worker.py)): Isolation Forest and IQR outlier detection.
5. **Causal Worker** ([Agents/causal_worker/worker.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/causal_worker/worker.py)): Statistical causal impact sensitivity and driver coefficients.
6. **Visualization Worker** ([Agents/visualization_worker/worker.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/visualization_worker/worker.py)): Renders publication-grade Seaborn and Matplotlib figures.
7. **Report Worker** ([Agents/report_worker/worker.py](file:///c:/Users/akhil/Downloads/Data%20Agents/Agents/report_worker/worker.py)): Generates final Executive Summaries, Technical Appendices, and `.ipynb` Jupyter Notebooks.

---

## 📁 Directory Structure Overview

```text
Data Agents/
├── .env                        # OpenRouter & LLM API Key Configuration
├── database/                   # SQLite database component
│   ├── connection.py           # SQLite connection pool
│   ├── models.py               # Table definitions (sessions, datasets, agent_runs, code_executions)
│   ├── repository.py           # Data access layer
│   └── database.sqlite         # Embedded SQLite database file
├── backend/                    # FastAPI server & python sandbox runtime
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Server configuration & .env loader
│   ├── schemas.py              # Pydantic request & response schemas
│   └── services/
│       ├── dataset_service.py  # Dataset upload, profiling & sample dataset generator
│       ├── sandbox_executor.py # Isolated Python code execution sandbox
│       └── graph_service.py    # LangGraph pipeline runner & SSE event streamer
├── Agents/                     # Dedicated folder for EACH agent
│   ├── state.py                # Shared AnalysisState definition
│   ├── orchestrator/           # Core Agent 1
│   ├── business_analyst/       # Core Agent 2
│   ├── data_intelligence/      # Core Agent 3
│   ├── data_quality/           # Core Data Quality
│   ├── analysis_planner/       # Core Agent 4
│   ├── stats_eda/              # Core Agent 5
│   ├── advanced_router/        # Core Agent 6
│   ├── insight_recommendation/ # Core Agent 7
│   ├── validator/              # Core Agent 8
│   ├── ml_worker/              # Specialist 1
│   ├── time_series_worker/     # Specialist 2
│   ├── clustering_worker/      # Specialist 3
│   ├── anomaly_worker/         # Specialist 4
│   ├── causal_worker/          # Specialist 5
│   ├── visualization_worker/   # Specialist 6
│   └── report_worker/          # Specialist 7
├── frontend/                   # React + Vite Code-Based Data Analyst UI
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── App.jsx             # Main container & SSE stream listener
│       ├── components/
│       │   ├── Header.jsx      # Navigation bar & tab bar
│       │   ├── DatasetUpload.jsx # Drag-and-drop CSV uploader & sample loader
│       │   ├── DataProfiler.jsx  # Schema & statistical metric inspector
│       │   ├── AgentDAGViewer.jsx# Live real-time multi-agent execution DAG
│       │   ├── CodeSandboxView.jsx # Interactive Python code workspace & plot viewer
│       │   └── ReportViewer.jsx  # Executive report reader & .ipynb exporter
│       └── styles/
│           └── index.css       # Custom glassmorphism UI styles
├── start.bat                   # Double-click Windows launcher
└── run.ps1                     # PowerShell launcher script
```

---

## 🔌 API Endpoints Documentation

| Method | Endpoint | Description | Payload / Query Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Health check endpoint | N/A |
| `GET` | `/api/sessions` | List all historical analysis sessions | N/A |
| `POST` | `/api/sessions` | Create a new session | `{"title": "...", "dataset_name": "..."}` |
| `POST` | `/api/datasets/sample` | Load instant preset dataset | `type=sales` or `type=churn` |
| `POST` | `/api/datasets/upload` | Upload custom CSV/Excel/Parquet file | Multipart `File` |
| `GET` | `/api/datasets/{session_id}` | Fetch dataset metadata & summary | `session_id` |
| `POST` | `/api/analyze/stream` | Stream multi-agent analysis execution | `{"session_id": "...", "question": "..."}` |
| `POST` | `/api/re-execute-code` | Re-execute Python script in sandbox | `{"session_id": "...", "code": "..."}` |
| `GET` | `/api/session/{session_id}/history` | Fetch complete run & code execution logs | `session_id` |

---

## 🚀 How to Run the Application

### Option 1: Double-Click Launcher (Windows)
Run the pre-built `start.bat` script in PowerShell:
```powershell
.\start.bat
```
Or in Command Prompt:
```cmd
start.bat
```

### Option 2: Running in Two Terminals

#### Terminal 1 — Start FastAPI Backend:
```powershell
cd "c:\Users\akhil\Downloads\Data Agents"
.\venv\Scripts\python.exe backend/main.py
```
* **Backend API**: `http://127.0.0.1:8000`
* **Interactive OpenAPI Docs**: `http://127.0.0.1:8000/docs`

#### Terminal 2 — Start React Frontend:
```powershell
cd "c:\Users\akhil\Downloads\Data Agents\frontend"
npm run dev
```
* **Frontend UI**: `http://localhost:3000`

---

## 🔑 Environment Configuration (`.env`)

API keys are configured in [.env](file:///c:/Users/akhil/Downloads/Data%20Agents/.env):
```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_BASE=https://openrouter.ai/api/v1
PORT=8000
HOST=127.0.0.1
```

---

## 🧪 Verification & Testing

To run the full automated platform integration test suite:
```powershell
cd "c:\Users\akhil\Downloads\Data Agents"
.\venv\Scripts\python.exe "C:\Users\akhil\.gemini\antigravity-ide\brain\654d30f5-0988-4c2e-b4c9-d07a563752d2\scratch\verify_platform.py"
```
Output:
```text
=== 1. Testing Database & Repository ===
Session Created: {'session_id': '...', 'title': 'Test Analysis', 'status': 'active'}

=== 2. Testing Sample Dataset Generation & Profiler ===
Dataset Profiled: 500 rows x 7 cols (4 numeric, 1 categorical)

=== 3. Testing Python Sandbox Execution ===
Sandbox Status: success
Plots Captured: 1

=== 4. Testing End-to-End Multi-Agent SSE Stream ===
Multi-Agent Workflow Execution Complete! Streamed 30 events.
ALL VERIFICATION CHECKS PASSED PERFECTLY!
```
