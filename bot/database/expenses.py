import sqlite3
from datetime import datetime
from pathlib import Path

DB_FILE = Path("data/expenses.db")


def get_connection() -> sqlite3.Connection:
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            year INTEGER NOT NULL,
            month INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def add_expense(user_id: int, amount: float, category: str) -> None:
    now = datetime.now()

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO expenses (user_id, amount, category, year, month, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        amount,
        category,
        now.year,
        now.month,
        now.strftime("%Y-%m-%d %H:%M:%S"),
    ))

    conn.commit()
    conn.close()


def get_user_expenses(user_id: int, year: int | None = None, month: int | None = None) -> list[dict]:
    now = datetime.now()

    if year is None:
        year = now.year
    if month is None:
        month = now.month

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, user_id, amount, category, year, month, created_at
        FROM expenses
        WHERE user_id = ? AND year = ? AND month = ?
        ORDER BY id ASC
    """, (user_id, year, month))

    rows = cur.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_user_all_expenses(user_id: int, limit: int = 10) -> list[dict]:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, user_id, amount, category, year, month, created_at
        FROM expenses
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT ?
    """, (user_id, limit))

    rows = cur.fetchall()
    conn.close()

    result = [dict(row) for row in rows]
    result.reverse()
    return result


def delete_last_expense(user_id: int, year: int | None = None, month: int | None = None) -> dict | None:
    now = datetime.now()

    if year is None:
        year = now.year
    if month is None:
        month = now.month

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, user_id, amount, category, year, month, created_at
        FROM expenses
        WHERE user_id = ? AND year = ? AND month = ?
        ORDER BY id DESC
        LIMIT 1
    """, (user_id, year, month))

    row = cur.fetchone()

    if row is None:
        conn.close()
        return None

    deleted = dict(row)

    cur.execute("DELETE FROM expenses WHERE id = ?", (deleted["id"],))
    conn.commit()
    conn.close()

    return deleted


def get_user_periods(user_id: int) -> list[tuple[int, int]]:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT year, month
        FROM expenses
        WHERE user_id = ?
        ORDER BY year DESC, month DESC
    """, (user_id,))

    rows = cur.fetchall()
    conn.close()

    return [(row["year"], row["month"]) for row in rows]