import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "studentflow.db"


@dataclass(frozen=True)
class SessionRecord:
    id: int
    technique: str
    phase: str
    duration_minutes: int
    cycle_number: int
    completed_at: datetime


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                technique TEXT NOT NULL,
                phase TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                cycle_number INTEGER NOT NULL DEFAULT 0,
                completed_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_session(
    technique: str,
    phase: str,
    duration_minutes: int,
    cycle_number: int = 0,
    completed_at: datetime | None = None,
) -> int:
    init_db()
    finished_at = (completed_at or datetime.now()).isoformat()

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            INSERT INTO sessions (technique, phase, duration_minutes, cycle_number, completed_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (technique, phase, duration_minutes, cycle_number, finished_at),
        )
        conn.commit()
        return int(cursor.lastrowid)


def list_sessions(limit: int = 20) -> list[SessionRecord]:
    init_db()

    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            """
            SELECT id, technique, phase, duration_minutes, cycle_number, completed_at
            FROM sessions
            ORDER BY completed_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [
        SessionRecord(
            id=row[0],
            technique=row[1],
            phase=row[2],
            duration_minutes=row[3],
            cycle_number=row[4],
            completed_at=datetime.fromisoformat(row[5]),
        )
        for row in rows
    ]
