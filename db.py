import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("tuition.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    present INTEGER NOT NULL,
    UNIQUE (student_id, date),
    FOREIGN KEY (student_id) REFERENCES students (id)
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS fees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    month TEXT NOT NULL,
    amount INTEGER NOT NULL,
    paid INTEGER NOT NULL DEFAULT 0,
    UNIQUE (student_id, month),
    FOREIGN KEY (student_id) REFERENCES students (id)
)
""")

def add_student(name, phone):
    cur.execute("INSERT INTO students (name, phone) VALUES (?, ?)", (name, phone))
    conn.commit()

def show_students():
    cur.execute("SELECT id, name, phone FROM students")
    for row in cur.fetchall():
        print(row[0], row[1], "-", row[2])

def delete_student(student_id):
    cur.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()

def create_user(username, password):
    cur.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        (username, generate_password_hash(password)),
    )
    conn.commit()

def update_password(username, new_password):
    cur.execute(
        "UPDATE users SET password_hash = ? WHERE username = ?",
        (generate_password_hash(new_password), username),
    )
    conn.commit()

if __name__ == "__main__":
    show_students()