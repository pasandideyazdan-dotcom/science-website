
import os
import hmac
import secrets
import json
import urllib.request
import urllib.error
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
    --panel: rgba(9, 30, 52, .78);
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

.bio-visual {
    width: 100%;
    margin: 40px auto;
    display: flex;
    justify-content: center;
}

.dna-3d-container {
    width: 100%;
    max-width: 850px;
    height: 450px;
    position: relative;
    overflow: hidden;
    border-radius: 20px;
    background: radial-gradient(circle, #102d46, #06111f);
}

#dna-3d {
    display: block;
    width: 100%;
    height: 100%;
}
/* ANIMATED EMOJIS */

.animated-emoji {
    display: inline-block;
    transform-origin: center;
    animation: emoji-float 3s ease-in-out infinite;
    animation-delay: var(--emoji-delay, 0s);
}

@keyframes emoji-float {
    0%, 100% {
        transform: translateY(0) rotate(-3deg) scale(1);
    }

    50% {
        transform: translateY(-5px) rotate(3deg) scale(1.08);
        filter: drop-shadow(0 0 5px rgba(53, 230, 255, .4));
    }
}

@media (prefers-reduced-motion: reduce) {
    .animated-emoji {
        animation: none;
    }
}
/* SCIENCE FACTS CAROUSEL */

.facts-section {
    padding: 45px 0;
}

.facts-carousel {
    display: flex;
    gap: 18px;
    overflow-x: auto;
    scroll-snap-type: x mandatory;
    scroll-behavior: smooth;
    scrollbar-width: none;
    padding: 15px 3px 25px;
}

.facts-carousel::-webkit-scrollbar {
    display: none;
}

.fact-card {
    flex: 0 0 290px;
    min-height: 230px;
    scroll-snap-align: center;
    padding: 24px;
    border-radius: 20px;
    background: rgba(8, 29, 49, .9);
    border: 1px solid rgba(53, 230, 255, .25);
    transition: .3s ease;
}

.fact-card:hover {
    transform: translateY(-6px);
    border-color: #35e6ff;
    box-shadow: 0 8px 25px rgba(53, 230, 255, .15);
}

.fact-card .fact-icon {
    font-size: 38px;
}

.fact-card h3 {
    color: #35e6ff;
}

.fact-card p {
    color: #a4bdcf;
}

.facts-controls {
    display: flex;
    justify-content: center;
    gap: 15px;
    margin-top: 15px;
}

.facts-controls button {
    background: #0b2940;
    color: #35e6ff;
    border: 1px solid rgba(53, 230, 255, .35);
    border-radius: 50%;
    width: 45px;
    height: 45px;
    cursor: pointer;
    font-size: 20px;
}
/* AI ASSISTANT DESIGN */

.ai-assistant-section {
    padding: 45px 0;
}

.ai-assistant-box {
    max-width: 850px;
    margin: auto;
    padding: 35px;
    border-radius: 24px;
    background: rgba(8, 29, 49, .9);
    border: 1px solid rgba(53, 230, 255, .3);
    box-shadow: 0 0 35px rgba(53, 230, 255, .08);
}

.ai-assistant-heading {
    text-align: center;
    margin-bottom: 25px;
}

.ai-assistant-heading span {
    color: #35e6ff;
    font-weight: 800;
    font-size: 18px;
}

.ai-assistant-heading h2 {
    color: #effaff;
    font-size: 27px;
}

.ai-assistant-heading p {
    color: #a4bdcf;
}

#ai-assistant-form textarea {
    min-height: 110px;
    border: 1px solid rgba(53, 230, 255, .3);
    border-radius: 15px;
    background: rgba(3, 17, 32, .9);
}

#ai-submit {
    display: block;
    width: 100%;
    padding: 14px;
    border: none;
    border-radius: 14px;
    background: linear-gradient(120deg, #35e6ff, #00bfae);
    color: #03101f;
    font-family: inherit;
    font-size: 15px;
    font-weight: 800;
    cursor: pointer;
    transition: .3s;
}

#ai-submit:hover {
    transform: translateY(-3px);
    box-shadow: 0 0 22px rgba(53, 230, 255, .3);
}

#ai-status {
    margin-top: 15px;
    color: #35e6ff;
    text-align: center;
}
/* AI THINKING ANIMATION */

.ai-thinking {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 12px;
    padding: 18px;
    color: #35e6ff;
    font-weight: 700;
}

.ai-thinking-icon {
    font-size: 30px;
    display: inline-block;
    animation: brain-pulse 1.5s ease-in-out infinite;
    filter: drop-shadow(0 0 10px #35e6ff);
}

.ai-thinking-dots {
    display: flex;
    gap: 5px;
    align-items: center;
}

.ai-thinking-dots span {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #35e6ff;
    animation: ai-dot 1s infinite ease-in-out;
}

.ai-thinking-dots span:nth-child(2) {
    animation-delay: .2s;
}

.ai-thinking-dots span:nth-child(3) {
    animation-delay: .4s;
}

@keyframes brain-pulse {
    0%, 100% {
        transform: translateY(0) scale(1);
    }
    50% {
        transform: translateY(-6px) scale(1.12);
    }
}

@keyframes ai-dot {
    0%, 80%, 100% {
        opacity: .3;
        transform: scale(.7);
    }
    40% {
        opacity: 1;
        transform: scale(1.5);
    }
}
#ai-answer {
    margin-top: 22px;
    padding: 22px;
    border-radius: 15px;
    background: rgba(16, 48, 70, .8);
    border: 1px solid rgba(53, 230, 255, .2);
    color: #effaff;
    white-space: pre-wrap;
    line-height: 2;
    overflow-wrap: anywhere;
}

@media(max-width: 650px) {
    .ai-assistant-box {
        padding: 20px;
    }

    .ai-assistant-heading h2 {
        font-size: 22px;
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
    <div class="container nav-inner">
        <a class="logo" href="{{ url_for('home') }}">دنیای علم</a>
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
<script>
(() => {
    if (!Intl.Segmenter) return;

    const segmenter = new Intl.Segmenter("fa", {
        granularity: "grapheme"
    });

    const emojiPattern =
        /[\p{Extended_Pictographic}\p{Regional_Indicator}]/u;

    const walker = document.createTreeWalker(
        document.body,
        NodeFilter.SHOW_TEXT
    );

    const nodes = [];

    while (walker.nextNode()) {
        const node = walker.currentNode;
        const parent = node.parentElement;

        if (
            parent &&
            !parent.closest(
                "script, style, textarea, input, select, option, code, pre"
            )
        ) {
            nodes.push(node);
        }
    }

    nodes.forEach(node => {
        const fragment = document.createDocumentFragment();
        let changed = false;

        for (const part of segmenter.segment(node.nodeValue)) {
            const character = part.segment;

            if (emojiPattern.test(character)) {
                const span = document.createElement("span");

                span.className = "animated-emoji";
                span.style.setProperty(
                    "--emoji-delay",
                    Math.random() * 1.5 + "s"
                );

                span.textContent = character;
                fragment.appendChild(span);
                changed = true;
            } else {
                fragment.appendChild(
                    document.createTextNode(character)
                );
            }
        }

        if (changed) {
            node.replaceWith(fragment);
        }
    });
})();
</script>
 <script>
function scrollFacts(direction) {
    const carousel = document.getElementById("facts-carousel");

    if (!carousel) return;

    const card = carousel.querySelector(".fact-card");

    if (!card) return;

    const gap = 18;
    const step = card.getBoundingClientRect().width + gap;

    carousel.scrollBy({
        left: direction * step,
        behavior: "smooth"
    });
}
</script>
<script>
(() => {
    const form = document.getElementById("ai-assistant-form");
    if (!form) return;

    const questionInput = document.getElementById("ai-question");
    const submitButton = document.getElementById("ai-submit");
    const status = document.getElementById("ai-status");
    const answerBox = document.getElementById("ai-answer");

    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        const question = questionInput.value.trim();
        if (!question) return;

        submitButton.disabled = true;
        status.innerHTML = `
    <div class="ai-thinking">
        <span class="ai-thinking-icon">🧠</span>
        <span>در حال تحلیل سؤال شما</span>
        <span class="ai-thinking-dots">
            <span></span>
            <span></span>
            <span></span>
        </span>
    </div>
`;
        answerBox.hidden = true;

        try {
            const response = await fetch("/ask-ai", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ question })
            });

            const responseText = await response.text();

let data;

try {
    data = JSON.parse(responseText);
} catch (error) {
    throw new Error(
        "پاسخ سرور JSON نیست. کد وضعیت: " + response.status
    );
}

            if (!response.ok) {
                throw new Error(data.error || "دریافت پاسخ ناموفق بود.");
            }

            answerBox.textContent = data.answer;
            answerBox.hidden = false;
            status.textContent = "✨ پاسخ دستیار علمی:";

        } catch (error) {
            status.textContent = "خطا: " + error.message;
        } finally {
            submitButton.disabled = false;
        }
    });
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

    # ساخت کارت‌های مقالات
    cards = ""

    for article in articles:
        cards += f"""
        <a class="article-card" href="{url_for('article', article_id=article['id'])}">
            <div class="card-body">
                <span class="tag">{article['category']}</span>
                <h3>{article['title']}</h3>
                <span class="read-more">مطالعه مقاله ←</span>
            </div>
        </a>
        """

    if not articles:
        cards = """
        <div class="bio-empty">
            <span>🧬</span>
            <h3>هنوز مقاله‌ای منتشر نشده است</h3>
            <p>به‌زودی پژوهش‌ها و مطالب تازه‌ای در این بخش قرار می‌گیرند.</p>
        </div>
        """

    # ساخت کارت‌های دسته‌بندی
    category_cards = ""

    for cat in CATEGORIES:
        category_cards += f"""
        <a class="category" href="{url_for('category_page', category=cat['name'])}">
            <span class="category-icon">{cat['icon']}</span>
            <strong>{cat['name']}</strong>
            <small>{cat['description']}</small>
        </a>
        """

    # ساخت محتوای صفحه اصلی
    content = f"""
            <div style="
        text-align: center;
        padding: 15px;
        background: rgba(8, 29, 49, .9);
        border-bottom: 1px solid rgba(53, 230, 255, .3);
        color: #35e6ff;
        font-size: 14px;
    ">
        ✨ با سپاس و قدردانی ویژه از پروفسور مغز و اعصاب اقای دکتر پارسا قدرتی ✨
    </div>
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
        <section class="ai-assistant-section" id="ai-assistant">
            <div class="ai-assistant-box">

                <div class="ai-assistant-heading">
                    <span>🧠 دستیار هوشمند دنیای علم</span>
                    <h2>هر سؤالی داری، بپرس!</h2>
                    <p>
                        از زیست‌شناسی و پزشکی تا فیزیک، فضا و فناوری.
                    </p>
                </div>

                <form id="ai-assistant-form">
                    <textarea
                        id="ai-question"
                        maxlength="1500"
                        placeholder="مثلاً چرا میتوکندری DNA مخصوص خودش را دارد؟"
                        required
                    ></textarea>

                    <button type="submit" id="ai-submit">
                        ✨ پرسیدن از هوش مصنوعی
                    </button>
                </form>

                <div id="ai-status" aria-live="polite"></div>

                <div id="ai-answer" hidden></div>

            </div>
        </section>
        <section class="section">
            <h2 class="section-title">قلمروهای دانش</h2>
            <p class="section-subtitle">در شاخه‌های مختلف علم کاوش کنید.</p>

            <div class="categories">
                {category_cards}
            </div>
        </section>
        <section class="facts-section">
            <h2 class="section-title">✨ دانستنی‌های شگفت‌انگیز</h2>
            <p class="section-subtitle">
                هر ورق، یک کشف تازه!
            </p>

            <div class="facts-carousel" id="facts-carousel">

                <div class="fact-card">
                    <span class="fact-icon">🧠</span>
                    <h3>مغز انسان</h3>
                    <p>بافت خود مغز گیرنده درد ندارد؛ اما پرده‌های اطراف مغز می‌توانند درد را احساس کنند.</p>
                </div>

                <div class="fact-card">
                    <span class="fact-icon">🧬</span>
                    <h3>راز میتوکندری</h3>
                    <p>میتوکندری علاوه بر DNA هسته‌ای سلول، DNA اختصاصی خودش را هم دارد.</p>
                </div>

                <div class="fact-card">
                    <span class="fact-icon">🐙</span>
                    <h3>اختاپوس شگفت‌انگیز</h3>
                    <p>اختاپوس سه قلب دارد؛ دو قلب خون را به آبشش‌ها و یکی به بدن می‌فرستد.</p>
                </div>

                <div class="fact-card">
                    <span class="fact-icon">🩸</span>
                    <h3>گلبول قرمز</h3>
                    <p>گلبول قرمز بالغ انسان هسته ندارد و فضای بیشتری برای حمل هموگلوبین دارد.</p>
                </div>

            </div>

            <div class="facts-controls">
                <button type="button" onclick="scrollFacts(-1)">→</button>
                <button type="button" onclick="scrollFacts(1)">←</button>
            </div>
        </section>
        <section class="section" id="articles">
            <h2 class="section-title">آخرین مقالات</h2>
            <p class="section-subtitle">
                تازه‌ترین مطالب منتشرشده در دنیای علم
            </p>

            <div class="articles">
                {cards}
            </div>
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
    # ---------------- AI ASSISTANT ----------------

@app.route("/ask-ai", methods=["POST"])
def ask_ai():
    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):
        return {"error": "درخواست نامعتبر است."}, 400

    question = str(data.get("question", "")).strip()

    if not question:
        return {"error": "لطفاً سؤال خود را بنویسید."}, 400

    if len(question) > 1500:
        return {"error": "سؤال بیش از حد طولانی است."}, 400

    account_id = os.environ.get("CF_ACCOUNT_ID")
    api_token = os.environ.get("CF_API_TOKEN")

    if not account_id or not api_token:
        return {"error": "تنظیمات هوش مصنوعی کامل نیست."}, 503

    api_url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{account_id}/ai/v1/chat/completions"
    )

    payload = {
        "model": "@cf/google/gemma-4-26b-a4b-it",
        "messages": [
            {
                "role": "system",
                "content": (
                    "تو دستیار علمی سایت دنیای علم هستی. "
                    "به فارسی روان و دقیق پاسخ بده. "
                    "مفاهیم علمی را ساده و قابل فهم توضیح بده. "
                    "اطلاعات نامطمئن را قطعی بیان نکن. "
                    "در موضوعات پزشکی تشخیص قطعی یا نسخه درمانی صادر نکن."
                )
            },
            {
                "role": "user",
                "content": question
            }
        ],
               "max_tokens": 700,
        "chat_template_kwargs": {
            "enable_thinking": False
        }
    }

    api_request = urllib.request.Request(
        api_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(api_request, timeout=45) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = result["choices"][0]["message"]["content"]

        return {"answer": answer}

    except urllib.error.HTTPError:
        return {
            "error": "سرویس هوش مصنوعی درخواست را نپذیرفت."
        }, 502

    except urllib.error.URLError:
        return {
            "error": "ارتباط با سرویس هوش مصنوعی برقرار نشد."
        }, 503

    except (KeyError, IndexError, TypeError, ValueError):
        return {
            "error": "پاسخ دریافتی از هوش مصنوعی معتبر نیست."
        }, 502
# ---------------- ARTICLE PAGE ----------------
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

        const materialA = new THREE.MeshStandardMaterial({
            color: 0x35e6ff,
            metalness: 0.45,
            roughness: 0.25
        });

        const materialB = new THREE.MeshStandardMaterial({
            color: 0x00bfae,
            metalness: 0.45,
            roughness: 0.25
        });

        const rungMaterial = new THREE.MeshStandardMaterial({
            color: 0xd8faff,
            metalness: 0.3,
            roughness: 0.4
        });

        const sphereGeometry = new THREE.SphereGeometry(0.11, 16, 16);
        const rungGeometry = new THREE.CylinderGeometry(0.025, 0.025, 1, 8);

        const count = 36;
        const height = 6;
        const radius = 1.25;

        for (let i = 0; i < count; i++) {
            const t = i / count * Math.PI * 5;
            const y = (i / count - 0.5) * height;

            const x1 = Math.cos(t) * radius;
            const z1 = Math.sin(t) * radius;

            const x2 = Math.cos(t + Math.PI) * radius;
            const z2 = Math.sin(t + Math.PI) * radius;

            const beadA = new THREE.Mesh(sphereGeometry, materialA);
            beadA.position.set(x1, y, z1);
            group.add(beadA);

            const beadB = new THREE.Mesh(sphereGeometry, materialB);
            beadB.position.set(x2, y, z2);
            group.add(beadB);

            const start = new THREE.Vector3(x1, y, z1);
            const end = new THREE.Vector3(x2, y, z2);
            const direction = new THREE.Vector3().subVectors(end, start);

            const rung = new THREE.Mesh(rungGeometry, rungMaterial);
            rung.position.copy(start).add(end).multiplyScalar(0.5);
            rung.scale.y = direction.length();
            rung.quaternion.setFromUnitVectors(
                new THREE.Vector3(0, 1, 0),
                direction.normalize()
            );

            group.add(rung);
        }

        scene.add(new THREE.AmbientLight(0xffffff, 1.5));

        const light = new THREE.PointLight(0x35e6ff, 3);
        light.position.set(3, 4, 5);
        scene.add(light);

        function resize() {
            const width = canvas.clientWidth || 600;
            const height = canvas.clientHeight || 400;

            renderer.setSize(width, height, false);
            camera.aspect = width / height;
            camera.updateProjectionMatrix();
        }

        window.addEventListener("resize", resize);
        resize();

        function animate() {
            requestAnimationFrame(animate);

            group.rotation.y += 0.008;
            group.rotation.x = Math.sin(Date.now() * 0.0004) * 0.12;

            renderer.render(scene, camera);
        }

        animate();
    })();
    </script>
    """  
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

    content = f"""
    <main class="container section">
        <a href="{url_for('home')}" class="back-link">← بازگشت به خانه</a>

        <div class="hero">
            <h1>{selected['icon']} {selected['name']}</h1>
            <p>{selected['description']}</p>
        </div>
        {'''
        <section class="bio-visual">
            <div class="dna-3d-container">
                <canvas id="dna-3d"></canvas>
            </div>
        </section>
        ''' if selected["name"] == "زیست‌شناسی" else ""}
        <h2>مقالات {selected['name']}</h2>

        <div class="articles">
            {article_cards}
        </div>
    </main>
    {dna_script}
    """

    return page(content, selected["name"] + " | دنیای علم")

# ---------------- ARTICLE DETAIL ----------------

@app.route("/article/<int:article_id>")
def article(article_id):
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

    from markupsafe import escape

    image_html = ""
    if item["image_url"]:
        image_html = f"""
        <img class="article-image"
             src="{escape(item['image_url'])}"
             alt="تصویر مقاله">
        """

    content = f"""
    <main class="container section">
        <a class="back-link" href="{url_for('home')}">
            ← بازگشت به خانه
        </a>

        <h1>{escape(item['title'])}</h1>

        <p class="section-subtitle">
            {escape(item['category'])}
            |
            {escape(item['created_at'])}
        </p>

        {image_html}

        <div class="article-content">
            {escape(item['content'])}
        </div>
    </main>
    """

    return page(content, str(item["title"]) + " | دنیای علم")

# ---------------- ADMIN LOGIN ----------------

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if session.get("admin_logged_in"):
        return redirect(url_for("dashboard"))

    error = ""

    if request.method == "POST":
        check_csrf()
        password = request.form.get("password", "")

        if hmac.compare_digest(password, ADMIN_PASSWORD):
            session.clear()
            session["admin_logged_in"] = True
            return redirect(url_for("dashboard"))

        error = "<p class='danger'>رمز عبور اشتباه است.</p>"

    token = get_csrf_token()

    content = f"""
    <main class="container">
        <div class="form-box">
            <h2>ورود مدیر دنیای علم</h2>
            {error}

            <form method="POST">
                <input type="hidden" name="csrf_token" value="{token}">
                <label>رمز عبور مدیر</label>
                <input type="password" name="password" required>
                <button class="button" type="submit">ورود</button>
            </form>
        </div>
    </main>
    """

    return page(content, "ورود مدیر | دنیای علم")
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
