# -*- coding: utf-8 -*-
"""SURGEブログ 静的サイト生成スクリプト（永続版）
使い方: python3 ~/workspace/surge-blog/build.py
データ: articles_data.json / photo_credits.json（同フォルダ）
出力: site/ 以下にHTML一式を生成する
"""
import pathlib, html, math, json

HERE = pathlib.Path('/home/hatch/workspace/surge-blog')
ALL = json.loads((HERE / 'articles_data.json').read_text())
CREDITS = json.loads((HERE / 'photo_credits.json').read_text())
for a in ALL:
    a['sections'] = [tuple(s) for s in a['sections']]
    a['point'] = tuple(a['point'])
SITE = HERE / 'site'
BASE = 'https://surge-blog.f5.si'
NAME = 'SURGEブログ'
AUTHOR = 'SURGEブログ編集部'
ADSENSE = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3571574988222927" crossorigin="anonymous"></script>'
CAT_GRAD = {
 '検索術':'linear-gradient(135deg,#2563eb,#4f46e5)','スマホ活用':'linear-gradient(135deg,#0e9594,#0ea5a5)',
 'セキュリティ':'linear-gradient(135deg,#db2777,#e11d48)','AI活用':'linear-gradient(135deg,#7c3aed,#9333ea)',
 'デジタル整理':'linear-gradient(135deg,#d97706,#ea8a04)','暮らし':'linear-gradient(135deg,#16a34a,#059669)',
}
def grad(cat): return CAT_GRAD.get(cat, 'linear-gradient(135deg,#2563eb,#4f46e5)')
def readtime(a):
    chars = len(a['intro']) + sum(len(p) for s in a['sections'] for p in s[1]) + len(a['summary'])
    return max(1, math.ceil(chars / 600))
CATS = []
for a in ALL:
    if a['cat'] not in CATS: CATS.append(a['cat'])

CSS = """
:root{--ink:#141c28;--body:#2b3648;--sub:#71809a;--bg:#f6f7f9;--line:#e3e8ef;--accent:#2563eb;--accent-d:#1d4ed8;--navy:#0d1526}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:"Helvetica Neue",Arial,"Hiragino Kaku Gothic ProN","Hiragino Sans","Noto Sans JP",Meiryo,sans-serif;background:var(--bg);color:var(--ink);margin:0;line-height:1.8;font-size:16.5px;-webkit-font-smoothing:antialiased}
a{color:var(--accent)}
header.site{background:#fff;position:sticky;top:0;z-index:40;box-shadow:0 1px 0 var(--line),0 6px 18px rgba(13,21,38,.04)}
.hwrap{max-width:1120px;margin:0 auto;padding:8px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px}
.logo{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink)}
.logo img{width:34px;height:34px;border-radius:9px;box-shadow:0 4px 12px rgba(37,99,235,.25)}
.logo .lt{font-weight:900;font-size:1.14rem;letter-spacing:.02em;line-height:1.15}
nav.menu a{color:var(--ink);text-decoration:none;font-size:.85rem;font-weight:700;margin-left:15px}
nav.menu a:hover{color:var(--accent)}
.catnav{background:#fff;border-top:1px solid var(--line)}
.catnav .in{max-width:1120px;margin:0 auto;padding:0 20px;display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}
.catnav .in::-webkit-scrollbar{display:none}
.catnav a{color:var(--body);text-decoration:none;font-size:.84rem;font-weight:700;padding:7px 12px;white-space:nowrap;border-bottom:3px solid transparent}
.catnav a:hover{color:var(--accent);border-bottom-color:var(--accent)}
.hero{background:linear-gradient(120deg,#10234d,#1d3a8a 60%,#2563eb);color:#fff;padding:30px 0 28px}
.hero .in{max-width:1120px;margin:0 auto;padding:0 20px}
.hero .kicker{font-size:.74rem;letter-spacing:.22em;font-weight:700;opacity:.75;margin-bottom:8px}
.hero h1{font-size:1.5rem;line-height:1.45;margin:0 0 8px;font-weight:900;letter-spacing:.01em}
.hero p{margin:0;opacity:.88;font-size:.95rem;max-width:660px;line-height:1.85}
.layout{max-width:1120px;margin:34px auto 0;padding:0 20px;display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:34px;align-items:start}
@media(max-width:940px){.layout{grid-template-columns:1fr}}
.controls{margin-bottom:20px}
.search-box{width:100%;font-size:16px;padding:14px 18px;border-radius:12px;border:1px solid var(--line);background:#fff;outline:none;box-shadow:0 2px 8px rgba(13,21,38,.04)}
.search-box:focus{border-color:var(--accent);box-shadow:0 0 0 3px rgba(37,99,235,.15)}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.chip{border:1px solid var(--line);background:#fff;color:var(--body);border-radius:999px;padding:6px 15px;font-size:.83rem;font-weight:700;cursor:pointer;transition:.15s}
.chip:hover{border-color:var(--accent);color:var(--accent)}
.chip.on{background:var(--accent);color:#fff;border-color:var(--accent)}
.count-line{font-size:.82rem;color:var(--sub);margin-top:10px}
.postgrid{display:grid;grid-template-columns:1fr 1fr;gap:22px}
@media(max-width:640px){.postgrid{grid-template-columns:1fr}}
.post{background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 2px 10px rgba(13,21,38,.05);border:1px solid var(--line);text-decoration:none;color:inherit;display:flex;flex-direction:column;transition:transform .18s,box-shadow .18s;animation:fadeUp .5s both}
.post:hover{transform:translateY(-2px);box-shadow:0 10px 24px rgba(13,21,38,.10)}
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.post .thumb{height:172px;width:100%;object-fit:cover;display:block;background:#dfe6f2}
.post .pbody{padding:20px 22px 22px;display:flex;flex-direction:column;gap:7px;flex:1}
.meta{font-size:.76rem;color:var(--sub);display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.catchip{display:inline-block;color:#fff;border-radius:6px;padding:2px 10px;font-size:.72rem;font-weight:800;letter-spacing:.04em}
.post h2{margin:0;font-size:1.13rem;line-height:1.6;font-weight:800}
.post p{margin:0;font-size:.9rem;color:#54627c;line-height:1.75;flex:1}
.readmore{font-size:.83rem;font-weight:800;color:var(--accent)}
.widget{background:#fff;border:1px solid var(--line);border-radius:16px;padding:22px;margin-bottom:22px;box-shadow:0 2px 10px rgba(13,21,38,.04)}
.widget h3{margin:0 0 16px;font-size:.95rem;font-weight:900;letter-spacing:.06em;display:flex;align-items:center;gap:9px}
.widget h3::before{content:"";width:4px;height:18px;background:linear-gradient(180deg,#2563eb,#7c3aed);border-radius:2px}
.profile{text-align:center}
.profile img{width:82px;height:82px;border-radius:20px;box-shadow:0 8px 20px rgba(37,99,235,.22)}
.profile .pname{font-weight:900;font-size:1.08rem;margin:10px 0 5px}
.profile p{font-size:.87rem;color:#54627c;margin:0 0 12px;text-align:left;line-height:1.8}
.profile a.btn{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;font-weight:800;font-size:.85rem;border-radius:999px;padding:9px 22px}
.catlist{list-style:none;margin:0;padding:0}
.catlist li{border-bottom:1px dashed var(--line)}
.catlist li:last-child{border-bottom:none}
.catlist a{display:flex;justify-content:space-between;align-items:center;text-decoration:none;color:var(--body);padding:9px 2px;font-size:.93rem;font-weight:600}
.catlist a:hover{color:var(--accent)}
.catlist .cnt{background:#eef2ff;color:#3730a3;border-radius:999px;padding:1px 11px;font-size:.78rem;font-weight:800}
.mini{display:flex;gap:13px;text-decoration:none;color:inherit;margin-bottom:15px}
.mini:last-child{margin-bottom:0}
.mini .mthumb{flex:0 0 60px;width:60px;height:60px;border-radius:12px;object-fit:cover;background:#dfe6f2}
.mini .mtitle{font-size:.89rem;font-weight:700;line-height:1.55;display:block}
.mini:hover .mtitle{color:var(--accent)}
.mini .mdate{font-size:.74rem;color:var(--sub)}
.svclink{display:block;padding:7px 2px;text-decoration:none;font-size:.93rem;font-weight:600;color:var(--body)}
.svclink:hover{color:var(--accent)}
article.body h2,article.body h3{scroll-margin-top:112px}
article.body{background:transparent;padding:6px 2px 0;box-shadow:none;border:none}
@media(max-width:640px){article.body{padding:2px 0 0}}
.crumbs{font-size:.8rem;color:var(--sub);margin-bottom:18px}
.crumbs a{color:var(--sub);text-decoration:none}
article.body h1{font-size:1.72rem;line-height:1.5;margin:12px 0 12px;font-weight:900;letter-spacing:.01em}
@media(max-width:640px){article.body h1{font-size:1.42rem}}
.ameta{font-size:.84rem;color:var(--sub);margin-bottom:22px;display:flex;gap:16px;flex-wrap:wrap}
.featured{height:320px;width:100%;object-fit:cover;border-radius:16px;margin-bottom:30px;display:block;background:#dfe6f2}
@media(max-width:640px){.featured{height:205px}}
.article-text{font-size:1.03rem;line-height:2.05;color:var(--body)}
.article-text p{margin:0 0 20px}
article.body h2{font-size:1.28rem;font-weight:900;margin:44px 0 16px;padding:11px 16px;background:#f2f6ff;border-left:5px solid var(--accent);border-radius:0 10px 10px 0;line-height:1.55}
.point-box{background:linear-gradient(135deg,#eef4ff,#f3efff);border:1px solid #dbe4ff;border-radius:14px;padding:20px 22px;margin:26px 0}
.point-box h4{margin:0 0 9px;color:var(--accent-d);font-size:1rem}
.point-box p{margin:0;line-height:1.95}
nav.toc{background:#fbfcfe;border:1.5px solid var(--line);border-radius:14px;padding:20px 24px;margin:26px 0}
nav.toc h2{background:none;border:none;padding:0;margin:0 0 10px;font-size:1.02rem}
nav.toc ul{margin:0;padding-left:1.35em;line-height:2}
nav.toc a{color:var(--body);text-decoration:none;font-weight:600;font-size:.95rem}
nav.toc a:hover{color:var(--accent)}
.authorbox{display:flex;gap:17px;border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:22px 2px;margin-top:40px;align-items:center}
.authorbox img{width:66px;height:66px;border-radius:15px}
.authorbox .aname{font-weight:900}
.authorbox p{margin:3px 0 0;font-size:.87rem;color:#54627c;line-height:1.75}
.prevnext{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:24px}
.prevnext a{background:#fff;border:1px solid var(--line);border-radius:14px;padding:15px 17px;text-decoration:none;color:var(--ink);font-size:.89rem;font-weight:700;line-height:1.6}
.prevnext a:hover{border-color:var(--accent)}
.prevnext .pn-label{display:block;font-size:.74rem;color:var(--sub);font-weight:700;margin-bottom:5px}
.prevnext .next{text-align:right}
.related{margin-top:30px}
.related h2{font-size:1.08rem;font-weight:900;margin:0 0 14px;color:var(--ink)}
.relgrid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media(max-width:640px){.relgrid{grid-template-columns:1fr}}
.page-body{background:transparent;padding:2px 0 0;font-size:1rem;line-height:2;color:var(--body)}

.page-body h1{font-size:1.55rem;color:var(--ink);margin:0 0 16px;font-weight:900}
.page-body h2{font-size:1.18rem;color:var(--ink);font-weight:900;margin:32px 0 12px;padding:9px 14px;background:#f2f6ff;border-left:5px solid var(--accent);border-radius:0 10px 10px 0}
.page-body p{margin:0 0 16px}
footer.site{background:var(--navy);color:#b9c6dc;margin-top:60px;padding:46px 0 32px}
.fwrap{max-width:1120px;margin:0 auto;padding:0 20px;display:grid;grid-template-columns:2fr 1fr 1fr;gap:30px}
@media(max-width:720px){.fwrap{grid-template-columns:1fr}}
footer.site h4{color:#fff;margin:0 0 12px;font-size:.98rem;letter-spacing:.05em}
footer.site a{color:#b9c6dc;text-decoration:none;display:block;font-size:.89rem;padding:4px 0}
footer.site a:hover{color:#fff}
footer.site p{font-size:.88rem;margin:0;line-height:1.9}
.copyright{text-align:center;font-size:.78rem;color:#7787a3;margin-top:32px}

.feature-card{display:flex;background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;color:inherit;box-shadow:0 2px 10px rgba(13,21,38,.05);margin-bottom:26px}
.feature-card img{flex:0 0 44%;width:44%;object-fit:cover;display:block}
.feature-card .fc-body{padding:24px 26px}
.feature-card h2{font-size:1.32rem;line-height:1.55;margin:8px 0 10px;font-weight:900}
.feature-card p{color:#54627c;font-size:.93rem;margin:0;line-height:1.8}
@media(max-width:640px){.feature-card{flex-direction:column}.feature-card img{width:100%;height:190px}}
.sec-head{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid var(--ink);padding-bottom:7px;margin:30px 0 16px}
.sec-head h2{font-size:1.18rem;font-weight:900;margin:0}
.sec-head a{font-size:.83rem;font-weight:700;text-decoration:none}
.rowpost{display:flex;gap:14px;background:#fff;border:1px solid var(--line);border-radius:13px;padding:11px 13px;margin-bottom:11px;text-decoration:none;color:inherit;align-items:center}
.rowpost img{flex:0 0 96px;width:96px;height:64px;object-fit:cover;border-radius:9px;display:block}
.rowpost .rt{font-weight:700;font-size:.95rem;line-height:1.55;display:block}
.rowpost .rm{font-size:.75rem;color:var(--sub)}
.more-btn{display:block;text-align:center;background:var(--ink);color:#fff;text-decoration:none;font-weight:800;border-radius:999px;padding:14px;margin-top:28px;font-size:.95rem}
#toTop{position:fixed;right:18px;bottom:18px;width:48px;height:48px;border-radius:50%;border:none;background:var(--accent);color:#fff;font-size:20px;display:none;z-index:50;box-shadow:0 10px 24px rgba(37,99,235,.4);cursor:pointer}
"""

def iso_date(d):
    import re as _re
    m = _re.match(r'(\d{4})年(\d{1,2})月(\d{1,2})日', str(d))
    return f'{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}' if m else d

def head(title, desc, url, og='website', image=None, date=None, jsonld=''):
    cat_links = ''.join(f'<a href="/list.html?cat={c}">{c}</a>' for c in CATS)
    img = image or (BASE + '/img/ai-translation-tips.jpg')
    pub = f'<meta property="article:published_time" content="{iso_date(date)}">' if (og == 'article' and date) else ''
    ld = f'<script type="application/ld+json">{jsonld}</script>' if jsonld else ''
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
{ADSENSE}
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="google-adsense-account" content="ca-pub-3571574988222927">
<meta name="google-site-verification" content="QzpufK8Cl_B7crFUTFlAgQPzxa3RfE3NILhwN_26cwk">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="{AUTHOR}">
<meta name="theme-color" content="#ffffff">
<link rel="canonical" href="{url}">
<link rel="icon" href="/icon-192.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{NAME} の新着記事" href="/feed.xml">
<meta property="og:type" content="{og}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="ja_JP">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="675">
{pub}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{img}">
{ld}
<style>{CSS}</style>
</head>
<body>
<header class="site">
<div class="hwrap">
<a class="logo" href="/"><img src="/icon-192.png" alt=""><span class="lt">{NAME}</span></a>
<nav class="menu"><a href="/list.html">記事一覧</a><a href="/tools.html">便利ツール</a><a href="/about.html">このサイトについて</a><a href="/contact.html">お問い合わせ</a></nav>
</div>
<nav class="catnav"><div class="in"><a href="/">ホーム</a>{cat_links}</div></nav>
</header>
"""

def sidebar():
    cat_items = ''.join(f'<li><a href="/list.html?cat={c}">{c}<span class="cnt">{sum(1 for a in ALL if a["cat"]==c)}</span></a></li>' for c in CATS)
    by_slug = {a['slug']: a for a in ALL}
    pop_slugs = ['search-operators', 'two-factor-auth', 'smartphone-storage', 'ai-prompt-basics']
    pop = ''.join(f'<a class="mini" href="/{s}.html"><img class="mthumb" src="/img/{s}.jpg" alt="" loading="lazy"><span><span class="mtitle">{html.escape(by_slug[s]["title"][:36])}…</span><span class="mdate">{by_slug[s]["date"]}</span></span></a>' for s in pop_slugs)
    latest = ''.join(f'<a class="mini" href="/{a["slug"]}.html"><img class="mthumb" src="/img/{a["slug"]}.jpg" alt="" loading="lazy"><span><span class="mtitle">{html.escape(a["title"][:36])}…</span><span class="mdate">{a["date"]}</span></span></a>' for a in list(reversed(ALL))[:5])
    return f"""<aside>
<div class="widget profile">
<img src="/icon-512.png" alt="SURGEブログ">
<div class="pname">SURGEブログ編集部</div>
<p>検索エンジン「SURGE」の運営チームが、検索のコツ・スマホ活用・セキュリティなど、デジタル生活の便利ワザを実際に試しながらお届けします。</p>
<a class="btn" href="/about.html">プロフィールを見る</a>
</div>
<div class="widget"><h3>カテゴリー</h3><ul class="catlist">{cat_items}</ul></div>
<div class="widget"><h3>人気の記事</h3>{pop}</div>
<div class="widget"><h3>最新の記事</h3>{latest}</div>
<div class="widget"><h3>関連サービス</h3>
<a class="svclink" href="https://www.surge.f5.si/">SURGE（検索エンジン）</a>
<a class="svclink" href="https://surge.ad-hub.f5.si/ai/pro.html">SURGE PRO（AIチャット）</a>
<a class="svclink" href="https://ad-hub.f5.si/tools/">Ad-Hub 便利ツール集</a>
</div>
</aside>"""

FOOTER = f"""
<footer class="site">
<div class="fwrap">
<div><h4>{NAME}</h4><p>検索とデジタルの「便利」を集めるブログ。検索のコツ、スマホ活用、セキュリティ、AI活用など、毎日に役立つ知識を実践形式でまとめています。</p></div>
<div><h4>サイト情報</h4><a href="/promo.html">SURGE紹介</a><a href="/tools.html">便利ツール</a><a href="/about.html">このサイトについて</a><a href="/contact.html">お問い合わせ</a><a href="/privacy.html">プライバシーポリシー</a><a href="/sitemap.html">サイトマップ</a></div>
<div><h4>運営サービス</h4><a href="https://www.surge.f5.si/">SURGE</a><a href="https://surge.ad-hub.f5.si/ai/pro.html">SURGE PRO</a><a href="https://ad-hub.f5.si/tools/">Ad-Hub 便利ツール集</a></div>
</div>
<div class="copyright">&copy; 2026 {NAME}（Block Surprise）</div>
</footer>
<button id="toTop" aria-label="上に戻る">↑</button>
<script>
const tb=document.getElementById('toTop');
window.addEventListener('scroll',()=>{{tb.style.display=window.scrollY>500?'block':'none';}},{{passive:true}});
tb.addEventListener('click',()=>window.scrollTo({{top:0,behavior:'smooth'}}));
</script>
</body>
</html>
"""

# ---- 記事ページ ----
for idx, a in enumerate(ALL):
    toc_items = ''.join(f'<li><a href="#s{i+1}">{html.escape(s[0])}</a></li>' for i, s in enumerate(a['sections']))
    secs = ''
    for i, (h2, paras) in enumerate(a['sections']):
        secs += f'<h2 id="s{i+1}">{i+1}. {html.escape(h2)}</h2>' + ''.join(f'<p>{p}</p>' for p in paras)
    rel = [b for b in ALL if b['cat'] == a['cat'] and b['slug'] != a['slug']][:2]
    if len(rel) < 2: rel += [b for b in ALL if b['slug'] != a['slug'] and b not in rel][:2 - len(rel)]
    rel_html = ''.join(f'<a href="/{b["slug"]}.html" class="post"><img class="thumb" src="/img/{b["slug"]}.jpg" alt="" loading="lazy" style="height:118px;"><span class="pbody"><span class="meta"><span class="catchip" style="background:{grad(b["cat"])}">{b["cat"]}</span>{b["date"]}</span><h2 style="font-size:1rem;">{html.escape(b["title"])}</h2></span></a>' for b in rel)
    prev_a = ALL[idx-1] if idx > 0 else None
    next_a = ALL[idx+1] if idx < len(ALL)-1 else None
    pn = '<div class="prevnext">'
    pn += f'<a href="/{prev_a["slug"]}.html"><span class="pn-label">← 前の記事</span>{html.escape(prev_a["title"][:32])}…</a>' if prev_a else '<span></span>'
    pn += f'<a class="next" href="/{next_a["slug"]}.html"><span class="pn-label">次の記事 →</span>{html.escape(next_a["title"][:32])}…</a>' if next_a else '<span></span>'
    pn += '</div>'
    art_url = f'{BASE}/{a["slug"]}.html'
    art_img = f'{BASE}/img/{a["slug"]}.jpg'
    import json as _json
    ld = _json.dumps({"@context": "https://schema.org", "@graph": [
      {"@type": "BlogPosting", "headline": a['title'], "description": a['desc'], "image": art_img,
       "datePublished": iso_date(a['date']), "dateModified": iso_date(a['date']),
       "author": {"@type": "Organization", "name": AUTHOR, "url": BASE + "/about.html"},
       "publisher": {"@type": "Organization", "name": NAME, "url": BASE + "/"},
       "mainEntityOfPage": art_url, "articleSection": a['cat'], "inLanguage": "ja"},
      {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": a['cat'], "item": BASE + "/list.html?cat=" + a['cat']},
        {"@type": "ListItem", "position": 3, "name": a['title'], "item": art_url}]}
    ]}, ensure_ascii=False)
    page = head(f'{a["title"]} | {NAME}', a['desc'], art_url, 'article', image=art_img, date=a['date'], jsonld=ld)
    page += f"""<div class="layout">
<main>
<article class="body">
<div class="crumbs"><a href="/">ホーム</a> ＞ <a href="/list.html?cat={a['cat']}">{a['cat']}</a> ＞ {html.escape(a['title'][:26])}…</div>
<span class="catchip" style="background:{grad(a['cat'])}">{a['cat']}</span>
<h1>{html.escape(a['title'])}</h1>
<div class="ameta"><span>{a['date']}</span><span>読了目安 約{readtime(a)}分</span><span>by SURGEブログ編集部</span></div>
<img class="featured" src="/img/{a['slug']}.jpg" alt="{html.escape(a['title'])}">
<div class="article-text">
<p>{a['intro']}</p>
<nav class="toc"><h2>目次</h2><ul>{toc_items}<li><a href="#summary">まとめ</a></li></ul></nav>
{secs}
<div class="point-box"><h4>{a['point'][0]}</h4><p>{a['point'][1]}</p></div>
<h2 id="summary">まとめ</h2>
<p>{a['summary']}</p>
</div>
<div class="authorbox"><img src="/icon-512.png" alt=""><div><div class="aname">この記事を書いた人：SURGEブログ編集部</div><p>検索エンジン「SURGE」の運営チーム。デジタルの便利ワザを、実際に試しながら分かりやすくお届けします。</p></div></div>
{pn}
</article>
<div class="related"><h2>関連記事</h2><div class="relgrid">{rel_html}</div></div>
</main>
{sidebar()}
</div>
""" + FOOTER
    (SITE / f'{a["slug"]}.html').write_text(page)
print('articles:', len(ALL))

# ---- トップ（まとめ構成） ----
def post_card(a, delay=0.0):
    return f"""<a href="/{a['slug']}.html" class="post" data-cat="{a['cat']}" style="animation-delay:{delay}s">
<img class="thumb" src="/img/{a['slug']}.jpg" alt="{html.escape(a['title'])}" width="1200" height="675" loading="lazy">
<span class="pbody">
<span class="meta"><span class="catchip" style="background:{grad(a['cat'])}">{a['cat']}</span>{a['date']} ・ 約{readtime(a)}分</span>
<h2>{html.escape(a['title'])}</h2>
<p>{html.escape(a['desc'])}</p>
<span class="readmore">続きを読む →</span>
</span>
</a>
"""
newest = list(reversed(ALL))
feat = newest[0]
latest4 = newest[1:5]
feature_html = f"""<a class="feature-card" href="/{feat['slug']}.html">
<img src="/img/{feat['slug']}.jpg" alt="{html.escape(feat['title'])}" width="1200" height="675">
<span class="fc-body">
<span class="meta"><span class="catchip" style="background:{grad(feat['cat'])}">{feat['cat']}</span>{feat['date']} ・ 約{readtime(feat)}分</span>
<h2>{html.escape(feat['title'])}</h2>
<p>{html.escape(feat['desc'])}</p>
<span class="readmore">続きを読む →</span>
</span>
</a>"""
cat_sections = ''
for c in CATS:
    arts = [a for a in newest if a['cat'] == c][:3]
    rows = ''.join(f'<a class="rowpost" href="/{a["slug"]}.html"><img src="/img/{a["slug"]}.jpg" alt="" loading="lazy"><span><span class="rt">{html.escape(a["title"])}</span><span class="rm">{a["date"]} ・ 約{readtime(a)}分</span></span></a>' for a in arts)
    cat_sections += f"""<div class="sec-head"><h2>{c}</h2><a href="/list.html?cat={c}">このカテゴリの記事一覧 →</a></div>
{rows}
"""
import json as _json2
_ws = _json2.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": BASE + "/", "inLanguage": "ja", "publisher": {"@type": "Organization", "name": AUTHOR}}, ensure_ascii=False)
index = head(f'{NAME} | 検索とデジタルの「便利」を集めるブログ', '検索のコツ、スマホ活用、セキュリティ、AI活用など、デジタル生活を便利にする記事を集めたブログです。', BASE + '/', jsonld=_ws)
index += f"""<div class="hero"><div class="in"><div class="kicker">SURGE BLOG</div><h1>検索とデジタルの「便利」を集めるブログ</h1><p>検索の演算子からスマホ整理、パスワード管理まで。「知っていると少し得する」デジタル知識を、実践形式でまとめています。</p></div></div>
<script>
const _c = new URLSearchParams(location.search).get('cat');
if (_c) location.replace('/list.html?cat=' + encodeURIComponent(_c));
</script>
<div class="layout">
<main>
<div class="sec-head" style="margin-top:0;"><h2>ピックアップ</h2></div>
{feature_html}
<div class="sec-head"><h2>新着記事</h2><a href="/list.html">記事一覧を見る →</a></div>
<div class="postgrid">
{''.join(post_card(a, min(i*0.05, 0.2)) for i, a in enumerate(latest4))}</div>
{cat_sections}
<a class="more-btn" href="/list.html">記事一覧（全{len(ALL)}本）を見る</a>
</main>
{sidebar()}
</div>
""" + FOOTER
(SITE / 'index.html').write_text(index)

# ---- 記事一覧ページ（検索・絞り込みつき） ----
chips = '<button class="chip on" data-cat="all">すべて</button>' + ''.join(f'<button class="chip" data-cat="{c}">{c}</button>' for c in CATS)
posts = ''.join(post_card(a, min(i*0.05, 0.4)) for i, a in enumerate(newest))
list_page = head(f'記事一覧 | {NAME}', 'SURGEブログの記事一覧。検索のコツ、スマホ活用、セキュリティ、AI活用などの記事をカテゴリ別に探せます。', BASE + '/list.html')
list_page += f"""<div class="hero"><div class="in"><div class="kicker">ARTICLES</div><h1>記事一覧</h1><p>全{len(ALL)}本の記事を、検索とカテゴリで探せます。</p></div></div>
<div class="layout">
<main>
<div class="controls">
<input type="search" id="blogSearch" class="search-box" placeholder="記事を検索（例：パスワード、写真、Wi-Fi）">
<div class="chips" id="catChips">{chips}</div>
<div class="count-line" id="blogCount"></div>
</div>
<div class="postgrid">
{posts}</div>
</main>
{sidebar()}
</div>
<script>
const posts=Array.from(document.querySelectorAll('.post'));
const si=document.getElementById('blogSearch');
const cl=document.getElementById('blogCount');
let curCat='all';
function applyFilter(){{
  const q=si.value.trim();let shown=0;
  posts.forEach(p=>{{const ok=curCat==='all'||p.dataset.cat===curCat;const oq=!q||p.textContent.includes(q);const v=ok&&oq;p.style.display=v?'':'none';if(v)shown++;}});
  cl.textContent='記事 '+shown+' 件 / 全 '+posts.length+' 件';
}}
si.addEventListener('input',applyFilter);
document.getElementById('catChips').addEventListener('click',e=>{{
  if(!e.target.classList.contains('chip'))return;
  document.querySelectorAll('.chip').forEach(c=>c.classList.remove('on'));
  e.target.classList.add('on');curCat=e.target.dataset.cat;applyFilter();
}});
const paramCat=new URLSearchParams(location.search).get('cat');
if(paramCat){{const chip=Array.from(document.querySelectorAll('.chip')).find(c=>c.dataset.cat===paramCat);if(chip)chip.click();}}
applyFilter();
</script>
""" + FOOTER
(SITE / 'list.html').write_text(list_page)

# ---- 固定ページ ----
def fixed(fname, title, desc, h1, lead, body):
    page = head(f'{title} | {NAME}', desc, f'{BASE}/{fname}')
    page += f"""<div class="hero"><div class="in"><div class="kicker">SURGE BLOG</div><h1>{h1}</h1><p>{lead}</p></div></div>
<div class="layout">
<main><div class="page-body">{body}</div></main>
{sidebar()}
</div>
""" + FOOTER
    (SITE / fname).write_text(page)

credit_items = '<br>'.join(
    f'・<a href="{CREDITS[a["slug"]]["page"]}" target="_blank" rel="noopener">{CREDITS[a["slug"]]["file"].replace("File:", "")}</a>（{CREDITS[a["slug"]]["license"]}）'
    for a in ALL if a['slug'] in CREDITS)

fixed('about.html', 'このサイトについて', 'SURGEブログの運営者情報と、サイトの目的・内容について紹介します。', 'このサイトについて', '運営者情報と、サイトの目的', f"""
<h1>SURGEブログとは</h1>
<p>SURGEブログは、検索エンジン「SURGE」の運営チームが書く、デジタル生活の便利ワザを集めたブログです。検索のコツ、スマホの整理術、セキュリティの基本、AIの使い方など、「知っていると少し得する」知識を、実際に試しながら使える形でまとめています。</p>
<h2>運営者</h2>
<p>運営：Block Surprise<br>検索サービス「SURGE」や、便利ツール集などのWebサービスを個人で開発・運営しています。お問い合わせは<a href="/contact.html">お問い合わせページ</a>からお願いします。</p>
<h2>記事について</h2>
<p>記事の内容は、公開時点の情報をもとに、公式情報などで確認しながら執筆しています。サービスの設定画面や仕様は変更される場合があるため、重要な操作の前には各サービスの公式案内もあわせてご確認ください。</p>
<h2>記事の画像について</h2>
<p>記事の画像は、当サイトのために制作したオリジナルのイラストを使用しています。</p>
<h2>関連サービス</h2>
<p>・<a href="https://www.surge.f5.si/">SURGE（検索エンジン）</a><br>・<a href="https://surge.ad-hub.f5.si/ai/pro.html">SURGE PRO（AIチャット）</a><br>・<a href="https://ad-hub.f5.si/tools/">Ad-Hub 便利ツール集</a></p>
""")

fixed('privacy.html', 'プライバシーポリシー', 'SURGEブログのプライバシーポリシー。個人情報の取り扱い、Cookie、アクセス解析、広告について定めています。', 'プライバシーポリシー', '最終更新日：2026年12月9日', """
<h1>プライバシーポリシー</h1>
<h2>基本方針</h2>
<p>SURGEブログ（以下「当サイト」）は、利用者のプライバシーを尊重し、個人情報の保護に努めます。当サイトは、氏名・住所などの個人情報を入力するフォームを設置しておらず、閲覧にあたって個人情報を提供いただく必要はありません。</p>
<h2>アクセス解析について</h2>
<p>当サイトでは、サイトの利用状況を把握し改善するために、アクセス解析ツールを使用する場合があります。アクセス解析はCookie等を用いて匿名のトラフィックデータを収集するもので、個人を特定する情報は含まれません。</p>
<h2>広告について</h2>
<p>当サイトでは、第三者配信の広告サービス「Google AdSense」を利用しています。広告配信事業者は、利用者の興味に応じた広告を表示するためにCookieを使用することがあります。Cookieを無効にする方法や、広告で使用されるCookieについては、各事業者のポリシーをご確認ください。</p>
<h2>Cookieについて</h2>
<p>Cookieは、ブラウザに保存される小さなデータです。利用者はブラウザの設定によりCookieを無効化できますが、その場合、当サイトの一部機能が正しく動作しないことがあります。</p>
<h2>外部リンクについて</h2>
<p>当サイトからリンクしている外部サイトにおける個人情報の取り扱いについては、当サイトでは責任を負いかねます。各サイトのプライバシーポリシーをご確認ください。</p>
<h2>免責事項</h2>
<p>当サイトの記事は、公開時点の情報に基づいて作成しています。内容の正確性には配慮していますが、その完全性・最新性を保証するものではありません。記事の情報を利用したことによる損害等について、当サイトは責任を負いかねます。</p>
<h2>ポリシーの変更</h2>
<p>本ポリシーは、必要に応じて内容を変更することがあります。変更後のポリシーは、当ページに掲載した時点から効力を生じるものとします。</p>
""")

fixed('contact.html', 'お問い合わせ', 'SURGEブログへのお問い合わせ方法についてご案内します。', 'お問い合わせ', '記事へのご意見・ご感想、誤りのご指摘など', """
<h1>お問い合わせ方法</h1>
<p>当サイトへのお問い合わせは、下記のメールアドレスで受け付けています。</p>
<p>・メールアドレス：<a href="mailto:kakeradesign12@gmail.com">kakeradesign12@gmail.com</a></p>
<p>記事内容の誤りのご指摘、取り上げてほしいテーマのリクエストなども歓迎します。内容によっては返信できない場合がありますので、あらかじめご了承ください。</p>
<h2>ご連絡にあたってのお願い</h2>
<p>・個人情報（住所・電話番号など）は送信しないでください。<br>・営業・宣伝を目的とするご連絡はご遠慮ください。</p>
""")

fixed('tools.html', '便利ツール', 'パスワード生成、文字数カウント、単位換算、日数計算がブラウザ上でそのまま使える無料ツール集。入力した内容は送信されません。', '便利ツール', 'ブラウザ上でそのまま使える小さな道具箱', """
<style>
.tool-box{border:1.5px solid var(--line);border-radius:14px;padding:20px 22px;margin:22px 0;background:#fbfcfe}
.tool-box h2{margin-top:0}
.tool-box input[type=text],.tool-box input[type=number],.tool-box input[type=date],.tool-box textarea,.tool-box select{width:100%;padding:11px 14px;border:1.5px solid var(--line);border-radius:10px;font-size:1rem;background:#fff;box-sizing:border-box}
.tool-box textarea{min-height:110px;resize:vertical}
.tool-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:10px 0}
.tool-row label{font-size:.92rem;font-weight:600}
.tool-btn{background:var(--accent);color:#fff;border:none;border-radius:10px;padding:11px 22px;font-size:.95rem;font-weight:700;cursor:pointer}
.tool-btn:hover{background:var(--accent-d)}
.tool-out{font-size:1.05rem;font-weight:700;color:var(--ink);word-break:break-all}
.tool-sub{font-size:.88rem;color:var(--sub)}
</style>
<p>記事で紹介している考え方を、その場で試せる小さなツールを集めました。入力した内容はあなたのブラウザの中だけで処理され、どこにも送信されません。</p>

<div class="tool-box">
<h2>パスワード生成</h2>
<p>英字・数字・記号を混ぜた、推測されにくいパスワードを作ります。長さは12文字以上がおすすめです。</p>
<div class="tool-row">
<label>長さ <input type="number" id="pwLen" value="16" min="8" max="64" style="width:80px"></label>
<label><input type="checkbox" id="pwSym" checked> 記号を含める</label>
<button class="tool-btn" id="pwGen" type="button">生成する</button>
<button class="tool-btn" id="pwCopy" type="button">コピー</button>
</div>
<p class="tool-out" id="pwOut">「生成する」を押してください</p>
<p class="tool-sub">生成したパスワードは、パスワード管理アプリに保存して使い回さないようにしましょう。</p>
</div>

<div class="tool-box">
<h2>文字数カウント</h2>
<p>文章を貼り付けると、文字数・行数・原稿用紙（400字）換算を数えます。</p>
<textarea id="ccIn" placeholder="ここに文章を貼り付け"></textarea>
<p class="tool-out" id="ccOut">0文字</p>
<p class="tool-sub" id="ccSub"></p>
</div>

<div class="tool-box">
<h2>単位換算（坪・畳・㎡）</h2>
<p>不動産の広さでよく使う単位を換算します。畳は江戸間（約1.55㎡）で計算しています。</p>
<div class="tool-row">
<input type="number" id="ucVal" value="10" min="0" step="any" style="width:120px">
<select id="ucFrom" style="width:auto">
<option value="tsubo">坪</option>
<option value="tatami">畳（江戸間）</option>
<option value="sqm">㎡</option>
</select>
</div>
<p class="tool-out" id="ucOut"></p>
</div>

<div class="tool-box">
<h2>日数計算</h2>
<p>2つの日付の間の日数を数えます。記念日や締め切りまでの日数確認に。</p>
<div class="tool-row">
<input type="date" id="dcFrom" style="width:auto">
<span>→</span>
<input type="date" id="dcTo" style="width:auto">
</div>
<p class="tool-out" id="dcOut"></p>
</div>

<script>
(function(){
  // パスワード生成
  var pwOut=document.getElementById('pwOut');
  function genPw(){
    var len=Math.min(64,Math.max(8,parseInt(document.getElementById('pwLen').value,10)||16));
    var chars='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789';
    if(document.getElementById('pwSym').checked)chars+='!#$%&*+-=?@_';
    var buf=new Uint32Array(len);crypto.getRandomValues(buf);
    var s='';for(var i=0;i<len;i++)s+=chars[buf[i]%chars.length];
    pwOut.textContent=s;
  }
  document.getElementById('pwGen').addEventListener('click',genPw);
  document.getElementById('pwCopy').addEventListener('click',function(){
    if(pwOut.textContent.indexOf('生成する')===0)return;
    navigator.clipboard.writeText(pwOut.textContent).then(function(){
      document.getElementById('pwCopy').textContent='コピーしました';
      setTimeout(function(){document.getElementById('pwCopy').textContent='コピー';},1500);
    });
  });
  genPw();

  // 文字数カウント
  var ccIn=document.getElementById('ccIn'),ccOut=document.getElementById('ccOut'),ccSub=document.getElementById('ccSub');
  ccIn.addEventListener('input',function(){
    var t=ccIn.value;
    var chars=[...t].length;
    var noSpace=[...t.replace(/\\s/g,'')].length;
    var lines=t?t.split('\\n').length:0;
    ccOut.textContent=chars+'文字';
    ccSub.textContent='空白なし '+noSpace+'文字 ／ '+lines+'行 ／ 原稿用紙 約'+(chars/400).toFixed(1)+'枚分';
  });

  // 単位換算
  var ucVal=document.getElementById('ucVal'),ucFrom=document.getElementById('ucFrom'),ucOut=document.getElementById('ucOut');
  function conv(){
    var v=parseFloat(ucVal.value)||0;
    var sqm=ucFrom.value==='tsubo'?v*3.30579:ucFrom.value==='tatami'?v*1.548:v;
    var fmt=function(n){return (Math.round(n*100)/100).toLocaleString();};
    ucOut.textContent=fmt(sqm/3.30579)+'坪 ＝ '+fmt(sqm/1.548)+'畳 ＝ '+fmt(sqm)+'㎡';
  }
  ucVal.addEventListener('input',conv);ucFrom.addEventListener('change',conv);conv();

  // 日数計算
  var dcFrom=document.getElementById('dcFrom'),dcTo=document.getElementById('dcTo'),dcOut=document.getElementById('dcOut');
  function days(){
    if(!dcFrom.value||!dcTo.value){dcOut.textContent='日付を選んでください';return;}
    var d=Math.round((new Date(dcTo.value)-new Date(dcFrom.value))/86400000);
    dcOut.textContent=d===0?'同じ日です':(d>0?d+'日後です':Math.abs(d)+'日前です');
  }
  dcFrom.addEventListener('change',days);dcTo.addEventListener('change',days);
  var today=new Date();var iso=function(dt){return dt.toISOString().slice(0,10);};
  dcFrom.value=iso(today);dcTo.value=iso(new Date(today.getTime()+30*86400000));days();
})();
</script>
""")

# ---- SURGE宣伝ページ ----
PROMO_CSS = """
<style>
.promo-hero{background:linear-gradient(135deg,#2563eb,#7c3aed 55%,#db2777);color:#fff;border-radius:18px;padding:34px 28px;margin:22px 0;text-align:center}
.promo-hero h2{color:#fff;background:none;border:none;padding:0;margin:0 0 10px;font-size:1.7rem;font-weight:900;text-shadow:0 2px 10px rgba(0,0,0,.35)}
.promo-hero p{color:#e0e7ff;margin:0 0 20px}
.promo-cta{display:inline-block;background:#fff;color:#1d4ed8;font-weight:800;text-decoration:none;padding:16px 46px;border-radius:999px;font-size:1.18rem;letter-spacing:.02em;box-shadow:0 10px 28px rgba(0,0,0,.35),0 0 0 3px rgba(255,255,255,.35);transition:transform .15s,box-shadow .15s}
.promo-cta:hover{background:#eff6ff;transform:translateY(-2px) scale(1.03);box-shadow:0 14px 34px rgba(0,0,0,.4),0 0 0 3px rgba(255,255,255,.5)}
.promo-cta:active{transform:scale(.98)}
.feat-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:20px 0}
.feat-card{border:1.5px solid var(--line);border-radius:14px;padding:18px;background:#fbfcfe}
.feat-card .fi{width:44px;height:44px;border-radius:12px;background:linear-gradient(135deg,#2563eb,#7c3aed);display:flex;align-items:center;justify-content:center;margin-bottom:10px}
.feat-card h3{margin:0 0 6px;font-size:1rem}
.feat-card p{margin:0;font-size:.9rem;color:var(--body);line-height:1.7}
.promo-links{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:20px 0}
.promo-link{border:1.5px solid var(--line);border-radius:14px;padding:18px;text-decoration:none;background:#fff;display:block}
.promo-link:hover{border-color:var(--accent)}
.promo-link b{color:var(--ink);display:block;margin-bottom:5px}
.promo-link span{font-size:.88rem;color:var(--sub);line-height:1.6}
.faq-q{font-weight:800;color:var(--ink);margin:20px 0 6px}
</style>
"""

def _icon(path):
    return f'<span class="fi"><svg width="22" height="22" viewBox="0 0 24 24"><path fill="#fff" d="{path}"/></svg></span>'

ICON_SEARCH = "M15.5 14h-.79l-.28-.27a6.5 6.5 0 1 0-.7.7l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0A4.5 4.5 0 1 1 14 9.5 4.5 4.5 0 0 1 9.5 14z"
ICON_SPARK = "M12 1.8 L14.3 9.7 L22.2 12 L14.3 14.3 L12 22.2 L9.7 14.3 L1.8 12 L9.7 9.7 Z"
ICON_NEWS = "M19 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V5a2 2 0 0 0-2-2zm-9 14H7v-2h3v2zm0-4H7v-2h3v2zm0-4H7V7h3v2zm7 8h-5v-2h5v2zm0-4h-5v-2h5v2zm0-4h-5V7h5v2z"
ICON_RT = "M20 2H4a2 2 0 0 0-2 2v18l4-4h14a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2z"
ICON_IMG = "M21 19V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z"
ICON_APP = "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"
ICON_QUAKE = "M3 12h4l2-7 4 14 2.5-7H21v2h-4.2l-3.8 10L9.5 10 7.8 14H3z"
ICON_CHAT = "M20 2H4a2 2 0 0 0-2 2v18l4-4h14a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2zM8 11H6V9h2v2zm4 0h-2V9h2v2zm4 0h-2V9h2v2z"
ICON_IMGQ = "M21 19V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2zM8.5 11a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3zM5 19l5-6 3 4 3-3 3 5z"
ICON_LINK = "M3.9 12a3.1 3.1 0 0 1 3.1-3.1h4V7H7a5 5 0 0 0 0 10h4v-1.9H7A3.1 3.1 0 0 1 3.9 12zM8 13h8v-2H8v2zm9-6h-4v1.9h4a3.1 3.1 0 0 1 0 6.2h-4V17h4a5 5 0 0 0 0-10z"

def _feat(icon, title, text):
    return f'<div class="feat-card">{_icon(icon)}<h3>{title}</h3><p>{text}</p></div>'

def _promo_hero(title, text, url, label):
    return (f'<div class="promo-hero"><h2>{title}</h2><p>{text}</p>'
            f'<a class="promo-cta" href="{url}" target="_blank" rel="noopener">{label} →</a></div>')

PROMO_NAV = """
<h2>SURGEをもっと知る</h2>
<div class="promo-links">
<a class="promo-link" href="/promo.html"><b>SURGE紹介トップ</b><span>SURGEの全体像と、できることの一覧</span></a>
<a class="promo-link" href="/promo-search.html"><b>検索エンジンSURGE</b><span>ニュース・リアルタイム・AI要約つきの検索</span></a>
<a class="promo-link" href="/promo-pro.html"><b>SURGE PRO</b><span>出典付きで答えるAIチャット</span></a>
<a class="promo-link" href="/promo-apps.html"><b>その他のアプリ</b><span>電卓・メモ・タイマーなど12の道具</span></a>
<a class="promo-link" href="/promo-howto.html"><b>SURGEの使い方</b><span>検索のコツとAIチャットの活かし方</span></a>
<a class="promo-link" href="/promo-faq.html"><b>よくある質問</b><span>料金・登録・スマホでの使い方</span></a>
</div>
"""

fixed('promo.html', 'SURGE紹介', '検索エンジンSURGEとAIチャットSURGE PROの紹介ページ。ニュース・リアルタイム検索、AI要約、出典付きAIチャット、便利アプリ集まで、できることをまとめました。', 'SURGE紹介', '検索も、AIも、道具も。ブラウザひとつで', PROMO_CSS + f"""
{_promo_hero('SURGE', '調べる・聞く・使うをひとつの画面に。登録不要、ブラウザですぐ使えます。', 'https://www.surge.f5.si/', 'SURGEを開く')}
<p>SURGEは、個人開発の検索エンジンとAIチャットです。普通のウェブ検索に加えて、ニュース、Xのリアルタイム投稿、AIによる要約とチャットまで、調べものに必要なものを一か所にまとめました。</p>
<div class="feat-grid">
{_feat(ICON_SEARCH, '検索エンジンSURGE', 'すべて・画像・動画・ニュース・リアルタイムの5タブ。結果はページの中でそのまま読めます。')}
{_feat(ICON_SPARK, 'AI要約', '検索結果の上に、AIが要点を2〜3文でまとめます。まず結論だけ知りたいときに。')}
{_feat(ICON_CHAT, 'SURGE PRO', '会話の流れを覚えて答えるAIチャット。最新情報には出典リンクが付きます。')}
{_feat(ICON_APP, 'その他のアプリ', '電卓、メモ、タイマー、パスワード生成など12の道具が検索画面から開けます。')}
</div>
{PROMO_NAV}
""")

fixed('promo-search.html', '検索エンジンSURGEの紹介', 'SURGEの検索機能を紹介。ウェブ・画像・動画・ニュース・リアルタイムのタブ、AI要約、地震情報カードなど、調べものを速くする工夫をまとめました。', '検索エンジンSURGE', 'タブを切り替えるだけで、情報の種類が変わる', PROMO_CSS + f"""
{_promo_hero('検索エンジンSURGE', 'キーワードを入れるだけ。ニュースも、Xの声も、AIの要約も一度に。', 'https://www.surge.f5.si/', '今すぐ検索する')}
<div class="feat-grid">
{_feat(ICON_SEARCH, 'すべて', 'ウェブ検索の結果に加えて、AI要約とWikipediaの概要が上に表示されます。')}
{_feat(ICON_IMG, '画像・動画', '画像はタップで大きくプレビュー。動画はYouTube中心に探せます。')}
{_feat(ICON_NEWS, 'ニュース', 'Yahoo!ニュースの記事を媒体名・時刻付きで一覧表示。最新ニュースの確認に。')}
{_feat(ICON_RT, 'リアルタイム', 'X（旧Twitter）の投稿をそのまま表示。今まさに話題になっていることが分かります。')}
{_feat(ICON_QUAKE, '地震情報カード', '「地震」と検索すると、最新の地震情報が全タブの上部に表示されます。津波情報も一目で確認できます。')}
{_feat(ICON_SPARK, 'AIチャットタブ', '検索の続きをAIに質問できます。会話の流れを覚えて答えます。')}
</div>
<h2>こんなときに</h2>
<p>・話題のニュースの反応を見たいときは「リアルタイム」タブ<br>・まず結論だけ知りたいときはAI要約<br>・地震が起きたか確認したいときは「地震」と検索<br>・調べた内容を深掘りしたいときはAIチャットタブ</p>
{PROMO_NAV}
""")

fixed('promo-pro.html', 'SURGE PROの紹介', 'AIチャットSURGE PROの紹介。ストリーミング表示、画像で質問、最新情報への出典リンク、会話履歴の保存など、毎日の相談相手になる機能をまとめました。', 'SURGE PRO', '出典付きで答える、相談できるAI', PROMO_CSS + f"""
{_promo_hero('SURGE PRO', '聞きたいことをそのまま打つだけ。答えは文字が流れるように表示されます。', 'https://surge.ad-hub.f5.si/ai/pro.html', 'SURGE PROを開く')}
<div class="feat-grid">
{_feat(ICON_SPARK, 'ストリーミング表示', '回答が少しずつ表示されるので、長い答えでも待ち時間が気になりません。')}
{_feat(ICON_LINK, '出典リンク付き', '天気・為替・ニュースなど時期で変わる情報は、検索して裏付けを取り、出典リンクを添えて答えます。')}
{_feat(ICON_IMGQ, '画像で質問', '写真を添付して「これ何？」と聞けます。写っているものや文字を読み取って答えます。')}
{_feat(ICON_CHAT, '会話を覚える', '前のやり取りを踏まえて続きを答えます。会話は端末に保存され、あとから見返せます。')}
</div>
<h2>スマホのホーム画面に追加できます</h2>
<p>SURGE PROは、ブラウザの「ホーム画面に追加」でアプリのように使えます。開いてすぐ質問できるので、日常のちょっとした疑問に便利です。音声入力にも対応しています。</p>
{PROMO_NAV}
""")

fixed('promo-apps.html', 'SURGE その他のアプリ紹介', 'SURGEの検索画面から開ける12の便利アプリを紹介。電卓、メモ、やること、タイマー、辞書、地震情報、パスワード生成、QRコード作成など。', 'その他のアプリ', '検索画面の中にある、小さな道具箱', PROMO_CSS + f"""
{_promo_hero('その他のアプリ', '検索画面の右上メニューから、12の道具がすぐ開けます。', 'https://www.surge.f5.si/', 'SURGEを開く')}
<div class="feat-grid">
{_feat(ICON_APP, '電卓・メモ・やること', '日常の計算、思いつきのメモ、タスク管理をブラウザで完結。')}
{_feat(ICON_APP, 'タイマー・辞書', '勉強や料理のタイマーと、言葉の意味調べをワンタップで。')}
{_feat(ICON_QUAKE, '地震情報', '最新の地震情報を一覧で確認できます。')}
{_feat(ICON_APP, 'パスワード生成', '推測されにくいパスワードをその場で生成。')}
{_feat(ICON_APP, 'QRコード作成', 'URLやテキストからQRコードを作って保存できます。')}
{_feat(ICON_APP, '文字数カウント・単位換算・日数計算・おみくじ', '文章の文字数、坪・畳・㎡の換算、日付の差、今日の運勢まで。')}
</div>
<p>アプリのインストールは不要です。使いたいときに検索画面から開いて、終わったら閉じるだけ。入力した内容は端末の中だけで処理されます。</p>
{PROMO_NAV}
""")

fixed('promo-howto.html', 'SURGEの使い方', 'SURGEの基本的な使い方ガイド。検索タブの使い分け、AI要約とAIチャットの活かし方、ホーム画面への追加方法をまとめました。', 'SURGEの使い方', '3分で分かる、SURGEの活かし方', PROMO_CSS + f"""
<h2>1. まずは検索する</h2>
<p>トップページの検索ボックスにキーワードを入れて検索します。結果ページの上部にAI要約が表示されるので、まず要点をつかんでから、気になるリンクを開く流れがおすすめです。</p>
<h2>2. タブを使い分ける</h2>
<p>「ニュース」タブは最新記事、「リアルタイム」タブはXの投稿、「画像」「動画」タブはメディア探しに。同じキーワードでも、タブを変えるだけで見える情報が変わります。</p>
<h2>3. AIに続きを聞く</h2>
<p>「AIチャット」タブでは、検索した内容の続きを質問できます。「もっと詳しく」「初心者向けに言い換えて」のように、会話の流れで深掘りできます。ページを開き直すと会話は最初からになります。</p>
<h2>4. SURGE PROで相談する</h2>
<p>じっくり相談したいときは<a href="https://surge.ad-hub.f5.si/ai/pro.html" target="_blank" rel="noopener">SURGE PRO</a>へ。画像を添付して質問したり、出典付きで最新情報を確認したりできます。</p>
<h2>5. ホーム画面に追加する</h2>
<p>スマホのブラウザでSURGEを開き、共有メニューから「ホーム画面に追加」を選ぶと、アプリのようにワンタップで開けます。</p>
{_promo_hero('さっそく使ってみる', '登録は不要です。キーワードを入れるだけで始められます。', 'https://www.surge.f5.si/', 'SURGEを開く')}
{PROMO_NAV}
""")

fixed('promo-faq.html', 'SURGE よくある質問', 'SURGEとSURGE PROについてのよくある質問。料金、登録の要否、スマホでの使い方、AIの回答の出典、地震情報の仕組みなどをまとめました。', 'よくある質問', 'SURGEについての疑問にお答えします', PROMO_CSS + f"""
<p class="faq-q">Q. 料金はかかりますか？</p>
<p>無料で使えます。検索もAIチャットも、登録なしでそのまま利用できます。</p>
<p class="faq-q">Q. アカウント登録は必要ですか？</p>
<p>不要です。ブラウザでページを開くだけで使えます。SURGE PROの会話履歴は、あなたの端末の中に保存されます。</p>
<p class="faq-q">Q. スマホでも使えますか？</p>
<p>使えます。スマホの画面に合わせた表示になっています。ホーム画面に追加すると、アプリのように開けます。</p>
<p class="faq-q">Q. AIの回答は正確ですか？</p>
<p>天気・為替・ニュースなど時期で変わる情報は、検索して裏付けを取り、出典リンクを添えて答えるようにしています。ただしAIの回答には誤りが含まれる場合があるため、重要な判断の前には出典先の確認をおすすめします。</p>
<p class="faq-q">Q. 地震情報はどこから来ていますか？</p>
<p>「地震」と検索したときに表示されるカードは、P2P地震情報のデータを参照しています。60秒ごとに自動で更新されます。</p>
<p class="faq-q">Q. 検索結果はどこから取得していますか？</p>
<p>ウェブ・画像・動画・ニュース・リアルタイムの各タブは、Yahoo!検索などの結果を取得して、SURGEのページの中で読みやすく表示しています。</p>
{_promo_hero('SURGEを使ってみる', '調べものも、相談も、ブラウザひとつで。', 'https://www.surge.f5.si/', 'SURGEを開く')}
{PROMO_NAV}
""")



# ---- HTMLサイトマップ ----
_groups = ''
for c in CATS:
    lis = ''.join(f'<li><a href="/{a["slug"]}.html">{html.escape(a["title"])}</a>（{a["date"]}）</li>' for a in reversed(ALL) if a['cat'] == c)
    _groups += f'<h2>{c}</h2><ul>{lis}</ul>'
_sm = head(f'サイトマップ | {NAME}', 'SURGEブログの全ページ一覧。カテゴリ別に全記事と固定ページへのリンクをまとめています。', BASE + '/sitemap.html')
_sm += f"""<div class="crumbs"><a href="/">ホーム</a> ＞ サイトマップ</div>
<div class="layout single">
<main>
<h1 class="ptitle">サイトマップ</h1>
<div class="page-body">
<h2>固定ページ</h2>
<ul>
<li><a href="/">ホーム</a></li>
<li><a href="/list.html">記事一覧</a></li>
<li><a href="/tools.html">便利ツール</a></li>

<li><a href="/promo.html">SURGE紹介</a></li>
<li><a href="/promo-search.html">検索エンジンSURGEの紹介</a></li>
<li><a href="/promo-pro.html">SURGE PROの紹介</a></li>
<li><a href="/promo-apps.html">その他のアプリ紹介</a></li>
<li><a href="/promo-howto.html">SURGEの使い方</a></li>
<li><a href="/promo-faq.html">よくある質問</a></li>
<li><a href="/about.html">このサイトについて</a></li>
<li><a href="/privacy.html">プライバシーポリシー</a></li>
<li><a href="/contact.html">お問い合わせ</a></li>
</ul>
{_groups}
</div>
</main>
</div>
""" + FOOTER
(SITE / 'sitemap.html').write_text(_sm)

from datetime import datetime as _dt
def _lastmod(u):
    for a in ALL:
        if u == f'/{a["slug"]}.html':
            return iso_date(a['date'])
    return iso_date(ALL[-1]['date'])
urls = ['/', '/list.html', '/tools.html', '/promo.html', '/promo-search.html', '/promo-pro.html', '/promo-apps.html', '/promo-howto.html', '/promo-faq.html', '/sitemap.html', '/about.html', '/privacy.html', '/contact.html', '/crafters/', '/crafters/009.html', '/crafters/010.html', '/crafters/011.html', '/crafters/013.html', '/crafters/014.html', '/crafters/015.html', '/crafters/016.html', '/order/', '/order/works.html', '/order/service.html', '/order/price.html', '/order/faq.html'] + [f'/{a["slug"]}.html' for a in ALL]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u in urls:
    pr = '1.0' if u == '/' else ('0.8' if u.endswith('.html') and u not in ('/list.html', '/about.html', '/privacy.html', '/contact.html') else '0.5')
    sm += f'<url><loc>{BASE}{u}</loc><lastmod>{_lastmod(u)}</lastmod><priority>{pr}</priority></url>\n'
sm += '</urlset>'
(SITE / 'sitemap.xml').write_text(sm)

# RSSフィード
def _rfc(d):
    return _dt.strptime(iso_date(d), '%Y-%m-%d').strftime('%a, %d %b %Y 00:00:00 +0900')
items = ''
for a in reversed(ALL):
    items += f"""<item><title>{html.escape(a['title'])}</title><link>{BASE}/{a['slug']}.html</link><guid>{BASE}/{a['slug']}.html</guid><pubDate>{_rfc(a['date'])}</pubDate><description>{html.escape(a['desc'])}</description><category>{a['cat']}</category></item>
"""
feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>{NAME}</title><link>{BASE}/</link><description>検索のコツ、スマホ活用、セキュリティ、AI活用など、デジタル生活を便利にする記事を集めたブログ</description><language>ja</language><lastBuildDate>{_rfc(ALL[-1]['date'])}</lastBuildDate>
{items}</channel></rss>"""
(SITE / 'feed.xml').write_text(feed)
(SITE / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
(SITE / 'CNAME').write_text('surge-blog.f5.si\n')
(SITE / 'ads.txt').write_text('google.com, pub-3571574988222927, DIRECT, f08c47fec0942fa0\n')
(SITE / 'README.md').write_text('# SURGEブログ\n\n検索とデジタルの「便利」を集めるブログ。https://surge-blog.f5.si/\n')
print('build done:', len(ALL), 'articles')
