import sqlite3

conn = sqlite3.connect("tuition.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL
)
""")

def add_student(name, phone):
    cur.execute("INSERT INTO students (name, phone) VALUES (?, ?)", (name, phone))
    conn.commit()

def show_students():
    cur.execute("SELECT id, name, phone FROM students")
    for row in cur.fetchall():
        print(row[0], row[1], "-", row[2])

add_student("Riya", "9876543210")
show_students()