"""Build the Abhi Sales website from data.json (items, brochures) + offers.json.
python3 build.py → index.html, b/<slug>/ (brochure short links with preview), o/<slug>/ (offer pages)"""
import json, os, re, html, urllib.parse
SITE = "https://abhisales.shop/"
WA = "919417173298"
D = json.load(open("data.json")); O = json.load(open("offers.json"))
e = lambda s: html.escape(str(s or ""), quote=True)
# ---- admin panel settings (abhisales.shop/admin/ → worker KV "site" → sync_admin.py → site_admin.json) ----
A = json.load(open("site_admin.json")) if os.path.exists("site_admin.json") else {}
for i in D["items"]:
    ed = (A.get("items") or {}).get(i["id"]) or {}
    for k in ("name", "cat", "brand"):
        if ed.get(k): i[k] = ed[k]
    if "fire" in ed: i["fire"] = bool(ed["fire"])
    if ed.get("img") and os.path.exists(ed["img"]): i["img"] = ed["img"]
    i["sold"] = bool(ed.get("sold")); i["hide"] = bool(ed.get("hide"))
for iid, a in (A.get("add") or {}).items():
    img = f"img/p/{iid}.jpg"
    D["items"].append({"id": iid, "name": a["name"], "brand": a.get("brand") or "Other / unbranded", "cat": a.get("cat") or "Others", "fire": bool(a.get("fire")),
                       "img": img if os.path.exists(img) else "img/emblem.png", "stock": None, "bro": None, "sold": bool(a.get("sold")), "hide": bool(a.get("hide"))})
D["items"] = [i for i in D["items"] if not i.get("hide")]
if A.get("offers") is not None:
    O = [o for o in A["offers"] if not o.get("hide") and os.path.exists(f"img/offers/{o['slug']}.jpg")]
_b = A.get("banner") or {}
BANNER = (f'<div class="ann" role="note">{"<a href=" + chr(34) + html.escape(_b.get("link"), quote=True) + chr(34) + ">" if _b.get("link") else ""}{html.escape(_b["text"])}{"</a>" if _b.get("link") else ""}</div>'
          if _b.get("on") and _b.get("text") else "")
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
    ("compatible", "Compatible toner", "Alphabet cartridges for HP, Brother, Canon", lambda i: i["cat"] == "Compatible Toner & Parts" and not i["fire"], "img/p/alphabet-78a.jpg"),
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
    tag = '<span class="tag sold">Sold out</span>' if i.get("sold") else '<span class="tag">Clearance</span>' if i["fire"] else ""
    br = "" if i["brand"] == "Other / unbranded" else f'<span class="brand">{e(i["brand"])}</span>'
    return f'''<article class="item" data-cat="{e(k or "")}" data-name="{e((i["name"]+" "+i["brand"]).lower())}"><a class="ph" href="p/{e(i["id"])}/"><img src="{e(i["img"])}" alt="{e(i["name"])}" loading="lazy" width="520" height="520">{tag}</a>
<div class="bd">{br}<h3><a href="p/{e(i["id"])}/">{e(i["name"])}</a></h3><div class="acts"><a class="btn sm wa" href="{e(wa("Hello Abhi Sales, please share the price of: " + i["name"], "p-" + i["id"]))}" target="_blank" rel="noopener">{"Ask for restock" if i.get("sold") else "Ask price"}</a>{doc}</div></div></article>'''
tiles = "".join(f'<a class="cat" href="#catalogue" data-go="{k}"><img src="{img}" alt="" loading="lazy" width="200" height="200"><b>{e(lab)}</b><small>{e(sh)}</small></a>' for k, lab, sh, t, img in CATS)
tiles += f'<a class="cat fire" href="#clearance"><img src="img/p/psf-300-mt.jpg" alt="" loading="lazy" width="200" height="200"><b>Clearance deals</b><small>{len(fire)} items at clearance prices</small></a>'
chips = '<button class="chip" data-f="" aria-pressed="true">All</button>' + "".join(f'<button class="chip" data-f="{k}" aria-pressed="false">{e(lab)}</button>' for k, lab, *_ in CATS)
def offer(o):
    return f'''<article class="offer"><a href="o/{e(o["slug"])}/"><img src="img/offers/{e(o["slug"])}.jpg" alt="{e(o["title"])}" loading="lazy" width="1080" height="1350"></a>
<div><h3>{e(o["title"])}</h3><a class="btn sm wa" href="{e(wa("Hello Abhi Sales, I saw your offer: " + o["title"], "o-" + o["slug"]))}" target="_blank" rel="noopener">Enquire</a></div></article>'''
offers = "".join(offer(o) for o in O if not o.get("fire")); fire_offers = "".join(offer(o) for o in O if o.get("fire"))
bros = "".join(f'<a class="bro" href="b/{e(b["slug"])}/"><img src="img/b/{e(b["slug"])}.jpg" alt="{e(b["brand"])} {e(b["model"])} brochure" loading="lazy"><div><b>{e(b["brand"])} {e(b["model"])}</b><small>{e(b["desc"])}</small></div></a>' for b in sorted(D["brochures"], key=lambda b: (not b["stock"], b["brand"] != "TVS-E")))

SUP = json.load(open("supplies.json"))["families"]
for f in SUP: f["models"] += [m for m in ((A.get("finder") or {}).get("more") or {}).get(f["name"], []) if m not in f["models"]]
SUP += [f for f in ((A.get("finder") or {}).get("fams") or []) if f.get("name") and f.get("models")]
BYID = {i["id"]: i for i in D["items"]}
norm = lambda m: re.sub(r"[^A-Z0-9]", "", m.upper())
def finder(prefix=""):
    """Toner / ink finder: printer model -> genuine Brother supplies. Data embedded; stocked items link to their product page."""
    fam = [{"n": f["name"], "m": f["models"], "s": [[c, d, [{"id": x, "n": BYID[x]["name"], "img": BYID[x]["img"]} for x in (i or "").split("|") if x in BYID]] for c, d, i in f["sup"]]} for f in SUP]
    return f'''<div class="finder" id="finder"><label for="fq">Your printer model</label><div class="fi"><input id="fq" type="search" placeholder="e.g. DCP-T230 or 2440" autocomplete="off" aria-describedby="fhint"></div>
<p id="fhint" class="fhint">Type the model printed on the front of your Brother printer. Try: <button type="button" data-m="DCP-T230">DCP-T230</button><button type="button" data-m="HL-L2440DW">HL-L2440DW</button><button type="button" data-m="DCP-B7620DWB">DCP-B7620DWB</button><button type="button" data-m="HL-L5210DN">HL-L5210DN</button></p>
<div id="fres" aria-live="polite"></div></div>
<script>(function(){{const F={json.dumps(fam, ensure_ascii=False)},P="{prefix}",WA="{WA}";
const n=s=>s.toUpperCase().replace(/[^A-Z0-9]/g,""),q=document.getElementById("fq"),r=document.getElementById("fres");
const esc=s=>String(s).replace(/[&<>"']/g,c=>({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
function go(){{const v=n(q.value);if(v.length<3){{r.innerHTML="";return}}const hits=[];F.forEach(f=>{{const m=f.m.filter(x=>n(x).includes(v));if(m.length)hits.push([f,m])}});
 if(!hits.length){{r.innerHTML=`<div class="fnone"><b>We could not match "${{esc(q.value)}}".</b> Send us the model on WhatsApp and we will tell you the right toner or ink.<a class="btn sm wa" href="https://wa.me/${{WA}}?text=${{encodeURIComponent("Hello Abhi Sales, which toner/ink fits my printer: "+q.value)}}" target="_blank" rel="noopener">Ask on WhatsApp</a></div>`;return}}
 r.innerHTML=hits.slice(0,4).map(([f,m])=>`<div class="ffam"><p class="fm">Fits <b>${{m.slice(0,6).map(esc).join(", ")}}</b>${{m.length>6?" and more":""}} <span>· ${{esc(f.n)}}</span></p><div class="fsup">${{f.s.map(([c,d,it])=>`<div class="fs${{it.length?"":" no"}}">${{it.length?`<a href="${{P}}p/${{it[0].id}}/"><img src="${{P}}${{it[0].img}}" alt="" loading="lazy" width="72" height="72"></a>`:`<span class="ph0" aria-hidden="true">${{/drum/i.test(d)?"Drum":/ink/i.test(d)?"Ink":"Toner"}}</span>`}}<div><b>${{esc(c)}}</b><small>${{esc(d)}}</small><small class="${{it.length?"in":"ord"}}">${{it.length?"In stock":"On order"}}</small></div><a class="btn sm wa" href="https://wa.me/${{WA}}?text=${{encodeURIComponent("Hello Abhi Sales, please share the price of Brother "+c+" for my "+m[0])}}" target="_blank" rel="noopener">${{it.length?"Ask price":"Ask"}}</a></div>`).join("")}}</div></div>`).join("")}}
q.addEventListener("input",go);document.querySelectorAll("#fhint [data-m]").forEach(b=>b.onclick=()=>{{q.value=b.dataset.m;go();q.focus()}});
const u=new URLSearchParams(location.search).get("model");if(u){{q.value=u;go()}}}})();</script>'''
_I = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{d}"/></svg>'
ICO = {"drop": _I("M12 2.7C9 7 6 10.3 6 14a6 6 0 0 0 12 0c0-3.7-3-7-6-11.3z"),
       "tag": _I("M21.4 11.6 12.4 2.6A2 2 0 0 0 11 2H4a2 2 0 0 0-2 2v7c0 .55.22 1.05.59 1.42l9 9a2 2 0 0 0 2.82 0l7-7a2 2 0 0 0 0-2.82zM6.5 8A1.5 1.5 0 1 1 8 6.5 1.5 1.5 0 0 1 6.5 8z"),
       "grid": _I("M3 3h8v8H3zm10 0h8v8h-8zM3 13h8v8H3zm10 0h8v8h-8z"),
       "doc": _I("M6 2h8l6 6v12a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zm7 1.5V9h5.5zM8 13h8v1.6H8zm0 3.4h8V18H8z"),
       "pin": _I("M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 14.5 9 2.5 2.5 0 0 1 12 11.5z"),
       "back": _I("M20 15.5a11.4 11.4 0 0 1-3.6-.57 1 1 0 0 0-1 .25l-2.2 2.2a15.1 15.1 0 0 1-6.6-6.6l2.2-2.2a1 1 0 0 0 .25-1A11.4 11.4 0 0 1 8.5 4a1 1 0 0 0-1-1H4a1 1 0 0 0-1 1 17 17 0 0 0 17 17 1 1 0 0 0 1-1v-3.5a1 1 0 0 0-1-1zM19 12h2a9 9 0 0 0-9-9v2a7 7 0 0 1 7 7zm-4 0h2a5 5 0 0 0-5-5v2a3 3 0 0 1 3 3z"),
       "dots": _I("M5 5h3v3H5zm5.5 0h3v3h-3zM16 5h3v3h-3zM5 10.5h3v3H5zm5.5 0h3v3h-3zm5.5 0h3v3h-3zM5 16h3v3H5zm5.5 0h3v3h-3zM16 16h3v3h-3z")}
def fab(text="Hello Abhi Sales", tag="wa-float"):
    """Floating ball: tap to open the important links (WhatsApp first)."""
    L = [("wa", "WhatsApp us", wa(text, tag), SVG_WA, True), ("cb", "Request a call back", "#callback", ICO["back"], False), ("call", "Call 94171-73298", "/go/call/", SVG_PH, False),
         ("t", "Toner & ink finder", "/toner/", ICO["drop"], False), ("o", "Current offers", "/#offers", ICO["tag"], False),
         ("p", "All products", "/#catalogue", ICO["grid"], False), ("b", "Brochures", "/#brochures", ICO["doc"], False),
         ("m", "Shop location", MAP, ICO["pin"], True), ("ig", "Instagram", IG, SVG_IG, True), ("fb", "Facebook", FB, SVG_FB, True)]
    li = "".join(f'<li><a class="q-{k}" href="{e(h)}"{" target=_blank rel=noopener" if ext else ""}><span>{lab}</span><i>{ic}</i></a></li>' for k, lab, h, ic, ext in L)
    return (f'<div class="ball" id="ball"><ul id="balllist" hidden>{li}</ul><button type="button" class="fab" aria-expanded="false" aria-controls="balllist" aria-label="Quick links: WhatsApp, call, toner finder, offers">'
            f'<span class="b-on">{ICO["dots"]}</span><span class="b-x" aria-hidden="true">×</span></button></div>'
            '<script>(function(){const b=document.querySelector("#ball .fab"),l=document.getElementById("balllist");'
            'const t=o=>{b.setAttribute("aria-expanded",o);l.hidden=!o;document.getElementById("ball").classList.toggle("open",o)};'
            'b.onclick=e=>{e.stopPropagation();t(l.hidden)};document.addEventListener("click",e=>{if(!e.target.closest("#ball"))t(false)});'
            'document.addEventListener("keydown",e=>{if(e.key==="Escape")t(false)});l.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>t(false)))})();</script>' + CALLBACK)
CALLBACK = """<dialog id="cbd" class="cbd" aria-labelledby="cbh"><form id="cbf" method="dialog" novalidate>
<h2 id="cbh">Request a call back</h2><p class="cbs">Leave your number and Abhi Sales will call you.</p>
<label>Your name<input name="name" maxlength="60" autocomplete="name"></label>
<label>Mobile number<input name="phone" inputmode="tel" autocomplete="tel" required placeholder="10-digit mobile"></label>
<label>What do you need?<textarea name="need" maxlength="300" rows="3" placeholder="e.g. Toner for DCP-T230, or a billing printer for my shop"></textarea></label>
<fieldset><legend>Best time to call</legend><div class="cbt"><label><input type="radio" name="when" value="Now" checked>Now</label><label><input type="radio" name="when" value="Morning">Morning</label><label><input type="radio" name="when" value="Afternoon">Afternoon</label><label><input type="radio" name="when" value="Evening">Evening</label></div></fieldset>
<input name="hp" tabindex="-1" autocomplete="off" class="hp" aria-hidden="true">
<p class="cbm" id="cbm" role="status"></p>
<div class="cba"><button type="button" class="btn line" id="cbx">Cancel</button><button type="submit" class="btn" id="cbgo">Call me back</button></div></form></dialog>
<script>(function(){const d=document.getElementById("cbd"),f=document.getElementById("cbf"),m=document.getElementById("cbm");
const open=e=>{if(e)e.preventDefault();m.textContent="";m.className="cbm";f.hidden=false;d.showModal?d.showModal():d.setAttribute("open","")};
document.addEventListener("click",e=>{const a=e.target.closest('a[href="#callback"]');if(a)open(e)});if(location.hash==="#callback")open();
document.getElementById("cbx").onclick=()=>d.close();
f.onsubmit=async e=>{e.preventDefault();const v=Object.fromEntries(new FormData(f));v.page=location.pathname;const ph=v.phone.replace(/\\D/g,"").slice(-10);
 if(!/^[6-9]\\d{9}$/.test(ph)){m.className="cbm err";m.textContent="Please enter a 10-digit mobile number.";f.phone.focus();return}
 const g=document.getElementById("cbgo");g.disabled=true;g.textContent="Sending…";
 try{const r=await fetch("https://abhisales-api.printsaathi.workers.dev/lead",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(v)});const j=await r.json();if(!r.ok)throw new Error(j.error||"Could not send");
  f.reset();m.className="cbm ok";m.textContent="Thank you. We will call you soon. For urgent needs, WhatsApp 94171-73298.";g.textContent="Sent";setTimeout(()=>{d.close();g.disabled=false;g.textContent="Call me back"},3500)}
 catch(err){m.className="cbm err";m.textContent=err.message+" You can also WhatsApp 94171-73298.";g.disabled=false;g.textContent="Call me back"}}})();</script>"""
def brand_pill(name, f):
    p = f"img/brands/{f}.png"
    return f'<span><img src="{p}" alt="{e(name)}" height="28" style="height:28px;width:auto"></span>' if os.path.exists(p) else f"<span>{e(name)}</span>"
AREAS = ["Bathinda", "Mansa", "Sri Muktsar Sahib", "Faridkot", "Barnala", "Moga", "Rampura Phul", "Talwandi Sabo", "Goniana", "Malout"]
LD = {"@context": "https://schema.org", "@type": "ComputerStore", "name": "Abhi Sales", "url": SITE, "image": SITE + "og.jpg", "logo": SITE + "img/icon.png",
      "telephone": "+91-94171-73298", "description": "Exclusive distributor in Bathinda: Brother Channel 1 Partner (BC1), Exclusive Distributor for South Punjab; TVS-E Channel Distribution Partner (CDP), exclusive for the Bathinda region. Printers, original toner and ink, keyboards, POS and billing machines.",
      "address": {"@type": "PostalAddress", "streetAddress": "MCB Z3-03189, Street No. 2, Arya Nagar, Opp. Shree Kabir Park, Amrik Singh Road", "addressLocality": "Bathinda", "addressRegion": "Punjab", "addressCountry": "IN"},
      "sameAs": [IG, FB], "alternateName": ["Abhi Sales Bathinda", "AbhiSales"], "postalCode": "151001",
      "brand": [{"@type": "Brand", "name": "Brother"}, {"@type": "Brand", "name": "TVS-E"}], "hasMap": MAP,
      "areaServed": [{"@type": "City", "name": c} for c in AREAS],
      "knowsAbout": ["Brother printers", "Brother toner and drum", "Brother ink tank printers", "TVS-E keyboards", "TVS-E receipt printers", "TVS-E barcode scanners", "billing machines"]}
LD["address"]["postalCode"] = "151001"; del LD["postalCode"]
BRANDS = brand_pill("Brother", "brother") + brand_pill("TVS-E", "tvse")
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Abhi Sales Bathinda · Exclusive Brother & TVS-E Distributor for the Bathinda region · Printers, Toner, Keyboards</title>
<meta name="description" content="Abhi Sales, Bathinda: Brother BC1 Partner, exclusive distributor for South Punjab, and TVS-E Channel Distribution Partner. Printers, original toner and ink, keyboards, receipt printers and billing machines. Call or WhatsApp 94171-73298.">
<meta property="og:title" content="Abhi Sales, Bathinda"><meta property="og:description" content="Exclusive distributor of Brother (South Punjab) and TVS-E (Bathinda region). Printers, toner, ink, keyboards and POS.">
<meta property="og:image" content="{SITE}og.jpg"><meta property="og:url" content="{SITE}"><meta property="og:type" content="website"><meta name="theme-color" content="#0b4fa3">
<link rel="canonical" href="{SITE}"><link rel="icon" href="img/icon.png">{FONT}<style>{CSS}</style>{BEACON}
<script type="application/ld+json">{json.dumps(LD, ensure_ascii=False)}</script></head><body>
<div class="cmyk"></div>{BANNER}
<header class="bar"><div class="wrap"><a class="logo" href="#top"><img src="img/emblem.png" alt="" width="38" height="38"><b>ABHI SALES</b></a>
<nav aria-label="Sections"><a href="#toner">Toner finder</a><a href="#offers">Offers</a><a href="#catalogue">Products</a><a href="#brochures">Brochures</a><a href="#contact">Contact</a></nav>
<a class="btn line sm offbtn" href="#toner">Toner</a><a class="btn line sm offbtn" href="#offers">Offers</a><a class="btn wa" href="{e(wa("Hello Abhi Sales", "wa-topbar"))}" target="_blank" rel="noopener">{SVG_WA}<span>WhatsApp</span></a></div></header>
<section class="hero" id="top"><div class="wrap">
<div><div class="adist"><span>Exclusive Distributor · Bathinda region</span><div class="lg"><a href="brother-bathinda/" title="Brother dealer in Bathinda"><img src="img/brands/brother.png" alt="Brother" height="40"></a><i aria-hidden="true"></i><a href="tvs-e-bathinda/" title="TVS-E dealer in Bathinda"><img src="img/brands/tvse.png" alt="TVS Electronics" height="40"></a></div></div>
<h1>Printers, ink and billing machines for Bathinda</h1>
<p class="lead">Genuine Brother printers and supplies, TVS-E keyboards, receipt printers and office machines for shops, offices and dealers. Tell us what you need on WhatsApp and get a price quickly.</p>
<div class="cta"><a class="btn wa" href="{e(wa("Hello Abhi Sales, I need a price for:", "wa-hero"))}" target="_blank" rel="noopener">{SVG_WA}WhatsApp 94171-73298</a><a class="btn line" href="#toner">Find toner / ink for my printer</a><a class="btn line" href="#offers">Current offers</a><a class="btn line" href="#catalogue">See products</a></div>
<div class="facts"><div><b>{len(D["items"])}</b>products in stock</div><div><b>{len(D["brochures"])}</b>brochures to download</div><div><b>Dealers</b>welcome, ask for rates</div></div></div>
<div class="stage" aria-hidden="true"><div class="disc"></div>
<img class="s-print" src="img/hero/brother-dcp-b7620dwb.png" alt=""><img class="s-pos" src="img/hero/gb-sp-pos893-3-usb-lan.png" alt="">
<img class="s-kb" src="img/hero/tvs-gold-prime.png" alt=""><img class="s-c" src="img/hero/bt5000c.png" alt=""><img class="s-m" src="img/hero/bt5000m.png" alt=""><img class="s-y" src="img/hero/bt5000y.png" alt="">
<div class="receipt"><strong>ABHI SALES</strong><div class="c">Amrik Singh Road, Bathinda</div><hr><div class="r"><span>Brother</span><span>Authorised</span></div><div class="r"><span>TVS-E</span><span>Authorised</span></div><div class="r"><span>Toner &amp; ink</span><span>Original</span></div><hr><div class="c">Call / WhatsApp<br><b style="color:var(--ink);font-size:15px">94171-73298</b></div></div>
</div></div></section>
<main>
<section class="blk"><div class="wrap"><div class="head"><div><h2>Shop by category</h2></div></div><div class="cats">{tiles}</div></div></section>
<section class="blk" id="toner"><div class="wrap"><div class="head"><div><h2>Find toner or ink for your printer</h2><p>Genuine Brother supplies only. Type your printer model to see what fits.</p></div></div>{finder()}</div></section>
<section class="blk" id="offers"><div class="wrap"><div class="head"><div><h2>Current offers</h2><p>Brand offers this week. Tap a poster to share it.</p></div></div><div class="rail">{offers}</div></div></section>
<section class="blk" id="catalogue"><div class="wrap"><div class="head"><div><h2>Products in stock</h2><p>Prices change with stock and quantity, so we quote on WhatsApp. Dealers get dealer rates.</p></div><input class="search" id="q" type="search" placeholder="Search a model, e.g. TN-B021" aria-label="Search products"></div>
<div class="filters" role="group" aria-label="Category">{chips}</div><div class="grid" id="grid">{"".join(item(i, ckey(i)) for i in items)}</div><p class="empty" id="empty" hidden>No product matches. Ask us on WhatsApp, we may have it.</p></div></section>
<section class="blk" id="clearance"><div class="wrap"><div class="head"><div><h2>Clearance deals</h2><p>Limited pieces at clearance prices. WhatsApp for today's rate.</p></div></div>
{f'<div class="rail" style="margin-bottom:18px">{fire_offers}</div>' if fire_offers else ""}<div class="grid">{"".join(item(i) for i in fire)}</div></div></section>
<section class="blk" id="brochures"><div class="wrap"><div class="head"><div><h2>Brochures</h2><p>Open, save or forward any brochure. Every brochure has its own short link.</p></div></div><div class="rail">{bros}</div></div></section>
</main>
<section class="contact" id="contact"><div class="wrap"><div><h2>Visit or call us</h2><p style="margin:0 0 10px"><a href="printer-shop-bathinda/">Printer shop in Bathinda</a> · <a href="brother-bathinda/">Brother printer dealer in Bathinda</a> · <a href="tvs-e-bathinda/">TVS-E dealer in Bathinda</a> · <a href="toner/">Brother toner finder</a></p>
<p style="margin-top:14px">Talk to us for printers, supplies, POS setups or dealer rates. We reply on WhatsApp.</p>
<div class="cta"><a class="btn wa" href="{e(wa("Hello Abhi Sales", "wa-contact"))}" target="_blank" rel="noopener">{SVG_WA}WhatsApp us</a><a class="btn line" href="/go/call/">{SVG_PH}Call 94171-73298</a><a class="btn line" href="#callback">Request a call back</a><a class="btn line" href="{e(MAP)}" target="_blank" rel="noopener">Directions</a></div>
<div class="soc"><a href="{IG}" target="_blank" rel="noopener" aria-label="Instagram">{SVG_IG}</a><a href="{FB}" target="_blank" rel="noopener" aria-label="Facebook">{SVG_FB}</a></div></div>
<div class="card-addr"><b>ABHI SALES</b><p style="margin-top:8px">MCB Z3-03189, Street No. 2, Arya Nagar<br>Opp. Shree Kabir Park, Amrik Singh Road<br>Bathinda, Punjab</p><p>Head office: Giddarbaha</p><p>Mobile / WhatsApp: <a href="tel:+919417173298">94171-73298</a><br>Office: <a href="tel:+911645013298">0164-5013298</a></p></div></div></section>
<footer><div class="wrap">© Abhi Sales, Bathinda. Prices on request, subject to stock. Brand names belong to their owners.</div></footer>
{fab()}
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
<div class="cmyk"></div>{BANNER}<header class="bar"><div class="wrap"><a class="logo" href="../../"><img src="../../img/emblem.png" alt="" width="38" height="38"><b>ABHI SALES</b></a>
<a class="btn wa" href="{e(wa("Hello Abhi Sales, about: " + title, "wa-" + path.replace("/", "-")))}" target="_blank" rel="noopener">{SVG_WA}<span>WhatsApp</span></a></div></header>
<main class="page"><h1>{e(title)}</h1><p class="sub">{e(desc)}</p><img class="shot" src="../../{img}" alt="{e(title)}">
<div class="cta"><a class="btn" href="{target}">{button}</a><a class="btn wa" href="{e(wa("Hello Abhi Sales, please share the price for: " + title, "ask-" + path.replace("/", "-")))}" target="_blank" rel="noopener">{SVG_WA}Ask price</a></div>
<p class="addr">ABHI SALES · MCB Z3-03189, Street No. 2, Arya Nagar, Amrik Singh Road, Bathinda<br>Call / WhatsApp 94171-73298 · Office 0164-5013298</p>
<p><a class="btn line sm" href="../../">See all products</a></p></main>{fab("Hello Abhi Sales, about: " + title, "wa-ball-" + path.replace("/", "-"))}</body></html>''')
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
for tpl, out in (("tpl_s.html", "s/index.html"), ("tpl_staff.html", "staff/index.html"), ("tpl_admin.html", "admin/index.html")):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(open(tpl).read().replace("{{CSS}}", CSS).replace("{{FONT}}", FONT).replace("{{BEACON}}", BEACON))
print("share pages built")

# ---- product pages p/<id>/, toner finder page, sitemap, robots ----
CATNAME = {k: lab for k, lab, *_ in CATS}
def fits_for(i):
    """Supply -> printer models it fits; printer -> supplies for it."""
    out = []
    for f in SUP:
        ids = [x for c, d, s2 in f["sup"] for x in (s2 or "").split("|") if x]
        if i["id"] in ids: out += f["models"]
    return out
def sup_for(i):
    m = re.search(r"\b(HL|DCP|MFC)-[A-Z0-9]+", i["name"])
    if not m: return None, []
    k = norm(m.group(0))
    for f in SUP:
        if any(norm(x) == k for x in f["models"]): return m.group(0), f["sup"]
    return m.group(0), []
PCSS = ""  # moved into style.css
def ppage(i):
    url = f"{SITE}p/{i['id']}/"; k = ckey(i)
    model, sups = sup_for(i); fits = fits_for(i)
    rel = [x for x in D["items"] if x["id"] != i["id"] and ckey(x) == k and not x["fire"]][:4]
    desc = f"{i['name']} in stock at Abhi Sales, Bathinda ({'Brother BC1 Partner, exclusive distributor for South Punjab' if i['brand']=='Brother' else 'TVS-E Channel Distribution Partner' if i['brand']=='TVS-E' else 'dealer'}). Ask price on WhatsApp 94171-73298."
    ld = [{"@context": "https://schema.org", "@type": "Product", "name": i["name"], "image": SITE + i["img"], "brand": {"@type": "Brand", "name": i["brand"]}, "url": url, "category": i["cat"]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Abhi Sales", "item": SITE},
           {"@type": "ListItem", "position": 2, "name": CATNAME.get(k, "Clearance" if i["fire"] else "Products"), "item": SITE + ("#clearance" if i["fire"] else f"#{k}")}, {"@type": "ListItem", "position": 3, "name": i["name"], "item": url}]}]
    fitsh = ""
    if fits:
        fitsh = f'<h2>Fits these Brother printers</h2><div class="fitl">{"".join(f"<span>{e(m)}</span>" for m in fits)}</div><p class="note">Genuine Brother supply for India. Not sure? <a href="../../toner/?model={e(urllib.parse.quote(fits[0]))}">Check with the toner finder</a>.</p>'
    if sups:
        cells = []
        for c, d, s2 in sups:
            ids = [x for x in (s2 or "").split("|") if x in BYID]
            cells.append(f'<a href="../{e(ids[0])}/">{e(c)}</a>' if ids else f"<span>{e(c)} (on order)</span>")
        fitsh = f'<h2>Genuine supplies for this printer</h2><div class="fitl">{"".join(cells)}</div><p class="note">{e(" · ".join(c + ": " + d for c, d, _ in sups))}</p>'
    bro = f'<a class="btn line" href="../../b/{e(i["bro"])}/">Brochure (PDF)</a>' if i.get("bro") else ""
    tags = [i["brand"] if i["brand"] != "Other / unbranded" else "", i["cat"], "Sold out · ask for restock" if i.get("sold") else "In stock in Bathinda" if not i["fire"] else "Clearance"]
    relh = "".join(f'<article class="item"><a class="ph" href="../{e(x["id"])}/"><img src="../../{e(x["img"])}" alt="{e(x["name"])}" loading="lazy" width="520" height="520"></a><div class="bd"><h3><a href="../{e(x["id"])}/">{e(x["name"])}</a></h3></div></article>' for x in rel)
    os.makedirs(f"p/{i['id']}", exist_ok=True)
    open(f"p/{i['id']}/index.html", "w").write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(i["name"])} · Price in Bathinda · Abhi Sales</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{e(i["name"])}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{SITE}{e(i["img"])}"><meta property="og:url" content="{url}"><meta property="og:type" content="product">
<meta name="theme-color" content="#0b4fa3"><link rel="icon" href="../../img/icon.png">{FONT}<style>{CSS}{PCSS}</style>{BEACON}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body>
<div class="cmyk"></div>{BANNER}<header class="bar"><div class="wrap"><a class="logo" href="../../"><img src="../../img/emblem.png" alt="" width="38" height="38"><b>ABHI SALES</b></a>
<nav aria-label="Sections"><a href="../../toner/">Toner finder</a><a href="../../#catalogue">Products</a><a href="../../#contact">Contact</a></nav>
<a class="btn wa" href="{e(wa("Hello Abhi Sales, please share the price of: " + i["name"], "p-" + i["id"]))}" target="_blank" rel="noopener">{SVG_WA}<span>WhatsApp</span></a></div></header>
<main class="wrap"><p class="crumb"><a href="../../">Home</a> / <a href="../../{"#clearance" if i["fire"] else "#" + (k or "catalogue")}">{e(CATNAME.get(k, "Clearance" if i["fire"] else "Products"))}</a></p>
<div class="pp"><div class="im"><img src="../../{e(i["img"])}" alt="{e(i["name"])}" width="520" height="520"></div><div>
<h1>{e(i["name"])}</h1><div class="meta">{"".join(f'<span class="{"ok" if t.startswith("In stock") else ""}">{e(t)}</span>' for t in tags if t)}</div>
<p>Price depends on quantity and stock, so we quote on WhatsApp in a few minutes. Dealers get dealer rates.</p>
<div class="cta"><a class="btn wa" href="{e(wa("Hello Abhi Sales, please share the price of: " + i["name"], "p-" + i["id"]))}" target="_blank" rel="noopener">{SVG_WA}Ask price</a><a class="btn line" href="../../go/call/">{SVG_PH}Call 94171-73298</a>{bro}</div>
{fitsh}
{f'<p style="margin-top:18px"><a href="../../{"brother-bathinda" if i["brand"]=="Brother" else "tvs-e-bathinda"}/">All {e(i["brand"])} products at the exclusive distributor in Bathinda</a></p>' if i["brand"] in ("Brother","TVS-E") else ""}
<p class="note" style="margin-top:22px">ABHI SALES · MCB Z3-03189, Street No. 2, Arya Nagar, Opp. Shree Kabir Park, Amrik Singh Road, Bathinda · Office 0164-5013298</p></div></div>
{f'<section class="blk" style="padding-top:0"><div class="head"><div><h2>More in {e(CATNAME.get(k, "this range"))}</h2></div></div><div class="grid">{relh}</div></section>' if relh else ""}
</main>{fab("Hello Abhi Sales, please share the price of: " + i["name"], "p-" + i["id"])}</body></html>''')
for i in D["items"]: ppage(i)
os.makedirs("toner", exist_ok=True)
open("toner/index.html", "w").write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Brother toner & ink finder · Abhi Sales, Bathinda</title><meta name="description" content="Find the genuine Brother toner, drum or ink bottle for your printer. Brother BC1 Partner, exclusive distributor for South Punjab. WhatsApp 94171-73298 for price.">
<link rel="canonical" href="{SITE}toner/"><meta property="og:title" content="Which toner or ink fits my Brother printer?"><meta property="og:description" content="Type your printer model and see the genuine Brother supplies. Abhi Sales, Bathinda."><meta property="og:image" content="{SITE}og.jpg">
<meta name="theme-color" content="#0b4fa3"><link rel="icon" href="../img/icon.png">{FONT}<style>{CSS}{PCSS}</style>{BEACON}</head><body>
<div class="cmyk"></div>{BANNER}<header class="bar"><div class="wrap"><a class="logo" href="../"><img src="../img/emblem.png" alt="" width="38" height="38"><b>ABHI SALES</b></a>
<nav aria-label="Sections"><a href="../#catalogue">Products</a><a href="../#offers">Offers</a><a href="../#contact">Contact</a></nav>
<a class="btn wa" href="{e(wa("Hello Abhi Sales, which toner/ink fits my printer?", "wa-toner"))}" target="_blank" rel="noopener">{SVG_WA}<span>WhatsApp</span></a></div></header>
<main class="wrap" style="padding:26px 0 50px"><h1 style="font-size:clamp(28px,5vw,44px);line-height:1.1;margin:0 0 8px;font-weight:800;font-stretch:110%">Which toner or ink fits my printer?</h1>
<p style="color:var(--mute);margin:0 0 18px;max-width:60ch">Genuine Brother toner, drums and ink bottles from Abhi Sales, Bathinda, Brother Channel 1 Partner and exclusive distributor for South Punjab. Type your printer model below.</p>{finder("../")}
<p class="note" style="color:var(--mute);font-size:14px;margin-top:22px">ABHI SALES · Amrik Singh Road, Bathinda · Call / WhatsApp 94171-73298 · Office 0164-5013298</p></main>{fab("Hello Abhi Sales, which toner/ink fits my printer?", "wa-toner-ball")}</body></html>''')
# ---- brand landing pages for local search: /brother-bathinda/ and /tvs-e-bathinda/ ----
BRANDPAGES = [
 ("brother-bathinda", "Brother", "Brother printers, toner and ink in Bathinda",
  "Brother Printer Dealer in Bathinda · Exclusive Brother Distributor for South Punjab (BC1) · Abhi Sales",
  "Abhi Sales is the Brother Channel 1 Partner (BC1) and exclusive Brother distributor for South Punjab, based in Bathinda. Laser and ink tank printers, Toner Box printers, genuine toner, drums and ink bottles, label printers and scanners, for shops, offices, schools and dealers across Bathinda and nearby towns.",
  [("Where can I buy a Brother printer in Bathinda?", "At Abhi Sales, Amrik Singh Road, Bathinda, the Brother Channel 1 Partner and exclusive Brother distributor for South Punjab. Call or WhatsApp 94171-73298 for price and stock."),
   ("Do you sell genuine Brother toner and ink?", "Yes. Only genuine Brother toner, drums and ink bottles, with company warranty. Use the toner finder at abhisales.shop/toner/ to see what fits your printer."),
   ("Do you supply dealers?", "Yes. Dealers in Bathinda, Mansa, Muktsar, Faridkot, Barnala and Moga get dealer rates. WhatsApp us for the dealer price list."),
   ("Is Brother printer service available in Bathinda?", "Yes. Bring the printer to Abhi Sales, or call 94171-73298, and we will guide you to the Brother service process.")]),
 ("tvs-e-bathinda", "TVS-E", "TVS-E keyboards, receipt printers and scanners in Bathinda",
  "TVS-E Dealer in Bathinda · Exclusive TVS-E Channel Distribution Partner · Keyboards, Receipt Printers · Abhi Sales",
  "Abhi Sales is the TVS-E Channel Distribution Partner (CDP), exclusive for the Bathinda region. Gold and Champ keyboards, wireless combos, RP thermal receipt printers, barcode scanners and dot-matrix printers and ribbons, for shops, billing counters, offices and dealers.",
  [("Where can I buy TVS-E products in Bathinda?", "At Abhi Sales, Amrik Singh Road, Bathinda, the exclusive TVS-E Channel Distribution Partner for the region. Call or WhatsApp 94171-73298 for price and stock."),
   ("Which TVS-E receipt printer should I buy for my shop?", "RP 3200 Lite for most billing counters, RP 3230 for faster printing, RP 3200 Plus for heavy daily use. Tell us your billing software and we will suggest the right one."),
   ("Do you sell the TVS Gold keyboard?", "Yes, the TVS-E Gold range including the Gold Platina wireless mechanical combo, with company warranty."),
   ("Do you supply dealers?", "Yes. Dealers in Bathinda and nearby towns get dealer rates. WhatsApp us for the dealer price list.")])]
BRANDPAGES.append(("printer-shop-bathinda", "Printer", "Printer shop in Bathinda: laser, ink tank and receipt printers",
  "Printer Shop in Bathinda · Laser, Ink Tank & Receipt Printers · Abhi Sales",
  "Looking for a printer in Bathinda? Abhi Sales on Amrik Singh Road stocks Brother laser and ink tank printers, Toner Box printers, colour printers, TVS-E receipt and label printers and dot-matrix printers, with genuine toner and ink, GST bill and company warranty, for homes, shops, offices, schools and dealers.",
  [("Which printer is best for home or students?", "An ink tank printer such as the Brother DCP-T230 or DCP-T530DW: very low cost per page, print, copy and scan. Ask us on WhatsApp 94171-73298 for today's price."),
   ("Which printer is best for an office?", "A mono laser like the Brother HL-L2440DW, or a Toner Box printer like the DCP-B7620DWB for high volume at low cost. For colour, the Brother HL-L3220CDW."),
   ("Which printer do I need for billing in my shop?", "A thermal receipt printer: TVS-E RP 3200 Lite, RP 3230 or RP 3200 Plus. We help set it up with your billing software."),
   ("Where can I buy printer toner and ink in Bathinda?", "At Abhi Sales: genuine Brother toner, drums and ink bottles. Use the toner finder at abhisales.shop/toner/ to see what fits your printer."),
   ("Do you sell printers to dealers?", "Yes. Abhi Sales is the Brother Channel 1 Partner and exclusive Brother distributor for South Punjab, and TVS-E Channel Distribution Partner for the Bathinda region. Dealers get dealer rates.")]))
def brandpage(slug, brand, h1, title, intro, faqs):
    its = [i for i in D["items"] if not i["fire"] and (i["brand"] == brand if brand != "Printer" else "printer" in i["name"].lower())]
    cards = "".join(f'<article class="item"><a class="ph" href="/p/{e(i["id"])}/"><img src="/{e(i["img"])}" alt="{e(i["name"])}" loading="lazy" width="520" height="520"></a><div class="bd"><h3><a href="/p/{e(i["id"])}/">{e(i["name"])}</a></h3></div></article>' for i in its)
    ld = [dict(LD, **{"@id": SITE + "#store"}), {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Abhi Sales", "item": SITE}, {"@type": "ListItem", "position": 2, "name": h1, "item": SITE + slug + "/"}]}]
    os.makedirs(slug, exist_ok=True)
    open(f"{slug}/index.html", "w").write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(intro[:155])}"><link rel="canonical" href="{SITE}{slug}/">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(intro[:155])}"><meta property="og:image" content="{SITE}og.jpg"><meta property="og:url" content="{SITE}{slug}/">
<meta name="theme-color" content="#0b4fa3"><link rel="icon" href="/img/icon.png">{FONT}<style>{CSS}</style>{BEACON}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body>
<div class="cmyk"></div>{BANNER}<header class="bar"><div class="wrap"><a class="logo" href="/"><img src="/img/emblem.png" alt="" width="38" height="38"><b>ABHI SALES</b></a>
<nav aria-label="Sections"><a href="/toner/">Toner finder</a><a href="/#catalogue">Products</a><a href="/#contact">Contact</a></nav>
<a class="btn wa" href="{e(wa("Hello Abhi Sales, I need " + brand + " products. Please share the price.", "wa-" + slug))}" target="_blank" rel="noopener">{SVG_WA}<span>WhatsApp</span></a></div></header>
<main class="wrap" style="padding:26px 0 50px"><p class="crumb"><a href="/">Home</a> / {e(h1)}</p>
<h1 style="font-size:clamp(28px,5vw,46px);line-height:1.08;margin:6px 0 10px;font-weight:800;font-stretch:110%">{e(h1)}</h1>
<p style="max-width:68ch;font-size:18px">{e(intro)}</p>
<p style="font-weight:700">{"Brother Channel 1 Partner (BC1) · Exclusive Distributor for South Punjab" if brand=="Brother" else "TVS-E Channel Distribution Partner (CDP) · Exclusive for the Bathinda region" if brand=="TVS-E" else "Brother BC1 Partner · TVS-E Channel Distribution Partner"} · Amrik Singh Road, Bathinda · Call / WhatsApp 94171-73298 · Office 0164-5013298</p>
<div class="cta" style="display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 26px"><a class="btn wa" href="{e(wa("Hello Abhi Sales, I need " + brand + " products. Please share the price.", "wa-" + slug))}" target="_blank" rel="noopener">{SVG_WA}Ask price on WhatsApp</a><a class="btn line" href="/go/call/">{SVG_PH}Call 94171-73298</a><a class="btn line" href="#callback">Request a call back</a><a class="btn line" href="{e(MAP)}" target="_blank" rel="noopener">Directions</a></div>
<h2 style="font-size:24px;margin:10px 0 12px">{e(brand + "s" if brand == "Printer" else brand + " products")} in stock in Bathinda</h2><div class="grid">{cards}</div>
<h2 style="font-size:24px;margin:34px 0 10px">Questions</h2>{"".join(f'<details style="background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:8px 0"><summary style="font-weight:700;cursor:pointer">{e(q)}</summary><p style="margin:8px 0 0">{e(a)}</p></details>' for q, a in faqs)}
<p style="color:var(--mute);font-size:15px;margin-top:26px">We serve shops, offices and dealers in {e(", ".join(AREAS))}.</p>
<p class="note" style="color:var(--mute);font-size:14px">ABHI SALES · MCB Z3-03189, Street No. 2, Arya Nagar, Opp. Shree Kabir Park, Amrik Singh Road, Bathinda · Call / WhatsApp 94171-73298 · Office 0164-5013298</p></main>{fab("Hello Abhi Sales, I need " + brand + " products.", "wa-ball-" + slug)}</body></html>''')
for bp in BRANDPAGES: brandpage(*bp)
urls = [SITE, SITE + "toner/"] + [SITE + bp[0] + "/" for bp in BRANDPAGES] + [f"{SITE}p/{i['id']}/" for i in D["items"]] + [f"{SITE}b/{b['slug']}/" for b in D["brochures"]]
open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
open("robots.txt", "w").write(f"User-agent: *\nDisallow: /staff/\nDisallow: /admin/\nDisallow: /s/\nDisallow: /go/\nSitemap: {SITE}sitemap.xml\n")
print("product pages", len(D["items"]), "· sitemap", len(urls))
