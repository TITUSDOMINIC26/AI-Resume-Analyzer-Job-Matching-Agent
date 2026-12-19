
import json
import sqlite3

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "resume_analyzer.db"
)


def get_connection():
    return sqlite3.connect(DB_PATH, timeout=10)


def init_db() -> None:

    with get_connection() as conn:

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_name TEXT NOT NULL,
                job_title TEXT NOT NULL,
                overall_match_score REAL,
                semantic_similarity_score REAL,
                skill_match_score REAL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        conn.commit()


def save_analysis(result: Dict[str, Any]) -> int:

    created_at = datetime.now(
        timezone.utc
    ).isoformat(timespec="seconds")

    payload = json.dumps(
        result,
        ensure_ascii=False,
    )

    with get_connection() as conn:

        cursor = conn.execute(
            """
            INSERT INTO analyses (
                candidate_name,
                job_title,
                overall_match_score,
                semantic_similarity_score,
                skill_match_score,
                payload_json,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result.get("candidate_name", "Unknown"),
                result.get("job_title", "Unknown"),
                result.get("overall_match_score", 0),
                result.get("semantic_similarity_score", 0),
                result.get("skill_match_score", 0),
                payload,
                created_at,
            ),
        )

        record_id = cursor.lastrowid

        if record_id is None:
            raise RuntimeError("Failed to save analysis.")

        conn.commit()

        return record_id


def get_history(limit: int = 15) -> List[Dict[str, Any]]:

    limit = max(1, min(limit, 100))

    with get_connection() as conn:

        conn.row_factory = sqlite3.Row

        cursor = conn.execute(
            """
            SELECT
                id,
                candidate_name,
                job_title,
                overall_match_score,
                semantic_similarity_score,
                skill_match_score,
                created_at
            FROM analyses
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        )

        return [
            dict(row)
            for row in cursor.fetchall()
        ]


def get_analysis_by_id(record_id: int):

    with get_connection() as conn:

        cursor = conn.execute(
            """
            SELECT payload_json
            FROM analyses
            WHERE id = ?
            """,
            (record_id,),
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return json.loads(row[0])
