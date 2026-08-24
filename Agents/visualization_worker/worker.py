"""
Specialist Worker 6: Visualization Worker
Generates Seaborn & Matplotlib plots (Time Series Line Plot, Histograms with KDE, Correlation Heatmap, Categorical Bar Chart, Boxplots, and Scatter Plots with Regression Trendlines).
"""
from typing import Dict, Any, List
from Agents.state import AnalysisState
from backend.services.sandbox_executor import SandboxExecutor

class VisualizationWorker:
    """Specialist worker generating automated Seaborn & Matplotlib visual charts."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        dataset_path = state.get("dataset_path", "")
        
        python_code = f"""# Comprehensive 6-Graph Exploratory Data Visualization Suite
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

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

# Auto-coerce numeric strings (e.g. "54,360" or "$120.50")
for col in df.columns:
    if df[col].dtype == 'object':
        clean_s = df[col].astype(str).str.replace(r'[^\d.-]', '', regex=True)
        num_converted = pd.to_numeric(clean_s, errors='coerce')
        if num_converted.dropna().count() > 0 and (num_converted.dropna().count() / len(df)) >= 0.5:
            df[col] = num_converted

numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

# Find Date column
date_col = None
for col in df.columns:
    col_l = col.lower().strip()
    if any(k in col_l for k in ['date', 'datetime', 'week', 'time', 'month', 'year']):
        try:
            parsed = pd.to_datetime(df[col].dropna().head(10), errors='coerce')
            if parsed.notnull().sum() >= 5:
                date_col = col
                break
        except Exception:
            pass

sns.set_theme(style="darkgrid")
plt.rcParams.update({{'font.family': 'sans-serif', 'figure.dpi': 120}})

# 1. TIME SERIES / TREND LINE PLOT
if date_col and numeric_cols:
    try:
        df_ts = df.copy()
        df_ts[date_col] = pd.to_datetime(df_ts[date_col], errors='coerce')
        df_ts = df_ts.dropna(subset=[date_col]).sort_values(date_col)
        m = numeric_cols[0]
        
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(df_ts[date_col], df_ts[m], color='#6366f1', linewidth=2, label=f"Actual {{m}}")
        if len(df_ts) >= 5:
            ma = df_ts[m].rolling(window=min(5, len(df_ts))).mean()
            ax.plot(df_ts[date_col], ma, color='#10b981', linestyle='--', linewidth=1.5, label='Moving Average Trend')
        ax.set_title(f"Time Series Trend Analysis ({{m}} vs {{date_col}})", fontsize=12, fontweight='bold')
        ax.set_xlabel(date_col, fontsize=10)
        ax.set_ylabel(m, fontsize=10)
        ax.legend(loc='upper left')
        plt.xticks(rotation=30)
        save_current_plot(f"Time Series Trend ({{m}})")
    except Exception as e:
        print(f"Time-series chart generation note: {{e}}")

# 2. NUMERIC DISTRIBUTION HISTOGRAM WITH KDE
if numeric_cols:
    try:
        fig, ax = plt.subplots(figsize=(9, 4))
        m = numeric_cols[0]
        sns.histplot(df[m].dropna(), kde=True, color='#8b5cf6', ax=ax, bins=25)
        mean_v = df[m].mean()
        median_v = df[m].median()
        ax.axvline(mean_v, color='#ef4444', linestyle='--', label=f"Mean: {{mean_v:,.2f}}")
        ax.axvline(median_v, color='#f59e0b', linestyle=':', label=f"Median: {{median_v:,.2f}}")
        ax.set_title(f"Distribution & Frequency Analysis ({{m}})", fontsize=12, fontweight='bold')
        ax.legend()
        save_current_plot(f"Distribution Histogram ({{m}})")
    except Exception as e:
        print(f"Histogram generation note: {{e}}")

# 3. CORRELATION HEATMAP
if len(numeric_cols) >= 2:
    try:
        fig, ax = plt.subplots(figsize=(8, 5))
        corr = df[numeric_cols[:10]].corr()
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", cbar=True, ax=ax, linewidths=0.5)
        ax.set_title("10-Feature Correlation Heatmap", fontsize=12, fontweight='bold')
        save_current_plot("Correlation Heatmap")
    except Exception as e:
        print(f"Heatmap generation note: {{e}}")

# 4. CATEGORICAL FREQUENCY BAR CHART
if categorical_cols:
    try:
        cat_col = categorical_cols[0]
        fig, ax = plt.subplots(figsize=(9, 4))
        top_cats = df[cat_col].value_counts().head(8)
        sns.barplot(x=top_cats.values, y=top_cats.index, ax=ax, palette='Blues_r')
        ax.set_title(f"Top Values in {{cat_col}}", fontsize=12, fontweight='bold')
        ax.set_xlabel("Count", fontsize=10)
        save_current_plot(f"Top Categories in {{cat_col}}")
    except Exception as e:
        print(f"Bar chart generation note: {{e}}")

# 5. BOXPLOT OUTLIER ANALYSIS
if len(numeric_cols) >= 1:
    try:
        fig, ax = plt.subplots(figsize=(8, 4))
        sample_nums = numeric_cols[:4]
        df_box = df[sample_nums].dropna()
        sns.boxplot(data=df_box, ax=ax, palette='Set2')
        ax.set_title("Numeric Feature Boxplots & Outlier Range", fontsize=12, fontweight='bold')
        plt.xticks(rotation=20)
        save_current_plot("Outlier & Dispersion Boxplot")
    except Exception as e:
        print(f"Boxplot generation note: {{e}}")

# 6. SCATTER PLOT WITH LINEAR REGRESSION TRENDLINE
if len(numeric_cols) >= 2:
    try:
        x_col, y_col = numeric_cols[0], numeric_cols[1]
        fig, ax = plt.subplots(figsize=(9, 4.5))
        sns.regplot(data=df.dropna(subset=[x_col, y_col]), x=x_col, y=y_col, ax=ax, color='#3b82f6', scatter_kws={{'alpha': 0.6}}, line_kws={{'color': '#ef4444', 'linewidth': 2}})
        ax.set_title(f"Scatter Plot & Linear Regression ({{x_col}} vs {{y_col}})", fontsize=12, fontweight='bold')
        ax.set_xlabel(x_col, fontsize=10)
        ax.set_ylabel(y_col, fontsize=10)
        save_current_plot(f"Scatter Regression Plot ({{x_col}} vs {{y_col}})")
    except Exception as e:
        print(f"Scatter plot generation note: {{e}}")
"""
        
        exec_res = SandboxExecutor.execute_code(python_code, dataset_path=dataset_path)
        
        results = state.get("results", {})
        results["visualization_worker"] = {
            "output": exec_res.get("stdout", ""),
            "status": exec_res.get("status", "success")
        }
        
        visualizations = exec_res.get("plots", [])
        
        code_blocks = state.get("code_blocks", [])
        code_blocks.append({
            "agent": "Visualization Specialist Worker",
            "title": "Exploratory Seaborn & Matplotlib Visualization Suite",
            "code": python_code,
            "stdout": exec_res.get("stdout", ""),
            "stderr": exec_res.get("stderr", ""),
            "status": exec_res.get("status", "success"),
            "plots": visualizations
        })
        
        log_entry = {
            "agent": "Visualization Worker",
            "step": 11,
            "status": "completed",
            "message": f"Rendered {len(visualizations)} visual charts (Time Series, Histograms, Heatmaps, Bar Plots, Boxplots, Scatter Regression)."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["results"] = results
        state["code_blocks"] = code_blocks
        state["visualizations"] = visualizations
        state["logs"] = logs
        return state

visualization_worker = VisualizationWorker()
