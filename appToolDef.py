import os
from flask import Flask, request, render_template_string
import hashlib
import math
import time
import requests

app = Flask(__name__)

@app.after_request
def secure_headers(response):
    response.headers['Server'] = 'MP-Lab'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Content-Security-Policy'] = "default-src 'self'"
    return response

# --- 1. DEFENDER DATA ---
USERS = {"mp": "MyStrongPass123!"}
attempts = {}
LOCKED = {}
MAX_TRIES = 5
LOCK_TIME = 60

# --- HTML ---
HTML = """
<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>MP Password Lab</title>
<style>
body{font-family:sans-serif;max-width:600px;margin:auto;padding:15px;background:#f4f4f4}
.card{background:white;padding:15px;border-radius:10px;margin-bottom:15px}
input{width:100%;padding:10px;margin:5px 0;box-sizing:border-box}
button{width:100%;padding:12px;background:#2563eb;color:white;border:none;border-radius:8px;font-size:16px}
.red{color:red}.green{color:green}.yellow{color:#b45309}
</style></head>
<body>
<h2>🔐 MP Password Lab</h2>

<div class="card">
<h3>1. Brute Force Defender - Test Login</h3>
<p>Try wrong password 5 times, it locks you out.</p>
<form method="POST" action="/login">
<input name="username" placeholder="Username (try: mp)" required>
<input type="password" name="password" placeholder="Password (try: MyStrongPass123!)" required>
<button>Login</button>
</form>
<p>{{ login_msg }}</p>
</div>

<div class="card">
<h3>2. Local Password Strength Lab</h3>
<form method="POST" action="/lab">
<input type="password" name="pwd" placeholder="Enter YOUR test password" required>
<button>Run Lab</button>
</form>
<p>{{ lab_msg }}</p>
</div>

<div class="card">
<h3>3. Leak Checker (HaveIBeenPwned)</h3>
<form method="POST" action="/leak">
<input type="password" name="pwd2" placeholder="Enter password to check leak" required>
<button>Check Leak</button>
</form>
<p>{{ leak_msg }}</p>
</div>

<p style="text-align:center;font-size:12px">Built by MP Programmer - For learning only</p>
</body></html>
"""

@app.route("/")
def home():
    return render_template_string(HTML, login_msg="", lab_msg="", leak_msg="")

@app.route("/login", methods=["POST"])
def login():
    u = request.form.get("username")
    p = request.form.get("password")
    now = time.time()

    if u in LOCKED and now < LOCKED[u]:
        msg = f"🔴 Account LOCKED. Wait {int(LOCKED[u]-now)}s"
        return render_template_string(HTML, login_msg=msg, lab_msg="", leak_msg="")

    attempts.setdefault(u, [])
    attempts[u] = [t for t in attempts[u] if now - t < 300]

    if USERS.get(u) == p:
        attempts[u] = []
        msg = "🟢 Login SUCCESS!"
    else:
        attempts[u].append(now)
        left = MAX_TRIES - len(attempts[u])
        if left <= 0:
            LOCKED[u] = now + LOCK_TIME
            msg = f"🔴 Too many tries! Locked for {LOCK_TIME}s"
        else:
            msg = f"🔴 Wrong password. {left} tries left."

    return render_template_string(HTML, login_msg=msg, lab_msg="", leak_msg="")

@app.route("/lab", methods=["POST"])
def lab():
    pwd = request.form.get("pwd", "")
    charset = 0
    if any(c.islower() for c in pwd): charset += 26
    if any(c.isupper() for c in pwd): charset += 26
    if any(c.isdigit() for c in pwd): charset += 10
    if any(not c.isalnum() for c in pwd): charset += 32

    entropy = len(pwd) * math.log2(charset) if charset else 0
    combos = 2 ** entropy
    h = hashlib.sha256(pwd.encode()).hexdigest()[:16]

    def fmt(sec):
        if sec < 60: return f"{sec:.1f} sec"
        if sec < 3600: return f"{sec/60:.1f} min"
        if sec < 86400: return f"{sec/3600:.1f} hours"
        if sec < 31536000: return f"{sec/86400:.1f} days"
        return f"{sec/31536000:,.1f} years"

    msg = f"Hash: {h}...<br>Length: {len(pwd)} | Entropy: {entropy:.1f} bits<br>"
    msg += f"Combinations: {combos:,.0f}<br>"
    msg += f"Phone: ~{fmt(combos/1000/2)}<br>"
    msg += f"Laptop: ~{fmt(combos/1000000/2)}<br>"
    msg += f"Hacker GPU: ~{fmt(combos/1000000000/2)}<br>"
    if entropy < 28: msg += "<b class='red'>Verdict: WEAK</b>"
    elif entropy < 50: msg += "<b class='yellow'>Verdict: MEDIUM</b>"
    else: msg += "<b class='green'>Verdict: STRONG</b>"

    return render_template_string(HTML, login_msg="", lab_msg=msg, leak_msg="")

@app.route("/leak", methods=["POST"])
def leak():
    pwd = request.form.get("pwd2", "")
    sha1 = hashlib.sha1(pwd.encode()).hexdigest().upper()
    prefix, suffix = sha1[:5], sha1[5:]
    try:
        res = requests.get(f"https://api.pwnedpasswords.com/range/{prefix}", timeout=10)
        found = 0
        for line in res.text.splitlines():
            s, c = line.split(":")
            if s == suffix:
                found = int(c)
                break
        if found > 0:
            msg = f"🔴 DANGER! Found in {found:,} leaks. Change it NOW."
        else:
            msg = "🟢 GOOD! Not found in known leaks."
    except Exception as e:
        msg = f"Could not check: {e}"

    return render_template_string(HTML, login_msg="", lab_msg="", leak_msg=msg)

if __name__ == "__main__":
    from waitress import serve
    serve(app, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))