from flask import Flask, request, redirect, session
from datetime import date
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
    html += '<a href="/logout">Logout</a> | <a href="/attendance">Attendance</a> | <a href="/fees">Fees</a>'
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

@app.route("/attendance")
def attendance():
    if not logged_in():
        return redirect("/login")
    today = date.today().isoformat()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.id, s.name, a.present
        FROM students s
        LEFT JOIN attendance a
          ON a.student_id = s.id AND a.date = ?
    """, (today,))
    rows = cur.fetchall()
    conn.close()

    html = f"<h1>Attendance - {today}</h1>"
    html += '<a href="/">Back</a><ul>'
    for sid, name, present in rows:
        if present == 1:
            status = "Present"
        elif present == 0:
            status = "Absent"
        else:
            status = "Not marked"
        html += f"""
        <li>{name} - <b>{status}</b>
            <form method="POST" action="/mark" style="display:inline">
                <input type="hidden" name="student_id" value="{sid}">
                <button name="present" value="1">Present</button>
                <button name="present" value="0">Absent</button>
            </form>
        </li>"""
    html += "</ul>"
    return html

@app.route("/mark", methods=["POST"])
def mark():
    if not logged_in():
        return redirect("/login")
    student_id = int(request.form["student_id"])
    present = int(request.form["present"])
    today = date.today().isoformat()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO attendance (student_id, date, present)
        VALUES (?, ?, ?)
        ON CONFLICT(student_id, date) DO UPDATE SET present = excluded.present
    """, (student_id, today, present))
    conn.commit()
    conn.close()
    return redirect("/attendance")

@app.route("/fees")
def fees():
    if not logged_in():
        return redirect("/login")
    month = date.today().strftime("%Y-%m")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.id, s.name, f.amount, f.paid
        FROM students s
        LEFT JOIN fees f
          ON f.student_id = s.id AND f.month = ?
    """, (month,))
    rows = cur.fetchall()
    conn.close()

    html = f"<h1>Fees - {month}</h1>"
    html += '<a href="/">Back</a><ul>'
    for sid, name, amount, paid in rows:
        if paid == 1:
            status = f"Paid (Rs {amount})"
        elif paid == 0:
            status = f"PENDING (Rs {amount})"
        else:
            status = "Fees not set"
        html += f"""
        <li>{name} - <b>{status}</b>
            <form method="POST" action="/fees/save" style="display:inline">
                <input type="hidden" name="student_id" value="{sid}">
                <input name="amount" type="number" placeholder="Amount" required>
                <button name="paid" value="1">Paid</button>
                <button name="paid" value="0">Pending</button>
            </form>
        </li>"""
    html += "</ul>"
    return html

@app.route("/fees/save", methods=["POST"])
def fees_save():
    if not logged_in():
        return redirect("/login")
    student_id = int(request.form["student_id"])
    amount = int(request.form["amount"])
    paid = int(request.form["paid"])
    month = date.today().strftime("%Y-%m")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO fees (student_id, month, amount, paid)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(student_id, month)
        DO UPDATE SET amount = excluded.amount, paid = excluded.paid
    """, (student_id, month, amount, paid))
    conn.commit()
    conn.close()
    return redirect("/fees")

if __name__ == "__main__":
    app.run(debug=True)