"""
Core Data Quality & Preparation Agent
Inspects data hygiene, missingness, duplicates, outliers, and generates python cleaning code.
"""
from typing import Dict, Any
from Agents.state import AnalysisState
from backend.services.sandbox_executor import SandboxExecutor

class DataQualityAgent:
    """Evaluates data quality and runs python cleaning script if needed."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        dataset_info = state.get("dataset_info", {})
        dataset_path = state.get("dataset_path", "")
        
        missing_count = dataset_info.get("total_missing_values", 0)
        duplicates = dataset_info.get("duplicate_rows", 0)
        columns = dataset_info.get("columns", [])
        
        cols_with_missing = [c["name"] for c in columns if c.get("missing_count", 0) > 0]
        
        cleaning_code = f"""# Data Quality & Cleaning Script
import pandas as pd
import numpy as np
import os
import re

file_path = {repr(dataset_path)}

# 1. Smart CSV Load with Comment & Metadata Preamble Handling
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

initial_shape = df.shape

# 2. Remove duplicate rows if any
df_cleaned = df.drop_duplicates()
dupes_removed = initial_shape[0] - df_cleaned.shape[0]

# 3. Convert currency & comma strings to numeric
for col in df_cleaned.columns:
    if df_cleaned[col].dtype == 'object':
        clean_s = df_cleaned[col].astype(str).str.replace(r'[\$,%]', '', regex=True).str.replace(',', '', regex=False)
        num_converted = pd.to_numeric(clean_s, errors='coerce')
        if num_converted.dropna().count() > 0 and (num_converted.dropna().count() / len(df_cleaned)) >= 0.5:
            df_cleaned[col] = num_converted

# 4. Impute missing values for numeric columns with median, categorical with mode
for col in df_cleaned.select_dtypes(include=[np.number]).columns:
    if df_cleaned[col].isnull().sum() > 0:
        median_val = df_cleaned[col].median()
        df_cleaned[col] = df_cleaned[col].fillna(median_val)

for col in df_cleaned.select_dtypes(include=['object', 'category']).columns:
    if df_cleaned[col].isnull().sum() > 0:
        mode_val = df_cleaned[col].mode()[0] if not df_cleaned[col].mode().empty else "Unknown"
        df_cleaned[col] = df_cleaned[col].fillna(mode_val)

print(f"Initial Shape: {{initial_shape}}")
print(f"Cleaned Shape: {{df_cleaned.shape}}")
print(f"Duplicates Removed: {{dupes_removed}}")
print(f"Remaining Missing Values: {{df_cleaned.isnull().sum().sum()}}")
print(f"Cleaned Numeric Columns: {{df_cleaned.select_dtypes(include=[np.number]).columns.tolist()}}")
"""
        
        exec_res = SandboxExecutor.execute_code(cleaning_code, dataset_path=dataset_path)
        
        quality_report = {
            "initial_missing_total": missing_count,
            "columns_with_missing": cols_with_missing,
            "duplicate_rows": duplicates,
            "cleaning_executed": True,
            "cleaning_output": exec_res.get("stdout", ""),
            "quality_status": "Cleaned & Validated" if exec_res.get("status") == "success" else "Quality Warning"
        }
        
        code_blocks = state.get("code_blocks", [])
        code_blocks.append({
            "agent": "Data Quality & Prep",
            "title": "Data Hygiene & Imputation Script",
            "code": cleaning_code,
            "stdout": exec_res.get("stdout", ""),
            "stderr": exec_res.get("stderr", ""),
            "status": exec_res.get("status", "success"),
            "plots": exec_res.get("plots", [])
        })
        
        log_entry = {
            "agent": "Data Quality & Prep",
            "step": 4,
            "status": "completed",
            "message": f"Data quality check complete. Missing columns: {len(cols_with_missing)}, Duplicates: {duplicates}."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["data_quality_report"] = quality_report
        state["code_blocks"] = code_blocks
        state["current_step"] = "data_quality"
        state["logs"] = logs
        return state

data_quality_agent = DataQualityAgent()
