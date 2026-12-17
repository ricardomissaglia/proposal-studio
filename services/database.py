import json
import sqlite3
import requests
import streamlit as st


class TursoHTTPConnection:
    """Adaptador leve via HTTP API do Turso (zero compilação no Windows/Linux)."""
    def __init__(self, url: str, token: str):
        self.base_url = url.replace("libsql://", "https://").rstrip("/") + "/v2/pipeline"
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

    def execute(self, sql: str, params: tuple = ()):
        args = []
        for p in params:
            if p is None:
                args.append({"type": "null"})
            elif isinstance(p, int):
                args.append({"type": "integer", "value": str(p)})
            elif isinstance(p, float):
                args.append({"type": "float", "value": p})
            else:
                args.append({"type": "text", "value": str(p)})

        payload = {
            "requests": [
                {"type": "execute", "stmt": {"sql": sql, "args": args}},
                {"type": "close"}
            ]
        }
        resp = requests.post(self.base_url, headers=self.headers, json=payload, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        res = data["results"][0]
        if res["type"] == "error":
            raise RuntimeError(res["error"]["message"])
        rows_raw = res["response"]["result"].get("rows", [])
        rows = [tuple(col.get("value") for col in r) for r in rows_raw]
        return _CursorWrapper(rows)

    def commit(self):
        pass

class _CursorWrapper:
    def __init__(self, rows: list):
        self._rows = rows

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return self._rows

def get_connection():
    """Conecta ao Turso via HTTP se configurado nos secrets, ou usa SQLite local."""
    if "turso" in st.secrets:
        return TursoHTTPConnection(
            url=st.secrets["turso"]["url"],
            token=st.secrets["turso"]["auth_token"]
        )
    return sqlite3.connect("proposal_studio.db", check_same_thread=False)

def init_db():
    """Cria as tabelas iniciais caso ainda não existam."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS proposals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            client_name TEXT NOT NULL,
            project_title TEXT NOT NULL,
            total_value REAL NOT NULL,
            payload_json TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()

def save_proposal(user_id: int, payload: dict):
    conn = get_connection()
    conn.execute(
        "INSERT INTO proposals (user_id, client_name, project_title, total_value, payload_json) VALUES (?, ?, ?, ?, ?)",
        (user_id, payload["cliente"], payload["projeto"], float(payload["valor_dev"]), json.dumps(payload, ensure_ascii=False))
    )
    conn.commit()

def load_user_proposals(user_id: int) -> list:
    conn = get_connection()
    cursor = conn.execute(
        "SELECT id, client_name, project_title, total_value, payload_json, created_at FROM proposals WHERE user_id = ? ORDER BY id DESC",
        (user_id,)
    )
    return cursor.fetchall()

def delete_proposal(proposal_id: int, user_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM proposals WHERE id = ? AND user_id = ?", (proposal_id, user_id))
    conn.commit()
