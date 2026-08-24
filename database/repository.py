"""
Data repository for SQLite queries and updates.
"""
import json
import uuid
from typing import Dict, Any, List, Optional
from database.connection import get_db_cursor, get_db_connection
from database.models import init_db

class Repository:
    def __init__(self):
        init_db()

    def create_session(self, session_id: str, title: str, dataset_name: str) -> Dict[str, Any]:
        with get_db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO sessions (session_id, title, dataset_name, status) VALUES (?, ?, ?, ?)",
                (session_id, title, dataset_name, "active")
            )
        return {"session_id": session_id, "title": title, "dataset_name": dataset_name, "status": "active"}

    def create_user(self, user_id: str, email: str, full_name: str, password_hash: str) -> Dict[str, Any]:
        with get_db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO users (user_id, email, full_name, password_hash) VALUES (?, ?, ?, ?)",
                (user_id, email, full_name, password_hash)
            )
        return {"user_id": user_id, "email": email, "full_name": full_name}

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sessions WHERE session_id = ?", (session_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None

    def list_sessions(self) -> List[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sessions ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def save_dataset_meta(
        self,
        dataset_id: str,
        session_id: str,
        filename: str,
        file_path: str,
        row_count: int,
        col_count: int,
        schema: Dict[str, Any],
        summary: Dict[str, Any]
    ):
        with get_db_cursor() as cursor:
            cursor.execute(
                """
                INSERT OR REPLACE INTO datasets 
                (dataset_id, session_id, filename, file_path, row_count, col_count, schema_json, summary_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    dataset_id,
                    session_id,
                    filename,
                    file_path,
                    row_count,
                    col_count,
                    json.dumps(schema),
                    json.dumps(summary)
                )
            )

    def get_dataset_meta(self, session_id: str) -> Optional[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM datasets WHERE session_id = ?", (session_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            d = dict(row)
            d["schema"] = json.loads(d["schema_json"]) if d.get("schema_json") else {}
            d["summary"] = json.loads(d["summary_json"]) if d.get("summary_json") else {}
            return d
        return None

    def log_agent_run(
        self,
        session_id: str,
        agent_name: str,
        step_number: int,
        status: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        error_message: Optional[str] = None
    ) -> str:
        run_id = str(uuid.uuid4())
        with get_db_cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO agent_runs
                (run_id, session_id, agent_name, step_number, status, input_data, output_data, error_message)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    session_id,
                    agent_name,
                    step_number,
                    status,
                    json.dumps(input_data),
                    json.dumps(output_data),
                    error_message
                )
            )
        return run_id

    def get_agent_runs(self, session_id: str) -> List[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM agent_runs WHERE session_id = ? ORDER BY step_number ASC, timestamp ASC", (session_id,))
        rows = cursor.fetchall()
        conn.close()
        res = []
        for r in rows:
            d = dict(r)
            d["input_data"] = json.loads(d["input_data"]) if d.get("input_data") else {}
            d["output_data"] = json.loads(d["output_data"]) if d.get("output_data") else {}
            res.append(d)
        return res

    def save_code_execution(
        self,
        session_id: str,
        agent_name: str,
        code: str,
        stdout: str,
        stderr: str,
        plots: List[str],
        status: str
    ) -> str:
        execution_id = str(uuid.uuid4())
        with get_db_cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO code_executions
                (execution_id, session_id, agent_name, code, stdout, stderr, plots_json, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    execution_id,
                    session_id,
                    agent_name,
                    code,
                    stdout,
                    stderr,
                    json.dumps(plots),
                    status
                )
            )
        return execution_id

    def get_code_executions(self, session_id: str) -> List[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM code_executions WHERE session_id = ? ORDER BY created_at ASC", (session_id,))
        rows = cursor.fetchall()
        conn.close()
        res = []
        for r in rows:
            d = dict(r)
            d["plots"] = json.loads(d["plots_json"]) if d.get("plots_json") else []
            res.append(d)
        return res

repo = Repository()
