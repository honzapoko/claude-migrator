#!/usr/bin/env python3
"""
Static site builder for Adehade.cz
Run: python3 build.py
Output: _site/ folder — upload this to Cloudflare Pages
"""
import os, re, html, json
from datetime import datetime
from pathlib import Path

SITE_NAME = "Adehade.cz"
SITE_DESC = "Informační portál o ADHD"
SITE_URL  = "https://adehade.cz"

CONTENT_DIR = Path("content")
OUTPUT_DIR  = Path("_site")
PUBLIC_DIR  = Path("public")

# ── CSS ──────────────────────────────────────────────────────────
CSS = """
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{
  --primary:#1a365d;--accent:#2b6cb0;--highlight:#ebf8ff;
  --text:#2d3748;--muted:#718096;--bg:#f7fafc;--card:#fff;
  --border:#e2e8f0;--radius:8px;--shadow:0 2px 12px rgba(0,0,0,.07);
  --font-body:'Georgia','Times New Roman',serif;
  --font-ui:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
}
body{font-family:var(--font-body);background:var(--bg);color:var(--text);line-height:1.75;font-size:17px}
/* Header */
.site-header{background:var(--primary);color:#fff;position:sticky;top:0;z-index:100;box-shadow:0 2px 8px rgba(0,0,0,.2)}
.header-inner{max-width:1100px;margin:0 auto;padding:0 24px;display:flex;align-items:center;justify-content:space-between;height:64px}
.site-logo{font-family:var(--font-ui);font-size:1.35rem;font-weight:700;color:#fff;text-decoration:none}
.site-logo span{color:#90cdf4}
.main-nav{display:flex;gap:4px;align-items:center}
.main-nav a{font-family:var(--font-ui);font-size:.85rem;font-weight:500;color:rgba(255,255,255,.85);text-decoration:none;padding:6px 12px;border-radius:4px;transition:background .2s}
.main-nav a:hover,.main-nav a.active{background:rgba(255,255,255,.15);color:#fff}
.nav-toggle{display:none;background:none;border:none;color:#fff;cursor:pointer;font-size:1.4rem;padding:8px}
/* Layout */
.site-wrapper{max-width:1100px;margin:0 auto;padding:32px 24px;display:grid;grid-template-columns:1fr 280px;gap:32px}
.site-wrapper.full{grid-template-columns:1fr;max-width:820px}
/* Hero */
.hero{background:var(--primary);color:#fff;padding:56px 24px;text-align:center}
.hero h1{font-size:2.4rem;font-weight:700;margin-bottom:12px}
.hero p{font-size:1.1rem;color:rgba(255,255,255,.8);max-width:560px;margin:0 auto}
/* Cards */
.post-card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:24px 28px;margin-bottom:20px;box-shadow:var(--shadow);transition:transform .15s,box-shadow .15s}
.post-card:hover{transform:translateY(-2px);box-shadow:0 6px 20px rgba(0,0,0,.1)}
.post-card h2{font-size:1.25rem;margin-bottom:8px;line-height:1.3}
.post-card h2 a{color:var(--primary);text-decoration:none}
.post-card h2 a:hover{color:var(--accent)}
.post-meta{font-family:var(--font-ui);font-size:.8rem;color:var(--muted);display:flex;gap:12px;align-items:center;margin-bottom:10px;flex-wrap:wrap}
.cat-badge{background:var(--highlight);color:var(--accent);border-radius:4px;padding:2px 8px;font-size:.75rem;font-weight:600;font-family:var(--font-ui);text-decoration:none}
.post-excerpt{color:var(--muted);font-size:.95rem}
.read-more{display:inline-block;margin-top:12px;font-family:var(--font-ui);font-size:.85rem;font-weight:600;color:var(--accent);text-decoration:none;border:1.5px solid var(--accent);border-radius:4px;padding:4px 14px;transition:background .2s,color .2s}
.read-more:hover{background:var(--accent);color:#fff}
/* Article */
.article-header{margin-bottom:28px}
.article-header h1{font-size:2rem;line-height:1.25;color:var(--primary);margin-bottom:12px}
.article-body{font-size:1.05rem}
.article-body p{margin-bottom:1.2em}
.article-body h2{font-size:1.4rem;color:var(--primary);margin:1.8em 0 .6em}
.article-body h3{font-size:1.15rem;color:var(--primary);margin:1.4em 0 .5em}
.article-body img{max-width:100%;height:auto;border-radius:var(--radius);margin:16px 0}
.article-body table{width:100%;border-collapse:collapse;margin:20px 0;font-size:.95rem}
.article-body th,.article-body td{border:1px solid var(--border);padding:10px 14px;text-align:left}
.article-body th{background:var(--highlight);font-family:var(--font-ui)}
.article-body blockquote{border-left:4px solid var(--accent);margin:20px 0;padding:12px 20px;background:var(--highlight);border-radius:0 var(--radius) var(--radius) 0;font-style:italic;color:var(--muted)}
.article-body ul,.article-body ol{margin:0 0 1.2em 1.5em}
.article-body li{margin-bottom:6px}
.article-body a{color:var(--accent)}
/* Sidebar */
.sidebar-widget{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:20px 24px;margin-bottom:24px;box-shadow:var(--shadow)}
.sidebar-widget h3{font-family:var(--font-ui);font-size:.8rem;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:var(--muted);margin-bottom:14px;padding-bottom:8px;border-bottom:1px solid var(--border)}
.sidebar-widget ul{list-style:none}
.sidebar-widget ul li{margin-bottom:8px}
.sidebar-widget ul li a{font-family:var(--font-ui);font-size:.9rem;color:var(--accent);text-decoration:none}
.sidebar-widget ul li a:hover{text-decoration:underline}
/* Category page */
.page-title{font-size:1.6rem;color:var(--primary);margin-bottom:8px;padding-bottom:16px;border-bottom:2px solid var(--border)}
.page-subtitle{color:var(--muted);font-family:var(--font-ui);font-size:.9rem;margin-bottom:28px}
/* Footer */
.site-footer{background:var(--primary);color:rgba(255,255,255,.6);text-align:center;padding:32px 24px;font-family:var(--font-ui);font-size:.85rem;margin-top:48px}
.site-footer a{color:rgba(255,255,255,.8)}
/* Responsive */
@media(max-width:768px){
  .site-wrapper{grid-template-columns:1fr;padding:20px 16px}
  .main-nav{display:none;flex-direction:column;position:absolute;top:64px;left:0;right:0;background:var(--primary);padding:12px 16px;gap:4px}
  .main-nav.open{display:flex}
  .nav-toggle{display:block}
  .hero h1{font-size:1.7rem}
  .article-header h1{font-size:1.5rem}
}
"""

NAV_JS = """<script>
document.querySelector('.nav-toggle')?.addEventListener('click',function(){
  document.querySelector('.main-nav').classList.toggle('open');
});
</script>"""

# ── Helpers ──────────────────────────────────────────────────────
def slugify(text):
    text = text.lower().strip()
    for s,d in [('á','a'),('č','c'),('ď','d'),('é','e'),('ě','e'),('í','i'),
                ('ň','n'),('ó','o'),('ř','r'),('š','s'),('ť','t'),('ú','u'),
                ('ů','u'),('ý','y'),('ž','z')]:
        text = text.replace(s, d)
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    return re.sub(r'[-\s]+', '-', text).strip('-')

def format_date(date_str):
    try:
        dt = datetime.strptime(date_str[:10], '%Y-%m-%d')
        months = ['ledna','února','března','dubna','května','června',
                  'července','srpna','září','října','listopadu','prosince']
        return f"{dt.day}. {months[dt.month-1]} {dt.year}"
    except:
        return date_str[:10]

def make_excerpt(content, length=180):
    text = re.sub(r'<[^>]+>', '', content or '')
    text = html.unescape(text).strip()
    if len(text) > length:
        return text[:length].rsplit(' ', 1)[0] + '…'
    return text

def parse_front_matter(raw):
    """Parse YAML front matter and return (meta_dict, body_str)."""
    if not raw.startswith('---'):
        return {}, raw
    end = raw.find('\n---', 3)
    if end == -1:
        return {}, raw
    fm_block = raw[3:end]
    body = raw[end+4:].strip()
    meta = {}
    # Two-pass: first scalar keys, then categories list
    for line in fm_block.splitlines():
        if ':' in line and not line.startswith(' '):
            key, _, val = line.partition(':')
            val = val.strip().strip('"')
            meta[key.strip()] = val
    # Parse categories list separately
    cats = []
    in_cats = False
    for line in fm_block.splitlines():
        if line.strip().startswith('categories:'):
            in_cats = True
            continue
        if in_cats:
            if line.startswith('  - ') or line.startswith('- '):
                cats.append(line.strip().lstrip('- ').strip('"'))
            elif line and not line.startswith(' '):
                in_cats = False
    if cats:
        meta['categories'] = cats
    return meta, body

def load_posts():
    posts = []
    for folder, ptype in [(CONTENT_DIR/'posts','post'), (CONTENT_DIR/'pages','page')]:
        if not folder.exists():
            continue
        for f in sorted(folder.glob('*.html'), reverse=True):
            raw = f.read_text(encoding='utf-8')
            meta, body = parse_front_matter(raw)
            if not meta.get('title'):
                continue
            posts.append({
                'title':      meta.get('title',''),
                'date':       meta.get('date','2020-01-01'),
                'author':     meta.get('author','Redakce'),
                'categories': meta.get('categories',[]) if isinstance(meta.get('categories'), list) else [],
                'excerpt':    meta.get('excerpt','') or make_excerpt(body),
                'slug':       meta.get('slug', f.stem),
                'post_type':  ptype,
                'content':    body,
            })
    posts.sort(key=lambda p: p['date'], reverse=True)
    return posts

def build_nav(categories, prefix, active=None):
    links = f'<a href="{prefix}index.html">Domů</a>\n'
    for cat in categories:
        cls = ' class="active"' if cat['name'] == active else ''
        links += f'<a href="{prefix}kategorie/{cat["slug"]}.html"{cls}>{html.escape(cat["name"])}</a>\n'
    return links

def build_sidebar(posts, categories, prefix):
    recent = ''.join(
        f'<li><a href="{prefix}clanky/{p["slug"]}.html">{html.escape(p["title"])}</a></li>'
        for p in posts[:8] if p['post_type']=='post'
    )
    cat_links = ''.join(
        f'<li><a href="{prefix}kategorie/{c["slug"]}.html">{html.escape(c["name"])}</a></li>'
        for c in categories
    )
    return f"""<aside>
<div class="sidebar-widget"><h3>Nejnovější články</h3><ul>{recent}</ul></div>
<div class="sidebar-widget"><h3>Kategorie</h3><ul>{cat_links}</ul></div>
</aside>"""

def shell(title, body, categories, prefix, active_cat=None):
    nav = build_nav(categories, prefix, active_cat)
    year = datetime.now().year
    return f"""<!DOCTYPE html>
<html lang="cs">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{html.escape(title)} | {SITE_NAME}</title>
<link rel="stylesheet" href="{prefix}style.css">
</head>
<body>
<header class="site-header">
<div class="header-inner">
<a class="site-logo" href="{prefix}index.html">{html.escape(SITE_NAME)}</a>
<button class="nav-toggle" aria-label="Menu">☰</button>
<nav class="main-nav">{nav}</nav>
</div>
</header>
{body}
<footer class="site-footer">
<p>&copy; {year} {html.escape(SITE_NAME)} &mdash; {html.escape(SITE_DESC)}
&nbsp;|&nbsp; <a href="{prefix}feed.xml">RSS</a>
&nbsp;|&nbsp; <a href="{prefix}admin/">Správa webu</a>
</p>
</footer>
{NAV_JS}
</body>
</html>"""

def write(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')

# ── Build ─────────────────────────────────────────────────────────
def build():
    posts = load_posts()
    all_cat_names = sorted(set(c for p in posts for c in p['categories'] if p['post_type']=='post'))
    categories = [{'name': n, 'slug': slugify(n)} for n in all_cat_names]

    out = OUTPUT_DIR
    out.mkdir(exist_ok=True)

    # style.css
    write(out/'style.css', CSS)

    # Copy public/ assets
    if PUBLIC_DIR.exists():
        import shutil
        for item in PUBLIC_DIR.rglob('*'):
            if item.is_file():
                dest = out / item.relative_to(PUBLIC_DIR)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, dest)

    # Homepage
    only_posts = [p for p in posts if p['post_type']=='post']
    cards = ''
    for p in only_posts:
        cat_badges = ''.join(
            f'<a class="cat-badge" href="kategorie/{slugify(c)}.html">{html.escape(c)}</a>'
            for c in p['categories']
        )
        excerpt = p['excerpt'] or make_excerpt(p['content'])
        cards += f"""<div class="post-card">
<div class="post-meta"><span>📅 {format_date(p['date'])}</span><span>✍️ {html.escape(p['author'])}</span>{cat_badges}</div>
<h2><a href="clanky/{p['slug']}.html">{html.escape(p['title'])}</a></h2>
<p class="post-excerpt">{html.escape(excerpt)}</p>
<a class="read-more" href="clanky/{p['slug']}.html">Číst dál →</a>
</div>"""

    hero = f'<div class="hero"><h1>{html.escape(SITE_NAME)}</h1><p>{html.escape(SITE_DESC)}</p></div>'
    sidebar = build_sidebar(posts, categories, '')
    homepage_body = f'{hero}<div class="site-wrapper"><main>{cards}</main>{sidebar}</div>'
    write(out/'index.html', shell('Domů', homepage_body, categories, ''))

    # Article pages
    for p in only_posts:
        cat_badges = ''.join(
            f'<a class="cat-badge" href="../kategorie/{slugify(c)}.html">{html.escape(c)}</a>'
            for c in p['categories']
        )
        sidebar = build_sidebar(posts, categories, '../')
        body = f"""<div class="site-wrapper">
<main><div class="post-card">
<div class="article-header">
<div class="post-meta"><span>📅 {format_date(p['date'])}</span><span>✍️ {html.escape(p['author'])}</span>{cat_badges}</div>
<h1>{html.escape(p['title'])}</h1>
</div>
<div class="article-body">{p['content']}</div>
</div></main>
{sidebar}
</div>"""
        write(out/'clanky'/f"{p['slug']}.html", shell(p['title'], body, categories, '../'))

    # Static pages
    for p in posts:
        if p['post_type'] != 'page':
            continue
        body = f"""<div class="site-wrapper full">
<main><div class="post-card">
<div class="article-header"><h1>{html.escape(p['title'])}</h1></div>
<div class="article-body">{p['content']}</div>
</div></main>
</div>"""
        write(out/'stranky'/f"{p['slug']}.html", shell(p['title'], body, categories, '../'))

    # Category pages
    for cat in categories:
        cat_posts = [p for p in only_posts if cat['name'] in p['categories']]
        cards = ''
        for p in cat_posts:
            excerpt = p['excerpt'] or make_excerpt(p['content'])
            cards += f"""<div class="post-card">
<div class="post-meta"><span>📅 {format_date(p['date'])}</span><span>✍️ {html.escape(p['author'])}</span></div>
<h2><a href="../clanky/{p['slug']}.html">{html.escape(p['title'])}</a></h2>
<p class="post-excerpt">{html.escape(excerpt)}</p>
<a class="read-more" href="../clanky/{p['slug']}.html">Číst dál →</a>
</div>"""
        sidebar = build_sidebar(posts, categories, '../')
        body = f"""<div class="site-wrapper">
<main>
<h1 class="page-title">📂 {html.escape(cat['name'])}</h1>
<p class="page-subtitle">{len(cat_posts)} článků v této kategorii</p>
{cards}
</main>{sidebar}</div>"""
        write(out/'kategorie'/f"{cat['slug']}.html",
              shell(cat['name'], body, categories, '../', active_cat=cat['name']))

    # RSS feed
    items = ''
    for p in only_posts[:20]:
        items += f"""<item>
<title><![CDATA[{p['title']}]]></title>
<link>{SITE_URL}/clanky/{p['slug']}.html</link>
<pubDate>{p['date']}</pubDate>
<description><![CDATA[{make_excerpt(p['content'])}]]></description>
</item>\n"""
    write(out/'feed.xml', f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
<title>{SITE_NAME}</title>
<link>{SITE_URL}</link>
<description>{SITE_DESC}</description>
<language>cs</language>
{items}</channel></rss>""")

    n_posts = len(only_posts)
    n_pages = sum(1 for p in posts if p['post_type']=='page')
    print(f"✅ Built {n_posts} posts, {n_pages} pages, {len(categories)} categories → {out}/")
    return n_posts, n_pages, len(categories)

if __name__ == '__main__':
    build()
