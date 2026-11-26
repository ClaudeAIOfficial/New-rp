#!/usr/bin/env python3
"""Build the SweetestNews static site from content/articles.json.

Run:  python3 build.py
Writes index.html, news.html, about.html and articles/<slug>.html.
To publish a new story, add an entry to content/articles.json and re-run.
"""
import json
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://sweetestnews.com"
ARTICLES = sorted(json.loads((ROOT / "content/articles.json").read_text(encoding="utf-8")),
                  key=lambda a: a["date"], reverse=True)
BY_SLUG = {a["slug"]: a for a in ARTICLES}

# Where form submissions (newsletter, contact, advertising) are delivered, via FormSubmit.co.
# The first submission sends an activation email to this address; click it once and forms go live.
FORM_EMAIL = "CHANGE-ME@example.com"
FORM_ENDPOINT = f"https://formsubmit.co/ajax/{FORM_EMAIL}"

# Google AdSense. Paste your publisher ID (e.g. "ca-pub-1234567890123456") to switch on Google ads.
# With only the ID set, Google Auto ads run site-wide and ads.txt is written.
# Add ad unit IDs from your AdSense dashboard to fill the boxes below with Google ads instead of house ads.
ADSENSE_CLIENT = ""
ADSENSE_SLOTS = {"box": "", "tall": "", "wide": ""}

# House ads shown in any box without a Google ad unit (edit content/ads.json).
HOUSE_ADS = json.loads((ROOT / "content/ads.json").read_text(encoding="utf-8"))

# Section pages: page slug -> (title, categories shown on it)
SECTIONS = {
    "viral": ("Viral", ["Viral"]),
    "space": ("Space & science", ["Space", "Science", "Aviation"]),
    "planet-earth": ("Planet Earth", ["Planet Earth"]),
}
CAT_PAGE = {c: slug for slug, (_, cats) in SECTIONS.items() for c in cats}

# Homepage layout (slugs). Anything not placed still appears on news.html.
HOME = {
    "lead": "sir-gobbles-pardoned-turkey-short-spine-goes-viral",
    "popular": ["nasa-moon-base-contracts-landers-rockets-rover", "nasa-asks-industry-how-to-save-hubble",
                "space-dust-points-to-ancient-ice-beyond-neptune", "nasa-swift-observatory-reenters-after-22-years",
                "chapea-crew-exits-simulated-mars-habitat-after-378-days"],
    "duo": ["voyager-1-reaches-one-light-day-from-earth", "kilauea-lava-fountain-660-feet-episode-56"],
    "sections": [
        ("space", "Space & science", ["nasa-unveils-x-70-fractal-experimental-aircraft",
                                      "nasa-swift-observatory-reenters-after-22-years",
                                      "nasa-asks-industry-how-to-save-hubble",
                                      "chapea-crew-exits-simulated-mars-habitat-after-378-days",
                                      "hubble-dwarf-galaxies-missing-oxygen",
                                      "teghaza-001-one-of-oldest-mars-meteorites"]),
        ("planet-earth", "Planet Earth", ["california-lost-60-percent-of-coastal-dunes",
                                          "super-typhoon-in-fa-busy-pacific-storm-season",
                                          "pine-creek-gorge-grand-canyon-of-pennsylvania"]),
    ],
}

LOGO_SVG = ('<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M14 32 3 22v20z" fill="#ff2e7e"/>'
            '<path d="M50 32l11-10v20z" fill="#ff2e7e"/><circle cx="32" cy="32" r="21" fill="#ff2e7e"/>'
            '<path d="M17 26c6-7 24-7 30 0M15 35c7 9 27 9 34 0" stroke="#fff" stroke-width="4.5" fill="none" '
            'stroke-linecap="round"/><circle cx="25" cy="22" r="3" fill="#fff" opacity=".55"/></svg>')
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Ccircle cx='32' "
           "cy='32' r='30' fill='%23ff2e7e'/%3E%3Cpath d='M20 26c4-6 20-6 24 0M18 34c6 8 22 8 28 0' stroke='%23fff' "
           "stroke-width='5' fill='none' stroke-linecap='round'/%3E%3C/svg%3E")


def nice_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def e(s):
    return escape(str(s), quote=True)


def src(path, base=""):
    return path if path.startswith("http") else base + path


def abs_src(path):
    return path if path.startswith("http") else f"{SITE}/{path}"


def img(a, eager=False, base=""):
    """Story image (agency-hosted or in assets/img); falls back to the pink placeholder."""
    alt_src = f' data-alt="{e(a["image_alt"])}"' if a.get("image_alt") else ""
    onerr = ("if(this.dataset.alt){this.src=this.dataset.alt;this.removeAttribute('data-alt')}"
             "else{this.remove()}")
    loading = "eager" if eager else "lazy"
    focus = f' style="object-position:{e(a["focus"])}"' if a.get("focus") else ""
    return (f'<span class="art"><img src="{e(src(a["image"], base))}"{alt_src}{focus} alt="{e(a["alt"])}" loading="{loading}" '
            f'referrerpolicy="no-referrer" onerror="{onerr}"></span>')


def meta(a, base=None):
    """Date + category tag. Pass base to make the tag a link (only where the meta is not inside another link)."""
    cat = e(a["category"])
    tag = (f'<a class="tag" href="{base}{CAT_PAGE[a["category"]]}.html">{cat}</a>' if base is not None
           else f'<span class="tag">{cat}</span>')
    return f'<div class="meta"><span>{nice_date(a["date"])}</span>{tag}</div>'


def link(a, base):
    return f'{base}articles/{a["slug"]}.html'


def page(title, desc, body, base="", current="", canonical="", og_image="", extra_head=""):
    nav_items = [("Home", f"{base}index.html", "home"), ("Latest", f"{base}news.html", "latest"),
                 ("Viral", f"{base}viral.html", "viral"),
                 ("Space &amp; science", f"{base}space.html", "space"),
                 ("Planet Earth", f"{base}planet-earth.html", "planet-earth"),
                 ("About", f"{base}about.html", "about"), ("Contact", f"{base}contact.html", "contact")]
    nav = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if k == current else ""}>{n}</a></li>'
                  for n, h, k in nav_items)
    index = json.dumps([{k: a[k] for k in ("slug", "title", "dek", "category")} for a in ARTICLES],
                       ensure_ascii=False).replace("</", "<\\/")
    adsense_head = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(ADSENSE_CLIENT)}" '
                    'crossorigin="anonymous"></script>') if ADSENSE_CLIENT else ""
    og = (f'<meta property="og:image" content="{e(og_image)}">\n<meta name="twitter:image" content="{e(og_image)}">'
          if og_image else "")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canonical or SITE + '/')}">
<meta property="og:site_name" content="SweetestNews">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canonical or SITE + '/')}">
<meta name="twitter:card" content="summary_large_image">
{og}
<meta name="theme-color" content="#ff2e7e">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@300;400;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{base}assets/style.css">
{extra_head}
{adsense_head}
</head>
<body data-base="{base}" data-form="{e(FORM_ENDPOINT)}">

<div class="bar"><div class="wrap">
  <span id="today">{nice_date(ARTICLES[0]["date"])}</span>
  <div class="r"><a href="#newsletter">Newsletter</a><a href="{base}news.html">Latest stories</a></div>
</div></div>

<header class="nav">
  <div class="wrap">
    <button class="icon-btn burger" id="burger" aria-label="Open menu" aria-expanded="false" aria-controls="menu">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M3 12h18M3 18h18"/></svg>
    </button>
    <a class="logo" href="{base}index.html" aria-label="SweetestNews home">{LOGO_SVG}<span>SWEETEST</span><strong>NEWS</strong></a>
    <ul class="menu" id="menu">{nav}<li><a href="{base}contact.html#advertise" class="pill">Advertise</a></li></ul>
    <button class="icon-btn" id="searchBtn" aria-label="Search" aria-expanded="false" aria-controls="search">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.6-4.6"/></svg>
    </button>
  </div>
  <div class="search" id="search"><div class="wrap">
    <form role="search" id="searchForm"><label class="sr" for="q">Search SweetestNews</label>
      <input id="q" type="search" placeholder="Search SweetestNews" autocomplete="off"><button class="btn">Search</button></form>
    <ul class="results" id="results" aria-live="polite"></ul>
  </div></div>
</header>

{body}

<footer id="newsletter">
  <div class="wrap">
    <div class="top">
      <a class="logo" href="{base}index.html">{LOGO_SVG}<span>SWEETEST</span><strong>NEWS</strong></a>
      <ul><li><a href="{base}news.html">Latest</a></li><li><a href="{base}about.html">About</a></li><li><a href="{base}about.html#sources">Sources &amp; images</a></li><li><a href="{base}contact.html#advertise">Advertise</a></li><li><a href="{base}contact.html">Contact</a></li></ul>
    </div>
    <div class="nl">
      <h3>The sweetest stories, in your inbox</h3>
      <p>The week's most important news, in one email every Sunday.</p>
      <form id="nlForm"><label class="sr" for="email">Email address</label>
        <input id="email" type="email" required placeholder="your@email.com" autocomplete="email"><button class="btn">Subscribe</button></form>
      <p class="ok" id="nlOk" aria-live="polite"></p>
    </div>
    <div class="copy"><span>© <span id="yr">{date.today().year}</span> SweetestNews · sweetestnews.com</span><span>Photo credits appear on each story.</span></div>
  </div>
</footer>
<script>window.SN_INDEX={index};</script>
<script src="{base}assets/site.js" defer></script>
</body>
</html>
"""


def ad(kind="box", base="", nth=0):
    """One ad box. kind: box (300x250), tall (300x600) or wide (728x90 banner)."""
    label = '<span class="adlabel">Advertisement</span>'
    if ADSENSE_CLIENT and ADSENSE_SLOTS.get(kind):
        fmt = 'data-ad-format="horizontal"' if kind == "wide" else 'data-ad-format="auto"'
        return (f'<div class="ad {kind}">{label}<ins class="adsbygoogle" style="display:block" '
                f'data-ad-client="{e(ADSENSE_CLIENT)}" data-ad-slot="{e(ADSENSE_SLOTS[kind])}" {fmt} '
                f'data-full-width-responsive="true"></ins>'
                f'<script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></div>')
    pool = [x for x in HOUSE_ADS if kind in x["sizes"]]
    x = pool[nth % len(pool)]
    url = x["url"] if x["url"].startswith(("http", "#")) else base + x["url"]
    ext = ' target="_blank" rel="sponsored noopener"' if x["url"].startswith("http") else ""
    return (f'<div class="ad {kind}">{label}<a class="house {e(x["theme"])}" href="{e(url)}"{ext} data-ad="{e(x["id"])}">'
            f'<span class="by">{e(x["advertiser"])}</span><b>{e(x["headline"])}</b><span class="txt">{e(x["text"])}</span>'
            f'<span class="cta">{e(x["cta"])} →</span></a></div>')


def sidebar(a_slug, base):
    trending = [x for x in ARTICLES if x["slug"] != a_slug][:5]
    items = "".join(f'<li><a href="{link(x, base)}"><span>{i}</span>{e(x["title"])}</a></li>'
                    for i, x in enumerate(trending, 1))
    sponsors = (f'<p class="spnote">Put your brand in front of SweetestNews readers on every article.</p>'
                f'<a class="btn" href="{base}contact.html#advertise">Become a sponsor</a>')
    return (f'<aside class="side">{ad("box", base, 1)}'
            f'<div class="box"><h3>Trending now</h3><ol class="trend">{items}</ol></div>'
            f'<div class="box"><h3>Sponsor SweetestNews</h3>{sponsors}</div>'
            f'{ad("tall", base, 0)}</aside>')


def card(a, base, cls="", heading="h3", show_intro=True, eager=False):
    intro = f'<p class="intro">{e(a["dek"])}</p>' if show_intro else ""
    return (f'<article class="{cls}"><a href="{link(a, base)}">{img(a, eager, base)}{meta(a)}'
            f'<{heading} class="t">{e(a["title"])}</{heading}>{intro}</a></article>')


def build_home():
    lead = BY_SLUG[HOME["lead"]]
    popular = "".join(f'<article>{meta(BY_SLUG[s], "")}<h3 class="t"><a href="{link(BY_SLUG[s], "")}">'
                      f'{e(BY_SLUG[s]["title"])}</a></h3></article>' for s in HOME["popular"])
    duo = "".join(card(BY_SLUG[s], "", heading="h2") for s in HOME["duo"])
    leader = ad("wide", "", 2)
    sections = leader.join(
        f'<section class="sec" id="{sid}"><h2><a href="{sid}.html">{e(name)}</a></h2><div class="grid">'
        + "".join(card(BY_SLUG[s], "") for s in slugs)
        + f'</div><div class="more"><a href="{sid}.html">More {e(name.lower())} →</a></div></section>'
        for sid, name, slugs in HOME["sections"])
    body = f"""<main class="wrap">
  <h1 class="sr">SweetestNews: today's top stories</h1>
  <section class="hero">
    <div class="pop"><h2>Popular</h2>{popular}{ad("box", "", 0)}</div>
    <div class="lead">{card(lead, "", heading="h2", eager=True)}</div>
  </section>
  <section class="duo">{duo}</section>
  {sections}
  <aside class="cta">
    <div><small>New on the site</small><h3>The Sweetest Daily</h3><p>The day's best stories, every morning, free.</p></div>
    <div class="acts"><a class="btn" href="#newsletter" data-focus="email">Subscribe</a><a class="btn ghost" href="news.html">Read the latest</a></div>
  </aside>
  <aside class="band">
    <div><h3>Where do our stories come from?</h3><p>Every story links to its original source, and every photo is credited.</p></div>
    <a class="btn dark" href="about.html#sources">How we report →</a>
  </aside>
</main>"""
    (ROOT / "index.html").write_text(page(
        "SweetestNews: News, Science and Everything Worth Reading",
        "SweetestNews brings you the day's top stories in space, science and our planet, with every source linked.",
        body, current="home", og_image=abs_src(lead["image"])), encoding="utf-8")


def build_article(a):
    base = "../"
    more = [x for x in ARTICLES if x["slug"] != a["slug"]]
    more = ([x for x in more if x["category"] == a["category"]] + [x for x in more if x["category"] != a["category"]])[:3]
    def block(p):
        if isinstance(p, str):
            return f"<p>{e(p)}</p>"
        if "h" in p:
            return f'<h2>{e(p["h"])}</h2>'
        if p.get("wide"):  # screenshots: show whole image, no crop
            return (f'<figure class="shot"><img src="{e(src(p["img"], base))}" alt="{e(p["alt"])}" loading="lazy">'
                    f'<figcaption>{e(p["caption"])} <b>{e(p["credit"])}</b></figcaption></figure>')
        return (f'<figure><span class="art"><img src="{e(src(p["img"], base))}" alt="{e(p["alt"])}" loading="lazy" '
                f'onerror="this.remove()"></span><figcaption>{e(p["caption"])} <b>Credit: {e(p["credit"])}</b>'
                f'</figcaption></figure>')
    paras = "".join(block(p) for p in a["body"])
    if a.get("source_url"):
        source_line = (f'This story is based on information from {e(a["source"])}: '
                       f'<a href="{e(a["source_url"])}" rel="noopener">{e(a["source_title"])}</a>.')
    else:
        source_line = f'This story is based on {e(a["source"])}.'
    img_via = f', via {e(a["source"])}' if a.get("source_url") else ""
    url = f'{SITE}/articles/{a["slug"]}.html'
    ld = json.dumps({
        "@context": "https://schema.org", "@type": "NewsArticle", "headline": a["title"],
        "description": a["dek"], "datePublished": a["date"], "image": [abs_src(a["image"])],
        "publisher": {"@type": "Organization", "name": "SweetestNews"}, "mainEntityOfPage": url,
        "isBasedOn": a.get("source_url") or None}, ensure_ascii=False).replace("</", "<\\/")
    body = f"""<main class="wrap">
  <div class="crumbs"><a href="../index.html">Home</a> › <a href="../{CAT_PAGE[a["category"]]}.html">{e(SECTIONS[CAT_PAGE[a["category"]]][0])}</a></div>
  <div class="withside"><article class="story">
    {meta(a, base)}
    <h1>{e(a["title"])}</h1>
    <p class="dek">{e(a["dek"])}</p>
    <figure>{img(a, eager=True, base=base)}<figcaption>{e(a["caption"])} <b>Credit: {e(a["credit"])}</b></figcaption></figure>
    <div class="body">{paras}</div>
    <div class="srcbox">
      <p><strong>Source:</strong> {source_line}</p>
      {f'<p><strong>Note:</strong> {e(a["note"])}</p>' if a.get("note") else ""}
      <p><strong>Images:</strong> {e(a["credit"])}{img_via}.</p>
    </div>
    <div class="share"><button type="button" id="copyLink">Copy link</button></div>
  </article>
  {sidebar(a["slug"], base)}</div>
  <section class="sec"><h2>More stories</h2><div class="grid">{"".join(card(x, base) for x in more)}</div></section>
</main>"""
    out = ROOT / "articles" / f'{a["slug"]}.html'
    out.write_text(page(f'{a["title"]} | SweetestNews', a["dek"], body, base=base, canonical=url,
                        og_image=abs_src(a["image"]),
                        extra_head=f'<script type="application/ld+json">{ld}</script>'), encoding="utf-8")


def list_page(filename, heading, items, current, desc):
    rows = "".join(f'<a class="row" href="articles/{a["slug"]}.html">{img(a)}<div>{meta(a)}'
                   f'<h2 class="t">{e(a["title"])}</h2><p class="intro">{e(a["dek"])}</p></div></a>'
                   for a in items) or '<p class="empty">No stories here yet.</p>'
    body = f'<main class="wrap"><div class="list"><h1>{e(heading)}</h1>{rows}</div></main>'
    (ROOT / filename).write_text(page(f"{heading} | SweetestNews", desc, body, current=current,
                                      canonical=f"{SITE}/{filename}"), encoding="utf-8")


def build_news():
    list_page("news.html", "Latest stories", ARTICLES, "latest", "Every SweetestNews story, newest first.")
    for slug, (title, cats) in SECTIONS.items():
        list_page(f"{slug}.html", title, [a for a in ARTICLES if a["category"] in cats], slug,
                  f"{title} stories from SweetestNews.")


def build_about():
    body = """<main class="wrap"><div class="page">
  <h1>About SweetestNews</h1>
  <p>SweetestNews covers the stories worth your time, from space and science to the planet we live on, in plain English and without the noise.</p>
  <h2 id="sources">Sources and images</h2>
  <p>Our stories are written by SweetestNews. Many are based on official public sources, mainly U.S. government agencies such as NASA and the U.S. Geological Survey, and each story names its source so you can check the details.</p>
  <p>Agency photos are credited exactly as the agency credits them. U.S. government works are generally in the public domain; some are produced with partners (for example NASA/JPL-Caltech or ESA). Photos from the people in our stories are credited to their owners. Use of agency images does not imply endorsement by NASA, USGS or any other agency.</p>
  <h2 id="contact">Contact and advertising</h2>
  <p>Have a tip, a correction or want to advertise? Use our <a href="contact.html">contact form</a>, or see <a href="contact.html#advertise">advertising options</a>.</p>
</div></main>"""
    (ROOT / "about.html").write_text(page("About | SweetestNews", "About SweetestNews, our sources and how we credit images.",
                                          body, current="about", canonical=f"{SITE}/about.html"), encoding="utf-8")


def build_contact():
    body = """<main class="wrap"><div class="page">
  <h1>Contact SweetestNews</h1>
  <p>Send us a news tip, a correction or a question, or ask about advertising. We read every message.</p>
  <form class="cform" id="contactForm">
    <label>Topic<select name="topic" id="topic">
      <option value="News tip">News tip</option><option value="Advertising">Advertising and sponsorship</option>
      <option value="Correction">Correction</option><option value="Other">Something else</option></select></label>
    <label>Your name<input name="name" required autocomplete="name"></label>
    <label>Your email<input name="email" type="email" required autocomplete="email"></label>
    <label>Message<textarea name="message" rows="6" required></textarea></label>
    <input type="text" name="_honey" class="sr" tabindex="-1" autocomplete="off" aria-hidden="true">
    <button class="btn" type="submit">Send message</button>
    <p class="ok" id="contactOk" aria-live="polite"></p>
  </form>
  <h2 id="advertise">Advertise with SweetestNews</h2>
  <p>We offer a sidebar box (300 × 250) on every article, a tall sidebar unit (300 × 600), a homepage banner (728 × 90) and three sponsor spots with your logo and link. Choose “Advertising and sponsorship” above and tell us what you have in mind.</p>
</div></main>"""
    (ROOT / "contact.html").write_text(page("Contact | SweetestNews", "Contact SweetestNews: news tips, corrections and advertising.",
                                            body, current="contact", canonical=f"{SITE}/contact.html"), encoding="utf-8")


if __name__ == "__main__":
    (ROOT / "articles").mkdir(exist_ok=True)
    for a in ARTICLES:
        build_article(a)
    build_home()
    build_news()
    build_about()
    build_contact()
    if ADSENSE_CLIENT:
        (ROOT / "ads.txt").write_text(f"google.com, {ADSENSE_CLIENT.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
    print(f"Built {len(ARTICLES)} articles + index, news, about")
