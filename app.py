
from flask import Flask, render_template_string

app = Flask(__name__)

HTML = r"""
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>دنیای علم | Science World</title>

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">

    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Vazirmatn', sans-serif;
        }

        :root {
            --bg: #07111f;
            --card: #101e30;
            --cyan: #45e4d0;
            --blue: #579cff;
            --text: #edf5ff;
            --muted: #91a4bb;
        }

        html {
            scroll-behavior: smooth;
        }

        body {
            background: var(--bg);
            color: var(--text);
            overflow-x: hidden;
        }

        body::before {
            content: "";
            position: fixed;
            width: 600px;
            height: 600px;
            background: #087e9b;
            filter: blur(180px);
            opacity: .13;
            top: -250px;
            right: -200px;
            pointer-events: none;
            z-index: -1;
        }

        body::after {
            content: "";
            position: fixed;
            width: 500px;
            height: 500px;
            background: #3159c7;
            filter: blur(180px);
            opacity: .12;
            bottom: -250px;
            left: -200px;
            pointer-events: none;
            z-index: -1;
        }

        a {
            text-decoration: none;
            color: inherit;
        }

        .container {
            width: min(1120px, 90%);
            margin: auto;
        }

        header {
            padding: 22px 0;
            border-bottom: 1px solid rgba(255,255,255,.07);
            background: rgba(7,17,31,.7);
            backdrop-filter: blur(15px);
            position: sticky;
            top: 0;
            z-index: 10;
        }

        nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 20px;
        }

        .logo {
            font-size: 23px;
            font-weight: 800;
            color: var(--cyan);
            letter-spacing: -.5px;
        }

        .logo span {
            color: white;
        }

        .nav-links {
            display: flex;
            gap: 28px;
            color: var(--muted);
            font-size: 14px;
        }

        .nav-links a:hover {
            color: var(--cyan);
        }

        .hero {
            min-height: 570px;
            display: flex;
            align-items: center;
            padding: 85px 0;
            position: relative;
        }

        .hero-content {
            max-width: 720px;
        }

        .tag {
            display: inline-block;
            padding: 8px 16px;
            border: 1px solid rgba(69,228,208,.3);
            background: rgba(69,228,208,.07);
            border-radius: 30px;
            color: var(--cyan);
            font-size: 13px;
            margin-bottom: 28px;
        }

        h1 {
            font-size: clamp(38px, 6vw, 68px);
            line-height: 1.55;
            font-weight: 800;
            margin-bottom: 10px;
        }

        h1 span {
            color: var(--cyan);
            text-shadow: 0 0 35px rgba(69,228,208,.25);
        }

        .founder {
            color: var(--cyan);
            font-size: 19px;
            font-weight: 600;
            margin: 8px 0 20px;
            letter-spacing: .3px;
            text-shadow: 0 0 18px rgba(69,228,208,.25);
        }

        .hero p {
            color: var(--muted);
            font-size: 17px;
            line-height: 2.2;
            max-width: 620px;
            margin-bottom: 32px;
        }

        .hero-buttons {
            display: flex;
            gap: 14px;
            flex-wrap: wrap;
        }

        .btn {
            padding: 13px 25px;
            border-radius: 12px;
            font-size: 14px;
            font-weight: 600;
            transition: .25s;
            display: inline-block;
        }

        .btn-primary {
            color: #06131e;
            background: var(--cyan);
            box-shadow: 0 0 25px rgba(69,228,208,.2);
        }

        .btn-primary:hover {
            transform: translateY(-4px);
            box-shadow: 0 0 35px rgba(69,228,208,.4);
        }

        .btn-secondary {
            border: 1px solid rgba(255,255,255,.17);
            color: white;
        }

        .btn-secondary:hover {
            border-color: var(--cyan);
            color: var(--cyan);
        }

        .section {
            padding: 65px 0;
        }

        .section-heading {
            margin-bottom: 35px;
        }

        .section-heading small {
            color: var(--cyan);
            font-size: 13px;
        }

        .section-heading h2 {
            font-size: 29px;
            margin-top: 10px;
        }

        .section-heading p {
            color: var(--muted);
            margin-top: 10px;
            line-height: 2;
        }

        .grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 18px;
        }

        .card {
            background: linear-gradient(145deg, rgba(20,39,59,.95), rgba(12,26,43,.95));
            border: 1px solid rgba(255,255,255,.07);
            border-radius: 18px;
            padding: 25px 22px;
            min-height: 220px;
            transition: .3s;
            position: relative;
            overflow: hidden;
        }

        .card::before {
            content: "";
            position: absolute;
            width: 100px;
            height: 100px;
            background: var(--cyan);
            filter: blur(75px);
            opacity: 0;
            top: -30px;
            left: -30px;
            transition: .3s;
        }

        .card:hover {
            transform: translateY(-7px);
            border-color: rgba(69,228,208,.4);
        }

        .card:hover::before {
            opacity: .3;
        }

        .icon {
            font-size: 32px;
            margin-bottom: 20px;
            display: block;
        }

        .card h3 {
            font-size: 17px;
            margin-bottom: 12px;
        }

        .card p {
            color: var(--muted);
            font-size: 13px;
            line-height: 2;
        }

        .card a {
            display: inline-block;
            margin-top: 18px;
            color: var(--cyan);
            font-size: 13px;
        }

        .feature {
            margin: 55px 0;
            padding: 40px;
            border-radius: 22px;
            border: 1px solid rgba(69,228,208,.15);
            background: linear-gradient(110deg, rgba(15,42,58,.9), rgba(15,29,50,.9));
        }

        .feature h2 {
            font-size: 25px;
            margin-bottom: 15px;
        }

        .feature p {
            color: var(--muted);
            line-height: 2.2;
            max-width: 750px;
        }

        footer {
            border-top: 1px solid rgba(255,255,255,.08);
            padding: 30px 0;
            text-align: center;
            color: var(--muted);
            font-size: 13px;
        }

        @media (max-width: 850px) {
            .grid {
                grid-template-columns: repeat(2, 1fr);
            }

            .nav-links {
                gap: 14px;
            }
        }

        @media (max-width: 550px) {
            .nav-links {
                display: none;
            }

            .hero {
                min-height: 490px;
                padding: 65px 0;
            }

            .hero p {
                font-size: 15px;
            }

            .grid {
                grid-template-columns: 1fr;
            }

            .feature {
                padding: 25px;
            }

            .section-heading h2 {
                font-size: 24px;
            }
        }
    </style>
</head>

<body>

<header>
    <div class="container">
        <nav>
            <a href="#" class="logo">SCIENCE <span>WORLD.</span></a>

            <div class="nav-links">
                <a href="#">خانه</a>
                <a href="#fields">حوزه‌های علمی</a>
                <a href="#about">درباره ما</a>
            </div>
        </nav>
    </div>
</header>

<main>
    <section class="hero container">
        <div class="hero-content">

            <span class="tag">دانش، فراتر از مرزها</span>

            <h1>
                به دنیای <span>علم</span><br>
                خوش آمدید
            </h1>

            <div class="founder">
                دکتر یزدان پسندیده
            </div>

            <p>
                سفری به اعماق زیست‌شناسی، پزشکی، علوم اعصاب
                و فناوری؛ جایی که هر پرسش، آغاز یک کشف تازه است.
            </p>

            <div class="hero-buttons">
                <a href="#fields" class="btn btn-primary">شروع کاوش ←</a>
                <a href="#about" class="btn btn-secondary">درباره پروژه</a>
            </div>

        </div>
    </section>

    <section class="section container" id="fields">

        <div class="section-heading">
            <small>EXPLORE KNOWLEDGE</small>
            <h2>قلمروهای دانش</h2>
            <p>جهان پیچیده علم را از دریچه‌های مختلف کشف کن.</p>
        </div>

        <div class="grid">

            <article class="card">
                <span class="icon">🧬</span>
                <h3>زیست‌شناسی</h3>
                <p>از ساختار سلول تا ژنتیک، تکامل و سازوکارهای حیات.</p>
                <a href="#">بیشتر بدانید ←</a>
            </article>

            <article class="card">
                <span class="icon">🫀</span>
                <h3>پزشکی</h3>
                <p>نگاهی علمی به بدن انسان، بیماری‌ها و پیشرفت‌های درمانی.</p>
                <a href="#">بیشتر بدانید ←</a>
            </article>

            <article class="card">
                <span class="icon">🧠</span>
                <h3>علوم اعصاب</h3>
                <p>کاوش در مغز، نورون‌ها، حافظه و رازهای دستگاه عصبی.</p>
                <a href="#">بیشتر بدانید ←</a>
            </article>

            <article class="card">
                <span class="icon">⚛️</span>
                <h3>فیزیک و فناوری</h3>
                <p>از قوانین بنیادی طبیعت تا هوش مصنوعی و فناوری‌های نوین.</p>
                <a href="#">بیشتر بدانید ←</a>
            </article>

        </div>
    </section>

    <section class="container" id="about">
        <div class="feature">
            <h2>علم، یک مسیر بی‌پایان است.</h2>
            <p>
                دنیای علم یک پروژه مستقل برای یادگیری، کنجکاوی
                و شناخت بهتر جهان پیرامون ماست.
                هدف این مجموعه، نزدیک‌تر کردن دانش علمی به زندگی روزمره
                و ایجاد فضایی برای کشف پرسش‌های تازه است.
            </p>
        </div>
    </section>

</main>

<footer>
    <div class="container">
        SCIENCE WORLD — ساخته‌شده برای ذهن‌های کنجکاو
    </div>
</footer>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
