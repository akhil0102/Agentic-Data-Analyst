"""
Dataset Service for reading, profiling, and sampling CSV/Parquet/Excel files.
Handles smart CSV parsing (skipping comment headers, metadata preambles) and numeric string coercion.
"""
import os
import re
import pandas as pd
import numpy as np
from typing import Dict, Any, List

DATASETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(DATASETS_DIR, exist_ok=True)

class DatasetService:
    @staticmethod
    def read_csv_smart(file_path: str) -> pd.DataFrame:
        """
        Smart CSV reader that handles comment lines, Yahoo Finance metadata preambles,
        and converts formatted currency/comma strings to numeric data types.
        """
        if file_path.endswith(".xlsx") or file_path.endswith(".xls"):
            df = pd.read_excel(file_path)
        elif file_path.endswith(".parquet"):
            df = pd.read_parquet(file_path)
        else:
            # First attempt: standard pandas read_csv with comment='#' and thousands=','
            try:
                df = pd.read_csv(file_path, comment='#', thousands=',')
                if df.shape[1] > 1:
                    pass
                else:
                    df = None
            except Exception:
                df = None

            # Fallback: scan lines to find the true table header row
            if df is None or df.shape[1] <= 1:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()
                
                skip_rows = 0
                for idx, line in enumerate(lines[:30]):
                    stripped = line.strip()
                    if stripped.startswith("#") or stripped.startswith("//") or "Data source:" in stripped or not stripped:
                        skip_rows = idx + 1
                    elif "," in stripped or "\t" in stripped or ";" in stripped:
                        break

                df = pd.read_csv(file_path, skiprows=skip_rows, comment='#', thousands=',')

        # Clean column names
        df.columns = [str(c).strip().lstrip('#').strip() for c in df.columns]
        df = df.loc[:, ~df.columns.str.contains('^Unnamed|^#|Data source:', case=False)]

        # Auto-coerce numeric strings (e.g. "$1,250.50" or "1,200")
        for col in df.columns:
            if df[col].dtype == 'object':
                # Strip spaces
                s_str = df[col].astype(str).str.strip()
                # Remove dollar signs, commas, and percentage signs
                clean_s = s_str.str.replace(r'[^\d.-]', '', regex=True)
                num_converted = pd.to_numeric(clean_s, errors='coerce')
                # If majority of non-null values convert to numeric, update column
                non_null_count = s_str.replace('nan', np.nan).dropna().count()
                valid_num_count = num_converted.dropna().count()
                if non_null_count > 0 and (valid_num_count / non_null_count) >= 0.5:
                    df[col] = num_converted

        return df

    @staticmethod
    def profile_file(file_path: str) -> Dict[str, Any]:
        """Generate comprehensive statistical profile of a dataset."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        df = DatasetService.read_csv_smart(file_path)
        rows, cols = df.shape

        column_details = []
        numeric_cols = []
        categorical_cols = []
        date_cols = []

        for col in df.columns:
            dtype_str = str(df[col].dtype)
            missing_count = int(df[col].isnull().sum())
            missing_pct = round((missing_count / rows) * 100, 2) if rows > 0 else 0
            n_unique = int(df[col].nunique())

            col_type = "categorical"
            if pd.api.types.is_numeric_dtype(df[col]):
                col_type = "numeric"
                numeric_cols.append(col)
            elif pd.api.types.is_datetime64_any_dtype(df[col]):
                col_type = "date"
                date_cols.append(col)
            else:
                # Check if it could be a date string
                sample_vals = df[col].dropna().head(5).astype(str).tolist()
                if any(re.search(r'\d{4}[-/]\d{1,2}[-/]\d{1,2}', v) or re.search(r'\d{1,2}[-/]\d{1,2}[-/]\d{4}', v) for v in sample_vals):
                    try:
                        pd.to_datetime(df[col].dropna().head(10), format='mixed', errors='coerce')
                        col_type = "date"
                        date_cols.append(col)
                    except Exception:
                        categorical_cols.append(col)
                elif "date" in col.lower() or "time" in col.lower() or "day" in col.lower():
                    col_type = "date"
                    date_cols.append(col)
                else:
                    categorical_cols.append(col)

            # Column stats
            col_info = {
                "name": col,
                "type": col_type,
                "raw_dtype": dtype_str,
                "missing_count": missing_count,
                "missing_pct": missing_pct,
                "unique_count": n_unique,
                "sample_values": [str(x) for x in df[col].dropna().head(5).tolist()]
            }

            if col_type == "numeric":
                non_null = df[col].dropna()
                if len(non_null) > 0:
                    col_info["mean"] = float(round(non_null.mean(), 4))
                    col_info["std"] = float(round(non_null.std(), 4))
                    col_info["min"] = float(round(non_null.min(), 4))
                    col_info["median"] = float(round(non_null.median(), 4))
                    col_info["max"] = float(round(non_null.max(), 4))

            column_details.append(col_info)

        head_records = df.head(10).replace({np.nan: None}).to_dict(orient="records")

        return {
            "file_path": file_path,
            "filename": os.path.basename(file_path),
            "rows": rows,
            "cols": cols,
            "column_count": cols,
            "numeric_columns": numeric_cols,
            "categorical_columns": categorical_cols,
            "date_columns": date_cols,
            "columns": column_details,
            "head": head_records,
            "total_missing_values": int(df.isnull().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum())
        }

    @staticmethod
    def create_sample_dataset(dataset_type: str = "sales") -> str:
        """Generates a sample dataset for instant testing."""
        np.random.seed(42)
        n = 500

        if dataset_type == "churn":
            df = pd.DataFrame({
                "customer_id": [f"CUST-{1000+i}" for i in range(n)],
                "tenure_months": np.random.randint(1, 72, size=n),
                "monthly_charges": np.round(np.random.uniform(20.0, 120.0, size=n), 2),
                "total_charges": np.round(np.random.uniform(100.0, 8000.0, size=n), 2),
                "contract_type": np.random.choice(["Month-to-Month", "One Year", "Two Year"], size=n, p=[0.5, 0.3, 0.2]),
                "internet_service": np.random.choice(["DSL", "Fiber Optic", "No"], size=n, p=[0.4, 0.45, 0.15]),
                "tech_support": np.random.choice(["Yes", "No"], size=n, p=[0.35, 0.65]),
                "churn": np.random.choice([0, 1], size=n, p=[0.73, 0.27])
            })
            filename = "customer_churn.csv"
        else: # sales
            dates = pd.date_range(start="2025-01-01", periods=n, freq="D")
            regions = np.random.choice(["North America", "Europe", "Asia-Pacific", "Latin America"], size=n, p=[0.4, 0.3, 0.2, 0.1])
            categories = np.random.choice(["Electronics", "Apparel", "Home & Kitchen", "Software"], size=n, p=[0.35, 0.25, 0.25, 0.15])
            base_sales = np.random.uniform(50.0, 500.0, size=n)
            # Add a dip in Q3
            dips = np.where((dates >= "2025-07-01") & (dates <= "2025-09-30"), 0.65, 1.0)
            sales = np.round(base_sales * dips, 2)
            orders = np.random.randint(1, 15, size=n)
            discount = np.round(np.random.uniform(0.0, 0.3, size=n), 2)
            
            df = pd.DataFrame({
                "transaction_date": dates.strftime("%Y-%m-%d"),
                "region": regions,
                "category": categories,
                "revenue": sales,
                "order_quantity": orders,
                "discount": discount,
                "customer_rating": np.random.choice([1, 2, 3, 4, 5], size=n, p=[0.05, 0.1, 0.2, 0.45, 0.2])
            })
            filename = "ecommerce_sales.csv"

        file_path = os.path.join(DATASETS_DIR, filename)
        df.to_csv(file_path, index=False)
        return file_path
