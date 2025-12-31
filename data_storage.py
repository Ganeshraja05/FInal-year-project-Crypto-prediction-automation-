import sqlite3

def init_db():
    conn = sqlite3.connect("crypto.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        time TEXT,
        coin TEXT,
        signal TEXT,
        confidence REAL,
        price REAL
    )
    """)

    conn.commit()
    conn.close()
