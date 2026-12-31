
from flask import Flask, render_template_string
from flask import request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
import os
from functools import wraps
import sqlite3
from datetime import datetime
app = Flask(__name__)


app.secret_key = os.environ.get("SECRET_KEY")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return func(*args, **kwargs)
    return wrapper
import hmac
@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    error = ""

    if request.method == "POST":
        password = request.form.get("password", "")

        if ADMIN_PASSWORD and hmac.compare_digest(password, ADMIN_PASSWORD):
            session.clear()
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))
        else:
            error = "رمز عبور اشتباه است."

    return render_template_string("""
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>ورود مدیر</title>
    </head>
    <body style="background:#101827;color:white;font-family:Arial;text-align:center;padding:80px;">
        <h2>ورود به پنل مدیریت دنیای علم</h2>
        <form method="POST">
            <input type="password" name="password" placeholder="رمز عبور مدیر" required>
            <button type="submit">ورود</button>
        </form>
        <p>{{ error }}</p>
    </body>
    </html>
    """, error=error)

@app.route("/admin/dashboard")
@login_required
def admin_dashboard():
    return """
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>پنل مدیریت دنیای علم</title>
    </head>
    <body style="background:#101827;color:white;font-family:Arial;text-align:center;padding:60px;">
        <h1>پنل مدیریت دنیای علم</h1>
        <h3>به بخش مدیریت خوش آمدی</h3>
        <p>اینجا محل مدیریت و انتشار مقاله‌ها خواهد بود.</p>
    </body>
    </html>
    """
DATABASE = "articles.db"

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()




init_db()
HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>دنیای علم | وب‌سایت یزدان</title>

<style>
* { box-sizing: border-box; }

body {
    margin: 0;
    font-family: Tahoma, sans-serif;
    background: #101827;
    color: white;
}

header {
    background: #172438;
    padding: 22px 8%;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

header h2 { color: #45d6b5; }

nav a {
    color: white;
    text-decoration: none;
    margin: 10px;
}

.hero {
    text-align: center;
    padding: 90px 20px;
    background: linear-gradient(135deg, #173b55, #101827);
}

.hero h1 {
    font-size: 38px;
    color: #45d6b5;
}

.hero p {
    color: #c5d2df;
    line-height: 2;
}

.container {
    max-width: 1000px;
    margin: 40px auto;
    padding: 20px;
}

.cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 20px;
}

.card {
    background: #1c2b40;
    padding: 25px;
    border-radius: 14px;
    border: 1px solid #30465d;
}

.card h3 { color: #45d6b5; }

.card p {
    color: #bdc9d7;
    line-height: 1.9;
}

footer {
    text-align: center;
    padding: 25px;
    color: #8fa2b7;
}
</style>
</head>

<body>

<header>
    <h2>🔬 دنیای علم</h2>
    <nav>
        <a href="/">خانه</a>
        <a href="#science">علوم</a>
        <a href="#about">درباره ما</a>
    </nav>
</header>

<section class="hero">
    <h1>به دنیای علم خوش آمدی</h1>
    <p>
        جایی برای کشف زیست‌شناسی، پزشکی و فناوری
        <br>
        علم، آغاز فهم جهان است.
    </p>
</section>

<section class="container" id="science">
    <h2>موضوعات علمی</h2>

    <div class="cards">

        <div class="card">
            <h3>🧬 زیست‌شناسی</h3>
            <p>از ساختار سلول تا ژنتیک و مولکول‌های حیات.</p>
        </div>

        <div class="card">
            <h3>🫀 پزشکی</h3>
            <p>آشنایی با اندام‌ها، بیماری‌ها و بدن انسان.</p>
        </div>

        <div class="card">
            <h3>🧠 علوم اعصاب</h3>
            <p>بررسی مغز، نورون‌ها و سیستم عصبی.</p>
        </div>

    </div>
</section>

<footer id="about">
    ساخته شده با Python و Flask
</footer>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

