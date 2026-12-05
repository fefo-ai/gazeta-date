# Adună știrile din surse.json și scrie stiri.json (rulat automat de GitHub la 30 de minute)
import json, re, html, time, urllib.request
from datetime import datetime, timezone
import feedparser

UA = "Mozilla/5.0 (compatible; GazetaFefoBot/1.0; +https://fefo-apps.netlify.app)"
PE_SURSA = 15

def curat(t, n=None):
    t = html.unescape(re.sub(r"<[^>]+>", " ", t or ""))
    t = re.sub(r"\s+", " ", t).strip()
    if n and len(t) > n:
        t = t[:n].rsplit(" ", 1)[0] + "…"
    return t

def data(e):
    for k in ("published_parsed", "updated_parsed"):
        v = e.get(k)
        if v:
            return datetime.fromtimestamp(time.mktime(v), timezone.utc).isoformat()
    return ""

surse = json.load(open("surse.json", encoding="utf-8"))
stiri, ok, esuate = [], [], []
for s in surse:
    try:
        req = urllib.request.Request(s["url"], headers={"User-Agent": UA})
        raw = urllib.request.urlopen(req, timeout=20).read()
        f = feedparser.parse(raw)
        n = 0
        for e in f.entries[:PE_SURSA]:
            t = curat(e.get("title"))
            l = e.get("link", "")
            if not t or not l.startswith("http"):
                continue
            stiri.append({"t": t, "d": curat(e.get("summary") or e.get("description"), 200),
                          "l": l, "p": data(e), "s": s["n"], "c": s["cat"]})
            n += 1
        (ok if n else esuate).append(s["n"])
    except Exception as ex:
        print("EROARE", s["n"], ex)
        esuate.append(s["n"])

stiri.sort(key=lambda x: x["p"], reverse=True)
json.dump({"generat": datetime.now(timezone.utc).isoformat(), "ok": ok, "esuate": esuate, "stiri": stiri},
          open("stiri.json", "w", encoding="utf-8"), ensure_ascii=False)
print(f"{len(stiri)} știri, {len(ok)} surse ok, eșuate: {esuate}")
