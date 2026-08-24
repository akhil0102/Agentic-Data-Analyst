"""
Specialist Worker 4: Anomaly Detection Worker
Detects outliers and abnormal data behavior using Isolation Forest and IQR.
"""
from typing import Dict, Any
from Agents.state import AnalysisState
from backend.services.sandbox_executor import SandboxExecutor

class AnomalyWorker:
    """Specialist worker for outlier & anomaly detection."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        dataset_path = state.get("dataset_path", "")
        
        python_code = f"""# Anomaly & Outlier Detection
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

file_path = {repr(dataset_path)}

# Smart CSV Loading
if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
    df = pd.read_excel(file_path)
elif file_path.endswith('.parquet'):
    df = pd.read_parquet(file_path)
else:
    try:
        df = pd.read_csv(file_path, comment='#', thousands=',')
        if df.shape[1] <= 1:
            df = None
    except Exception:
        df = None

    if df is None or df.shape[1] <= 1:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        skip_rows = 0
        for idx, line in enumerate(lines[:30]):
            stripped = line.strip()
            if stripped.startswith('#') or stripped.startswith('//') or 'Data source:' in stripped or not stripped:
                skip_rows = idx + 1
            elif ',' in stripped or '\t' in stripped or ';' in stripped:
                break
        df = pd.read_csv(file_path, skiprows=skip_rows, comment='#', thousands=',')

df.columns = [str(c).strip().lstrip('#').strip() for c in df.columns]
df = df.loc[:, ~df.columns.str.contains('^Unnamed|^#|Data source:', case=False)]

# Auto-coerce numeric strings
for col in df.columns:
    if df[col].dtype == 'object':
        clean_s = df[col].astype(str).str.replace(r'[\$,%]', '', regex=True).str.replace(',', '', regex=False)
        num_converted = pd.to_numeric(clean_s, errors='coerce')
        if num_converted.dropna().count() > 0 and (num_converted.dropna().count() / len(df)) >= 0.5:
            df[col] = num_converted

numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
df_num = df[numeric_cols].dropna() if numeric_cols else pd.DataFrame()

if len(df_num.columns) > 0 and len(df_num) >= 20:
    iso = IsolationForest(contamination=0.05, random_state=42)
    df_num['anomaly_score'] = iso.fit_predict(df_num)
    anomalies = df_num[df_num['anomaly_score'] == -1]
    
    print(f"Total Rows Evaluated: {{len(df_num)}}")
    print(f"Anomalies Detected: {{len(anomalies)}} ({{len(anomalies)/len(df_num)*100:.1f}}%)")
    
    if len(anomalies) > 0:
        print("\\n--- Sample Anomaly Records ---")
        print(anomalies.drop(columns=['anomaly_score']).head(5))
else:
    print("Insufficient numeric data for anomaly detection.")
"""
        
        exec_res = SandboxExecutor.execute_code(python_code, dataset_path=dataset_path)
        
        results = state.get("results", {})
        results["anomaly_worker"] = {
            "output": exec_res.get("stdout", ""),
            "status": exec_res.get("status", "success")
        }
        
        code_blocks = state.get("code_blocks", [])
        code_blocks.append({
            "agent": "Anomaly Detection Worker",
            "title": "Isolation Forest Anomaly Script",
            "code": python_code,
            "stdout": exec_res.get("stdout", ""),
            "stderr": exec_res.get("stderr", ""),
            "status": exec_res.get("status", "success"),
            "plots": exec_res.get("plots", [])
        })
        
        log_entry = {
            "agent": "Anomaly Worker",
            "step": 8,
            "status": "completed",
            "message": "Isolation Forest anomaly detection completed."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["results"] = results
        state["code_blocks"] = code_blocks
        state["logs"] = logs
        return state

anomaly_worker = AnomalyWorker()
