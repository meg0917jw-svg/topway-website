# -*- coding: utf-8 -*-
"""
TOPWAY 網站產生器
用法：  python3 build.py
輸出：  ../site/  （整個資料夾上傳到網站主機根目錄即可）
"""
import html, json, os, shutil
from content import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "site")

LANGS = {
    "zh": {"i": 0, "dir": "zh-tw", "html": "zh-Hant-TW", "hreflang": "zh-Hant-TW", "og": "zh_TW", "label": "繁中"},
    "en": {"i": 1, "dir": "en", "html": "en", "hreflang": "en", "og": "en_US", "label": "EN"},
}
E = html.escape


def tr(pair, L):
    if isinstance(pair, dict):
        return pair[L]
    return pair[LANGS[L]["i"]]


def T(pair, L):  # translated + escaped
    return E(tr(pair, L))


def rel(frm, to):
    r = os.path.relpath(to, os.path.dirname(frm) or ".")
    return r.replace(os.sep, "/")


def url(path):
    if path.endswith("index.html"):
        path = path[: -len("index.html")]
    return SITE_URL + "/" + path


PROD = {p["slug"]: p for p in PRODUCTS}
CAT = {c["slug"]: c for c in CATEGORIES}


def P(L, sub):  # page path inside a language
    return LANGS[L]["dir"] + "/" + sub


# ---------------- SVG sprite ----------------
SPRITE = """<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<symbol id="mark" viewBox="0 0 120 108"><circle cx="60" cy="30" r="22" fill="none" stroke="#2F8CFF" stroke-width="8"/><circle cx="33" cy="76" r="22" fill="none" stroke="#FF3B4E" stroke-width="8"/><circle cx="87" cy="76" r="22" fill="none" stroke="#4ED36A" stroke-width="8"/></symbol>
<symbol id="circ" viewBox="0 0 300 200"><g fill="none" stroke-width="1.4"><path d="M300 20 H190 L160 50 H70" stroke="#2F8CFF"/><path d="M300 50 H210 L180 80 H110" stroke="#2F8CFF" opacity=".8"/><path d="M300 90 H170 L140 120 H40" stroke="#4ED36A"/><path d="M300 130 H230 L200 160 H120" stroke="#4ED36A" opacity=".8"/><path d="M300 170 H250 L230 190 H160" stroke="#2F8CFF" opacity=".6"/></g><circle cx="70" cy="50" r="3.5" fill="#2F8CFF"/><circle cx="110" cy="80" r="3.5" fill="#2F8CFF"/><circle cx="40" cy="120" r="3.5" fill="#4ED36A"/><circle cx="120" cy="160" r="3.5" fill="#4ED36A"/><circle cx="160" cy="190" r="3.5" fill="#2F8CFF"/></symbol>
<symbol id="p-board" viewBox="0 0 120 90"><rect x="6" y="6" width="108" height="78" rx="4" fill="#0B1A33"/><rect x="40" y="26" width="34" height="34" rx="2" fill="#2F8CFF"/><rect x="46" y="32" width="22" height="22" fill="#13294D"/><g fill="#93A3BC"><rect x="14" y="14" width="18" height="8"/><rect x="14" y="28" width="18" height="8"/><rect x="84" y="14" width="22" height="30"/><rect x="14" y="66" width="40" height="8"/><rect x="62" y="66" width="44" height="8"/></g><g stroke="#4ED36A" stroke-width="1.2" fill="none"><path d="M32 18 H40 V26"/><path d="M74 44 H84"/></g></symbol>
<symbol id="p-box" viewBox="0 0 120 90"><rect x="10" y="18" width="100" height="58" rx="5" fill="#0B1A33"/><g fill="#93A3BC" opacity=".55"><rect x="18" y="26" width="3" height="40"/><rect x="25" y="26" width="3" height="40"/><rect x="32" y="26" width="3" height="40"/><rect x="39" y="26" width="3" height="40"/></g><g fill="#93A3BC"><rect x="56" y="54" width="12" height="8" rx="1"/><rect x="72" y="54" width="12" height="8" rx="1"/><rect x="88" y="54" width="14" height="8" rx="1"/></g><circle cx="96" cy="30" r="3" fill="#4ED36A"/></symbol>
<symbol id="p-panel" viewBox="0 0 120 90"><rect x="8" y="8" width="104" height="66" rx="4" fill="#0B1A33"/><rect x="14" y="14" width="92" height="54" fill="#13294D"/><path d="M20 56 L40 40 L56 48 L80 26 L100 34" stroke="#2F8CFF" stroke-width="2.5" fill="none"/><circle cx="80" cy="26" r="3" fill="#4ED36A"/><rect x="48" y="74" width="24" height="10" fill="#93A3BC"/></symbol>
<symbol id="p-gw" viewBox="0 0 120 90"><rect x="14" y="30" width="92" height="40" rx="5" fill="#0B1A33"/><path d="M38 30 V12 M82 30 V12" stroke="#93A3BC" stroke-width="3" stroke-linecap="round"/><g fill="#93A3BC"><rect x="24" y="50" width="12" height="10" rx="1"/><rect x="40" y="50" width="12" height="10" rx="1"/><rect x="56" y="50" width="12" height="10" rx="1"/></g><circle cx="84" cy="42" r="3" fill="#4ED36A"/><circle cx="94" cy="42" r="3" fill="#2F8CFF"/></symbol>
</defs></svg>"""

ICONS = {
    "board": '<rect x="4" y="4" width="22" height="22" rx="2" stroke="#0B1A33" stroke-width="2" fill="none"/><rect x="10" y="10" width="10" height="10" fill="#2F8CFF"/><path d="M8 1v3M15 1v3M22 1v3M8 26v3M15 26v3M22 26v3" stroke="#0B1A33" stroke-width="2"/>',
    "pc": '<rect x="3" y="7" width="24" height="16" rx="2" stroke="#0B1A33" stroke-width="2" fill="none"/><path d="M7 11v8M10 11v8M13 11v8" stroke="#93A3BC" stroke-width="1.6"/><circle cx="22" cy="12" r="1.8" fill="#4ED36A"/>',
    "ai": '<circle cx="15" cy="15" r="5" fill="#2F8CFF"/><circle cx="5" cy="6" r="2.5" stroke="#0B1A33" stroke-width="2" fill="none"/><circle cx="25" cy="6" r="2.5" stroke="#0B1A33" stroke-width="2" fill="none"/><circle cx="5" cy="24" r="2.5" stroke="#0B1A33" stroke-width="2" fill="none"/><circle cx="25" cy="24" r="2.5" stroke="#0B1A33" stroke-width="2" fill="none"/><path d="M7 8l4 4M23 8l-4 4M7 22l4-4M23 22l-4-4" stroke="#0B1A33" stroke-width="1.6"/>',
    "panel": '<rect x="3" y="4" width="24" height="17" rx="2" stroke="#0B1A33" stroke-width="2" fill="none"/><path d="M7 16l5-4 4 2 6-5" stroke="#2F8CFF" stroke-width="2" fill="none"/><path d="M11 26h8M15 21v5" stroke="#0B1A33" stroke-width="2"/>',
    "iot": '<rect x="5" y="13" width="20" height="11" rx="2" stroke="#0B1A33" stroke-width="2" fill="none"/><path d="M10 13V6M20 13V6" stroke="#0B1A33" stroke-width="2"/><circle cx="20" cy="18.5" r="1.8" fill="#4ED36A"/><path d="M4 5a8 8 0 0 1 4-3M26 5a8 8 0 0 0-4-3" stroke="#2F8CFF" stroke-width="1.8" fill="none"/>',
    "custom": '<path d="M18 4l8 8-12 12H6v-8z" stroke="#0B1A33" stroke-width="2" fill="none"/><path d="M15 7l8 8" stroke="#2F8CFF" stroke-width="2"/><circle cx="10" cy="20" r="1.8" fill="#FF3B4E"/>',
}


# ---------------- structured data ----------------
def org_ld(L):
    c = COMPANY
    d = {
        "@type": "Organization", "@id": SITE_URL + "/#organization",
        "name": tr(c["name"], L), "alternateName": [c["name"][0], c["name"][1], "TOPWAY", "佳緯電子"],
        "url": SITE_URL + "/", "logo": SITE_URL + "/assets/logo.png",
        "telephone": c["tel"], "faxNumber": c["fax"], "taxID": c["tax_id"],
        "address": {"@type": "PostalAddress", "streetAddress": tr(c["street"], L), "addressLocality": tr(c["district"], L),
                    "addressRegion": tr(c["city"], L), "postalCode": c["postal"], "addressCountry": c["country"]},
        "contactPoint": {"@type": "ContactPoint", "telephone": c["tel"], "contactType": "sales", "availableLanguage": ["zh-Hant", "en"]},
        "knowsAbout": [tr(x["name"], L) for x in CATEGORIES],
    }
    if c["email"]:
        d["email"] = c["email"]
        d["contactPoint"]["email"] = c["email"]
    return d


def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": url(p)} for i, (n, p) in enumerate(items)]}


def faq_ld(faqs, L):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": tr(q, L), "acceptedAnswer": {"@type": "Answer", "text": tr(a, L)}} for q, a in faqs]}


def ld_script(objs):
    data = {"@context": "https://schema.org", "@graph": objs}
    s = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{s}\n</script>'


# ---------------- layout ----------------
def nav_data(L):
    return [
        ("products", "products/index.html", [(tr(c["name"], L), "products/" + c["slug"] + ".html", c) for c in CATEGORIES]),
        ("solutions", "solutions/index.html", [(tr(s["name"], L), "solutions/" + s["slug"] + ".html", None) for s in SOLUTIONS]),
        ("support", "support.html", None),
        ("about", "about.html", [(tr(UI["about"], L), "about.html", None), (tr(UI["news"], L), "news.html", None)]),
        ("contact", "contact.html", None),
    ]


def header(L, path, section):
    lg = LANGS[L]
    other = "en" if L == "zh" else "zh"
    sub = path.split("/", 1)[1]
    alt_path = P(other, sub)
    h = [f'<a class="skip" href="#main">{T(UI["skip"], L)}</a>', SPRITE]
    h.append('<div class="util"><div class="container">')
    h.append(f'<a href="{rel(path, P(L, "news.html"))}">{T(UI["news"], L)}</a>')
    h.append(f'<a href="{rel(path, P(L, "support.html"))}">{T(UI["support"], L)}</a>')
    h.append(f'<a href="{rel(path, P(L, "contact.html"))}">{T(UI["contact"], L)}</a>')
    zh_href = rel(path, P("zh", sub)); en_href = rel(path, P("en", sub))
    h.append(f'<nav class="lang" aria-label="Language"><a href="{zh_href}" hreflang="zh-Hant-TW" lang="zh-Hant" aria-current="{str(L=="zh").lower()}">繁中</a>'
             f'<a href="{en_href}" hreflang="en" lang="en" aria-current="{str(L=="en").lower()}">EN</a></nav>')
    h.append('</div></div>')

    home = rel(path, P(L, "index.html"))
    brand = f'<a class="brand" href="{home}" aria-label="TOPWAY {T(COMPANY["short"], "zh")}"><svg viewBox="0 0 120 108" aria-hidden="true"><use href="#mark"/></svg><span><b>TOPWAY</b><small>{"佳緯電子" if L=="zh" else "ELECTRONICS"}</small></span></a>'
    h.append(f'<header class="main"><div class="container">{brand}<nav class="primary" aria-label="{T(UI["menu"], L)}"><ul>')
    drawer = []
    for key, href, kids in nav_data(L):
        cur = ' aria-current="page"' if key == section else ""
        top = rel(path, P(L, href))
        if kids and key in ("products", "solutions"):
            cols = []
            if key == "products":
                for name, k_href, c in kids:
                    subs = "".join(f'<li><a href="{rel(path, P(L, k_href))}">{E(tr(s, L))}</a></li>' for s in c["subs"])
                    cols.append(f'<div><b><a href="{rel(path, P(L, k_href))}">{E(name)}</a></b><ul>{subs}</ul></div>')
            else:
                cols.append('<div><ul>' + "".join(f'<li><a href="{rel(path, P(L, k))}">{E(n)}</a></li>' for n, k, _ in kids) + '</ul></div>')
            intro = tr(HOME["cat_desc"] if key == "products" else HOME["sol_desc"], L)
            h.append(f'<li><a href="{top}"{cur}>{T(UI[key], L)}</a><div class="mega"><div class="container"><div class="intro"><b>{T(UI[key], L)}</b><p>{E(intro)}</p>'
                     f'<a class="btn outline" href="{top}">{T(UI["overview"], L)} →</a></div><div class="cols">{"".join(cols)}</div></div></div></li>')
        else:
            h.append(f'<li><a href="{top}"{cur}>{T(UI[key], L)}</a></li>')
        if kids:
            items = [(tr(UI["overview"], L), top)] + [(n, rel(path, P(L, k))) for n, k, _ in kids]
            drawer.append(f'<details><summary>{T(UI[key], L)}</summary><ul>' + "".join(f'<li><a href="{u}">{E(n)}</a></li>' for n, u in items) + '</ul></details>')
        else:
            drawer.append(f'<a class="solo" href="{top}">{T(UI[key], L)}</a>')
    contact = rel(path, P(L, "contact.html"))
    h.append(f'</ul></nav><div class="head-cta"><a class="btn primary" href="{contact}">{T(UI["quote"], L)}</a>'
             f'<button class="icon-btn burger" type="button" aria-label="{T(UI["menu"], L)}" aria-expanded="false" aria-controls="drawer"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button></div></div>')
    h.append(f'<nav class="drawer" id="drawer" aria-label="{T(UI["menu"], L)}"><div class="container">{"".join(drawer)}<a class="solo" href="{contact}" style="color:var(--blue-d)">{T(UI["quote"], L)}</a></div></nav></header>')
    return "\n".join(h)


def footer(L, path):
    c = COMPANY
    cols = [
        ("products", [(tr(x["name"], L), "products/" + x["slug"] + ".html") for x in CATEGORIES]),
        ("solutions", [(tr(x["name"], L), "solutions/" + x["slug"] + ".html") for x in SOLUTIONS]),
        ("support", [(tr(UI["support"], L), "support.html"), (tr(UI["faq"], L), "support.html#faq"), ("RMA", "support.html#rma")]),
        ("about", [(tr(UI["about"], L), "about.html"), (tr(UI["news"], L), "news.html"), (tr(UI["contact"], L), "contact.html")]),
    ]
    home = rel(path, P(L, "index.html"))
    f = ['<footer><div class="container"><div class="f-top"><div class="f-brand">']
    f.append(f'<a class="brand" href="{home}"><svg viewBox="0 0 120 108" aria-hidden="true"><use href="#mark"/></svg><span><b>TOPWAY</b><small>{"佳緯電子" if L=="zh" else "ELECTRONICS"}</small></span></a>')
    f.append(f'<address><div>{T(c["name"], L)}</div><div><span class="k">TEL</span>{c["tel"]}</div><div><span class="k">FAX</span>{c["fax"]}</div>')
    if c["email"]:
        f.append(f'<div><span class="k">EMAIL</span>{E(c["email"])}</div>')
    f.append(f'<div><span class="k">{"地址" if L=="zh" else "ADD"}</span>{T(c["full_addr"], L)}</div><div><span class="k">{"統編" if L=="zh" else "TAX ID"}</span>{c["tax_id"]}</div></address></div>')
    for key, items in cols:
        f.append(f'<div><b class="h">{T(UI[key], L)}</b><ul>' + "".join(f'<li><a href="{rel(path, P(L, h.split("#")[0]))}{("#" + h.split("#")[1]) if "#" in h else ""}">{E(n)}</a></li>' for n, h in items) + '</ul></div>')
    note = f' ｜ {T(UI["sample"], L)}' if SHOW_SAMPLE_NOTE else ""
    f.append(f'</div><div class="f-bottom"><span>© 2026 {T(c["name"], L)}{note}</span><nav><a href="{rel(path, P(L, "privacy.html"))}">{T(UI["privacy"], L)}</a></nav></div></div></footer>')
    return "\n".join(f)


def cta(L, path):
    return (f'<section class="band"><div class="container"><div class="cta"><svg class="bg-circuit" style="width:420px;right:-60px;opacity:.25" viewBox="0 0 300 200" aria-hidden="true"><use href="#circ"/></svg>'
            f'<div><h2>{T(UI["cta_title"], L)}</h2><p>{T(UI["cta_desc"], L)}</p></div><div class="actions"><a class="btn primary" href="{rel(path, P(L, "contact.html"))}">{T(UI["quote"], L)}</a>'
            f'<a class="btn ghost" href="{rel(path, P(L, "support.html"))}">{T(UI["support"], L)}</a></div></div></div></section>')


def page_hero(L, path, crumbs, h1, lede, eyebrow=""):
    items = "".join(f'<li><a href="{rel(path, p)}">{E(n)}</a></li>' if i < len(crumbs) - 1 else f'<li aria-current="page">{E(n)}</li>' for i, (n, p) in enumerate(crumbs))
    eb = f'<div class="eyebrow">{E(eyebrow)}</div>' if eyebrow else ""
    return (f'<section class="page-hero"><svg class="bg-circuit" viewBox="0 0 300 200" aria-hidden="true"><use href="#circ"/></svg><div class="container">'
            f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{items}</ol></nav>{eb}<h1>{E(h1)}</h1><p class="lede">{E(lede)}</p></div></section>')


def faq_html(faqs, L, hid="faq"):
    if not faqs:
        return ""
    qs = "".join(f'<details><summary>{T(q, L)}</summary><div class="a"><p>{T(a, L)}</p></div></details>' for q, a in faqs)
    return f'<h2 id="{hid}">{T(UI["faq"], L)}</h2><div class="faq">{qs}</div>'


def prod_visual(p, path, eager=False):
    """產品圖：後台有上傳照片就用照片，否則用內建插圖。"""
    img = (p.get("image") or "").strip()
    if img:
        load = 'fetchpriority="high"' if eager else 'loading="lazy"'
        return f'<img class="photo" src="{E(rel(path, img.lstrip("/")))}" alt="{E(p["model"])}" {load} decoding="async">'
    return f'<svg viewBox="0 0 120 90" role="img" aria-label="{E(p["model"])}"><use href="#{p["art"]}"/></svg>'


def prod_card(p, L, path):
    badge = f'<span class="badge">{p["badge"]}</span>' if p["badge"] else ""
    lis = "".join(f'<li>{T(k, L)}</li>' for k in p["key"][:3])
    return (f'<a class="prod" href="{rel(path, P(L, "products/" + p["slug"] + ".html"))}"><div class="ph">{badge}{prod_visual(p, path)}</div>'
            f'<div class="body"><span class="kind">{T(p["kind"], L)}</span><h3 class="model">{E(p["model"])}</h3><ul>{lis}</ul></div></a>')


def cat_card(c, L, path, tag="h3"):
    return (f'<a class="cat" href="{rel(path, P(L, "products/" + c["slug"] + ".html"))}"><span class="ic"><svg viewBox="0 0 30 30" aria-hidden="true">{ICONS[c["icon"]]}</svg></span>'
            f'<{tag}>{T(c["name"], L)}</{tag}><p>{T(c["short"], L)}</p><span class="go">{T(UI["learn"], L)}</span></a>')


def updated(L):
    return f'<p class="updated">{T(UI["updated"], L)}：<time datetime="{UPDATED}">{UPDATED}</time></p>'


def document(L, path, title, desc, body, ld, section, og_type="website"):
    lg = LANGS[L]
    sub = path.split("/", 1)[1]
    canon = url(path)
    alts = "\n".join([f'<link rel="alternate" hreflang="{LANGS[x]["hreflang"]}" href="{url(P(x, sub))}">' for x in LANGS]
                     + [f'<link rel="alternate" hreflang="x-default" href="{url(P("zh", sub))}">'])
    css = rel(path, "assets/style.css"); js = rel(path, "assets/site.js"); ico = rel(path, "assets/favicon.svg")
    full_title = title if "TOPWAY" in title or "佳緯" in title else f"{title}｜{'佳緯電子 TOPWAY' if L=='zh' else 'TOPWAY Electronics'}"
    if L == "en" and "｜" in full_title:
        full_title = full_title.replace("｜", " | ")
    return f"""<!doctype html>
<html lang="{lg["html"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
{alts}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{'佳緯電子 TOPWAY' if L=='zh' else 'TOPWAY Electronics'}">
<meta property="og:title" content="{E(full_title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE_URL}/assets/og-image.jpg">
<meta property="og:locale" content="{lg["og"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0B1A33">
<link rel="icon" href="{ico}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&family=Space+Grotesk:wght@500;700&display=swap">
<link rel="stylesheet" href="{css}">
{ld_script(ld)}
<script src="{js}" defer></script>
</head>
<body>
{header(L, path, section)}
<main id="main">
{body}
</main>
{footer(L, path)}
</body>
</html>
"""


# ---------------- pages ----------------
PAGES = []  # (path, lastmod, priority)


def write(path, text, priority="0.6", sitemap=True):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)
    if sitemap and path.startswith(("zh-tw/", "en/")):
        PAGES.append((path, priority))


def build_lang(L):
    H = lambda p: P(L, p)
    home_c = (tr(UI["home"], L), H("index.html"))
    org = org_ld(L)
    website = {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/", "name": "TOPWAY " + tr(COMPANY["short"], "zh"),
               "inLanguage": ["zh-Hant-TW", "en"], "publisher": {"@id": SITE_URL + "/#organization"}}

    # ---- home ----
    path = H("index.html")
    feat = "".join(prod_card(p, L, path) for p in PRODUCTS)
    cats = "".join(cat_card(c, L, path) for c in CATEGORIES)
    sols = "".join(sol_card(s, L, path) for s in SOLUTIONS)
    why = "".join(f'<div class="why-item"><h3>{T(a, L)}</h3><p>{T(b, L)}</p></div>' for a, b in WHY)
    news = news_list(NEWS[:3], L)
    body = f"""<section class="page-hero hero"><svg class="bg-circuit" viewBox="0 0 300 200" aria-hidden="true"><use href="#circ"/></svg><div class="container">
<div><div class="eyebrow">{E(HOME["eyebrow"])}</div><h1>{T(HOME["h1"], L)}</h1><p class="lede">{T(HOME["lede"], L)}</p>
<div class="actions"><a class="btn primary" href="{rel(path, H("products/index.html"))}">{T(UI["products"], L)} →</a><a class="btn ghost" href="{rel(path, H("contact.html"))}">{T(UI["quote"], L)}</a></div></div>
<div class="art"><svg viewBox="0 0 120 90" aria-hidden="true"><use href="#p-box"/></svg></div></div></section>
<section class="band" id="products"><div class="container"><div class="sec-head"><div><div class="eyebrow">Products</div><h2>{T(HOME["cat_title"], L)}</h2><p>{T(HOME["cat_desc"], L)}</p></div><a class="more" href="{rel(path, H("products/index.html"))}">{T(UI["view_all"], L)}</a></div><div class="cats">{cats}</div></div></section>
<section class="band tint"><div class="container"><div class="sec-head"><div><div class="eyebrow">Featured</div><h2>{T(HOME["feat_title"], L)}</h2></div></div><div class="prods">{feat}</div></div></section>
<section class="band"><div class="container"><div class="sec-head"><div><div class="eyebrow">Solutions</div><h2>{T(HOME["sol_title"], L)}</h2><p>{T(HOME["sol_desc"], L)}</p></div><a class="more" href="{rel(path, H("solutions/index.html"))}">{T(UI["view_all"], L)}</a></div><div class="sols">{sols}</div></div></section>
<section class="band why"><svg class="bg-circuit" style="top:auto;bottom:-20px;opacity:.15" viewBox="0 0 300 200" aria-hidden="true"><use href="#circ"/></svg><div class="container"><div class="sec-head"><div><div class="eyebrow">Why TOPWAY</div><h2>{T(HOME["why_title"], L)}</h2><p>{T(HOME["why_desc"], L)}</p></div><a class="btn ghost" href="{rel(path, H("about.html"))}">{T(UI["about"], L)}</a></div><div class="why-grid">{why}</div></div></section>
<section class="band tint"><div class="container"><div class="sec-head"><div><div class="eyebrow">News &amp; Events</div><h2>{T(HOME["news_title"], L)}</h2></div><a class="more" href="{rel(path, H("news.html"))}">{T(UI["view_all"], L)}</a></div>{news}</div></section>
{cta(L, path)}"""
    write(path, document(L, path, tr(HOME["title"], L), tr(HOME["desc"], L), body, [org, website], "home"), "1.0")

    # ---- products index ----
    path = H("products/index.html")
    title = ("產品中心｜工業電腦、嵌入式主機板、觸控平板電腦", "Products | Industrial PCs, Embedded Boards, Panel PCs")
    desc = ("佳緯電子產品分類：嵌入式主機板、無風扇工業電腦、邊緣 AI 運算、觸控平板電腦、IoT 閘道器與 OEM/ODM 客製化。", "TOPWAY product categories: embedded boards, fanless industrial PCs, edge AI, panel PCs, IoT gateways and OEM/ODM design.")
    crumbs = [home_c, (tr(UI["products"], L), path)]
    body = page_hero(L, path, crumbs, tr(("產品中心", "Products"), L), tr(desc, L), "Products")
    body += f'<section class="band"><div class="container"><div class="cats">{"".join(cat_card(c, L, path, "h2") for c in CATEGORIES)}</div></div></section>'
    body += f'<section class="band tint"><div class="container"><div class="sec-head"><div><h2>{T(HOME["feat_title"], L)}</h2></div></div><div class="prods">{"".join(prod_card(p, L, path) for p in PRODUCTS)}</div></div></section>'
    body += cta(L, path)
    item_list = {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": tr(c["name"], L), "url": url(H("products/" + c["slug"] + ".html"))} for i, c in enumerate(CATEGORIES)]}
    write(path, document(L, path, tr(title, L), tr(desc, L), body, [org, crumbs_ld(crumbs), item_list], "products"), "0.9")

    # ---- category pages ----
    for c in CATEGORIES:
        path = H("products/" + c["slug"] + ".html")
        crumbs = [home_c, (tr(UI["products"], L), H("products/index.html")), (tr(c["name"], L), path)]
        items = [p for p in PRODUCTS if p["cat"] == c["slug"]]
        body = page_hero(L, path, crumbs, tr(c["name"], L), tr(c["short"], L), "Products")
        subs = "".join(f"<li>{T(s, L)}</li>" for s in c["subs"])
        grid = f'<div class="prods three">{"".join(prod_card(p, L, path) for p in items)}</div>' if items else f'<p>{T(UI["no_product"], L)}</p><p><a href="{rel(path, H("contact.html"))}">{T(UI["quote"], L)} →</a></p>'
        body += (f'<section class="band"><div class="container"><div class="prose"><div class="answer">{T(c["answer"], L)}</div>'
                 f'<h2>{T(("產品類型", "Product Types"), L)}</h2><ul>{subs}</ul></div>'
                 f'<h2 style="font-size:24px;margin:40px 0 20px">{T(UI["in_category"], L)}</h2>{grid}{updated(L)}</div></section>')
        body += cta(L, path)
        ld = [org, crumbs_ld(crumbs), {"@type": "CollectionPage", "name": tr(c["name"], L), "description": tr(c["answer"], L), "url": url(path), "inLanguage": LANGS[L]["html"]}]
        if items:
            ld.append({"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": url(H("products/" + p["slug"] + ".html")), "name": p["model"]} for i, p in enumerate(items)]})
        t = f'{tr(c["name"], L)}｜{tr(c["short"], L).rstrip("。.")}'
        write(path, document(L, path, t, tr(c["answer"], L)[:150], body, ld, "products"), "0.8")

    # ---- product pages ----
    for p in PRODUCTS:
        path = H("products/" + p["slug"] + ".html")
        c = CAT[p["cat"]]
        crumbs = [home_c, (tr(UI["products"], L), H("products/index.html")), (tr(c["name"], L), H("products/" + c["slug"] + ".html")), (p["model"], path)]
        items = "".join(f'<li>{T(k, L)}</li>' for k in p["key"])
        rows = "".join(f'<tr><th scope="row">{T(k, L)}</th><td>{T(v, L)}</td></tr>' for k, v in p["specs"])
        apps = "".join(f'<li>{T(a, L)}</li>' for a in p["apps"])
        sols = [s for s in SOLUTIONS if p["slug"] in s["products"]]
        sol_links = "".join(f'<li><a class="inline" href="{rel(path, H("solutions/" + s["slug"] + ".html"))}">{T(s["name"], L)}</a></li>' for s in sols)
        related = [x for x in PRODUCTS if x["slug"] != p["slug"]][:3]
        body = page_hero(L, path, crumbs, f'{p["model"]} {tr(p["kind"], L)}', tr(p["summary"], L), tr(c["name"], L))
        body += f"""<section class="band"><div class="container"><div class="pd">
<div class="ph">{prod_visual(p, path, eager=True)}</div>
<div><h2 style="font-size:22px;margin-bottom:12px">{T(("產品特色", "Key Features"), L)}</h2><ul class="key">{items}</ul>
<div class="actions"><a class="btn primary" href="{rel(path, H("contact.html"))}">{T(UI["quote"], L)}</a><a class="btn outline" href="{rel(path, H("contact.html"))}">{T(UI["download_ds"], L)}</a></div></div></div>
<div class="prose" style="max-width:none;margin-top:56px"><h2 id="specs">{T(UI["specs"], L)}</h2><div class="tbl"><table><caption class="skip">{E(p["model"])} {T(UI["specs"], L)}</caption><tbody>{rows}</tbody></table></div>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:32px;margin-top:40px"><div><h2>{T(UI["applications"], L)}</h2><ul>{apps}</ul></div>{f'<div><h2>{T(UI["solutions"], L)}</h2><ul>{sol_links}</ul></div>' if sol_links else ''}</div>
<div style="max-width:760px">{faq_html(p["faq"], L)}</div>{updated(L)}</div></div></section>
<section class="band tint"><div class="container"><div class="sec-head"><div><h2>{T(UI["related"], L)}</h2></div></div><div class="prods three">{"".join(prod_card(x, L, path) for x in related)}</div></div></section>
{cta(L, path)}"""
        product = {"@type": "Product", "name": p["model"], "model": p["model"], "sku": p["model"], "category": tr(c["name"], L),
                   "description": tr(p["summary"], L), "image": SITE_URL + ((p.get("image") or "").strip() or "/assets/og-image.jpg"), "url": url(path),
                   "brand": {"@type": "Brand", "name": "TOPWAY"}, "manufacturer": {"@id": SITE_URL + "/#organization"},
                   "additionalProperty": [{"@type": "PropertyValue", "name": tr(k, L), "value": tr(v, L)} for k, v in p["specs"]]}
        t = f'{p["model"]} {tr(p["kind"], L)}｜{tr(p["key"][0], L) if p["key"] else tr(c["name"], L)}'
        write(path, document(L, path, t, tr(p["summary"], L), body, [org, crumbs_ld(crumbs), product] + ([faq_ld(p["faq"], L)] if p["faq"] else []), "products", "product"), "0.8")

    # ---- solutions index ----
    path = H("solutions/index.html")
    crumbs = [home_c, (tr(UI["solutions"], L), path)]
    title = ("產業解決方案｜智慧製造、零售、交通、醫療", "Industry Solutions | Manufacturing, Retail, Transportation, Medical")
    body = page_hero(L, path, crumbs, tr(HOME["sol_title"], L), tr(HOME["sol_desc"], L), "Solutions")
    body += f'<section class="band"><div class="container"><div class="sols">{"".join(sol_card(s, L, path, "h2") for s in SOLUTIONS)}</div></div></section>' + cta(L, path)
    write(path, document(L, path, tr(title, L), tr(HOME["sol_desc"], L), body, [org, crumbs_ld(crumbs)], "solutions"), "0.8")

    for s in SOLUTIONS:
        path = H("solutions/" + s["slug"] + ".html")
        crumbs = [home_c, (tr(UI["solutions"], L), H("solutions/index.html")), (tr(s["name"], L), path)]
        pts = "".join(f"<li>{T(x, L)}</li>" for x in s["points"])
        prods = [PROD[x] for x in s["products"]]
        body = page_hero(L, path, crumbs, tr(s["h1"], L), tr(s["answer"], L), "Solutions")
        body += f"""<section class="band"><div class="container"><div class="prose"><div class="answer">{T(s["answer"], L)}</div>
<h2>{T(("產業挑戰", "The Challenge"), L)}</h2><p>{T(s["challenge"], L)}</p>
<h2>{T(("方案內容", "What We Provide"), L)}</h2><ul>{pts}</ul></div>
<h2 style="font-size:24px;margin:40px 0 20px">{T(UI["recommended"], L)}</h2><div class="prods three">{"".join(prod_card(p, L, path) for p in prods)}</div>{updated(L)}</div></section>{cta(L, path)}"""
        write(path, document(L, path, tr(s["h1"], L), tr(s["answer"], L), body, [org, crumbs_ld(crumbs)], "solutions", "article"), "0.7")

    # ---- about ----
    path = H("about.html")
    crumbs = [home_c, (tr(UI["about"], L), path)]
    c = COMPANY
    facts = [(UI["tel"], c["tel"]), (UI["fax"], c["fax"]), (UI["addr"], tr(c["full_addr"], L)), (UI["taxid"], c["tax_id"]),
             (("關係企業", "Affiliate"), tr(c["affiliate"], L))]
    if c["email"]:
        facts.insert(2, (UI["email"], c["email"]))
    rows = "".join(f'<tr><th scope="row">{T(k, L)}</th><td>{E(v)}</td></tr>' for k, v in [(("公司名稱", "Company"), tr(c["name"], L))] + facts)
    why = "".join(f'<h3>{T(a, L)}</h3><p>{T(b, L)}</p>' for a, b in WHY)
    body = page_hero(L, path, crumbs, tr(ABOUT["h1"], L), tr(HOME["lede"], L), "About")
    body += f"""<section class="band"><div class="container"><div class="prose"><div class="answer">{T(ABOUT["answer"], L)}</div>
<h2>{T(ABOUT["mission_h"], L)}</h2><p>{T(ABOUT["mission"], L)}</p>{why}
<h2>{T(ABOUT["facts_h"], L)}</h2><div class="tbl"><table><tbody>{rows}</tbody></table></div>{updated(L)}</div></div></section>{cta(L, path)}"""
    about_ld = {"@type": "AboutPage", "url": url(path), "name": tr(ABOUT["h1"], L), "about": {"@id": SITE_URL + "/#organization"}}
    write(path, document(L, path, tr(ABOUT["title"], L), tr(ABOUT["desc"], L), body, [org, crumbs_ld(crumbs), about_ld], "about"), "0.7")

    # ---- support ----
    path = H("support.html")
    crumbs = [home_c, (tr(UI["support"], L), path)]
    steps = "".join(f"<li>{T(x, L)}</li>" for x in SUPPORT["rma"])
    body = page_hero(L, path, crumbs, tr(SUPPORT["h1"], L), tr(SUPPORT["answer"], L), "Support")
    body += f"""<section class="band"><div class="container"><div class="prose"><div class="answer">{T(SUPPORT["answer"], L)}</div>
<h2 id="rma">{T(SUPPORT["rma_h"], L)}</h2><ol>{steps}</ol>
{faq_html(SUPPORT["faq"], L)}<p style="margin-top:24px"><a href="{rel(path, H("contact.html"))}">{T(UI["contact"], L)} →</a></p>{updated(L)}</div></div></section>"""
    write(path, document(L, path, tr(SUPPORT["title"], L), tr(SUPPORT["desc"], L), body, [org, crumbs_ld(crumbs), faq_ld(SUPPORT["faq"], L)], "support"), "0.6")

    # ---- news ----
    path = H("news.html")
    crumbs = [home_c, (tr(UI["news"], L), path)]
    t = ("新聞與活動", "News & Events")
    d = ("佳緯電子最新消息：新產品發表、展覽與研討會活動。", "TOPWAY news: product launches, trade shows and webinars.")
    body = page_hero(L, path, crumbs, tr(t, L), tr(d, L), "News") + f'<section class="band"><div class="container">{news_list(NEWS, L, full=True)}</div></section>'
    arts = [{"@type": "NewsArticle", "headline": tr(n["title"], L), "datePublished": n["date"], "description": tr(n["body"], L),
             "publisher": {"@id": SITE_URL + "/#organization"}, "url": url(path) + "#n" + n["date"]} for n in NEWS]
    write(path, document(L, path, tr(t, L), tr(d, L), body, [org, crumbs_ld(crumbs)] + arts, "about"), "0.6")

    # ---- contact ----
    path = H("contact.html")
    crumbs = [home_c, (tr(UI["contact"], L), path)]
    C = CONTACT
    opts = "".join(f"<option>{T(o, L)}</option>" for o in C["topics"])
    email_row = f'<div><span class="k">{T(UI["email"], L)}</span><span>{E(c["email"])}</span></div>' if c["email"] else ""
    body = page_hero(L, path, crumbs, tr(C["h1"], L), tr(C["answer"], L), "Contact")
    body += f"""<section class="band"><div class="container"><div class="contact-grid">
<div><h2 style="font-size:22px;margin-bottom:16px">{T(c["name"], L)}</h2><address class="nap">
<div><span class="k">{T(UI["tel"], L)}</span><span>{c["tel"]}</span></div><div><span class="k">{T(UI["fax"], L)}</span><span>{c["fax"]}</span></div>{email_row}
<div><span class="k">{T(UI["addr"], L)}</span><span>{T(c["full_addr"], L)}</span></div><div><span class="k">{T(UI["taxid"], L)}</span><span>{c["tax_id"]}</span></div></address>
<p style="margin-top:20px"><a href="https://www.google.com/maps/search/?api=1&amp;query={E(c['full_addr'][0])}" target="_blank" rel="noopener">{T(("在 Google 地圖開啟", "Open in Google Maps"), L)} ↗</a></p></div>
<div><h2 style="font-size:22px;margin-bottom:16px">{T(C["form_h"], L)}</h2>
<form class="inq" id="inq" name="inquiry" method="POST" action="/{H("thanks.html")}" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="inquiry"><input type="hidden" name="lang" value="{L}"><p class="skip"><label>Leave empty<input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<label>{T(C["f_name"], L)}<input id="f-name" name="name" autocomplete="name" required></label>
<label>{T(C["f_company"], L)}<input id="f-company" name="company" autocomplete="organization"></label>
<label>{T(C["f_email"], L)}<input id="f-email" name="email" type="email" autocomplete="email" required></label>
<label>{T(C["f_phone"], L)}<input id="f-phone" name="phone" type="tel" autocomplete="tel"></label>
<label class="full">{T(C["f_topic"], L)}<select id="f-topic" name="topic">{opts}</select></label>
<label class="full">{T(C["f_msg"], L)}<textarea id="f-msg" name="message" required></textarea></label>
<div class="full"><button class="btn primary" type="submit">{T(C["f_send"], L)}</button></div>
</form></div></div></div></section>"""
    contact_ld = {"@type": "ContactPage", "url": url(path), "name": tr(C["h1"], L), "about": {"@id": SITE_URL + "/#organization"}}
    write(path, document(L, path, tr(C["title"], L), tr(C["desc"], L), body, [org, crumbs_ld(crumbs), contact_ld], "contact"), "0.7")

    # ---- thank-you page after the inquiry form (not indexed, not in sitemap) ----
    tpath = H("thanks.html")
    tbody = page_hero(L, tpath, [home_c, (tr(C["h1"], L), path)], tr(C["f_ok"], L), tr(C["thanks_msg"], L), "Contact")
    tbody += f'<section class="band"><div class="container"><p><a class="btn primary" href="{rel(tpath, H("index.html"))}">{T(UI["home"], L)}</a></p></div></section>'
    tdoc = document(L, tpath, tr(C["f_ok"], L), tr(C["desc"], L), tbody, [org], "contact")
    tdoc = tdoc.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
    write(tpath, tdoc, sitemap=False)

    # ---- privacy ----
    path = H("privacy.html")
    crumbs = [home_c, (tr(UI["privacy"], L), path)]
    body = page_hero(L, path, crumbs, tr(PRIVACY["h1"], L), tr(PRIVACY["body"][0], L)[:60] + "…")
    body += '<section class="band"><div class="container"><div class="prose">' + "".join(f"<p>{T(x, L)}</p>" for x in PRIVACY["body"]) + updated(L) + '</div></div></section>'
    write(path, document(L, path, tr(PRIVACY["title"], L), tr(PRIVACY["body"][0], L)[:150], body, [org, crumbs_ld(crumbs)], ""), "0.2")


def sol_card(s, L, path, tag="h3"):
    return (f'<a class="sol-card" href="{rel(path, P(L, "solutions/" + s["slug"] + ".html"))}"><div class="art"><svg style="position:absolute;inset:0;width:100%;height:100%;opacity:.35" viewBox="0 0 300 200" preserveAspectRatio="xMaxYMid slice" aria-hidden="true"><use href="#circ"/></svg>'
            f'<svg class="p" viewBox="0 0 120 90" aria-hidden="true"><use href="#{s["art"]}"/></svg></div><div class="body"><div class="eyebrow">{E(s["name"][1])}</div>'
            f'<{tag}>{T(s["name"], L)}</{tag}><p>{T(s["answer"], L)}</p><span class="more">{T(UI["learn"], L)}</span></div></a>')


def news_list(items, L, full=False):
    out = []
    for n in items:
        cls = "ev" if n["type"] == "ev" else ""
        out.append(f'<article id="n{n["date"]}"><time class="date" datetime="{n["date"]}">{n["date"]}</time><div><span class="tag {cls}">{T(n["tag"], L)}</span>'
                   f'<h3>{T(n["title"], L)}</h3><p>{T(n["body"], L)}</p></div></article>')
    return f'<div class="news-list">{"".join(out)}</div>'


# ---------------- root files ----------------
def build_root():
    # language chooser / x-default
    zh = "zh-tw/index.html"; en = "en/index.html"
    write("index.html", f"""<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>佳緯電子 TOPWAY Electronics</title>
<meta name="description" content="{E(tr(HOME["desc"], "zh"))}">
<link rel="canonical" href="{SITE_URL}/">
<link rel="alternate" hreflang="zh-Hant-TW" href="{url(zh)}">
<link rel="alternate" hreflang="en" href="{url(en)}">
<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#0B1A33">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#0B1A33;color:#E8EEF7;font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif;text-align:center;padding:24px}}a{{display:inline-block;margin:8px;padding:12px 28px;border-radius:4px;background:#2F8CFF;color:#fff;text-decoration:none;font-weight:500}}a.en{{background:transparent;border:1px solid #9DAEC6}}svg{{width:90px}}p{{color:#9DAEC6}}</style>
<script>
(function(){{try{{var s=localStorage.getItem("topway-lang");var l=s||((navigator.language||"").toLowerCase().indexOf("zh")===0?"zh":"en");location.replace(l==="en"?"{en}":"{zh}");}}catch(e){{}}}})();
</script>
</head>
<body>
<div><svg viewBox="0 0 120 108" aria-hidden="true"><g fill="none" stroke-width="8"><circle cx="60" cy="30" r="22" stroke="#2F8CFF"/><circle cx="33" cy="76" r="22" stroke="#FF3B4E"/><circle cx="87" cy="76" r="22" stroke="#4ED36A"/></g></svg>
<h1>佳緯電子科技股份有限公司<br><small>TOPWAY Electronics Technology Co., Ltd.</small></h1>
<p>{E(tr(HOME["lede"], "zh"))}</p>
<p><a href="{zh}" hreflang="zh-Hant-TW">進入繁體中文網站</a><a class="en" href="{en}" hreflang="en">English Website</a></p></div>
</body>
</html>
""")

    write("404.html", f"""<!doctype html>
<html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>404｜TOPWAY</title><meta name="robots" content="noindex">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#0B1A33;color:#E8EEF7;font-family:"Noto Sans TC",system-ui,sans-serif;text-align:center;padding:24px}}a{{color:#2F8CFF}}</style></head>
<body><div><h1>404</h1><p>找不到這個頁面 · Page not found</p><p><a href="/zh-tw/index.html">繁體中文首頁</a> · <a href="/en/index.html">English home</a></p></div></body></html>
""")

    # sitemap with hreflang alternates
    urls = []
    for path, pri in PAGES:
        if not path.startswith("zh-tw/"):
            continue
        sub = path.split("/", 1)[1]
        for L in LANGS:
            p = P(L, sub)
            alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{LANGS[x]["hreflang"]}" href="{url(P(x, sub))}"/>' for x in LANGS)
            alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{url(P("zh", sub))}"/>'
            urls.append(f'  <url>\n    <loc>{url(p)}</loc>\n    <lastmod>{UPDATED}</lastmod>\n    <priority>{pri}</priority>{alts}\n  </url>')
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")

    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"""# 允許所有搜尋引擎與 AI 爬蟲讀取網站內容
User-agent: *
Allow: /
Disallow: /admin/

# AI search & assistants (GEO)
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
""")

    # llms.txt — concise map of the site for AI assistants
    c = COMPANY
    lines = [f"# {c['name'][1]} ({c['name'][0]})", "",
             f"> {tr(ABOUT['answer'], 'en')}", "",
             f"- Phone: {c['tel']}", f"- Fax: {c['fax']}", f"- Address: {c['full_addr'][1]}", f"- Taiwan tax ID: {c['tax_id']}"]
    if c["email"]:
        lines.append(f"- Email: {c['email']}")
    lines += ["", "## Product categories"]
    lines += [f"- [{x['name'][1]}]({url(P('en', 'products/' + x['slug'] + '.html'))}): {x['answer'][1]}" for x in CATEGORIES]
    lines += ["", "## Products"]
    lines += [f"- [{p['model']} {p['kind'][1]}]({url(P('en', 'products/' + p['slug'] + '.html'))}): {p['summary'][1]}" for p in PRODUCTS]
    lines += ["", "## Solutions"]
    lines += [f"- [{s['name'][1]}]({url(P('en', 'solutions/' + s['slug'] + '.html'))}): {s['answer'][1]}" for s in SOLUTIONS]
    lines += ["", "## Company",
              f"- [About]({url(P('en', 'about.html'))})", f"- [Support, warranty and RMA]({url(P('en', 'support.html'))})",
              f"- [Contact]({url(P('en', 'contact.html'))})", f"- [News]({url(P('en', 'news.html'))})",
              "", "## 繁體中文", f"- [繁體中文網站首頁]({url(P('zh', 'index.html'))})",
              f"- [產品中心]({url(P('zh', 'products/index.html'))})", f"- [聯絡我們]({url(P('zh', 'contact.html'))})", ""]
    with open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(HERE, "assets"), os.path.join(OUT, "assets"))
    shutil.copytree(os.path.join(HERE, "admin"), os.path.join(OUT, "admin"))  # 網站後台
    for L in LANGS:
        build_lang(L)
    build_root()
    print(f"OK: {len(PAGES)} pages → {os.path.abspath(OUT)}")


if __name__ == "__main__":
    main()
