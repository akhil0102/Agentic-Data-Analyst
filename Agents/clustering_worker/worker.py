"""
Specialist Worker 3: Clustering Worker
Performs K-Means clustering, PCA dimensionality reduction, and silhouette score evaluation.
"""
from typing import Dict, Any
from Agents.state import AnalysisState
from backend.services.sandbox_executor import SandboxExecutor

class ClusteringWorker:
    """Specialist worker for customer/record segmentation."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        dataset_path = state.get("dataset_path", "")
        
        python_code = f"""# Clustering & PCA Segmentation Analysis
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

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
df_num = df[numeric_cols].dropna() if numeric_cols else pd.DataFrame()

if len(df_num.columns) >= 2 and len(df_num) >= 20:
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df_num)
    
    # 1. K-Means Clustering
    k = min(3, len(df_num))
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(X_scaled)
    df_num['Cluster'] = clusters
    
    sil_score = silhouette_score(X_scaled, clusters)
    print(f"=== K-MEANS CLUSTERING (k={{k}}) ===")
    print(f"Silhouette Score: {{sil_score:.4f}}")
    
    # 2. PCA Dimensionality Reduction
    n_comp = min(2, X_scaled.shape[1])
    pca = PCA(n_components=n_comp, random_state=42)
    pca_coords = pca.fit_transform(X_scaled)
    var_exp = pca.explained_variance_ratio_
    print(f"\\n=== PCA DIMENSIONALITY REDUCTION ===")
    for idx, var in enumerate(var_exp):
        print(f"Principal Component {{idx+1}} Explained Variance: {{var*100:.2f}}%")
    print(f"Total Explained Variance (PC1+PC2): {{sum(var_exp)*100:.2f}}%")
    
    print("\\n--- Cluster Profiles (Mean Values) ---")
    cluster_means = df_num.groupby('Cluster').mean()
    print(cluster_means)
else:
    print("Insufficient numeric columns for clustering segmentation.")
"""
        
        exec_res = SandboxExecutor.execute_code(python_code, dataset_path=dataset_path)
        
        results = state.get("results", {})
        results["clustering_worker"] = {
            "output": exec_res.get("stdout", ""),
            "status": exec_res.get("status", "success")
        }
        
        code_blocks = state.get("code_blocks", [])
        code_blocks.append({
            "agent": "Clustering Specialist Worker",
            "title": "K-Means Segmentation & PCA Script",
            "code": python_code,
            "stdout": exec_res.get("stdout", ""),
            "stderr": exec_res.get("stderr", ""),
            "status": exec_res.get("status", "success"),
            "plots": exec_res.get("plots", [])
        })
        
        log_entry = {
            "agent": "Clustering Worker",
            "step": 9,
            "status": "completed",
            "message": "Executed Standardized K-Means clustering and PCA dimensionality reduction."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["results"] = results
        state["code_blocks"] = code_blocks
        state["logs"] = logs
        return state

clustering_worker = ClusteringWorker()
