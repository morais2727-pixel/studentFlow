import sqlite3
from dataclasses import dataclass
from datetime import datetime, date
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "studentflow.db"
DAILY_TASK_LIMIT = 5


class TaskError(Exception):
    pass


@dataclass(frozen=True)
class Task:
    id: int
    user_id: int
    title: str
    description: str
    status: str
    created_at: datetime
    due_date: date | None


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                status TEXT DEFAULT 'pending',
                created_at TEXT NOT NULL,
                due_date TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
            """
        )
        conn.commit()


def count_tasks_today(user_id: int) -> int:
    """Conta quantas tarefas foram criadas hoje pelo usuário."""
    init_db()
    today = date.today().isoformat()

    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            """
            SELECT COUNT(*)
            FROM tasks
            WHERE user_id = ? AND DATE(created_at) = ?
            """,
            (user_id, today),
        ).fetchone()

    return row[0] if row else 0


def can_create_task(user_id: int) -> bool:
    """Verifica se o usuário ainda pode criar tarefas hoje (limite de 5)."""
    return count_tasks_today(user_id) < DAILY_TASK_LIMIT


def create_task(
    user_id: int,
    title: str,
    description: str = "",
    due_date: date | None = None,
) -> Task:
    """Cria uma nova tarefa para o usuário."""
    init_db()

    if not can_create_task(user_id):
        raise TaskError(f"Limite de {DAILY_TASK_LIMIT} tarefas por dia atingido.")

    title = title.strip()
    description = description.strip()

    if not title:
        raise TaskError("Título da tarefa é obrigatório.")

    if len(title) > 200:
        raise TaskError("Título deve ter no máximo 200 caracteres.")

    created_at = datetime.now().isoformat()
    due_date_str = due_date.isoformat() if due_date else None

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (user_id, title, description, status, created_at, due_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, title, description, "pending", created_at, due_date_str),
        )
        conn.commit()
        task_id = int(cursor.lastrowid)

    return Task(
        id=task_id,
        user_id=user_id,
        title=title,
        description=description,
        status="pending",
        created_at=datetime.fromisoformat(created_at),
        due_date=due_date,
    )


def get_task(task_id: int, user_id: int) -> Task | None:
    """Obtém uma tarefa específica (verifica propriedade do usuário)."""
    init_db()

    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            """
            SELECT id, user_id, title, description, status, created_at, due_date
            FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id),
        ).fetchone()

    if not row:
        return None

    return _row_to_task(row)


def list_tasks(user_id: int, status: str | None = None, limit: int = 50) -> list[Task]:
    """Lista tarefas do usuário, opcionalmente filtrando por status."""
    init_db()

    if status:
        query = """
            SELECT id, user_id, title, description, status, created_at, due_date
            FROM tasks
            WHERE user_id = ? AND status = ?
            ORDER BY created_at DESC
            LIMIT ?
        """
        params = (user_id, status, limit)
    else:
        query = """
            SELECT id, user_id, title, description, status, created_at, due_date
            FROM tasks
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        """
        params = (user_id, limit)

    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(query, params).fetchall()

    return [_row_to_task(row) for row in rows]


def update_task(
    task_id: int,
    user_id: int,
    title: str | None = None,
    description: str | None = None,
    status: str | None = None,
    due_date: date | None = None,
) -> Task:
    """Atualiza uma tarefa existente."""
    init_db()

    task = get_task(task_id, user_id)
    if not task:
        raise TaskError("Tarefa não encontrada.")

    # Usar valores atuais se não fornecidos
    new_title = (title.strip() if title else task.title)
    new_description = (description.strip() if description is not None else task.description)
    new_status = status or task.status
    new_due_date = due_date if due_date is not None else task.due_date

    if not new_title:
        raise TaskError("Título da tarefa é obrigatório.")

    if len(new_title) > 200:
        raise TaskError("Título deve ter no máximo 200 caracteres.")

    new_due_date_str = new_due_date.isoformat() if new_due_date else None

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, status = ?, due_date = ?
            WHERE id = ? AND user_id = ?
            """,
            (new_title, new_description, new_status, new_due_date_str, task_id, user_id),
        )
        conn.commit()

    return Task(
        id=task_id,
        user_id=user_id,
        title=new_title,
        description=new_description,
        status=new_status,
        created_at=task.created_at,
        due_date=new_due_date,
    )


def delete_task(task_id: int, user_id: int) -> None:
    """Deleta uma tarefa."""
    init_db()

    task = get_task(task_id, user_id)
    if not task:
        raise TaskError("Tarefa não encontrada.")

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id),
        )
        conn.commit()


def _row_to_task(row: tuple) -> Task:
    due_date_str = row[6]
    return Task(
        id=row[0],
        user_id=row[1],
        title=row[2],
        description=row[3],
        status=row[4],
        created_at=datetime.fromisoformat(row[5]),
        due_date=date.fromisoformat(due_date_str) if due_date_str else None,
    )
