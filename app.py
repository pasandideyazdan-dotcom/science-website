
import os
import hmac
import secrets
from datetime import datetime
from functools import wraps

import psycopg
from psycopg.rows import dict_row

from flask import (
    Flask,
    request,
    redirect,
    url_for,
    session,
    render_template_string,
    abort,
)

# ---------------- CONFIGURATION ----------------

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
DATABASE_URL = os.environ.get("DATABASE_URL", "")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is not configured.")

if not ADMIN_PASSWORD:
    raise RuntimeError("ADMIN_PASSWORD is not configured.")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not configured.")

# Render may provide postgres:// URLs.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://", "postgresql://", 1
    )


# ---------------- DATABASE ----------------

def get_db():
    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    )


def init_db():
    conn = get_db()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id BIGSERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                content TEXT NOT NULL,
                image_url TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()
    finally:
        conn.close()


init_db()


# ---------------- SECURITY ----------------

def get_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def check_csrf():
    submitted = request.form.get("csrf_token", "")
    saved = session.get("csrf_token", "")

    if not saved or not hmac.compare_digest(submitted, saved):
        abort(400, "درخواست نامعتبر است. صفحه را دوباره بارگذاری کنید.")


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin"))
        return func(*args, **kwargs)
    return wrapper


# ---------------- DESIGN ----------------

STYLE = """
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800;900&display=swap');

:root {
    --bg: #07111f;
    --panel: #101f31;
    --panel2: #14283c;
    --text: #edf7ff;
    --muted: #9aafc2;
    --accent: #20d6c2;
    --accent2: #0eaa9b;
    --border: rgba(255,255,255,.09);
}

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background:
        radial-gradient(circle at 85% 5%, rgba(32,214,194,.10), transparent 30%),
        radial-gradient(circle at 5% 40%, rgba(25,100,180,.10), transparent 30%),
        var(--bg);
    color: var(--text);
    font-family: 'Vazirmatn', sans-serif;
    direction: rtl;
    line-height: 1.9;
}

a {
    color: inherit;
    text-decoration: none;
}

.container {
    width: min(1120px, 92%);
    margin: auto;
}

nav {
    border-bottom: 1px solid var(--border);
    background: rgba(7,17,31,.85);
    backdrop-filter: blur(14px);
    position: sticky;
    top: 0;
    z-index: 10;
}

.nav-inner {
    min-height: 75px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
}

.logo {
    font-size: 23px;
    font-weight: 900;
    color: var(--accent);
}

.nav-links {
    display: flex;
    gap: 22px;
    color: var(--muted);
    font-size: 14px;
}

.nav-links a:hover {
    color: var(--accent);
}

.hero {
    padding: 100px 0 90px;
    text-align: center;
}

.eyebrow {
    color: var(--accent);
    font-size: 14px;
    letter-spacing: 2px;
}

.hero h1 {
    font-size: clamp(35px, 6vw, 64px);
    line-height: 1.4;
    margin: 15px 0;
    font-weight: 900;
}

.hero h1 span {
    color: var(--accent);
}

.hero p {
    color: var(--muted);
    max-width: 650px;
    margin: 15px auto 30px;
}

.button {
    display: inline-block;
    padding: 11px 24px;
    border-radius: 12px;
    background: var(--accent);
    color: #04151a;
    font-weight: 800;
    border: none;
    font-family: inherit;
    cursor: pointer;
    font-size: 14px;
}

.button:hover {
    background: #69f0df;
}

.button.secondary {
    background: var(--panel2);
    color: var(--text);
    border: 1px solid var(--border);
}

.section {
    padding: 35px 0 70px;
}

.section-title {
    font-size: 25px;
    font-weight: 800;
    margin-bottom: 8px;
}

.section-subtitle {
    color: var(--muted);
    margin-top: 0;
}

.categories {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 15px;
    margin: 25px 0 45px;
}

.category {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 17px;
    padding: 22px;
    transition: .2s;
}

.category:hover {
    transform: translateY(-4px);
    border-color: var(--accent);
}

.category strong {
    display: block;
    color: var(--accent);
    font-size: 17px;
}

.category small {
    color: var(--muted);
}

.articles {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 20px;
    margin-top: 25px;
}

.article-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 18px;
    overflow: hidden;
    transition: .2s;
}

.article-card:hover {
    transform: translateY(-4px);
    border-color: rgba(32,214,194,.5);
}

.article-card img {
    width: 100%;
    height: 180px;
    object-fit: cover;
    background: var(--panel2);
}

.article-card .card-body {
    padding: 20px;
}

.tag {
    color: var(--accent);
    font-size: 12px;
}

.article-card h3 {
    margin: 8px 0;
    font-size: 18px;
}

.article-card p {
    color: var(--muted);
    font-size: 13px;
}

.read-more {
    color: var(--accent);
    font-size: 13px;
    font-weight: 700;
}

.article-content {
    background: var(--panel);
    border: 1px solid var(--border);
    padding: 30px;
    border-radius: 18px;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.article-image {
    width: 100%;
    max-height: 420px;
    object-fit: cover;
    border-radius: 18px;
    margin: 20px 0;
}

.founder {
    background: linear-gradient(120deg, #102b3b, #102033);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 35px;
    text-align: center;
    margin: 30px 0 65px;
}

.founder h2 {
    color: var(--accent);
}

footer {
    border-top: 1px solid var(--border);
    padding: 25px 0;
    color: var(--muted);
    text-align: center;
    font-size: 13px;
}

.form-box {
    max-width: 650px;
    margin: 55px auto;
    background: var(--panel);
    padding: 30px;
    border-radius: 20px;
    border: 1px solid var(--border);
}

input, textarea, select {
    width: 100%;
    padding: 13px;
    margin: 8px 0 18px;
    background: #081625;
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 10px;
    font-family: inherit;
    font-size: 14px;
}

textarea {
    min-height: 250px;
    resize: vertical;
}

label {
    color: var(--muted);
    font-size: 13px;
}

.admin-table {
    width: 100%;
    border-collapse: collapse;
    background: var(--panel);
    border-radius: 14px;
    overflow: hidden;
}

.admin-table th, .admin-table td {
    padding: 13px;
    border-bottom: 1px solid var(--border);
    text-align: right;
}

.admin-table th {
    color: var(--accent);
}

.admin-table td {
    font-size: 13px;
}

.admin-actions {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
}

.danger {
    color: #ff7777;
}
/* 3D NEURON BACKGROUND */

#neuron-bg {
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 0;
    pointer-events: none;
    opacity: 0.75;
}

.hero,
.section,
.founder,
main,
footer {
    position: relative;
    z-index: 1;
}

nav {
    z-index: 10;
}
@media(max-width:650px) {
    .nav-links {
        gap: 10px;
        font-size: 12px;
    }

    .hero {
        padding: 65px 0;
    }

    .form-box {
        padding: 20px;
    }

    .admin-table {
        font-size: 12px;
    }
}
/* ===== FUTURISTIC SCIENCE DESIGN ===== */

:root {
    --bg: #03101f;
    --panel: rgba(9,  thirty, 52, .78);
    --panel2: #0b2940;
    --text: #effaff;
    --muted: #a4bdcf;
    --accent: #35e6ff;
    --accent2: #00bfae;
    --border: rgba(53, 230, 255, .22);
}

body {
    background:
        radial-gradient(ellipse at 50% 0%, rgba(0, 160, 220, .16), transparent 45%),
        radial-gradient(circle at 5% 45%, rgba(0, 210, 255, .10), transparent 30%),
        #03101f;
}

nav {
    background: rgba(3, 13, 27, .82);
    border-bottom: 1px solid rgba(53, 230, 255, .25);
    backdrop-filter: blur(20px);
}

.logo {
    color: #55edff;
    text-shadow: 0 0 18px rgba(53, 230, 255, .5);
}

.nav-links a {
    transition: .25s ease;
}

.nav-links a:hover {
    color: #55edff;
    text-shadow: 0 0 12px #35e6ff;
}

.hero {
    padding: 105px 0 85px;
}

.eyebrow {
    display: inline-block;
    padding: 7px 20px;
    border: 1px solid rgba(53, 230, 255, .5);
    border-radius: 30px;
    background: rgba(0, 190, 230, .08);
    box-shadow: 0 0 20px rgba(53, 230, 255, .12);
}

.hero h1 {
    text-shadow: 0 0 30px rgba(53, 230, 255, .12);
}

.hero h1 span {
    color: #35e6ff;
    text-shadow: 0 0 20px rgba(53, 230, 255, .45);
}

.button {
    border-radius: 30px;
    background: linear-gradient(120deg, #35e6ff, #00bfae);
    box-shadow: 0 0 22px rgba(53, 230, 255, .3);
    transition: .3s ease;
}

.button:hover {
    transform: translateY(-3px);
    box-shadow: 0 0 32px rgba(53, 230, 255, .55);
}

.category {
    position: relative;
    overflow: hidden;
    background: rgba(10, 35, 57, .72);
    border: 1px solid rgba(53, 230, 255, .25);
    border-radius: 20px;
    backdrop-filter: blur(12px);
    transition: .3s ease;
    text-align: center;
}

.category:hover {
    transform: translateY(-7px);
    border-color: #35e6ff;
    box-shadow: 0 0 25px rgba(53, 230, 255, .2);
    background: rgba(12, 53, 78, .85);
}

.category-icon {
    display: block;
    font-size: 38px;
    margin-bottom: 10px;
    filter: drop-shadow(0 0 10px rgba(53, 230, 255, .55));
}

.category strong {
    color: #eafaff;
}

.article-card,
.article-content,
.founder,
.form-box {
    background: rgba(8, 29, 49, .82);
    border: 1px solid rgba(53, 230, 255, .22);
    border-radius: 20px;
    backdrop-filter: blur(12px);
}

.article-card {
    transition: .3s ease;
}

.article-card:hover {
    transform: translateY(-6px);
    border-color: #35e6ff;
    box-shadow: 0 8px 30px rgba(0, 190, 255, .15);
}

.section-title {
    color: #eafaff;
}

.section-title::after {
    content: "";
    display: block;
    width: 75px;
    height: 3px;
    margin-top: 10px;
    border-radius: 5px;
    background: #35e6ff;
    box-shadow: 0 0 12px #35e6ff;
}

.founder {
    box-shadow: 0 0 35px rgba(0, 190, 255, .08);
}

footer {
    border-top: 1px solid rgba(53, 230, 255, .25);
    background: rgba(3, 13, 27, .55);
}

input, textarea, select {
    background: rgba(3, 17, 32, .9);
    border-color: rgba(53, 230, 255, .2);
}

input:focus, textarea:focus, select:focus {
    outline: none;
    border-color: #35e6ff;
    box-shadow: 0 0 12px rgba(53, 230, 255, .15);
}

#neuron-bg {
    opacity: .85;
}

@media(max-width:650px) {
    .hero {
        padding: 65px 0;
    }

    .category {
        padding: 17px;
    }

    .category-icon {
        font-size: 30px;
    }

    .nav-inner {
        flex-wrap: wrap;
        padding: 12px 0;
    }
}
"""


def page(content, title="دنیای علم"):
    return render_template_string("""
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{{ title }}</title>
        <style>{{ style|safe }}</style>
    </head>
    <body>
      <canvas id="neuron-bg"></canvas>
        <nav>
           <div class="nav-links">
    <a href="{{ url_for('home') }}">خانه</a>
    <a href="{{ url_for('home') }}#articles">مقالات</a>
    <a href="{{ url_for('home') }}#about">درباره ما</a>
    <a href="{{ url_for('admin') }}">🔐 ورود مدیر</a>
</div>
            </div>
        </nav>
       <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
        {{ content|safe }}
        <footer>
            <div class="container">
                دنیای علم | جایی برای کشف، یادگیری و دانستن
            </div>
        </footer>
        

<script>
(() => {
    const canvas = document.getElementById("neuron-bg");
    if (!canvas || !window.THREE) return;

    const scene = new THREE.Scene();

    const camera = new THREE.PerspectiveCamera(
        65, window.innerWidth / window.innerHeight, 0.1, 1000
    );
    camera.position.z = 35;

    const renderer = new THREE.WebGLRenderer({
        canvas,
        alpha: true,
        antialias: true
    });

    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
    renderer.setSize(window.innerWidth, window.innerHeight);

    const count = window.innerWidth < 700 ? 35 : 65;
    const neurons = [];

    for (let i = 0; i < count; i++) {
        neurons.push({
            x: (Math.random() - 0.5) * 42,
            y: (Math.random() - 0.5) * 25,
            z: (Math.random() - 0.5) * 18,
            vx: (Math.random() - 0.5) * 0.012,
            vy: (Math.random() - 0.5) * 0.012,
            vz: (Math.random() - 0.5) * 0.008
        });
    }

    const pointGeometry = new THREE.BufferGeometry();
    const pointPositions = new Float32Array(count * 3);

    pointGeometry.setAttribute(
        "position",
        new THREE.BufferAttribute(pointPositions, 3)
    );

    const points = new THREE.Points(
        pointGeometry,
        new THREE.PointsMaterial({
            color: 0x20d6c2,
            size: 0.28,
            transparent: true,
            opacity: 0.95
        })
    );

    scene.add(points);

    const lineGeometry = new THREE.BufferGeometry();
    const linePositions = new Float32Array(count * count * 6);

    lineGeometry.setAttribute(
        "position",
        new THREE.BufferAttribute(linePositions, 3)
    );

    const lines = new THREE.LineSegments(
        lineGeometry,
        new THREE.LineBasicMaterial({
            color: 0x16bfae,
            transparent: true,
            opacity: 0.25
        })
    );

    scene.add(lines);

    function animate() {
        requestAnimationFrame(animate);

        let vertexCount = 0;

        neurons.forEach((n, i) => {
            n.x += n.vx;
            n.y += n.vy;
            n.z += n.vz;

            if (Math.abs(n.x) > 22) n.vx *= -1;
            if (Math.abs(n.y) > 13) n.vy *= -1;
            if (Math.abs(n.z) > 10) n.vz *= -1;

            pointPositions[i * 3] = n.x;
            pointPositions[i * 3 + 1] = n.y;
            pointPositions[i * 3 + 2] = n.z;

            for (let j = i + 1; j < count; j++) {
                const other = neurons[j];

                const dx = n.x - other.x;
                const dy = n.y - other.y;
                const dz = n.z - other.z;

                if (dx * dx + dy * dy + dz * dz < 49) {
                    const k = vertexCount * 3;

                    linePositions[k] = n.x;
                    linePositions[k + 1] = n.y;
                    linePositions[k + 2] = n.z;

                    linePositions[k + 3] = other.x;
                    linePositions[k + 4] = other.y;
                    linePositions[k + 5] = other.z;

                    vertexCount += 2;
                }
            }
        });

        pointGeometry.attributes.position.needsUpdate = true;
        lineGeometry.attributes.position.needsUpdate = true;
        lineGeometry.setDrawRange(0, vertexCount);

        points.rotation.y += 0.00025;
        lines.rotation.y = points.rotation.y;

        renderer.render(scene, camera);
    }

    window.addEventListener("resize", () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });

    animate();
})();
</script>

    </body>
    </html>
    """, content=content, title=title, style=STYLE)
# ---------------- KNOWLEDGE DOMAINS ----------------

CATEGORIES = [
    {
        "name": "زیست‌شناسی",
        "icon": "🧬",
        "description": "رازهای حیات، سلول‌ها و موجودات زنده"
    },
    {
        "name": "پزشکی",
        "icon": "🫀",
        "description": "بدن انسان، بیماری‌ها و درمان"
    },
    {
        "name": "علوم اعصاب",
        "icon": "🧠",
        "description": "مغز، نورون‌ها و سیستم عصبی"
    },
    {
        "name": "بیوتکنولوژی",
        "icon": "🔬",
        "description": "مهندسی ژنتیک و فناوری زیستی"
    },
    {
        "name": "فناوری",
        "icon": "⚙️",
        "description": "نوآوری‌ها و فناوری‌های آینده"
    },
    {
        "name": "ژنتیک",
        "icon": "🧪",
        "description": "DNA، وراثت و ژنوم"
    },
    {
        "name": "شیمی",
        "icon": "⚗️",
        "description": "مولکول‌ها و واکنش‌های شیمیایی"
    },
    {
        "name": "فیزیک",
        "icon": "🌌",
        "description": "قوانین طبیعت و جهان"
    }
]

# ---------------- HOME ----------------

@app.route("/")
def home():
    conn = get_db()
    try:
        articles = conn.execute(
            "SELECT * FROM articles ORDER BY id DESC"
        ).fetchall()
    finally:
        conn.close()

    cards = ""

    for article in articles:
        image = ""
        if article["image_url"]:
            image = f'<img src="{article["image_url"]}" alt="تصویر مقاله">'

        excerpt = article["content"][:150]

        cards += f"""
        <article class="article-card">
            {image}
            <div class="card-body">
                <span class="tag">{article["category"]}</span>
                <h3>{article["title"]}</h3>
                <p>{excerpt}</p>
                <a class="read-more"
                   href="{url_for('article', article_id=article['id'])}">
                   مطالعه مقاله ←
                </a>
            </div>
        </article>
        """

    if not cards:
        cards = """
        <p class="section-subtitle">
            هنوز مقاله‌ای منتشر نشده است. به‌زودی مطالب علمی جدید اضافه می‌شوند.
        </p>
        """

    content = f"""
    <header class="hero">
        <div class="container">
            <div class="eyebrow">SCIENCE • KNOWLEDGE • DISCOVERY</div>
            <h1>به دنیای <span>علم</span> خوش آمدید</h1>
            <p>
                علم، پنجره‌ای به سوی ناشناخته‌هاست.
                اینجا با دنیای زیست‌شناسی، پزشکی، فناوری و کشفیات علمی همراه شوید.
            </p>
            <a class="button" href="#articles">مطالعه مقالات</a>
        </div>
    </header>

    <main class="container">
        <section class="section">
            <h2 class="section-title">قلمروهای دانش</h2>
            <p class="section-subtitle">در شاخه‌های مختلف علم کاوش کنید.</p>

         <div class="categories">
    {''.join(
        f"""
        <a class="category" href="{url_for('category_page', category=cat['name'])}">
            <span class="category-icon">{cat['icon']}</span>
            <strong>{cat['name']}</strong>
            <small>{cat['description']}</small>
        </a>
        """
        for cat in CATEGORIES
    )}
</div>
        </section>

        <section class="section" id="articles">
            <h2 class="section-title">آخرین مقالات</h2>
            <p class="section-subtitle">تازه‌ترین مطالب منتشرشده در دنیای علم</p>
            <div class="articles">{cards}</div>
        </section>

        <section class="founder" id="about">
            <h2>دکتر یزدان پسندیده</h2>
            <p>
                بنیان‌گذار دنیای علم؛
                با هدف گسترش دانش، کنجکاوی و علاقه به کشف جهان.
            </p>
        </section>
    </main>
    """

    return page(content)


# ---------------- ARTICLE PAGE ----------------
@app.route("/category/<path:category>")

@app.route("/category/<path:category>")
def category_page(category):
    selected = next(
        (cat for cat in CATEGORIES if cat["name"] == category),
        None
    )

    if selected is None:
        abort(404)

    conn = get_db()
    try:
        articles = conn.execute(
            "SELECT * FROM articles WHERE category = %s ORDER BY id DESC",
            (category,)
        ).fetchall()
    finally:
        conn.close()

    article_cards = ""

    for article in articles:
        article_cards += f"""
        <a class="article-card" href="{url_for('article', article_id=article['id'])}">
            <div class="article-card-content">
                <span class="article-category">{article['category']}</span>
                <h3>{article['title']}</h3>
            </div>
        </a>
        """

    if not articles:
        article_cards = """
        <div class="bio-empty">
            <span>🧬</span>
            <h3>هنوز مقاله‌ای منتشر نشده است</h3>
            <p>به‌زودی پژوهش‌ها و مطالب تازه‌ای در این بخش قرار می‌گیرند.</p>
        </div>
        """
    dna_script = """
<script>
(function () {
    const canvas = document.getElementById("dna-3d");
    if (!canvas || !window.THREE) return;

    const scene = new THREE.Scene();

    const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
    camera.position.z = 9;

    const renderer = new THREE.WebGLRenderer({
        canvas: canvas,
        alpha: true,
        antialias: true
    });

    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

    const group = new THREE.Group();
    scene.add(group);

    const material1 = new THREE.MeshStandardMaterial({
        color: 0x20d6c2,
        emissive: 0x087f83
    });

    const material2 = new THREE.MeshStandardMaterial({
        color: 0x9b6cff,
        emissive: 0x432080
    });

    const rungMaterial = new THREE.MeshStandardMaterial({
        color: 0x9be7ff,
        emissive: 0x145577
    });

    scene.add(new THREE.AmbientLight(0xffffff, 1.5));

    const points1 = [];
    const points2 = [];

    for (let i = 0; i <= 100; i++) {
        const t = i / 100;
        const angle = t * Math.PI * 6;
        const y = (t - 0.5) * 7;

        const a = new THREE.Vector3(
            Math.cos(angle) * 1.2, y, Math.sin(angle) * 1.2
        );

        const b = new THREE.Vector3(
            -Math.cos(angle) * 1.2, y, -Math.sin(angle) * 1.2
        );

        points1.push(a);
        points2.push(b);

        if (i % 5 === 0) {
            const rung = new THREE.Mesh(
                new THREE.CylinderGeometry(0.025, 0.025, 1, 8),
                rungMaterial
            );

            rung.position.copy(a).add(b).multiplyScalar(0.5);
            rung.scale.y = a.distanceTo(b);
            rung.quaternion.setFromUnitVectors(
                new THREE.Vector3(0, 1, 0),
                b.clone().sub(a).normalize()
            );

            group.add(rung);
        }
    }

    function addStrand(points, material) {
        const curve = new THREE.CatmullRomCurve3(points);
        const geometry = new THREE.TubeGeometry(curve, 300, 0.04, 8, false);
        group.add(new THREE.Mesh(geometry, material));
    }

    addStrand(points1, material1);
    addStrand(points2, material2);

    let dragging = false;
    let previousX = 0;
    let previousY = 0;

    canvas.addEventListener("pointerdown", function (event) {
        dragging = true;
        previousX = event.clientX;
        previousY = event.clientY;
        canvas.setPointerCapture(event.pointerId);
    });

    canvas.addEventListener("pointermove", function (event) {
        if (!dragging) return;

        group.rotation.y += (event.clientX - previousX) * 0.01;
        group.rotation.x += (event.clientY - previousY) * 0.01;

        previousX = event.clientX;
        previousY = event.clientY;
    });

    canvas.addEventListener("pointerup", function () {
        dragging = false;
    });

    canvas.addEventListener("pointercancel", function () {
        dragging = false;
    });

    function resize() {
        const width = canvas.clientWidth;
        const height = canvas.clientHeight;

        if (!width || !height) return;

        camera.aspect = width / height;
        camera.updateProjectionMatrix();
        renderer.setSize(width, height, false);
    }

    window.addEventListener("resize", resize);
    resize();

    function animate() {
        requestAnimationFrame(animate);

        if (!dragging) group.rotation.y += 0.004;

        renderer.render(scene, camera);
    }

    animate();
})();
</script>
    """
    if category == "زیست‌شناسی":

        content = f"""
        <style>
        .bio-page {{
            padding-top: 25px;
        }}

        .bio-hero {{
            position: relative;
            overflow: hidden;
            padding: 45px 25px;
            border: 1px solid rgba(32,214,194,.25);
            border-radius: 24px;
            background: linear-gradient(120deg, #102b40, #071827);
            text-align: center;
        }}

        .bio-hero h1 {{
            font-size: clamp(30px, 5vw, 48px);
            color: #35e5d0;
            margin-bottom: 12px;
        }}

        .bio-hero p {{
            color: #b7cad8;
            line-height: 2;
        }}

        .bio-visual {{
            height: 230px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 55px;
            margin: 25px auto;
        }}

        .bio-cell {{
            width: 145px;
            height: 145px;
            border-radius: 50%;
            position: relative;
            background: radial-gradient(circle, #1c7280 0%, #125064 55%, #0b293c 75%);
            border: 3px solid #36d9d0;
            box-shadow: 0 0 30px rgba(32,214,194,.35);
            animation: cell-float 4s ease-in-out infinite;
        }}

        .bio-nucleus {{
            position: absolute;
            width: 48px;
            height: 48px;
            border-radius: 50%;
            background: #b46aff;
            top: 45px;
            left: 45px;
            box-shadow: 0 0 20px #b46aff;
            animation: nucleus-pulse 2s infinite alternate;
        }}

        .bio-organelle {{
            position: absolute;
            width: 18px;
            height: 9px;
            border-radius: 50%;
            background: #f5c66a;
        }}

        .bio-organelle.one {{ top: 25px; left: 28px; }}
        .bio-organelle.two {{ bottom: 30px; right: 20px; }}
        .bio-organelle.three {{ top: 65px; right: 12px; }}
        .dna-3d-container {{
            width: 100%;
            max-width: 420px;
            height: 280px;
            position: relative;
            margin: auto;
            border-radius: 20px;
            overflow: hidden;
            background: radial-gradient(
                circle,
                rgba(32,214,194,.12),
                transparent 70%
            );
        }}

        #dna-3d {{
            width: 100%;
            height: 100%;
            display: block;
            cursor: grab;
            touch-action: pan-y;
        }}

        #dna-3d:active {{
            cursor: grabbing;
        }}

        .dna-3d-label {{
            position: absolute;
            bottom: 10px;
            width: 100%;
            text-align: center;
            color: #35e5d0;
            font-size: 11px;
            letter-spacing: 3px;
            pointer-events: none;
        }}
        

        .bio-section-title {{
            margin: 45px 0 20px;
            color: #35e5d0;
            font-size: 25px;
        }}

        .bio-facts {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
        }}

        .bio-fact, .bio-topic {{
            background: rgba(16,35,53,.85);
            border: 1px solid rgba(32,214,194,.17);
            border-radius: 17px;
            padding: 22px;
            transition: .3s;
        }}

        .bio-fact:hover, .bio-topic:hover {{
            transform: translateY(-5px);
            border-color: #20d6c2;
            box-shadow: 0 8px 25px rgba(32,214,194,.12);
        }}

        .bio-fact span, .bio-topic span {{
            font-size: 30px;
        }}

        .bio-fact h3, .bio-topic h3 {{
            color: #e7f7ff;
            margin: 12px 0;
        }}

        .bio-fact p, .bio-topic p {{
            color: #a9bdce;
            line-height: 1.9;
            font-size: 14px;
        }}

        .bio-topics {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
            gap: 16px;
        }}

        .bio-empty {{
            text-align: center;
            padding: 35px 15px;
            background: rgba(16,35,53,.7);
            border-radius: 17px;
            color: #b7cad8;
        }}

        .bio-empty span {{
            font-size: 35px;
        }}

        .bio-empty h3 {{
            color: #35e5d0;
        }}

        @keyframes cell-float {{
            0%, 100% {{ transform: translateY(0) rotate(0); }}
            50% {{ transform: translateY(-12px) rotate(5deg); }}
        }}

        @keyframes nucleus-pulse {{
            from {{ transform: scale(.9); }}
            to {{ transform: scale(1.12); }}
        }}

        @keyframes dna-float {{
            0%, 100% {{ transform: translateY(0); }}
            50% {{ transform: translateY(-10px); }}
        }}

        @media(max-width: 600px) {{
            .bio-visual {{ gap: 25px; transform: scale(.85); }}
            .bio-hero {{ padding: 30px 15px; }}
        }}
                .bio-visual {{
            flex-wrap: wrap;
        }}

        .dna-3d-container {{
            flex: 0 1 420px;
        }}
        </style>

        <main class="container section bio-page">

            <a href="{url_for('home')}" class="back-link">
                ← بازگشت به خانه
            </a>

            <section class="bio-hero">
                <h1>🧬 آزمایشگاه زیست‌شناسی</h1>
                <p>
                    سفری به دنیای حیات؛ از کوچک‌ترین مولکول‌ها
                    تا پیچیده‌ترین موجودات زنده.
                </p>

                <div class="bio-visual">
                    <div class="bio-cell">
                        <div class="bio-nucleus"></div>
                        <div class="bio-organelle one"></div>
                        <div class="bio-organelle two"></div>
                        <div class="bio-organelle three"></div>
                    </div>

                    <div class="dna-3d-container">
    <canvas id="dna-3d"></canvas>
    <div class="dna-3d-label">DNA · DOUBLE HELIX</div>
</div>

                <p>درون سلول، جایی که زندگی شکل می‌گیرد.</p>
            </section>

            <h2 class="bio-section-title">💡 آیا می‌دانستی؟</h2>

            <section class="bio-facts">
                <div class="bio-fact">
                    <span>🧬</span>
                    <h3>DNA</h3>
                    <p>
                        اگر DNA موجود در یک سلول انسانی باز شود،
                        طول آن تقریباً به دو متر می‌رسد.
                    </p>
                </div>

                <div class="bio-fact">
                    <span>⚡</span>
                    <h3>میتوکندری</h3>
                    <p>
                        میتوکندری با انجام فرایند تنفس سلولی،
                        بخش بزرگی از ATP موردنیاز سلول را تولید می‌کند.
                    </p>
                </div>

                <div class="bio-fact">
                    <span>🔬</span>
                    <h3>سلول‌ها</h3>
                    <p>
                        بدن انسان از تریلیون‌ها سلول تشکیل شده
                        که هرکدام وظایف تخصصی خود را دارند.
                    </p>
                </div>
            </section>

            <h2 class="bio-section-title">🔍 در این آزمایشگاه چه می‌گذرد؟</h2>

            <section class="bio-topics">
                <div class="bio-topic">
                    <span>🧫</span>
                    <h3>زیست‌شناسی سلولی</h3>
                    <p>ساختار سلول، اندامک‌ها و فرایندهای حیاتی.</p>
                </div>

                <div class="bio-topic">
                    <span>🧬</span>
                    <h3>ژنتیک و وراثت</h3>
                    <p>DNA، ژن‌ها، جهش‌ها و انتقال صفات.</p>
                </div>

                <div class="bio-topic">
                    <span>🌱</span>
                    <h3>تکامل</h3>
                    <p>تنوع زیستی و تغییر جمعیت‌ها در طول نسل‌ها.</p>
                </div>

                <div class="bio-topic">
                    <span>🧪</span>
                    <h3>زیست‌شیمی</h3>
                    <p>مولکول‌ها و واکنش‌های شیمیایی در موجودات زنده.</p>
                </div>
            </section>

            <h2 class="bio-section-title">📚 مقالات زیست‌شناسی</h2>

            <section class="articles">
                {article_cards}
            </section>
        <script>
        (function () {
            const canvas = document.getElementById("dna-3d");
            if (!canvas || !window.THREE) return;

            const scene = new THREE.Scene();

            const camera = new THREE.PerspectiveCamera(
                45,
                canvas.clientWidth / canvas.clientHeight,
                0.1,
                100
            );
            camera.position.z = 9;

            const renderer = new THREE.WebGLRenderer({
                canvas: canvas,
                alpha: true,
                antialias: true
            });

            renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

            scene.add(new THREE.AmbientLight(0xffffff, 1.5));

            const group = new THREE.Group();
            scene.add(group);

            const material1 = new THREE.MeshStandardMaterial({
                color: 0x20d6c2,
                emissive: 0x087f83,
                metalness: 0.5,
                roughness: 0.25
            });

            const material2 = new THREE.MeshStandardMaterial({
                color: 0x8b5cf6,
                emissive: 0x432080,
                metalness: 0.5,
                roughness: 0.25
            });

            const rungMaterial = new THREE.MeshStandardMaterial({
                color: 0x9be7ff,
                emissive: 0x145577
            });

            const sphereGeometry = new THREE.SphereGeometry(0.09, 16, 16);
            const rungGeometry = new THREE.CylinderGeometry(0.025, 0.025, 1, 8);

            const points = [];

            for (let i = 0; i <= 100; i++) {
                const t = i / 100;
                const angle = t * Math.PI * 6;
                const y = (t - 0.5) * 7;
                const x1 = Math.cos(angle) * 1.2;
                const z1 = Math.sin(angle) * 1.2;
                const x2 = -x1;
                const z2 = -z1;

                points.push(
                    new THREE.Vector3(x1, y, z1),
                    new THREE.Vector3(x2, y, z2)
                );

                if (i % 5 === 0) {
                    const a = new THREE.Vector3(x1, y, z1);
                    const b = new THREE.Vector3(x2, y, z2);
                    const rung = new THREE.Mesh(rungGeometry, rungMaterial);
                    rung.position.copy(a).add(b).multiplyScalar(0.5);
                    rung.scale.y = a.distanceTo(b);
                    rung.quaternion.setFromUnitVectors(
                        new THREE.Vector3(0, 1, 0),
                        b.clone().sub(a).normalize()
                    );
                    group.add(rung);
                }
            }

            function makeStrand(points, material) {
                const curve = new THREE.CatmullRomCurve3(points);
                const geometry = new THREE.TubeGeometry(curve, 300, 0.035, 8, false);
                group.add(new THREE.Mesh(geometry, material));
            }

            const strand1 = [];
            const strand2 = [];

            for (let i = 0; i < points.length; i += 2) {
                strand1.push(points[i]);
                strand2.push(points[i + 1]);
            }

            makeStrand(strand1, material1);
            makeStrand(strand2, material2);

            let dragging = false;
            let previousX = 0;
            let previousY = 0;

            canvas.addEventListener("pointerdown", function (event) {
                dragging = true;
                previousX = event.clientX;
                previousY = event.clientY;
                canvas.setPointerCapture(event.pointerId);
            });

            canvas.addEventListener("pointermove", function (event) {
                if (!dragging) return;

                group.rotation.y += (event.clientX - previousX) * 0.01;
                group.rotation.x += (event.clientY - previousY) * 0.01;

                previousX = event.clientX;
                previousY = event.clientY;
            });

            canvas.addEventListener("pointerup", function () {
                dragging = false;
            });

            canvas.addEventListener("pointercancel", function () {
                dragging = false;
            });

            function resize() {
                const width = canvas.clientWidth;
                const height = canvas.clientHeight;

                if (!width || !height) return;

                camera.aspect = width / height;
                camera.updateProjectionMatrix();
                renderer.setSize(width, height, false);
            }

            window.addEventListener("resize", resize);
            resize();

            function animate() {
                requestAnimationFrame(animate);

                if (!dragging) {
                    group.rotation.y += 0.004;
                }

                renderer.render(scene, camera);
            }

            animate();
        })();
        </script>
        </main>
        {dna_script}
        """
        
    else:
        content = f"""
        <main class="container section">
            <a href="{url_for('home')}" class="back-link">← بازگشت به خانه</a>

            <div class="hero">
                <h1>{selected['icon']} {selected['name']}</h1>
                <p>{selected['description']}</p>
            </div>

            <h2>مقالات {selected['name']}</h2>

            <div class="articles">
                {article_cards}
            </div>
        </main>
        """

    return page(content, selected["name"] + " | دنیای علم")



# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin/dashboard")
@login_required
def dashboard():
    conn = get_db()
    try:
        articles = conn.execute(
            "SELECT * FROM articles ORDER BY id DESC"
        ).fetchall()
    finally:
        conn.close()

    rows = ""

    for item in articles:
        rows += f"""
        <tr>
            <td>{item["id"]}</td>
            <td>{item["title"]}</td>
            <td>{item["category"]}</td>
            <td>{item["created_at"]}</td>
            <td>
                <div class="admin-actions">
                    <a class="read-more"
                       href="{url_for('edit_article', article_id=item['id'])}">
                       ویرایش
                    </a>
                    <form method="POST"
                          action="{url_for('delete_article', article_id=item['id'])}"
                          onsubmit="return confirm('از حذف این مقاله مطمئن هستید؟')">
                        <input type="hidden" name="csrf_token"
                               value="{get_csrf_token()}">
                        <button class="danger" type="submit">حذف</button>
                    </form>
                    <a class="read-more"
                       href="{url_for('article', article_id=item['id'])}">
                       مشاهده
                    </a>
                </div>
            </td>
        </tr>
        """

    if not rows:
        rows = '<tr><td colspan="5">هنوز مقاله‌ای ثبت نشده است.</td></tr>'

    content = f"""
    <main class="container section">
        <h1>پنل مدیریت دنیای علم</h1>
        <p class="section-subtitle">مدیریت و انتشار مطالب علمی</p>

        <div class="admin-actions">
            <a class="button" href="{url_for('new_article')}">+ انتشار مقاله جدید</a>
            <a class="button secondary" href="{url_for('logout')}">خروج از پنل</a>
            <a class="button secondary" href="{url_for('home')}">مشاهده سایت</a>
        </div>

        <br>
        <table class="admin-table">
            <thead>
                <tr>
                    <th>شناسه</th>
                    <th>عنوان</th>
                    <th>دسته‌بندی</th>
                    <th>تاریخ</th>
                    <th>عملیات</th>
                </tr>
            </thead>
            <tbody>{rows}</tbody>
        </table>
    </main>
    """

    return page(content, "پنل مدیریت | دنیای علم")


# ---------------- NEW ARTICLE ----------------

@app.route("/admin/new", methods=["GET", "POST"])
@login_required
def new_article():
    if request.method == "POST":
        check_csrf()

        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        content_text = request.form.get("content", "").strip()
        image_url = request.form.get("image_url", "").strip()

        if not title or not category or not content_text:
            abort(400, "عنوان، دسته‌بندی و متن مقاله الزامی هستند.")

        conn = get_db()
        try:
            conn.execute("""
                INSERT INTO articles
                (title, category, content, image_url, created_at)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                title,
                category,
                content_text,
                image_url,
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ))
            conn.commit()
        finally:
            conn.close()

        return redirect(url_for("dashboard"))

    token = get_csrf_token()

    content = f"""
    <main class="container">
        <div class="form-box">
            <h2>انتشار مقاله جدید</h2>
            <form method="POST">
                <input type="hidden" name="csrf_token" value="{token}">

                <label>عنوان مقاله</label>
                <input name="title" required>

                <label>دسته‌بندی</label>
                <select name="category" required>
                    <option value="زیست‌شناسی">🧬 زیست‌شناسی</option>
                    <option value="پزشکی">🫀 پزشکی</option>
                    <option value="علوم اعصاب">🧠 علوم اعصاب</option>
                    <option value="بیوتکنولوژی">🔬 بیوتکنولوژی</option>
                    <option value="فناوری">⚙️ فناوری</option>
                    <option value="ژنتیک">🧪 ژنتیک</option>
                    <option value="شیمی">⚗️ شیمی</option>
                    <option value="فیزیک">🌌 فیزیک</option>
                </select>

                <label>آدرس تصویر مقاله (اختیاری)</label>
                <input name="image_url" type="url" placeholder="https://example.com/image.jpg">

                <label>متن مقاله</label>
                <textarea name="content" required></textarea>

                <button class="button" type="submit">انتشار مقاله</button>
                <a class="button secondary" href="{url_for('dashboard')}">بازگشت</a>
            </form>
        </div>
    </main>
    """

    return page(content, "انتشار مقاله | دنیای علم")


# ---------------- EDIT ARTICLE ----------------

@app.route("/admin/edit/<int:article_id>", methods=["GET", "POST"])
@login_required
def edit_article(article_id):
    conn = get_db()
    try:
        item = conn.execute(
            "SELECT * FROM articles WHERE id = %s",
            (article_id,)
        ).fetchone()
    finally:
        conn.close()

    if not item:
        abort(404)

    if request.method == "POST":
        check_csrf()

        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        content_text = request.form.get("content", "").strip()
        image_url = request.form.get("image_url", "").strip()

        if not title or not category or not content_text:
            abort(400, "عنوان، دسته‌بندی و متن مقاله الزامی هستند.")

        conn = get_db()
        try:
            conn.execute("""
                UPDATE articles
                SET title = %s,
                    category = %s,
                    content = %s,
                    image_url = %s
                WHERE id = %s
            """, (
                title,
                category,
                content_text,
                image_url,
                article_id
            ))
            conn.commit()
        finally:
            conn.close()

        return redirect(url_for("dashboard"))

    token = get_csrf_token()

    content = f"""
    <main class="container">
        <div class="form-box">
            <h2>ویرایش مقاله</h2>
            <form method="POST">
                <input type="hidden" name="csrf_token" value="{token}">

                <label>عنوان مقاله</label>
                <input name="title" value="{item["title"]}" required>

                <label>دسته‌بندی</label>
                <input name="category" value="{item["category"]}" required>

                <label>آدرس تصویر</label>
                <input name="image_url" type="url" value="{item["image_url"] or ''}">

                <label>متن مقاله</label>
                <textarea name="content" required>{item["content"]}</textarea>

                <button class="button" type="submit">ذخیره تغییرات</button>
                <a class="button secondary" href="{url_for('dashboard')}">بازگشت</a>
            </form>
        </div>
    </main>
    """

    return page(content, "ویرایش مقاله | دنیای علم")


# ---------------- DELETE ARTICLE ----------------

@app.route("/admin/delete/<int:article_id>", methods=["POST"])
@login_required
def delete_article(article_id):
    check_csrf()

    conn = get_db()
    try:
        conn.execute(
            "DELETE FROM articles WHERE id = %s",
            (article_id,)
        )
        conn.commit()
    finally:
        conn.close()

    return redirect(url_for("dashboard"))


# ---------------- LOGOUT ----------------

@app.route("/admin/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("admin"))


# ---------------- ERROR PAGES ----------------

@app.errorhandler(404)
def not_found(error):
    return page("""
    <main class="container section">
        <h1>صفحه پیدا نشد!</h1>
        <a class="button" href="/">بازگشت به خانه</a>
    </main>
    """, "صفحه پیدا نشد"), 404


if __name__ == "__main__":
    app.run(debug=False)
