# -*- coding: utf-8 -*-
"""Static site generator for Southern Sod. Run: python3 _build/build.py
Edit the CONFIG block (real phone/email/domain) then rebuild."""
import hashlib, json, os, html, datetime, re
from content import GRASSES, CITIES, GENERAL_FAQS, BED_SERVICES, ALSO_OFFERED_INTRO

# ===================== CONFIG: REPLACE PLACEHOLDERS =====================
SITE = "https://www.southernsod.example"      # PLACEHOLDER: your real domain
PHONE = "(404) 555-XXXX"                       # PLACEHOLDER: real phone
PHONE_TEL = "+1404555XXXX"                     # PLACEHOLDER: real phone, E.164
EMAIL = "hello@southernsod.example"            # PLACEHOLDER: real email
HOURS = "Mon–Sat, 7am–6pm"                     # PLACEHOLDER: confirm hours
HOURS_SCHEMA = ["Mo-Sa 07:00-18:00"]           # PLACEHOLDER: confirm hours
# ========================================================================

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = datetime.date.today().isoformat()
e = html.escape
PAGES = []  # (path, priority)
_ASSET_HASHES = {}

def _base_path():
    """Site prefix for GitHub Pages. Empty for the production build at /."""
    raw = os.environ.get("BASE_PATH", "").strip()
    if raw in ("", "/"):
        return ""
    if not raw.startswith("/"):
        raw = "/" + raw
    return raw.rstrip("/")

BASE = _base_path()
# The Pages workflow is the only caller that sets BASE_PATH. That build must
# stay out of search results; canonicals still use the production SITE url.
PREVIEW = bool(BASE)

def asset(path):
    """Root-relative URL with a short content hash, so a changed file gets a new URL."""
    if path not in _ASSET_HASHES:
        full = os.path.join(ROOT, path.lstrip("/"))
        with open(full, "rb") as fh:
            _ASSET_HASHES[path] = hashlib.sha256(fh.read()).hexdigest()[:8]
    return f"{path}?v={_ASSET_HASHES[path]}"

def prefix_html(doc):
    """Prefix root-absolute asset and page URLs when BASE_PATH is set."""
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
    doc = re.sub(
        r"\b(href|src|action|poster|data-src|imagesrcset|srcset)=([\"'])([^\"']*)\2",
        repl, doc)
    # Grass tiles set a root-absolute image in a style attribute. Those are
    # not href/src, so prefix them separately when this is the Pages build.
    def repl_url(m):
        quote, val = m.group(1), m.group(2)
        if val.startswith("//") or val.startswith(BASE + "/"):
            return m.group(0)
        return f"url({quote}{BASE}{val}{quote})"
    return re.sub(r"url\((['\"])(/[^'\"]+)\1\)", repl_url, doc)

LOGO_SVG = '''<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22" fill="#035017"/><path d="M10 34c4-1 8-1 14-1s10 0 14 1" stroke="#f5f0e7" stroke-width="2" fill="none" stroke-linecap="round"/><path d="M14 33c0-6 1-11 3-15M20 33c0-7 1-13 4-19M27 33c0-6 2-12 6-16M33 33c0-4 1-7 3-10" stroke="#f5f0e7" stroke-width="2.2" fill="none" stroke-linecap="round"/></svg>'''

# Repeating outlined leaf and grass tile. Paths live in images/flora-tile.svg
# (Cameron's drawings, traced). The page only needs the fixed layer.

ICON_GRADE = '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M4 50h56"/><path d="M8 50c6-8 14-12 24-12s18 4 24 12"/><path d="M20 30l8-16 8 16"/><path d="M28 14v24"/></svg>'
ICON_DROP = '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M32 6C24 20 16 28 16 38a16 16 0 0 0 32 0C48 28 40 20 32 6z"/><path d="M24 40a8 8 0 0 0 8 8"/></svg>'

def url(path): return SITE + path

def sentences(t): return re.split(r'(?<=[a-z]{2})\. ', t)
def first(t): x=sentences(t)[0]; return x if x.endswith('.') else x+'.'

def img(name, alt, cls="", eager=False, sizes="(max-width: 860px) 100vw, 50vw", w=1600, h=1067):
    if name.endswith((".avif", ".png", ".jpg", ".jpeg", ".webp")):
        return (f'<img src="{asset(f"/assets/img/{name}")}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}"'
                + (f' class="{cls}"' if cls else '')
                + (' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"') + '>')
    return (f'<img src="/assets/img/{name}-800.webp" srcset="/assets/img/{name}-800.webp 800w, /assets/img/{name}.webp 1600w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}"' + (f' class="{cls}"' if cls else '') +
            (' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"') + '>')

def business_schema():
    return {
      "@context":"https://schema.org","@type":["LandscapingBusiness","LocalBusiness"],"@id":url("/#business"),
      "name":"Southern Sod","url":url("/"),"logo":url("/assets/img/logo.svg"),"image":url("/assets/img/og-southern-sod.jpg"),
      "description":"Sod installation company serving Atlanta, GA and surrounding suburbs: old lawn removal, grading, soil prep and new sod installation. Also installs mulch and pine straw, usually alongside a new lawn.",
      "telephone":PHONE_TEL,"email":EMAIL,"founder":{"@id":url("/about/#cameron-turley")},
      "address":{"@type":"PostalAddress","addressLocality":"Atlanta","addressRegion":"GA","addressCountry":"US"},
      "areaServed":[{"@type":"City","name":c["name"]+", GA"} for c in CITIES],
      "openingHours":HOURS_SCHEMA,
      "makesOffer":[{"@type":"Offer","itemOffered":{"@type":"Service","name":g["full"]+" Installation"}} for g in GRASSES] + [
        {"@type":"Offer","itemOffered":{"@type":"Service","name":s["nav"],"url":url(s["path"])}} for s in BED_SERVICES],
      "hasOfferCatalog":{"@type":"OfferCatalog","name":"Services","itemListElement":[
        {"@type":"Offer","itemOffered":{"@type":"Service","name":"Sod Installation","url":url("/sod-installation/")}}] + [
        {"@type":"Offer","itemOffered":{"@type":"Service","name":s["nav"],"url":url(s["path"])}} for s in BED_SERVICES]},
    }

def faq_schema(faqs):
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}

def crumb_schema(crumbs):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n,"item":url(p)} for i,(n,p) in enumerate(crumbs)]}

def service_schema(name, desc, area, path=None, service_type="Sod installation"):
    d = {"@context":"https://schema.org","@type":"Service","serviceType":service_type,"name":name,"description":desc,
         "provider":{"@id":url("/#business")},"areaServed":area}
    if path: d["url"] = url(path)
    return d

def person_schema():
    return {
      "@context":"https://schema.org","@type":"Person","@id":url("/about/#cameron-turley"),
      "name":"Cameron Turley","jobTitle":"Owner","worksFor":{"@id":url("/#business")},
      "url":url("/about/#cameron-turley"),
      "description":"Owner of Southern Sod, a sod installation company serving Atlanta, GA and surrounding suburbs.",
    }

NAV = [
    ("Home","/",None),
    ("Services","/sod-installation/",[
        ("Residential Sod Installation","/sod-installation/residential/"),
        ("New Construction and Builder Sod Installation","/sod-installation/new-construction-and-builder/"),
    ]),
    ("Service Areas","/service-areas/",[
        ("Sandy Springs","/service-areas/sandy-springs/"),
        ("Dunwoody","/service-areas/dunwoody/"),
        ("Roswell","/service-areas/roswell/"),
        ("Alpharetta","/service-areas/alpharetta/"),
        ("Johns Creek","/service-areas/johns-creek/"),
        ("Buckhead","/service-areas/buckhead/"),
        ("Marietta","/service-areas/marietta/"),
        ("Milton","/service-areas/milton/"),
        ("Brookhaven","/service-areas/brookhaven/"),
        ("Smyrna","/service-areas/smyrna/"),
    ]),
    ("About","/about/",None),
    ("FAQ","/faq/",None),
    ("Contact","/contact/",None),
]

def head(title, desc, path, schemas, og_img="og-southern-sod.jpg", noindex=False, preload=None):
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    if preload and preload.endswith((".avif", ".png", ".jpg", ".jpeg")):
        pre = f'<link rel="preload" as="image" href="/assets/img/{preload}" imagesizes="100vw">'
    else:
        pre = f'<link rel="preload" as="image" href="/assets/img/{preload}-800.webp" imagesrcset="/assets/img/{preload}-800.webp 800w, /assets/img/{preload}.webp 1600w" imagesizes="100vw">' if preload else ''
    return f'''<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if PREVIEW else ('<meta name="robots" content="noindex, follow">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">')}
<link rel="canonical" href="{url(path)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Southern Sod">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url(path)}">
<meta property="og:image" content="{url('/assets/img/'+og_img)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Green lawns in a suburban Atlanta-area neighborhood">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{url('/assets/img/'+og_img)}">
<meta name="geo.region" content="US-GA">
<meta name="geo.placename" content="Atlanta">
<meta name="theme-color" content="#035017">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700&family=Playfair+Display:wght@400;700&display=swap" media="print" onload="this.media='all'">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700&family=Playfair+Display:wght@400;700&display=swap"></noscript>
{pre}
<link rel="stylesheet" href="{asset('/assets/css/styles.css')}">
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
'''

def header(active):
    parts = []
    for n, p, children in NAV:
        if children:
            child_current = False
            child_lis = []
            submenu_id = "nav-" + re.sub(r"[^a-z]+", "-", n.lower()).strip("-")
            for cn, cp in children:
                if not cp:
                    child_lis.append(f'<li><span class="subnav-text">{e(cn)}</span></li>')
                    continue
                current = cp == active
                child_current = child_current or current
                aria = ' aria-current="page"' if current else ''
                child_lis.append(f'<li><a href="{cp}"{aria}>{e(cn)}</a></li>')
            parent = f' aria-haspopup="true" aria-expanded="false" aria-controls="{submenu_id}"'
            if child_current or p == active:
                parent += ' aria-current="true"'
            # Services only opens its menu. Service Areas stays a link to its page.
            if n == "Services":
                trigger = f'<button type="button" class="nav-parent"{parent}>{n}</button>'
                sub_class = "has-sub has-sub-toggle"
            else:
                trigger = f'<a href="{p}"{parent}>{n}</a>'
                sub_class = "has-sub"
            parts.append(f'<li class="{sub_class}">{trigger}<ul class="subnav" id="{submenu_id}">{"".join(child_lis)}</ul></li>')
        else:
            aria = ' aria-current="page"' if p == active else ''
            parts.append(f'<li><a href="{p}"{aria}>{n}</a></li>')
    items = "".join(parts)
    return f'''<header class="site-header">
  <div class="header-inner">
    <a class="logo" href="/"><img class="logo-mark" src="{asset('/assets/img/logo-ssg.webp')}" width="280" height="112" alt="Southern Sod Group"></a>
    <div class="header-right">
      <div class="header-actions">
        <a class="btn" href="/contact/">Request a Free Quote</a>
        <a class="header-phone" href="tel:{PHONE_TEL}"><small>Call Us Today</small>{PHONE}</a>
        <button class="nav-toggle" aria-expanded="false" aria-controls="main-nav">Menu</button>
      </div>
      <nav class="main-nav" id="main-nav" aria-label="Main"><ul>{items}</ul></nav>
    </div>
  </div>
</header>
'''

def footer():
    cities = "".join(f'<li><a href="/service-areas/{c["slug"]}/">Sod Installation {c["name"]}</a></li>' for c in CITIES)
    grasses = "".join(f'<li><a href="/sod-installation/{g["slug"]}/">{g["full"]}</a></li>' for g in GRASSES)
    return f'''<footer class="site-footer">
  <div class="container footer-grid">
    <div>
      <a class="logo footer-logo" href="/">{LOGO_SVG}<span class="logo-text"><span class="logo-name">Southern Sod</span><span class="logo-tag">Atlanta Sod Installation</span></span></a>
      <p style="margin-top:14px">New lawns installed right, from soil prep to the first watering. Serving Atlanta and the surrounding suburbs.</p>
      <address class="nap"><strong>Southern Sod</strong><br>Atlanta, GA<br><a href="tel:{PHONE_TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a><br>{HOURS}</address>
    </div>
    <div><h2>Services</h2><ul><li><a href="/sod-installation/">Sod Installation</a></li>{grasses}<li><a href="/mulch-installation/">Mulch Installation</a></li><li><a href="/pine-straw-installation/">Pine Straw Installation</a></li></ul></div>
    <div><h2>Service Areas</h2><ul>{cities}</ul></div>
    <div><h2>Company</h2><ul><li><a href="/about/">About Southern Sod</a></li><li><a href="/faq/">Sod FAQ</a></li><li><a href="/contact/">Free Quote</a></li><li><a href="/sitemap.xml">Sitemap</a></li></ul></div>
  </div>
  <div class="container footer-bottom"><span>&copy; <span id="year">2026</span> Southern Sod. All rights reserved.</span><span>Sod installation in Atlanta, GA and surrounding communities.</span></div>
</footer>
<div class="mobile-bar"><a href="tel:{PHONE_TEL}">Call Now</a><a href="/contact/">Free Quote</a></div>
<script src="{asset('/assets/js/main.js')}" defer></script>
</body>
</html>
'''

def page_hero(h1, sub, imgname, alt, crumbs=None):
    bc = ""
    if crumbs:
        lis = "".join((f'<li><a href="{p}">{e(n)}</a></li>' if i < len(crumbs)-1 else f'<li aria-current="page">{e(n)}</li>') for i,(n,p) in enumerate(crumbs))
        bc = f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol>{lis}</ol></nav>'
    return f'''<section class="hero page-hero">{img(imgname, alt, eager=True, sizes="100vw")}
  <div class="hero-content">{bc}<h1>{h1}</h1><p>{sub}</p><a class="btn" href="/contact/">Request a Free Quote</a></div>
</section>'''

def cta_band(title="Ready for a <strong>New Lawn</strong>?", text="Tell us about your yard and we'll schedule a free on-site quote. No pressure, just a clear plan and price.", primary="Request a Free Quote", secondary=None, secondary_href=None):
    if secondary is None:
        secondary = f"Call {PHONE}"
    if secondary_href is None:
        secondary_href = f"tel:{PHONE_TEL}"
    return f'''<section class="cta-band"><div class="container"><div><h2>{title}</h2><p>{text}</p></div>
<div><a class="btn btn-light" href="/contact/">{primary}</a> <a class="btn btn-ghost" href="{secondary_href}">{secondary}</a></div></div></section>'''

def faq_block(faqs, heading="Frequently Asked Questions", hlevel=2):
    items = "".join(f'<details><summary>{e(q)}</summary><div><p>{e(a)}</p></div></details>' for q,a in faqs)
    return f'<div class="faq"><h{hlevel}>{heading}</h{hlevel}>{items}</div>'

def quote_form(heading_level=2, title="Request a Free Quote"):
    city_opts = "".join(f'<option>{c["name"]}</option>' for c in CITIES) + '<option>Other nearby area</option>'
    grass_opts = '<option>Not sure, recommend one</option>' + "".join(f'<option>{g["name"]}</option>' for g in GRASSES)
    return f'''<div class="quote-form" id="quote">
<h{heading_level} class="center">{title.replace("Free Quote","<strong>Free Quote</strong>")}</h{heading_level}>
<p class="center">Tell us a little about your yard and we'll reach out to schedule a free on-site estimate.</p>
<form name="quote" method="POST" action="/thank-you/" data-netlify="true" netlify-honeypot="company-website">
<input type="hidden" name="form-name" value="quote">
<p class="hidden"><label>Leave this empty: <input name="company-website"></label></p>
<div class="form-grid">
<div><label for="f-name">Full name <span class="req">required</span></label><input id="f-name" name="name" autocomplete="name" required></div>
<div><label for="f-phone">Phone <span class="req">required</span></label><input id="f-phone" name="phone" type="tel" autocomplete="tel" required></div>
<div><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email"></div>
<div><label for="f-city">City</label><select id="f-city" name="city">{city_opts}</select></div>
<div class="full"><label for="f-address">Street address of the property</label><input id="f-address" name="address" autocomplete="street-address"></div>
<div><label for="f-project">What do you need?</label><select id="f-project" name="project"><option>Replace my existing lawn</option><option>New construction / bare dirt</option><option>Re-sod part of my yard</option><option>Mulch installation</option><option>Pine straw installation</option><option>Sod plus mulch or pine straw</option><option>Not sure yet</option></select></div>
<div><label for="f-sun">How much sun does the area get?</label><select id="f-sun" name="sun"><option>Full sun most of the day</option><option>Mix of sun and shade</option><option>Mostly shade</option><option>Not sure</option></select></div>
<div><label for="f-when">When do you want it installed?</label><select id="f-when" name="timeline"><option>As soon as possible</option><option>Within 30 days</option><option>1–3 months</option><option>Just researching</option></select></div>
<div><label for="f-grass">Grass type</label><select id="f-grass" name="grass">{grass_opts}</select></div>
<div><label for="f-size">Approximate area</label><select id="f-size" name="size"><option>Not sure</option><option>Under 1,000 sq ft</option><option>1,000–3,000 sq ft</option><option>3,000–6,000 sq ft</option><option>6,000+ sq ft</option></select></div>
<div class="full"><label for="f-msg">Tell us about the project</label><textarea id="f-msg" name="message" placeholder="Sun or shade? Old lawn to remove? Slopes, timing, HOA rules?"></textarea></div>
<div class="full center"><button class="btn" type="submit">Send My Quote Request</button><p class="form-note" style="margin-top:10px">We only use your information to respond to your request.</p></div>
</div>
</form>
</div>'''

def write(path, body_html, priority="0.7", index=True):
    out = os.path.join(ROOT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(prefix_html(body_html))
    if index: PAGES.append((path, priority))

PROCESS = [("Measure & Plan","We visit, measure, check sun and soil, and recommend the right grass for each part of your yard."),
           ("Clear & Prep","We remove old turf and weeds, loosen compacted clay, add amendments where needed and grade for drainage."),
           ("Lay Fresh Sod","Fresh-cut sod goes down tight with staggered seams, cut cleanly around beds, walks and trees, then rolled."),
           ("Water & Root","We water it in the same day and leave a written watering and first-mow plan for the weeks ahead.")]
# Homepage process photos. Pexels License, free for commercial use.
# https://www.pexels.com/photo/a-person-measuring-the-ground-with-a-tape-measure-7763709/
# https://www.pexels.com/photo/a-woman-removing-the-grass-from-the-soil-7728043/
# https://www.pexels.com/photo/5231237/
# https://www.pexels.com/photo/close-up-of-a-sprinkler-25283561/
HOME_STEP_PHOTOS = [
 ("step-measure.png","A tape measure stretched across a Georgia lawn toward a home"),
 ("step-prep","A landscaper raking and leveling prepared soil before a new lawn goes in"),
 ("step-lay","A landscaper laying a fresh roll of sod onto prepared soil"),
 ("step-water.png","A landscaper watering a lawn with a hose"),
]

def process_slider():
    slides = []
    buttons = []
    for i, ((title, description), (photo, alt)) in enumerate(zip(PROCESS, HOME_STEP_PHOTOS)):
        photo_file = photo if photo.endswith((".png", ".jpg", ".jpeg", ".webp")) else f"{photo}.webp"
        slides.append(f'''<li class="process-slide" aria-label="Step {i+1} of 4">
          <img src="{asset(f'/assets/img/{photo_file}')}" width="1200" height="800" alt="{e(alt)}" loading="lazy" decoding="async">
          <div class="process-copy"><span class="process-eyebrow">STEP {i+1:02d} / 04</span><h3>{e(title)}</h3><p>{e(description)}</p></div>
        </li>''')
        buttons.append(f'<button type="button" data-step="{i}" aria-controls="process-track" aria-current="{str(i == 0).lower()}"><span>{i+1}.</span> {e(title)}</button>')
    return f'''<div class="process-slider" role="region" aria-roledescription="carousel" aria-label="Our installation process">
      <div class="process-nav" aria-label="Choose an installation step" hidden>{''.join(buttons)}</div>
      <ol class="process-track" id="process-track" tabindex="0" aria-label="Installation steps; scroll horizontally to explore">{''.join(slides)}</ol>
      <div class="process-controls" hidden><p class="process-status" aria-live="polite" aria-atomic="true">Step 1 of 4 — Measure &amp; Plan</p><div><button type="button" class="process-prev" aria-label="Previous installation step" aria-controls="process-track" disabled>←</button><button type="button" class="process-next" aria-label="Next installation step" aria-controls="process-track">→</button></div></div>
    </div>'''

def steps_html(hl="h3", steps=None, photos=None):
    data = PROCESS if steps is None else steps
    items = []
    for i, (t, d) in enumerate(data):
        if photos and i < len(photos):
            name, alt = photos[i]
            head_word, _, rest = t.partition(" ")
            title = f"<{hl}><strong>{e(head_word)}</strong>" + (f" {e(rest)}" if rest else "") + f"</{hl}>"
            photo = (f'<img class="step-photo" src="/assets/img/{name}.webp" width="1200" height="800" '
                     f'alt="{e(alt)}" loading="lazy" decoding="async">')
            items.append(f'<li>{photo}<div class="step-copy">{title}<p>{e(d)}</p></div></li>')
        else:
            items.append(f'<li><{hl}>{e(t)}</{hl}><p>{e(d)}</p></li>')
    cls = "steps steps-visual" if photos else "steps"
    return f'<ol class="{cls}">' + "".join(items) + '</ol>'

def also_offered():
    tiles = "".join(f'<a class="tile" href="{s["path"]}"><h3>{e(s["nav"])}</h3><p>{e(s["tile"])}</p></a>' for s in BED_SERVICES)
    return f'''<div class="also-offered"><h2 class="center">Also offered: <strong>mulch &amp; pine straw</strong></h2><p class="center narrow" style="margin:0 auto 22px">{e(ALSO_OFFERED_INTRO)}</p><div class="cols-2">{tiles}</div></div>'''

PRICING_P = ("We quote sod installation by the job. The price is driven mainly by square footage and the grass you choose — zoysia typically costs more per square foot than Bermuda or centipede — plus how much old turf and debris we need to remove, how much grading and soil prep your yard needs, delivery access, and any slopes or tight gates. After a free on-site visit we give you a clear, itemized quote covering removal, prep, sod, delivery and installation. We do not publish a single price because those factors change from yard to yard.")
TIMELINE_P = ("Most residential yards are prepped and laid in one to two days. Larger properties, heavy grading or old-lawn removal can add time. Warm-season grasses such as Bermuda, zoysia, St. Augustine and centipede root fastest from late spring through summer. Tall fescue is best installed in fall. We include a timeline with your quote.")
NEXT_P = ("Request a quote online or call us. We schedule a free on-site visit, measure, check sun, soil and drainage, recommend a grass and send an itemized quote. After you approve, we schedule install day, remove the old lawn, prep the soil, lay fresh sod the day it arrives, water it in and leave a written watering and first-mow plan.")

# ------------------------------- HOME -------------------------------
def build_home():
    # Homepage only. Other pages keep GENERAL_FAQS unchanged.
    faqs = [
        ("How much does sod installation cost in Atlanta?", "It depends on square footage, the grass type, how much old turf and debris needs to come out, grading needs and access. We give free, itemized on-site quotes so you know exactly what you're paying for."),
        ("What's the best time of year to install sod in Atlanta?", "Warm-season grasses like Bermuda, Zoysia, St. Augustine and Centipede root fastest from late spring through summer. Tall fescue does best when installed in fall. Sod can be laid much of the year as long as the ground isn't frozen."),
        ("How long does a sod installation take?", "Most residential yards are prepped and laid in 1-2 days. Larger properties, heavy grading or old-lawn removal can add time. We'll give you a timeline with your quote."),
        ("How should I water new sod?", "Keep the sod and the soil just beneath it consistently moist for the first couple of weeks, which usually means watering daily, then taper off to deeper, less frequent watering as roots take hold. We provide a watering plan with every install. Also check your local water provider's current outdoor-watering rules."),
    ]
    schemas = [business_schema(), faq_schema(faqs), {"@context":"https://schema.org","@type":"WebSite","name":"Southern Sod","url":url("/")}]
    tile_copy = {
        "bermuda-sod": "Drought-tolerant and built for high-traffic lawns, delivering a durable turf for hot Georgia summers.",
        "zenith-zoysia-sod": "A wider blade with strong heat and cold tolerance for a dense, durable lawn.",
        "zeon-zoysia-sod": "A soft texture and dense growth habit for a lush, premium-looking lawn.",
        "centipede-sod": "Low-maintenance grass that needs little fertilizer and suits lighter-use lawns.",
        "fescue-sod": "Stays green through winter and performs well in shady Atlanta yards.",
    }
    grass_cards = "".join(
        f'''<a class="tile grass-tile" style="background-image:linear-gradient(rgba(0,0,0,{'.60' if g['slug'] == 'zeon-zoysia-sod' else '.58'}),rgba(0,0,0,{'.60' if g['slug'] == 'zeon-zoysia-sod' else '.58'})),url('{asset('/assets/img/' + (g.get('tile_img', g['img']) if g.get('tile_img', g['img']).endswith(('.png','.jpg','.jpeg','.webp','.avif')) else g.get('tile_img', g['img']) + '.webp'))}')" href="/sod-installation/{g["slug"]}/"><h3>{g["name"]}</h3><p>{e(tile_copy[g["slug"]])}</p></a>'''
        for g in GRASSES
    )
    # Homepage tile only. Cities without a page stay plain text so the tile does not 404.
    home_areas = [
        ("Sandy Springs", "/service-areas/sandy-springs/"),
        ("Dunwoody", "/service-areas/dunwoody/"),
        ("Roswell", "/service-areas/roswell/"),
        ("Alpharetta", "/service-areas/alpharetta/"),
        ("Johns Creek", "/service-areas/johns-creek/"),
        ("Buckhead", "/service-areas/buckhead/"),
        ("Marietta", "/service-areas/marietta/"),
        ("Milton", "/service-areas/milton/"),
        ("Brookhaven", "/service-areas/brookhaven/"),
        ("Smyrna", "/service-areas/smyrna/"),
    ]
    city_lis = "".join(
        f'<li><a href="{href}">{e(name)}</a></li>' if href else f'<li>{e(name)}</li>'
        for name, href in home_areas
    )
    body = head("Sod Installation Atlanta, GA | Southern Sod", "Southern Sod installs fresh sod across Atlanta and nearby suburbs: old lawn removal, grading, soil prep and Bermuda, zoysia or fescue sod. Free quotes.", "/", schemas, preload="hero-atlanta-lawn") + header("/") + f'''
<main id="main">
<section class="hero home-hero">{img("hero-atlanta-lawn","Aerial view of a suburban Atlanta-area home surrounded by a lush green lawn",eager=True,sizes="100vw",h=1200)}
  <div class="hero-content">
    <h1>A Tailored Approach to a Beautiful Lawn</h1>
    <p>Your lawn sets the stage for the rest of your landscape. From selecting the right grass to preparing the soil and installing fresh sod, we bring care and attention to every step.</p>
    <a class="btn" href="/contact/">Request a Free Quote</a> <a class="btn btn-ghost" href="/sod-installation/">How We Install Sod</a>
  </div>
</section>

<section class="bg-cream border-tan">
  <div class="container split lawn-intro">
    <div class="split-media media-frame"><img src="{asset('/assets/img/sod-rolls-800.webp')}" srcset="{asset('/assets/img/sod-rolls-800.webp')} 800w, {asset('/assets/img/sod-rolls.webp')} 1320w" sizes="(max-width: 860px) 100vw, 50vw" width="1320" height="1278" alt="Installer unrolling fresh sod over prepared soil in Atlanta" loading="lazy" decoding="async"></div>
    <div>
      <h2>A Better Lawn, <strong>Without the Guesswork</strong></h2>
      <div class="lawn-intro-copy"><p>Growing a new lawn from seed can be extremely difficult in Atlanta. Georgia\u2019s dense clay soil, heavy rain, summer heat and constant weed pressure makes it hard for seed to germinate evenly and survive long enough to spread. Even with regular watering, seeded lawns often require months of patching, reseeding and weed control before they look established.</p>
      <p>Sod gives homeowners a much more predictable starting point. You get mature grass and full coverage immediately, while the root system begins establishing into the soil below.</p>
      <p>The key is preparing that soil correctly. Southern Sod removes the existing lawn, corrects grading issues and meticulously prepares the ground before installation so your new sod has the drainage, soil contact and conditions it needs to thrive.</p>
      <p>For Atlanta homeowners who want a full, healthy lawn without gambling on seed, sod is often the faster and more reliable option towards building your dream yard.</p></div>
      <a class="btn" href="/contact/">Request a Quote</a>
    </div>
  </div>
</section>

<section class="bg-pattern">
  <div class="container cols-2 service-cards">
    <div class="icon-col service-card"><img class="service-icon" src="{asset('/images/icon-residential-sod.png')}" width="360" height="246" alt=""><div><h2 style="font-size:1.7rem"><strong>Residential</strong> Sod Installation</h2><p>Full lawn replacements, front-yard makeovers, backyard renovations after pools or patios, and patchy lawns that just never came back. We match the grass to your sun, soil and how you use the yard.</p><a class="btn" href="/sod-installation/">Learn more</a></div></div>
    <div class="icon-col service-card"><img class="service-icon" src="{asset('/images/icon-new-construction.png')}" width="257" height="206" alt=""><div><h2 style="font-size:1.7rem"><strong>New Construction</strong> &amp; Builders</h2><p>Finish new homes and remodels with a real lawn, not seed and straw. We clear construction debris, regrade, amend thin topsoil and lay sod on your schedule.</p><a class="btn" href="/contact/">Learn more</a></div></div>
  </div>
</section>

{cta_band("Bring Your Yard <strong>Back to Life</strong>","From bare clay to a full green lawn, usually in a day or two. Get a free on-site quote from Southern Sod.", primary="Get Started Today", secondary="View Our Work", secondary_href="/sod-installation/")}

<section class="bg-pattern process-band" id="installation-process">
  <div class="container">
    <div class="center narrow" style="margin:0 auto 36px"><h2>We Measure. We Prep. <strong>We Install.</strong></h2><p>A simple process, done carefully, is what makes new sod root instead of shrink, brown out or wash away.</p></div>
    {process_slider()}
  </div>
</section>

<section class="bg-cream" id="grass-types">
  <div class="container">
    <div class="overlap">
      {img("perfect-grass-yard.png","Fresh green lawn in front of a home")}
      <div class="overlap-card"><h2>The Perfect Grass for Your Yard</h2><p>Sun, shade, kids, dogs, HOA rules: the best sod depends on your yard. We install the grasses that do well around Atlanta and help you pick the right one.</p><a href="/sod-installation/#grass-types">Compare grass types →</a></div>
    </div>
    <div class="cols-3" style="margin-top:48px">{grass_cards}<a class="tile" href="/faq/"><h3>Not sure?</h3><p>Read our sod FAQ or ask us during your free quote.</p></a></div>
  </div>
</section>

<section class="bg-pattern">
  <div class="container center">
    <h2>What <strong>Atlanta Homeowners</strong> Are Saying</h2>
    <div class="testimonial">
      <span class="sample-label">Sample testimonial: replace with a real review</span>
      <blockquote><p>"[Placeholder] Your first customer review will go here. Ask happy customers to leave a Google review, then add their words and first name here with permission."</p></blockquote>
      <cite>[Customer Name], [City]</cite>
    </div>
  </div>
</section>

<section class="bleed"><img src="/assets/img/atlanta-suburb-home-800.webp" srcset="/assets/img/atlanta-suburb-home-800.webp 800w, /assets/img/atlanta-suburb-home.webp 1600w" sizes="100vw" width="1600" height="1067" alt="Brick two-story suburban home with a broad green lawn and hardwood trees" loading="lazy" decoding="async">
  <div class="bleed-card"><h2>Areas We Serve</h2><p>Sod installation across Atlanta and nearby suburbs:</p><ul>{city_lis}</ul></div>
</section>

<section class="bg-pattern"><div class="container narrow" style="margin:0 auto">{faq_block(faqs,"Sod Installation Questions")}<p style="margin-top:18px"><a href="/faq/">See all FAQs →</a></p></div></section>

<section class="bg-cream border-tan">{quote_form()}</section>
</main>
''' + footer()
    write("/", body, "1.0")

# --------------------------- SERVICE HUB ---------------------------
def build_service():
    crumbs=[("Home","/"),("Sod Installation","/sod-installation/")]
    faqs = [GENERAL_FAQS[i] for i in (0,1,2,3,9)]
    area=[{"@type":"City","name":c["name"]+", GA"} for c in CITIES]
    schemas=[business_schema(), service_schema("Sod Installation in Atlanta, GA","Old lawn removal, grading, soil preparation and new sod installation for homes in metro Atlanta.",area,"/sod-installation/"), faq_schema(faqs), crumb_schema(crumbs)]
    rows = "".join(f'<tr><th scope="row"><a href="/sod-installation/{g["slug"]}/">{g["name"]}</a></th><td>{e(dict(g["facts"])["Sun needs"])}</td><td>{e(dict(g["facts"]).get("Foot traffic","Moderate"))}</td><td>{e(dict(g["facts"])["Season type"])}</td></tr>' for g in GRASSES)
    cards = "".join(f'''<article class="card">{img(g["img"],g["alt"],sizes="(max-width:600px) 100vw, 33vw")}<div class="card-body"><h3>{g["full"]}</h3><p>{e(first(g["lead"]))}</p><a class="more" href="/sod-installation/{g["slug"]}/">{g["name"]} sod details →</a></div></article>''' for g in GRASSES)
    body = head("Sod Installation Services in Atlanta, GA | Southern Sod","Complete sod installation in metro Atlanta: old turf removal, grading, soil prep, fresh sod and a watering plan. Compare grass types and get a free quote.","/sod-installation/",schemas,preload="sod-roll-install") + header("/sod-installation/") + page_hero("Sod Installation in Atlanta, GA","Old lawn out, soil prepped, fresh sod down, usually in a day or two.","sod-roll-install","Installer laying a roll of fresh sod on prepared soil",crumbs) + f'''
<main id="main">
<section class="bg-pattern"><div class="container content-grid">
<div class="prose">
<h2>What is sod installation?</h2>
<p>Sod installation is the process of putting down mature, farm-grown turf so you have a full, green lawn in a day or two instead of waiting seasons for seed. At Southern Sod that includes removing the old lawn, grading and preparing Georgia clay, laying fresh sod tight and watering it so it can root.</p>
<p>New sod fails for predictable reasons: it's laid over old grass, on hard clay, with gaps between pieces, or without enough water in the first couple of weeks. Our process is built to avoid all of them.</p>
<ul>
<li><strong>On-site consultation.</strong> We measure the area, look at sun and shade through the day, check drainage and talk about how you use the yard.</li>
<li><strong>Old lawn and weed removal.</strong> We strip existing turf and weeds instead of laying over them.</li>
<li><strong>Grading and soil prep.</strong> We loosen compacted red clay, add amendments where your soil needs them and grade so water drains away from your home.</li>
<li><strong>Fresh-cut sod from regional growers.</strong> We schedule deliveries so sod goes down the day it arrives.</li>
<li><strong>Tight, professional installation.</strong> Staggered seams, clean cuts around beds and hardscape, and rolling for soil contact.</li>
<li><strong>First watering and a care plan.</strong> We water it in and leave written instructions for watering, first mow and first feeding.</li>
</ul>

<h2>Who is sod installation for?</h2>
<p>We install sod for Atlanta-area homeowners, builders and property managers who want a finished lawn without waiting on seed.</p>
<ul>
<li><strong>Homeowners</strong> replacing a worn-out, weedy or patchy lawn, or finishing a yard after a pool, patio or addition.</li>
<li><strong>Home builders and remodelers</strong> who need a real lawn at closing, not seed and straw on thin topsoil.</li>
<li><strong>Property managers</strong> refreshing rental or common-area turf.</li>
</ul>
<p>If a spot is too shady for any sod, we'll tell you that on the visit instead of selling you grass that won't last.</p>

<h2>How does sod installation pricing work?</h2>
<p>{e(PRICING_P)}</p>

<h2>How long does sod installation take?</h2>
<p>{e(TIMELINE_P)}</p>
{steps_html()}

<h2>What happens next?</h2>
<p>{e(NEXT_P)}</p>

<h2 id="grass-types">Which sod types do you install around Atlanta?</h2>
<p>Most lawn decisions in Georgia come down to sunlight. Here's a quick comparison. Each grass has its own page with more detail.</p>
<div class="table-wrap"><table class="facts compare"><thead><tr><th scope="col">Grass</th><th scope="col">Sun</th><th scope="col">Foot traffic</th><th scope="col">Season</th></tr></thead><tbody>{rows}</tbody></table></div>
</div>
<aside class="sidebar">
<div class="side-box"><h2>Request a Free Quote</h2><p>We'll measure, recommend a grass and give you a clear, itemized price.</p><a class="btn" href="/contact/">Request a Quote</a><p style="margin:12px 0 0"><a href="tel:{PHONE_TEL}">{PHONE}</a></p></div>
<div class="side-box"><h2>Sod Types</h2><ul>{"".join(f'<li><a href="/sod-installation/{g["slug"]}/">{g["full"]}</a></li>' for g in GRASSES)}</ul></div>
<div class="side-box"><h2>Also offered</h2><ul><li><a href="/mulch-installation/">Mulch Installation</a></li><li><a href="/pine-straw-installation/">Pine Straw Installation</a></li></ul><p style="margin:12px 0 0">Figured by the cubic yard and by the bale. Usually added to a sod quote.</p></div>
<div class="side-box"><h2>Service Areas</h2><ul>{"".join(f'<li><a href="/service-areas/{c["slug"]}/">{c["name"]}</a></li>' for c in CITIES)}</ul></div>
</aside>
</div></section>
<section class="bg-cream"><div class="container"><h2 class="center">Explore <strong>Grass Types</strong></h2><div class="cols-3" style="margin-top:28px">{cards}</div>{also_offered()}</div></section>
{cta_band()}
<section class="bg-pattern"><div class="container narrow" style="margin:0 auto">{faq_block(faqs,"Sod Installation FAQ")}</div></section>
</main>''' + footer()
    write("/sod-installation/", body, "0.9")

def build_audience_pages():
    """Dedicated Services pages. Copy restates the existing site; it does not add new claims."""
    grasses = "".join(f'<li><a href="/sod-installation/{g["slug"]}/">{g["full"]}</a></li>' for g in GRASSES)
    areas = "".join(f'<li><a href="/service-areas/{c["slug"]}/">{c["name"]}</a></li>' for c in CITIES)
    cards = "".join(f'''<article class="card">{img(g["img"],g["alt"],sizes="(max-width:600px) 100vw, 33vw")}<div class="card-body"><h3>{g["full"]}</h3><p>{e(first(g["lead"]))}</p><a class="more" href="/sod-installation/{g["slug"]}/">{g["name"]} sod details →</a></div></article>''' for g in GRASSES)
    pages = [
        dict(
            path="/sod-installation/residential/",
            crumb="Residential Sod Installation",
            title="Residential Sod Installation in Atlanta, GA | Southern Sod",
            desc="Residential sod installation for Atlanta-area homeowners: old lawn removal, soil prep, and a grass matched to your sun and how you use the yard. Free quotes.",
            h1="Residential Sod Installation",
            sub="A finished lawn for the yard you already live with, from the old turf out to the first watering.",
            img="front-yard-lawn",
            alt="Green front lawn in front of a suburban home",
            service="Residential sod installation in metro Atlanta: old lawn removal, grading, soil prep and new sod for homeowners.",
            faqs=[
                GENERAL_FAQS[3],
                GENERAL_FAQS[0],
                GENERAL_FAQS[6],
                GENERAL_FAQS[4],
                ("Can you replace part of my yard?", "Yes. Typical residential jobs include full lawn replacements and partial ones, such as a front-yard makeover or a backyard finished after a pool, patio or addition."),
            ],
            body=f'''<h2>What is residential sod installation?</h2>
<p>Residential sod installation is a new lawn for a home you already live in. Southern Sod removes the old lawn, grades and prepares Georgia clay, lays fresh sod tight and waters it in, so you have a full lawn in a day or two instead of waiting on seed.</p>
<p>Homeowners come to us for full lawn replacements, front-yard makeovers, backyard renovations after pools or patios, and patchy lawns that just never came back. We match the grass to your sun, soil and how you use the yard.</p>
<ul>
<li><strong>On-site consultation.</strong> We measure the area, look at sun and shade through the day, check drainage and talk about kids, pets and how you use the yard.</li>
<li><strong>Old lawn and weed removal.</strong> We strip existing turf and weeds instead of laying over them.</li>
<li><strong>Grading and soil prep.</strong> We loosen compacted red clay, add amendments where your soil needs them and grade so water drains away from your home.</li>
<li><strong>Fresh sod, laid tight.</strong> Staggered seams, clean cuts around beds and hardscape, and rolling for soil contact. Sod goes down the day it arrives.</li>
<li><strong>First watering and a care plan.</strong> We water it in and leave written instructions for watering, the first mow and the first feeding.</li>
</ul>
<p>If a spot is too shady for any sod, we'll tell you that on the visit instead of selling you grass that won't last.</p>

<h2>Who is residential sod installation for?</h2>
<p>This page is for Atlanta-area homeowners who want a finished lawn without waiting on seed. Builders and remodelers who need a lawn at closing can read about <a href="/sod-installation/new-construction-and-builder/">new construction and builder sod installation</a>.</p>
<ul>
<li><strong>Worn-out lawns.</strong> Patchy, weedy grass that never filled back in.</li>
<li><strong>Front-yard makeovers.</strong> The part of the house people see from the street.</li>
<li><strong>After a pool, patio or addition.</strong> The ground left bare or compacted when the other work is done.</li>
</ul>

<h2>How does pricing work for a home lawn?</h2>
<p>{e(PRICING_P)}</p>

<h2>How long does a residential install take?</h2>
<p>{e(TIMELINE_P)}</p>
{steps_html()}

<h2>What happens next?</h2>
<p>{e(NEXT_P)}</p>

<h2>Which grass fits a home yard?</h2>
<p>Most lawn decisions come down to sunlight and how the yard is used. Each grass has its own page with more detail.</p>''',
        ),
        dict(
            path="/sod-installation/new-construction-and-builder/",
            crumb="New Construction and Builder Sod Installation",
            title="New Construction and Builder Sod Installation in Atlanta | Southern Sod",
            desc="Sod installation for Atlanta-area home builders and remodelers: debris cleared, thin topsoil amended, and a real lawn at closing instead of seed and straw. Free quotes.",
            h1="New Construction and Builder Sod Installation",
            sub="A real lawn at closing, on soil that was prepared, not seed and straw over thin topsoil.",
            img="sod-roll-install",
            alt="Installer laying a roll of fresh sod on prepared soil",
            service="New construction and builder sod installation in metro Atlanta: debris removal, regrading, soil prep and new sod for home builders and remodelers.",
            faqs=[
                GENERAL_FAQS[2],
                GENERAL_FAQS[0],
                GENERAL_FAQS[1],
                ("Can you work around a closing date?", "We lay sod on your schedule. Fresh-cut sod goes down the day it arrives, after debris is cleared and the soil is prepped."),
                ("Do you fix builder-grade soil before laying sod?", "Yes. New-construction yards often have construction debris and thin topsoil over compacted fill. We clear the debris, regrade and amend that soil before the sod goes down."),
            ],
            body=f'''<h2>What is new construction and builder sod installation?</h2>
<p>This is sod installation for home builders and remodelers who need a real lawn at closing, not seed and straw on thin topsoil. Southern Sod clears construction debris, regrades, amends thin topsoil and lays fresh sod tight so the yard is finished when the house is.</p>
<p>A builder-grade lawn sometimes goes down on compacted fill with almost no topsoil. We strip that approach: debris out, grade corrected, soil amended, then sod the day it arrives.</p>
<ul>
<li><strong>Scheduled with your build.</strong> We lay sod on your schedule, and we schedule delivery so the sod goes down the day it arrives.</li>
<li><strong>Construction debris removed.</strong> Scrap, stone and packed fill come out before any grass goes down.</li>
<li><strong>Regrade and soil prep.</strong> We loosen compacted fill, add amendments where the soil needs them and grade so water drains away from the house.</li>
<li><strong>A finished lawn, not seed and straw.</strong> Staggered seams, clean cuts around walks and beds, and rolling for soil contact.</li>
<li><strong>A care plan for the handoff.</strong> We water it in and leave written watering and first-mow instructions the new owner can follow.</li>
</ul>

<h2>Who is this for?</h2>
<p>Home builders and remodelers across metro Atlanta. Homeowners replacing an existing lawn can read about <a href="/sod-installation/residential/">residential sod installation</a>.</p>
<ul>
<li><strong>New homes at closing.</strong> A full lawn in place, instead of seed and straw.</li>
<li><strong>Remodels and additions.</strong> The yard torn up by the build, put back as sod once the heavy work is done.</li>
<li><strong>Thin topsoil over fill.</strong> Ground that was graded for the house but never prepared for roots.</li>
</ul>

<h2>How does pricing work on a build?</h2>
<p>{e(PRICING_P)}</p>

<h2>How long does a new-construction install take?</h2>
<p>{e(TIMELINE_P)}</p>
{steps_html()}

<h2>What happens next?</h2>
<p>{e(NEXT_P)}</p>

<h2>Which grass fits a new lawn?</h2>
<p>Sun, shade and how the yard will be used still decide the grass. Each type has its own page.</p>''',
        ),
    ]
    for spec in pages:
        path = spec["path"]
        crumbs = [("Home","/"),("Sod Installation","/sod-installation/"),(spec["crumb"], path)]
        area = [{"@type":"City","name":c["name"]+", GA"} for c in CITIES]
        schemas = [business_schema(), service_schema(spec["h1"], spec["service"], area, path), faq_schema(spec["faqs"]), crumb_schema(crumbs)]
        # Do not mark Services or its dropdown item as the current page on these two pages.
        body = head(spec["title"], spec["desc"], path, schemas, preload=spec["img"]) + header("") + page_hero(spec["h1"], spec["sub"], spec["img"], spec["alt"], crumbs) + f'''
<main id="main">
<section class="bg-pattern"><div class="container content-grid">
<div class="prose">
{spec["body"]}
</div>
<aside class="sidebar">
<div class="side-box"><h2>Request a Free Quote</h2><p>We'll measure, recommend a grass and give you a clear, itemized price.</p><a class="btn" href="/contact/">Request a Quote</a><p style="margin:12px 0 0"><a href="tel:{PHONE_TEL}">{PHONE}</a></p></div>
<div class="side-box"><h2>Sod Types</h2><ul>{grasses}</ul></div>
<div class="side-box"><h2>Service Areas</h2><ul>{areas}</ul></div>
</aside>
</div></section>
<section class="bg-cream"><div class="container"><h2 class="center">Explore <strong>Grass Types</strong></h2><div class="cols-3" style="margin-top:28px">{cards}</div></div></section>
{cta_band()}
<section class="bg-pattern"><div class="container narrow" style="margin:0 auto">{faq_block(spec["faqs"], spec["crumb"] + " FAQ")}</div></section>
</main>''' + footer()
        write(path, body, "0.8")

def build_bed(s):
    path = s["path"]
    crumbs = [("Home","/"),(s["nav"],path)]
    faqs = s["faqs"]
    area = [{"@type":"City","name":c["name"]+", GA"} for c in CITIES]
    schemas = [business_schema(), service_schema(s["h1"], s["desc"], area, path, s["service_type"]), faq_schema(faqs), crumb_schema(crumbs)]
    included = "".join(f'<li><strong>{e(t)}.</strong> {e(d)}</li>' for t,d in s["included"])
    grass_links = ", ".join(f'<a href="/sod-installation/{g["slug"]}/">{e(g["full"])}</a>' for g in GRASSES)
    city_links = ", ".join(f'<a href="/service-areas/{c["slug"]}/">{e(c["name"])}</a>' for c in CITIES)
    other = next(o for o in BED_SERVICES if o["path"] != path)
    grass_side = "".join(f'<li><a href="/sod-installation/{g["slug"]}/">{g["full"]}</a></li>' for g in GRASSES)
    city_side = "".join(f'<li><a href="/service-areas/{c["slug"]}/">{c["name"]}</a></li>' for c in CITIES)
    body = head(s["title"], s["desc"], path, schemas, preload=s["img"]) + header(path) + page_hero(s["h1"], s["hero"], s["img"], s["alt"], crumbs) + f'''
<main id="main">
<section class="bg-pattern"><div class="container content-grid">
<div class="prose">
<h2>What is {e(s["name"])} installation?</h2>
<p>{e(s["answer"])}</p>

<h2>What's included</h2>
<ul>{included}</ul>

<h2>How does {e(s["name"])} installation work?</h2>
<p>{e(s["process_lead"])}</p>
{steps_html("h3", s["steps"])}

<h2>How are coverage and pricing figured?</h2>
<p>{e(s["pricing"])}</p>

<h2>When is the right time of year?</h2>
<p>{e(s["timing"])}</p>

<h2>Why bundle it with a sod installation?</h2>
<p>{e(s["bundle"])}</p>
<p>Sod stays the primary service. See how <a href="/sod-installation/">sod installation</a> works and compare {grass_links}. We serve <a href="/service-areas/">metro Atlanta</a>, including {city_links}. <a href="/contact/">Request a quote</a> to add {e(s["name"])} to a lawn project, or read about <a href="{other["path"]}">{e(other["nav"]).lower()}</a>.</p>
</div>
<aside class="sidebar">
<div class="side-box"><h2>Request a Free Quote</h2><p>We'll look at the beds and the lawn, then send one itemized quote. No published price list.</p><a class="btn" href="/contact/">Request a Quote</a><p style="margin:12px 0 0"><a href="tel:{PHONE_TEL}">{PHONE}</a></p></div>
<div class="side-box"><h2>Sod Installation</h2><ul><li><a href="/sod-installation/">Sod installation process</a></li>{grass_side}</ul></div>
<div class="side-box"><h2>Also offered</h2><ul><li><a href="{other["path"]}">{e(other["nav"])}</a></li></ul></div>
<div class="side-box"><h2>Service Areas</h2><ul>{city_side}</ul></div>
</aside>
</div></section>
{cta_band(f'Add {e(s["cta_name"])} to Your <strong>Lawn Project</strong>?', s["cta_text"])}
<section class="bg-pattern"><div class="container narrow" style="margin:0 auto">{faq_block(faqs, f'{e(s["nav"])} FAQ')}</div></section>
</main>''' + footer()
    write(path, body, "0.7")

def build_grass(g):
    path=f'/sod-installation/{g["slug"]}/'
    crumbs=[("Home","/"),("Sod Installation","/sod-installation/"),(g["full"],path)]
    faqs=g["faqs"]
    area=[{"@type":"City","name":c["name"]+", GA"} for c in CITIES]
    schemas=[business_schema(), service_schema(g["h1"],g["desc"],area,path), faq_schema(faqs), crumb_schema(crumbs)]
    facts="".join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k,v in g["facts"])
    good="".join(f'<li>{e(x)}</li>' for x in g["good"]); watch="".join(f'<li>{e(x)}</li>' for x in g["watch"])
    secs="".join(f'<h2>{e(t)}</h2><p>{e(p)}</p>' for t,p in g["sections"])
    others="".join(f'<li><a href="/sod-installation/{o["slug"]}/">{o["full"]}</a></li>' for o in GRASSES if o is not g)
    cities="".join(f'<a href="/service-areas/{c["slug"]}/">{c["name"]}</a>' + (", " if i < len(CITIES)-1 else "") for i,c in enumerate(CITIES))
    gname = g["name"]
    gshown = g["name"] if g["name"]=="St. Augustine" else g["name"].lower()
    body = head(g["title"],g["desc"],path,schemas,preload=g["img"]) + header("/sod-installation/") + page_hero(g["h1"],f'{e(g["full"])}: what it\'s good at, where it struggles and how we install it.',g["img"],g["alt"],crumbs) + f'''
<main id="main">
<section class="bg-pattern"><div class="container content-grid">
<div class="prose">
<h2>What is {e(gname)} sod?</h2>
<p style="font-size:1.12rem">{e(g["lead"])}</p>
<table class="facts">{facts}</table>
<p class="form-note">General guidance for the Atlanta area. Exact performance varies by variety, site and care. We'll confirm what fits your yard on site.</p>

<h2>Who is {e(gname)} sod for?</h2>
<p>{e(gname)} sod is a good fit when these conditions describe your yard:</p>
<ul>{good}</ul>

<h2>What should I know before choosing {e(gname)}?</h2>
<ul>{watch}</ul>
{secs}

<h2>How does {e(gname)} sod installation pricing work?</h2>
<p>{e(PRICING_P)} Grass type is one of those factors, so a {e(gshown)} lawn is priced as part of a full, itemized job quote rather than a standalone per-roll number.</p>

<h2>How long does a {e(gname)} sod install take?</h2>
<p>{e(TIMELINE_P)}</p>

<h2>What happens next if I choose {e(gname)}?</h2>
<p>{e(NEXT_P)}</p>
<p>We install {e(gshown)} sod throughout metro Atlanta, including {cities}. Every install follows our <a href="/sod-installation/">full prep-and-install process</a>.</p>
{faq_block(faqs,f"{e(gname)} Sod FAQ")}
</div>
<aside class="sidebar">
<div class="side-box"><h2>Free {e(gname)} Sod Quote</h2><p>Not sure it's the right grass? We'll check your sun and soil on site.</p><a class="btn" href="/contact/">Request a Quote</a></div>
<div class="side-box"><h2>Other Sod Types</h2><ul>{others}</ul></div>
</aside>
</div></section>
{cta_band(f"Thinking About <strong>{e(gname)}</strong>?")}
</main>''' + footer()
    write(path, body, "0.8")

# --------------------------- SERVICE AREAS ---------------------------
def build_areas_hub():
    crumbs=[("Home","/"),("Service Areas","/service-areas/")]
    faqs=[GENERAL_FAQS[8],("Do you charge more to travel to the suburbs?","Travel needs are part of each custom quote. Call or request a quote and we'll tell you up front whether your address is in our regular service area.")]
    schemas=[business_schema(),faq_schema(faqs),crumb_schema(crumbs)]
    cards="".join(f'''<article class="card">{img(c["img"],c["alt"],sizes="(max-width:600px) 100vw, 33vw")}<div class="card-body"><h2 style="font-size:1.35rem">Sod Installation in {c["name"]}</h2><p>{e(first(c["intro"][0]))}</p><a class="more" href="/service-areas/{c["slug"]}/">{c["name"]} sod installation →</a></div></article>''' for c in CITIES)
    body = head("Sod Installation Service Areas | Atlanta Metro | Southern Sod","Southern Sod installs sod in Atlanta, Marietta, Alpharetta, Roswell, Sandy Springs, Decatur, Smyrna and Johns Creek. Find your area and get a free quote.","/service-areas/",schemas,preload="hero-atlanta-lawn") + header("/service-areas/") + page_hero("Sod Installation Across Metro Atlanta","Local crews, local grass choices, and lawns built for each community's soil, slopes and shade.","hero-atlanta-lawn","Aerial view of homes and green lawns in a metro Atlanta suburb",crumbs) + f'''
<main id="main">
<section class="bg-pattern"><div class="container"><div class="cols-3">{cards}</div>
<p class="center" style="margin-top:36px">Don't see your city? We may still serve you. <a href="/contact/">Ask about your address</a>.</p></div></section>
{cta_band()}
<section class="bg-cream"><div class="container narrow" style="margin:0 auto">{faq_block(faqs,"Service Area Questions")}</div></section>
</main>''' + footer()
    write("/service-areas/", body, "0.9")

def build_city(c):
    path=f'/service-areas/{c["slug"]}/'
    crumbs=[("Home","/"),("Service Areas","/service-areas/"),(c["name"],path)]
    faqs=c["faqs"]+[GENERAL_FAQS[1]]
    schemas=[business_schema(), service_schema(f'Sod Installation in {c["name"]}, GA',c["desc"],{"@type":"City","name":c["name"]+", GA"},path), faq_schema(faqs), crumb_schema(crumbs)]
    intro="".join(f'<p>{e(p)}</p>' for p in c["intro"])
    local="".join(f'<h3>{e(t)}</h3><p>{e(p)}</p>' for t,p in c["local"])
    hoods="".join(f'<li>{e(h)}</li>' for h in c["hoods"])
    nearby="".join(f'<li><a href="/service-areas/{o["slug"]}/">Sod Installation {o["name"]}</a></li>' for o in CITIES if o is not c)
    gl="".join(f'<li><a href="/sod-installation/{g["slug"]}/">{g["full"]}</a></li>' for g in GRASSES)
    body = head(c["title"],c["desc"],path,schemas,preload=c["img"]) + header("/service-areas/") + page_hero(c["h1"],f'Fresh sod and proper soil prep for {e(c["name"])} homes in {e(c["county"])}.',c["img"],c["alt"],crumbs) + f'''
<main id="main">
<section class="bg-pattern"><div class="container content-grid">
<div class="prose">
<h2>What is sod installation in {e(c["name"])}?</h2>
{intro}

<h2>Who do you install sod for in {e(c["name"])}?</h2>
<p>We install new lawns for {e(c["name"])} homeowners, home builders and remodelers, and property managers. Typical jobs include full lawn replacements, finishing a yard after a pool or patio, and new-construction lawns that need real soil prep, not just seed and straw.</p>

<h2>What makes {e(c["name"])} lawns different?</h2>
{local}

<h2>Which sod is best for {e(c["name"])} yards?</h2>
<p>{e(c["grass"])} Learn more about <a href="/sod-installation/zoysia-sod/">zoysia</a>, <a href="/sod-installation/bermuda-sod/">Bermuda</a> and <a href="/sod-installation/fescue-sod/">tall fescue</a>.</p>

<h2>How does sod installation pricing work in {e(c["name"])}?</h2>
<p>{e(PRICING_P)} Travel within our regular {e(c["name"])} service area is part of the custom quote; we'll tell you up front if an address sits outside it.</p>

<h2>How long does sod installation take in {e(c["name"])}?</h2>
<p>{e(TIMELINE_P)}</p>
{steps_html()}

<h2>What happens next?</h2>
<p>{e(NEXT_P)}</p>

<h2>Which areas of {e(c["name"])} do you serve?</h2>
<ul>{hoods}</ul>
<p>Not sure if we cover your street? <a href="/contact/">Send us your address</a> and we'll confirm.</p>
{faq_block(faqs,f"{e(c['name'])} Sod Installation FAQ")}
</div>
<aside class="sidebar">
<div class="side-box"><h2>Free Quote in {e(c["name"])}</h2><p>We'll visit, measure and recommend the right sod for your yard.</p><a class="btn" href="/contact/">Request a Quote</a><p style="margin:12px 0 0"><a href="tel:{PHONE_TEL}">{PHONE}</a></p></div>
<div class="side-box"><h2>Sod Types</h2><ul>{gl}</ul></div>
<div class="side-box"><h2>Nearby Areas</h2><ul>{nearby}</ul></div>
</aside>
</div></section>
{cta_band(f"Get a New Lawn in <strong>{e(c['name'])}</strong>")}
</main>''' + footer()
    write(path, body, "0.8")

# --------------------------- ABOUT / FAQ / CONTACT ---------------------------
def build_about():
    crumbs=[("Home","/"),("About","/about/")]
    faqs=[("What does Southern Sod do?","Southern Sod is a sod installation company. We remove old lawns, prepare and grade the soil, and install new Bermuda, zoysia, St. Augustine, centipede and tall fescue sod for homes and new construction around Atlanta. Mulch and pine straw are secondary services, usually done with a sod project."),
          ("What areas do you serve?","Atlanta, Marietta, Alpharetta, Roswell, Sandy Springs, Decatur, Smyrna and Johns Creek, plus nearby communities. Ask us about your address."),
          ("How do estimates work?","Request a quote online or by phone. We schedule a free on-site visit to measure, check sun, soil and drainage, and then send a clear, itemized price."),
          ("Who owns Southern Sod?","Southern Sod is owned and run by Cameron Turley. [Placeholder: confirm how you want the owner listed.]"),
          ("Are you licensed and insured?","[Placeholder: answer only with your real licensing and insurance details. Delete this question until you can.]")]
    schemas=[business_schema(), person_schema(), faq_schema(faqs[:3]), crumb_schema(crumbs), {"@context":"https://schema.org","@type":"AboutPage","name":"About Southern Sod","url":url("/about/"),"about":{"@id":url("/#business")}, "mainEntity":{"@id":url("/about/#cameron-turley")}}]
    services="".join(f'<h3><a href="/sod-installation/{g["slug"]}/">{g["full"]} Installation</a></h3><p>{e(" ".join(first(x) for x in sentences(g["lead"])[:2]))}</p>' for g in GRASSES)
    areas=", ".join(f'<a href="/service-areas/{c["slug"]}/">{c["name"]}</a>' for c in CITIES)
    ph=lambda t:f'<span class="placeholder">[{t}]</span>'
    facts=[("Company name","Southern Sod"),("What we do","Sod installation: old lawn removal, grading, soil prep and new sod. Mulch and pine straw are also available with a lawn project."),("Founder / owner","Cameron Turley"),("Founded",ph("Year founded")),("Based in","Atlanta, GA (service-area business)"),("Service areas",areas),
           ("Grass types",", ".join(f'<a href="/sod-installation/{g["slug"]}/">{g["name"]}</a>' for g in GRASSES)),("Who we work with","Homeowners, home builders and remodelers, property managers"),
           ("Hours",e(HOURS)),("Estimates","Free on-site quotes"),("Licenses &amp; insurance",ph("Add real details or remove this row")),("Warranty",ph("Add your real workmanship/sod guarantee or remove")),
           ("Financing",ph("Add if offered, or remove")),("Phone",f'<a href="tel:{PHONE_TEL}">{PHONE}</a>'),("Email",f'<a href="mailto:{EMAIL}">{EMAIL}</a>'),("Website",f'<a href="{SITE}/">{SITE.replace("https://","")}</a>'),("Social profiles",ph("Add Google Business Profile, Facebook, Instagram links"))]
    ftable="".join(f'<tr><th scope="row">{k}</th><td>{v}</td></tr>' for k,v in facts)
    body = head("About Southern Sod | Atlanta Sod Installation Company","Southern Sod is an Atlanta sod installation company owned by Cameron Turley. What we do, where we work, how hiring us works and key company facts.","/about/",schemas,preload="front-yard-lawn") + header("/about/") + page_hero("About Southern Sod","Southern Sod is a sod installation company serving homeowners and builders throughout Atlanta and the surrounding suburbs.","front-yard-lawn","Well-kept green front lawn in front of a suburban home",crumbs) + f'''
<main id="main">
<section class="bg-pattern"><div class="container content-grid">
<div class="prose">
<p style="font-size:1.15rem"><strong>Southern Sod installs new sod lawns for homes and new construction in Atlanta, Marietta, Alpharetta, Roswell, Sandy Springs, Decatur, Smyrna and Johns Creek.</strong> The main job is getting a new lawn into the ground the right way, from old-turf removal and soil prep to the first watering. <a href="/mulch-installation/">Mulch</a> and <a href="/pine-straw-installation/">pine straw</a> are available when the beds should be finished at the same time.</p>

<h2>What We Do</h2>
<p>Every job starts with our <a href="/sod-installation/">full sod installation process</a>: measure and plan, clear and prep, lay fresh sod, water and root. We install the grasses that do well in metro Atlanta:</p>
{services}
<p>Bed work, usually on the same visit as the lawn: <a href="/mulch-installation/">mulch installation</a> (figured by the cubic yard) and <a href="/pine-straw-installation/">pine straw installation</a> (figured by the bale).</p>

<h2>What Makes Us Different</h2>
<ul>
<li><strong>Sod is the job.</strong> We're not a mowing company that sometimes lays grass. Prep and installation are the whole lawn job. When the beds need it, we also install <a href="/mulch-installation/">mulch</a> and <a href="/pine-straw-installation/">pine straw</a>, usually on the same visit.</li>
<li><strong>Old lawn removed, every time.</strong> We don't lay sod over existing grass and weeds.</li>
<li><strong>Grass picked for your light.</strong> We check sun and shade on site and will recommend fescue or zoysia over Bermuda when the yard calls for it, even when it's not the bigger ticket.</li>
<li><strong>Written aftercare.</strong> Every install comes with a watering and first-mow plan.</li>
<li>{ph("Add real differentiators as they become true: response time, guarantee length, crew size, years in business, certifications")}</li>
</ul>

<h2>Who We Work With</h2>
<ul><li><strong>Homeowners</strong> replacing a worn-out lawn or finishing a backyard project</li><li><strong>Home builders and remodelers</strong> who need a finished lawn at closing</li><li><strong>Property managers</strong> refreshing rental or common-area turf</li></ul>

<h2 id="cameron-turley">Who is behind Southern Sod?</h2>
<div class="bio">
  <div class="bio-photo" role="img" aria-label="Photo of Cameron Turley, placeholder">{ph("Add a real photo of Cameron Turley")}</div>
  <div>
    <h3>Cameron Turley</h3>
    <p>Southern Sod is owned and run by <strong>Cameron Turley</strong>. {ph("Add a short bio: why you started Southern Sod, your background, and links to your LinkedIn, Facebook or Instagram. Do not invent credentials.")}</p>
    <ul class="bio-meta">
      <li><strong>Role:</strong> Owner</li>
      <li><strong>Based in:</strong> Atlanta, GA</li>
      <li><strong>Credentials / licenses:</strong> {ph("Add real licenses, insurance or certifications, or remove this line")}</li>
      <li><strong>Education / associations:</strong> {ph("Add only if true, or remove this line")}</li>
    </ul>
  </div>
</div>

<h2>What Happens When You Hire Us</h2>
<ol>
<li><strong>You reach out</strong> by <a href="/contact/">quote form</a> or phone at <a href="tel:{PHONE_TEL}">{PHONE}</a>. {ph("Who answers and how fast you respond")}</li>
<li><strong>Free on-site visit.</strong> We measure, look at sun, soil, slope and drainage, and talk through grass options.</li>
<li><strong>Clear, itemized quote</strong> covering removal, prep, sod, delivery and installation.</li>
<li><strong>Install day.</strong> Most yards are prepped and laid in one to two days, with sod delivered the day it goes down.</li>
<li><strong>Aftercare.</strong> We water it in, leave written care instructions and are a call away if something looks off. {ph("Add your follow-up visit or guarantee terms if offered")}</li>
</ol>

<h2>Southern Sod Key Facts</h2>
<div class="table-wrap"><table class="facts">{ftable}</table></div>

{faq_block(faqs,"Questions About Southern Sod")}
</div>
<aside class="sidebar">
<div class="side-box"><h2>Request a Free Quote</h2><p>We'll measure, recommend a grass and send a clear price.</p><a class="btn" href="/contact/">Request a Quote</a></div>
<div class="side-box"><h2>Service Areas</h2><ul>{"".join(f'<li><a href="/service-areas/{c["slug"]}/">{c["name"]}</a></li>' for c in CITIES)}</ul></div>
</aside>
</div></section>
{cta_band()}
</main>''' + footer()
    write("/about/", body, "0.7")

def build_faq():
    crumbs=[("Home","/"),("FAQ","/faq/")]
    allf = GENERAL_FAQS + [q for g in GRASSES for q in g["faqs"][:1]]
    schemas=[business_schema(),faq_schema(allf),crumb_schema(crumbs)]
    grass_faq="".join(f'<details><summary>{e(q)}</summary><div><p>{e(a)} <a href="/sod-installation/{g["slug"]}/">More on {e(g["name"])} sod →</a></p></div></details>' for g in GRASSES for q,a in g["faqs"][:1])
    body = head("Sod Installation FAQ for Atlanta Homeowners | Southern Sod","Answers to common sod questions in Atlanta: cost factors, best time to install, watering new sod, first mow and choosing Bermuda, zoysia or fescue.","/faq/",schemas,preload="sprinkler-new-sod") + header("/faq/") + page_hero("Sod Installation FAQ","Straight answers about installing and caring for sod in metro Atlanta.","sprinkler-new-sod","Sprinkler watering newly laid sod",crumbs) + f'''
<main id="main">
<section class="bg-pattern"><div class="container narrow" style="margin:0 auto">
{faq_block(GENERAL_FAQS,"General Sod Questions")}
<div class="faq"><h2>Questions About Grass Types</h2>{grass_faq}</div>
<p style="margin-top:24px">Secondary services, usually booked with sod: <a href="/mulch-installation/">mulch installation</a> and <a href="/pine-straw-installation/">pine straw installation</a>.</p>
<p>Have a question we didn't cover? <a href="/contact/">Ask us directly</a> or call <a href="tel:{PHONE_TEL}">{PHONE}</a>.</p>
</div></section>
{cta_band()}
</main>''' + footer()
    write("/faq/", body, "0.7")

def build_contact():
    crumbs=[("Home","/"),("Contact","/contact/")]
    faqs=[GENERAL_FAQS[7],("How quickly will you respond to my quote request?","We aim to respond quickly during business hours to schedule your on-site visit. If it's urgent, give us a call.")]
    schemas=[business_schema(),faq_schema(faqs),crumb_schema(crumbs),{"@context":"https://schema.org","@type":"ContactPage","name":"Request a Free Sod Installation Quote","url":url("/contact/")}]
    body = head("Free Sod Installation Quote in Atlanta | Contact Southern Sod","Request a free sod installation quote in Atlanta, Marietta, Alpharetta, Roswell, Sandy Springs, Decatur, Smyrna or Johns Creek. Call or use our quick form.","/contact/",schemas,preload="backyard-sod") + header("/contact/") + page_hero("Get a Free Sod Installation Quote","Tell us about your yard and we'll schedule a free on-site estimate.","backyard-sod","Freshly installed green lawn in a residential backyard",crumbs) + f'''
<main id="main">
<section class="bg-cream border-tan"><div class="container content-grid">
<div>{quote_form(2,"Request Your Free Quote")}</div>
<aside class="sidebar">
<div class="side-box"><h2>Call or Email</h2><p><strong>Phone:</strong> <a href="tel:{PHONE_TEL}">{PHONE}</a><br><strong>Email:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a><br><strong>Hours:</strong> {HOURS}</p></div>
<div class="side-box"><h2>What Happens Next</h2><ol style="padding-left:1.2em;margin:0"><li>We reach out to schedule a visit.</li><li>We measure and check sun, soil and drainage.</li><li>You get a clear, itemized quote.</li></ol></div>
<div class="side-box"><h2>Areas We Serve</h2><ul>{"".join(f'<li><a href="/service-areas/{c["slug"]}/">{c["name"]}</a></li>' for c in CITIES)}</ul></div>
</aside>
</div></section>
<section class="bg-pattern"><div class="container narrow" style="margin:0 auto">{faq_block(faqs,"Quote Questions")}</div></section>
</main>''' + footer()
    write("/contact/", body, "0.9")

def build_thanks():
    body = head("Thank You | Southern Sod","Thanks for contacting Southern Sod. We'll be in touch soon about your free sod installation quote.","/thank-you/",[business_schema()],noindex=True) + header("") + f'''
<main id="main"><section class="bg-cream" style="min-height:50vh"><div class="container narrow center" style="margin:0 auto">
<h1>Thanks! We Got Your Request.</h1><p>We'll reach out soon to schedule your free on-site quote. Need us sooner? Call <a href="tel:{PHONE_TEL}">{PHONE}</a>.</p>
<p><a class="btn" href="/">Back to Home</a> <a class="btn btn-dark" href="/sod-installation/">Explore Sod Types</a></p></div></section></main>''' + footer()
    write("/thank-you/", body, index=False)
    nf = head("Page Not Found | Southern Sod","The page you're looking for couldn't be found.","/404.html",[business_schema()],noindex=True) + header("") + '''
<main id="main"><section class="bg-cream" style="min-height:50vh"><div class="container narrow center" style="margin:0 auto">
<h1>Page Not Found</h1><p>That page doesn't exist, but your new lawn can.</p><p><a class="btn" href="/">Home</a> <a class="btn btn-dark" href="/contact/">Request a Free Quote</a></p></div></section></main>''' + footer()
    write("/404.html", nf, index=False)

def build_meta():
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f'  <url><loc>{url(p)}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n' for p,pr in PAGES) + '</urlset>\n'
    open(os.path.join(ROOT,"sitemap.xml"),"w").write(sm)
    bots = ["Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Google-Extended"]
    if PREVIEW:
        # Preview only. Disallow the whole host path this file is asked about.
        groups = ["User-agent: *", "Disallow: /", ""]
    else:
        groups = ["User-agent: *", "Allow: /", "Disallow: /thank-you/", ""]
        for bot in bots:
            groups += [f"User-agent: {bot}", "Allow: /", "Disallow: /thank-you/", ""]
        groups += [f"Sitemap: {url('/sitemap.xml')}", ""]
    open(os.path.join(ROOT,"robots.txt"),"w").write("\n".join(groups) + "\n")
    lines = [
        "# Southern Sod",
        "",
        "Southern Sod is a sod installation company serving Atlanta, GA and surrounding suburbs. We remove old lawns, prepare and grade the soil, and install Bermuda, zoysia, St. Augustine, centipede and tall fescue sod. Mulch installation and pine straw installation are secondary services, usually bundled with a sod job.",
        "",
        f"Contact: {PHONE} | {EMAIL}",
        "",
        "## Key pages",
        "",
        f"- [{url('/')}] {url('/')}: Homepage for Southern Sod. Sod installation for Atlanta-area homes and new construction.",
        f"- [Sod installation services]({url('/sod-installation/')}): What sod installation is, who it is for, how pricing works, how long it takes and what happens next.",
        f"- [Residential sod installation]({url('/sod-installation/residential/')}): Sod installation for Atlanta-area homeowners replacing or finishing an existing yard.",
        f"- [New construction and builder sod installation]({url('/sod-installation/new-construction-and-builder/')}): Sod installation for home builders and remodelers who need a lawn at closing.",
    ]
    for g in GRASSES:
        lines.append(f"- [{g['full']} installation]({url('/sod-installation/'+g['slug']+'/')}): {first(g['lead'])}")
    for s in BED_SERVICES:
        lines.append(f"- [{s['nav']}]({url(s['path'])}): Secondary service. {s['llms']}")
    lines.append(f"- [Service areas]({url('/service-areas/')}): Metro Atlanta cities where Southern Sod installs sod.")
    for c in CITIES:
        lines.append(f"- [Sod installation in {c['name']}]({url('/service-areas/'+c['slug']+'/')}): Local sod installation for {c['name']}, GA, including grass advice and how hiring works.")
    lines += [
        f"- [About Southern Sod]({url('/about/')}): Who we are, who we work with, and a bio for owner Cameron Turley.",
        f"- [Sod installation FAQ]({url('/faq/')}): Common questions about cost factors, timing, watering and grass types.",
        f"- [Free quote]({url('/contact/')}): Request a free on-site sod installation quote in Atlanta and nearby suburbs.",
        "",
    ]
    # Fix homepage line to use markdown like the others
    lines[8] = f"- [Sod installation in Atlanta]({url('/')}): Homepage for Southern Sod. Sod installation for Atlanta-area homes and new construction."
    open(os.path.join(ROOT,"llms.txt"),"w",encoding="utf-8").write("\n".join(lines))
    open(os.path.join(ROOT,"assets/img/favicon.svg"),"w").write(LOGO_SVG.replace('aria-hidden="true"','xmlns="http://www.w3.org/2000/svg"'))
    open(os.path.join(ROOT,"assets/img/logo.svg"),"w").write(LOGO_SVG.replace('aria-hidden="true"','xmlns="http://www.w3.org/2000/svg"'))


if __name__ == "__main__":
    build_home(); build_service(); build_audience_pages()
    for g in GRASSES: build_grass(g)
    for s in BED_SERVICES: build_bed(s)
    build_areas_hub()
    for c in CITIES: build_city(c)
    build_about(); build_faq(); build_contact(); build_thanks(); build_meta()
    print(f"Built {len(PAGES)} indexable pages")
