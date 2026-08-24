"""
Specialist Worker 1: ML Worker
Performs supervised machine learning modeling & evaluation across Random Forest, Decision Tree, Logistic Regression, Linear Regression, and K-Nearest Neighbors (KNN).
"""
from typing import Dict, Any
from Agents.state import AnalysisState
from backend.services.sandbox_executor import SandboxExecutor

class MLWorker:
    """Specialist worker for multi-model supervised machine learning evaluation."""
    
    def run(self, state: AnalysisState) -> AnalysisState:
        dataset_path = state.get("dataset_path", "")
        
        python_code = f"""# Multi-Model Supervised Machine Learning Evaluation
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, mean_squared_error, r2_score, mean_absolute_error
from sklearn.preprocessing import LabelEncoder, StandardScaler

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

# Preprocess categorical features
df_ml = df.copy().dropna()
for col in df_ml.select_dtypes(include=['object']).columns:
    df_ml[col] = LabelEncoder().fit_transform(df_ml[col].astype(str))

target = 'y' if 'y' in df_ml.columns else ('deposit' if 'deposit' in df_ml.columns else (numeric_cols[0] if numeric_cols else ""))
if target and target in df_ml.columns:
    X = df_ml.drop(columns=[target])
    y = df_ml[target]
    
    is_classification = y.nunique() <= 10 or y.dtype == 'object'
    
    if len(X.columns) > 0 and len(df_ml) > 20:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
        
        print(f"=== SUPERVISED MACHINE LEARNING SCOREBOARD (80/20 Train-Test Split | Target: '{{target}}') ===")
        scoreboard = []
        
        if is_classification:
            models = {{
                'Random Forest': RandomForestClassifier(n_estimators=50, random_state=42),
                'Decision Tree': DecisionTreeClassifier(random_state=42),
                'Logistic Regression': LogisticRegression(max_iter=500, random_state=42),
                'KNN (K-Nearest Neighbors)': KNeighborsClassifier(n_neighbors=5)
            }}
            for name, clf in models.items():
                try:
                    clf.fit(X_train, y_train)
                    preds = clf.predict(X_test)
                    acc = accuracy_score(y_test, preds)
                    f1 = f1_score(y_test, preds, average='weighted', zero_division=0)
                    scoreboard.append({{'Model': name, 'Accuracy': f"{{acc:.4f}}", 'F1-Score': f"{{f1:.4f}}"}} )
                except Exception as e:
                    pass
            print(pd.DataFrame(scoreboard))
        else:
            models = {{
                'Random Forest': RandomForestRegressor(n_estimators=50, random_state=42),
                'Decision Tree': DecisionTreeRegressor(random_state=42),
                'Linear Regression': LinearRegression(),
                'KNN (K-Nearest Neighbors)': KNeighborsRegressor(n_neighbors=5)
            }}
            for name, reg in models.items():
                try:
                    reg.fit(X_train, y_train)
                    preds = reg.predict(X_test)
                    r2 = r2_score(y_test, preds)
                    rmse = np.sqrt(mean_squared_error(y_test, preds))
                    scoreboard.append({{'Model': name, 'R2 Score': f"{{r2:.4f}}", 'RMSE': f"{{rmse:.4f}}"}} )
                except Exception as e:
                    pass
            print(pd.DataFrame(scoreboard))
            
        # Top Feature Importances using Random Forest
        rf_m = RandomForestClassifier(n_estimators=50, random_state=42) if is_classification else RandomForestRegressor(n_estimators=50, random_state=42)
        rf_m.fit(X_train, y_train)
        feat_imp = pd.Series(rf_m.feature_importances_, index=X.columns).sort_values(ascending=False)
        print("\\n--- Top Feature Importances (Random Forest) ---")
        print(feat_imp.head(6))
    else:
        print("Dataset size or feature dimensions insufficient for ML modeling.")
else:
    print("No valid target variable specified for ML modeling.")
"""
        
        exec_res = SandboxExecutor.execute_code(python_code, dataset_path=dataset_path)
        
        results = state.get("results", {})
        results["ml_worker"] = {
            "output": exec_res.get("stdout", ""),
            "status": exec_res.get("status", "success")
        }
        
        code_blocks = state.get("code_blocks", [])
        code_blocks.append({
            "agent": "ML Specialist Worker",
            "title": "Supervised Multi-Model Evaluation Script",
            "code": python_code,
            "stdout": exec_res.get("stdout", ""),
            "stderr": exec_res.get("stderr", ""),
            "status": exec_res.get("status", "success"),
            "plots": exec_res.get("plots", [])
        })
        
        log_entry = {
            "agent": "ML Worker",
            "step": 7,
            "status": "completed",
            "message": "Evaluated Random Forest, Decision Tree, Logistic/Linear Regression, and KNN supervised ML models."
        }
        
        logs = state.get("logs", [])
        logs.append(log_entry)
        
        state["results"] = results
        state["code_blocks"] = code_blocks
        state["logs"] = logs
        return state

ml_worker = MLWorker()
