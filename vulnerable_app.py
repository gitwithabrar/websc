"""TRAINING APP: deliberately insecure.
Run only on your own computer, with fake data. Never put it online.
"""
import sqlite3
from flask import Flask, request, session, redirect, render_template_string

app = Flask(__name__)
app.secret_key = "dev-only-key"  # FLAW: hard-coded secret
DB = "notes.db"

PAGE = """<!doctype html><title>Student Notes (insecure)</title>
<style>body{font-family:system-ui;max-width:40rem;margin:2rem auto;padding:0 1rem}
input,textarea{display:block;width:100%;margin:.3rem 0;padding:.4rem}</style>
<h2>Student Notes: insecure training version</h2>
<a href="/">Notes</a> | <a href="/register">Register</a> |
<a href="/login">Login</a> | <a href="/logout">Logout</a><hr>"""


def db(sql, args=()):
    con = sqlite3.connect(DB)
    with con:
        rows = con.execute(sql, args).fetchall()
    con.close()
    return rows


def page(body, **data):
    return render_template_string(PAGE + body, **data)


def form(label):
    return f"""<h3>{label}</h3><form method="post">
    <input name="username" placeholder="Username" required>
    <input name="password" type="password" placeholder="Password" required>
    <button>{label}</button></form>"""


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        # FLAW: password stored as plain text
        db("INSERT INTO users(username, password) VALUES (?, ?)",
           (request.form["username"], request.form["password"]))
        return redirect("/login")
    return page(form("Register"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u, p = request.form["username"], request.form["password"]
        # FLAW: SQL injection (input pasted into the query)
        rows = db(f"SELECT id FROM users WHERE username='{u}' AND password='{p}'")
        if rows:
            session["uid"] = rows[0][0]
            return redirect("/")
        return page("<p>Wrong username or password.</p>" + form("Login"))
    return page(form("Login"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/", methods=["GET", "POST"])
def notes():
    if "uid" not in session:
        return redirect("/login")
    if request.method == "POST":  # FLAW: no CSRF token
        db("INSERT INTO notes(owner, body) VALUES (?, ?)",
           (session["uid"], request.form["body"]))
        return redirect("/")
    rows = db("SELECT id, body FROM notes WHERE owner=?", (session["uid"],))
    return page("""<form method="post"><textarea name="body" required></textarea>
    <button>Add note</button></form>
    <ul>{% for id, body in rows %}
    <li><a href="/note/{{ id }}">Note {{ id }}</a>: {{ body|safe }}</li>
    {% endfor %}</ul>""", rows=rows)  # FLAW: |safe allows stored XSS


@app.route("/note/<int:note_id>")
def note(note_id):
    if "uid" not in session:
        return redirect("/login")
    # FLAW: no ownership check (IDOR)
    rows = db("SELECT body FROM notes WHERE id=?", (note_id,))
    return page("<p>{{ body|safe }}</p>", body=rows[0][0] if rows else "Not found")


db("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)")
db("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, owner INTEGER, body TEXT)")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)  # this computer only
