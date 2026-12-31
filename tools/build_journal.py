#!/usr/bin/env python3
"""journal/entries.json から、ジャーナルの一覧と各日記のページをつくる。

使い方: python3 tools/build_journal.py
entries.json は新しい日記を先頭に足していく（一覧はこの順に並ぶ）。
passages の一つひとつが一節。改行はそのまま行の区切りになる。
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
J = ROOT / "journal"
e = html.escape

def head(title, desc, url, depth):
    up = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:site_name" content="awai">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="article">
<meta property="og:url" content="https://awai.space/{url}">
<meta property="og:image" content="https://awai.space/assets/img/forest-path.jpg">
<link rel="icon" href="{up}assets/img/favicon.png?v=2">
<link rel="apple-touch-icon" href="{up}assets/img/apple-touch-icon.png?v=2">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{up}assets/style.css?v=15">
</head>
<body class="journal">
<header class="top"><div class="in">
<a class="brand" href="{up}"><img src="{up}assets/img/mark.svg" alt=""><span>awai</span></a>
<nav aria-label="メニュー"><a href="{up}journal/">ジャーナル</a><a href="{up}kissa/">喫茶室あわい</a><a class="pill" href="{up}annai/#moushikomi">ご予約・ご相談</a></nav>
</div></header>
"""

def foot(depth):
    up = "../" * depth
    return f"""<footer class="foot"><div class="in">
<div class="col"><a class="brand" href="{up}"><img src="{up}assets/img/mark.svg" alt=""><span>awai</span></a><span style="margin-top:8px">日々のあわいに、ゆるみのひとときを。</span></div>
<div class="col"><a href="{up}shinkokyu/">いのちの深呼吸</a><a href="{up}himotoki/">いのちのひもとき</a><a href="{up}kikuhito/">聴くひとのひもとき</a><a href="{up}hibiki/">いのちのひびき</a><a href="{up}engawa/">awaiの縁側</a><a href="{up}annai/">ご案内とよくあるご質問</a><a href="{up}midlife/">中年期のゆらぎについて</a></div>
<div class="col"><a href="{up}kissa/">喫茶室あわい</a><a href="{up}kyusoku/">嬉野で過ごす時間</a><a href="{up}journal/">ジャーナル</a><a href="https://note.com/awaisou/" target="_blank" rel="noopener">note</a><a href="https://www.instagram.com/teaspace_awai/" target="_blank" rel="noopener">Instagram</a></div>
<div class="col"><a href="{up}annai/#moushikomi">ご予約・ご相談</a><a href="{up}toiawase/">お問い合わせ</a><a href="{up}#tayori">風のたより</a></div>
</div>
<p class="small center" style="padding:0 20px 40px"><a href="{up}hyouki/" style="color:inherit">特定商取引法に基づく表記</a><br>© awai　佐藤 草</p>
</footer>
</body>
</html>
"""

def lines(t):
    return "<br>".join(e(x) for x in t.split("\n"))

READER_JS = """<script>
{
const ls=[...document.querySelectorAll('.reader .leaf')],cn=document.getElementById('count');
const still=matchMedia('(prefers-reduced-motion: reduce)');
let i=Math.min(Math.max((parseInt(location.hash.slice(1))||1)-1,0),ls.length-1),busy=false;
const inv=document.querySelector('.invite');
function show(){ls.forEach((l,k)=>{l.hidden=k!==i});cn.textContent=(i+1)+' ／ '+ls.length;
 document.getElementById('prev').disabled=i===0;document.getElementById('next').disabled=i===ls.length-1;
 if(inv)inv.hidden=i!==ls.length-1;
 history.replaceState(null,'',i?'#'+(i+1):location.pathname)}
function go(d){const n=i+d;if(n<0||n>=ls.length||busy)return;
 if(still.matches){i=n;show();return}
 busy=true;ls[i].classList.add('fade');setTimeout(()=>{ls[i].classList.remove('fade');i=n;ls[i].classList.add('fade');show();
 requestAnimationFrame(()=>requestAnimationFrame(()=>ls[i].classList.remove('fade')));busy=false},700)}
document.getElementById('next').addEventListener('click',()=>go(1));
document.getElementById('prev').addEventListener('click',()=>go(-1));
addEventListener('keydown',ev=>{if(ev.key==='ArrowLeft')go(1);if(ev.key==='ArrowRight')go(-1)});
document.querySelector('.reader').classList.add('js');document.querySelector('.turn').hidden=false;show();
}
</script>
"""

def entry_page(x):
    desc = x["passages"][0].replace("\n", "")
    leaves = "\n".join(f'<div class="leaf"><p>{lines(p)}</p></div>' for p in x["passages"])
    if x.get("original"):
        href, ext = "zenbun/", ""
    elif x.get("full"):
        href, ext = x["full"], ' target="_blank" rel="noopener"'
    else:
        href = None
    full = f'<a href="{e(href)}"{ext}>全文を読む</a>' if href else ""
    invite = (f'<p class="invite" hidden>この日記の続きは、<a href="{e(href)}"{ext}>全文で</a></p>'
              if href else "")
    body = f"""<main class="reader-page">
<h1 class="j-title"><span>{e(x["title"])}</span><small>{e(x["date"])}　{e(x["place"])}</small></h1>
<div class="reader" aria-live="polite">
{leaves}
</div>
<nav class="turn" aria-label="一節をめくる" hidden>
<button id="next" type="button">次へ</button>
<span class="count" id="count"></span>
<button id="prev" type="button">前へ</button>
</nav>
{invite}
<p class="after">{full}<a href="../">ジャーナルの一覧へ</a></p>
</main>
{READER_JS}"""
    return head(f'{x["title"]}｜ジャーナル｜awai', desc, f'journal/{x["slug"]}/', 2) + body + foot(2)

def read_original(path):
    """原本（Markdown）を読み、本文を段落と「間」に分ける。
    空行1つ＝段落の区切り、空行2つ以上＝大きな間。"""
    t = (J / path).read_text(encoding="utf-8")
    if t.startswith("---"):
        t = t.split("---", 2)[2]
    blocks, gap = [], False
    for chunk in re.split(r"(\n\s*\n)", t.strip()):
        if not chunk.strip():
            gap = chunk.count("\n") >= 3
            continue
        blocks.append((gap, chunk.strip("\n")))
        gap = False
    return blocks



PHOTO = re.compile(r"^写真[:：]\s*([^｜|]+?)\s*(?:[｜|]\s*(.*))?$")

def block_html(g, b):
    """一つの塊をHTMLに。「写真：ファイル名｜ひとこと」の行は写真に。
    写真は原本と同じフォルダ（journal/originals/）に置き、サイトには journal/img/ へ写して出す。"""
    m = PHOTO.match(b.strip())
    if m:
        f, cap = m.group(1).strip(), (m.group(2) or "").strip()
        src = J / "originals" / f
        if src.exists():
            (J / "img").mkdir(exist_ok=True)
            (J / "img" / f).write_bytes(src.read_bytes())
        fc = f"<figcaption>{e(cap)}</figcaption>" if cap else ""
        return f'<figure{" class=\"ma\"" if g else ""}><img src="../../img/{e(f)}" alt="{e(cap)}" loading="lazy">{fc}</figure>'
    return f'<p{" class=\"ma\"" if g else ""}>{lines(b)}</p>'

def zenbun_page(x, nx):
    paras = "\n".join(block_html(g, b) for g, b in read_original(x["original"]))
    body = f"""<main class="zenbun-page">
<h1 class="j-title"><span>{e(x["title"])}</span><small>{e(x["date"])}　{e(x["place"])}</small></h1>
<article class="zenbun">
{paras}
</article>
<aside class="next-diary"><p class="label">次の日記</p><a href="../../{e(nx["slug"])}/{"zenbun/" if nx.get("original") else ""}"><span class="t">{e(nx["title"])}</span><span class="p">{lines(nx.get("feature") or nx["passages"][0])}</span><span class="w">{e(nx["date"])}　{e(nx["place"])}</span></a></aside>
<p class="after"><a href="../">抜き出した節へ</a><a href="../../">ジャーナルの一覧へ</a></p>
</main>
"""
    return head(f'{x["title"]}（全文）｜ジャーナル｜awai', x["passages"][0].replace("\n", ""), f'journal/{x["slug"]}/zenbun/', 3) + body + foot(3)

def year(x):
    return x["date"][:4]

def chapters(xs):
    """続けて同じ場所で書かれた日記を、一つの章にまとめる（新しい順のまま）。"""
    out = []
    for x in xs:
        if out and out[-1][0] == x["place"]:
            out[-1][1].append(x)
        else:
            out.append((x["place"], [x]))
    return out

def index_page(xs):
    secs = []
    for place, group in chapters(xs):
        ys = sorted({year(x) for x in group})
        span = ys[0] if len(ys) == 1 else f"{ys[0]}–{ys[-1]}"
        items = "\n".join(
            f'<li style="--gyo:{(x.get("feature") or x["passages"][0]).strip().count(chr(10)) + 1}">'
            f'<a href="{e(x["slug"])}/"><span class="p">{lines(x.get("feature") or x["passages"][0])}</span>'
            f'<span class="t">{e(x["title"])}</span>'
            f'<span class="w">{e(x["date"])}</span></a></li>' for x in group)
        secs.append(f"""<section class="j-ch">
<h2 class="j-place">{e(place)}<small>{span}</small></h2>
<ul class="j-list">
{items}
</ul>
</section>""")
    body = f"""<main>
<section class="band"><div class="wrap">
<h1 class="label">ジャーナル</h1>
<p class="lead">書きためてきた日記のなかから、いくつかを選んで。</p>
{chr(10).join(secs)}
</div></section>
</main>
"""
    return head("ジャーナル｜awai", "佐藤 草が書きためてきた日記から、いくつかを選んで縦書きで。", "journal/", 1) + body + foot(1)

xs = json.loads((J / "entries.json").read_text(encoding="utf-8"))
(J / "index.html").write_text(index_page(xs), encoding="utf-8")
for k, x in enumerate(xs):
    d = J / x["slug"]; d.mkdir(exist_ok=True)
    (d / "index.html").write_text(entry_page(x), encoding="utf-8")
    if x.get("original"):
        z = d / "zenbun"; z.mkdir(exist_ok=True)
        (z / "index.html").write_text(zenbun_page(x, xs[(k + 1) % len(xs)]), encoding="utf-8")
# ホームの「今日のことば」用。全ての節を一つの表にする。
kotoba = [{"t": t, "n": n, "title": x["title"], "date": x["date"], "place": x["place"], "slug": x["slug"]}
          for x in xs for n, t in enumerate(x["passages"], 1)]
(J / "kotoba.json").write_text(json.dumps(kotoba, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(xs), "entries,", len(kotoba), "passages")
