import hashlib
import re
import secrets
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "studentflow.db"
SESSION_USER_KEY = "auth_user"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthError(Exception):
    pass


@dataclass(frozen=True)
class User:
    id: int
    name: str
    email: str
    created_at: datetime


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def _hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    )
    return f"{salt}${digest.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected = stored_hash.split("$", 1)
    except ValueError:
        return False

    computed = _hash_password(password, salt).split("$", 1)[1]
    return secrets.compare_digest(computed, expected)


def _row_to_user(row: tuple) -> User:
    return User(
        id=row[0],
        name=row[1],
        email=row[2],
        created_at=datetime.fromisoformat(row[3]),
    )


def _validate_registration(name: str, email: str, password: str, confirm_password: str) -> None:
    name = name.strip()
    email = email.strip().lower()

    if len(name) < 2:
        raise AuthError("Informe um nome com pelo menos 2 caracteres.")
    if not EMAIL_PATTERN.match(email):
        raise AuthError("Informe um e-mail válido.")
    if len(password) < 6:
        raise AuthError("A senha deve ter pelo menos 6 caracteres.")
    if password != confirm_password:
        raise AuthError("As senhas não coincidem.")


def register_user(name: str, email: str, password: str, confirm_password: str) -> User:
    init_db()
    _validate_registration(name, email, password, confirm_password)

    normalized_name = name.strip()
    normalized_email = email.strip().lower()
    created_at = datetime.now().isoformat()
    password_hash = _hash_password(password)

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute(
                """
                INSERT INTO users (name, email, password_hash, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (normalized_name, normalized_email, password_hash, created_at),
            )
            conn.commit()
            user_id = int(cursor.lastrowid)
    except sqlite3.IntegrityError as exc:
        raise AuthError("Este e-mail já está cadastrado.") from exc

    return User(
        id=user_id,
        name=normalized_name,
        email=normalized_email,
        created_at=datetime.fromisoformat(created_at),
    )


def login_user(email: str, password: str) -> User:
    init_db()
    normalized_email = email.strip().lower()

    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            """
            SELECT id, name, email, created_at, password_hash
            FROM users
            WHERE email = ?
            """,
            (normalized_email,),
        ).fetchone()

    if row is None or not _verify_password(password, row[4]):
        raise AuthError("E-mail ou senha incorretos.")

    return _row_to_user(row[:4])


def get_user_by_id(user_id: int) -> User | None:
    init_db()

    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            """
            SELECT id, name, email, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

    if row is None:
        return None

    return _row_to_user(row)


def set_session_user(session_state, user: User) -> None:
    session_state[SESSION_USER_KEY] = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "created_at": user.created_at.isoformat(),
    }


def get_session_user(session_state) -> User | None:
    data = session_state.get(SESSION_USER_KEY)
    if not data:
        return None

    return User(
        id=int(data["id"]),
        name=data["name"],
        email=data["email"],
        created_at=datetime.fromisoformat(data["created_at"]),
    )


def logout_user(session_state) -> None:
    session_state.pop(SESSION_USER_KEY, None)
