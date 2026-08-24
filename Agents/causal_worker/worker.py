"""
Specialist Worker 5: Driver & Regression Worker
Performs statistical driver evaluation, linear regression sensitivity, and relationship modeling.
"""
from typing import Dict, Any
from Agents.state import AnalysisState
from backend.services.sandbox_executor import SandboxExecutor

class CausalWorker:
    """Specialist worker for driver identification & linear regression analysis."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        dataset_path = state.get("dataset_path", "")
        
        python_code = f"""# Relationship & Driver Analysis (Linear Regression)
import pandas as pd
import numpy as np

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

# Auto-coerce numeric strings (e.g., "54,360" or "$120.50")
for col in df.columns:
    if df[col].dtype == 'object':
        clean_s = df[col].astype(str).str.replace(r'[^\d.-]', '', regex=True)
        num_converted = pd.to_numeric(clean_s, errors='coerce')
        if num_converted.dropna().count() > 0 and (num_converted.dropna().count() / len(df)) >= 0.5:
            df[col] = num_converted

numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

if len(numeric_cols) >= 2:
    target_col = numeric_cols[0]
    treatment_col = numeric_cols[1]
    
    corr_val = df[target_col].corr(df[treatment_col])
    
    from sklearn.linear_model import LinearRegression
    X = df[[treatment_col]].dropna()
    y = df.loc[X.index, target_col]
    
    if len(X) > 10:
        reg = LinearRegression().fit(X, y)
        coef = reg.coef_[0]
        r2 = reg.score(X, y)
        print(f"=== DRIVER & REGRESSION ANALYSIS ===")
        print(f"Relationship: '{{treatment_col}}' vs '{{target_col}}'")
        print(f"Correlation Coefficient: {{corr_val:.4f}}")
        print(f"Estimated Linear Sensitivity (Slope Coefficient): {{coef:.4f}}")
        print(f"Linear Model R2 Score: {{r2:.4f}}")
        print(f"Interpretation: A 1-unit increase in '{{treatment_col}}' is associated with a {{coef:.4f}} unit change in '{{target_col}}'.")
else:
    print("Insufficient numerical features to establish regression driver model.")
"""
        
        exec_res = SandboxExecutor.execute_code(python_code, dataset_path=dataset_path)
        
        results = state.get("results", {})
        results["causal_worker"] = {
            "output": exec_res.get("stdout", ""),
            "status": exec_res.get("status", "success")
        }
        
        code_blocks = state.get("code_blocks", [])
        code_blocks.append({
            "agent": "Driver & Regression Worker",
            "title": "Relationship & Linear Regression Analysis Script",
            "code": python_code,
            "stdout": exec_res.get("stdout", ""),
            "stderr": exec_res.get("stderr", ""),
            "status": exec_res.get("status", "success"),
            "plots": exec_res.get("plots", [])
        })
        
        log_entry = {
            "agent": "Driver & Regression Worker",
            "step": 10,
            "status": "completed",
            "message": "Evaluated linear regression driver sensitivity and correlation metrics."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["results"] = results
        state["code_blocks"] = code_blocks
        state["logs"] = logs
        return state

causal_worker = CausalWorker()
