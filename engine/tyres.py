"""Tyres: read the Latvian tyre shops, join the same tyre, write small files per size (decided by Oskars, 29 Dec 2026).

A tyre is the same item only when all of these agree: brand, model, size (with "C" for vans), load and speed index, studs,
run-flat and the carmaker's mark (AO, MO, N0, * ...). Shops publish no barcodes here, so the model name is compared after a
strict clean-up, and a pattern code (K425, SW608) may stand in for a name only when the brand has exactly one such pair.
The production year (DOT) does not split a tyre, but it is shown, and old stock never counts as "the cheapest".

  python engine/tyres.py --read SHOP --out reads/SHOP.tjson    read one shop
  python engine/tyres.py --apply reads                         merge what was read and build data/riepas
"""
import glob, html as H, json, os, re, sys, unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader as R

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TDATA = os.path.join(ROOT, "data", "riepas")
TODAY = date.today().isoformat()
KEEP_DAYS = 10   # an offer not seen for this long leaves (shops read in parts); a full pass replaces the shop's list at once
OLD_YEARS = 3    # a tyre made this many calendar years ago or earlier is "old stock"

TSHOPS = {
    "autoriepas": dict(name="Autoriepas.lv", base="https://autoriepas.lv"),
    "mmkriepas": dict(name="MMK Riepas", base="https://mmkriepas.lv"),
    "amiriepas": dict(name="AMI Riepas", base="https://amiriepas.lv", delay=10),   # 429 after 11 pages at 2 s: one page per 10 s, over two nights
    "riepucentrs": dict(name="Rīgas Riepu Centrs", base="https://www.rigasriepucentrs.lv"),
    "riepugaraza": dict(name="Riepu Garāža", base="https://www.riepugaraza.lv"),   # robots.txt: no ?page= lists, only the sitemap
    "riepubode": dict(name="Riepu Bode", base="https://riepubode.lv"),             # robots.txt asks for 5 s between pages
}
# Rīgas Riepas (rigasriepas.lv), reifen-direkt.lv, tirendo.lv: answer 403, not read. 220.lv, 1a.lv: blocked as in electronics.

SEASONS = {"summer": "v", "winter": "z", "all_season": "a", "all-season": "a"}


# ----------------------------------------------------------------------------- reading a tyre out of a title
SIZE = re.compile(r"(?<!\d)(\d{3})\s*/\s*(\d{2})\s*[- ]?\s*(?:Z?R|-)\s*(\d{2})(?!\.?\d)\s*(C(?![a-z]))?", re.I)
INDEX = re.compile(r"(?<![\w/])\(?(\d{2,3})(?:\s*/\s*(\d{2,3}))?\s?([JKLMNPQRSTHVWY])\)?(?![\w*])")
DOT = re.compile(r"\bDOT[\s:.-]*((?:19|20)\d{2}|\d{2})\b|\[((?:19|20)\d{2})(?:-(?:19|20)\d{2})?\]", re.I)
STUD = re.compile(r"\bar radz[eē]m\b|\bstudded\b|\bradžota?s?\b|\bspikes?\b|\bw/?studs\b|\bшип", re.I)
NOSTUD = re.compile(r"m[iī]kstais|radžojam|radzojam|studd?able|friction|bez radz|nordic compound", re.I)
RUNFLAT = re.compile(r"\brun[\s-]?flat\b|\brft\b|\brof\b|\bssr\b|\bzpt?\b|\bemt\b|\bdsst\b|\bhrs\b|\brsc\b|\bxrp\b", re.I)
USED = re.compile(r"tikai piekab|\blietot|\bused\b|\bdemo\b|atjaunot|\bretread|б/?у", re.I)
MARKS = {"ao", "aoe", "ao1", "mo", "moe", "mo1", "mos", "n0", "n1", "n2", "n3", "n4", "n5", "nf0", "nd0", "na0", "na5", "jlr", "ro1", "ro2", "goe", "mgt",
         "t0", "t1", "t2", "vol", "volvo", "acoustic", "poe", "por", "nc0", "ne0", "v0", "r0", "l1", "mo1a", "ncs", "pncs", "seal", "inside"}
TAIL_MARKS = MARKS | {"j", "l", "b", "k1", "lr"}   # single letters count only after the load and speed index
SAME_MARK = {"mos": "mos", "volvo": "vol", "pncs": "ncs", "inside": "seal"}
NOISE = re.compile(r"\b(?:xl|rf|reinf(?:orced)?|extra load|3pmsf|m\s*[+&]\s*s|fr|fp|mfs|rfp|rp|rpb|sfp|tl|tubeless|bsw|bl|zr|evc?|eu|"
                   r"\d{1,2}\s?pr|dot|new|jauna|riepas?|vasaras|ziemas|vissezonas|lrr|ohl?|owl|rwl|rbl|wsw)\b", re.I)

BRAND_ALIAS = {"good year": "Goodyear", "goodyear": "Goodyear", "bf goodrich": "BFGoodrich", "bfgoodrich": "BFGoodrich", "nokian tyres": "Nokian", "nokian": "Nokian",
               "falken tyres": "Falken", "momo tires": "Momo", "momo": "Momo", "gt radial": "GT Radial", "gtradial": "GT Radial", "general tire": "General",
               "general": "General", "chengshin": "Cheng Shin", "cheng shin": "Cheng Shin", "ling long": "Linglong", "linglong": "Linglong", "i link": "iLink",
               "ilink": "iLink", "black lion": "Blacklion", "road rider": "Road Rider", "roadrider": "Road Rider", "double star": "Doublestar",
               "toyo tires": "Toyo", "westlake tyres": "Westlake", "royal black": "Royal Black", "royalblack": "Royal Black", "land spider": "Landspider",
               "three a": "Three-A", "uni royal": "Uniroyal", "maxxis tyres": "Maxxis", "sailun tires": "Sailun", "star performer": "Star Performer"}
# brands whose names start a title (shops that give no brand field); extended from the shops that do
BRANDS = set("""Accelera Achilles Altenzo Annaite Antares Aosen Aplus Apollo Aptany Arivo Arisun Atlander Atlas Atturo Austone Autogreen Avon Barum BFGoodrich
Blacklion Boto Bridgestone Cachland Ceat Comforser Compasal Continental Cooper Cordiant Crossleader Crosswind Davanti Dayton Debica Delinte Diplomat Doublestar
Dunlop Duraturn Dynamo Ecovision Evergreen Falken Farroad Federal Firemax Firestone Fortuna Fortune Fronway Fulda Fullrun General Gislaved Giti Goodride Goodyear
Greentrac Gremax Grenlander Gripmax Habilead Haida Hankook Headway Hifly iLink Imperial Infinity Joyroad Kapsen Kenda Kingstar Kleber Kormoran Kumho Landsail
Landspider Lanvigator Lassa Laufenn Leao Linglong Mabor Marshal Massimo Mastersteel Matador Matrax Maxtrek Maxxis Mazzini Michelin Mileking Milever Minerva
Minnell Mirage Momo MRF Nankang Neolin Nexen Nokian Nordexx Nordman Norrsken Novex Onyx Orium Ovation Petlas Pirelli Platin Powertrac Premiorri Radar Riken
Roadcruza Roadhog Roadstone Roadx Rockblade Rosava Rotalla Rovelo Sailun Sava Sebring Semperit Sentury Sonix Sportiva Sumitomo Sunfull Sunny Sunwide Superia
Syron Taurus Tigar Tomket Torque Tourador Toyo Tracmax Trazano Triangle Tristar Unigrip Uniroyal Unistar Viking Voyager Vredestein Westlake Windforce Winrun
Yokohama Zeetex Zelda Zeta Zmax""".split()) | {"GT Radial", "Cheng Shin", "Road Rider", "Royal Black", "Star Performer", "Black Arrow"}


def plain(s):
    return unicodedata.normalize("NFKD", H.unescape(s or "")).encode("ascii", "ignore").decode().lower()


def norm_brand(b):
    k = re.sub(r"[^a-z0-9]+", " ", plain(b)).strip()
    if k in BRAND_ALIAS:
        return BRAND_ALIAS[k]
    for x in BRANDS:
        if plain(x) == k:
            return x
    return " ".join(w if len(w) <= 3 else w.capitalize() for w in H.unescape(b or "").strip().split()) if k else ""


_brand_rx = None


def split_brand(text):
    """"Trazano All Season Elite" -> ("Trazano", "All Season Elite"); brand unknown -> ("", text)."""
    global _brand_rx
    if _brand_rx is None:
        names = sorted({plain(b) for b in BRANDS} | set(BRAND_ALIAS), key=len, reverse=True)
        _brand_rx = re.compile(r"\s*(" + "|".join(re.escape(n).replace(r"\ ", r"[\s-]?") for n in names) + r")(?![a-z0-9])\s*[-:]?\s*", re.I)
    m = _brand_rx.match(plain(text)) if len(plain(text)) == len(H.unescape(text)) else _brand_rx.match(text)
    if not m:
        return "", text
    return norm_brand(re.sub(r"-", " ", m.group(1))), H.unescape(text)[m.end():]


def size_of(text):
    m = SIZE.search(text)
    if not m:
        return None
    w, h, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    # car, SUV and van tyres only: motorcycle widths end in 0, lorry rims in .5
    if w % 10 != 5 or not 125 <= w <= 395 or not 25 <= h <= 90 or not 12 <= d <= 24:
        return None
    return w, h, d, bool(m.group(4)), m.start(), m.end()


def year_of(text):
    m = DOT.search(text)
    if not m:
        return None
    y = int(m.group(1) or m.group(2))
    y = y + 2000 if y < 100 else y
    return y if 1995 <= y <= date.today().year + 1 else None


def tyre(title, brand="", model="", tail="", **extra):
    """One shop's row from its title. brand/model: when the shop gives them apart. tail: more marks (from the address)."""
    title = re.sub(r"\s+", " ", H.unescape(title)).strip()
    s = size_of(title)
    if not s:
        return None
    w, h, d, c, a, z = s
    rest = title[:a] + " | " + title[z:]
    im = None
    for im in INDEX.finditer(title[z:] + " "):
        if 60 <= int(im.group(1)) <= 130:
            break
        im = None
    li, si = extra.pop("li", None), extra.pop("si", None)
    after = ""
    if im:
        li, si = li or (im.group(1) + ("/" + im.group(2) if im.group(2) else "")), si or im.group(3)
        after = title[z:][im.end():]
        rest = title[:a] + " | " + title[z:][:im.start()] + " | " + after
    if not li or not si:
        return None
    li, si = str(li).replace(" ", ""), si.upper()
    marks_text = f"{after} {tail}"
    if USED.search(title) or USED.search(tail):
        return None
    if not brand:
        brand, rest2 = split_brand(re.sub(r"^\s*\|\s*", "", rest))
        if not brand:
            return None
        rest = rest2
    brand = norm_brand(brand)
    raw = model or rest.split(" | ")[0 if rest.split(" | ")[0].strip() else 1]
    if model:
        raw = model
    r = dict(b=brand, w=w, h=h, d=d, c=1 if (c or "/" in li) else 0, li=li, si=si)
    text = f"{raw} {marks_text}"
    y = extra.pop("dot", None) or year_of(f"{title} {tail}")
    if y:
        r["y"] = int(y)
    st = extra.pop("stud", None)
    if st is None:
        st = True if STUD.search(f"{title} {tail}") else False if NOSTUD.search(f"{title} {tail}") else None
    if st is None and extra.get("s") in ("v", "a"):
        st = False
    rf = extra.pop("rf", None)
    if rf is None:
        rf = True if RUNFLAT.search(text) else False
    toks = re.findall(r"[a-z0-9]+", re.sub(r"\([^)]*\)", " ", plain(marks_text).replace("mo-s", "mos")))
    mk = {t for t in toks if t in (TAIL_MARKS if after else MARKS)} | {t for t in re.findall(r"[a-z0-9]+", plain(raw))[1:] if t in MARKS}
    if re.search(r"(?:^|\s)\(?\*\)?(?:\s|$)", marks_text):
        mk.add("star")
    m = clean_model(raw, brand)
    if not m:
        return None
    if brand == "Sailun" and re.search(r"\bfs$", m, re.I):  # "FS" = studded at the factory
        m, st = m[:-2].strip(), True
    r["m"] = m
    if st is not None:
        r["st"] = int(st)
    if rf is not None:
        r["rf"] = int(rf)
    if mk:
        r["mk"] = " ".join(sorted({SAME_MARK.get(x, x) for x in mk}))
    r.update({k: v for k, v in extra.items() if v not in (None, "")})
    return r


def clean_model(raw, brand):
    """The model as people read it: without brand, year, studs, run-flat and carmaker marks."""
    s = re.sub(r"\s+", " ", H.unescape(raw)).strip()
    m = re.search(r"\s*\(([^()]*)\)\s*$", s)
    if m and norm_brand(m.group(1)) in BRANDS:  # "Avalon (Sailun)": the parent maker, not the model
        s = s[:m.start()]
    s = DOT.sub(" ", s)
    s = re.sub(r"\bar radz[eē]m\b|\bm[iī]kstais sast[aā]vs\b|\bradžojam[as]*\b|\bstudded\b|\bfriction\b|\bstudd?able\b", " ", s, flags=re.I)
    s = RUNFLAT.sub(" ", s)
    s = NOISE.sub(" ", s)
    b, rest = split_brand(s)
    if b == brand and rest.strip():
        s = rest
    elif plain(s).strip().startswith(plain(brand) + " "):   # a brand not in the list yet, repeated in the model
        s = s.strip()[len(brand):]
    s = re.sub(r"[()\[\]|,;]", " ", s)
    words = [w for i, w in enumerate(s.split()) if i == 0 or plain(w) not in MARKS]
    return " ".join(words).strip(" -+*/") + ("+" if words and words[-1].endswith("+") else "")


ALLSEASON = re.compile(r"all.?season|4.?season|multi.?season|season.?proof|vissezon|all.?weather|a/s\b|cross ?climate|quatrac|vector|4s\b|all.?climate", re.I)
CODE = re.compile(r"^[a-z]{1,3}\d{2,4}[a-z]{0,2}\d?$")


def model_key(m, brand=""):
    """(name, codes): "Winter i*cept RS3 (W462)" -> ("wintericept", {"rs3"...}). Word order of codes and separators do not matter."""
    s = plain(m).replace("i*", "i").replace("+", " plus ")
    s = re.sub(r"\ba\s*/\s*s\b", " allseason ", s)
    s = re.sub(r"\b([ahrm])\s*/\s*t\b", r" \1t ", s)
    s = re.sub(r"\ball[\s-]*seasons?\b", " allseason ", s)
    s = re.sub(r"\b4[\s-]*seasons?\b", " 4season ", s)
    s = re.sub(r"\bhkpl\b", "hakkapeliitta", s)
    s = re.sub(r"\bug\b", "ultragrip", s) if brand == "Goodyear" else s
    s = re.sub(r"\bseasons\b", "season", s)
    s = re.sub(r"(?<=[a-z0-9] )(i{1,3})(?![\w-])", lambda x: str(len(x.group(1))), s)   # "Winterhawke I" = "Winterhawke 1"
    t = re.findall(r"[a-z0-9]+", s)
    out = []
    for x in t:
        if out and re.fullmatch(r"[a-z]{1,3}", out[-1]) and re.fullmatch(r"\d{2,4}[a-z]{0,2}", x) and out[-1] not in ("pro", "evo", "eco", "ice", "suv"):
            out[-1] += x  # "TS 870" = "TS870"
        else:
            out.append(x)
    # "M+S", "tl" and the like are gone already; codes apart from words
    codes = frozenset(x for x in out if CODE.match(x))
    name = "".join(x for x in out if x not in codes)
    return name, codes


def link_models(keys):
    """keys: all (name, codes) of one brand. Returns {key: representative}. A shorter form joins a fuller one only if there is one."""
    keys = set(keys)
    up = {k: k for k in keys}

    def find(k):
        while up[k] != k:
            k = up[k]
        return k
    for n, c in sorted(keys, key=lambda k: (len(k[1]), k[0])):
        if n and not c:            # a name without a code: one coded form of this very name
            full = [k for k in keys if k[0] == n and k[1]]
        elif n:                    # name + some codes: one form with more codes
            full = [k for k in keys if k[0] == n and c < k[1]]
        else:                      # only codes: one named form carrying them
            full = [k for k in keys if k[0] and c <= k[1]] or [k for k in keys if not k[0] and c < k[1]]
        roots = {find(k) for k in full}
        if len(roots) == 1:
            up[find((n, c))] = roots.pop()
    return {k: find(k) for k in keys}


# ----------------------------------------------------------------------------- the shops
Polite, wildcard_rules, rule_ok = R.Polite, R.wildcard_rules, R.rule_ok


def num(s):
    s = re.sub(r"[^\d,.]", "", s or "").replace(",", ".")
    s = s.replace(".", "", s.count(".") - 1)
    return round(float(s), 2) if re.search(r"\d", s) else None


def text(s):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def lab(f, w, db):
    f, w = (f or "").strip().upper(), (w or "").strip().upper()
    db = re.sub(r"\D", "", str(db or ""))
    return f"{f if re.fullmatch('[A-G]', f) else '-'}{w if re.fullmatch('[A-G]', w) else '-'}{db if 55 <= int(db or 0) <= 80 else ''}".replace("--", "") or None


def parse_autoriepas(page):
    t = page.replace('\\"', '"').replace("\\\\", "\\")
    url = {u.rsplit("-", 2)[-2] + "-" + u.rsplit("-", 1)[-1]: u for u in re.findall(r'"url":"(https://autoriepas\.lv/lv/riepas/[^"]+)"', t)}
    out = []
    for o in re.findall(r'\{"id":\d+,"public_id":"[^{}]*?"supplier_payment_method"[^{}]*\}', t):
        try:
            x = json.loads(o)
        except ValueError:
            continue
        u = url.get(str(x["public_id"]).lower())
        if not u or not x.get("in_stock") or not x.get("price") or not x.get("aspect_ratio"):
            continue
        d = float(x["diameter"])
        r = tyre(f"{x['width']}/{x['aspect_ratio']} R{int(d) if d == int(d) else d}{'C' if x.get('commercial') else ''}", brand=x.get("brand") or x.get("manufacturer") or
                 split_brand(x["pattern"])[0], model=x["pattern"], li=x.get("load_index"), si=x.get("speed_index"), s=SEASONS.get(x.get("season")),
                 stud=x.get("studded"), rf=x.get("run_flat"), dot=x.get("dot_year"), u=u, p=round(float(x["price"]), 2), q=x.get("stock"),
                 e=lab(x.get("fuel_efficiency"), x.get("wet_grip"), x.get("noise_value")), i=x.get("image_url"), t=x["pattern"])
        if r:
            out.append(r)
    last = max([int(n) for n in re.findall(r"/lv/riepas\?page=(\d+)", page)] or [1])
    return out, last


def parse_mmkriepas(page):
    out = []
    for li in page.split('class="woocommerce-LoopProduct-link')[1:]:
        g = re.search(r'data-gtm4wp_product_data="([^"]+)"', li)
        t = re.search(r'loop-product__title">([^<]+)', li)
        if not g or not t:
            continue
        x = json.loads(H.unescape(g.group(1)))
        if x.get("stockstatus") != "instock" or not x.get("price"):
            continue
        cat = plain(x.get("item_category"))
        s = "v" if "vasaras" in cat else "a" if "vissezon" in cat else "z" if "ziemas" in cat else None
        title = text(t.group(1))
        im = re.search(r'<img[^>]+src="([^"]+)"', li)
        alt = re.search(r'\salt="([^"]*)"', li)
        if s == "z" and alt and "vissezon" in plain(alt.group(1)):
            s = "a"
        par = re.findall(r">\s*([A-G]|\d{2}|-)\s*<", li.partition('product-card-parameters">')[2][:900].split("MMK_DYNAMIC")[0])
        r = tyre(title, s=s, stud="radz" in cat or bool(STUD.search(title)), u=x["productlink"], p=round(float(x["price"]), 2), q=x.get("stocklevel"),
                 e=lab(*par[:3]) if len(par) >= 3 else None, i=im.group(1) if im else None, t=title)
        if r:
            out.append(r)
    last = max([int(n) for n in re.findall(r"/page/(\d+)/", page)] or [1])
    return out, last


def parse_amiriepas(page):
    out = []
    parts = re.split(r'(?=<div[^>]*class="image col-lg-3)', page)[1:]
    for c in parts:
        t, u, p = re.search(r'class="p-title"[^>]*>([^<]+)', c), re.search(r'href="(/product/\d+)"', c), re.search(r'class="p-price[^"]*"[^>]*>\s*([\d\s.,]+)\s*€', c)
        if not t or not u or not p:
            continue
        x = text(c)
        s = re.search(r">\s*(Vasaras|Ziemas|Vissezonas)\s*<", c)
        e = re.search(r'class="statuses.*?</div></div>', c, re.S)
        e = [text(v) for v in re.findall(r"</svg>([^<]*)<", e.group(0))] if e else []
        q = re.search(r"Pieejamība:\s*([>\d]+)", x)
        im = re.search(r'src="(https://amiriepas\.lv/migrate/image/[^"]+)"', c)
        title = text(t.group(1))
        r = tyre(title, s={"Vasaras": "v", "Ziemas": "z", "Vissezonas": "a"}.get(s.group(1)) if s else None, u="https://amiriepas.lv" + u.group(1), p=num(p.group(1)),
                 q=int(re.sub(r"\D", "", q.group(1)) or 0) if q else None, e=lab(*e[:3]) if len(e) >= 3 else None, i=im.group(1) if im else None, t=title)
        if r and r["p"]:
            out.append(r)
    last = max([int(n) for n in re.findall(r"/category/151/156\?page=(\d+)", page)] or [1])
    return out, last


def parse_riepucentrs(page):
    out = []
    for c in page.split("<li>"):
        u, n, z = re.search(r'href="(/[^"?]+)', c), re.search(r'class="product-name"><span>([^<]+)', c), re.search(r'class="real-size">([^<]+)', c)
        p, st = re.search(r'class="price">([^<]+)', c), re.search(r'class="status">([^<]+)', c)
        if not (u and n and z and p) or (st and "ietot" in st.group(1)):
            continue
        seg = u.group(1).split("/")
        name = text(n.group(1))
        im = re.search(r'<img[^>]+src="([^"]+)"', c)
        b, m = split_brand(name)
        if not b:
            k = len(seg[2].split("-"))
            b, m = " ".join(name.split()[:k]), " ".join(name.split()[k:])
        r = tyre(text(z.group(1)), brand=b, model=m, s={"vasaras-riepas": "v", "ziemas-riepas": "z"}.get(seg[1]), rf=True if RUNFLAT.search(name) else None,
                 u="https://www.rigasriepucentrs.lv" + u.group(1), p=num(p.group(1)), i=("https://www.rigasriepucentrs.lv/" + im.group(1).lstrip("/")) if im else None, t=name)
        if r and r["p"]:
            if "rf" in r and not RUNFLAT.search(name):
                del r["rf"]        # the list does not say; the shop's own page does
            if r.get("s") == "v" and "st" not in r:
                r["st"] = 0
            out.append(r)
    last = max([int(n) for n in re.findall(r"riepas\?page=(\d+)", page)] or [1])
    return out, last


def parse_riepubode(page):
    out = []
    for c in page.split('<div class="ty-card">')[1:]:
        u, b = re.search(r'href="(https://riepubode\.lv/lv/riepa/([^"]+))"', c), re.search(r'ty-card__brand">([^<]+)', c)
        n, z, p = re.search(r'ty-card__name">([^<]+)', c), re.search(r'ty-card__size">([^<]+)', c), re.search(r'ty-card__price"><b>([^<]+)', c)
        if not (u and b and n and z and p):
            continue
        slug, name = u.group(2), text(n.group(1))
        im, q = re.search(r'<img[^>]+src="([^"]+)"', c), re.search(r"Noliktavā\s*(\d+)", c)
        old = re.search(r"(?:Veca riepa|Ražota)[^\d]{0,12}((?:19|20)\d{2})", text(c))
        e = [text(x) for x in re.findall(r'<i class="ty-lab__[^>]*>([^<]*)', c)]
        title = f"{text(b.group(1))} {name}"
        if SIZE.search(name):      # "205/55R16 APLUS AERIX FS01 91V TL"
            k = tyre(name, u="x")
            name = k["m"] if k else ""
            if not name:
                continue
        sl = slug.replace("-", " ")
        tail = sl.partition(re.sub(r"\D", "", text(z.group(1)).split()[0]))[2][:80]
        van = re.match(r"\s*r\d{2}c?\s+(\d{4,6})[a-z]\b", tail)   # "109107t": the card shows only the first load index of a van tyre
        two = van and (van.group(1)[:-3] + "/" + van.group(1)[-3:] if len(van.group(1)) == 6 else van.group(1)[:-2] + "/" + van.group(1)[-2:])
        r = tyre(text(z.group(1)), brand=text(b.group(1)), model=name, tail=tail, li=two or None, u=u.group(1), p=num(p.group(1)),
                 q=int(q.group(1)) if q else None, dot=int(old.group(1)) if old else None, e=lab(*e[:3]) if len(e) >= 3 else None, i=im.group(1) if im else None, t=title)
        if r and r["p"]:
            r["sn"] = int("3pmsf" in sl.split())   # the list gives no season; the snow mark tells winter/all-season from summer
            out.append(r)
    last = max([int(n) for n in re.findall(r"/page/(\d+)", page)] or [1])
    return out, last


def parse_riepugaraza(page, url):
    m = re.search(r'\{"@type":"Product".*?"@type":"Offer".*?"price":"([\d.]+)".*?"itemCondition":"([^"]+)"', page, re.S)
    n = re.search(r'"@type":"Product","@id":"[^"]*","name":"((?:[^"\\]|\\.)*)"', page)
    if not m or not n or "Used" in m.group(2):
        return None
    name = json.loads('"' + n.group(1) + '"')
    b = re.search(r'"brand":\{"@type":"Brand","name":"([^"]+)"', page)
    x = re.sub(r"(\| ?)+", "|", re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", "|", re.sub(r"<(script|style|svg)[^>]*>.*?</\1>", " ", page, flags=re.S)))))

    def yes(*names):
        for k in names:
            g = re.search(re.escape(k) + r":?\s*\|\s*(Jā|Nē|Yes|No)\b", x)
            if g:
                return g.group(1) in ("Jā", "Yes")
        return None
    e = dict(re.findall(r'"name":"(Consumption efficiency|Wet pavement efficiency|Sound levels|Degvielas[^"]*|Sa[^"]*|Trok[^"]*|Ska[^"]*)","value":"([^"]*)"', page))
    v = list(e.values())
    im = re.search(r'"image":\["([^"]+)"', page)
    q = re.search(r"(?:Uz vietas|In stock|Noliktavā|Pasūtāms|Orderable):?\s*\|?\s*(\d+)", x)
    r = tyre(name, brand=b.group(1) if b else "", tail=" ".join(url.rsplit("/", 1)[-1].split("-")[-6:]) if "dot" in url.rsplit("/", 1)[-1] else "",
             s="v" if "/vasaras-" in url else "z" if "/ziemas-" in url else "a" if "/vissezonas-" in url else None, stud=yes("Radzes", "Ar radzēm", "Radžotas", "Radžota", "Studded"),
             rf=yes("Run flat", "Run-flat", "Runflat"), u=url, p=round(float(m.group(1)), 2), q=int(q.group(1)) if q else None,
             e=lab(*v[:3]) if len(v) >= 3 else None, i=im.group(1) if im else None, t=name)
    return r


LISTS = {
    "autoriepas": (["https://autoriepas.lv/lv/riepas"], "?page={}", parse_autoriepas),
    "mmkriepas": (["https://mmkriepas.lv/riepas/ziemas-ar-radzem/", "https://mmkriepas.lv/riepas/vissezonas-riepas/", "https://mmkriepas.lv/riepas/vasaras-riepas/",
                   "https://mmkriepas.lv/riepas/ziemas-riepas/"], "page/{}/", parse_mmkriepas),
    "amiriepas": (["https://amiriepas.lv/category/151/156"], "?page={}", parse_amiriepas),
    "riepucentrs": (["https://www.rigasriepucentrs.lv/ziemas-riepas", "https://www.rigasriepucentrs.lv/vasaras-riepas"], "?page={}", parse_riepucentrs),
}


def walk(polite, start, fmt, parse, rows, at=None):
    """All pages of one list. True when the end was reached. at: {"page": n} remembers where a long list was left."""
    n, last, empty, raw = (at or {}).get("page", 1), 1, 0, 0
    last = n
    while n <= last:
        if at is not None:
            at["page"] = n
        if polite.blocks >= 2 or polite.out_of_time():
            return False
        page = polite.get(start + (fmt.format(n) if n > 1 else ""))
        if isinstance(page, dict) and n > 1:
            break                  # past the last page
        if not isinstance(page, str):
            raw += 1
            if raw > 5:
                return False
            n += 1
            continue
        got, seen_last = parse(page)
        last = max(last, seen_last)
        if n == 1:
            R.log(polite.shop, f"{start}: {last} pages, {len(got)} tyres on the first")
        new = [r for r in got if r["u"] not in rows]
        for r in got:
            rows.setdefault(r["u"], r)
        empty = 0 if new else empty + 1
        if empty >= 12 and polite.shop == "riepucentrs":            # the shop keeps answering the same page (or only used tyres) from here on
            R.log(polite.shop, f"{start}: nothing new for 12 pages at {n} of {last}")
            if len(rows) > 200:
                return True
        n += 1
    if at is not None:
        at["page"] = 1
    return True


def wanted(want, url):
    m = re.search(r"/([^/]+)-(\d{5}r\d{2})c?-\d+$", url)
    if not m:
        return 0
    name = re.sub(r"[^a-z0-9]", "", re.sub(r"-dot\d+", "", m.group(1)))
    return want[m.group(2)] + min(want[name + m.group(2)], 5000)


def read(shop, out):
    polite = Polite(shop, TSHOPS[shop])
    rows, full, note = {}, False, {}
    state = load_state().get(shop, {})
    if polite.ok and shop in LISTS:
        starts, fmt, parse = LISTS[shop]
        if shop == "amiriepas":    # about 2,400 slow pages: goes on where the last run stopped, so its list is merged, not replaced
            at = dict(state.get("at") or {"page": 1})
            walk(polite, starts[0], fmt, parse, rows, at)
            note["at"] = at
        else:
            full = all([walk(polite, s, fmt, parse, rows) for s in starts])
    elif polite.ok and shop == "riepubode":   # one list per size, the sizes other shops list most first; sizes left over come first next time
        want = Counter()
        for r in load_rows():
            want[(r["w"], r["h"], r["d"])] += r["k"] != "riepubode"
        done = state.get("sizes", {})
        sizes = set()
        sm = polite.get("https://riepubode.lv/sitemap.xml")
        subs = re.findall(r"<loc>\s*([^<\s]+\.xml[^<\s]*)", sm or "") if isinstance(sm, str) else []
        texts = [sm or ""] + [polite.get(u) for u in subs if not re.search(r"riepa-|tire-|product", u)][:12]
        for t in texts:
            for m in re.finditer(r"/lv/riepas/w/(\d{3})/h/(\d{2})/d/(\d{2})(?=<|\s)", t if isinstance(t, str) else ""):
                w, h, d = map(int, m.groups())
                if size_of(f"{w}/{h} R{d}"):
                    sizes.add((w, h, d))
        R.log(shop, f"{len(sizes)} car sizes")
        for z in sorted(sizes, key=lambda z: (done.get("-".join(map(str, z)), ""), -want[z], z)):
            if polite.blocks >= 2 or polite.out_of_time():
                break
            if walk(polite, "https://riepubode.lv/lv/riepas/w/%d/h/%d/d/%d" % z, "/page/{}", parse_riepubode, rows):
                done["-".join(map(str, z))] = datetime.now(timezone.utc).isoformat(timespec="minutes")
        note["sizes"] = done
    elif polite.ok and shop == "riepugaraza":
        urls = []
        sm = polite.get("https://www.riepugaraza.lv/sitemap.xml")
        for u in re.findall(r"<loc>\s*([^<\s]+/tyres-[^<\s]+)", sm or ""):
            t = polite.get(u)
            urls += [x for x in re.findall(r"<loc>\s*([^<\s]+)", t or "") if re.search(r"\.lv/riepas/(?:vasaras|ziemas|vissezonas)-riepas/", x) and "/lietot" not in x]
        have = {r["u"]: r.get("c0") or "" for r in load_rows() if r["k"] == shop}
        no = {u: d for u, d in state.get("no", {}).items() if d > (date.today() - timedelta(days=12)).isoformat()}
        want = Counter()
        for r in load_rows():
            if r["k"] != shop:
                want[f"{r['w']}{r['h']}r{r['d']}"] += 1
                want[re.sub(r"[^a-z0-9]", "", plain(r["m"])) + f"{r['w']}{r['h']}r{r['d']}"] += 5000   # the very tyre another shop sells
        urls = [u for u in dict.fromkeys(urls) if u not in no]
        R.log(shop, f"{len(urls)} new tyres in the sitemap, {len(have)} known")
        left = len(urls)
        for u in sorted(urls, key=lambda u: (have.get(u, ""), -wanted(want, u))):
            if polite.blocks >= 2 or polite.out_of_time():
                break
            page = polite.get(u)
            left -= 1
            if isinstance(page, dict):
                note.setdefault("gone", []).append(u)
            elif isinstance(page, str):
                r = parse_riepugaraza(page, u)
                if r:
                    rows[u] = r
                else:
                    no[u] = TODAY
        full, note["no"] = left == 0, no
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(dict(shop=shop, date=TODAY, full=bool(full and rows), rows=list(rows.values()), note=note,
                       stats=dict(pages=polite.count, rows=len(rows), full=bool(full), blocked=polite.blocks >= 2, robots_ok=polite.ok)), f, ensure_ascii=False, separators=(",", ":"))
    R.log(shop, f"{polite.count} pages, {len(rows)} tyres, {'whole shop' if full else 'a part'}")


# ----------------------------------------------------------------------------- store, match, build
def load_state():
    try:
        return json.load(open(os.path.join(TDATA, "state.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def load_rows():
    out = []
    for f in sorted(glob.glob(os.path.join(TDATA, "offers", "*.jsonl"))):
        k = os.path.basename(f)[:-6]
        day = load_state().get(k, {}).get("date", "")
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            r["k"], r["c0"] = k, r.pop("cd", day)
            out.append(r)
    return out


def group(rows):
    """Rows of all shops -> lists of rows that are the same tyre."""
    by = defaultdict(set)
    for r in rows:
        r["_k"] = model_key(r["m"], r["b"])
        by[r["b"]].add(r["_k"])
    rep = {b: link_models(ks) for b, ks in by.items()}
    base = defaultdict(list)
    for r in rows:
        if r["_k"] == ("", frozenset()):
            continue
        base[(r["b"], rep[r["b"]][r["_k"]], r["w"], r["h"], r["d"], r["c"], r["li"].split("/")[0], r["si"], r.get("mk", ""))].append(r)
    out = []
    for g in base.values():
        for f in ("st", "rf"):     # studs, run-flat: "not said" joins a known answer only when there is one answer
            known = {r[f] for r in g if f in r}
            for r in g:
                r["_" + f] = r[f] if f in r else (next(iter(known)) if len(known) == 1 else "?" if known else 0)
        parts = defaultdict(list)
        for r in g:
            parts[(r["_st"], r["_rf"])].append(r)
        out += parts.values()
    return out


def best(offers):
    """The honest cheapest: fresh stock first, old stock only when there is nothing else."""
    lim = date.today().year - OLD_YEARS
    fresh = [o for o in offers if not (o.get("y") and o["y"] <= lim)]
    return min(fresh or offers, key=lambda o: o["p"])


def outliers(offers):
    """Prices under 40% of the other shops' middle price are typing errors or single clearance pieces: not shown."""
    if len({o["k"] for o in offers}) < 2:
        return offers
    out = []
    for o in offers:
        rest = sorted(x["p"] for x in offers if x["k"] != o["k"])
        if not rest or o["p"] >= 0.4 * rest[len(rest) // 2]:
            out.append(o)
    return out


SOFT = re.compile(r"mīkst\w* sast|ziemelvalstu|\bnordic compound\b|\bsoft compound\b")
MARKS = dict(x=re.compile(r"\bxl\b"), p=re.compile(r"\b(?:fr|rp|rpb|mfs|fsl|rfp)\b"), e=re.compile(r"\b(?:ev|elect|elt)\b"),
             n=re.compile(r"\b(?:p?ncs|contisilent|silent|acoustic)\b"), g=re.compile(r"\b(?:contiseal|seal|self ?seal|seal inside)\b"))


def words(r):
    return (r["t"] + " " + r["u"].rsplit("/", 1)[-1].replace("-", " ")).lower()


def build(rows, day=TODAY):
    shops = list(TSHOPS)
    by = defaultdict(list)
    for r in rows:
        by[(r["w"], r["h"], r["d"])].append(r["p"])
    top = {k: 6 * sorted(v)[len(v) // 2] for k, v in by.items() if len(v) >= 30}   # a 870 € budget tyre among 70 € ones is the shop's slip, not an offer
    n0 = len(rows)
    rows = [r for r in rows if r["p"] <= top.get((r["w"], r["h"], r["d"]), 1e9)]
    print(f"left out {n0 - len(rows)} prices over six times the middle of their size")
    groups = group(rows)
    vote = defaultdict(Counter)    # a model's season by all shops and sizes; MMK files many winter tyres under "all-season"
    for r in rows:
        if r.get("s") and not (r["k"] == "mmkriepas" and r["s"] == "a" and not ALLSEASON.search(r["m"])):
            vote[(r["b"], r["_k"])][r["s"]] += 1
    old = {}
    for f in glob.glob(os.path.join(TDATA, "s", "*.json")):
        for t in json.load(open(f, encoding="utf-8"))["t"]:
            old[t["id"]] = t.get("h") or []
    # what only some shops say, but is true of the whole model: the snow mark (three peaks and a snowflake) and the soft northern compound
    snow, soft = defaultdict(Counter), defaultdict(Counter)
    for r in rows:
        x = words(r)
        if "3pmsf" in x or r["k"] == "riepubode":
            snow[(r["b"], r["_k"])]["3pmsf" in x] += 1
        if r["k"] == "amiriepas" or SOFT.search(x):
            soft[(r["b"], r["_k"])][bool(SOFT.search(x))] += 1
    sizes, ids, total, compared, pairs = defaultdict(list), set(), 0, 0, Counter()
    for g in groups:
        per = {}
        for r in sorted(g, key=lambda r: r["p"]):   # one offer per shop and age: the cheapest
            per.setdefault((r["k"], bool(r.get("y") and r["y"] <= date.today().year - OLD_YEARS)), r)
        offers = outliers(sorted(per.values(), key=lambda r: r["p"]))
        if not offers:
            continue
        a = max(g, key=lambda r: (r["k"] != "autoriepas", len(model_key(r["m"])[0]), not r["m"].isupper(), len(r["m"])))
        name = a["m"]
        if name.isupper() and len(name) > 5:
            name = " ".join(w if re.search(r"\d", w) or len(w) <= 3 else w.capitalize() for w in name.split())
        season = sum((vote[k] for k in {(r["b"], r["_k"]) for r in g}), Counter())
        s = season.most_common(1)[0][0] if season else "z" if any(r.get("sn") for r in g) else "v" if any(r.get("sn") == 0 for r in g) else "z" if any(r.get("s") for r in g) else ""
        if s == "z" and ALLSEASON.search(name):
            s = "a"
        flag = ("s" if any(r["_st"] == 1 for r in g) else "") + ("r" if any(r["_rf"] == 1 for r in g) else "") + ("c" if a["c"] else "")
        li = max((r["li"] for r in g), key=len)
        id0 = R.slug(f"{a['b']} {name} {a['w']} {a['h']} r{a['d']} {li} {a['si']} {a.get('mk', '')} {flag}")[:90]
        i, n = id0, 2
        while i in ids:
            i, n = f"{id0}-{n}", n + 1
        ids.add(i)
        ks = {(r["b"], r["_k"]) for r in g}
        sw, sf = sum((snow[k] for k in ks), Counter()), sum((soft[k] for k in ks), Counter())
        if s in ("z", "a") and sw[True] and (sw[True] * 4 > sw[False] or s == "z") or sw[True] > sw[False]:
            flag += "w"
        if s == "z" and "s" not in flag and sf[True] > sf[False]:
            flag += "m"
        said = [words(r) for r in g if r["k"] in ("amiriepas", "mmkriepas", "riepubode")]
        flag += "".join(c for c, rx in MARKS.items() if said and 2 * sum(bool(rx.search(x)) for x in said) >= len(said))
        lo = best(offers)["p"]
        h = list(old.get(i, []))
        if h and h[-1][0] == day:
            h[-1] = [day, lo]
        elif not h or h[-1][1] != lo:
            h.append([day, lo])
        ns = len({o["k"] for o in offers})
        total, compared = total + 1, compared + (ns > 1)
        for x in {o["k"] for o in offers}:
            pairs[x] += ns > 1
        e = Counter(r["e"] for r in g if r.get("e"))
        im = next((r["i"] for k in ("riepubode", "autoriepas", "amiriepas", "riepugaraza", "riepucentrs", "mmkriepas") for r in g if r["k"] == k and r.get("i") and "no-image" not in r["i"]), "")
        t = dict(id=i, b=a["b"], m=name, li=li, si=a["si"], s=s, f=flag, k=a.get("mk", ""), e=e.most_common(1)[0][0] if e else "", i=im, h=h[-60:],
                 o=[[shops.index(o["k"]), o["p"], o["u"], o.get("q") or 0, o.get("y") or 0, o["t"] if o["t"] != name else ""] for o in offers])
        sizes[(a["w"], a["h"], a["d"])].append({k: v for k, v in t.items() if v != ""})
    sdir = os.path.join(TDATA, "s")
    os.makedirs(sdir, exist_ok=True)
    keep, index = set(), []
    for (w, h, d), ts in sorted(sizes.items()):
        ts.sort(key=lambda t: (-len({o[0] for o in t["o"]}), min(o[1] for o in t["o"])))
        fn = f"{w}-{h}-{d}.json"
        keep.add(fn)
        with open(os.path.join(sdir, fn), "w", encoding="utf-8") as f:
            json.dump({"t": ts}, f, ensure_ascii=False, separators=(",", ":"))
        index.append([w, h, d, len(ts), sum(len({o[0] for o in t["o"]}) > 1 for t in ts), min(o[1] for t in ts for o in t["o"])])
    for f in os.listdir(sdir):
        if f not in keep:
            os.remove(os.path.join(sdir, f))
    st = load_state()
    meta = dict(updated=datetime.now(timezone.utc).isoformat(timespec="seconds"), tyres=total, compared=compared,
                shops=[dict(id=k, name=v["name"], url=v["base"], n=sum(r["k"] == k for r in rows), c=pairs[k], date=st.get(k, {}).get("date", "")) for k, v in TSHOPS.items()], sizes=index)
    with open(os.path.join(TDATA, "sizes.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))
    print(f"tyres: {total} in {len(index)} sizes, compared {compared}; per shop {dict(pairs)}")
    try:
        import tyre_pages
        tyre_pages.write(meta, sizes)
    except ImportError:
        pass
    return meta


def apply(folder):
    state = load_state()
    rows = defaultdict(dict)
    for r in load_rows():
        rows[r.pop("k")][r["u"]] = r
    cut = (date.today() - timedelta(days=KEEP_DAYS)).isoformat()
    for path in sorted(glob.glob(os.path.join(folder, "**", "*.tjson"), recursive=True)):
        d = json.load(open(path, encoding="utf-8"))
        k, had = d["shop"], rows[d["shop"]]
        fresh = {r["u"]: dict(r, c0=d["date"]) for r in d["rows"]}
        if not fresh:
            print(f"[{k}] nothing read: earlier prices stay")
        elif d["full"] and k != "riepugaraza" and len(fresh) < 0.5 * len(had):
            print(f"[{k}] read {len(fresh)} of {len(had)} known tyres: looks broken, merged instead of replaced")
            had.update(fresh)
        elif d["full"] and k != "riepugaraza":
            rows[k] = fresh
        else:
            had.update(fresh)
        for u in d["note"].get("gone", []):
            rows[k].pop(u, None)
        s = state.setdefault(k, {})
        s.update({x: v for x, v in d["note"].items() if x != "gone"})
        if fresh:
            s["date"] = d["date"]
        s["stats"] = d["stats"]
    os.makedirs(os.path.join(TDATA, "offers"), exist_ok=True)
    for k, rs in rows.items():
        day = state.get(k, {}).get("date", TODAY)
        with open(os.path.join(TDATA, "offers", k + ".jsonl"), "w", encoding="utf-8") as f:
            for u in sorted(rs):
                r = {x: v for x, v in rs[u].items() if not x.startswith("_") and x != "k"}
                c = r.pop("c0", day)
                if c < cut:
                    continue
                if c != day:
                    r["cd"] = c
                f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
    with open(os.path.join(TDATA, "state.json"), "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, separators=(",", ":"))
    build(load_rows())


if __name__ == "__main__":
    a = sys.argv
    if "--read" in a:
        read(a[a.index("--read") + 1], a[a.index("--out") + 1])
    elif "--apply" in a:
        os.makedirs(TDATA, exist_ok=True)
        apply(a[a.index("--apply") + 1])
    elif "--build" in a:
        build(load_rows())
