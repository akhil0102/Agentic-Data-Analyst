"""
Specialist Worker 2: Time Series Worker
Analyzes trends, seasonality, period-over-period growth rates, moving averages, time-series forecasts, and financial/allocation indicators.
"""
from typing import Dict, Any
from Agents.state import AnalysisState
from backend.services.sandbox_executor import SandboxExecutor

class TimeSeriesWorker:
    """Specialist worker for time-series, trend, allocation, and quantitative analysis."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        dataset_path = state.get("dataset_path", "")
        
        python_code = f"""# Domain-Aware Time Series & Trend Analysis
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

# Find genuine date/time column
date_col = None
for col in df.columns:
    col_l = col.lower().strip()
    if any(k in col_l for k in ['date', 'datetime', 'week', 'time', 'month', 'year']):
        try:
            parsed = pd.to_datetime(df[col].dropna().head(10), errors='coerce')
            if parsed.notnull().sum() >= 2:
                date_col = col
                break
        except Exception:
            pass

is_financial = any(any(k in c.lower() for k in ['close', 'stock', 'ticker', 'price']) for c in numeric_cols)
target_metrics = [c for c in numeric_cols if any(k in c.lower() for k in ['dose', 'allocation', 'close', 'price', 'revenue', 'sales', 'open', 'val'])]
metric_col = target_metrics[0] if target_metrics else (numeric_cols[0] if numeric_cols else "")

if date_col and date_col in df.columns:
    df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
    df = df.dropna(subset=[date_col]).sort_values(date_col)
    
    print(f"=== TIME SERIES TREND ANALYSIS (Date Column: '{{date_col}}') ===")
    print(f"Time Range: {{df[date_col].min().strftime('%Y-%m-%d')}} to {{df[date_col].max().strftime('%Y-%m-%d')}} ({{len(df)}} periods)")
    
    if metric_col and metric_col in df.columns:
        series = df[metric_col].dropna()
        
        if is_financial:
            print(f"\\n--- FINANCIAL TECHNICAL INDICATORS (Target: '{{metric_col}}') ---")
            daily_returns = series.pct_change().dropna()
            mean_ret, std_ret = daily_returns.mean(), daily_returns.std()
            sharpe = float((mean_ret / std_ret) * np.sqrt(252)) if std_ret > 0 else 0.0
            downside_std = daily_returns[daily_returns < 0].std()
            sortino = float((mean_ret / downside_std) * np.sqrt(252)) if downside_std > 0 and not pd.isna(downside_std) else 0.0
            cum_max = series.cummax()
            drawdown = (series - cum_max) / cum_max
            max_drawdown = float(drawdown.min() * 100) if len(drawdown) > 0 else 0.0
            
            print(f"Annualized Sharpe Ratio: {{sharpe:.4f}}")
            print(f"Sortino Ratio (Downside Risk): {{sortino:.4f}}")
            print(f"Maximum Drawdown (MDD): {{max_drawdown:.2f}}%")
        else:
            print(f"\\n--- ALLOCATION / VOLUME TREND ANALYSIS (Target: '{{metric_col}}') ---")
            grouped_time = df.groupby(date_col)[metric_col].sum()
            total_val = float(grouped_time.sum())
            mean_val = float(grouped_time.mean())
            pop_growth = float(grouped_time.pct_change().iloc[-1] * 100) if len(grouped_time) > 1 else 0.0
            peak_date = grouped_time.idxmax()
            peak_vol = float(grouped_time.max())
            
            print(f"Total Cumulative Volume: {{total_val:,.0f}}")
            print(f"Average Period Allocation: {{mean_val:,.2f}}")
            print(f"Latest Period-over-Period (PoP) Growth: {{pop_growth:+.2f}}%")
            print(f"Peak Allocation Period: {{peak_date.strftime('%Y-%m-%d')}} (Volume: {{peak_vol:,.0f}})")
            
            if len(grouped_time) >= 4:
                ma4 = float(grouped_time.rolling(4).mean().iloc[-1])
                print(f"4-Period Moving Average Volume: {{ma4:,.2f}}")
else:
    print("No explicit date column identified for time-series trend analysis.")
"""
        
        exec_res = SandboxExecutor.execute_code(python_code, dataset_path=dataset_path)
        
        results = state.get("results", {})
        results["time_series_worker"] = {
            "output": exec_res.get("stdout", ""),
            "status": exec_res.get("status", "success")
        }
        
        code_blocks = state.get("code_blocks", [])
        code_blocks.append({
            "agent": "Time Series Specialist Worker",
            "title": "Domain-Aware Time Series & Trend Analysis Script",
            "code": python_code,
            "stdout": exec_res.get("stdout", ""),
            "stderr": exec_res.get("stderr", ""),
            "status": exec_res.get("status", "success"),
            "plots": exec_res.get("plots", [])
        })
        
        log_entry = {
            "agent": "Time Series Worker",
            "step": 8,
            "status": "completed",
            "message": "Evaluated time series allocation trends, period-over-period growth rates, and moving averages."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["results"] = results
        state["code_blocks"] = code_blocks
        state["logs"] = logs
        return state

time_series_worker = TimeSeriesWorker()
