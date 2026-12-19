from flask import Flask, request, redirect, session
from werkzeug.security import check_password_hash
from markupsafe import escape
from datetime import date
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")


def get_conn():
    return sqlite3.connect("tuition.db")


def logged_in():
    return "user" in session


STYLE = """
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh;
    font-family: 'Segoe UI', Tahoma, Arial, sans-serif;
    color: #2d3436;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
    background-attachment: fixed;
  }
  .wrap { max-width: 760px; margin: 0 auto; padding: 25px 15px 60px; perspective: 1000px; }

  .title {
    text-align: center; color: #fff; font-size: 2.4rem; margin: 10px 0 5px;
    text-shadow: 1px 1px 0 #5f4bb6, 2px 2px 0 #5f4bb6, 3px 3px 0 #4b3a9a,
                 4px 4px 0 #4b3a9a, 5px 5px 10px rgba(0,0,0,0.35);
    letter-spacing: 1px;
  }
  .subtitle { text-align: center; color: #fff; opacity: .9; margin-bottom: 22px; }

  nav { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; margin-bottom: 25px; }
  nav a {
    background: #fff; color: #5f4bb6; padding: 10px 18px; border-radius: 14px;
    text-decoration: none; font-weight: 700;
    box-shadow: 0 5px 0 #c9c3ee, 0 8px 15px rgba(0,0,0,0.2);
    transition: transform .15s, box-shadow .15s;
  }
  nav a:hover { transform: translateY(-3px); box-shadow: 0 8px 0 #c9c3ee, 0 12px 20px rgba(0,0,0,0.25); }
  nav a:active { transform: translateY(4px); box-shadow: 0 1px 0 #c9c3ee; }
  nav a.logout { color: #e74c3c; box-shadow: 0 5px 0 #f1b0a9, 0 8px 15px rgba(0,0,0,0.2); }

  .panel {
    background: #fffdf5; border-radius: 20px; padding: 20px; margin-bottom: 22px;
    background-image: repeating-linear-gradient(#fffdf5, #fffdf5 31px, #dfe9f5 32px);
    border-left: 6px solid #ff7675;
    box-shadow: 0 10px 0 #d9d2f5, 0 18px 35px rgba(0,0,0,0.3);
    transform: rotateX(3deg); transform-origin: top;
  }
  .panel h2 { margin: 0 0 12px; color: #5f4bb6; }

  input {
    padding: 11px 14px; margin: 4px 2px; border: 2px solid #d9d2f5; border-radius: 12px;
    font-size: 1rem; outline: none; background: #fff;
    box-shadow: inset 0 3px 5px rgba(0,0,0,0.08);
  }
  input:focus { border-color: #6c5ce7; }

  button, .btn {
    padding: 10px 16px; margin: 4px 2px; border: none; border-radius: 12px; cursor: pointer;
    font-size: .95rem; font-weight: 700; color: #fff; text-decoration: none; display: inline-block;
    background: #6c5ce7; box-shadow: 0 5px 0 #4b3fb3, 0 8px 12px rgba(0,0,0,0.25);
    transition: transform .1s, box-shadow .1s;
  }
  button:hover, .btn:hover { transform: translateY(-2px); }
  button:active, .btn:active { transform: translateY(4px); box-shadow: 0 1px 0 #4b3fb3; }
  .green { background: #00b894; box-shadow: 0 5px 0 #00805f, 0 8px 12px rgba(0,0,0,0.25); }
  .red { background: #e17055; box-shadow: 0 5px 0 #a93f27, 0 8px 12px rgba(0,0,0,0.25); }
  .orange { background: #fdcb6e; color: #5a3e00; box-shadow: 0 5px 0 #c99a2e, 0 8px 12px rgba(0,0,0,0.25); }
  .green:active { box-shadow: 0 1px 0 #00805f; }
  .red:active { box-shadow: 0 1px 0 #a93f27; }
  .orange:active { box-shadow: 0 1px 0 #c99a2e; }

  ul { list-style: none; padding: 0; margin: 0; }
  .card {
    display: flex; align-items: center; gap: 14px; flex-wrap: wrap;
    background: #fff; border-radius: 16px; padding: 14px 16px; margin: 14px 0;
    box-shadow: 0 6px 0 #e3defa, 0 12px 22px rgba(0,0,0,0.18);
    transition: transform .25s, box-shadow .25s;
  }
  .card:hover {
    transform: translateY(-6px) rotateX(6deg) scale(1.02);
    box-shadow: 0 12px 0 #d3cbf6, 0 22px 30px rgba(0,0,0,0.28);
  }
  .avatar {
    width: 50px; height: 50px; border-radius: 50%; flex: none;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.4rem; font-weight: 800; color: #fff;
    background: radial-gradient(circle at 30% 25%, #a29bfe, #6c5ce7 60%, #4b3fb3);
    box-shadow: 0 5px 0 #3b3194, 0 8px 12px rgba(0,0,0,0.3);
  }
  .info { flex: 1; min-width: 150px; }
  .name { font-size: 1.15rem; font-weight: 800; }
  .phone { color: #636e72; font-size: .9rem; }
  .actions { display: flex; flex-wrap: wrap; align-items: center; }

  .badge { display: inline-block; padding: 3px 12px; border-radius: 20px; font-size: .8rem; font-weight: 800; color: #fff; }
  .b-present, .b-paid { background: #00b894; }
  .b-absent { background: #e17055; }
  .b-pending { background: #f39c12; }
  .b-none { background: #b2bec3; }

  .error { background: #ffe3e0; color: #c0392b; padding: 10px; border-radius: 10px; margin-bottom: 10px; font-weight: 700; }
  .empty { text-align: center; color: #636e72; padding: 15px; }
  .date { text-align: center; color: #fff; font-weight: 700; margin-bottom: 15px; }
</style>
"""

NAV = """
<nav>
  <a href="/">🎓 Students</a>
  <a href="/attendance">✅ Attendance</a>
  <a href="/fees">💰 Fees</a>
  <a class="logout" href="/logout">🚪 Logout</a>
</nav>
"""


def page(body, show_nav=True):
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>Tuition Class Manager</title>" + STYLE + "</head><body><div class='wrap'>"
        "<div class='title'>📚 Tuition Class Manager</div>"
        "<div class='subtitle'>Students • Attendance • Fees</div>"
        + (NAV if show_nav else "") + body + "</div></body></html>"
    )


def avatar(name):
    return "<div class='avatar'>" + str(escape(str(name)[:1].upper())) + "</div>"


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
        error = "<div class='error'>❌ Wrong username or password</div>"
    body = f"""
    <div class="panel">
      <h2>🔐 Teacher Login</h2>
      {error}
      <form method="POST">
        <input name="username" placeholder="Username" required>
        <input name="password" type="password" placeholder="Password" required>
        <button type="submit">Login</button>
      </form>
    </div>
    """
    return page(body, show_nav=False)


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

    body = """
    <div class="panel">
      <h2>➕ Add New Student</h2>
      <form method="POST" action="/add">
        <input name="name" placeholder="Student name" required>
        <input name="phone" placeholder="Phone" required>
        <button type="submit" class="green">Add Student</button>
      </form>
    </div>
    <ul>
    """
    for sid, name, phone in rows:
        body += f"""
        <li class="card">
          {avatar(name)}
          <div class="info">
            <div class="name">{escape(name)}</div>
            <div class="phone">📞 {escape(phone)}</div>
          </div>
          <a class="btn red" href="/delete/{sid}"
             onclick="return confirm('Delete this student?')">Delete</a>
        </li>"""
    if not rows:
        body += "<li class='empty'>No students yet. Add your first one! 🎒</li>"
    body += "</ul>"
    return page(body)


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

    body = f"<div class='date'>📅 {today}</div><ul>"
    for sid, name, present in rows:
        if present == 1:
            badge = "<span class='badge b-present'>Present</span>"
        elif present == 0:
            badge = "<span class='badge b-absent'>Absent</span>"
        else:
            badge = "<span class='badge b-none'>Not marked</span>"
        body += f"""
        <li class="card">
          {avatar(name)}
          <div class="info">
            <div class="name">{escape(name)}</div>
            {badge}
          </div>
          <form method="POST" action="/mark" class="actions">
            <input type="hidden" name="student_id" value="{sid}">
            <button name="present" value="1" class="green">Present</button>
            <button name="present" value="0" class="red">Absent</button>
          </form>
        </li>"""
    if not rows:
        body += "<li class='empty'>No students yet.</li>"
    body += "</ul>"
    return page(body)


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

    body = f"<div class='date'>🗓️ {month}</div><ul>"
    for sid, name, amount, paid in rows:
        if paid == 1:
            badge = f"<span class='badge b-paid'>Paid • Rs {amount}</span>"
        elif paid == 0:
            badge = f"<span class='badge b-pending'>PENDING • Rs {amount}</span>"
        else:
            badge = "<span class='badge b-none'>Fees not set</span>"
        body += f"""
        <li class="card">
          {avatar(name)}
          <div class="info">
            <div class="name">{escape(name)}</div>
            {badge}
          </div>
          <form method="POST" action="/fees/save" class="actions">
            <input type="hidden" name="student_id" value="{sid}">
            <input name="amount" type="number" placeholder="Amount" required style="width:110px">
            <button name="paid" value="1" class="green">Paid</button>
            <button name="paid" value="0" class="orange">Pending</button>
          </form>
        </li>"""
    if not rows:
        body += "<li class='empty'>No students yet.</li>"
    body += "</ul>"
    return page(body)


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