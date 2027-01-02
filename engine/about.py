"""Numbers and examples for the information pages (about.html, ka-salidzinam.html), for all four sections in one small file.
Reads what the four readers have already written, writes data/par.json. Run after any of them: python3 engine/about.py"""
import json, os, re, glob
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
def J(p, d=None):
    try: return json.load(open(os.path.join(R, p), encoding="utf-8"))
    except Exception: return d
ESH = {"m79": "M79", "euronics": "Euronics", "dateks": "Dateks", "1a": "1a.lv", "rdveikals": "RD Electronics", "aio": "AIO", "itworkshop": "ITworkshop", "ksenukai": "Ksenukai", "electrobase": "Electro Base", "smartech": "Smartech", "masterfoto": "Master Foto", "balticdata": "Baltic Data", "multicore": "Multicore", "proline": "Proline", "bite": "Bite"}
def one(of):
    """cheapest price of every shop, cheapest first"""
    b = {}
    for s, p in of:
        if p and (s not in b or p < b[s]): b[s] = p
    return sorted(([s, round(p, 2)] for s, p in b.items()), key=lambda x: x[1])
def pick(c, least):
    """an example worth showing: many shops, a clear but believable difference"""
    c = [x for x in c if len(x["o"]) >= least and x["img"] and 1.12 <= x["o"][-1][1] / x["o"][0][1] <= 1.75 and x["o"][0][1] >= 8]
    c.sort(key=lambda x: (-min(len(x["o"]), 6), -(x["o"][-1][1] / x["o"][0][1]), x["name"])); return c[0] if c else None
old = J("par.json", {}) or {}; rows, lines = [], []
def add(i, products, compared, shops, offers, ex, day):
    rows.append(dict(id=i, products=products, compared=compared, shops=shops, offers=offers, day=str(day)[:10]))
    if ex: lines.append(dict(id=i, **ex))
# clothes
s = J("stats.json")
if s: add("apgerbi", s["products"], s["comparable"], s["shops"], s["offers"], pick([dict(name=x["name"], note=x.get("color", ""), img=x["img"], href="./#p-" + x["id"], o=one((o["shop"], o["price"]) for o in x["offers"])) for x in s.get("examples", [])], 4), s["updated"])
# electronics
e = J("elektronika/list.json")
if e:
    P = e["products"]; two = [p for p in P if len({o["shop"] for o in p["offers"]}) > 1]; tidy = lambda n: re.sub(r"\s+-\s+[^-]*$", "", n).strip(" ,|")
    add("elektronika", len(P), len(two), len({o["shop"] for p in P for o in p["offers"]}), sum(len(p["offers"]) for p in P), pick([dict(name=tidy(p["name"]), note="kods " + p["mpn"], img=p.get("image"), href="e/" + p["id"] + ".html", o=one((ESH.get(o["shop"], o["shop"]), o["price"]) for o in p["offers"])) for p in two if p["name"] == p["name"].strip() and not p["name"].isupper() and "&" not in p["name"] and len(tidy(p["name"])) < 46], 4), e["updated"])
# tyres: the most asked size
t = J("riepas/sizes.json"); z = J("riepas/s/205-55-16.json")
if t:
    N = [x["name"] for x in t["shops"]]; c = []
    for x in (z or {}).get("t", []): c.append(dict(name=f'{x["b"]} {x["m"]}', note=f'205/55 R16 {x["li"]}{x["si"]}', img=x.get("i"), href="riepas.html", o=one((N[o[0]], o[1]) for o in x["o"])))
    add("riepas", t["tyres"], t["compared"], len([x for x in t["shops"] if x["n"]]), sum(x["n"] for x in t["shops"]), pick(c, 4), t["updated"])
# beauty
b = J("skaistums/index.json")
if b:
    N = {x["id"]: x["name"] for x in b["shops"]}; c, n = [], 0
    for f in glob.glob(os.path.join(R, "skaistums/c/*.json")):
        for x in J(f, []) or []:
            for v in x["x"]:
                n += len(v[5]); c.append(dict(name=f'{x["b"]} {x["n"]}', note=", ".join(q for q in (v[1], v[2]) if q), img=v[4], href="skaistums.html", o=one((N.get(o[0], o[0]), o[1]) for o in v[5])))
    c = [x for x in c if len(x["name"]) < 40]; add("skaistums", b["items"], b["compared"], len([x for x in b["shops"] if x["n"]]), n, pick(c, 4) or pick(c, 3) or pick(c, 2), b["updated"])
if len(rows) == 4 or not old: json.dump(dict(rows=rows, lines=lines, products=sum(r["products"] for r in rows), offers=sum(r["offers"] for r in rows), shops=sum(r["shops"] for r in rows), compared=sum(r["compared"] for r in rows)), open(os.path.join(R, "par.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
for r in rows: print(r)
for l in lines: print(l["id"], l["name"], "|", l["note"], l["o"])
