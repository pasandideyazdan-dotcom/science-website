from flask import Flask, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>دنیای علم | یزدان</title>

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
