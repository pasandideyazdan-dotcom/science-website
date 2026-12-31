
import os
import sqlite3
import secrets
import hmac
from datetime import datetime
from functools import wraps

from flask import (
    Flask, request, redirect, url_for,
    session, render_template_string, abort
)

app = Flask(__name__)

# ---------------- CONFIGURATION ----------------

app.secret_key = os.environ.get("SECRET_KEY")

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")

DATABASE = os.environ.get("DATABASE_PATH", "articles.db")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is not configured.")

if not ADMIN_PASSWORD:
    raise RuntimeError("ADMIN_PASSWORD is not configured.")

# ---------------- DATABASE ----------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    folder = os.path.dirname(os.path.abspath(DATABASE))
    os.makedirs(folder, exist_ok=True)

    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            content TEXT NOT NULL,
            image_url TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )
    """)

    # Upgrade older database versions if necessary
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(articles)").fetchall()
    ]

    if "image_url" not in columns:
        conn.execute(
            "ALTER TABLE articles ADD COLUMN image_url TEXT DEFAULT ''"
        )

    conn.commit()
    conn.close()


init_db()

# ---------------- SECURITY ----------------

def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def check_csrf():
    token = request.form.get("csrf_token", "")
    saved_token = session.get("csrf_token", "")

    if not saved_token or not hmac.compare_digest(token, saved_token):
        abort(400, description="Invalid security token")


@app.context_processor
def inject_csrf():
    return {"csrf_token": csrf_token}


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return func(*args, **kwargs)
    return wrapper


# ---------------- DESIGN ----------------

STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800&display=swap');

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Vazirmatn', sans-serif;
    background: #07111f;
    color: #edf5fa;
    line-height: 1.9;
}

.container {
    width: 90%;
    max-width: 1150px;
    margin: auto;
}

nav {
    background: rgba(7,17,31,.96);
    border-bottom: 1px solid rgba(69,228,208,.15);
    padding: 17px 0;
}

.nav-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 15px;
}

.logo {
    font-size: 23px;
    color: #45e4d0;
    font-weight: 800;
    text-decoration: none;
}

nav a, .nav-link {
    color: #c3d0dd;
    text-decoration: none;
    margin-left: 17px;
    font-size: 14px;
}

nav a:hover {
    color: #45e4d0;
}

.hero {
    padding: 90px 0;
    background:
        radial-gradient(circle at 15% 20%, #087e8530, transparent 35%),
        #07111f;
}

.tag {
    color: #45e4d0;
    background: #45e4d015;
    border: 1px solid #45e4d044;
    border-radius: 30px;
    display: inline-block;
    padding: 5px 17px;
    margin-bottom: 20px;
    font-size: 13px;
}

h1 {
    font-size: clamp(36px, 6vw, 64px);
    line-height: 1.5;
    margin-bottom: 10px;
}

h1 span, .accent {
    color: #45e4d0;
}

.founder {
    color: #45e4d0;
    font-size: 19px;
    margin-bottom: 18px;
    font-weight: 600;
}

.hero p {
    color: #aab9c9;
    max-width: 680px;
    margin-bottom: 25px;
}

section {
    padding: 65px 0;
}

.section-title {
    font-size: 29px;
    margin-bottom: 28px;
}

.cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 20px;
}

.card {
    background: linear-gradient(145deg, #101f31, #0b1726);
    border: 1px solid #ffffff12;
    border-radius: 15px;
    padding: 25px;
    transition: .25s;
}

.card:hover {
    transform: translateY(-5px);
    border-color: #45e4d077;
}

.card h3 {
    color: #45e4d0;
    margin-bottom: 10px;
}

.card p, .muted {
    color: #9aabbb;
    font-size: 14px;
}

.button {
    display: inline-block;
    background: #45e4d0;
    color: #07111f;
    padding: 10px 22px;
    border: 0;
    border-radius: 8px;
    text-decoration: none;
    font-family: inherit;
    font-weight: 700;
    cursor: pointer;
    font-size: 14px;
}

.button:hover {
    opacity: .85;
}

.button.secondary {
    background: #203449;
    color: white;
}

.button.danger {
    background: #a83248;
    color: white;
}

input, textarea, select {
    width: 100%;
    padding: 13px;
    margin: 8px 0 18px;
    background: #0b1929;
    color: white;
    border: 1px solid #294054;
    border-radius: 8px;
    font-family: inherit;
    font-size: 14px;
}

textarea {
    min-height: 230px;
    resize: vertical;
}

label {
    color: #c8d7e4;
    font-size: 14px;
}

.form-box {
    max-width: 750px;
    margin: 35px auto;
    padding: 30px;
    background: #101f31;
    border: 1px solid #ffffff12;
    border-radius: 15px;
}

.article-content {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    color: #c7d3df;
    line-height: 2.2;
    margin-top: 25px;
}

.article-image {
    width: 100%;
    max-height: 420px;
    object-fit: cover;
    border-radius: 13px;
    margin-top: 20px;
}

.article-meta {
    color: #8297aa;
    font-size: 13px;
    margin-top: 10px;
}

.admin-actions {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 18px;
}

footer {
    text-align: center;
    padding: 30px;
    color: #74869a;
    background: #050d18;
    font-size: 13px;
    margin-top: 60px;
}

footer span {
    color: #45e4d0;
}

@media(max-width:600px) {
    .hero { padding: 65px 0; }
    .form-box { padding: 20px; }
}
</style>
"""


def page(title, content):
    return render_template_string("""
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{{ title }} | دنیای علم</title>
        {{ style|safe }}
    </head>
    <body>
        <nav>
            <div class="container nav-content">
                <a class="logo" href="{{ url_for('home') }}">دنیای علم.</a>
                <div>
                    <a href="{{ url_for('home') }}">خانه</a>
                    <a href="{{ url_for('home') }}#articles">مقالات</a>
                    <a href="{{ url_for('admin_login') }}">مدیریت</a>
                </div>
            </div>
        </nav>

        {{ content|safe }}

        <footer>
            © 2026 دنیای علم |
            ساخته‌شده با <span>علاقه به دانش</span>
        </footer>
    </body>
    </html>
    """, title=title, content=content, style=STYLE)


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():
    conn = get_db()
    articles = conn.execute(
        "SELECT * FROM articles ORDER BY id DESC"
    ).fetchall()
    conn.close()

    content = render_template_string("""
    <section class="hero">
        <div class="container">
            <div class="tag">SCIENCE WORLD</div>

            <h1>
                به دنیای بی‌پایان
                <span>علم</span>
                خوش آمدید
            </h1>

            <div class="founder">دکتر یزدان پسندیده</div>

            <p>
                جایی برای کشف ناشناخته‌ها، شناخت جهان و
                درک عمیق‌تر شگفتی‌های علم؛ از زیست‌شناسی
                و پزشکی تا علوم اعصاب و فناوری.
            </p>

            <a href="#fields" class="button">کاوش در علم</a>
        </div>
    </section>

    <section id="fields">
        <div class="container">
            <h2 class="section-title">
                قلمروهای <span class="accent">دانش</span>
            </h2>

            <div class="cards">
                <div class="card">
                    <h3>🧬 زیست‌شناسی</h3>
                    <p>شناخت حیات، ژنتیک، سلول‌ها و تکامل.</p>
                </div>

                <div class="card">
                    <h3>🩺 پزشکی</h3>
                    <p>بررسی بدن انسان، بیماری‌ها و درمان‌ها.</p>
                </div>

                <div class="card">
                    <h3>🧠 علوم اعصاب</h3>
                    <p>کاوش در مغز، نورون‌ها، حافظه و یادگیری.</p>
                </div>

                <div class="card">
                    <h3>⚛️ فیزیک و فناوری</h3>
                    <p>قوانین طبیعت، فناوری‌های نوین و هوش مصنوعی.</p>
                </div>
            </div>
        </div>
    </section>

    <section id="articles">
        <div class="container">
            <h2 class="section-title">
                آخرین <span class="accent">مقالات</span>
            </h2>

            {% if articles %}
            <div class="cards">
                {% for article in articles %}
                <div class="card">
                    <div class="tag">{{ article.category }}</div>
                    <h3>{{ article.title }}</h3>
                    <p>{{ article.content[:170] }}...</p>
                    <p class="article-meta">{{ article.created_at }}</p>
                    <a class="button" href="{{ url_for('article_detail', article_id=article.id) }}">
                        مطالعه مقاله
                    </a>
                </div>
                {% endfor %}
            </div>
            {% else %}
            <div class="card">
                <h3>هنوز مقاله‌ای منتشر نشده است.</h3>
                <p>به‌زودی مطالب علمی در این بخش قرار می‌گیرند.</p>
            </div>
            {% endif %}
        </div>
    </section>

    <section>
        <div class="container">
            <h2 class="section-title">
                درباره <span class="accent">دنیای علم</span>
            </h2>
            <p class="muted">
                دنیای علم فضایی برای گسترش دانش، ترویج تفکر علمی
                و کشف شگفتی‌های جهان است.
            </p>
        </div>
    </section>
    """, articles=articles)

    return page("خانه", content)


# ---------------- ARTICLE PAGE ----------------

@app.route("/article/<int:article_id>")
def article_detail(article_id):
    conn = get_db()
    article = conn.execute(
        "SELECT * FROM articles WHERE id = ?",
        (article_id,)
    ).fetchone()
    conn.close()

    if article is None:
        abort(404)

    content = render_template_string("""
    <section>
        <div class="container">
            <div class="tag">{{ article.category }}</div>
            <h1>{{ article.title }}</h1>
            <p class="article-meta">{{ article.created_at }}</p>

            {% if article.image_url %}
            <img class="article-image"
                 src="{{ article.image_url }}"
                 alt="{{ article.title }}">
            {% endif %}

            <div class="article-content">{{ article.content }}</div>

            <br>
            <a class="button secondary" href="{{ url_for('home') }}">
                بازگشت به خانه
            </a>
        </div>
    </section>
    """, article=article)

    return page(article["title"], content)


# ---------------- ADMIN LOGIN ----------------

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    error = ""

    if request.method == "POST":
        check_csrf()

        password = request.form.get("password", "")

        if hmac.compare_digest(password, ADMIN_PASSWORD):
            session.clear()
            session["admin_logged_in"] = True
            csrf_token()
            return redirect(url_for("admin_dashboard"))

        error = "رمز عبور اشتباه است."

    content = render_template_string("""
    <div class="container">
        <div class="form-box">
            <h2 class="section-title">ورود به پنل مدیریت</h2>

            {% if error %}
            <p style="color:#ff7788">{{ error }}</p>
            {% endif %}

            <form method="POST">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">

                <label>رمز عبور مدیر</label>
                <input type="password" name="password"
                       placeholder="رمز عبور" required>

                <button class="button" type="submit">ورود</button>
            </form>
        </div>
    </div>
    """, error=error)

    return page("ورود مدیر", content)


# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin/dashboard")
@login_required
def admin_dashboard():
    conn = get_db()
    articles = conn.execute(
        "SELECT * FROM articles ORDER BY id DESC"
    ).fetchall()
    conn.close()

    content = render_template_string("""
    <section>
        <div class="container">
            <h1>پنل <span>مدیریت</span></h1>
            <p class="muted">مدیریت محتوای دنیای علم</p>

            <div class="admin-actions">
                <a class="button" href="{{ url_for('new_article') }}">
                    + نوشتن مقاله جدید
                </a>

                <form method="POST" action="{{ url_for('admin_logout') }}">
                    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                    <button class="button danger" type="submit">خروج</button>
                </form>
            </div>

            <br>
            <h2 class="section-title">مقالات منتشرشده</h2>

            {% if articles %}
            <div class="cards">
                {% for article in articles %}
                <div class="card">
                    <div class="tag">{{ article.category }}</div>
                    <h3>{{ article.title }}</h3>
                    <p class="article-meta">{{ article.created_at }}</p>

                    <div class="admin-actions">
                        <a class="button" href="{{ url_for('edit_article', article_id=article.id) }}">
                            ویرایش
                        </a>

                        <a class="button secondary"
                           href="{{ url_for('article_detail', article_id=article.id) }}">
                            مشاهده
                        </a>

                        <form method="POST"
                              action="{{ url_for('delete_article', article_id=article.id) }}"
                              onsubmit="return confirm('از حذف این مقاله مطمئنی؟')">
                            <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                            <button class="button danger" type="submit">حذف</button>
                        </form>
                    </div>
                </div>
                {% endfor %}
            </div>
            {% else %}
            <div class="card">هنوز مقاله‌ای ثبت نشده است.</div>
            {% endif %}
        </div>
    </section>
    """, articles=articles)

    return page("داشبورد مدیریت", content)


# ---------------- NEW ARTICLE ----------------

@app.route("/admin/new", methods=["GET", "POST"])
@login_required
def new_article():
    error = ""

    if request.method == "POST":
        check_csrf()

        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        article_content = request.form.get("content", "").strip()
        image_url = request.form.get("image_url", "").strip()

        if not title or not category or not article_content:
            error = "عنوان، دسته‌بندی و متن مقاله الزامی هستند."
        elif len(title) > 200 or len(article_content) > 100000:
            error = "حجم عنوان یا متن مقاله بیش از حد مجاز است."
        else:
            conn = get_db()
            conn.execute("""
                INSERT INTO articles
                (title, category, content, image_url, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                title,
                category,
                article_content,
                image_url,
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ))
            conn.commit()
            conn.close()

            return redirect(url_for("admin_dashboard"))

    content = render_template_string("""
    <div class="container">
        <div class="form-box">
            <h2 class="section-title">انتشار مقاله جدید</h2>

            {% if error %}
            <p style="color:#ff7788">{{ error }}</p>
            {% endif %}

            <form method="POST">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">

                <label>عنوان مقاله</label>
                <input name="title" maxlength="200" required>

                <label>دسته‌بندی</label>
                <select name="category" required>
                    <option value="">انتخاب دسته‌بندی</option>
                    <option>زیست‌شناسی</option>
                    <option>پزشکی</option>
                    <option>علوم اعصاب</option>
                    <option>فیزیک</option>
                    <option>فناوری و هوش مصنوعی</option>
                    <option>سایر علوم</option>
                </select>

                <label>لینک تصویر (اختیاری)</label>
                <input name="image_url" type="url"
                       placeholder="https://example.com/image.jpg">

                <label>متن مقاله</label>
                <textarea name="content" required></textarea>

                <button class="button" type="submit">انتشار مقاله</button>
                <a class="button secondary" href="{{ url_for('admin_dashboard') }}">بازگشت</a>
            </form>
        </div>
    </div>
    """, error=error)

    return page("مقاله جدید", content)


# ---------------- EDIT ARTICLE ----------------

@app.route("/admin/edit/<int:article_id>", methods=["GET", "POST"])
@login_required
def edit_article(article_id):
    conn = get_db()
    article = conn.execute(
        "SELECT * FROM articles WHERE id = ?",
        (article_id,)
    ).fetchone()

    if article is None:
        conn.close()
        abort(404)

    error = ""

    if request.method == "POST":
        check_csrf()

        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        article_content = request.form.get("content", "").strip()
        image_url = request.form.get("image_url", "").strip()

        if not title or not category or not article_content:
            error = "عنوان، دسته‌بندی و متن مقاله الزامی هستند."
        elif len(title) > 200 or len(article_content) > 100000:
            error = "حجم عنوان یا متن مقاله بیش از حد مجاز است."
        else:
            conn.execute("""
                UPDATE articles
                SET title=?, category=?, content=?, image_url=?
                WHERE id=?
            """, (
                title, category, article_content,
                image_url, article_id
            ))
            conn.commit()
            conn.close()

            return redirect(url_for("admin_dashboard"))

    conn.close()

    content = render_template_string("""
    <div class="container">
        <div class="form-box">
            <h2 class="section-title">ویرایش مقاله</h2>

            {% if error %}
            <p style="color:#ff7788">{{ error }}</p>
            {% endif %}

            <form method="POST">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">

                <label>عنوان مقاله</label>
                <input name="title" value="{{ article.title }}" maxlength="200" required>

                <label>دسته‌بندی</label>
                <select name="category" required>
                    {% for cat in categories %}
                    <option value="{{ cat }}"
                        {% if cat == article.category %}selected{% endif %}>
                        {{ cat }}
                    </option>
                    {% endfor %}
                </select>

                <label>لینک تصویر</label>
                <input name="image_url" type="url" value="{{ article.image_url or '' }}">

                <label>متن مقاله</label>
                <textarea name="content" required>{{ article.content }}</textarea>

                <button class="button" type="submit">ذخیره تغییرات</button>
                <a class="button secondary" href="{{ url_for('admin_dashboard') }}">بازگشت</a>
            </form>
        </div>
    </div>
    """, article=article, error=error, categories=[
        "زیست‌شناسی",
        "پزشکی",
        "علوم اعصاب",
        "فیزیک",
        "فناوری و هوش مصنوعی",
        "سایر علوم"
    ])

    return page("ویرایش مقاله", content)


# ---------------- DELETE ARTICLE ----------------

@app.route("/admin/delete/<int:article_id>", methods=["POST"])
@login_required
def delete_article(article_id):
    check_csrf()

    conn = get_db()
    conn.execute(
        "DELETE FROM articles WHERE id = ?",
        (article_id,)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))


# ---------------- LOGOUT ----------------

@app.route("/admin/logout", methods=["POST"])
@login_required
def admin_logout():
    check_csrf()
    session.clear()
    return redirect(url_for("admin_login"))


# ---------------- RUN ----------------

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
