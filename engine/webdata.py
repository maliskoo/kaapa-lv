"""What the browser downloads of the clothes catalogue. Small pieces, each fetched only when it is needed:

    data/start.json    the first screen: counts, the most compared things, price drops, category pictures (engine/first.mjs)
    data/l/KIND.json   one kind of thing each (dresses, trainers...), packed by listpack.py: cards, filters and search.
                       kat.js downloads them in a background thread; start.json holds a fingerprint of each, so an unchanged one is not fetched again
    data/i/NNNN.json   everything about a product (links, matches, price history), 1024 parts: opening a product loads one part of about 50 KB

Run alone, it rebuilds all of this from what is already in data/ (after a change in the format):  python3 engine/webdata.py"""
import glob, hashlib, json, os, re, shutil, subprocess, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import listpack

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SHARDS = 1024
SLIM_OFFER = ("shop", "price", "ref", "refType", "sizes", "inStock")
SLIM_PRODUCT = ("id", "fam", "brand", "name", "cat", "sub", "style", "gender", "color", "hex", "code", "image")
DROP_PRODUCT = ("eans", "auto")
DROP_OFFER = ("crumbs", "gtins", "mpn")


def shard_of(pid):
    h = 0
    for c in pid:  # index.html computes the same number
        h = (h * 31 + ord(c)) & 0xFFFFFFFF
    return h % SHARDS


def toks(t):
    t = "".join(c for c in unicodedata.normalize("NFKD", (t or "").lower()) if not unicodedata.combining(c))
    return [w for w in re.split(r"[^a-z0-9\-]+", t) if len(w) > 1]


def slim(p):
    q = {k: p[k] for k in SLIM_PRODUCT if p.get(k) not in (None, "", [])}
    q["offers"] = [{k: o[k] for k in SLIM_OFFER if o.get(k) not in (None, "", {}, [])} for o in p["offers"]]
    base, extra = set(toks(f'{p.get("brand", "")} {p.get("name", "")} {p.get("code", "")}')), []
    for o in p["offers"]:  # words from the shops' own titles, for search ("sneakers", "kedas", article numbers)
        for w in toks(o.get("title", "")):
            if w not in base and w not in extra:
                extra.append(w)
    if extra:
        q["t"] = " ".join(extra)
    return q


def _write(path, obj):
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    return s


def write(live, updated, built, hist):
    ld, idir = os.path.join(DATA, "l"), os.path.join(DATA, "i")
    os.makedirs(ld, exist_ok=True)
    os.makedirs(idir, exist_ok=True)
    kinds = {}
    for p in live:
        kinds.setdefault(p.get("sub") or "citi", []).append(p)
    man = {}
    for k, l in kinds.items():
        l.sort(key=lambda p: (p.get("brand") or "", p["id"]))  # neighbours look alike: packs smaller
        man[k] = [hashlib.sha1(_write(os.path.join(ld, k + ".json"), listpack.pack([slim(p) for p in l])).encode()).hexdigest()[:10], len(l)]
    for fn in os.listdir(ld):
        if fn[:-5] not in kinds:
            os.remove(os.path.join(ld, fn))
    # full products, with their other colours and their own price history
    fam = {}
    for p in live:
        if p.get("fam"):
            fam.setdefault((p["fam"], p.get("cat")), []).append(p)
    parts = [{} for _ in range(SHARDS)]
    for p in sorted(live, key=lambda p: p["id"]):
        q = {k: v for k, v in p.items() if k not in DROP_PRODUCT}
        q["offers"] = [{k: v for k, v in o.items() if k not in DROP_OFFER and v not in (None, "", [], {})} for o in p["offers"]]
        sib = sorted(fam.get((p.get("fam"), p.get("cat")), ()), key=lambda x: x["id"])
        if len(sib) > 1:
            q["sib"] = [[x["id"], x.get("color", ""), (x.get("hex") or ["#cccccc"])[0]] for x in sib[:40]]
        h = hist.get(p["id"])
        if h:  # only the days the price moved, and the last one
            q["h"] = [x for i, x in enumerate(h) if i in (0, len(h) - 1) or x[1] != h[i - 1][1] or x[1] != h[i + 1][1]]
        parts[shard_of(p["id"])][p["id"]] = q
    for i, part in enumerate(parts):
        _write(os.path.join(idir, f"{i:04d}.json"), part)
    head = {"updated": updated, "built": built, "parts": man,
            "n": [len(live), sum(len(p["offers"]) for p in live), len({o["shop"] for p in live for o in p["offers"]})]}
    r = subprocess.run(["node", os.path.join(ROOT, "engine", "first.mjs")], input=json.dumps(head), text=True, capture_output=True)
    print(r.stdout.strip(), r.stderr.strip())
    r.check_returncode()
    # the earlier format
    shutil.rmtree(os.path.join(DATA, "d"), ignore_errors=True)
    for f in ("list.json", "delta.json", "first.json"):
        if os.path.exists(os.path.join(DATA, f)):
            os.remove(os.path.join(DATA, f))


if __name__ == "__main__":
    src = sorted(glob.glob(os.path.join(DATA, "d", "*.json"))) or sorted(glob.glob(os.path.join(DATA, "i", "*.json")))
    live = [p for f in src for p in json.load(open(f, encoding="utf-8")).values()]
    st = json.load(open(os.path.join(DATA, "stats.json"), encoding="utf-8"))
    write(live, st["updated"], st["built"], json.load(open(os.path.join(DATA, "history.json"), encoding="utf-8")))
