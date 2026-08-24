"""
Core Agent 5: Statistical & EDA Analyst Agent
Generates and executes Python code for summary statistics, distributions, correlations, variance, mode, kurtosis, range, and hypothesis tests.
"""
from typing import Dict, Any
from Agents.state import AnalysisState
from backend.services.sandbox_executor import SandboxExecutor

class StatsEDAAgent:
    """Executes core statistical and exploratory analysis."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        dataset_path = state.get("dataset_path", "")
        dataset_info = state.get("dataset_info", {})
        
        python_code = f"""# Statistical & EDA Analysis
import pandas as pd
import numpy as np
from scipy import stats as scipy_stats

file_path = {repr(dataset_path)}

# Smart CSV Loading & Cleaning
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
categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

print("=== 1. SUMMARY STATISTICS (Mean, Median, Mode, Std, Var, Range, Skew, Kurtosis) ===")
if numeric_cols:
    summary_list = []
    for col in numeric_cols:
        s = df[col].dropna()
        mode_val = s.mode().iloc[0] if len(s.mode()) > 0 else np.nan
        summary_list.append({{
            'column': col,
            'mean': s.mean(),
            'median': s.median(),
            'mode': mode_val,
            'std': s.std(),
            'variance': s.var(),
            'range': s.max() - s.min(),
            'iqr': s.quantile(0.75) - s.quantile(0.25),
            'skewness': s.skew(),
            'kurtosis': s.kurtosis()
        }})
    stats_df = pd.DataFrame(summary_list).set_index('column')
    print(stats_df[['mean', 'median', 'mode', 'std', 'variance', 'range', 'skewness', 'kurtosis']])
else:
    print("No numeric columns detected for summary statistics.")

print("\\n=== 2. CORRELATION & HYPOTHESIS TESTING ===")
if len(numeric_cols) >= 2:
    corr = df[numeric_cols].corr()
    print("Top Pairwise Correlations with P-Values:")
    tested_pairs = []
    for i in range(len(numeric_cols)):
        for j in range(i + 1, len(numeric_cols)):
            c1, c2 = numeric_cols[i], numeric_cols[j]
            valid_df = df[[c1, c2]].dropna()
            if len(valid_df) > 5:
                r_val, p_val = scipy_stats.pearsonr(valid_df[c1], valid_df[c2])
                tested_pairs.append({{
                    'pair': f"{{c1}} vs {{c2}}",
                    'correlation': r_val,
                    'p_value': p_val,
                    'significant_at_05': p_val < 0.05
                }})
    hyp_df = pd.DataFrame(tested_pairs).sort_values(by='correlation', key=abs, ascending=False)
    print(hyp_df.head(6))
else:
    print("Correlation matrix requires at least 2 numeric columns.")

print("\\n=== 3. CATEGORICAL FREQUENCY DISTRIBUTIONS ===")
for col in categorical_cols[:3]:
    print(f"\\nFrequency distribution for '{{col}}':")
    val_counts = df[col].value_counts(normalize=True).head(5) * 100
    print(val_counts)
"""
        
        exec_res = SandboxExecutor.execute_code(python_code, dataset_path=dataset_path)
        
        results = state.get("results", {})
        results["stats_eda"] = {
            "output": exec_res.get("stdout", ""),
            "status": exec_res.get("status", "success")
        }
        
        code_blocks = state.get("code_blocks", [])
        code_blocks.append({
            "agent": "Statistical & EDA Analyst",
            "title": "Exploratory & Descriptive Analysis Script",
            "code": python_code,
            "stdout": exec_res.get("stdout", ""),
            "stderr": exec_res.get("stderr", ""),
            "status": exec_res.get("status", "success"),
            "plots": exec_res.get("plots", [])
        })
        
        log_entry = {
            "agent": "Stats & EDA Agent",
            "step": 5,
            "status": "completed",
            "message": "Calculated summary statistics (Mean, Median, Mode, Variance, Range, Skew, Kurtosis) and correlation hypothesis tests."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["results"] = results
        state["code_blocks"] = code_blocks
        state["logs"] = logs
        return state

stats_eda_agent = StatsEDAAgent()
