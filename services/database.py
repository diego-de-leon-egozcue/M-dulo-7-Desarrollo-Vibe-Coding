"""
database.py — Persistencia de historial de análisis con SQLite.
El archivo fitjob.db se crea automáticamente en la raíz del proyecto.
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "fitjob.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Crea la tabla de análisis si no existe."""
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                job_id          TEXT PRIMARY KEY,
                session_id      TEXT NOT NULL,
                offer_title     TEXT,
                offer_company   TEXT,
                score           INTEGER,
                carta           TEXT,
                carta_corta     TEXT,
                puntos_fuertes  TEXT,
                gaps            TEXT,
                timestamp       TEXT,
                created_at      TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.commit()


def save_analysis(
    job_id: str,
    session_id: str,
    offer_title: str,
    offer_company: str,
    score: int,
    carta: str,
    carta_corta: str,
    puntos_fuertes: list,
    gaps: list,
) -> None:
    """Guarda un análisis completado en la base de datos."""
    with _connect() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO analyses
                (job_id, session_id, offer_title, offer_company, score,
                 carta, carta_corta, puntos_fuertes, gaps, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job_id,
                session_id,
                offer_title,
                offer_company,
                score,
                carta,
                carta_corta,
                json.dumps(puntos_fuertes, ensure_ascii=False),
                json.dumps(gaps, ensure_ascii=False),
                datetime.now().strftime("%d/%m/%Y %H:%M"),
            ),
        )
        conn.commit()


def get_all_analyses() -> list[dict]:
    """Devuelve todos los análisis guardados, ordenados por score descendente."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM analyses ORDER BY score DESC, created_at DESC"
        ).fetchall()
    result = []
    for row in rows:
        entry = dict(row)
        entry["puntos_fuertes"] = json.loads(entry["puntos_fuertes"] or "[]")
        entry["gaps"] = json.loads(entry["gaps"] or "[]")
        result.append(entry)
    return result


def get_session_analyses(session_id: str) -> list[dict]:
    """Devuelve los análisis de una sesión concreta, ordenados por score."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM analyses WHERE session_id = ? ORDER BY score DESC",
            (session_id,),
        ).fetchall()
    result = []
    for row in rows:
        entry = dict(row)
        entry["puntos_fuertes"] = json.loads(entry["puntos_fuertes"] or "[]")
        entry["gaps"] = json.loads(entry["gaps"] or "[]")
        result.append(entry)
    return result
