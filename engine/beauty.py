"""Beauty: makeup, skin care, perfume, hair and body care, compared by barcode (decided by Oskars, 30 Dec 2026).

One item is one barcode (EAN): the same shade in the same size. Names are never used to join shops, only to catch a wrong
barcode: when two shops print the same code but the brand or the size disagrees, the offer that stands alone is left out.
Shades and sizes of one product are shown together (a "family": Notino's product page, or Douglas's master product).

  python engine/beauty.py --read SHOP --out reads/SHOP.bjson    read one shop
  python engine/beauty.py --apply reads                         merge what was read and build data/skaistums
  python engine/beauty.py --build                               build again from what is saved
"""
import glob
import json
import os
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from html import escape, unescape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader as R  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BDATA = os.path.join(ROOT, "data", "skaistums")
TODAY = date.today().isoformat()
KEEP_DAYS = 14     # an offer not seen for this long leaves
NO_DAYS = 30       # a page without a usable barcode is not opened again for this long
SITE = "https://kaapa.lv"

BSHOPS = {
    # Notino: five product sitemaps by type; every shade or size on a page has its own barcode, price and colour
    "notino": dict(name="Notino", base="https://www.notino.lv", link="https://www.notino.lv"),
    # MAKEUP: category pages list 36 items with prices; the item's own page adds the barcode of the variant shown first
    "makeup": dict(name="MAKEUP", base="https://makeup.lv", link="https://makeup.lv"),
    # Douglas: category pages carry the barcode without its last (check) digit, which is computed
    "douglas": dict(name="Douglas", base="https://www.douglas.lv", link="https://www.douglas.lv"),
    # Drogas: the item's own page carries the barcode; lists with ?page= are not for robots (robots.txt), the sitemap is
    "drogas": dict(name="Drogas", base="https://www.drogas.lv", link="https://www.drogas.lv"),
}

# ----------------------------------------------------------------------------- what the section covers
def fold(s):
    """Lower case without the Latvian marks, so "Skropstu tušas" and the address part "skropstu-tusas" read the same."""
    return unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower().replace("-", " ")


GROUPS = [("grims", "Grims"), ("seja", "Sejas kopšana"), ("smarzas", "Smaržas"), ("mati", "Mati"), ("kermenis", "Ķermenis")]
KINDS = [  # id, group, name, words; within the shop's own group the first match wins
    ("skropstu-tusa", "grims", "Skropstu tušas", r"skropstu tuš|mascara"),
    ("uzacim", "grims", "Uzacīm", r"uzac|\bbrow"),
    ("acu-enas", "grims", "Acu ēnas", r"acu ēn|ēnu palet|eye ?shadow"),
    ("acu-laineri", "grims", "Acu zīmuļi un laineri", r"acu (kontūr\w* )?zīmul|acu (kontūr\w* )?lain|acu kontūr|eye ?liner|kajal"),
    ("skropstas", "grims", "Skropstām", r"skropst"),
    ("lupu-krasas", "grims", "Lūpu krāsas", r"lūpu krās|lūpu tint|lipstick|lūpu pomād"),
    ("lupu-zimuli", "grims", "Lūpu zīmuļi", r"lūpu (kontūr\w* ?)?zīmul|lūpu kontūr|lip ?liner"),
    ("lupu-spidumi", "grims", "Lūpu spīdumi un eļļas", r"lūpu (spīd|eļļ)|lip (gloss|oil)"),
    ("lupu-balzami", "grims", "Lūpu balzami", r"lūpu (balzam|kopš|mask|skrub|pīling|serum)|lūpām|lip balm"),
    ("korektori", "grims", "Korektori", r"korektor|konsīler|concealer|maskējoš"),
    ("bazes", "grims", "Bāzes un fiksatori", r"(grima|meikap|make-?up|dekoratīvās kosmētikas|toņa|tonālā|acu ēnu|zem) \w* ?bāz|grima bāz|bāze (grim|zem)|praimer|primer|fiksē|fiksāt|setting"),
    ("tonalie", "grims", "Tonālie krēmi", r"tonāl|toņ\w* krēm|grima pamat|foundation|\b(bb|cc|dd)\b"),
    ("puderi", "grims", "Pūderi", r"pūder|powder"),
    ("vaigiem", "grims", "Vaigu sārtumi un bronzeri", r"vaigu|sārtum|bronz|iluminat|izgaismo|hailait|highlight|kontūrēš|blush|mirdzum"),
    ("nagu-lakas", "grims", "Nagu lakas", r"nagu|nagiem|manikīr|gēla lak|gēllak"),
    ("paletes", "grims", "Paletes un komplekti", r"palet|komplekt"),
    ("otas", "grims", "Otas un sūkļi", r"\bota|\botas|\botu|sūkl|švamm|brush"),
    ("spf", "seja", "Saules aizsardzība", r"saules aizsardz|sauļoš|pret saul|\bspf ?\d|pašiedeg|sun ?(screen|protect)"),
    ("acu-kremi", "seja", "Ādai ap acīm", r"acu krēm|ap acīm|acu zon|acu serum|acu mask|acu gēl|zem acīm|eye cream"),
    ("serumi", "seja", "Serumi", r"serum|eliksīr|koncentrāt|ampul|booster"),
    ("sejas-maskas", "seja", "Maskas", r"mask"),
    ("tirisana", "seja", "Attīrīšana un toniki", r"attīr|tīrī|mazgāš|micel|grima noņ|noņemš|noņēm|toni[kz]|pīling|skrub|eksfoli|putas"),
    ("kremi", "seja", "Sejas krēmi", r"krēm|fluīd|emulsij|losjon|sejas eļļ|eļļ|gēl|želej|balzam|mitrin"),
    ("smarzas-komplekti", "smarzas", "Smaržu komplekti", r"komplekt|dāvanu|\bset\b"),
    ("smarzas-viriesiem", "smarzas", "Vīriešu smaržas", r"vīriešu|vīriešiem|for men|pour homme|\bmen\b"),
    ("smarzas-sievietem", "smarzas", "Sieviešu smaržas", r"sieviešu|sievietēm|for women|pour femme"),
    ("smarzas-unisex", "smarzas", "Unisex smaržas", r"unisex|nišas|parfīm|parfim|smarž|tualetes ūden|odekolon|eau de"),
    ("sampuni", "mati", "Šampūni", r"šampūn|shampoo"),
    ("matu-krasas", "mati", "Matu krāsas", r"matu krās|krās\w* mati|tonēj|oksid|pigment|matu krāso"),
    ("matu-maskas", "mati", "Matu maskas", r"mask"),
    ("kondicionieri", "mati", "Kondicionieri un balzami", r"kondicion|balzam|skaloš|conditioner"),
    ("matu-veidosana", "mati", "Veidošana", r"veidoš|\blak[au]s?\b|matu lak|putas|vask|pomād|pasta|\bmāl|termo|karstum|fiksāc|gēl|želej|sprej|pūder"),
    ("matu-ellas", "mati", "Matu eļļas un serumi", r"eļļ|serum|losjon|krēm|ampul|fluīd|kopš"),
    ("dezodoranti", "kermenis", "Dezodoranti", r"dezodor|antiperspir|pretsviedr"),
    ("dusai", "kermenis", "Dušai un vannai", r"duš|vann|ziep|shower|mazgāš"),
    ("rokam", "kermenis", "Rokām un kājām", r"roku|rokām|kāju|kājām|pēdu|pēdām"),
    ("kermena-kremi", "kermenis", "Ķermeņa krēmi un losjoni", r"ķermeņa|ķermenim|losjon|pieni|sviest|eļļ|krēm|balzam|skrub"),
]
KIND = {k: (g, n, re.compile(fold(rx))) for k, g, n, rx in KINDS}
TOP = [  # the shop's own section -> our group
    ("smarzas", r"smarž|parfim|parfīm|smarzas"),
    ("mati", r"^mati|matu|\bmati\b"),
    ("grims", r"dekorat|make ?up|grims|kosmetika (acim|lupam|sejai|nagiem)|\bacis\b|\blūpas\b|\bnagi\b|\bnagiem\b"),
    ("kermenis", r"ķermen|kermen|vanna|roku|kāju|dezodor"),
    ("seja", r"sej|ādas kopš|dermo"),
]
TOP = [(g, re.compile(fold(rx))) for g, rx in TOP]
# Not beauty, or not a new full product: left out by the shop's section or the name
OUT = re.compile(fold(r"erotik|erotisk|vibrat|dildo|lubrik|seksa|\bseks|masturb|prezerv|intīmpre|intīma higi|uztura bagāt|diētisk|zobu|mutes dobum|zobiem|"
                      r"dzīvniek|suņiem|kaķiem|\bsvece|aromātisk\w* (svec|nūj|lamp)|mājas (aromāt|smarž)|difuzor|gaisa atsvaid|auto smarž|matu (žāvēt|fēn|taisnot|griežam)|"
                      r"\bfēn[sui]\b|lokšķēr|epilator|skuvekl|\bautiņ|rotaļ|apģērb|higiēniskās|tampon|inkontinen"))
WORN = re.compile(fold(r"\btester|paraug|\bsample|bojāt\w* (iepak|kast)|bez (kast|iepak)|\bdemo\b|\bvial\b|atlējum"))
MOVE = [("dezodoranti", r"dezodor|antiperspir"), ("dusai", r"dušas|dušai|vannas"), ("kermena-kremi", r"ķermeņa (losjon|krēm|pien|eļļ|sviest|sprej)|losjon")]   # scented care filed under perfume
MOVE = [(k, re.compile(fold(rx))) for k, rx in MOVE]


def kind(crumbs, text, gender=""):
    """The shop's own section path and the item's description -> our kind id, or None when it is not something we cover."""
    crumbs = [fold(c) for c in crumbs if c]
    text, last, path = fold(text), crumbs[-1] if crumbs else "", " > ".join(crumbs)
    if OUT.search(path + " " + text):
        return None
    top = crumbs[0] if crumbs else ""
    if re.search(r"viries|dermo|mate |bern|jaunum", top) or not top:
        top = path
    group = next((g for g, rx in TOP if rx.search(top)), None) or next((g for g, rx in TOP if rx.search(path)), None)
    if group == "smarzas":
        for k, rx in MOVE:
            if rx.search(last) or rx.search(text):
                return k
        if KIND["smarzas-komplekti"][2].search(last + " " + text):
            return "smarzas-komplekti"
        if gender in ("man", "woman", "unisex"):
            return {"man": "smarzas-viriesiem", "woman": "smarzas-sievietem", "unisex": "smarzas-unisex"}[gender]
        last = path + " " + text
    if group == "seja" and re.search(r"lupu|lupam", last):
        return "lupu-balzami"
    for where in (last, text):   # the section's own name is surer than the description
        for k, g, _, _ in KINDS:
            if (g == group or group is None and g != "smarzas") and where and KIND[k][2].search(where):
                return k
    return None


# ----------------------------------------------------------------------------- barcodes, brands, sizes
def ean(v):
    """One barcode in one form: 13 digits, or 8 for a short code (some shops pad those with zeros). None when the check digit is wrong."""
    d = re.sub(r"\D", "", str(v or ""))
    if not 8 <= len(d) <= 14 or set(d) == {"0"}:
        return None
    d = d.zfill(14)
    if sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(d)) % 10:
        return None
    if d[0] != "0":
        return None
    d = d[1:]
    if d.startswith("00000"):
        return None if d[5] in "02" else d[5:]
    return None if d[0] == "2" or d.startswith("02") or d.startswith("04") else d  # the shop's own in-store codes


def ean12(v):
    """Douglas prints a barcode without its check digit: compute it."""
    d = re.sub(r"\D", "", str(v or ""))
    if not 7 <= len(d) <= 12 or set(d) <= {"0"}:
        return None
    d = d.zfill(12)
    return ean(d + str(-sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(d)) % 10))


def plain(s):
    s = unicodedata.normalize("NFKD", unescape(str(s or ""))).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s.replace("'", "").replace("`", ""))).strip()


def tidy(s):
    s = re.sub(r"[\u200b-\u200f\u202a-\u202e\ufeff]", "", unescape(str(s or "")))
    return re.sub(r"\s+", " ", s.replace("`", "’").replace("´", "’").replace("'", "’")).strip(" ,;-")


BRAND_TAIL = re.compile(r" (paris|new york|cosmetics?|professional|professionals|makeup|make up|london|milano|beauty|parfums?|laboratoires?|skincare|skin care|hair|italy|germany)$")
BRAND_ALIAS = {"loreal": "loreal", "loreal paris": "loreal", "ysl": "yves saint laurent", "yves saint laurent ysl": "yves saint laurent", "armani": "giorgio armani", "emporio armani": "giorgio armani",
               "nyx": "nyx", "boss": "hugo boss", "d g": "dolce gabbana", "dolce and gabbana": "dolce gabbana", "ferragamo": "salvatore ferragamo", "lauder": "estee lauder",
               "revolution": "makeup revolution", "mac cosmetics": "mac", "m a c": "mac", "clarins paris": "clarins", "dior": "dior", "christian dior": "dior", "max factor x": "max factor",
               "loccitane en provence": "loccitane", "ives rocher": "yves rocher", "marc jacobs fragrances": "marc jacobs"}
BRAND_SHOW = {"mac": "MAC", "nyx": "NYX Professional Makeup", "loreal": "L’Oréal Paris", "yves saint laurent": "Yves Saint Laurent", "dior": "Dior", "svr": "SVR", "isadora": "IsaDora", "cerave": "CeraVe",
              "lancome": "Lancôme", "estee lauder": "Estée Lauder", "hugo boss": "Hugo Boss", "dkny": "DKNY", "opi": "OPI", "chi": "CHI", "ghd": "ghd", "gosh": "GOSH", "makeup revolution": "Makeup Revolution",
              "benefit": "Benefit", "loccitane": "L’Occitane", "avene": "Avène", "uriage": "Uriage", "rituals": "Rituals", "pupa": "Pupa", "bioderma": "Bioderma", "giorgio armani": "Giorgio Armani"}


def brand_key(b):
    k = plain(b)
    k = BRAND_ALIAS.get(k, k)
    while BRAND_TAIL.search(k) and len(BRAND_TAIL.sub("", k)) >= 3:
        k = BRAND_TAIL.sub("", k)
    return BRAND_ALIAS.get(k, k)


def brand_same(a, b):
    a, b = brand_key(a), brand_key(b)
    if not a or not b:
        return True
    return a == b or a.startswith(b) or b.startswith(a) or a.replace(" ", "") == b.replace(" ", "") or bool({w for w in a.split() if len(w) > 3} & {w for w in b.split() if len(w) > 3})


def brand_show(names):
    """The nicest spelling among the shops' ones (not all capitals when another exists)."""
    k = brand_key(names[0])
    if k in BRAND_SHOW:
        return BRAND_SHOW[k]
    good = [n for n, _ in Counter(tidy(n) for n in names if n).most_common() if not (n.isupper() and len(n) > 4) and not (n.islower())]
    n = good[0] if good else tidy(names[0])
    return n if good or len(n) <= 3 else " ".join(w if len(w) <= 2 else w[0].upper() + w[1:].lower() for w in n.split())


AMOUNT = re.compile(r"(?<![\w.,])(\d{1,4}(?:[.,]\d{1,2})?)\s*(ml|g|gr|l|kg|mg|gab)\b\.?", re.I)


def amount(s):
    """"50 ml" -> (50.0, "ml"); litres and kilograms become ml and g. None when nothing (or several packs) is written."""
    s = str(s or "")
    if re.search(r"\d\s*[x×]\s*\d|\d\s*ml\s*\+|\+\s*\d", s):
        return None
    m = AMOUNT.search(s)
    if not m:
        return None
    v, u = float(m.group(1).replace(",", ".")), m.group(2).lower()
    if u in ("l", "kg"):
        v, u = v * 1000, {"l": "ml", "kg": "g"}[u]
    if u == "mg":
        v, u = v / 1000, "g"
    return (round(v, 2), "g" if u == "gr" else u) if v > 0 else None


def show_amount(a):
    return "" if not a else f"{a[0]:g}".replace(".", ",") + " " + a[1]


def same_amount(a, b):
    """Shops round ("7 ml" and "7.2 ml") and mix ml with g; a real other size differs by far more."""
    if not a or not b or "gab" in (a[1], b[1]):
        return True
    lo, hi = sorted((a[0], b[0]))
    return hi <= lo * 1.2


def strip_brand(name, brand):
    """"Maybelline Lash Sensational" sold by "Maybelline New York" -> "Lash Sensational"."""
    n, words = tidy(name), plain(brand).split()
    toks = n.split()
    i = 0
    while toks[i:] and words and plain(toks[i]) and plain(toks[i]).split()[0] in words + ["by"]:
        i += 1
    rest = " ".join(toks[i:]).strip(" -,")
    return rest if len(rest) > 2 else n


def shade_of(s):
    """"(tonis) 003 Passion Juice 6,6 ml" -> "003 Passion Juice"."""
    s = re.sub(r"\((?:tonis|tonī|krāsa|smarža|aromāts)\)", " ", tidy(s), flags=re.I)
    s = AMOUNT.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip(" ,-;/")[:60]


# ----------------------------------------------------------------------------- pages
def ld_blocks(html):
    out = []
    for m in re.finditer(r"<script[^>]*ld\+json[^>]*>(.*?)</script>", html, re.S):
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        out += d if isinstance(d, list) else [d] + (d.get("@graph") or [])
    return [d for d in out if isinstance(d, dict)]


def crumbs_of(html):
    for d in ld_blocks(html):
        if d.get("@type") == "BreadcrumbList":
            names = []
            for x in d.get("itemListElement") or []:
                it = x.get("item")
                names.append(tidy(x.get("name") or (it.get("name") if isinstance(it, dict) else "")))
            return [n for n in names if n and n.lower() not in ("sākumlapa", "sākums", "home", "makeup", "drogas")]
    return []


def notino_page(html, url):
    """Every shade and size of one product page -> rows."""
    m = re.search(r'__APOLLO_STATE__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return None
    try:
        st = json.loads(m.group(1))
    except ValueError:
        return None
    prod = next((v for k, v in st.items() if k.startswith("CatalogProduct:")), None)
    if not prod:
        return None
    path = prod.get("url") or re.sub(r"^https?://[^/]+", "", url)
    mine = {x.get("__ref") for x in prod.get("variants") or [] if isinstance(x, dict) and x.get("__ref")}
    brand = (st.get((prod.get("brand") or {}).get("__ref", ""), {}) or {}).get("name") or ""
    if not brand:
        ld = next((d for d in ld_blocks(html) if d.get("@type") == "Product"), {})
        brand = (ld.get("brand") or {}).get("name") or ""
    crumbs, rows = crumbs_of(html), []
    for k, v in st.items():
        if not k.startswith("CatalogVariant:") or (mine and k not in mine):
            continue
        e, price = ean(v.get("eanCode")), (v.get("price") or {}).get("value")
        info = v.get("additionalInfo") or ""
        if not e or not price or (v.get("price") or {}).get("currency", "EUR") != "EUR" or WORN.search(fold(info + " " + str(v.get("additionalText") or ""))):
            continue
        par, att = v.get("parameters") or {}, v.get("attributes") or {}
        q = amount(f'{par.get("package") or par.get("amount") or ""} {par.get("unit") or ""}') or amount(info)
        sub = tidy(v.get("variantName") or prod.get("annotation"))
        kd = kind(crumbs, f'{sub} {v.get("name") or ""}', v.get("gender") or prod.get("gender") or "")
        if not kd:
            continue
        ok = (v.get("availability") or {}).get("state") == "CanBeBought"
        img = ((v.get("media") or {}).get("mainImage") or {}).get("src") or ""
        r = dict(e=e, b=tidy(brand), n=strip_brand(v.get("name") or prod.get("collection") or "", brand), t=sub, v=tidy((att.get("Shade") or {}).get("name")) or shade_of(info),
                 q=show_amount(q), k=kd, g=path, u=v.get("url") or path, p=round(float(price), 2), i=f"https://cdn.notinoimg.com/order_2k/{img}" if img else "", s=1 if ok else 0, d=TODAY)
        hexes = [h for h in v.get("colors") or [] if re.fullmatch(r"#[0-9A-Fa-f]{6}", str(h))]
        if len(hexes) == 1:
            r["h"] = hexes[0].lower()
        vd = att.get("VoucherDiscount") or {}
        if vd.get("code") and vd.get("discountedPrice") and 0 < vd["discountedPrice"] < price:
            r["cp"], r["cc"] = round(float(vd["discountedPrice"]), 2), str(vd["code"]).upper()[:20]
        rows.append(r)
    return rows


def hydration(html):
    """MAKEUP keeps the page's data in window.__staticQueryClientHydrationData = JSON.parse("...")."""
    m = re.search(r'__staticQueryClientHydrationData\s*=\s*JSON\.parse\(("(?:[^"\\]|\\.)*")\)', html)
    if not m:
        return []
    try:
        return json.loads(json.loads(m.group(1))).get("queries") or []
    except ValueError:
        return []


def _find(o, test):
    stack = [o]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            if test(x):
                return x
            stack += list(x.values())[::-1]
        elif isinstance(x, list):
            stack += x[::-1]
    return None


def makeup_page(html, url):
    """MAKEUP: the page's one barcode belongs to the variant shown first; the other sizes and shades have none, so only that one counts."""
    pid = re.search(r"/product/(\d+)/", url)
    m = re.search(r'itemProp="gtin13"\s+content="(\d{8,14})"', html, re.I)
    e = ean(m.group(1)) if m else None
    p = _find([q.get("state", {}).get("data") for q in hydration(html)], lambda x: isinstance(x.get("variants"), list) and "notAvailableVariants" in x and str(x.get("id")) == (pid and pid.group(1)))
    if not p:
        return None
    vs = p.get("variants") or []
    v = next((x for x in vs if x.get("isDefault")), vs[0] if len(vs) == 1 else None)
    price = ((v or {}).get("price") or {}).get("current")
    meta = re.search(r'itemProp="price"\s+content="([\d.]+)"', html, re.I)
    if not e or not v or not price or not v.get("inStock", True) or (meta and abs(float(meta.group(1)) - price) > 0.01):
        return []
    title, vt, brand = p.get("title") or "", tidy(v.get("title")), (p.get("brand") or {}).get("title") or ""
    if WORN.search(fold(f"{title} {vt}")):
        return []
    crumbs = [tidy(c.get("title")) for c in p.get("breadcrumbs") or [] if str(c.get("link") or "").startswith("/categorys/")]
    kd = kind(crumbs, f'{p.get("subTitle") or ""} {title}')
    if not kd:
        return []
    q = amount(vt)
    img = ((v.get("media") or {}).get("url")) or next((x.get("url") for x in p.get("media") or [] if x.get("url")), "")
    return [dict(e=e, b=tidy(brand), n=strip_brand(title, brand), t=tidy(p.get("subTitle")), v="" if q and not shade_of(vt) else shade_of(vt), q=show_amount(q or amount(title)), k=kd,
                 g=f"/product/{pid.group(1)}/", u=f"/product/{pid.group(1)}/", p=round(float(price), 2), i=img or "", s=1, d=TODAY, nv=len(vs))]


def makeup_list(html):
    """A MAKEUP category page -> ([{id, price, amount, brand}], how many are in stock in the whole category)."""
    for q in hydration(html):
        if "products" in (q.get("queryKey") or []):
            pg = ((q.get("state") or {}).get("data") or {}).get("pages") or []
            if not pg:
                continue
            out = []
            for x in pg[0].get("products") or []:
                pr = x.get("price") or {}
                if not x.get("inStock") or not pr.get("current"):
                    continue
                m = re.search(r"([\d.]+)\s*/\s*100\s*(ml|g)", str(pr.get("unit") or ""))
                a = (round(pr["current"] / float(m.group(1)) * 100, 1), m.group(2)) if m and float(m.group(1)) else None
                out.append(dict(id=str(x.get("id")), p=round(float(pr["current"]), 2), a=a, b=(x.get("brand") or {}).get("title") or ""))
            return out, int(pg[0].get("availableCount") or 0)
    return [], 0


def makeup_menu(html):
    """The leaf categories under the sections we cover, in the shop's own order."""
    data = next((q["state"]["data"] for q in hydration(html) if "menu" in (q.get("queryKey") or [])), None)
    want, out = {"2419": 1, "20273": 1, "3": 1, "20272": 1, "321073": 1}, []

    def cid(x):
        m = re.search(r"/categorys/(\d+)/$", str(x.get("link") or x.get("url") or ""))
        return m.group(1) if m else None

    def leaves(x, top):
        kids = [c for key, val in x.items() if isinstance(val, list) for c in val if isinstance(c, dict) and (c.get("title") or c.get("name"))]
        name = str(x.get("title") or x.get("name") or "")
        if re.search(r"jaunum|izpārdoš|komplekti|aksesu|instrument|fēni|bērniem|profesion|sveces|lampas|difuzor|aromāt|atomaiz|dekors|mākslīg|ierīces|bundle|\bnews\b", name, re.I) and x is not top:
            return
        if kids and x is not top or x is top:
            for c in kids:
                leaves(c, top)
        if (not kids or x is not top) and cid(x) and cid(x) not in out:
            out.append(cid(x))
    items = data if isinstance(data, list) else list((data or {}).values())
    for t in want:
        for x in items:
            if isinstance(x, dict) and cid(x) == t:
                leaves(x, x)
    return out or list(want)


DG_KEY = re.compile(r'"([a-z_]+)":(?:"((?:[^"\\]|\\.)*)"|([\d.]+)|undefined|null)')


def douglas_items(html):
    """The products a Douglas page reports to its own statistics: name, shade, size, price and the barcode without its last digit."""
    out = []
    for m in re.finditer(r'"brand":"(?:[^"\\]|\\.)*"[^{}]{0,2500}?"variants":"[a-z]*"', html):
        d = {}
        for k in DG_KEY.finditer(m.group(0)):
            d.setdefault(k.group(1), k.group(2) if k.group(2) is not None else k.group(3))
        for k, v in d.items():
            if isinstance(v, str) and "\\" in v:
                try:
                    d[k] = json.loads(f'"{v}"')
                except ValueError:
                    pass
        before = html[max(0, m.start() - 200):m.start()]
        st = re.findall(r'_status":"([^"]*)"', before)
        d["status"] = st[-1] if st else ""
        out.append(d)
    return out


def douglas_row(d, url, img, vol, path):
    none = lambda x: "" if (x or "").lower() in ("none", "undefined") else tidy(x)
    e, price = ean12(d.get("second_id")), float(d.get("price") or 0)
    name, cat = none(d.get("master_name")) or none(d.get("name")), re.sub(r"\s*\(\d+\)$", "", none(d.get("main_category")))
    if not e or not price or WORN.search(fold(f'{name} {d.get("classification") or ""} {d.get("variant_name") or ""}')):
        return None
    kd = kind([path, cat], f'{none(d.get("classification"))} {name}')
    if not kd:
        return None
    q = amount(none(d.get("size"))) or amount(vol)
    shade = none(d.get("color")) or none(d.get("variant_name"))
    return dict(e=e, b=none(d.get("brand")), n=strip_brand(name, d.get("brand") or ""), t=none(d.get("classification")), v="" if amount(shade) and not shade_of(shade) else shade_of(shade), q=show_amount(q), k=kd,
                g=f'd{d.get("master_id") or d.get("id")}', u=url, p=round(price, 2), i=img, s=0 if d.get("status") and "vail" not in d["status"] else 1, d=TODAY)


def douglas_list(html, path):
    """-> (rows, shades to open [(id, address)], last page number)."""
    cards = {}
    for c in re.split(r'<div class="product_element', html)[1:]:
        a = re.search(r'<a href="(https://www\.douglas\.lv/lv/katalogs/[^"]+)"', c)
        i = re.search(r'data-id="(\d+)"', c)
        if a and i:
            img, vol = re.search(r'src="(https://media\.douglas\.lv/[^"]+)"', c), re.search(r'class="volume">([^<]*)<', c)
            cards[i.group(1)] = dict(u=a.group(1).split("?")[0], i=img.group(1) if img else "", vol=unescape(vol.group(1)) if vol else "",
                                     shades=[(x, h) for x, h in re.findall(r'data-variant-color="(\d+)"\s*style="background:\s*(#[0-9A-Fa-f]{6})', c)])
    rows, shades = [], []
    for d in douglas_items(html):
        c = cards.get(d.get("id"))
        if not c:
            continue
        cols = dict(c["shades"])
        r = douglas_row(d, re.sub(r"^https://www\.douglas\.lv", "", c["u"]) + (f'?item={d["id"]}' if cols else ""), c["i"], c["vol"], path)
        if r and d["id"] in cols:
            r["h"] = cols[d["id"]].lower()
        if r and all(r["e"] != x["e"] for x in rows):
            rows.append(r)
        if r:
            shades += [(x, re.sub(r"^https://www\.douglas\.lv", "", c["u"]) + f"?item={x}", h.lower()) for x, h in c["shades"] if x != d["id"]]
    pages = [int(x) for x in re.findall(r'class="page"[^>]*>\s*(\d+)\s*<', html)]
    return rows, shades, max(pages, default=1)


def drogas_page(html, url):
    ld = next((d for d in ld_blocks(html) if d.get("@type") == "Product"), None)
    if not ld:
        return None
    code = re.search(r"/p/(BP_\d+)", url)
    found = [ean(x) for x in re.findall(r'\\?"ean\\?":\s*\\?"(\d{8,14})\\?"', html)]
    found = [x for x in dict.fromkeys(found) if x]
    off = ld.get("offers") or {}
    off = off[0] if isinstance(off, list) and off else off
    try:
        price = float(off.get("price") or 0)
    except (TypeError, ValueError):
        price = 0
    if not found or not price or not code:
        return []
    brand = ld.get("brand")
    brand = brand.get("name") if isinstance(brand, dict) else brand
    name = tidy(ld.get("name"))
    crumbs = crumbs_of(html) or [x.replace("-", " ") for x in re.sub(r"^https?://[^/]+/lv/", "", url).split("/")[:-3]]
    crumbs = [c for c in crumbs if plain(c) != plain(name)]
    if WORN.search(fold(name)):
        return []
    kd = kind(crumbs, name)
    if not kd:
        return []
    img = ld.get("image")
    img = img[0] if isinstance(img, list) and img else img
    path = re.sub(r"^https?://[^/]+", "", url)
    bare = AMOUNT.sub("", strip_brand(name, brand or "")).strip(" ,")
    return [dict(e=found[0], b=tidy(brand), n=bare[:90], t="", v="", q=show_amount(amount(name)), k=kd, g=path, u=path, p=round(price, 2), i=img if isinstance(img, str) else "",
                 s=0 if "out" in str(off.get("availability") or "").lower() else 1, d=TODAY)]


# ----------------------------------------------------------------------------- reading
# Brands that several shops here sell come first, so that the first nights already give comparisons
FIRST = """maybelline loreal max factor rimmel nyx essence catrice revolution lancome dior givenchy yves saint laurent clinique estee lauder mac benefit isadora lumene garnier nivea la roche posay vichy
cerave bioderma avene the ordinary eucerin paese eveline bourjois clarins shiseido guerlain hugo boss versace armani calvin klein lacoste dolce gabbana gucci chanel kylie huda beauty nars bobbi brown artdeco
biotherm kiehls caudalie uriage svr nuxe collistar pupa make up factory gosh sensai olaplex wella schwarzkopf kerastase redken matrix moroccanoil davines paco rabanne rabanne jean paul gaultier carolina herrera
marc jacobs chloe burberry montblanc davidoff azzaro bvlgari hermes prada valentino narciso rodriguez issey miyake lattafa zadig voltaire jimmy choo michael kors tom ford cosrx beauty of joseon some by mi
missha holika tonymoly mixa bielenda ziaja syoss gliss elseve pantene head shoulders dove rexona old spice real techniques ecotools essie opi sally hansen semilac""".split("\n")
FIRST = {w for line in FIRST for w in line.split() if len(w) > 2}


def rows_path(shop):
    return os.path.join(BDATA, "raw", f"{shop}.jsonl")


def load_rows(shop):
    try:
        return [json.loads(x) for x in open(rows_path(shop), encoding="utf-8") if x.strip()]
    except OSError:
        return []


def save_rows(shop, rows):
    os.makedirs(os.path.dirname(rows_path(shop)), exist_ok=True)
    with open(rows_path(shop), "w", encoding="utf-8") as f:
        for r in sorted(rows, key=lambda r: (r["e"], r["g"])):
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")


def load_state():
    try:
        return json.load(open(os.path.join(BDATA, "reader-state.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


class Book:
    """One shop's rows during a run, by product page."""

    def __init__(self, shop):
        self.shop, self.pages, self.stats = shop, defaultdict(dict), Counter()
        for r in load_rows(shop):
            self.pages[r["g"]][r["e"]] = r

    def put(self, g, rows):
        old = {e: r.get("d") for e, r in self.pages.get(g, {}).items()}
        self.pages[g] = {r["e"]: r for r in rows}
        self.stats["new"] += sum(1 for r in rows if r["e"] not in old)
        self.stats["checked"] += len(rows)

    def rows(self):
        cut = (date.today() - timedelta(days=KEEP_DAYS)).isoformat()
        return [r for p in self.pages.values() for r in p.values() if (r.get("d") or "") >= cut]


def read_notino(P, book, st, other, brands):
    base, no = BSHOPS["notino"]["base"], st.setdefault("no", {})
    lists = []
    for name in ("makeup", "plet", "parfemy", "vlasy", "telo"):
        raw = P.get(f"{base}/export/sitemap/sitemap_detail_{name}_lv.xml")
        urls = [unescape(u).replace(base, "") for u in re.findall(r"<loc>\s*([^<\s]+)", raw)] if isinstance(raw, str) else []
        R.log("notino", f"sitemap {name}: {len(urls)}")
        lists.append(urls)
    seen = {g: max(r["d"] for r in p.values()) for g, p in book.pages.items() if p}
    popular = lambda u: bool(set(re.split(r"[/-]", u.strip("/").split("/")[0])) & brands)
    fresh = []
    for want in (True, False):  # known brands first; the types take turns so that every shelf grows
        left = [[u for u in urls if u not in seen and u not in no and popular(u) is want] for urls in lists]
        while any(left):
            for q, n in zip(left, (5, 3, 3, 1, 1)):
                fresh += q[:n]
                del q[:n]
    live = {u for urls in lists for u in urls}
    hot = sorted((g for g, p in book.pages.items() if p and seen[g] < TODAY and any(e in other for e in p)), key=lambda g: seen[g])
    cold = sorted((g for g in seen if seen[g] < TODAY and g not in set(hot)), key=lambda g: seen[g])
    R.log("notino", f"to check again: {len(hot)} compared, {len(cold)} other; not read yet: {len(fresh)}")
    stop_hot = time.time() + R.SHOP_BUDGET * .5
    cut = (date.today() - timedelta(days=KEEP_DAYS - 4)).isoformat()
    urgent = [g for g in cold if seen[g] <= cut]
    for part, end in ((hot, stop_hot), (urgent, time.time() + R.SHOP_BUDGET * .8), (fresh, None), (hot, None), (cold, None)):
        for g in part:
            if P.blocks >= 2 or P.out_of_time() or (end and time.time() > end):
                break
            if seen.get(g) == TODAY:
                continue
            html = P.get(base + g)
            if isinstance(html, dict):
                book.pages.pop(g, None)
                book.stats["gone"] += 1
                no[g] = TODAY
                continue
            rows = notino_page(html, base + g) if isinstance(html, str) else None
            if rows is None:
                book.stats["failed"] += 1
                if book.stats["failed"] <= 3 and isinstance(html, str):
                    R.log("notino", f"no product data on {g}: {len(html)} characters")
                continue
            seen[g] = TODAY
            book.put(g, rows)
            if not rows:
                no[g] = TODAY
            elif rows[0]["g"] != g:  # the page now calls itself something else
                book.pages.pop(g, None)
                book.put(rows[0]["g"], rows)
                no[g] = TODAY
    st["known"], st["listed"] = len(seen), len(live)


def read_makeup(P, book, st, other, brands):
    base, no = BSHOPS["makeup"]["base"], st.setdefault("no", {})
    first = P.get(base + "/categorys/2419/")
    cats = makeup_menu(first) if isinstance(first, str) else []
    R.log("makeup", f"categories: {len(cats)}")
    listed, stop = {}, time.time() + R.SHOP_BUDGET * .45
    queue = [(c, 0) for c in cats]
    while queue and P.blocks < 2 and not P.out_of_time() and time.time() < stop:
        c, off = queue.pop(0)  # the first page of every category, then the second of every category ...: popular items first
        html = P.get(f"{base}/categorys/{c}/" + (f"offset-{off}/" if off else ""))
        items, total = makeup_list(html) if isinstance(html, str) else ([], 0)
        book.stats["lists"] += 1
        new = [x for x in items if x["id"] not in listed]
        for x in new:
            listed[x["id"]] = x
        if items and new and off + 36 < total:
            queue.append((c, off + 36))
    R.log("makeup", f"category pages: {book.stats['lists']}, items in stock: {len(listed)}, pages left for next time: {len(queue)}")
    again = []
    for pid, x in listed.items():
        g = f"/product/{pid}/"
        for r in book.pages.get(g, {}).values():
            q = amount(r["q"])
            if abs(x["a"][0] / q[0] - 1) < .03 if x["a"] and q else r.get("nv") == 1:   # the list shows the same size as last time
                r["p"], r["d"], r["s"] = x["p"], TODAY, 1
                book.stats["checked"] += 1
            elif r["d"] < TODAY:
                again.append((r["e"] not in other, r["d"], g))
    again += [(r["e"] not in other, r["d"], g) for g, p in book.pages.items() for r in p.values() if g.split("/")[2] not in listed and r["d"] < TODAY]
    known = lambda b: bool(set(plain(b).split()) & brands)
    fresh = [f"/product/{i}/" for i, x in listed.items() if f"/product/{i}/" not in book.pages and f"/product/{i}/" not in no]
    fresh.sort(key=lambda g: not known(listed[g.split("/")[2]]["b"]))
    R.log("makeup", f"to open: {len(again)} again, {len(fresh)} new")
    half = time.time() + (P.deadline - time.time()) * .4
    for part, end in (([g for _, _, g in sorted(again)], half), (fresh, None)):
        for g in part:
            if P.blocks >= 2 or P.out_of_time() or (end and time.time() > end):
                break
            html = P.get(base + g)
            if isinstance(html, dict):
                book.pages.pop(g, None)
                book.stats["gone"] += 1
                continue
            rows = makeup_page(html, base + g) if isinstance(html, str) else None
            if rows is None:
                book.stats["failed"] += 1
                if book.stats["failed"] <= 3 and isinstance(html, str):
                    R.log("makeup", f"no product data on {g}: {len(html)} characters")
                continue
            book.put(g, rows)
            if not rows:
                no[g] = TODAY


def read_douglas(P, book, st, other, brands):
    base, no = BSHOPS["douglas"]["base"], st.setdefault("no", {})
    shades, whole, masters = {}, True, set()
    # Douglas files everything of one product under its master number; a page visit refreshes only the shade it shows
    byitem = {r["u"]: r for p in book.pages.values() for r in p.values()}

    def keep(r):
        book.stats["checked"] += 1
        book.stats["new"] += r["e"] not in book.pages[r["g"]]
        book.pages[r["g"]][r["e"]] = r
        byitem[r["u"]] = r
    for top in ("make-up", "smarzas", "adas-kopsana", "matu-kopsana"):
        n, last = 1, 1
        while n <= last and P.blocks < 2 and not P.out_of_time():
            html = P.get(f"{base}/lv/katalogs/{top}/" + (f"?page={n}" if n > 1 else ""))
            if not isinstance(html, str):
                break
            rows, more, pages = douglas_list(html, top)
            last = max(last, pages)
            for r in rows:
                keep(r)
                masters.add(r["g"])
            for i, u, h in more:
                shades[u] = (h, top)
            book.stats["lists"] += 1
            if not rows and not more:
                book.stats["empty"] += 1
                if book.stats["empty"] > 5:
                    break
            n += 1
        whole = whole and n > last > 1
        R.log("douglas", f"{top}: {n - 1} of {last} pages")
    if whole:  # every list read to the end: products no longer in them are gone
        for g in [g for g in book.pages if g not in masters]:
            book.stats["gone"] += 1
            del book.pages[g]
    todo = [u for u in shades if (byitem.get(u) or {}).get("d") != TODAY and u not in no]
    todo.sort(key=lambda u: (u in byitem and byitem[u]["e"] not in other, (byitem.get(u) or {}).get("d", "")))
    R.log("douglas", f"shades to open: {len(todo)}")
    for u in todo:
        if P.blocks >= 2 or P.out_of_time():
            break
        html = P.get(base + u)
        if not isinstance(html, str):
            continue
        want = u.split("item=")[1]
        d = next((x for x in douglas_items(html) if x.get("id") == want), None)
        img = re.search(r'item_photo_' + want + r'[^>]*?href="(https://media\.douglas\.lv/[^"]+)"', html)
        r = douglas_row(d, u, img.group(1) if img else "", "", shades[u][1]) if d else None
        if not r:
            book.stats["failed"] += 1
            no[u] = TODAY
            continue
        r["h"] = shades[u][0]
        keep(r)


def read_drogas(P, book, st, other, brands):
    base, no = BSHOPS["drogas"]["base"], st.setdefault("no", {})
    maps, urls, seen_maps = ["https://www.drogas.lv/lv/sitemap.xml"], [], set()
    while maps and len(seen_maps) < 40:
        m = maps.pop(0)
        if m in seen_maps:
            continue
        seen_maps.add(m)
        raw = P.get(m)
        locs = [unescape(x) for x in re.findall(r"<loc>\s*([^<\s]+)", raw)] if isinstance(raw, str) else []
        maps += [x for x in locs if ".xml" in x and "/ru/" not in x]
        urls += [x.replace(base, "") for x in locs if re.search(r"/lv/.+/p/BP_\d+$", x)]
    urls = [u for u in dict.fromkeys(urls) if not re.search(r"zobu|mutes|higien|bern|majai|partika|veselib|tehnika|dzivniek", u)]
    seen = {g: max(r["d"] for r in p.values()) for g, p in book.pages.items() if p}
    R.log("drogas", f"product addresses: {len(urls)}, read before: {len(seen)}")
    hot = sorted((g for g, p in book.pages.items() if p and seen[g] < TODAY and any(e in other for e in p)), key=lambda g: seen[g])
    fresh = sorted((u for u in urls if u not in seen and u not in no), key=lambda u: not re.search(r"kosmetik|sejas|smarz|parf|matu|kermen", u))
    cold = sorted((g for g in seen if seen[g] < TODAY and g not in set(hot)), key=lambda g: seen[g])
    for g in hot + fresh + cold:
        if P.blocks >= 2 or P.out_of_time():
            break
        html = P.get(base + g)
        if isinstance(html, dict):
            book.pages.pop(g, None)
            continue
        rows = drogas_page(html, base + g) if isinstance(html, str) else None
        if rows is None:
            book.stats["failed"] += 1
            if book.stats["failed"] <= 3 and isinstance(html, str):
                R.log("drogas", f"no product data on {g}: {len(html)} characters")
            continue
        book.put(g, rows)
        if not rows:
            no[g] = TODAY


READ = {"notino": read_notino, "makeup": read_makeup, "douglas": read_douglas, "drogas": read_drogas}


def read(shop, out):
    st = load_state().get(shop, {})
    cut = (date.today() - timedelta(days=NO_DAYS)).isoformat()
    st["no"] = {u: d for u, d in st.get("no", {}).items() if d >= cut}
    other, brands = set(), set(FIRST)
    for s in BSHOPS:
        if s != shop:
            for r in load_rows(s):
                other.add(r["e"])
                brands |= {w for w in brand_key(r["b"]).split() if len(w) > 2}
    P, book = R.Polite(shop, BSHOPS[shop]), Book(shop)
    if P.ok:
        READ[shop](P, book, st, other, brands)
    rows = book.rows()
    stats = dict(book.stats, pages=P.count, rows=len(rows), blocked=P.blocks >= 2, ok=P.ok, day=TODAY)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(dict(shop=shop, rows=rows, state=st, stats=stats), f, ensure_ascii=False, separators=(",", ":"))
    print(f"{shop}: {json.dumps(stats)}")


# ----------------------------------------------------------------------------- one item, many shops
def agree(offers):
    """Offers with one barcode -> those that really agree on brand and size (the larger camp wins, Notino breaks a tie; a price four times higher is a pack or a mistake)."""
    if len(offers) < 2:
        return offers
    camps = []
    for o in sorted(offers, key=lambda o: list(BSHOPS).index(o["shop"])):
        for c in camps:
            if all(brand_same(o["b"], x["b"]) and same_amount(amount(o["q"]), amount(x["q"])) and max(o["p"], x["p"]) <= 4 * min(o["p"], x["p"]) for x in c):
                c.append(o)
                break
        else:
            camps.append([o])
    return max(camps, key=len)


def items(day=TODAY):
    """{barcode: [one offer per shop, in stock, cheapest first]}, {barcode: the row that names it} and the count of offers left out."""
    cut = (date.fromisoformat(day) - timedelta(days=KEEP_DAYS)).isoformat()
    by, meta, odd = defaultdict(dict), {}, 0
    for shop in ("notino", "douglas", "makeup", "drogas"):
        for r in load_rows(shop):
            meta.setdefault(r["e"], dict(r, shop=shop))   # also when that shop has sold out: the shades stay together
            if not r.get("s") or r["d"] < cut:
                continue
            o = by[r["e"]].get(shop)
            if o is None or (r["d"], -r["p"]) > (o["d"], -o["p"]):
                by[r["e"]][shop] = dict(r, shop=shop)
    out = {}
    for e, m in by.items():
        got = agree(list(m.values()))
        if meta[e]["shop"] not in {o["shop"] for o in got} and not brand_same(meta[e]["b"], got[0]["b"]):
            meta[e] = got[0]
        odd += len(m) - len(got)
        out[e] = sorted(got, key=lambda o: o["p"])
    return out, meta, odd


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", plain(s)).strip("-")[:70].strip("-")


def nat(s):
    return [(0, int(x), "") if x.isdigit() else (1, 0, x) for x in re.findall(r"\d+|[^\d]+", plain(s))]


def families(its, meta):
    """Shades and sizes of one product together, each still its own barcode with its own prices."""
    fam = defaultdict(list)
    for e, offers in its.items():
        if offers:
            main = meta[e]
            fam[f"{main['shop']}:{main['g']}"].append((e, main, offers))
    out, used = [], set()
    for key, vs in sorted(fam.items()):
        lead = max(vs, key=lambda v: (len(v[2]), v[0]))[1]
        brand = brand_show([o["b"] for _, _, of in vs for o in of if o["b"]] or [""])
        named = lead if lead["shop"] in ("notino", "douglas") else next((o for _, _, of in vs for o in of if o["shop"] != "drogas"), lead)
        name = named["n"]
        if name.isupper() and len(name) > 6:
            name = name.capitalize()
        text = named["t"] or next((o["t"] for _, _, of in vs for o in of if o["t"]), "")
        kinds = Counter(o["k"] for _, m, _ in vs for o in [m])
        ident = slug(f"{brand} {name}") or "prece"
        while ident in used:
            m = re.search(r"-(\d+)$", ident)
            ident = f"{ident[:m.start()]}-{int(m.group(1)) + 1}" if m and int(m.group(1)) < 90 else f"{ident}-2"
        used.add(ident)
        rows = []
        for e, main, offers in vs:
            am = next((o["q"] for o in [main] + offers if o["q"]), "")
            shade = next((o["v"] for o in [main] + offers if o["v"]), "")
            rows.append(dict(e=e, v=shade, q=am, h=next((o["h"] for o in offers if o.get("h")), ""), i=main["i"] or next((o["i"] for o in offers if o["i"]), ""), o=offers))
        rows.sort(key=lambda r: ((amount(r["q"]) or (0, ""))[0], nat(r["v"]), r["e"]))
        out.append(dict(id=ident, b=brand, n=name, t=text[:1].upper() + text[1:], k=kinds.most_common(1)[0][0], x=rows))
    return out


def low(v):
    return v["o"][0]["p"]


def shops_of(f):
    return {o["shop"] for v in f["x"] for o in v["o"]}


def compared(v):
    return len(v["o"]) > 1


def saving(f):
    """The largest difference between shops for one barcode; a price more than three times the lowest is not believed."""
    return max((round(max(o["p"] for o in v["o"] if o["p"] <= 3 * low(v)) - low(v), 2) for v in f["x"] if compared(v)), default=0)


def history(its, day):
    """data/skaistums/history.json: {barcode: [[date, lowest price], ...]} for compared items, a new point only when the lowest price changes."""
    path = os.path.join(BDATA, "history.json")
    try:
        old = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    live = {}
    for e, offers in its.items():
        if len(offers) < 2 and e not in old or not offers:
            continue
        lo, h = offers[0]["p"], old.get(e) or []
        if h and h[-1][0] == day:
            h[-1][1] = lo
            if len(h) > 1 and h[-2][1] == lo:
                h.pop()
        elif not h or h[-1][1] != lo:
            h.append([day, lo])
        live[e] = h[-60:]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(live, f, ensure_ascii=False, separators=(",", ":"))
    return live


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


def compact(f, hist):
    """What the page needs of one product: variants as [barcode, shade, size, colour, picture, offers, history]."""
    out = dict(id=f["id"], b=f["b"], n=f["n"], t=f["t"], k=f["k"], x=[])
    for v in f["x"]:
        offers = [[o["shop"], o["p"], o["u"], o["d"]] + ([o["cp"], o["cc"]] if o.get("cp") else []) for o in v["o"]]
        h = hist.get(v["e"]) or []
        out["x"].append([v["e"], v["v"], v["q"], v["h"], v["i"], offers] + ([h] if len(h) > 1 else []))
    return out


def build(day=TODAY):
    its, meta, odd = items(day)
    hist = history(its, day)
    fams = families(its, meta)
    fams.sort(key=lambda f: (-max(len(v["o"]) for v in f["x"]), -sum(map(compared, f["x"])), -len(f["x"]), f["b"], f["n"]))
    counts, cdir = {}, os.path.join(BDATA, "c")
    keep = set()
    for k, g, name, _ in KINDS:
        mine = [f for f in fams if f["k"] == k]
        many, one = [f for f in mine if any(map(compared, f["x"]))], [f for f in mine if not any(map(compared, f["x"]))]
        counts[k] = [len(many), len(mine)]
        for fn, part in ((f"{k}.json", many), (f"{k}-1.json", one)):
            keep.add(fn)
            dump(os.path.join(cdir, fn), [compact(f, hist) for f in part])
    for fn in os.listdir(cdir):
        if fn not in keep:
            os.remove(os.path.join(cdir, fn))
    # colours for the shade wall: one real shade per point, compared ones first
    wall = [[v["h"], f["id"], f["k"], v["e"], f"{f['b']} {f['n']}", v["v"], low(v), len(v["o"]), v["i"]] for f in fams for v in f["x"]
            if v["h"] and v["v"] and f["k"] in ("lupu-krasas", "lupu-spidumi", "lupu-zimuli", "vaigiem", "nagu-lakas", "acu-enas")]
    wall.sort(key=lambda w: -w[7])
    dump(os.path.join(BDATA, "toni.json"), wall[:2500])
    dump(os.path.join(BDATA, "mekle.json"), [[f["id"], f["k"], f["b"], f["n"], f["t"], min(low(v) for v in f["x"]), len(shops_of(f)), next((v["i"] for v in f["x"] if v["i"]), "")] for f in fams])
    deals = sorted((f for f in fams if any(map(compared, f["x"]))), key=lambda f: -saving(f) / max(1, min(low(v) for v in f["x"])))
    n_cmp = sum(1 for o in its.values() if len(o) > 1)
    shops = []
    state = load_state()
    for s, c in BSHOPS.items():
        rows = [o for offers in its.values() for o in offers if o["shop"] == s]
        shops.append(dict(id=s, name=c["name"], url=c["link"], n=len(rows), day=max((o["d"] for o in rows), default="")))
    dump(os.path.join(BDATA, "index.json"), dict(
        updated=datetime.now(timezone.utc).isoformat(timespec="seconds"), groups=GROUPS, kinds=[[k, g, n, *counts[k]] for k, g, n, _ in KINDS], shops=shops,
        items=len(its), compared=n_cmp, families=len(fams), top=[compact(f, hist) for f in deals[:24]]))
    dump(os.path.join(BDATA, "stats.json"), dict(items=len(its), compared=n_cmp, families=len(fams), left_out=odd, kinds=counts, shops=shops, reader={s: state.get(s, {}).get("stats") for s in BSHOPS}))
    pages = write_pages([f for f in fams if any(map(compared, f["x"]))], day)
    pair = Counter("+".join(sorted(o["shop"] for o in offers)) for offers in its.values() if len(offers) > 1)
    print(f"beauty: {len(its)} barcodes, {n_cmp} in 2+ shops, {len(fams)} products, {odd} offers left out (brand or size disagrees), {pages} pages")
    print("by shops:", dict(pair.most_common(12)))
    print("by kind:", {k: v for k, v in counts.items() if v[1]})


def apply(folder):
    state = load_state()
    for path in sorted(glob.glob(os.path.join(folder, "**", "*.bjson"), recursive=True)):
        d = json.load(open(path, encoding="utf-8"))
        shop = d["shop"]
        old = len(load_rows(shop))
        if not d["rows"] or len(d["rows"]) < old * .5 and d["stats"].get("blocked"):
            print(f"{shop}: {len(d['rows'])} rows after a refused run, keeping the {old} saved ones")
        else:
            save_rows(shop, d["rows"])
        state[shop] = dict(d["state"], stats=d["stats"])
    dump(os.path.join(BDATA, "reader-state.json"), state)
    build()


# ----------------------------------------------------------------------------- a page per compared product, for search engines
PAGE_CSS = """*{box-sizing:border-box;min-width:0}body{margin:0;background:#fff;color:#201318;font:16px/1.5 "Inter Tight",system-ui,sans-serif;font-variant-numeric:tabular-nums}a{color:inherit}
header{background:#F7B7C6;padding:16px max(4vw,16px);display:flex;justify-content:space-between;align-items:center;gap:16px}header img{height:28px;filter:brightness(0);display:block}header nav{display:flex;gap:18px;font-weight:600;font-size:15px}header nav a{text-decoration:none}
main{max-width:980px;margin:0 auto;padding:22px max(4vw,16px) 40px}.cr{font-size:14px;color:#6E5A62}.top{display:grid;grid-template-columns:260px minmax(0,1fr);gap:32px;margin-top:14px}.top>img{width:260px;height:260px;object-fit:contain}
h1{font:800 clamp(24px,3.4vw,36px)/1.12 Unbounded,sans-serif;letter-spacing:-.03em;margin:0 0 6px}h2{font:800 20px/1.2 Unbounded,sans-serif;letter-spacing:-.02em;margin:34px 0 8px}.t{color:#6E5A62;margin:0 0 16px}
table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:11px 14px 11px 0;border-bottom:1px solid #EADDE1;vertical-align:middle}th{font-size:14px;color:#6E5A62;font-weight:400}td b{font-size:17px}td i{display:inline-block;width:18px;height:18px;border-radius:50%;vertical-align:-4px;margin-right:8px}
.lo{font-weight:700}ul{columns:2 260px;padding:0;list-style:none}li{padding:6px 0;break-inside:avoid}footer{padding:26px max(4vw,16px) 40px;color:#6E5A62;font-size:14px;max-width:980px;margin:0 auto}footer a{margin-right:16px}
@media(max-width:680px){.top{grid-template-columns:1fr}header nav a:last-child{display:none}table,tbody,tr{display:block}thead{display:none}tr{border-bottom:1px solid #EADDE1;padding:10px 0}td{display:inline-block;border:0;padding:2px 14px 2px 0}td:first-child{display:block;font-weight:600}}"""


def eur(v):
    return f"{v:.2f}".replace(".", ",") + " €"


def write_pages(fams, day):
    root = os.path.abspath(os.path.join(BDATA, "..", ".."))
    sdir = os.path.join(root, "s")
    os.makedirs(sdir, exist_ok=True)
    names = {k: n for k, _, n, _ in KINDS}
    lvd = ".".join(reversed(day.split("-"))) + "."
    keep, by = set(), defaultdict(list)
    for f in fams:
        by[f["k"]].append(f)
    for f in fams:
        cmp = [v for v in f["x"] if compared(v)]
        shops = sorted({o["shop"] for v in cmp for o in v["o"]}, key=list(BSHOPS).index)
        lo = min(low(v) for v in cmp)
        hi = max(o["p"] for v in cmp for o in v["o"])
        full = f'{f["b"]} {f["n"]}'
        url = f'{SITE}/s/{f["id"]}.html'
        title = f"{full} cena: no {eur(lo)} | kaapa"
        desc = f"{full}: cenas {len(shops)} veikalos ({', '.join(BSHOPS[s]['name'] for s in shops)}). Tas pats tonis un tilpums pēc svītrkoda, lētākā cena {eur(lo)}, pārbaudīts {lvd}"
        img = next((v["i"] for v in cmp if v["i"]), "")
        ld = {"@context": "https://schema.org", "@type": "Product", "name": full, "brand": {"@type": "Brand", "name": f["b"]}, "gtin13": cmp[0]["e"].zfill(13),
              "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": f"{lo:.2f}", "highPrice": f"{hi:.2f}", "offerCount": sum(len(v["o"]) for v in cmp)}}
        if img:
            ld["image"] = img
        rows = ""
        for v in cmp[:60]:
            label = ", ".join(x for x in (v["v"], v["q"]) if x) or "Šī prece"
            dot = f'<i style="background:{v["h"]}"></i>' if v["h"] else ""
            cells = "".join(f'<td{" class=lo" if i == 0 else ""}><a href="{escape(BSHOPS[o["shop"]]["link"] + o["u"])}" rel="nofollow noopener" target="_blank">{escape(BSHOPS[o["shop"]]["name"])}</a> <b>{eur(o["p"])}</b></td>'
                            for i, o in enumerate(v["o"]))
            rows += f"<tr><td>{dot}{escape(label)}</td>{cells}</tr>"
        rel = [x for x in by[f["k"]] if x is not f and (x["b"] == f["b"])][:6]
        rel += [x for x in by[f["k"]] if x is not f and x not in rel][:max(0, 10 - len(rel))]
        rels = "".join(f'<li><a href="{x["id"]}.html">{escape(x["b"])} {escape(x["n"])}</a></li>' for x in rel)
        html = f"""<!DOCTYPE html><html lang="lv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#F7B7C6">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}"><link rel="canonical" href="{url}"><meta property="og:title" content="{escape(title)}"><meta property="og:image" content="{escape(img or SITE + '/og.png')}">
<link rel="icon" href="../favicon.svg" type="image/svg+xml"><link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@800&family=Inter+Tight:wght@400;600;700&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script><style>{PAGE_CSS}</style></head><body data-nochips="1">
<header><a href="../" aria-label="kaapa sākums"><img src="../logo-white.svg" alt="kaapa"></a><nav><a href="../skaistums.html">Skaistumkopšana</a><a href="../about.html">Par kaapa</a></nav></header>
<main><div class="cr"><a href="../skaistums.html">Skaistumkopšana</a> / <a href="../skaistums.html#{f["k"]}">{escape(names[f["k"]])}</a></div>
<div class="top">{f'<img src="{escape(img)}" alt="{escape(full)}" width="260" height="260" referrerpolicy="no-referrer">' if img else "<span></span>"}<div><h1>{escape(full)}</h1><p class="t">{escape(f["t"])}</p>
<p>Lētākā cena <b>{eur(lo)}</b>, pārbaudīta {lvd} Katrā rindā ir viens un tas pats svītrkods, tātad tas pats tonis un tilpums.</p><p><a href="../skaistums.html#p-{f["id"]}">Atvērt kaapa sarakstā</a></p></div></div>
<h2>Cenas pa toņiem un tilpumiem</h2><table><thead><tr><th>Tonis, tilpums</th><th colspan="4">Veikali, lētākais pirmais</th></tr></thead><tbody>{rows}</tbody></table>
{f"<h2>{escape(names[f['k']])}: vēl</h2><ul>{rels}</ul>" if rels else ""}</main>
<footer><a href="../skaistums.html">Skaistumkopšana</a><a href="../privacy.html">Privātuma politika</a><p>Cenas un sasaiste tiek veikta automātiski, tāpēc iespējamas neatbilstības. Noteicošā ir cena veikalā norēķinu brīdī. Piegāde nav ieskaitīta.</p><p>© 2027 kaapa. Visas tiesības aizsargātas. Zīmolu nosaukumi un preču foto pieder to īpašniekiem.</p></footer></body></html>"""
        fn = f'{f["id"]}.html'
        keep.add(fn)
        p = os.path.join(sdir, fn)
        try:
            if open(p, encoding="utf-8").read() == html:
                continue
        except OSError:
            pass
        with open(p, "w", encoding="utf-8") as h:
            h.write(html)
    for fn in os.listdir(sdir):
        if fn.endswith(".html") and fn not in keep:
            os.remove(os.path.join(sdir, fn))
    with open(os.path.join(root, "sitemap-skaistums.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
        f.write(f"<url><loc>{SITE}/skaistums.html</loc><lastmod>{day}</lastmod></url>")
        for x in sorted(keep):
            f.write(f"\n<url><loc>{SITE}/s/{x}</loc><lastmod>{day}</lastmod></url>")
        f.write("</urlset>\n")
    return len(keep)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--read"]:
        read(a[1], a[a.index("--out") + 1] if "--out" in a else f"reads/{a[1]}.bjson")
    elif a[:1] == ["--apply"]:
        apply(a[1])
    elif a[:1] == ["--build"]:
        build()
    else:
        print(__doc__)
