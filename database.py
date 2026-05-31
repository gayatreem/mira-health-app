import sqlite3

DB_PATH = "patients.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name     TEXT    NOT NULL,
            dob           TEXT    NOT NULL,
            email         TEXT    NOT NULL,
            glucose       REAL    NOT NULL,
            haemoglobin   REAL    NOT NULL,
            cholesterol   REAL    NOT NULL,
            remarks       TEXT
        )
    """)
    conn.commit()
    conn.close()
