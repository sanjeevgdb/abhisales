"""Pull admin-panel settings + new photos from the Abhi Sales API, then rebuild the site.
Run by .github/workflows/admin-sync.yml every ~10 minutes. Exit code 0 always; prints what changed."""
import json, os, subprocess, urllib.request
API = "https://abhisales-api.printsaathi.workers.dev"
def get(path, raw=False):
    r = urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": "abhisales-sync", "Origin": "https://abhisales.shop"}), timeout=30)
    return r.read() if raw else json.load(r)
doc = get("/site")
old = json.load(open("site_admin.json")) if os.path.exists("site_admin.json") else {}
if doc.get("rev") == old.get("rev"):
    print("no change"); raise SystemExit(0)
got = 0
for path, rev in (doc.get("imgs") or {}).items():
    if path.startswith("posts/"): continue
    if (old.get("imgs") or {}).get(path) == rev and os.path.exists("img/" + path): continue
    os.makedirs(os.path.dirname("img/" + path), exist_ok=True)
    open("img/" + path, "wb").write(get("/site/img/" + path, raw=True)); got += 1
json.dump(doc, open("site_admin.json", "w"), ensure_ascii=False, indent=1)
print("settings rev", doc.get("rev"), "· new images", got)
subprocess.run(["python3", "build.py"], check=True)
