# -*- coding: utf-8 -*-
"""Static site generator for Southern Sod Group.
Run: python3 _build/build.py
Edit the CONFIG block, then rebuild. GitHub Pages sets BASE_PATH=/southern-sod-website.
"""
import hashlib, json, os, html, datetime, re
from content import SERVICES, GRASSES, CITIES, KEPT_CITIES, FAQS, AREA_SERVED

# ===================== CONFIG: REPLACE PLACEHOLDERS =====================
# Preview origin, including the GitHub Pages path. At launch, set this to the
# real origin with no path, for example https://southernsodgroup.com
SITE = "https://cameronturley3.github.io/southern-sod-website"
PHONE = "(404) 555-XXXX"          # PLACEHOLDER
PHONE_TEL = "+1404555XXXX"        # PLACEHOLDER
EMAIL = "[EMAIL PLACEHOLDER]"     # PLACEHOLDER
HOURS = "[HOURS PLACEHOLDER]"     # PLACEHOLDER — omitted from schema until confirmed
# ========================================================================

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = datetime.date.today().isoformat()
e = html.escape
PAGES = []
_ASSET_HASHES = {}

IMAGES = {
    "hero-home": (960, 719, (640, 960, 1400)),
    "home-brick": (960, 640, (640, 960, 1400)),
    "patio-pavers": (960, 640, (640, 960, 1400)),
    "patio-yard": (960, 1280, (640, 960, 1400)),
    "patio-aerial": (960, 720, (640, 960, 1400)),
    "wall-block": (960, 1440, (640, 960, 1400)),
    "wall-stone": (960, 640, (640, 960, 1400)),
    "mulch-bed": (960, 1440, (640, 960, 1400)),
    "mulch-texture": (960, 640, (640, 960, 1400)),
    "sod-install": (960, 640, (640, 960, 1400)),
    "soil-prep": (640, 537, (640,)),
    "sod-texture": (640, 480, (640,)),
    "lawn-house": (960, 640, (640, 960, 1400)),
    "suburb-home": (960, 639, (640, 960, 1400)),
    "lawn-wide": (960, 638, (640, 960, 1400)),
}

def _base_path():
    raw = os.environ.get("BASE_PATH", "").strip()
    if raw in ("", "/"):
        return ""
    if not raw.startswith("/"):
        raw = "/" + raw
    return raw.rstrip("/")

BASE = _base_path()
# GitHub Pages sets BASE_PATH. SITE is still the preview origin until launch.
# Either condition means this is the preview build: noindex every page, and do
# not Disallow paths in robots.txt so crawlers can read the noindex tag.
PREVIEW = bool(BASE) or "github.io" in SITE

def asset(path):
    if path not in _ASSET_HASHES:
        full = os.path.join(ROOT, path.lstrip("/"))
        with open(full, "rb") as fh:
            _ASSET_HASHES[path] = hashlib.sha256(fh.read()).hexdigest()[:8]
    return f"{path}?v={_ASSET_HASHES[path]}"

def prefix_html(doc):
    if not BASE:
        return doc
    def repl(m):
        attr, quote, val = m.group(1), m.group(2), m.group(3)
        if attr in ("srcset", "imagesrcset"):
            bits = []
            for piece in val.split(","):
                piece = piece.strip()
                if piece.startswith("/") and not piece.startswith("//"):
                    bits.append(BASE + piece)
                else:
                    bits.append(piece)
            return f"{attr}={quote}{', '.join(bits)}{quote}"
        if val.startswith("/") and not val.startswith("//"):
            return f"{attr}={quote}{BASE}{val}{quote}"
        return m.group(0)
    return re.sub(r"\b(href|src|action|poster|data-src|imagesrcset|srcset)=([\"'])([^\"']*)\2", repl, doc)

def url(path):
    return SITE + path

def picture(name, alt, eager=False, sizes="(max-width: 900px) 100vw, 50vw", cls=""):
    w, h, widths = IMAGES[name]
    fallback = widths[-1] if widths[-1] <= 960 else 960
    if fallback not in widths:
        fallback = widths[0]
    avif = ", ".join(f"/assets/img/{name}-{n}.avif {n}w" for n in widths)
    webp = ", ".join(f"/assets/img/{name}-{n}.webp {n}w" for n in widths)
    loading = ' fetchpriority="high" decoding="async"' if eager else ' loading="lazy" decoding="async"'
    klass = f' class="{cls}"' if cls else ""
    return (
        f'<picture><source type="image/avif" srcset="{avif}" sizes="{sizes}">'
        f'<source type="image/webp" srcset="{webp}" sizes="{sizes}">'
        f'<img src="/assets/img/{name}-{fallback}.webp" width="{w}" height="{h}" alt="{e(alt)}"{klass}{loading}></picture>'
    )

def area_schema():
    out = []
    for name, kind, wiki, qid in AREA_SERVED:
        out.append({
            "@type": kind,
            "name": name if "County" in name or name == "East Cobb" else name + ", GA",
            "sameAs": wiki,
            "identifier": "https://www.wikidata.org/wiki/" + qid,
        })
    return out

def business_schema():
    return {
        "@context": "https://schema.org",
        "@type": ["HomeAndConstructionBusiness", "LandscapingBusiness"],
        "@id": url("/#business"),
        "name": "Southern Sod Group",
        "alternateName": "Southern Sod Group — Sod, Pavers & Hardscapes",
        "url": url("/"),
        "logo": url("/assets/img/mark.svg"),
        "image": url("/assets/img/og-southern-sod-group.jpg"),
        "description": "Residential sod installation, paver patios, paver walkways, retaining walls, landscape grading, and landscape renovation in North Atlanta.",
        "telephone": PHONE_TEL,
        **({"email": EMAIL} if EMAIL and not EMAIL.startswith("[") else {}),
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "North Atlanta",
            "addressRegion": "GA",
            "addressCountry": "US",
        },
        "areaServed": area_schema(),
    }

def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs
    ]}

def crumb_schema(crumbs):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": url(p)} for i, (n, p) in enumerate(crumbs)
    ]}

def service_schema(name, desc, path):
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": name,
        "serviceType": name,
        "description": desc,
        "url": url(path),
        "provider": {"@id": url("/#business")},
        "areaServed": area_schema(),
    }

def head(title, desc, path, schemas, noindex=False, preload=None):
    if PREVIEW:
        robots = '<meta name="robots" content="noindex">'
    elif noindex:
        robots = '<meta name="robots" content="noindex,follow">'
    else:
        robots = '<meta name="robots" content="index,follow">'
    canon = url(path if path != "/404.html" else "/")
    blocks = "\n".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    pre = ""
    if preload:
        pre = f'<link rel="preload" as="image" type="image/avif" href="/assets/img/{preload}-640.avif" fetchpriority="high">'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{e(canon)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:type" content="website">
<meta property="og:image" content="{e(url("/assets/img/og-southern-sod-group.jpg"))}">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/source-serif-4-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/source-sans-3-400.woff2" as="font" type="font/woff2" crossorigin>
{pre}
<link rel="stylesheet" href="{asset("/assets/css/styles.css")}">
{blocks}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''

def header(current):
    def cur(path):
        return ' aria-current="page"' if current == path else ""
    # Mulch and pine straw stay on their pages and elsewhere on the site.
    # They are left out of the top banner Services menu.
    service_links = "".join(
        f'<a href="{s["path"]}">{e(s["nav"])}</a>'
        for s in SERVICES
        if s["slug"] not in ("mulch-installation", "pine-straw-installation")
    )
    city_links = "".join(f'<a href="/service-areas/{c["slug"]}/">{e(c["name"])}</a>' for c in CITIES)
    return f'''<header class="site-header"><div class="wrap header-row">
<a class="brand" href="/"><img src="/assets/img/mark.svg" width="42" height="42" alt=""><span><strong>Southern Sod Group</strong><span>Sod, Pavers &amp; Hardscapes</span></span></a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="main-nav">Menu</button>
<nav class="nav" id="main-nav" aria-label="Primary">
<a href="/"{cur("/")}>Home</a>
<div class="has-sub"><button type="button" aria-expanded="false">Services</button><div class="sub"><a href="/services/">All services</a>{service_links}</div></div>
<div class="has-sub"><button type="button" aria-expanded="false">Service areas</button><div class="sub"><a href="/service-areas/">All areas</a>{city_links}</div></div>
<a href="/projects/"{cur("/projects/")}>Projects</a>
<a href="/reviews/"{cur("/reviews/")}>Reviews</a>
<a href="/about/"{cur("/about/")}>About</a>
<a href="/faq/"{cur("/faq/")}>FAQ</a>
<a href="/contact/"{cur("/contact/")}>Contact</a>
</nav>
<div class="header-cta"><a class="btn btn-ghost" href="tel:{PHONE_TEL}">{e(PHONE)}</a><a class="btn" href="/contact/">Free quote</a></div>
</div></header>
'''

def footer():
    cities = "".join(f'<li><a href="/service-areas/{c["slug"]}/">Hardscaping in {e(c["name"])}, GA</a></li>' for c in CITIES)
    services = "".join(f'<li><a href="{s["path"]}">{e(s["nav"])}</a></li>' for s in SERVICES[:6])
    return f'''<footer class="site-footer"><div class="wrap foot-grid">
<div><h2>Southern Sod Group</h2><p>Sod, Pavers &amp; Hardscapes</p><p>North Atlanta / Sandy Springs–Dunwoody</p><p><a href="tel:{PHONE_TEL}">{e(PHONE)}</a></p><p>{e(EMAIL)}</p><p>{e(HOURS)}</p><p>[LINKS PLACEHOLDER]</p></div>
<div><h2>Services</h2><ul>{services}<li><a href="/services/">All services</a></li></ul></div>
<div><h2>Service areas</h2><ul>{cities}<li><a href="/service-areas/">All service areas</a></li><li><a href="/privacy/">Privacy</a></li><li><a href="/terms/">Terms</a></li></ul></div>
</div></footer>
<div class="mobile-bar"><a class="btn btn-ghost" href="tel:{PHONE_TEL}">Call</a><a class="btn" href="/contact/">Free quote</a></div>
<script src="{asset("/assets/js/main.js")}" defer></script>
</body></html>
'''

def crumbs_html(crumbs):
    items = []
    for i, (name, path) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            items.append(f"<li>{e(name)}</li>")
        else:
            items.append(f'<li><a href="{path}">{e(name)}</a></li>')
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(items) + "</ol></nav>"

def faq_block(faqs, heading="Questions"):
    bits = [f'<div class="faq"><h2>{e(heading)}</h2>']
    for q, a in faqs:
        bits.append(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>")
    bits.append("</div>")
    return "".join(bits)

def quote_form(short=False):
    checks = "".join(
        f'<label><input type="checkbox" name="service" value="{e(label)}"> {e(label)}</label>'
        for label in ["Sod installation", "Paver patio", "Paver walkway", "Retaining wall", "Grading / drainage", "Landscape renovation", "Mulch / pine straw", "Not sure"]
    )
    extra = ""
    if not short:
        extra = f'''
<label class="full">Email<input type="email" name="email" autocomplete="email"></label>
<label>Approximate area<input name="area" autocomplete="off"></label>
<label>Timeline<select name="timeline"><option value="">Select</option><option>As soon as practical</option><option>In the next few months</option><option>Planning ahead</option></select></label>
<label class="full">How did you hear about us?<select name="heard"><option value="">Select</option><option>Google search</option><option>Google Maps</option><option>AI assistant</option><option>Referral</option><option>Nextdoor</option><option>Other</option></select></label>
'''
    return f'''<form class="form" name="quote" method="POST" action="/thank-you/" enctype="multipart/form-data" data-netlify="true" netlify-honeypot="bot-field" data-quote data-phone="{e(PHONE)}">
<input type="hidden" name="form-name" value="quote">
<p class="hp"><label>Leave blank<input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<div class="form-grid">
<label>Name<input name="name" required autocomplete="name"></label>
<label>Phone<input name="phone" type="tel" required autocomplete="tel"></label>
<label class="full">City or ZIP<input name="city" required autocomplete="postal-code"></label>
<fieldset class="full" style="border:0;padding:0;margin:0"><legend>Service needed</legend><div class="checks">{checks}</div></fieldset>
{extra}
<label class="full">Message<textarea name="message"></textarea></label>
<label class="full">Photos of the yard<input type="file" name="photo" accept="image/*"></label>
<div class="full"><button class="btn" type="submit">Request a free quote</button>
<p class="form-note" data-form-note hidden>This GitHub Pages preview cannot store quote requests. Call {e(PHONE)}. The production site uses Netlify Forms.</p>
<p class="form-note">Photos help, and they are optional. Do not send a street address for Southern Sod Group. We are a service-area business.</p>
<noscript><p class="form-note">If this form does not submit, call {e(PHONE)}. The GitHub Pages preview cannot store quote requests.</p></noscript></div>
</div></form>'''

def write(path, doc, priority="0.7", indexable=True):
    rel = path.lstrip("/")
    if path.endswith("/"):
        rel = rel + "index.html"
    elif path == "/":
        rel = "index.html"
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(prefix_html(doc))
    if indexable:
        PAGES.append((path, priority))

def page(title, desc, path, h1, lead, body, crumbs, schemas, img=None, alt="", noindex=False, priority="0.7"):
    schemas = list(schemas)
    if crumbs:
        schemas.append(crumb_schema(crumbs))
    hero_img = ""
    if img:
        hero_img = f'<div class="hero-photo">{picture(img, alt, eager=True, sizes="(max-width: 900px) 100vw, 46vw")}</div>'
        layout_open = '<section class="wrap hero">'
        layout_close = "</section>"
        inner = f'<div>{crumbs_html(crumbs) if crumbs else ""}<p class="kicker">Southern Sod Group</p><h1>{e(h1)}</h1><p class="lead">{e(lead)}</p><div class="actions"><a class="btn" href="/contact/">Get a free quote</a><a class="btn btn-line" href="tel:{PHONE_TEL}">Call {e(PHONE)}</a></div></div>{hero_img}'
    else:
        layout_open = '<section class="wrap page-hero">'
        layout_close = "</section>"
        inner = f'{crumbs_html(crumbs) if crumbs else ""}<h1>{e(h1)}</h1><p class="lead">{e(lead)}</p>'
    doc = head(title, desc, path, schemas, noindex=noindex, preload=img) + header(path) + f'<main id="main">{layout_open}{inner}{layout_close}{body}</main>' + footer()
    write(path, doc, priority, indexable=not noindex)

def service_cards():
    bits = []
    for s in SERVICES[:6]:
        bits.append(f'<article class="card">{picture(s["img"], s["alt"], sizes="(max-width: 900px) 100vw, 33vw")}<div><h3><a href="{s["path"]}">{e(s["nav"])}</a></h3><p>{e(s["lead"])}</p></div></article>')
    return '<div class="cards">' + "".join(bits) + "</div>"

def city_links():
    return "<ul class=\"chips\">" + "".join(
        f'<li><a href="/service-areas/{c["slug"]}/">Hardscaping in {e(c["name"])}, GA</a></li>' for c in CITIES
    ) + "</ul>"

def build_home():
    body = f'''
<section class="band band-paper"><div class="wrap"><h2>Sod, hardscape, and grading</h2><p>Each service has its own page. The work often overlaps: a patio needs a grade, and a new lawn needs the water to leave the house.</p>{service_cards()}<p style="margin-top:1rem"><a href="/mulch-installation/">Mulch</a> and <a href="/pine-straw-installation/">pine straw</a> are also available, usually with a lawn or bed edge.</p></div></section>
<section class="band"><div class="wrap split"><div><h2>Why one crew</h2><p>Grading and drainage come before sod or pavers. If the yard is planned in pieces, the new lawn gets torn up for the patio, or the patio sits on a grade that still sends water at the house.</p><p>Southern Sod Group quotes the yard as one plan: fix the grade, set walls and pavers, then lay sod and finish the beds.</p></div><div>{picture("soil-prep", "Soil prepared and graded before installation", sizes="(max-width: 900px) 100vw, 46vw")}</div></div></section>
<section class="band band-paper"><div class="wrap"><h2>How a project runs</h2><div class="steps"><div class="step"><strong>1. Quote request</strong>Send the city or ZIP, the work you need, and photos if you have them.</div><div class="step"><strong>2. Site visit</strong>We look at grade, access, sun, and what has to come out.</div><div class="step"><strong>3. Written scope</strong>You get a written scope before work starts. Timing depends on the yard.</div><div class="step"><strong>4. Install and walkthrough</strong>The crew builds the work, then walks it with you.</div></div></div></section>
<section class="band"><div class="wrap"><h2>Projects</h2><p class="placeholder">[PROJECT PLACEHOLDER - real job photo] Before-and-after photos will go here. These cards are not completed jobs.</p><p><a href="/projects/">See the projects page</a></p></div></section>
<section class="band band-paper"><div class="wrap"><h2>Reviews</h2><p class="placeholder">[REAL REVIEWS GO HERE]</p><p><a href="/reviews/">Reviews</a></p></div></section>
<section class="band"><div class="wrap"><h2>North Atlanta service areas</h2>{city_links()}<p>Milton, Brookhaven, Peachtree Corners, and Buckhead are listed on the <a href="/service-areas/">service areas</a> page.</p></div></section>
<section class="band band-paper"><div class="wrap split"><div><h2>Request a free quote</h2><p>Name, phone, and city or ZIP are enough to start. Photos are optional.</p><p><a href="tel:{PHONE_TEL}">{e(PHONE)}</a></p></div><div>{quote_form(short=True)}</div></div></section>
'''
    page(
        "Sod & Hardscaping North Atlanta | Southern Sod Group",
        "Sod installation, paver patios, walkways, retaining walls and yard grading for North Atlanta homeowners. Request a free quote.",
        "/",
        "Sod Installation & Hardscaping in North Atlanta",
        "Sod, paver patios, walkways, retaining walls and grading from one crew.",
        body, [], [business_schema()],
        img="hero-home", alt="Aerial view of a suburban home with a lawn and trees",
        priority="1.0",
    )

def build_services():
    body = f'<section class="band"><div class="wrap">{service_cards()}<p style="margin-top:1.2rem"><a href="/mulch-installation/">Mulch installation</a> · <a href="/pine-straw-installation/">Pine straw installation</a> · <a href="/sod-installation/bermuda-sod/">Grass types</a></p></div></section>'
    page("Our Services | Southern Sod Group",
         "Sod installation, paver patios and walkways, retaining walls, landscape grading, landscape renovation, mulch and pine straw.",
         "/services/", "Sod, Hardscape & Landscape Services",
         "Residential outdoor work for North Atlanta homes, from the grade up.",
         body, [("Home", "/"), ("Services", "/services/")], [business_schema()], priority="0.9")

SERVICE_BODY = {
"/sod-installation/": '''
<h2>What the install includes</h2>
<p>Old turf and weeds come out. The soil is loosened, the grade is checked, and sod is laid tight with staggered seams, then watered in. Grass type is chosen after we see the sun and the use of the yard.</p>
<h2>Who it is for</h2>
<p>Homeowners replacing a thin, weedy, or bare lawn, and yards that were torn up by other work. Sod is a poor spend on soil that was never prepared.</p>
<h2>Grass types</h2>
<p><a href="/sod-installation/bermuda-sod/">Bermuda</a> for full sun. <a href="/sod-installation/zenith-zoysia-sod/">Zenith zoysia</a> and <a href="/sod-installation/zeon-zoysia-sod/">Zeon zoysia</a> where the yard gets sun and some shade. <a href="/sod-installation/centipede-sod/">Centipede</a> for lighter use. <a href="/sod-installation/fescue-sod/">Tall fescue</a> for shade and winter color.</p>
<h2>What affects the quote</h2>
<p>Square footage, grass type, removal, grading, soil, and access. No prices are published. Watering after install is part of whether the lawn takes.</p>
<h2>Related work</h2>
<p>If water stands or the yard falls toward the house, start with <a href="/landscape-grading/">landscape grading</a>. Patios and walks are covered on <a href="/paver-patios/">paver patios</a> and <a href="/paver-walkways/">paver walkways</a>.</p>
''',
"/paver-patios/": '''
<h2>How a paver patio is built</h2>
<p>The area is excavated, the base is compacted, edge restraint holds the field, and the surface is sloped so water moves off the patio and away from the house. Pattern and paver choice come after the base is planned.</p>
<h2>Who it is for</h2>
<p>Homeowners who want a usable outdoor floor for dining or sitting, tied to the lawn and the back door. A patio on soft fill will settle.</p>
<h2>Pavers and stone</h2>
<p>Concrete pavers are the usual build. Natural stone is an option when the look calls for it. We talk through both on site. This page does not publish a price for either.</p>
<h2>What affects the quote</h2>
<p>Size, access, demolition of an old slab, base depth, drainage, and the material. Timing depends on size and access.</p>
<h2>Related work</h2>
<p>A patio often meets a <a href="/paver-walkways/">walkway</a> or a <a href="/retaining-walls/">retaining wall</a>. The surrounding lawn is finished with <a href="/sod-installation/">sod</a>.</p>
''',
"/paver-walkways/": '''
<h2>What a walkway covers</h2>
<p>Front paths, side-yard walks, and steps that connect the driveway, the entry, and the patio. The walk is built on a compacted base, not laid on loose soil.</p>
<h2>Who it is for</h2>
<p>Homes where the route from the street or the drive is mud, cracked concrete, or a worn dirt path. Steps are part of the walk when the grade changes.</p>
<h2>How it is built</h2>
<p>Layout, excavation, base, edge restraint, and a slope that sheds water. Width follows how the path is used and what the yard allows.</p>
<h2>What affects the quote</h2>
<p>Length, width, steps, demolition, access, and material. Curves and tight side yards take longer than a straight run.</p>
<h2>Related work</h2>
<p>Walks often continue onto a <a href="/paver-patios/">paver patio</a>. The lawn beside the walk is <a href="/sod-installation/">sod</a>.</p>
''',
"/retaining-walls/": '''
<h2>When a wall is the right fix</h2>
<p>Sloped yards, and walls that are leaning, cracked, or holding water. A wall holds soil so the yard above can be used. It is not a substitute for grading where the slope can be eased.</p>
<h2>Block and stone</h2>
<p>Segmental block and stone are both options. The choice depends on height, the look of the house, and the load. Drainage behind the wall is part of the build.</p>
<h2>Repair or replacement</h2>
<p>A short settled section can sometimes be reset. A wall that is leaning along its length usually needs replacement, with the drainage corrected.</p>
<h2>Permits</h2>
<p>Taller walls may need a permit or engineering. Check local requirements for the property. This page does not state a height rule.</p>
<h2>What affects the quote</h2>
<p>Length, height, access, demolition, drainage, and material. Related work: <a href="/landscape-grading/">grading</a> and <a href="/landscape-renovation/">landscape renovation</a>.</p>
''',
"/landscape-grading/": '''
<h2>What grading fixes</h2>
<p>Standing water, a slope that sends water toward the house, and uneven ground that will not hold a lawn or a patio. The goal is a grade that moves water away from the foundation and leaves a firm surface for the next step.</p>
<h2>Who it is for</h2>
<p>Yards that stay soggy after rain, lawns that wash out, and sites being prepared for sod or pavers.</p>
<h2>Drainage</h2>
<p>Surface grading comes first. This page does not offer French drains. If a yard needs a drain system beyond grading, that is a separate decision after the visit.</p>
<h2>What affects the quote</h2>
<p>How much soil has to move, access for equipment, haul-off, and whether sod or hardscape follows. Related: <a href="/sod-installation/">sod installation</a> and <a href="/retaining-walls/">retaining walls</a>.</p>
''',
"/landscape-renovation/": '''
<h2>One plan for the yard</h2>
<p>A renovation combines the pieces that otherwise get hired separately: <a href="/landscape-grading/">grading</a>, <a href="/retaining-walls/">retaining walls</a>, <a href="/paver-patios/">paver patios</a>, <a href="/paver-walkways/">walkways</a>, and <a href="/sod-installation/">sod</a>.</p>
<h2>Who it is for</h2>
<p>Homeowners whose backyard no longer works: failed lawn, a patio that settled, a slope that cannot be used, or water that sits after rain.</p>
<h2>Order of work</h2>
<p>Demolition and grade first. Walls and hardscape next. Sod and beds last, so the lawn is not the surface everyone walks across during construction.</p>
<h2>What affects the quote</h2>
<p>How many of those pieces the yard needs, access, and demolition. Timing depends on size and access. See <a href="/projects/">projects</a> for placeholders until real jobs are photographed.</p>
''',
"/mulch-installation/": '''
<h2>What mulch installation includes</h2>
<p>Beds are measured, weeds and broken-down mulch come out when a new layer would only hide them, edges are cut, and mulch is spread and kept off trunks, siding, and the foundation.</p>
<h2>Who it is for</h2>
<p>Yards where beds look thin, and lawns or patios that need a clean edge against the planting.</p>
<h2>What affects the quote</h2>
<p>Bed area, depth, cleanup, and access. Mulch is figured by the cubic yard. No price is published. Spring is the usual refresh, and mulch can go in with a sod or patio job.</p>
<h2>Related work</h2>
<p><a href="/pine-straw-installation/">Pine straw</a> is the other bed cover. <a href="/sod-installation/">Sod</a> stops at the bed line.</p>
''',
"/pine-straw-installation/": '''
<h2>What pine straw installation includes</h2>
<p>Beds are measured and bales are counted on site, because bale size varies. Old matted straw comes out when it should, then fresh straw is spread and kept off trunks and the house.</p>
<h2>Who it is for</h2>
<p>Shaded beds and yards under pines, where straw is the usual cover. It is a different material from mulch, not a different crew.</p>
<h2>What affects the quote</h2>
<p>Bed size, thickness, bale count, and cleanup. No price per bale is published. Fall and spring are the usual refresh times.</p>
<h2>Related work</h2>
<p><a href="/mulch-installation/">Mulch</a> is figured by the cubic yard. Either can be added to a <a href="/sod-installation/">sod</a> quote.</p>
''',
}

SERVICE_FAQS = {
"/sod-installation/": [("Do you remove the old lawn?", "Yes. Sod laid over old grass and weeds is a common reason a new lawn fails."),
                       ("Which grass should I choose?", "Sun decides most of it. Bermuda needs full sun. Fescue is the shade grass. Zoysia sits between them.")],
"/paver-patios/": [("How long does a paver patio take?", "It depends on size and access."),
                   ("Do you slope the patio?", "Yes. The surface is set so water moves off the patio and away from the house.")],
"/paver-walkways/": [("Can a walkway include steps?", "Yes. Steps are part of the walk when the grade changes."),
                     ("Do you replace a concrete front walk?", "Yes, when the old walk is removed and the base is rebuilt.")],
"/retaining-walls/": [("Do retaining walls need drainage?", "Yes. Water behind the wall is built into the job."),
                      ("Do I need a permit?", "Taller walls may need a permit or engineering. Check local requirements for the property.")],
"/landscape-grading/": [("Can grading fix standing water?", "Often, when the water is a surface-grade problem. The visit decides that."),
                        ("Do you install French drains?", "This site does not offer French drains. Grading and surface drainage are the work described here.")],
"/landscape-renovation/": [("Can one crew do the patio and the lawn?", "Yes. That is the point of a renovation quote."),
                           ("What gets done first?", "Grade and drainage, then walls and hardscape, then sod.")],
"/mulch-installation/": [("How is mulch measured?", "By the cubic yard, from bed area and depth, on site."),
                         ("Do you publish a mulch price?", "No.")],
"/pine-straw-installation/": [("How is pine straw measured?", "By the bale, counted on site."),
                              ("When is pine straw refreshed?", "Usually in fall and spring.")],
}

def build_service(s):
    faqs = SERVICE_FAQS[s["path"]]
    body = f'<section class="band"><div class="wrap prose">{SERVICE_BODY[s["path"]]}{faq_block(faqs, s["nav"] + " FAQ")}<h2>Get a quote</h2>{quote_form(short=True)}</div></section>'
    crumbs = [("Home", "/"), ("Services", "/services/"), (s["nav"], s["path"])]
    if s["path"].startswith("/sod-installation/") and s["path"] != "/sod-installation/":
        crumbs = [("Home", "/"), ("Sod Installation", "/sod-installation/"), (s["nav"], s["path"])]
    page(s["title"], s["desc"], s["path"], s["h1"], s["lead"], body, crumbs,
         [business_schema(), service_schema(s["name"], s["desc"], s["path"]), faq_schema(faqs)],
         img=s["img"], alt=s["alt"], priority="0.8")

def build_grass(g):
    path = f'/sod-installation/{g["slug"]}/'
    facts = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in g["facts"])
    body = f'''<section class="band"><div class="wrap prose"><dl class="facts">{facts}</dl><p>{e(g["body"])}</p>
<p>Back to <a href="/sod-installation/">sod installation</a>. Other grasses: <a href="/sod-installation/bermuda-sod/">Bermuda</a>, <a href="/sod-installation/zenith-zoysia-sod/">Zenith zoysia</a>, <a href="/sod-installation/zeon-zoysia-sod/">Zeon zoysia</a>, <a href="/sod-installation/centipede-sod/">centipede</a>, <a href="/sod-installation/fescue-sod/">fescue</a>.</p>
{faq_block(g["faqs"], g["name"] + " FAQ")}{quote_form(short=True)}</div></section>'''
    page(g["title"], g["desc"], path, g["h1"], g["lead"], body,
         [("Home", "/"), ("Sod Installation", "/sod-installation/"), (g["name"], path)],
         [business_schema(), service_schema(g["full"] + " installation", g["desc"], path), faq_schema(g["faqs"])],
         img=g["img"], alt=g["alt"], priority="0.7")

def build_city(c):
    path = f'/service-areas/{c["slug"]}/'
    local = "".join(f"<h3>{e(h)}</h3><p>{e(p)}</p>" for h, p in c["local"])
    hoods = "".join(f"<li>{e(h)}</li>" for h in c["hoods"])
    neigh = " · ".join(f'<a href="{p}">Hardscaping in {e(n)}, GA</a>' for n, p in c["neighbors"])
    services = "".join(f'<li><a href="{s["path"]}">{e(s["nav"])} in {e(c["name"])}</a></li>' for s in SERVICES[:6])
    body = f'''<section class="band"><div class="wrap prose">
<p>{e(c["intro"][0])}</p><p>{e(c["intro"][1])}</p>
<h2>Services in {e(c["name"])}</h2><ul>{services}</ul>
<h2>{e(c["local_h"])}</h2>{local}
<h2>Neighborhoods and ZIPs</h2>
<p>ZIPs: {e(c["zips"])}. Area codes in this part of North Atlanta include 404, 470, 678, and 770.</p>
<ul class="chips">{hoods}</ul>
<p>City reference: <a href="{c["wiki"]}">{e(c["name"])} on Wikipedia</a>.</p>
<h2>Local projects and reviews</h2>
<p class="placeholder">[PROJECT PLACEHOLDER - real job photo] No {e(c["name"])} project photos are published yet.</p>
<p class="placeholder">[REAL REVIEWS GO HERE] Reviews from {e(c["name"])} will be listed here when they exist. None are shown now.</p>
<h2>Nearby</h2><p>{neigh} · <a href="/service-areas/">All service areas</a></p>
{faq_block(c["faqs"], c["name"] + " FAQ")}
<h2>Request a quote in {e(c["name"])}</h2>
{quote_form(short=True)}
</div></section>'''
    page(c["title"], c["desc"], path, c["h1"],
         f'Sod, paver patios, walkways, retaining walls, and grading for {c["name"]} homes.',
         body, [("Home", "/"), ("Service areas", "/service-areas/"), (c["name"], path)],
         [business_schema(), faq_schema(c["faqs"])],
         img=c["img"], alt=c["alt"], priority="0.8")

def build_kept(c):
    path = f'/service-areas/{c["slug"]}/'
    hoods = "".join(f"<li>{e(h)}</li>" for h in c["hoods"])
    local = "".join(f"<h3>{e(h)}</h3><p>{e(p)}</p>" for h, p in c["local"])
    intros = "".join(f"<p>{e(p)}</p>" for p in c["intro"])
    body = f'''<section class="band"><div class="wrap prose">
{intros}
<h2>What matters on these yards</h2>
{local}
<p>{e(c["grass"])}</p>
<h2>Neighborhoods</h2>
<ul class="chips">{hoods}</ul>
<p>Southern Sod Group also installs <a href="/paver-patios/">paver patios</a>, <a href="/paver-walkways/">walkways</a>, <a href="/retaining-walls/">retaining walls</a>, and handles <a href="/landscape-grading/">yard grading</a>. See all <a href="/service-areas/">service areas</a>.</p>
<p><a href="/sod-installation/">Sod installation</a> · <a href="/contact/">Request a quote</a></p>
{quote_form(short=True)}
</div></section>'''
    page(c["title"], c["desc"], path, c["h1"], c["lead"],
         body, [("Home", "/"), ("Service areas", "/service-areas/"), (c["name"], path)],
         [business_schema()], img="lawn-house", alt="Suburban home with a front lawn", priority="0.4")

def build_areas():
    cards = "".join(
        f'<article class="card"><div><h3><a href="/service-areas/{c["slug"]}/">Hardscaping in {e(c["name"])}, GA</a></h3><p>ZIPs {e(c["zips"])}. {e(", ".join(c["hoods"][:3]))}.</p></div></article>'
        for c in CITIES
    )
    nearby = "".join(
        f'<li><a href="/service-areas/{c["slug"]}/">Sod installation in {e(c["name"])}, GA</a></li>'
        for c in KEPT_CITIES if c["slug"] in ("atlanta", "marietta", "decatur", "smyrna")
    )
    body = f'''<section class="band"><div class="wrap">
<p class="prose">Southern Sod Group serves homeowners across North Atlanta, from Sandy Springs and Dunwoody to Roswell, East Cobb, Alpharetta, and Johns Creek.</p>
<div class="cards">{cards}</div>
<h2>Nearby communities</h2>
<p>We also work in Milton, Brookhaven, Peachtree Corners, and Buckhead.</p>
<ul>
<li><a href="/service-areas/milton/">Sod and hardscaping in Milton, GA</a></li>
<li><a href="/service-areas/brookhaven/">Sod and hardscaping in Brookhaven, GA</a></li>
<li>Peachtree Corners</li>
<li><a href="/service-areas/buckhead/">Sod and hardscaping in Buckhead, Atlanta</a></li>
</ul>
<h2>More cities we serve</h2>
<ul>{nearby}</ul>
</div></section>'''
    page("Service Areas | Southern Sod Group",
         "Southern Sod Group serves Sandy Springs, Dunwoody, Roswell, East Cobb, Alpharetta, Johns Creek and nearby North Atlanta communities.",
         "/service-areas/", "Service Areas Across North Atlanta",
         "Sod, pavers, and hardscapes for homes in Sandy Springs, Dunwoody, Roswell, East Cobb, Alpharetta, Johns Creek, and nearby communities.",
         body, [("Home", "/"), ("Service areas", "/service-areas/")], [business_schema()], priority="0.8")

def build_simple():
    page("Projects | Southern Sod Group",
         "Project photos of sod, patios, walkways, retaining walls, and grading in North Atlanta. Real job photos are not published yet.",
         "/projects/", "Recent Sod & Hardscape Projects",
         "Real job photos are not published yet.",
         '''<section class="band"><div class="wrap"><p class="placeholder">[PROJECT PLACEHOLDER - real job photo]</p>
<div class="cards"><article class="card"><div><h3>Sandy Springs</h3><p>[PROJECT PLACEHOLDER] Sod and grading.</p></div></article>
<article class="card"><div><h3>Dunwoody</h3><p>[PROJECT PLACEHOLDER] Paver patio.</p></div></article>
<article class="card"><div><h3>Roswell</h3><p>[PROJECT PLACEHOLDER] Retaining wall and walkway.</p></div></article></div>
<p>Stock photos on this site are not Southern Sod Group jobs. Service pages: <a href="/services/">services</a>. Cities: <a href="/service-areas/">service areas</a>.</p></div></section>''',
         [("Home", "/"), ("Projects", "/projects/")], [business_schema()], priority="0.6")

    page("Reviews | Southern Sod Group",
         "Customer reviews for Southern Sod Group will be published here when real reviews are available. None are shown yet.",
         "/reviews/", "Customer Reviews",
         "No reviews are published yet.",
         '''<section class="band"><div class="wrap prose"><p class="placeholder">[REAL REVIEWS GO HERE]</p>
<p>This page does not show sample testimonials, star ratings, or review counts. When real reviews exist, they will be quoted with the customer’s permission.</p>
<p><a href="/projects/">Projects</a> · <a href="/contact/">Request a quote</a></p></div></section>''',
         [("Home", "/"), ("Reviews", "/reviews/")], [business_schema()], priority="0.6")

    page("About Southern Sod Group | North Atlanta",
         "Southern Sod Group installs sod, pavers, and hardscapes for North Atlanta homes. How the work is planned, and where we work.",
         "/about/", "About Southern Sod Group",
         "Sod, Pavers & Hardscapes for North Atlanta homes.",
         f'''<section class="band"><div class="wrap prose">
<p>Southern Sod Group installs residential sod, paver patios, paver walkways, retaining walls, landscape grading, and landscape renovation in North Atlanta. Mulch and pine straw are available with that work.</p>
<p>The company name is Southern Sod Group. It is not Southern Sod Sales, Inc.</p>
<p class="placeholder">[OWNER BIO PLACEHOLDER]</p>
<p class="placeholder">[OWNER PHOTO PLACEHOLDER]</p>
<p class="placeholder">[LICENSE/INSURANCE - confirm before publishing]</p>
<p class="placeholder">[WARRANTY - confirm or remove]</p>
<p>Service area: Sandy Springs, Dunwoody, Roswell, East Cobb, Alpharetta, and Johns Creek. See <a href="/service-areas/">service areas</a>.</p>
<p>Phone: <a href="tel:{PHONE_TEL}">{e(PHONE)}</a>. Hours: {e(HOURS)}.</p>
</div></section>''',
         [("Home", "/"), ("About", "/about/")], [business_schema()], priority="0.6")

    page("Sod & Hardscaping FAQ | Southern Sod Group",
         "Short answers on sod timing, paver patios, retaining walls, yard grading, quotes, and which North Atlanta areas we serve.",
         "/faq/", "Sod & Hardscaping FAQ",
         "Short answers. A site visit still decides the yard.",
         f'<section class="band"><div class="wrap prose">{faq_block(FAQS, "Common questions")}<p><a href="/contact/">Request a quote</a> · <a href="/services/">Services</a></p></div></section>',
         [("Home", "/"), ("FAQ", "/faq/")], [business_schema(), faq_schema(FAQS)], priority="0.6")

    page("Contact & Free Quote | Southern Sod Group",
         "Tell Southern Sod Group about your yard and send photos. We will follow up to schedule a visit. Name, phone, and city or ZIP.",
         "/contact/", "Request a Free Quote",
         "Name, phone, and city or ZIP. Photos are optional.",
         f'''<section class="band"><div class="wrap split"><div class="prose"><p>Call <a href="tel:{PHONE_TEL}">{e(PHONE)}</a>.</p><p>Email: {e(EMAIL)}</p><p>Hours: {e(HOURS)}</p><p>Southern Sod Group is a service-area business in North Atlanta / Sandy Springs–Dunwoody. No street address is published.</p><p>Service areas: <a href="/service-areas/">Sandy Springs, Dunwoody, Roswell, East Cobb, Alpharetta, and Johns Creek</a>.</p></div><div>{quote_form(short=False)}</div></div></section>''',
         [("Home", "/"), ("Contact", "/contact/")], [business_schema()], priority="0.8")

    page("Privacy Policy | Southern Sod Group",
         "How Southern Sod Group handles name, phone, city or ZIP, project notes, and photos submitted through the quote form.",
         "/privacy/", "Privacy Policy",
         "What this site collects, and what it does not.",
         '''<section class="band"><div class="wrap prose">
<p>Southern Sod Group uses quote-form details to respond to the request. That can include name, phone, email, city or ZIP, project notes, and photos you choose to send.</p>
<p>This site does not publish a street address for the business. Do not treat form submissions as a public record.</p>
<p>The GitHub Pages preview cannot store form submissions. The production site is intended to use Netlify Forms.</p>
<p>This policy will be updated when a real email address and a production host are confirmed.</p>
</div></section>''',
         [("Home", "/"), ("Privacy", "/privacy/")], [business_schema()], priority="0.3")

    page("Terms of Use | Southern Sod Group",
         "Terms for using the Southern Sod Group website, including quotes, placeholder project photos, and what the site does not promise.",
         "/terms/", "Terms of Use",
         "Using this website.",
         '''<section class="band"><div class="wrap prose">
<p>This website describes residential sod and hardscape services from Southern Sod Group. It is not a contract. A written scope, if you hire the work, controls the job.</p>
<p>Photos on the site are illustrative. They are not presented as completed Southern Sod Group projects unless a page says so. Project cards marked as placeholders are not real jobs.</p>
<p>No prices, warranties, licenses, or review ratings are stated on this site until they are confirmed.</p>
</div></section>''',
         [("Home", "/"), ("Terms", "/terms/")], [business_schema()], priority="0.3")

    page("Thank You | Southern Sod Group",
         "Your quote request was received.",
         "/thank-you/", "Thank You",
         "If the form was submitted on the production site, the request was received.",
         f'''<section class="band"><div class="wrap prose"><p>On the GitHub Pages preview, the form cannot store a submission. Call <a href="tel:{PHONE_TEL}">{e(PHONE)}</a> if you need a quote now.</p><p><a href="/">Back to the homepage</a></p></div></section>''',
         [("Home", "/"), ("Thank you", "/thank-you/")], [business_schema()], noindex=True, priority="0.1")

def build_extras():
    extras = [
        ("/sod-installation/residential/", "Residential Sod Installation",
         "Residential Sod Installation | Southern Sod Group",
         "Residential sod installation for North Atlanta homes, including old-lawn removal, grading, soil prep, and new sod.",
         "A new lawn for a home you already live in, from old-turf removal through the first watering.",
         """<h2>What residential sod installation includes</h2>
<p>Southern Sod Group removes the old lawn, grades and prepares the soil, lays fresh sod tight, and waters it in. Homeowners call for full lawn replacements, front-yard makeovers, yards left bare after a pool or patio, and patchy grass that never filled back in.</p>
<ul>
<li>We measure the area, check sun and shade, and look at drainage.</li>
<li>Existing turf and weeds come out. Sod is not laid over them.</li>
<li>Compacted soil is loosened, and the grade is set so water drains away from the house.</li>
<li>Sod goes down with staggered seams and clean cuts around beds and hardscape.</li>
<li>We water it in and leave written instructions for watering and the first mow.</li>
</ul>
<p>If a spot is too shady for sod, we will say so on the visit. Builders and remodelers can read about <a href="/sod-installation/new-construction-and-builder/">new construction and builder sod installation</a>.</p>""",
         "sod-install", "Fresh sod being installed on prepared soil"),
        ("/sod-installation/new-construction-and-builder/", "New Construction and Builder Sod Installation",
         "Builder Sod Installation | Southern Sod Group",
         "Sod installation for new construction and builder yards after debris is cleared, the grade is corrected, and soil is prepared.",
         "A finished lawn at closing, on soil that was prepared for roots.",
         """<h2>What builder sod installation includes</h2>
<p>This is sod for home builders and remodelers who need a real lawn at closing. Southern Sod Group clears construction debris, regrades, amends thin topsoil, and lays fresh sod so the yard is finished when the house is.</p>
<ul>
<li>Scrap, stone, and packed fill come out before any grass goes down.</li>
<li>Compacted fill is loosened, and the grade is set so water drains away from the house.</li>
<li>Sod is laid with staggered seams and clean cuts around walks and beds.</li>
<li>The new owner gets written watering and first-mow instructions.</li>
</ul>
<p>Homeowners replacing an existing lawn can read about <a href="/sod-installation/residential/">residential sod installation</a>.</p>""",
         "soil-prep", "Graded soil ready for sod"),
        ("/sod-installation/st-augustine-sod/", "St. Augustine Sod Installation",
         "St. Augustine Sod | Southern Sod Group",
         "St. Augustine sod notes for North Atlanta yards. Confirm sun, shade, and cold tolerance before choosing this grass.",
         "A broad-bladed warm-season grass with better shade tolerance than Bermuda, and less cold tolerance.",
         """<h2>Where St. Augustine fits</h2>
<p>St. Augustine has broad, blue-green blades and handles shade better than Bermuda. It is more common south of Atlanta. Hard freezes in the Atlanta area can injure or thin it, so we install it selectively, on protected sites where cold injury is less of a risk.</p>
<ul>
<li>Sun: full sun to moderate shade.</li>
<li>Foot traffic: fair. It does not hold up to heavy play as well as Bermuda.</li>
<li>Cold tolerance: lower than Bermuda or zoysia.</li>
<li>Mowing: higher than most warm-season lawns, often about 2.5 to 4 inches.</li>
</ul>
<p>If the yard gets hard freezes, zoysia or tall fescue is often the safer choice. We will look at exposure, drainage, and winter cold before recommending St. Augustine.</p>""",
         "sod-texture", "Close texture of green sod"),
        ("/sod-installation/zoysia-sod/", "Zoysia Sod Installation",
         "Zoysia Sod Installation | Southern Sod Group",
         "Zoysia sod for North Atlanta yards with sun and partial shade. Zenith and Zeon variety notes are on their own pages.",
         "A dense, carpet-like lawn that handles heat and more shade than Bermuda.",
         """<h2>Where zoysia fits</h2>
<p>Zoysia handles heat, tolerates more shade than Bermuda, and crowds out many weeds once it fills in. It is a common choice for front yards. It grows slowly, so worn spots and dog damage take longer to fill than they do in Bermuda.</p>
<ul>
<li>Sun: full sun to partial shade. Deep, all-day shade is a fescue question.</li>
<li>Season: warm-season. It goes tan in winter.</li>
<li>Care: moderate. Slow growth means less frequent mowing. Too much fertilizer can build thatch.</li>
</ul>
<p>Blade width and shade tolerance differ by variety. See <a href="/sod-installation/zenith-zoysia-sod/">Zenith zoysia</a> and <a href="/sod-installation/zeon-zoysia-sod/">Zeon zoysia</a>. Availability changes by farm and season, so the quote confirms what is in stock.</p>""",
         "lawn-house", "Suburban home with a front lawn"),
    ]
    for path, h1, title, desc, lead, text, img, alt in extras:
        body = f'''<section class="band"><div class="wrap prose">{text}
<p><a href="/sod-installation/">Sod installation</a> · <a href="/sod-installation/zenith-zoysia-sod/">Zenith zoysia</a> · <a href="/sod-installation/zeon-zoysia-sod/">Zeon zoysia</a> · <a href="/contact/">Request a quote</a></p>
{quote_form(short=True)}</div></section>'''
        page(title, desc, path, h1, lead, body,
             [("Home", "/"), ("Sod Installation", "/sod-installation/"), (h1, path)],
             [business_schema(), service_schema(h1, desc, path)],
             img=img, alt=alt, priority="0.4")

def build_404():
    doc = head("Page Not Found | Southern Sod Group", "That page is not on the Southern Sod Group site.", "/404.html",
               [business_schema()], noindex=True) + header("") + f'''<main id="main"><section class="wrap page-hero"><h1>Page not found</h1><p class="lead">That address is not a page on this site.</p><p><a href="/">Homepage</a> · <a href="/services/">Services</a> · <a href="/contact/">Contact</a></p></section></main>''' + footer()
    with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8") as fh:
        fh.write(prefix_html(doc))

def build_meta():
    urls = []
    for path, _pri in PAGES:
        loc = url(path)
        urls.append(f"  <url><loc>{e(loc)}</loc><lastmod>{TODAY}</lastmod></url>")
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write(sitemap)
    if PREVIEW:
        # Crawlers must be able to fetch preview pages and read the noindex tag.
        robots = f'''User-agent: *
Allow: /

Sitemap: {SITE}/sitemap.xml
'''
    else:
        robots = f'''User-agent: *
Allow: /
Disallow: /thank-you/

User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: {SITE}/sitemap.xml
'''
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write(robots)
    llms = f'''# Southern Sod Group
> Residential sod installation, paver patios, paver walkways, retaining walls, landscape grading, and landscape renovation in North Atlanta. Descriptor: Sod, Pavers & Hardscapes.

Southern Sod Group is a service-area business. Location reference: North Atlanta / Sandy Springs–Dunwoody. No street address is published.
This business is not Southern Sod Sales, Inc.

## Services
- Sod installation: {url("/sod-installation/")}
- Paver patios: {url("/paver-patios/")}
- Paver walkways: {url("/paver-walkways/")}
- Retaining walls: {url("/retaining-walls/")}
- Landscape grading: {url("/landscape-grading/")}
- Landscape renovation: {url("/landscape-renovation/")}
- Mulch: {url("/mulch-installation/")}
- Pine straw: {url("/pine-straw-installation/")}

## Service area
Sandy Springs, Dunwoody, Roswell, East Cobb, Alpharetta, Johns Creek.
Also listed: Milton, Brookhaven, Peachtree Corners, Buckhead.
Hub: {url("/service-areas/")}

## Contact
Phone placeholder: {PHONE}
Quote: {url("/contact/")}

## Notes
Reviews and project photos are placeholders until real ones exist. No prices are published.
'''
    with open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8") as fh:
        fh.write(llms)

def main():
    build_home()
    build_services()
    for s in SERVICES:
        build_service(s)
    for g in GRASSES:
        build_grass(g)
    build_areas()
    for c in CITIES:
        build_city(c)
    for c in KEPT_CITIES:
        build_kept(c)
    build_simple()
    build_extras()
    build_404()
    build_meta()
    print(f"built {len(PAGES)} indexable pages")

if __name__ == "__main__":
    main()
