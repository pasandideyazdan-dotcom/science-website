from flask import Flask, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>دنیای علم | Yazdan</title>

<style>
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: Tahoma, sans-serif;
    color: #eefaff;
    background:
        radial-gradient(ellipse at 15% 20%, #073b52 0%, transparent 40%),
        radial-gradient(ellipse at 85% 65%, #102c58 0%, transparent 45%),
        #06111f;
    min-height: 100vh;
    overflow-x: hidden;
}

/* نورهای پس زمینه */

body::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: -1;
    background:
        radial-gradient(circle at 20% 30%, #00e5ff22 0, transparent 3%),
        radial-gradient(circle at 75% 20%, #00e5ff18 0, transparent 4%),
        radial-gradient(circle at 60% 80%, #008cff20 0, transparent 5%);
}

/* هدر */

header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 24px 8%;
    border-bottom: 1px solid #ffffff12;
    background: #071727aa;
    backdrop-filter: blur(15px);
    position: relative;
    z-index: 2;
}

.logo {
    color: #48f2df;
    font-size: 23px;
    font-weight: bold;
    text-shadow: 0 0 18px #00e5ff66;
}

nav a {
    color: #c5dce8;
    text-decoration: none;
    margin-right: 24px;
    font-size: 14px;
    transition: .3s;
}

nav a:hover {
    color: #42f5df;
}

/* بخش اصلی */

.hero {
    min-height: 540px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 70px 20px;
    position: relative;
    isolation: isolate;
}

.hero::before {
    content: "";
    position: absolute;
    width: 420px;
    height: 420px;
    border-radius: 50%;
    background: #00d9ff;
    filter: blur(150px);
    opacity: .12;
    z-index: -1;
    animation: glow 5s infinite alternate;
}

@keyframes glow {
    from { opacity: .08; transform: scale(.8); }
    to { opacity: .2; transform: scale(1.2); }
}

.tag {
    border: 1px solid #42e8dc55;
    padding: 10px 20px;
    border-radius: 30px;
    color: #5ff5e5;
    background: #00d9ff0c;
    font-size: 13px;
    margin-bottom: 28px;
}

.hero h1 {
    font-size: clamp(30px, 5vw, 55px);
    line-height: 1.6;
    max-width: 850px;
    background: linear-gradient(90deg, #ffffff, #53f5e0, #65baff);
    -webkit-background-clip: text;
    color: transparent;
}

.hero p {
    color: #a8c2d5;
    line-height: 2.3;
    font-size: 16px;
    max-width: 650px;
    margin-top: 18px;
}

.main-button {
    display: inline-block;
    margin-top: 35px;
    padding: 15px 35px;
    border-radius: 12px;
    background: linear-gradient(120deg, #00cbb8, #168dce);
    color: #03151f;
    text-decoration: none;
    font-weight: bold;
    box-shadow: 0 0 30px #00d9ff35;
    transition: .3s;
}

.main-button:hover {
    transform: translateY(-5px);
    box-shadow: 0 0 40px #00d9ff70;
}

/* کارت ها */

.container {
    max-width: 1100px;
    margin: auto;
    padding: 45px 22px 80px;
}

.section-title {
    font-size: 25px;
    margin-bottom: 12px;
    color: #e7faff;
}

.section-description {
    color: #829caf;
    margin-bottom: 30px;
    line-height: 2;
}

.cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 22px;
}

.card {
    background: linear-gradient(145deg, #12283ccc, #0b1c30cc);
    border: 1px solid #5ce9e522;
    border-radius: 18px;
    padding: 30px 24px;
    transition: .35s;
    backdrop-filter: blur(12px);
}

.card:hover {
    transform: translateY(-8px);
    border-color: #41e9dc99;
    box-shadow: 0 15px 45px #00d9ff18;
}

.card-icon {
    font-size: 35px;
    margin-bottom: 22px;
}

.card h3 {
    color: #57e9df;
    margin-bottom: 15px;
    font-size: 19px;
}

.card p {
    color: #a4bacb;
    line-height: 2.1;
    font-size: 14px;
}

/* بخش پایین */

.quote {
    text-align: center;
    margin: 30px auto 70px;
    padding: 55px 20px;
    border-top: 1px solid #ffffff12;
    border-bottom: 1px solid #ffffff12;
}

.quote h2 {
    color: #4ce9df;
    margin-bottom: 15px;
}

.quote p {
    color: #a7bdcf;
    line-height: 2;
}

footer {
    padding: 30px 15px;
    text-align: center;
    color: #69859b;
    font-size: 13px;
    background: #050e19;
}

@media(max-width: 600px) {
    header {
        flex-direction: column;
        gap: 20px;
    }

    nav a {
        margin: 0 8px;
    }

    .hero {
        min-height: 470px;
    }

    .hero p {
        font-size: 14px;
    }
}
</style>
</head>

<body>

<header>
    <div class="logo">🔬 دنیای علم</div>
    <nav>
        <a href="/">خانه</a>
        <a href="#science">موضوعات</a>
        <a href="#about">درباره ما</a>
    </nav>
</header>

<section class="hero">

    <div class="tag">SCIENCE · MEDICINE · TECHNOLOGY</div>

    <h1>به مرزهای ناشناخته علم خوش آمدید</h1>

    <p>
        از پیچیدگی مولکول‌های حیات تا اسرار مغز انسان.
        دنیایی برای کشف، یادگیری و درک عمیق‌تر جهان.
    </p>

    <a class="main-button" href="#science">
        کشف دنیای علم ←
    </a>

</section>

<section class="container" id="science">

    <h2 class="section-title">حوزه‌های علمی</h2>

    <p class="section-description">
        در مسیر شناخت جهان، از کوچک‌ترین اجزای حیات تا پیچیده‌ترین
        سیستم‌های بدن انسان.
    </p>

    <div class="cards">

        <div class="card">
            <div class="card-icon">🧬</div>
            <h3>زیست‌شناسی</h3>
            <p>
                بررسی سلول‌ها، ژنتیک، DNA و سازوکارهای شگفت‌انگیز حیات.
            </p>
        </div>

        <div class="card">
            <div class="card-icon">🫀</div>
            <h3>پزشکی</h3>
            <p>
                شناخت اندام‌های بدن، بیماری‌ها، تشخیص و درمان.
            </p>
        </div>

        <div class="card">
            <div class="card-icon">🧠</div>
            <h3>علوم اعصاب</h3>
            <p>
                کاوش در مغز، نورون‌ها، حافظه و سیستم عصبی.
            </p>
        </div>

        <div class="card">
            <div class="card-icon">🔬</div>
            <h3>بیوتکنولوژی</h3>
            <p>
                فناوری‌های نوین در مهندسی ژنتیک و زیست‌فناوری.
            </p>
        </div>

    </div>

</section>

<section class="quote" id="about">
    <h2>علم، آغاز فهم جهان است.</h2>
    <p>
        کنجکاوی امروز، کشف فرداست.
    </p>
</section>

<footer>
    © 2026 Yazdan Science | ساخته شده با Python و Flask
</footer>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
"""
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
