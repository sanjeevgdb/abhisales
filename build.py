"""Build the Abhi Sales website from data.json (items, brochures) + offers.json.
python3 build.py → index.html, b/<slug>/ (brochure short links with preview), o/<slug>/ (offer pages)"""
import json, os, html, urllib.parse
SITE = "https://abhisales.shop/"
WA = "919417173298"
D = json.load(open("data.json")); O = json.load(open("offers.json"))
e = lambda s: html.escape(str(s or ""), quote=True)
BEACON = "<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{\"token\": \"7e135fe3ff0a49e984707b14c1d513da\"}'></script>"
GO = {}
def wa(t, tag=None):
    """WhatsApp link. With a tag, it goes through /go/<tag>/ so Web Analytics counts the enquiry, then opens WhatsApp."""
    u = f"https://wa.me/{WA}?text=" + urllib.parse.quote(t)
    if not tag: return u
    GO[tag] = u; return f"/go/{tag}/"
IG = "https://www.instagram.com/abhisales.official/"; FB = "https://www.facebook.com/111514514342219"
MAP = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote("Abhi Sales, Arya Nagar, Amrik Singh Road, Bathinda")
SVG_WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.2c0-.1-.2-.2-.4-.3z"/></svg>'
SVG_PH = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'
SVG_IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.3" cy="6.7" r="1.2" fill="currentColor"/></svg>'
SVG_FB = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.5 21v-7.5H16l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4a21 21 0 0 0-2.3-.1c-2.3 0-3.9 1.4-3.9 4v2.2H8v3h2.5V21z"/></svg>'
FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&display=swap" rel="stylesheet">'
CSS = open("style.css").read()

CATS = [  # key, label, short, test, tile image
    ("brother-printers", "Brother printers", "Laser, ink tank, all-in-one", lambda i: i["brand"] == "Brother" and i["cat"] == "Printers", "img/p/brother-dcp-b7620dwb.jpg"),
    ("brother-supplies", "Toner, drums & ink", "Original Brother supplies", lambda i: i["brand"] == "Brother" and i["cat"] != "Printers", "img/p/bt5000c.jpg"),
    ("tvse", "TVS-E", "Keyboards, note counters, ribbons", lambda i: i["brand"] == "TVS-E" and i["cat"] != "POS & Billing", "img/p/tvs-gold-prime.jpg"),
    ("pos", "POS & billing", "Receipt & label printers, scanners", lambda i: i["cat"] == "POS & Billing" and not i["fire"], "img/p/gb-sp-pos893-3-usb-lan.jpg"),
    ("office", "Office & accessories", "Shredders, cables", lambda i: not i["fire"] and i["cat"] not in ("POS & Billing", "Printers") and i["brand"] not in ("Brother", "TVS-E"), "img/p/gobbler-gs904cd.jpg"),
]
def ckey(i):
    for k, *_r in CATS:
        if _r[2](i): return k
    return None
ORDER = {k: n for n, (k, *_r) in enumerate(CATS)}
items = sorted([i for i in D["items"] if not i["fire"]], key=lambda i: ORDER.get(ckey(i), 9)); fire = [i for i in D["items"] if i["fire"]]
def item(i, k=None):
    doc = f'<a class="doc" href="b/{e(i["bro"])}/">Brochure</a>' if i.get("bro") else ""
    tag = '<span class="tag">Clearance</span>' if i["fire"] else ""
    br = "" if i["brand"] == "Other / unbranded" else f'<span class="brand">{e(i["brand"])}</span>'
    return f'''<article class="item" data-cat="{e(k or "")}" data-name="{e((i["name"]+" "+i["brand"]).lower())}"><div class="ph"><img src="{e(i["img"])}" alt="{e(i["name"])}" loading="lazy" width="520" height="520">{tag}</div>
<div class="bd">{br}<h3>{e(i["name"])}</h3><div class="acts"><a class="btn sm wa" href="{e(wa("Hello Abhi Sales, please share the price of: " + i["name"], "p-" + i["id"]))}" target="_blank" rel="noopener">Ask price</a>{doc}</div></div></article>'''
tiles = "".join(f'<a class="cat" href="#catalogue" data-go="{k}"><img src="{img}" alt="" loading="lazy" width="200" height="200"><b>{e(lab)}</b><small>{e(sh)}</small></a>' for k, lab, sh, t, img in CATS)
tiles += f'<a class="cat fire" href="#clearance"><img src="img/p/psf-300-mt.jpg" alt="" loading="lazy" width="200" height="200"><b>Clearance deals</b><small>{len(fire)} items at clearance prices</small></a>'
chips = '<button class="chip" data-f="" aria-pressed="true">All</button>' + "".join(f'<button class="chip" data-f="{k}" aria-pressed="false">{e(lab)}</button>' for k, lab, *_ in CATS)
def offer(o):
    return f'''<article class="offer"><a href="o/{e(o["slug"])}/"><img src="img/offers/{e(o["slug"])}.jpg" alt="{e(o["title"])}" loading="lazy" width="1080" height="1350"></a>
<div><h3>{e(o["title"])}</h3><a class="btn sm wa" href="{e(wa("Hello Abhi Sales, I saw your offer: " + o["title"], "o-" + o["slug"]))}" target="_blank" rel="noopener">Enquire</a></div></article>'''
offers = "".join(offer(o) for o in O if not o.get("fire")); fire_offers = "".join(offer(o) for o in O if o.get("fire"))
bros = "".join(f'<a class="bro" href="b/{e(b["slug"])}/"><img src="img/b/{e(b["slug"])}.jpg" alt="{e(b["brand"])} {e(b["model"])} brochure" loading="lazy"><div><b>{e(b["brand"])} {e(b["model"])}</b><small>{e(b["desc"])}</small></div></a>' for b in sorted(D["brochures"], key=lambda b: (not b["stock"], b["brand"] != "TVS-E")))

def brand_pill(name, f):
    p = f"img/brands/{f}.png"
    return f'<span><img src="{p}" alt="{e(name)}" height="28" style="height:28px;width:auto"></span>' if os.path.exists(p) else f"<span>{e(name)}</span>"
BRANDS = brand_pill("Brother", "brother") + brand_pill("TVS-E", "tvse")
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Abhi Sales, Bathinda · Brother & TVS-E printers, toner, keyboards, POS</title>
<meta name="description" content="Abhi Sales, Bathinda: Authorised Distributor of Brother and TVS-E. Printers, original toner and ink, keyboards, receipt printers and billing machines. Call or WhatsApp 94171-73298.">
<meta property="og:title" content="Abhi Sales, Bathinda"><meta property="og:description" content="Authorised Distributor of Brother and TVS-E. Printers, toner, ink, keyboards and POS.">
<meta property="og:image" content="{SITE}og.jpg"><meta property="og:url" content="{SITE}"><meta property="og:type" content="website"><meta name="theme-color" content="#0b4fa3">
<link rel="icon" href="img/icon.png">{FONT}<style>{CSS}</style>{BEACON}</head><body>
<div class="cmyk"></div>
<header class="bar"><div class="wrap"><a class="logo" href="#top"><img src="img/emblem.png" alt="" width="38" height="38"><b>ABHI SALES</b></a>
<nav aria-label="Sections"><a href="#offers">Offers</a><a href="#catalogue">Products</a><a href="#brochures">Brochures</a><a href="#contact">Contact</a></nav>
<a class="btn line sm offbtn" href="#offers">Offers</a><a class="btn wa" href="{e(wa("Hello Abhi Sales", "wa-topbar"))}" target="_blank" rel="noopener">{SVG_WA}<span>WhatsApp</span></a></div></header>
<section class="hero" id="top"><div class="wrap">
<div><span class="dist"><i><b style="background:var(--c)"></b><b style="background:var(--m)"></b><b style="background:var(--y)"></b><b style="background:var(--k)"></b></i>Authorised Distributor</span>
<div class="brands" aria-label="Brands">{BRANDS}</div>
<h1>Printers, ink and billing machines for Bathinda</h1>
<p class="lead">Genuine Brother printers and supplies, TVS-E keyboards, receipt printers and office machines for shops, offices and dealers. Tell us what you need on WhatsApp and get a price quickly.</p>
<div class="cta"><a class="btn wa" href="{e(wa("Hello Abhi Sales, I need a price for:", "wa-hero"))}" target="_blank" rel="noopener">{SVG_WA}WhatsApp 94171-73298</a><a class="btn line" href="#offers">Current offers</a><a class="btn line" href="#catalogue">See products</a></div>
<div class="facts"><div><b>{len(D["items"])}</b>products in stock</div><div><b>{len(D["brochures"])}</b>brochures to download</div><div><b>Dealers</b>welcome, ask for rates</div></div></div>
<div class="stage" aria-hidden="true"><div class="disc"></div>
<img class="s-print" src="img/hero/brother-dcp-b7620dwb.png" alt=""><img class="s-pos" src="img/hero/gb-sp-pos893-3-usb-lan.png" alt="">
<img class="s-kb" src="img/hero/tvs-gold-prime.png" alt=""><img class="s-c" src="img/hero/bt5000c.png" alt=""><img class="s-m" src="img/hero/bt5000m.png" alt=""><img class="s-y" src="img/hero/bt5000y.png" alt="">
<div class="receipt"><strong>ABHI SALES</strong><div class="c">Amrik Singh Road, Bathinda</div><hr><div class="r"><span>Brother</span><span>Authorised</span></div><div class="r"><span>TVS-E</span><span>Authorised</span></div><div class="r"><span>Toner &amp; ink</span><span>Original</span></div><hr><div class="c">Call / WhatsApp<br><b style="color:var(--ink);font-size:15px">94171-73298</b></div></div>
</div></div></section>
<main>
<section class="blk"><div class="wrap"><div class="head"><div><h2>Shop by category</h2></div></div><div class="cats">{tiles}</div></div></section>
<section class="blk" id="offers"><div class="wrap"><div class="head"><div><h2>Current offers</h2><p>Brand offers this week. Tap a poster to share it.</p></div></div><div class="rail">{offers}</div></div></section>
<section class="blk" id="catalogue"><div class="wrap"><div class="head"><div><h2>Products in stock</h2><p>Prices change with stock and quantity, so we quote on WhatsApp. Dealers get dealer rates.</p></div><input class="search" id="q" type="search" placeholder="Search a model, e.g. TN-B021" aria-label="Search products"></div>
<div class="filters" role="group" aria-label="Category">{chips}</div><div class="grid" id="grid">{"".join(item(i, ckey(i)) for i in items)}</div><p class="empty" id="empty" hidden>No product matches. Ask us on WhatsApp, we may have it.</p></div></section>
<section class="blk" id="clearance"><div class="wrap"><div class="head"><div><h2>Clearance deals</h2><p>Limited pieces at clearance prices. WhatsApp for today's rate.</p></div></div>
{f'<div class="rail" style="margin-bottom:18px">{fire_offers}</div>' if fire_offers else ""}<div class="grid">{"".join(item(i) for i in fire)}</div></div></section>
<section class="blk" id="brochures"><div class="wrap"><div class="head"><div><h2>Brochures</h2><p>Open, save or forward any brochure. Every brochure has its own short link.</p></div></div><div class="rail">{bros}</div></div></section>
</main>
<section class="contact" id="contact"><div class="wrap"><div><h2>Visit or call us</h2>
<p style="margin-top:14px">Talk to us for printers, supplies, POS setups or dealer rates. We reply on WhatsApp.</p>
<div class="cta"><a class="btn wa" href="{e(wa("Hello Abhi Sales", "wa-contact"))}" target="_blank" rel="noopener">{SVG_WA}WhatsApp us</a><a class="btn line" href="/go/call/">{SVG_PH}Call 94171-73298</a><a class="btn line" href="{e(MAP)}" target="_blank" rel="noopener">Directions</a></div>
<div class="soc"><a href="{IG}" target="_blank" rel="noopener" aria-label="Instagram">{SVG_IG}</a><a href="{FB}" target="_blank" rel="noopener" aria-label="Facebook">{SVG_FB}</a></div></div>
<div class="card-addr"><b>ABHI SALES</b><p style="margin-top:8px">MCB Z3-03189, Street No. 2, Arya Nagar<br>Opp. Shree Kabir Park, Amrik Singh Road<br>Bathinda, Punjab</p><p>Head office: Giddarbaha</p><p>Mobile / WhatsApp: <a href="tel:+919417173298">94171-73298</a><br>Office: <a href="tel:+911645013298">0164-5013298</a></p></div></div></section>
<footer><div class="wrap">© Abhi Sales, Bathinda. Prices on request, subject to stock. Brand names belong to their owners.</div></footer>
<a class="fab" href="{e(wa("Hello Abhi Sales", "wa-float"))}" target="_blank" rel="noopener" aria-label="WhatsApp Abhi Sales">{SVG_WA}</a>
<script>
const g=document.getElementById('grid'),q=document.getElementById('q'),em=document.getElementById('empty');let f='';
function run(){{const s=q.value.trim().toLowerCase();let n=0;for(const c of g.children){{const ok=(!f||c.dataset.cat===f)&&(!s||c.dataset.name.includes(s));c.hidden=!ok;if(ok)n++}}em.hidden=n>0}}
function setF(k){{f=k;document.querySelectorAll('.chip').forEach(b=>{{b.setAttribute('aria-pressed',b.dataset.f===k);if(b.dataset.f===k&&k)b.scrollIntoView({{inline:'center',block:'nearest'}})}});run()}}
document.querySelectorAll('.chip').forEach(b=>b.onclick=()=>setF(b.dataset.f));q.oninput=run;
document.querySelectorAll('[data-go]').forEach(a=>a.addEventListener('click',ev=>{{ev.preventDefault();q.value='';setF(a.dataset.go);document.getElementById('catalogue').scrollIntoView({{behavior:'smooth'}});history.replaceState(null,'','#'+a.dataset.go)}}));
const h=location.hash.slice(1);if(document.querySelector('.chip[data-f="'+h+'"]')&&h){{setF(h);document.getElementById('catalogue').scrollIntoView()}}
</script></body></html>'''
open("index.html", "w").write(page)

def short(path, title, desc, img, target, button):
    os.makedirs(path, exist_ok=True)
    open(f"{path}/index.html", "w").write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · Abhi Sales</title><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)} · Abhi Sales, Bathinda">
<meta property="og:image" content="{SITE}{img}"><meta property="og:type" content="website"><meta name="theme-color" content="#0b4fa3"><link rel="icon" href="../../img/icon.png">{FONT}<style>{CSS}</style>{BEACON}</head><body class="short">
<div class="cmyk"></div><header class="bar"><div class="wrap"><a class="logo" href="../../"><img src="../../img/emblem.png" alt="" width="38" height="38"><b>ABHI SALES</b></a>
<a class="btn wa" href="{e(wa("Hello Abhi Sales, about: " + title, "wa-" + path.replace("/", "-")))}" target="_blank" rel="noopener">{SVG_WA}<span>WhatsApp</span></a></div></header>
<main class="page"><h1>{e(title)}</h1><p class="sub">{e(desc)}</p><img class="shot" src="../../{img}" alt="{e(title)}">
<div class="cta"><a class="btn" href="{target}">{button}</a><a class="btn wa" href="{e(wa("Hello Abhi Sales, please share the price for: " + title, "ask-" + path.replace("/", "-")))}" target="_blank" rel="noopener">{SVG_WA}Ask price</a></div>
<p class="addr">ABHI SALES · MCB Z3-03189, Street No. 2, Arya Nagar, Amrik Singh Road, Bathinda<br>Call / WhatsApp 94171-73298 · Office 0164-5013298</p>
<p><a class="btn line sm" href="../../">See all products</a></p></main></body></html>''')
for b in D["brochures"]:
    short(f"b/{b['slug']}", f"{b['brand']} {b['model']} brochure", b["desc"], f"img/b/{b['slug']}.jpg", f"../../brochures/{b['slug']}.pdf", "Open PDF brochure")
for o in O:
    short(f"o/{o['slug']}", o["title"], o.get("desc", ""), f"img/offers/{o['slug']}.jpg", "../../#offers", "See all offers")
print("built", len(D["items"]), "items", len(D["brochures"]), "brochures", len(O), "offers")
GO["call"] = "tel:+919417173298"
for tag, url in GO.items():
    os.makedirs(f"go/{tag}", exist_ok=True)
    open(f"go/{tag}/index.html", "w").write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Opening WhatsApp · Abhi Sales</title>{BEACON}<meta http-equiv="refresh" content="2;url={e(url)}"></head>
<body style="font:16px system-ui;text-align:center;padding:40px 20px;color:#0d1b33">Opening {"the phone" if url.startswith("tel:") else "WhatsApp"}…<br><br><a href="{e(url)}" style="color:#0b4fa3;font-weight:700">Tap here if it does not open</a>
<script>setTimeout(function(){{location.replace({json.dumps(url)})}},400)</script></body></html>''')
print("go pages", len(GO))
for tpl, out in (("tpl_s.html", "s/index.html"), ("tpl_staff.html", "staff/index.html")):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(open(tpl).read().replace("{{CSS}}", CSS).replace("{{FONT}}", FONT).replace("{{BEACON}}", BEACON))
print("share pages built")
