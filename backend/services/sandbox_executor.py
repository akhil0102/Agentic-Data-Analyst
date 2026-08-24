"""
Python Code Sandbox Executor for Data Analysts
Executes Python code written by agents or edited by users in a sandboxed subprocess.
Captures stdout, stderr, execution time, dataframe outputs, and rendered plots.
"""
import sys
import os
import io
import json
import base64
import tempfile
import traceback
import subprocess
import time
from typing import Dict, Any, List

class SandboxExecutor:
    @staticmethod
    def execute_code(code: str, dataset_path: str = "") -> Dict[str, Any]:
        """
        Execute python code in a separate subprocess.
        Inject dataset_path as `df = pd.read_csv(...)` context if available.
        """
        start_time = time.time()
        
        # Prepare wrapper script
        wrapper_script = f"""
import sys
import io
import os
import json
import base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# Set dataset context if available
DATASET_PATH = {repr(dataset_path)}
if DATASET_PATH and os.path.exists(DATASET_PATH):
    try:
        if DATASET_PATH.endswith('.csv'):
            df = pd.read_csv(DATASET_PATH)
        elif DATASET_PATH.endswith('.xlsx') or DATASET_PATH.endswith('.xls'):
            df = pd.read_excel(DATASET_PATH)
        elif DATASET_PATH.endswith('.parquet'):
            df = pd.read_parquet(DATASET_PATH)
    except Exception as e:
        print(f"Warning loading dataset in code context: {{e}}")

plots = []

def save_current_plot(title=""):
    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format='png', dpi=120, bbox_inches='tight')
    buf.seek(0)
    img_str = base64.b64encode(buf.read()).decode('utf-8')
    plots.append({{"title": title, "image_b64": img_str}})
    plt.close()

# User / Agent Generated Code
{code}

# Auto capture open plot if not explicitly closed
if plt.get_fignums():
    save_current_plot("Generated Analysis Visualization")

# Output plots as json block at end of execution
if plots:
    print("---PLOTS_JSON_START---")
    print(json.dumps(plots))
    print("---PLOTS_JSON_END---")
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
            f.write(wrapper_script)
            temp_script_path = f.name

        try:
            res = subprocess.run(
                [sys.executable, temp_script_path],
                capture_output=True,
                text=True,
                timeout=45
            )
            exec_duration = round(time.time() - start_time, 3)
            
            stdout_raw = res.stdout
            stderr_raw = res.stderr
            plots = []

            # Extract plots JSON if present
            if "---PLOTS_JSON_START---" in stdout_raw:
                parts = stdout_raw.split("---PLOTS_JSON_START---")
                clean_stdout = parts[0]
                rest = parts[1]
                if "---PLOTS_JSON_END---" in rest:
                    json_str = rest.split("---PLOTS_JSON_END---")[0].strip()
                    try:
                        plots = json.loads(json_str)
                    except Exception:
                        pass
                    clean_stdout += rest.split("---PLOTS_JSON_END---")[1]
            else:
                clean_stdout = stdout_raw

            status = "success" if res.returncode == 0 else "error"

            return {
                "status": status,
                "exit_code": res.returncode,
                "stdout": clean_stdout.strip(),
                "stderr": stderr_raw.strip(),
                "plots": plots,
                "execution_time_seconds": exec_duration
            }

        except subprocess.TimeoutExpired:
            return {
                "status": "error",
                "exit_code": -1,
                "stdout": "",
                "stderr": "Execution timed out (limit: 45 seconds).",
                "plots": [],
                "execution_time_seconds": round(time.time() - start_time, 3)
            }
        except Exception as e:
            return {
                "status": "error",
                "exit_code": 1,
                "stdout": "",
                "stderr": f"Execution error: {str(e)}\n{traceback.format_exc()}",
                "plots": [],
                "execution_time_seconds": round(time.time() - start_time, 3)
            }
        finally:
            if os.path.exists(temp_script_path):
                os.remove(temp_script_path)
