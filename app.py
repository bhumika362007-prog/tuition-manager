from flask import Flask, request, redirect
import sqlite3

app = Flask(__name__)

def get_conn():
    return sqlite3.connect("tuition.db")

@app.route("/")
def home():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, phone FROM students")
    rows = cur.fetchall()
    conn.close()

    html = "<h1>Tuition Class Manager</h1>"
    html += """
    <form method="POST" action="/add">
        <input name="name" placeholder="Name" required>
        <input name="phone" placeholder="Phone" required>
        <button type="submit">Add Student</button>
    </form>
    <ul>
    """
    for r in rows:
        html += f'<li>{r[1]} - {r[2]} <a href="/delete/{r[0]}">Delete</a></li>'
    html += "</ul>"
    return html

@app.route("/add", methods=["POST"])
def add():
    name = request.form["name"]
    phone = request.form["phone"]
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO students (name, phone) VALUES (?, ?)", (name, phone))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/delete/<int:student_id>")
def delete(student_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)