import sqlite3

DATABASE_NAME = "campusfix.db"


def get_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            problem TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            priority TEXT DEFAULT 'Medium'
        )
    """)

    # Add the priority column if an older database does not have it.
    columns = [row["name"] for row in cursor.execute(
        "PRAGMA table_info(complaints)"
    ).fetchall()]

    if "priority" not in columns:
        cursor.execute(
            "ALTER TABLE complaints ADD COLUMN priority TEXT DEFAULT 'Medium'"
        )

    conn.commit()
    conn.close()


def save_complaint(name, problem, description, priority):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO complaints (name, problem, description, priority)
        VALUES (?, ?, ?, ?)
    """, (name, problem, description, priority))

    complaint_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return complaint_id


def get_complaints():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM complaints ORDER BY id DESC")
    complaints = cursor.fetchall()
    conn.close()
    return complaints


def get_complaint_by_id(complaint_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM complaints WHERE id = ?",
        (complaint_id,)
    )
    complaint = cursor.fetchone()
    conn.close()
    return complaint


def update_status(complaint_id, status):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE complaints SET status = ? WHERE id = ?",
        (status, complaint_id)
    )
    conn.commit()
    conn.close()
