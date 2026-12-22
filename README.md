# Web Application Security Lab: Vulnerable vs. Secure App

A small Flask notes app used to study common web security flaws and how to fix them.

> **Warning:** `vulnerable_app.py` is insecure on purpose. Run it only on your own computer, with fake data. Never deploy it online.

## Status

- [x] Vulnerable version (`vulnerable_app.py`)
- [ ] Secure version (`secure_app.py`)
- [ ] Retesting and results

## Features

Register, log in, add notes and view them.

## Setup

Requires Python 3.

```bash
pip install flask
python vulnerable_app.py
```

Open http://127.0.0.1:5000. The database (`notes.db`) is created automatically.

## Vulnerabilities and planned fixes

| Vulnerability | How to test | Fix |
|---|---|---|
| SQL injection | Log in as `alice' --` with any password (after registering `alice`) | Parameterized queries |
| Stored XSS | Add a note containing `<script>alert('XSS')</script>` | Output escaping |
| IDOR | As a second user, open `/note/1` | Ownership check |
| CSRF | Submit the note form from another local page | CSRF tokens |
| Plain-text passwords | Inspect `notes.db` | Password hashing |
| Hard-coded secret key | Read the source code | Environment variable |

## Tech stack

Python, Flask, SQLite

## Disclaimer

For education only. Test only systems you own or have permission to test.
