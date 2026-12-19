\# Tuition Class Manager



A web app for small tuition classes to manage students, daily attendance and monthly fees.



\## Features



\- Login with hashed passwords (sessions)

\- Add and delete students

\- Daily attendance (Present / Absent)

\- Monthly fees with Paid / Pending status



\## Screenshots



\### Students

!\[Students](screenshots/home1.png)

!\[Students](screenshots/home2.png)



\### Attendance

!\[Attendance](screenshots/attendance.png)



\### Fees

!\[Fees](screenshots/fees.png)



\## Tech stack



\- Python, Flask

\- SQLite



\## How to run



1\. Install Python 3

2\. Install Flask: `python -m pip install flask`

3\. Create the database and tables: `python db.py`

4\. Create an admin user (see `create\_user` in `db.py`)

5\. Start the app: `python app.py`

6\. Open http://127.0.0.1:5000



\## Roadmap



\- \[ ] Pending fees report

\- \[ ] Tests and GitHub Actions

\- \[ ] Deploy with a live demo link

