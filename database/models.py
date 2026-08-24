"""
Database Schema & Models for Autonomous AI Data Analyst
Uses SQLite for persisting sessions, dataset metadata, agent execution steps,
code executions, and LangGraph checkpoints.
"""
import sqlite3
import json
import os
from typing import Dict, Any, List, Optional
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "database.sqlite")

def init_db(db_path: str = DB_PATH):
    """Initialize SQLite tables."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Sessions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        session_id TEXT PRIMARY KEY,
        title TEXT,
        dataset_name TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'created'
    );
    """)

    # 1b. Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id TEXT PRIMARY KEY,
        email TEXT UNIQUE,
        full_name TEXT,
        password_hash TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. Datasets table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS datasets (
        dataset_id TEXT PRIMARY KEY,
        session_id TEXT,
        filename TEXT,
        file_path TEXT,
        row_count INTEGER,
        col_count INTEGER,
        schema_json TEXT,
        summary_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES sessions (session_id)
    );
    """)

    # 3. Agent Execution Log table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS agent_runs (
        run_id TEXT PRIMARY KEY,
        session_id TEXT,
        agent_name TEXT,
        step_number INTEGER,
        status TEXT,
        input_data TEXT,
        output_data TEXT,
        error_message TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES sessions (session_id)
    );
    """)

    # 4. Code Executions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS code_executions (
        execution_id TEXT PRIMARY KEY,
        session_id TEXT,
        agent_name TEXT,
        code TEXT,
        stdout TEXT,
        stderr TEXT,
        plots_json TEXT,
        status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES sessions (session_id)
    );
    """)

    # 5. LangGraph Checkpoints table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS checkpoints (
        thread_id TEXT,
        checkpoint_ns TEXT DEFAULT '',
        checkpoint_id TEXT,
        parent_checkpoint_id TEXT,
        type TEXT,
        checkpoint BLOB,
        metadata BLOB,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (thread_id, checkpoint_ns, checkpoint_id)
    );
    """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
