"""Build the Abhi Sales website from data.json (items, brochures) + offers.json.
python3 build.py  → index.html, b/<slug>/index.html (short brochure links with preview), o/<slug>/ (offer links)"""
import json, os, html, urllib.parse
SITE = "https://sanjeevgdb.github.io/abhisales/"
WA = "919417173298"
D = json.load(open("data.json")); O = json.load(open("offers.json"))
e = lambda s: html.escape(str(s or ""), quote=True)
def wa(text): return f"https://wa.me/{WA}?text=" + urllib.parse.quote(text)

GROUPS = [  # (key, title, test)
    ("brother-printers", "Brother printers", lambda i: i["brand"] == "Brother" and i["cat"] == "Printers"),
    ("brother-supplies", "Brother toner, drums & ink", lambda i: i["brand"] == "Brother" and i["cat"] != "Printers"),
    ("tvse", "TVS-E keyboards", lambda i: i["brand"] == "TVS-E"),
    ("pos", "POS & billing", lambda i: i["cat"] == "POS & Billing" and not i["fire"]),
    ("office", "Office machines", lambda i: i["cat"] == "Office Machines" and not i["fire"]),
    ("accessories", "Cables & accessories", lambda i: i["cat"] in ("Cables & Converters", "Networking") and not i["fire"]),
    ("clearance", "Clearance deals", lambda i: i["fire"]),
]
def card(i):
    b = f'<a class="lnk" href="b/{e(i["bro"])}/">Brochure</a>' if i.get("bro") else ""
    tag = '<span class="tag fire">Clearance</span>' if i["fire"] else ""
    return f'''<article class="card"><div class="ph"><img src="{e(i["img"])}" alt="{e(i["name"])}" loading="lazy" width="520" height="520">{tag}</div>
<div class="bd"><h3>{e(i["name"])}</h3><p class="meta">{e(i["brand"]) if i["brand"]!="Other / unbranded" else ""}</p>
<div class="acts"><a class="btn wa" href="{e(wa("Hello Abhi Sales, I want the price of: " + i["name"]))}" target="_blank" rel="noopener">Ask price</a>{b}</div></div></article>'''
sections = []; nav = []
for key, title, test in GROUPS:
    L = [i for i in D["items"] if test(i)]
    if not L: continue
    nav.append(f'<a href="#{key}">{e(title)}</a>')
    note = '<p class="sub">Limited pieces at clearance prices. WhatsApp for the rate.</p>' if key == "clearance" else ""
    sections.append(f'<section id="{key}"><h2>{e(title)} <small>{len(L)}</small></h2>{note}<div class="grid">{"".join(card(i) for i in L)}</div></section>')
def offer(o):
    return f'''<article class="offer"><a href="o/{e(o["slug"])}/"><img src="img/offers/{e(o["slug"])}.jpg" alt="{e(o["title"])}" loading="lazy" width="1080" height="1350"></a>
<div class="bd"><h3>{e(o["title"])}</h3><div class="acts"><a class="btn wa" href="{e(wa("Hello Abhi Sales, I saw your offer: " + o["title"]))}" target="_blank" rel="noopener">Enquire on WhatsApp</a></div></div></article>'''
brand_offers = [o for o in O if not o.get("fire")]; fire_offers = [o for o in O if o.get("fire")]
bro_cards = "".join(f'''<article class="card bro"><a href="b/{e(b["slug"])}/" class="ph tall"><img src="img/b/{e(b["slug"])}.jpg" alt="{e(b["brand"])} {e(b["model"])} brochure" loading="lazy"></a>
<div class="bd"><h3>{e(b["brand"])} {e(b["model"])}</h3><p class="meta">{e(b["desc"])} · PDF {b["mb"]} MB</p>
<div class="acts"><a class="btn" href="b/{e(b["slug"])}/">Open brochure</a></div></div></article>''' for b in D["brochures"])
IG = "https://www.instagram.com/abhisales.official/"; FB = "https://www.facebook.com/111514514342219"
MAP = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote("Abhi Sales, Arya Nagar, Amrik Singh Road, Bathinda")
SVG_WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.2c0-.1-.2-.2-.4-.3z"/></svg>'
SVG_IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.3" cy="6.7" r="1.2" fill="currentColor"/></svg>'
SVG_FB = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.5 21v-7.5H16l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4a21 21 0 0 0-2.3-.1c-2.3 0-3.9 1.4-3.9 4v2.2H8v3h2.5V21z"/></svg>'
CSS = open("style.css").read()
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Abhi Sales, Bathinda · Brother & TVS-E printers, toner, POS</title>
<meta name="description" content="Abhi Sales, Bathinda: Authorised Distributor of Brother and TVS-E. Printers, original toner and ink, keyboards, POS and billing machines. WhatsApp 94171-73298.">
<meta property="og:title" content="Abhi Sales, Bathinda"><meta property="og:description" content="Authorised Distributor · Brother | TVS-E · Printers, toner, ink, keyboards, POS">
<meta property="og:image" content="{SITE}og.jpg"><meta property="og:url" content="{SITE}"><meta property="og:type" content="website">
<link rel="icon" href="img/icon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="hero"><div class="wrap">
<div class="brand"><img src="img/emblem-white.png" alt="" width="64" height="64"><div><h1>ABHI SALES</h1><p>Authorised Distributor · Brother | TVS-E · Bathinda</p></div></div>
<p class="lead">Printers, original toner and ink, keyboards, POS and billing machines for shops, offices and dealers.</p>
<div class="cta"><a class="btn big wa" href="{e(wa("Hello Abhi Sales"))}" target="_blank" rel="noopener">{SVG_WA} WhatsApp 94171-73298</a><a class="btn big ghost" href="tel:+919417173298">Call now</a></div>
<div class="soc"><a href="{IG}" target="_blank" rel="noopener" aria-label="Instagram">{SVG_IG}</a><a href="{FB}" target="_blank" rel="noopener" aria-label="Facebook">{SVG_FB}</a></div>
</div></header>
<nav class="tabs"><div class="wrap"><a href="#offers">Offers</a>{"".join(nav)}<a href="#brochures">Brochures</a><a href="#contact">Contact</a></div></nav>
<main class="wrap">
<section id="offers"><h2>Current offers</h2><div class="offers">{"".join(offer(o) for o in brand_offers)}</div></section>
{"".join(sections)}
{f'<section id="clearance-offers"><h2>Clearance offers</h2><div class="offers">{"".join(offer(o) for o in fire_offers)}</div></section>' if fire_offers else ""}
<section id="brochures"><h2>Brochures <small>{len(D["brochures"])}</small></h2><p class="sub">Open, save or forward any brochure. Each has its own short link.</p><div class="grid">{bro_cards}</div></section>
<section id="contact" class="contact"><h2>Visit or call us</h2>
<p><b>ABHI SALES</b><br>MCB Z3-03189, Street No. 2, Arya Nagar,<br>Opp. Shree Kabir Park, Amrik Singh Road, Bathinda (Punjab)<br>Head Office: Giddarbaha</p>
<p>Call / WhatsApp: <a href="tel:+919417173298">94171-73298</a><br>Office: <a href="tel:+911645013298">0164-5013298</a></p>
<div class="acts"><a class="btn wa" href="{e(wa("Hello Abhi Sales"))}" target="_blank" rel="noopener">WhatsApp us</a><a class="btn" href="{e(MAP)}" target="_blank" rel="noopener">Directions</a></div>
</section></main>
<footer><div class="wrap">© Abhi Sales, Bathinda · Prices on request · Subject to stock</div></footer>
<a class="fab" href="{e(wa("Hello Abhi Sales"))}" target="_blank" rel="noopener" aria-label="WhatsApp Abhi Sales">{SVG_WA}</a>
</body></html>'''
open("index.html", "w").write(page)

def short(path, title, desc, img, target, button):
    os.makedirs(path, exist_ok=True)
    open(f"{path}/index.html", "w").write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · Abhi Sales</title><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{img}"><meta property="og:type" content="website"><link rel="icon" href="../../img/icon.png">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;800&display=swap" rel="stylesheet"><style>{CSS}</style></head><body class="short">
<main class="wrap"><a class="home" href="../../"><img src="../../img/emblem.png" alt="" width="40" height="40"> ABHI SALES · Bathinda</a>
<h1>{e(title)}</h1><p class="sub">{e(desc)}</p><img class="shot" src="../../{img}" alt="{e(title)}">
<div class="acts"><a class="btn big" href="{target}">{button}</a><a class="btn big wa" href="{e(wa("Hello Abhi Sales, about: " + title))}" target="_blank" rel="noopener">Ask price on WhatsApp</a></div>
<p class="sub">Call / WhatsApp 94171-73298 · Office 0164-5013298<br>MCB Z3-03189, Street No. 2, Arya Nagar, Amrik Singh Road, Bathinda</p></main></body></html>''')
for b in D["brochures"]:
    short(f"b/{b['slug']}", f"{b['brand']} {b['model']} brochure", b["desc"], f"img/b/{b['slug']}.jpg", f"../../brochures/{b['slug']}.pdf", "Open PDF brochure")
for o in O:
    short(f"o/{o['slug']}", o["title"], o.get("desc", ""), f"img/offers/{o['slug']}.jpg", "../../#offers", "See all offers")
print("built", len(D["items"]), "items", len(D["brochures"]), "brochures", len(O), "offers")
