import sqlite3
import bcrypt
import db

def _initialize_table():
    conn = db.get_connection()
    cur = conn.cursor()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            visible INTEGER NOT NULL DEFAULT 1
                CHECK (visible IN (0, 1))
        )
    """)

    conn.commit()
    conn.close()

def login(username, password):
    conn = db.get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, password_hash
        FROM users
        WHERE username = ?
        """,
        (username, )
    )

    row = cur.fetchone()
    conn.close()

    if row is None:
        return False, "no_user"

    user_id, stored_password_hash = row
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    if bcrypt.checkpw(password_hash.encode(), stored_password_hash.encode()):
        return True, "success"

    return False, "wrong_pwd"

def register(username, password):
    conn = db.get_connection()
    cur = conn.cursor()

    password_hash = bcrypt.hashpw(password.encode(), bcrypt.encode()).decode()

    try:
        cur.execute("""
            INSERT INTO users
            (username, password_hash)
            VALUES (?, ?)
            """,
            (username, password_hash)
        )

        conn.commit()
        return True

    except Exception as e:
        return False

    finally:
        conn.close()
    

def get_users():
    conn = db.get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, username
        FROM users
        WHERE visible = 1
    """)

    rows = cur.fetchall()

    return [row[0] for row in rows]
