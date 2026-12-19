from flask import Flask
import sqlite3

app = Flask(__name__)

@app.route("/")
def home():
    conn = sqlite3.connect("tuition.db")
    cur = conn.cursor()
    cur.execute("SELECT id, name, phone FROM students")
    rows = cur.fetchall()
    conn.close()

    html = "<h1>Tuition Class Manager</h1><ul>"
    for r in rows:
        html += f"<li>{r[1]} - {r[2]}</li>"
    html += "</ul>"
    return html

if __name__ == "__main__":
    app.run(debug=True)