# 🔐 MP Password Lab

A cybersecurity lab I built, attacked, and fixed myself — running on my phone with Termux + Python.

### What It Does
1. **Brute Force Defender** — Try wrong password 5 times, it locks you out for 60s.
2. **Password Strength Lab** — Test YOUR password, see how long it would take a hacker to crack it.
3. **Leak Checker** — Checks if your password is in a known breach list.

### Security Audit I Did On My Own App
- Nmap found `Werkzeug 3.1.9 / Python 3.14.10` leaked — Fixed with Waitress + `Server: MP-Lab`
- Missing `X-Frame-Options` — Fixed with `DENY`
- Missing `X-Content-Type-Options` — Fixed with `nosniff`
- Missing `Content-Security-Policy` — Fixed with `default-src 'self'`
- Brute Force Attack — Proved lockout works: 5 wrong tries = `Account LOCKED`

### How To Run
```bash
pip install flask waitress
python appToolDef.py
