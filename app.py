from flask import Flask, request, redirect, session
from werkzeug.security import check_password_hash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

def get_conn():
    return sqlite3.connect("tuition.db")

def logged_in():
    return "user" in session

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        conn.close()
        if row and check_password_hash(row[0], password):
            session["user"] = username
            return redirect("/")
        error = "<p style='color:red'>Wrong username or password</p>"
    return f"""
    <h1>Login</h1>
    {error}
    <form method="POST">
        <input name="username" placeholder="Username" required>
        <input name="password" type="password" placeholder="Password" required>
        <button type="submit">Login</button>
    </form>
    """

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/")
def home():
    if not logged_in():
        return redirect("/login")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, phone FROM students")
    rows = cur.fetchall()
    conn.close()

    html = "<h1>Tuition Class Manager</h1>"
    html += '<a href="/logout">Logout</a>'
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
    if not logged_in():
        return redirect("/login")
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
    if not logged_in():
        return redirect("/login")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)