"""Beauty: makeup, skin care, perfume, hair and body care, compared by barcode (decided by Oskars, 30 Dec 2026).

One item is one barcode (EAN): the same shade in the same size. Names are never used to join shops, only to catch a wrong
barcode: when two shops print the same code but the brand or the size disagrees, the offer that stands alone is left out.
Shades and sizes of one product are shown together (a "family": Douglas's master product or one Stockmann page).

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
from difflib import SequenceMatcher
from html import escape, unescape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader as R  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BDATA = os.path.join(ROOT, "data", "skaistums")
TODAY = date.today().isoformat()
KEEP_DAYS = 14     # an offer not seen for this long leaves
NO_DAYS = 30       # a page without a usable barcode is not opened again for this long
SITE = "https://kaapa.lv"

BSHOPS = {   # the order is also whose names are used first
    # Douglas: category pages carry the barcode without its last (check) digit, which is computed; shade pages one by one
    "douglas": dict(name="Douglas", base="https://www.douglas.lv"),
    # Stockmann: ~8,900 beauty products in one list (start=, sz=); the page names the barcode, every shade's picture carries its own
    "stockmann": dict(name="Stockmann", base="https://www.stockmann.lv"),
    # the pharmacies' beauty shelves: schema.org Product with gtin13 (Euroaptieka writes the price in cents)
    # pv: which way of reading the price a row must carry; rows read the old way (without the sale price) count as not read
    "euroaptieka": dict(pv=2, name="Euroaptieka", base="https://www.euroaptieka.lv", maps=["/sitemap/products.xml"], product=r"^/p/[^/?#]+$"),
    "benu": dict(name="BENU Aptieka", base="https://www.benu.lv", maps=["/sitemap.xml"], sub=r"/products/", product=r"^/p/[^/?#]+$"),
    "internetaptieka": dict(pv=2, name="Internetaptieka", base="https://internetaptieka.lv", maps=["/sitemap/sitemap.xml"], sub=r"/products-lv", product=r"^/(?:lv/)?[^/?#]+$"),
    # Tradehouse: hair and nail professionals' shop; the barcode is the end of the picture's file name; robots.txt asks for 25 s a page
    "tradehouse": dict(name="Tradehouse", base="https://tradehouse.lv", maps=["/sitemap/products.xml"], product=r"^/products/\d+-[^?#]+\?lang=lv$"),
}
for _s in BSHOPS.values():
    _s["link"] = _s["base"]
# Asked on 30 Dec 2026 and refused our reader: Notino (403 on product pages), Drogas, Apotheka, Loverte, Eurokos, Beautyway (403), MAKEUP (empty pages).
# They are left alone; their prices can only come through an affiliate feed.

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
    ("spf", "seja", "Saules aizsardzība", r"saules aizsardz|sauļoš|pret saul|\bspf ?\d|pašiedeg|paštonē|sun ?(screen|protect)"),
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
    ("mati", r"\bmati\b|\bmatu\b|\bmatiem\b"),
    ("grims", r"dekorat|make ?up|grims|kosmetika (acim|lupam|sejai|nagiem)|\bacis\b|\blūpas\b|\bnagi\b|\bnagiem\b|skropst|acu ēn|lūpu krās|vaigu|tonāl|pūder"),
    ("kermenis", r"ķermen|kermen|vanna|roku|rokām|kāju|kājām|dezodor|\bdušas\b|\bdušai\b"),
    ("seja", r"sej|ādas kopš|dermo"),
]
TOP = [(g, re.compile(fold(rx))) for g, rx in TOP]
# Not beauty, or not a new full product: left out by the shop's section or the name
OUT = re.compile(fold(r"erotik|erotisk|vibrat|dildo|lubrik|seksa|\bseks|masturb|prezerv|intīmpre|intīma higi|uztura bagāt|diētisk|zobu|mutes dobum|zobiem|"
                      r"dzīvniek|suņiem|kaķiem|\bsvece|aromātisk\w* (svec|nūj|lamp)|mājas (aromāt|smarž)|difuzor|gaisa atsvaid|auto smarž|matu (žāvēt|fēn|taisnot|griežam)|"
                      r"\bfēn[sui]\b|lokšķēr|epilator|skuvekl|\bautiņ|rotaļ|apģērb|higiēniskās|tampon|inkontinen|\bbērn|zīdaiņ|intīm|automašīn|matu gumij|aksesuār|īpašs instrument|medikament|\bzāles\b|dzīvniek"))
WORN = re.compile(fold(r"\btester|paraug|\bsample|bojāt\w* (iepak|kast)|bez (kast|iepak)|\bdemo\b|\bvial\b|atlējum"))
MOVE = [("dezodoranti", r"dezodor|antiperspir"), ("dusai", r"dušas|dušai|vannas"), ("kermena-kremi", r"ķermeņa (losjon|krēm|pien|eļļ|sviest|sprej)|losjon")]   # scented care filed under perfume
MOVE = [(k, re.compile(fold(rx))) for k, rx in MOVE]


def kind(crumbs, text, gender=""):
    """The shop's own section path and the item's description -> our kind id, or None when it is not something we cover."""
    crumbs = [fold(c) for c in crumbs if c]
    text, last, path = fold(text), crumbs[-1] if crumbs else "", " > ".join(crumbs)
    if OUT.search(path + " " + text):
        return None
    group = "grims" if re.search(r"dekorat|make ?up|grims|meikap", path) else next((g for c in crumbs[::-1] for g, rx in TOP if rx.search(c)), None)
    if group is None:
        return None
    if group == "smarzas":
        for k, rx in MOVE:
            if rx.search(last) or rx.search(text):
                return k
        if KIND["smarzas-komplekti"][2].search(last + " " + text):
            return "smarzas-komplekti"
        if gender in ("man", "woman", "unisex"):
            return {"man": "smarzas-viriesiem", "woman": "smarzas-sievietem", "unisex": "smarzas-unisex"}[gender]
        last = path + " " + text
    if group in ("seja", "kermenis") and KIND["spf"][2].search(last):
        return "spf"
    if group == "seja" and re.search(r"lupu|lupam", last):
        return "lupu-balzami"
    mine = [k for k, g, _, _ in KINDS if g == group]
    named, told = [k for k in mine if last and KIND[k][2].search(last)], [k for k in mine if text and KIND[k][2].search(text)]
    if len(named) > 1:           # "Krēmi un serumi", "Matu maskas, eļļas": the product's own words settle it
        return next((k for k in named if k in told), named[0])
    return (named or told or [None])[0]   # otherwise the section's own name is surer than the description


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
    if d.startswith("0000") and sum(int(c) * (1 if i % 2 else 3) for i, c in enumerate(d[4:12])) % 10 == 0:
        return None if d[4] in "02" else d[4:12]     # Euroaptieka pads a short code and adds a second check digit: 0000 42246947 8
    return None if d[0] == "2" or d.startswith("02") or d.startswith("04") else d  # the shop's own in-store codes


def upc_ok(d):
    return len(d) == 12 and ean(d) is not None


def ean12(v, upc=None):
    """Douglas prints 12 digits: a European barcode without its check digit, or a whole American one (which has 12).
    upc: True or False when it is known which; None = guess from the first digit (America starts with 0 or 1)."""
    d = re.sub(r"\D", "", str(v or ""))
    if not 7 <= len(d) <= 12 or set(d) <= {"0"}:
        return None
    d = d.zfill(12)
    full = ean(d + str(-sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(d)) % 10))
    if upc is None:
        upc = upc_ok(d) and (d[0] in "01" and not d.startswith("00000") or full is None)
    return ean(d) if upc and upc_ok(d) else full


def settle_upc(rows):
    """One maker's codes share their first six digits. When all of several such codes are whole American ones, that is what
    they are (by chance one in ten would look so, three in a row one in a thousand)."""
    maker = defaultdict(set)
    for r in rows:
        if r.get("z"):
            maker[r["z"][:6]].add(r["z"])
    for r in rows:
        z = r.get("z")
        if z and not z.startswith("00000"):
            ok = [upc_ok(x) for x in maker[z[:6]]]
            e = ean12(z, all(ok) if len(ok) > 2 else False if not all(ok) else None)
            if e:
                r["e"] = e
    return rows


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
    return n if good or len(n) <= 3 else calm(n) if len(n) > 4 else n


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
    words += ["ysl"] if words[:1] == ["yves"] and "laurent" in words else []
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
    z = re.sub(r"\D", "", str(d.get("second_id") or "")).zfill(12)
    e, price = ean12(z), float(d.get("price") or 0)
    name, cat = none(d.get("master_name")) or none(d.get("name")), re.sub(r"\s*\(\d+\)$", "", none(d.get("main_category")))
    if not e or not price or WORN.search(fold(f'{name} {d.get("classification") or ""} {d.get("variant_name") or ""}')):
        return None
    who = next((g for w, g in (("sieviesu", "woman"), ("viriesu", "man"), ("unisex", "unisex")) if w in path), "")
    kd = kind([path, none(d.get("classification"))], "", who) or kind([path, cat], f'{none(d.get("classification"))} {name}', who)
    if not kd:
        return None
    q = next((a for a in (amount(none(d.get("size"))), amount(vol)) if a and a[1] != "gab"), None)
    shade = none(d.get("color")) or none(d.get("variant_name"))
    return dict(e=e, z=z, b=none(d.get("brand")), n=strip_brand(name, d.get("brand") or ""), t=none(d.get("classification")).replace(" | ", ", "), v="" if amount(shade) and not shade_of(shade) else shade_of(shade), q=show_amount(q), k=kd,
                g=f'd{d.get("master_id") or d.get("id")}', u=url, p=round(price, 2), i=img, s=0 if d.get("status") and "vail" not in d["status"] else 1, d=TODAY)


PATHS = {"grims": "make-up", "seja": "adas-kopsana", "kermenis": "adas-kopsana", "mati": "matu-kopsana", "smarzas": "smarzas"}
MAN, WOMAN = re.compile(r"\b(men|man|him|homme|uomo|male|his)\b"), re.compile(r"\b(woman|women|her|femme|donna|girl|lady|miss|mademoiselle|madame|elle|she)\b")


def douglas_old(rows):
    """Rows read before 30 December 18:00 have no "z" and a coarser kind: both follow from what is there."""
    for r in rows:
        if "z" not in r:
            r["z"], r["t"] = r["e"][:12], r["t"].replace(" | ", ", ")
            n = plain(r["n"])
            who = "man" if MAN.search(n) else "woman" if WOMAN.search(n) else ""
            r["k"] = "" if OUT.search(fold(r["t"])) else kind([PATHS[KIND[r["k"]][0]], r["t"]], "", who) or r["k"]
    size = defaultdict(Counter)
    for r in rows:                       # a shade's own page does not repeat how much is inside: the other shades of the product say it
        if r["q"] and not r["q"].endswith(" gab"):
            size[r["g"]][r["q"]] += 1
    for r in rows:
        r["q"] = "" if r["q"].endswith(" gab") else r["q"]      # "200 gab" of a 200 ml cleanser: Douglas counts pieces where it has no size
        if not r["q"] and len(size[r["g"]]) == 1:
            r["q"] = next(iter(size[r["g"]]))
        if r["v"] and plain(r["v"]).startswith(plain(r["n"]) + " "):   # "Lip Gloss - Freya" in Lip Gloss
            r["v"] = shade_of(r["v"][len(r["n"]):].strip(" -–:")) or r["v"]
    return [r for r in rows if r["k"]]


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


# words that open the Latvian description at the end of a name: "Purete Thermale | attīroša želeja"
SPEAK = set("""krems krema kremi serums losjons gels balzams zeleja fluids emulsija lidzeklis maska maskas sejas seja sejai kermena kermenim matu matiem roku rokam acu acim lupu lupam kaju kajam pedu pedam
nakts dienas tonalais tonalie toniks tonika tonejoss sprejs dezodorants antiperspirants sampuns kondicionieris putas skrubis pilings pienins ella ellas ellu udens koncentrats ampulas plaksteri ziepes pulveris pasta
pudersampuns kremputas kremmaska kremgels gelkrems aizsargkrems aizsargbalzams konturzimulis zimulis tusa krasa laka lakas pudera puderis saules mitrinoss barojoss intensivs micelarais uzacu skropstu nagu
zobu duras dusas vannas pret adai plaukstu salvetes smarzas tualetes parfimets komplekts lokana izsmidzinams aerosols vasks mals konditors zele akvafluids ziede stiks vaigu sartums korektors bronzeris iluminators izgaismotajs laineris ota otas suklis ena enas palete praimeris
baze fiksators grims grima viegls viegla maigs maiga bagatigs bagatiga dabisks dabiska kopjoss kopjosa aromats odekolons smarzudens oksidants krasviela krasojoss peelings losjonsserums kapsulas eliksirs
sviests kremveida gelveida ellveida pudersveida pudercukurs atjaunojoss nostiprinoss attiross matejoss anti-novecosanas sarkana melna zila brunajiem gaisiem matiem""".split())
MARKS = re.compile("[āčēģīķļņōŗšūž]")


def split_type(name):
    """"Studio Fix Concealer korektors" -> ("Studio Fix Concealer", "korektors"): shops here put the kind of product, in Latvian, last.
    The description starts at the first Latvian word; a name that is Latvian from its first word stays whole."""
    toks = tidy(name).split()

    def speaks(i):
        w = toks[i].strip(",.;:()") if i < len(toks) else ""
        if not w or w.isupper() and len(w) > 1:
            return False
        if fold(w) in SPEAK or w[0].islower() and MARKS.search(w):
            return True
        return bool(MARKS.search(w.lower())) and speaks(i + 1)      # "Nomierinošs krēms", but not "Jūrmala SPF 50"
    at = next((i for i in range(len(toks)) if speaks(i)), None)
    if at is None:
        m = re.match(r"^(.*?[A-Z0-9)\]+!%’].*?)\s+([a-zāčēģīķļņšūž][^A-Z0-9]*)$", name)
        return (m.group(1).strip(" ,-"), m.group(2).strip(" ,-")) if m and len(m.group(1)) > 2 and SPEAK & set(fold(m.group(2)).split()) else (tidy(name), "")
    while at > 1 and toks[at - 1].islower() and len(toks[at - 1]) > 4 and re.search(r"(?:[ao]s|ais|ajs|u|a|i|am|iem)$", fold(toks[at - 1])):   # "pretgrumbu krēms", "dubultdevas krēms"
        at -= 1
    clean = lambda x: re.sub(r"(?:[\s,;-]+(?:\d+\s*)?[x×]|[\s,;-]+\d*\s*pāris|[\s,;-]+(?:ar|un|pret))$", "", x.strip(" ,;-")).strip(" ,;-")
    head, tail = clean(" ".join(toks[:at])), clean(" ".join(toks[at:]))
    if len(head) < 2:
        tail = tail or tidy(name)
        return tail[:1].upper() + tail[1:], ""
    return head, tail[:1].lower() + tail[1:] if not tail[:2].isupper() else tail


SHORT = set("SPF HA BB CC DD EDP EDT UV UVA UVB AHA BHA PHA LHA XXL XL MAC DSD SOS PH PDRN NMF DHEA NAD EGF EFG CBD IPL LED MSM Q10 AD DS PP PSO AI PM AM II III IV SVR XO CK DKNY YSL BOSS MIU".split())


def calm(name):
    """"DERMOPURE CLINICAL" -> "Dermopure Clinical"; names that are not shouted stay, short letters (SPF, HA, CC) too."""
    letters = [c for c in name if c.isalpha()]
    if len(letters) < 5 or sum(c.isupper() for c in letters) < .8 * len(letters):
        return name
    return " ".join(w if re.search(r"\d", w) or not re.search(r"[^\W\d_]{2}", w) or set(re.findall(r"\w+", w)) & SHORT else w.lower() if i and w in ("OF", "AND", "FOR", "THE", "WITH", "DE", "DU", "LA", "LE", "À") else
                    "-".join(x[:1] + x[1:].lower() for x in w.split("-")) for i, w in enumerate(name.split()))


def product_of(html):
    """schema.org Product of the page -> (product dict, section path)."""
    blocks = ld_blocks(html)
    for m in re.finditer(r'"type":"application/ld\+json","children":("(?:[^"\\]|\\.)*")', html):   # Euroaptieka hands it to the browser as text
        try:
            d = json.loads(json.loads(m.group(1)))
        except ValueError:
            continue
        blocks += d if isinstance(d, list) else [d]
    p = next((d for d in blocks if d.get("@type") == "Product" or isinstance(d.get("@type"), list) and "Product" in d["@type"]), None)
    names = []
    for d in blocks:
        if d.get("@type") == "BreadcrumbList" and not names:
            for x in d.get("itemListElement") or []:
                it = x.get("item")
                names.append(tidy(x.get("name") or (it.get("name") if isinstance(it, dict) else "")))
    names = [n for n in names if n and fold(n) not in ("sakumlapa", "sakums", "home", "e aptieka", "e   aptieka", "produktiem", "e-veikals", "nachalo", "galvena")]
    if p and names and plain(names[-1]) == plain(p.get("name")):
        names = names[:-1]
    return p, names


def offer_of(p):
    off = p.get("offers") or {}
    off = off[0] if isinstance(off, list) and off else off
    off = off if isinstance(off, dict) else {}
    try:
        price = float(off.get("price") or off.get("lowPrice") or 0)
    except (TypeError, ValueError):
        price = 0
    return off, price


NEEDS_CARD, NEEDS_CODE = re.compile(r"lojalit|klub|karte|karti|biedr"), re.compile(r"\bkods?\b|\bkodu\b|kupon|promo ?kod")


def euro_price(html):
    """Euroaptieka: schema.org has the regular price; what is paid is in the page's own data, in cents -> (price for everybody, card price or None), None = unreadable."""
    t = re.sub(r'\\+"', '"', html)
    m = re.search(r'"price":\{"price":(\d+),"regularPrice":(\d+)', t)
    if not m:
        return None
    now, full = int(m.group(1)) / 100, int(m.group(2)) / 100
    if now >= full:
        return now, None
    d = re.compile(r'"discount":\{(.*?)"metaData"', re.S).search(t, m.end(), m.end() + 6000)
    if not d:
        return None
    d = d.group(1)
    said = fold(" ".join(re.findall(r'"(?:amountDiscountText|badgeText|promoTitle|promoTooltip|promoDesc|visibleLabel)":"([^"]*)"', d)))
    if re.search(r'"isCoupon":(?!null|false)', d) or NEEDS_CODE.search(said):
        return full, None                # only with a code from an advertisement
    if '"isLoyalty":true' in d or NEEDS_CARD.search(said):
        return full, now if now >= 9 else None
    return (now if now >= 9 else full), None   # the shop's discounts begin at a basket of 9 euros


def inta_price(html, full):
    """Internetaptieka: schema.org has the price before the discount; the page's own price tag and its text have what is paid. None = they disagree."""
    tags = [t for t in re.findall(r"<meta\b[^>]*>", html) if re.search(r'(?:property|name|itemprop)="(?:product:price(?::amount)?|product:sale_price:amount|og:price:amount|price)"', t)]
    got = {float(m.group(1).replace(",", ".")) for m in (re.search(r'content="(\d+(?:[.,]\d+)?)', t) for t in tags) if m}
    now = min(got) if got else None
    sale = re.search(r"Cena ar atlaidi:?\s*(\d+[.,]\d\d)", re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&nbsp;", " ", html)))
    sale = float(sale.group(1).replace(",", ".")) if sale else None
    if now is None or now > full + .005 or now < full - .005 and sale is not None and abs(sale - now) > .005:
        return None
    return now


def shop_page(html, url, shop):
    """A product page of a shop that describes its product with schema.org -> rows ([] = not for us, None = unreadable)."""
    p, crumbs = product_of(html)
    path = url.replace(BSHOPS[shop]["base"], "")
    if not p:
        r = R.parse_page(html, url, "clothing") if shop == "tradehouse" else None
        if not r:
            return None
        p = dict(name=r["name"], brand=dict(name=r.get("brand") or ""), image=r.get("image") or "", offers=dict(price=r["price"], priceCurrency=r.get("currency") or "EUR", availability="InStock" if r.get("in_stock") is not False else "OutOfStock"))
        crumbs = [c.strip() for c in (r.get("crumbs") or "").split(">") if c.strip()]
    off, price = offer_of(p)
    name = tidy(p.get("name"))
    if not price or str(off.get("priceCurrency") or "EUR") != "EUR" or WORN.search(fold(name)):
        return []
    brand = p.get("brand")
    brand = tidy(brand.get("name") if isinstance(brand, dict) else brand)
    img = p.get("image")
    img = img[0] if isinstance(img, list) and img else img
    img = img.get("url") if isinstance(img, dict) else img
    img = img if isinstance(img, str) else ""
    code = next((c for c in (ean(p.get(k)) for k in ("gtin13", "gtin", "gtin14", "gtin12", "gtin8")) if c), None)
    extra = {}
    if shop == "euroaptieka":      # "price":190 is 1,90; believed only when the page also shows it so
        euros, cents = divmod(int(round(price)), 100)
        got = euro_price(html)
        if price != int(price) or not re.search(rf"(?<!\d){euros}[.,]{cents:02d}(?!\d)", html) or not got:
            return []
        price = got[0]
        extra["cp"] = got[1]
    if shop == "internetaptieka":
        price = inta_price(html, price)
        if not price:
            return []
    if shop == "tradehouse":
        m = re.search(r"_(\d{13})\.(?:png|jpe?g|webp)", img, re.I)
        code = ean(m.group(1)) if m else None
        crumbs = [tidy(x) for x in re.findall(r'<a[^>]+href="(?:https://tradehouse\.lv)?/products/categories/[^"]*"[^>]*>\s*([^<]{3,60}?)\s*</a>', html)][-4:] or crumbs
        q0 = re.search(r"Tilpums,\s*(ml|g)\s*<[^>]*>(?:\s*<[^>]*>)*\s*(\d+(?:[.,]\d+)?)\s*<", html)
        extra["q"] = show_amount(amount(f"{q0.group(2)} {q0.group(1)}")) if q0 else ""
    short, typ = split_type(AMOUNT.sub("", strip_brand(name, brand)).strip(" ,-"))
    kd = kind(crumbs, f"{typ} {name}")
    if not kd:
        return []
    stock = "out" not in str(off.get("availability") or "").lower()
    base = dict(b=brand, n=short[:90], t=typ[:90], v="", q=show_amount(amount(name) or amount(p.get("size"))) or extra.get("q", ""), k=kd, g=path, u=path, p=round(price, 2), i=img, s=1 if stock else 0, d=TODAY,
                c=" > ".join(crumbs)[:160])   # the section is kept, so that better rules for kinds reach what is already read
    if BSHOPS[shop].get("pv"):
        base["pv"] = BSHOPS[shop]["pv"]
    if extra.get("cp"):
        base.update(cp=round(extra["cp"], 2), cc="*klienta karti")
    if shop == "stockmann":
        return stockmann_rows(html, base, code, off, img)
    return [dict(e=code, **base)] if code else []


def stockmann_rows(html, base, code, off, img):
    """The page's own barcode is "manufacturerSKU"; each shade's picture is named after that shade's barcode."""
    m = re.search(r'manufacturerSKU"[^>]*>.{0,200}?<td[^>]*>\s*(\d{8,14})\s*<', html, re.S)
    code = code or (ean(m.group(1)) if m else None)
    top = html[html.find('class="prices"'):][:2500] if 'class="prices"' in html else ""
    if "Pastāvīgā Klienta cena" in unescape(top):     # the lower price is only for holders of the shop's card
        spec = off.get("priceSpecification") or {}
        spec = spec[0] if isinstance(spec, list) and spec else spec
        full = float((spec or {}).get("price") or 0)
        if full <= base["p"]:
            return []
        base.update(cp=base["p"], cc="*klienta karti", p=round(full, 2))
    if re.search(r"sākot no", unescape(top)):         # shades at different prices: the page does not say which is which
        return []
    rows = {}
    for x in re.finditer(r'data-attr-value="([^"]+)"[^>]*class="[^"]*color-value([^"]*)"[^>]*style="background-image:\s*url\(([^)]+)\)', html):
        f = re.search(r"/(\d{12,13})\.(?:jpg|png|webp)", x.group(3))
        e = ean(f.group(1)) if f else None
        if e and e not in rows:
            rows[e] = dict(e=e, **dict(base, v=shade_of(x.group(1)).title() if x.group(1).isupper() else shade_of(x.group(1)), i=x.group(3).strip("'\" "), s=0 if "unselectable" in x.group(2) else base["s"]))
    if code and code not in rows and not rows:
        rows[code] = dict(e=code, **base)
    if not rows:
        f = re.search(r"/(\d{12,13})\.(?:jpg|png|webp)", img)
        if f and ean(f.group(1)):
            rows[ean(f.group(1))] = dict(e=ean(f.group(1)), **base)
    return list(rows.values())


# ----------------------------------------------------------------------------- reading
# Brands that several shops here sell come first, so that the first nights already give comparisons
FIRST = """maybelline loreal max factor rimmel nyx essence catrice revolution lancome dior givenchy yves saint laurent clinique estee lauder mac benefit isadora lumene garnier nivea la roche posay vichy
cerave bioderma avene the ordinary eucerin paese eveline bourjois clarins shiseido guerlain hugo boss versace armani calvin klein lacoste dolce gabbana gucci chanel kylie huda beauty nars bobbi brown artdeco
biotherm kiehls caudalie uriage svr nuxe collistar pupa make up factory gosh sensai olaplex wella schwarzkopf kerastase redken matrix moroccanoil davines paco rabanne rabanne jean paul gaultier carolina herrera
marc jacobs chloe burberry montblanc davidoff azzaro bvlgari hermes prada valentino narciso rodriguez issey miyake lattafa zadig voltaire jimmy choo michael kors tom ford cosrx beauty of joseon some by mi
missha holika tonymoly mixa bielenda ziaja syoss gliss elseve pantene head shoulders dove rexona old spice real techniques ecotools essie opi sally hansen semilac""".split("\n")
FIRST = {w for line in FIRST for w in line.split() if len(w) > 2}


def fresh(rows, shop):
    """Today's rules for names and kinds on rows read earlier."""
    if shop == "douglas":
        return settle_upc(douglas_old(rows))
    for r in rows:
        r["n"], r["t"] = split_type(f'{r["n"]} {r["t"]}'.strip())
        if r.get("c"):
            r["k"] = kind(r["c"].split(" > "), f'{r["t"]} {r["n"]}') or r["k"]
        elif shop != "stockmann" and not KIND[r["k"]][2].search(fold(r["t"] or r["n"])):   # read before 30 December 19:00, section unknown
            r["k"] = next((k for k, g, _, _ in KINDS if g == KIND[r["k"]][0] and KIND[k][2].search(fold(r["t"] or r["n"]))), r["k"])
    return rows


def rows_path(shop):
    return os.path.join(BDATA, "raw", f"{shop}.jsonl")


def load_rows(shop):
    try:
        rows = [json.loads(x) for x in open(rows_path(shop), encoding="utf-8") if x.strip()]
        return [r for r in rows if r.get("pv") == BSHOPS[shop].get("pv")]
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
    # the lists that say for whom a perfume is come last, so that their answer stays
    for top in ("make-up", "adas-kopsana", "matu-kopsana", "smarzas/nisas-aromati", "smarzas/unisex", "smarzas/viriesu-smarzas", "smarzas/sieviesu-smarzas"):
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


WORDS = re.compile(r"krem|serum|sampun|shampoo|balzam|balm|mask|losjon|lotion|gel|zelej|micel|tonik|tonis|tonal|puder|powder|tusa|lup|lip|skropst|uzac|brow|ella|oil|pien|ziep|dus|vann|dezodor|smarz|parf|tualetes|"
                   r"spf|saules|sun|kondicion|matu|mati|hair|sejas|face|acu|acim|eye|nagu|nail|ota|korektor|sarkt|sartum|bronz|sprej|mist|skrub|piling|peel|cream|cleans|attir|mazgas|esenc|essence|ampul")


def read_pages(shop, P, book, st, other, brands, urls=None, whole=False):
    """Product pages in turn: compared ones again first, then new ones (known brands first), then the rest."""
    base, cfg, no = BSHOPS[shop]["base"], BSHOPS[shop], st.setdefault("no", {})
    if urls is None:
        maps, urls, done = list(cfg["maps"]), [], set()
        while maps and len(done) < 80 and P.blocks < 2:
            m = maps.pop(0)
            m = m if m.startswith("http") else base + m
            if m in done:
                continue
            done.add(m)
            raw = P.get(m)
            locs = [unescape(x) for x in re.findall(r"<loc>\s*([^<\s]+)", raw)] if isinstance(raw, str) else []
            maps += [x for x in locs if ".xml" in x and re.search(cfg.get("sub", "."), x)]
            urls += [x.replace(base, "") for x in locs if ".xml" not in x and re.match(cfg["product"], x.replace(base, ""))]
        urls = [u for u in dict.fromkeys(urls) if WORDS.search(u) or set(re.split(r"[/_-]", u)) & brands]
    seen = {g: max(r["d"] for r in p.values()) for g, p in book.pages.items() if p}
    if whole:   # the shop's own list was read to the end: what is not in it is gone
        live = set(urls)
        for g in [g for g in seen if g not in live]:
            book.stats["gone"] += 1
            del book.pages[g], seen[g]
    popular = lambda u: len(set(re.split(r"[/_-]", u)) & brands)
    fresh = sorted((u for u in urls if u not in seen and u not in no), key=lambda u: -min(2, popular(u)))
    hot = sorted((g for g, p in book.pages.items() if p and seen[g] < TODAY and any(e in other for e in p)), key=lambda g: seen[g])
    hs = set(hot)
    cold = sorted((g for g in seen if seen[g] < TODAY and g not in hs), key=lambda g: seen[g])
    cut = (date.today() - timedelta(days=KEEP_DAYS - 4)).isoformat()
    R.log(shop, f"addresses: {len(urls)}; to check again: {len(hot)} compared, {len(cold)} other; not read yet: {len(fresh)}")
    left = P.deadline - time.time()
    for part, end in ((hot, time.time() + left * .5), ([g for g in cold if seen[g] <= cut], time.time() + left * .75), (fresh, None), (hot, None), (cold, None)):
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
            rows = shop_page(html, base + g, shop) if isinstance(html, str) and html else None
            if rows is None:
                book.stats["failed"] += 1
                if book.stats["failed"] <= 3 and isinstance(html, str):
                    R.log(shop, f"no product data on {g}: {len(html)} characters")
                if book.stats["failed"] > 200 and not book.stats["checked"]:
                    R.log(shop, "nothing readable, stopping")
                    return
                continue
            seen[g] = TODAY
            book.put(g, rows)
            if not rows:
                no[g] = TODAY
                book.stats["skipped"] += 1


def read_stockmann(P, book, st, other, brands):
    base, urls, n, total, whole = BSHOPS["stockmann"]["base"], {}, 0, 1, False
    while n < min(total, 12000) and P.blocks < 2 and not P.out_of_time():
        html = P.get(f"{base}/lv-lv/kosmetika?start={n}&sz=48")
        if not isinstance(html, str):
            break
        got = [u for u in re.findall(r'href="(?:https://www\.stockmann\.lv)?(/lv-lv/[^"?#]+/\d+\.html)', html) if u not in urls]
        m = re.search(r"(\d[\d\s\xa0.,]*)\s*Rezultāti", unescape(html))
        total = int(re.sub(r"\D", "", m.group(1))) if m else total
        book.stats["lists"] += 1
        for u in got:
            urls[u] = 1
        n += 48
        if not got:
            break
        whole = n >= total
    R.log("stockmann", f"in the beauty list: {len(urls)} of {total}")
    read_pages("stockmann", P, book, st, other, brands, list(urls), whole and len(urls) > total * .9)


READ = {"douglas": read_douglas, "stockmann": read_stockmann}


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
        READ[shop](P, book, st, other, brands) if shop in READ else read_pages(shop, P, book, st, other, brands)
    rows = book.rows()
    stats = dict(book.stats, pages=P.count, rows=len(rows), blocked=P.blocks >= 2, ok=P.ok, day=TODAY)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(dict(shop=shop, rows=rows, state=st, stats=stats), f, ensure_ascii=False, separators=(",", ":"))
    print(f"{shop}: {json.dumps(stats)}")


# ----------------------------------------------------------------------------- one item, many shops
def same_shade(a, b):
    """The makers' shade names differ in spelling, not in meaning: "Icegleam" / "ICE GLEAM", "Universal" / "Universelle", "1 Rose" / "1 Cotton Candy" (the number agrees),
    "01" / "Black" (a number cannot be compared with a word). "Cardigan Chic" / "Static Bling" are two shades: one shop has the wrong code."""
    wa, wb = ({str(int(w)) if w.isdigit() else w for w in re.findall(r"[a-z]+|\d+", fold(x)) if len(w) > 1 or w.isdigit()} for x in (a, b))
    la, lb = ("".join(re.findall(r"[a-z]{3,}", fold(x))) for x in (a, b))
    if not wa or not wb or wa & wb or not la or not lb:
        return True
    return la[:4] == lb[:4] or SequenceMatcher(None, la, lb).ratio() > .6


def agree(offers):
    """Offers with one barcode -> those that really agree on brand, shade and size (the larger camp wins, the shop named first breaks a tie; a price four times higher is a pack or a mistake)."""
    if len(offers) < 2:
        return offers
    camps = []
    for o in sorted(offers, key=lambda o: list(BSHOPS).index(o["shop"])):
        for c in camps:
            if all(brand_same(o["b"], x["b"]) and same_amount(amount(o["q"]), amount(x["q"])) and same_shade(o.get("v"), x.get("v")) and max(o["p"], x["p"]) <= 4 * min(o["p"], x["p"]) for x in c):
                c.append(o)
                break
        else:
            camps.append([o])
    return max(camps, key=len)


def items(day=TODAY):
    """{barcode: [one offer per shop, in stock, cheapest first]}, {barcode: the row that names it} and the count of offers left out."""
    cut = (date.fromisoformat(day) - timedelta(days=KEEP_DAYS)).isoformat()
    by, meta, odd = defaultdict(dict), {}, 0
    for shop in BSHOPS:
        if BSHOPS[shop].get("hold"):     # read, but not shown until its sale prices are read right
            continue
        for r in fresh(load_rows(shop), shop):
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


RANK = {"douglas": 0, "stockmann": 1}


def best_name(main, offers):
    """The shop whose name reads best: Douglas and Stockmann write the maker's own, the others the fullest one that is not only a description."""
    def mark(o):
        latvian = bool(MARKS.search(o["n"].lower())) or fold(o["n"]).split(" ")[0] in SPEAK
        return (not o["n"], RANK.get(o["shop"], 2), latvian, calm(o["n"]) != o["n"], -min(len(o["n"]), 45))
    o = min([main] + [x for x in offers if x["e"] == main["e"]], key=mark)
    t = o["t"] or main["t"] or next((x["t"] for x in offers if x["t"]), "")
    return calm(o["n"]) or t, t if o["n"] else ""


def best_kind(vs):
    """What most shops file it under; Douglas's own classification weighs a little more, "unisex" (nobody said for whom) nothing."""
    vote = Counter()
    for _, main, offers in vs:
        for o in {x["shop"]: x for x in [main] + offers}.values():
            vote[o["k"]] += .01 if o["k"] == "smarzas-unisex" else {"douglas": 1.5, "stockmann": 1.2}.get(o["shop"], 1)
    return vote.most_common(1)[0][0]


def families(its, meta):
    """Shades and sizes of one product together, each still its own barcode with its own prices."""
    fam = defaultdict(list)
    for e, offers in its.items():
        if offers:
            main = meta[e]
            fam[f"{main['shop']}:{main['g']}"].append((e, main, offers))
    one = {}                             # 30 ml and 100 ml of one perfume often have a page each: together when every shade and size is there once
    for key in sorted(fam):
        m = fam[key][0][1]
        name, has = (brand_key(m["b"]), plain(m["n"]), plain(m["t"])), {(plain(x["v"]), x["q"]) for _, x, _ in fam[key]}
        if name in one and name[1] and m["shop"] == one[name][2] and ("", "") not in has | one[name][1] and not has & one[name][1]:
            fam[one[name][0]] += fam.pop(key)
            one[name][1].update(has)
        elif name not in one:
            one[name] = (key, has, m["shop"])
    out, used = [], set()
    for key, vs in sorted(fam.items()):
        lead = max(vs, key=lambda v: (len(v[2]), v[0]))[1]
        brand = brand_show([o["b"] for _, _, of in vs for o in of if o["b"]] or [""])
        name, text = best_name(lead, [o for _, _, of in vs for o in of])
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
        out.append(dict(id=ident, b=brand, n=name, t=text[:1].upper() + text[1:], k=best_kind(vs), x=rows))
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
        if shop not in BSHOPS:
            continue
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
