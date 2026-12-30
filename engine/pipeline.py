"""
kaapa daily pipeline: free, automated, runs on GitHub Actions (see .github/workflows/daily.yml).

What it does every day:
  1. Downloads product feeds listed in data/feeds.json (public URLs) and in the FEEDS_JSON
     secret (private affiliate feed URLs that contain API keys).
     Accepted formats - the same ones Latvian shops already make:
        salidzini   <products><product>...   (salidzini.lv XML)
        kurpirkt    <root><item>...          (kurpirkt.lv / ceno.lv XML)
        awin        Awin / affiliate CSV
        google      Google Merchant RSS/XML (<rss><channel><item> with g: fields)
  2. Matches each feed row to kaapa products: EAN -> article number -> name + colour.
     Rows that match nothing become new products (clothes and shoes only).
  3. Replaces that shop's offers with the fresh ones (checked today).
  4. Appends today's lowest price per product to data/history.json (only when prices were refreshed).
  5. Optionally (--check-links, weekly) drops offers whose shop page returns 404/410.
  6. Writes feed.xml (RSS of real discounts), sitemap.xml and a shareable page per product in p/.

Run locally:  python engine/pipeline.py [--check-links] [--feed shop=format=url ...]
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import functools
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from html import escape

sys.path.insert(0, os.path.dirname(__file__))
from matcher import normalize as N  # noqa: E402
from catalog import article_code, canon_brand  # noqa: E402
import listpack
import store  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "data")
SITE = "https://kaapa.lv"
TODAY = date.today().isoformat()
UA = {"User-Agent": "kaapa.lv-feedbot/1.0 (+https://kaapa.lv)"}
CLOTHING = re.compile(r"sneaker|trainer|shoe|apav|kurpe|boot|jeans|džins|dzins|denim|jacket|jaka|parka|coat|mētel|hood|džemper|dzemper|sweat|t-shirt|krekl|pants|bikse|clothing|apģērb|apgerb", re.I)


# ----------------------------------------------------------------------------- download + parse
def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def _t(el, *names):
    for n in names:
        x = el.find(n)
        if x is not None and (x.text or "").strip():
            return x.text.strip()
    return ""


def _num(s):
    s = (s or "").replace("EUR", "").replace("€", "").replace(",", ".").strip()
    m = re.search(r"\d+(\.\d+)?", s)
    return float(m.group(0)) if m else None


def parse(raw: bytes, fmt: str) -> list[dict]:
    rows = []
    if fmt in ("salidzini", "kurpirkt", "ceno"):
        root = ET.fromstring(raw)
        for it in list(root.iter("product")) + list(root.iter("item")):
            rows.append(dict(name=_t(it, "name"), url=_t(it, "link"), price=_num(_t(it, "price")),
                             old=_num(_t(it, "old_price", "price_old")), image=_t(it, "image"),
                             brand=_t(it, "manufacturer", "brand"), ean=_t(it, "ean", "gtin"),
                             mpn=_t(it, "mpn", "model"), color=_t(it, "color"),
                             category=_t(it, "category_full", "category"),
                             stock=_t(it, "in_stock", "stock")))
    elif fmt == "google":
        ns = {"g": "http://base.google.com/ns/1.0"}
        root = ET.fromstring(raw)
        for it in root.iter("item"):
            g = lambda k: (it.findtext(f"g:{k}", default="", namespaces=ns) or "").strip()
            sale, price = _num(g("sale_price")), _num(g("price"))
            rows.append(dict(name=_t(it, "title") or g("title"), url=_t(it, "link") or g("link"),
                             price=sale or price, old=price if sale else None, image=g("image_link"),
                             brand=g("brand"), ean=g("gtin"), mpn=g("mpn"), color=g("color"),
                             category=g("product_type") or g("google_product_category"),
                             stock=g("availability")))
    else:  # awin / generic CSV
        text = raw.decode("utf-8-sig", errors="replace")
        for r in csv.DictReader(io.StringIO(text)):
            k = lambda *ns: next((r[n] for n in ns if r.get(n)), "")
            rows.append(dict(name=k("product_name", "name", "title"), url=k("aw_deep_link", "merchant_deep_link", "link", "url"),
                             price=_num(k("search_price", "price", "store_price")), old=_num(k("rrp_price", "product_price_old", "old_price")),
                             image=k("merchant_image_url", "aw_image_url", "image"), brand=k("brand_name", "brand"),
                             ean=k("ean", "product_GTIN", "gtin"), mpn=k("mpn", "model_number"), color=k("colour", "color"),
                             category=k("merchant_category", "category_name", "category"), stock=k("in_stock", "stock_status")))
    return [r for r in rows if r["name"] and r["url"].startswith("http") and r["price"]]


# ----------------------------------------------------------------------------- matching
BS_BRANDS = {N.norm_brand(b) for b in ("ONLY", "ONLY & SONS", "VERO MODA", "JACK & JONES", "JJXX", "VILA", "PIECES", "NOISY MAY",
                                         "JDY", "OBJECT", "SELECTED FEMME", "SELECTED HOMME", "Y.A.S", "YAS", "ONLY PLAY", "MAMALICIOUS")}
GENERIC = {"hoodie", "hooded", "hood", "hoody", "sweat", "sweatshirt", "jacket", "jeans", "shoes", "shoe", "sneaker", "sneakers",
           "trainers", "mens", "men", "womens", "women", "unisex", "the", "and", "with",
           # garment and shop words that one shop writes and another does not ("Guess kreklkleita Active" = "GUESS Kleita 'Active'")
           "kleita", "kleitas", "kreklkleita", "dzemperkleita", "adita", "maksi", "midi", "mini", "dress", "bikses", "dzinsi", "dzinsa",
           "jaka", "jakas", "virsjaka", "veste", "vestes", "krekls", "kreklins", "tkrekls", "dzemperis", "dzemperi", "adijums", "kardigans",
           "sorti", "svarki", "metelis", "meteli", "parka", "topi", "tops", "top", "bluze", "blouse", "legingi", "leggings", "pants",
           "trousers", "shorts", "skirt", "coat", "vest", "shirt", "tee", "cardigan", "sweater", "sporta", "briva", "laika", "ziemas",
           "sieviesu", "viriesu", "bernu", "sievietem", "viriesiem", "berniem", "ar", "kapuci", "rava", "dzersija",
           "socks", "sock", "backpack", "bag", "cap", "beanie", "crewneck", "zekes", "cepure", "soma", "mugursoma"}
SYNONYM = {"ox": "low", "high": "hi"}


@functools.lru_cache(maxsize=200_000)
def tokens(s):
    """Model words only: garment words are dropped (category is checked separately), synonyms unified."""
    out = set()
    for w in re.findall(r"[a-z0-9]+", N.norm_text(s)):
        w = SYNONYM.get(w, w)
        if len(w) > 1 and w not in GENERIC:
            out.add(w)
    return out


# Words that turn a model into a different product (variant, kids size, material edition).
VARIANT = {"beta", "lv8", "se", "prm", "premium", "prem", "lx", "mid", "high", "hi", "low", "gtx", "gore", "tex", "goretex", "flyease",
           "next", "nature", "nn", "crsnt", "shadow", "platform", "bold", "stack", "indoor", "pro", "wtr", "gs", "ps", "td", "kids",
           "kid", "junior", "jr", "plus", "lift", "move", "wide", "vintage", "deluxe", "dlx", "tech", "utility", "react", "sp", "lo",
           "mule", "slip", "boot", "winter", "ess", "trnd", "velvet", "ltr", "leather", "suede", "fleece", "crsnt", "jacquard", "knit",
           "parka", "vest", "gilet", "short", "shorts", "pant", "pants", "tee", "shirt", "polo", "zip", "crew", "baby", "toddler", "bungee","rugged","lugged","cord","sniega","ziemas","zabaki","siltinati",
           # slide families: Adilette, Adilette Aqua, Adilette Shower, Adilette Comfort and Adifom Adilette are different products
           "aqua","shower","comfort","adifom","22","atr","tr"}
# Family names that on their own do not say which product it is ("Adilette" alone can be any of five slides):
# a kaapa product named only that is joined by article number or barcode, never by name.
AMBIGUOUS = {"adilette"}


LINE_WORDS = {"performance", "sportswear", "originals", "sportstyle", "baseina", "apavi", "ieslucenes", "slides", "slide", "sandales",
              "sandals", "sandal", "pool", "unisex", "sporta", "iesluc", "flip", "flops", "cibas", "pludmales", "beach", "men", "women",
              "vriesu", "sieviesu", "berniem", "kids"}


def family_only(name, brand=""):
    """The name says only an ambiguous family ("Adilette"), apart from shop words, the product line and colours."""
    t = {w for w in tokens(name) - tokens(brand) - LINE_WORDS if not re.fullmatch(r"\d{5,}", w) and not N.norm_color(w)[0]}
    return bool(t) and t <= AMBIGUOUS


KIDS_MARK = re.compile(r"(?<![A-Za-z0-9])(J|C|I|EL|CF|K|W|M)(?![A-Za-z0-9])")


def url_words(url):
    """Words of the last part of a product URL, without article codes ('campus-00s-beta-js3790-10-cnf' -> campus 00s beta)."""
    slug = re.sub(r"[?#].*$", "", url or "").rstrip("/").split("/")[-1]
    return " ".join(w for w in re.split(r"[-_.]", slug) if w and not re.search(r"\d.*[a-z]|[a-z].*\d", w) or w in ("00s", "1906"))


def name_numbers(name):
    """Numbers in a model name, also inside codes ("MR530" -> 530, "2.0" -> 2); pack counts ("3 pāri", "2 gab") are left out."""
    t = re.sub(r"\b\d+\s*(pari|pāri|gab|pack|pk|pcs|pairs?)\b", " ", N.norm_text(name or ""))
    return {re.sub(r"\.0$", "", n).lstrip("0") or "0" for n in re.findall(r"\d+(?:\.\d+)?", t)}


CODE_RX = re.compile(r"\b([A-Z]{1,3}\d{4,6}(?:[-_ ]?\d{3})?|\d{6}[-_]\d{3}|[A-Z]{2}\d{4}[A-Z]?\d{0,3}"
                     r"|[A-Z]{2}0[A-Z]{2}\d{5}|[A-Z]\d{2}[A-Z]\d{6}|[MW]\d[A-Z]{2,4}\d{2}[A-Z0-9]{0,5}|\d{5}-\d{4}|A\d{4}-\d{4}|12\d{6}|50\d{6})\b")


def article_codes(p):
    """Maker's article codes seen in a product's data and in the shops' titles and addresses ("DD8959-100", "JQ5859")."""
    out = set()
    if p.get("code"):
        out.add(re.sub(r"[^A-Z0-9]", "", p["code"].upper()))
    for o in p["offers"]:
        if o.get("mpn") and (o is p["offers"][0] or o.get("match") in ("A", "B")):
            c = article_code(N.norm_brand(p.get("brand", "")), o["mpn"])
            if c:
                out.add(re.sub(r"[^A-Z0-9]", "", c.upper()))
        if N.norm_brand(p.get("brand", "")) in N.WHOLE_CODE:
            c = article_code(N.norm_brand(p.get("brand", "")), o.get("title", "")) if o is p["offers"][0] or o.get("match") in ("A", "B") else ""
            if c:
                out.add(re.sub(r"[^A-Z0-9]", "", c.upper()))
            continue
        for t in (o.get("title", ""), (o.get("url") or "").upper().replace("-", " ").replace("_", " ")):
            for m in CODE_RX.findall((t or "").upper()):
                c = re.sub(r"[^A-Z0-9]", "", m)
                if len(c) >= 6 and re.search(r"\d{4}", c):
                    out.add(c)
    return out


def drop_other_codes(p):
    """Offers whose own maker's code differs from the code of the product (the first offer that shows one): another item
    joined earlier by a partial code or by a loose name ("Converse Chuck Taylor" A04689C and 563508C, Tommy "Essential"
    AW0AW19347 and AU0AU01864). A shared barcode outranks the code: those stay. About You shows no maker codes, its
    numbers are its own. Returns how many offers left."""
    import quality as Q
    brand = N.norm_brand(p.get("brand", ""))
    if len(p["offers"]) < 2 or brand not in N.STYLE_ONLY:
        return 0
    def code(o):
        if Q.owner(o["shop"]) == "aboutyou":
            return ""
        return re.sub(r"[^A-Z0-9]", "", (article_code(brand, o.get("mpn") or "", o.get("title") or "") or "").upper())
    codes = [(o, code(o)) for o in p["offers"]]
    ref = next((c for _, c in codes if c), "")
    if not ref:
        return 0
    anchor = {g for o, c in codes if c == ref or o is p["offers"][0] for g in (o.get("gtins") or [])}
    keep = [o for o, c in codes if o is p["offers"][0] or not c or c.startswith(ref) or ref.startswith(c) or anchor & set(o.get("gtins") or [])]
    n = len(p["offers"]) - len(keep)
    if n:
        p["offers"] = keep
        if brand in N.WHOLE_CODE and p.get("code") and article_code(brand, p["code"]) not in ("", ref):
            p["code"] = ref
    return n


def two_items_of_one_shop(p, q):
    """The same shop sells both under its own addresses, with barcodes that have nothing in common: two items, whatever the number says."""
    for a in p["offers"]:
        for b in q["offers"]:
            if a["shop"] == b["shop"] and a.get("url") != b.get("url"):
                ga, gb = set(a.get("gtins") or []), set(b.get("gtins") or [])
                if ga and gb and not ga & gb:
                    return True
    return False


def merge_same_code(products):
    """One product per item: two kaapa products with the same article code, brand, kind and colour become one.
    The rough colour ("grey" here, "beige" there) is only asked when the number does not say the colour itself: a full article
    number (Nike, PUMA, Didriksons ...) and a style number with the maker's shade name ("15357234" BIRCH) already do."""
    import proof
    import quality as Q
    groups = {}
    for p in products:
        if not p["offers"]:
            continue
        brand = N.norm_brand(p.get("brand", ""))
        grp = "shoes" if p.get("cat") == "shoes" else (Q.group_of(Q.anchor_kind(p)) or "clothes")
        for c in article_codes(p):
            groups.setdefault((c, brand, grp, N.norm_color(p.get("color", ""))[0]), []).append(p)
        for o in p["offers"]:
            exact = proof.exact_code(p, o, brand)
            if exact:
                groups.setdefault((exact, brand, grp, "exact"), []).append(p)
    gone, merged = set(), 0
    cat = proof.Catalogue(products)
    for key, ps in groups.items():
        ps = list({id(p): p for p in ps if id(p) not in gone}.values())
        if len(ps) < 2 or not key[3]:
            continue
        ps.sort(key=lambda p: (-len({o["shop"] for o in p["offers"]}), p["id"]))
        while len(ps) > 1:  # every product may start a group: the first one may be another shade of the same style
            keep, rest = ps[0], []
            for other in ps[1:]:
                if not proof.may_merge(keep, other, cat) or two_items_of_one_shop(keep, other):
                    rest.append(other)  # same style number and rough colour, but another shade
                    continue
                have = {o["shop"]: o for o in keep["offers"]}
                if key[3] == "exact" and any(o["shop"] in have and o["url"] != have[o["shop"]]["url"] for o in other["offers"]):
                    rest.append(other)  # the shop lists it twice: nothing to gain, and one listing would be lost
                    continue
                for o in other["offers"]:
                    if o["shop"] not in have:
                        o = dict(o, match="B", why=f"Article number {key[0]} in the shop's data")
                        keep["offers"].append(o)
                        have[o["shop"]] = o
                gone.add(id(other))
                merged += 1
            ps = rest
    if merged:
        print(f"merged {merged} products that had the same article number and colour")
    return [p for p in products if id(p) not in gone]


def gen_numbers(name):
    """Stand-alone generation / model numbers ("Novablast 5", "Air Max 90", "Grand Court 3.0"), not parts of article codes
    ("DD1503 118", "1012C010"), pack counts ("3 pāri") or design names ("3-Stripes", "1-Piece")."""
    t = re.sub(r"\b\d+\s*(pari|pāri|gab|pack|pk|pcs|pairs?)\b|\b\d+\s*-?\s*(stripes?|piece|pc|pakas?)\b|\d+(\"|in|cm|mm)\b", " ", N.norm_text(name or ""))
    toks = re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", t.replace(" .", " "))
    out, prev = set(), ""
    for w in toks:
        if re.fullmatch(r"\d{1,3}(\.\d)?", w) and not (re.search(r"[a-z]", prev) and re.search(r"\d{3,}", prev)) and not re.fullmatch(r"\d{4,}", prev):
            out.add(re.sub(r"\.0$", "", w).lstrip("0") or "0")
        prev = w
    return out


LINE_RX = [("plus", re.compile(r"carmakoma|\bcurve\b|plus[ -]?size|\bplus\b|big ?(?:&|and|un)? ?tall|\bpls\b|\bvmc[a-z]{3,}", re.I)),
           ("petite", re.compile(r"petite", re.I)),
           ("tall", re.compile(r"(?<!big & )(?<!big and )(?<!big )\btall\b", re.I)),
           ("maternity", re.compile(r"maternity|mama\.?licious|grūtniec|grutniec|\bolm[a-z]{3,}|\bvmm[a-z]{3,}", re.I))]  # OLM/VMM/VMC: Bestseller's line prefixes


def line_of(*texts):
    """The size line a garment belongs to: plus size (Carmakoma, Curve, Big & Tall), petite, tall, maternity.
    The same model name in another line is another item with its own barcodes ("Levi's 501 Big & Tall" is not "501")."""
    t = " ".join(x or "" for x in texts)
    return frozenset(k for k, rx in LINE_RX if rx.search(t))


def line_conflict(p, title, url=""):
    """True when a name-only match would join two size lines (apparel only: "Air Max Plus" is a shoe model, not a line)."""
    if p.get("cat") == "shoes":
        return False
    first = (p.get("offers") or [{}])[0]
    return line_of(title, url_words(url)) != line_of(p.get("name", ""), first.get("title", ""), url_words(first.get("url", "")))


def variant_conflict(product_name, row_name, url=""):
    """True when the shop's name or page address shows a variant the kaapa product is not:
    'Campus 00s BETA', kids sizes ('Campus 00s J', 'GS'), editions ('LTR', 'SE')."""
    pt = tokens(product_name)
    rt = tokens(row_name) | tokens(url_words(url))
    if (rt - pt) & VARIANT:
        return True
    gp, gr = gen_numbers(product_name), gen_numbers(row_name)
    if bool(gp) != bool(gr):  # "Dynablast" next to "Dynablast 6", "Air Max" next to "Air Max 90": which generation is unknown
        return True
    nums_p, nums_r = name_numbers(product_name), name_numbers(row_name)
    if nums_p and nums_r and not nums_p <= nums_r:  # Galaxy 6 is not Galaxy 8, Runfalcon 2.0 is not Runfalcon 6; MR530 is a 530
        return True
    return bool(KIDS_MARK.search(row_name or "")) and not KIDS_MARK.search(product_name)


def match(row, products):
    """Returns (product, tier, why) or (None, ...). EAN > article number > name + colour."""
    brand = N.norm_brand(row["brand"]) if row["brand"] else None
    if not brand:  # Weekend's catalogue data has no brand field: the title names it ("Athlecia sporta jaka Hero")
        from catalog import canon_brand
        cb = canon_brand("", row["name"])
        brand = N.norm_brand(cb) if cb else None
    row_words = " " + N.norm_text(row["name"]) + " "
    blob = f'{row["name"]} {row["mpn"]} {row["url"]}'.upper()
    kind = N.guess_category(f'{row["name"]} {row.get("url", "")}')
    from quality import gtin as _gtin, kind_of_texts, anchor_kind, kinds_conflict, weak_name, hood_conflict
    row_eans = {g for g in ([_gtin(row.get("ean"))] + [_gtin(x) for x in (row.get("eans") or [])]) if g}
    if row_eans:
        for p in products:
            shared = row_eans & set(p.get("eans") or [])
            if shared and (not brand or not p.get("brand") or N.norm_brand(p["brand"]) == brand):
                return p, "A", f"Same barcode {min(shared)}"
    row_kind = kind_of_texts([row["name"], row.get("url", "")])
    # the row's own maker code, read the brand's way ("D6811D 43 C9999" is Geox's D6811D00043C9999)
    row_code = (article_code(brand, row["name"], row.get("mpn") or "", row.get("url", "")) if brand else "").upper().replace("-", "")
    for p in products:
        code = (p.get("code") or "").upper()
        if brand and N.norm_brand(p["brand"]) != brand or not N.same_kind(kind, p.get("cat", "")):
            continue
        if not brand and (" " + N.norm_text(p.get("brand", "")) + " ") not in row_words:
            continue  # brand unknown: the other brand's model of the same name ("Hero") is not this one
        if kinds_conflict(row_kind, anchor_kind(p), strong=True):
            continue
        if code and len(code) >= 5 and (code in blob or code.replace("-", "_") in blob or code.replace("-", "") in blob.replace("-", "")
                                        or (len(row_code) >= 8 and code.replace("-", "") == row_code)):
            if N.norm_brand(p["brand"]) in N.STYLE_ONLY:  # the number names the item, not its colour: colours must agree
                pc = N.norm_color(p.get("color"))[0]
                rc0 = N.norm_color(row.get("color") or "")[0] or N.norm_color(row["name"])[0]
                if not (pc and rc0 and pc == rc0):
                    continue
            return p, "B", f"Article number {p['code']} in the shop's product data"
    rc, rc2 = N.norm_color(row["color"] or row["name"])
    if row["color"] and not rc2:
        rc2 = N.norm_color(row["name"])[1] if N.norm_color(row["name"])[0] == rc else None
    rt = tokens(row["name"])
    rcode = article_code(brand, row["name"], row.get("mpn") or "", row.get("url", "")) if brand in N.STYLE_ONLY else ""
    for p in products:
        if brand and N.norm_brand(p["brand"]) != brand or not N.same_kind(kind, p.get("cat", "")):
            continue
        if rcode and p.get("code") and rcode.replace("-", "") != p["code"].replace("-", ""):
            continue  # both carry the maker's number and it differs: same model name, another item
        if not brand and (" " + N.norm_text(p.get("brand", "")) + " ") not in row_words:
            continue  # brand unknown: the other brand's model of the same name ("Hero") is not this one
        ak = anchor_kind(p)
        if kinds_conflict(row_kind, ak):
            continue
        pt = tokens(p["name"])
        if weak_name(pt, p.get("cat", "")) and (row_kind is None or ak is None):
            continue  # "Chase", "Club", "Essentials": a collection name, not a model; both shops must name the same garment
        if p.get("offers") and hood_conflict(row["name"], p["offers"][0].get("title", "")):
            continue
        nums_p, nums_r = N.model_numbers(pt), N.model_numbers(rt)
        if nums_p and nums_r and not nums_p <= nums_r:
            continue
        if not pt or len(pt & rt) / len(pt) < 1:
            continue
        if family_only(p["name"], p["brand"]) or family_only(row["name"], row["brand"] or p["brand"]):
            continue  # the name alone cannot tell which model it is
        if variant_conflict(p["name"], row["name"], row.get("url", "")):
            continue
        if line_conflict(p, row["name"], row.get("url", "")):
            continue  # Curve / Carmakoma / Big & Tall / Petite / Maternity next to the standard line: another item
        pc, pc2 = N.norm_color(p["color"])
        if pc and rc and pc == rc and pc2 == rc2:  # both colours must agree: white != white/black
            return p, "N", "Model name and colour match"
    return None, None, None


def new_product(row, shop):
    brand = row["brand"] or row["name"].split()[0]
    color, _ = N.norm_color(row["color"] or row["name"])
    cat = N.guess_category(row["name"] + " " + row["category"])
    model = re.sub(re.escape(brand), "", row["name"], flags=re.I).strip(" -·") or row["name"]
    pid = re.sub(r"[^a-z0-9]+", "-", N.norm_text(f"{brand} {model}"))[:48].strip("-") + "-" + shop[:2]
    hexes = {"white": ["#f4f3ef", "#e8e6e0", "#d6d3cc"], "black": ["#1f1f21", "#2b2b2e", "#9a9a9a"], "navy": ["#24305a", "#1b2540", "#e9e6df"],
             "blue": ["#5e7fae", "#4f6f9c", "#c99a3c"], "grey": ["#8d8d92", "#7d7d82", "#e9e6df"], "green": ["#4f6a45", "#43593a", "#e9e6df"],
             "beige": ["#c8b79a", "#b9a787", "#3a3a3a"], "red": ["#a3242f", "#8d1f29", "#e9e6df"], "brown": ["#6b4a33", "#5a3e2b", "#e9e6df"]}
    return dict(id=pid, fam=pid, brand=brand, name=model,
                cat=cat if cat in ("shoes", "jeans", "jacket", "hoodie") else "hoodie", color=color or "multi",
                hex=hexes.get(color or "", ["#9a9a9a", "#7d7d82", "#e9e6df"]), code=row["mpn"] or "", eans=[row["ean"]] if row["ean"] else [], offers=[])


def apply_feed(products, shop, rows):
    fresh = {}
    added = 0
    for r in rows:
        if not CLOTHING.search(f'{r["name"]} {r["category"]}'):
            continue
        p, tier, why = match(r, products)
        if p is None:
            p = new_product(r, shop)
            if any(x["id"] == p["id"] for x in products):
                continue
            products.append(p)
            added += 1
            tier, why = "A" if r["ean"] else "N", "Listed by the shop's own feed"
        if r["ean"]:
            p.setdefault("eans", [])
            if r["ean"] not in p["eans"]:
                p["eans"].append(r["ean"])
        o = dict(shop=shop, title=r["name"], price=round(r["price"], 2), ref=r["old"] if r["old"] and r["old"] > r["price"] else None,
                 refType="was" if r["old"] else None, url=r["url"], checked=TODAY, how="feed", match=tier, why=why)
        if r["ean"]:
            o["gtins"] = [r["ean"]]
        if p["id"] not in fresh or o["price"] < fresh[p["id"]]["price"]:
            fresh[p["id"]] = o
    for p in products:
        p["offers"] = [o for o in p["offers"] if o["shop"] != shop]
        if p["id"] in fresh:
            p["offers"].append(fresh[p["id"]])
    return len(fresh), added


# ----------------------------------------------------------------------------- link check
def check_links(products):
    gone = 0
    for p in products:
        keep = []
        for o in p["offers"]:
            try:
                req = urllib.request.Request(o["url"], method="HEAD", headers=UA)
                urllib.request.urlopen(req, timeout=20)
                keep.append(o)
            except urllib.error.HTTPError as e:
                if e.code in (404, 410):
                    gone += 1
                else:
                    keep.append(o)  # 403/429 = shop blocks bots; not proof the item is gone
            except Exception:
                keep.append(o)
        p["offers"] = keep
    return gone


# ----------------------------------------------------------------------------- outputs
SHOPNAMES = {}


CAT_LV = {"shoes": "Apavi", "jeans": "Džinsi", "jacket": "Jakas", "hoodie": "Džemperi", "apparel": "Citi"}
COLOUR_LV = {"dark blue": "tumši zila", "light blue": "gaiši zila", "cream": "krēmkrāsa", "off white": "pienbalta", "off-white": "pienbalta",
             "dark grey": "tumši pelēka", "light grey": "gaiši pelēka", "olive": "olīvzaļa", "khaki": "haki", "burgundy": "bordo", "white": "balta", "black": "melna", "grey": "pelēka", "navy": "tumši zila", "blue": "zila", "green": "zaļa", "beige": "bēša",
             "red": "sarkana", "brown": "brūna", "pink": "rozā", "yellow": "dzeltena", "orange": "oranža", "purple": "violeta", "multi": "daudzkrāsaina"}


def colour_lv(c):
    return " / ".join(COLOUR_LV.get(x.strip().lower(), x.strip()) for x in str(c or "").split("/"))


def eur(v):
    return f"{v:.2f}".replace(".", ",") + "\u00a0€"


def first_screen(prods, n=600, women=220):
    """The most compared products (most shops first), with women's clothing given its own share."""
    rank = sorted((q for q in prods if q.get("image")), key=lambda q: (-len({o.get("shop") for o in q.get("offers", [])}), -len(q.get("offers", [])), q["id"]))
    wom = [q for q in rank if q.get("gender") == "women" and q.get("cat") in ("apparel", "jacket", "jeans")][:women]
    seen = {q["id"] for q in wom}
    rest = [q for q in rank if q["id"] not in seen][:n - len(wom)]
    return rest + wom


SITEMAP_MAX = 45000  # Google reads at most 50,000 addresses (and 50 MB) per sitemap file


def write_sitemaps(urls, updated):
    """sitemap.xml is an index; the addresses go in sitemap-1.xml, sitemap-2.xml ... (root folder, so every
    address sits below its sitemap). The electronics sitemap is listed in the index too."""
    parts = [urls[i:i + SITEMAP_MAX] for i in range(0, len(urls), SITEMAP_MAX)] or [[]]
    names = []
    for n, chunk in enumerate(parts, 1):
        name = f"sitemap-{n}.xml"
        names.append(name)
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
            f.writelines(f"<url><loc>{u}</loc><lastmod>{updated}</lastmod></url>\n" for u in chunk)
            f.write("</urlset>\n")
    for f in os.listdir(ROOT):  # drop parts left over from a bigger catalogue
        m = re.fullmatch(r"sitemap-(\d+)\.xml", f)
        if m and int(m.group(1)) > len(parts):
            os.remove(os.path.join(ROOT, f))
    for extra in ("sitemap-elektronika.xml", "sitemap-riepas.xml", "sitemap-skaistums.xml"):
        if os.path.exists(os.path.join(ROOT, extra)):
            names.append(extra)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        f.writelines(f"<sitemap><loc>{SITE}/{n}</loc><lastmod>{updated}</lastmod></sitemap>\n" for n in names)
        f.write("</sitemapindex>\n")
    return names


def write_site(products, updated):
    """Everything built from the data: product and brand pages, live numbers (stats.json), checks, sitemap, RSS, price drops."""
    os.makedirs(os.path.join(ROOT, "p"), exist_ok=True)
    try:
        for s_ in json.load(open(os.path.join(DATA, "shops.json"), encoding="utf-8"))["shops"]:
            SHOPNAMES[s_["id"]] = s_["name"]
    except Exception:
        pass
    live = [p for p in products if p["offers"]]
    keep = {f'{p["id"]}.html' for p in live}
    for f in os.listdir(os.path.join(ROOT, "p")):
        if f.endswith(".html") and f not in keep:
            os.remove(os.path.join(ROOT, "p", f))
    write_pages(live, updated)
    write_stats(live, updated)
    write_lists(live, updated)
    write_checks(live, updated)
    try:
        kurls = write_categories(live, updated)
    except Exception as e:  # a category page problem must never stop the daily save
        print("category pages failed:", e)
        kurls = []
    urls = [f"{SITE}/", f"{SITE}/en.html", f"{SITE}/about.html", f"{SITE}/cenu-kritumi.html", f"{SITE}/elektronika.html"] + kurls + [f'{SITE}/b/{b}.html' for b in sorted({brand_slug(p["brand"]) for p in live})] + [f'{SITE}/p/{p["id"]}.html' for p in live]
    write_sitemaps(urls, updated)
    ping_indexnow(urls)
    deals = []
    for p in live:
        for o in p["offers"]:
            if o.get("ref") and o["price"] < o["ref"]:
                deals.append((1 - o["price"] / o["ref"], p, o))
    deals.sort(key=lambda x: -x[0])
    from email.utils import format_datetime
    from datetime import datetime, timezone
    rfc = lambda d: format_datetime(datetime.strptime(str(d or updated)[:10], "%Y-%m-%d").replace(hour=6, tzinfo=timezone.utc))
    items = "".join(f"""<item><title>{escape(f'-{round(d*100)}% {p["brand"]} {p["name"]} ({colour_lv(p["color"])}) {eur(o["price"])}')}</title>
<link>{SITE}/p/{p['id']}.html</link><guid isPermaLink="false">{p['id']}-{o['shop']}-{o['price']}</guid><pubDate>{rfc(o.get("checked"))}</pubDate>
<description>{escape(f'{eur(o["price"])}, iepriekš {eur(o["ref"])}, {SHOPNAMES.get(o["shop"], o["shop"])}')}</description>{f'<enclosure url="{escape(p["image"])}" type="image/jpeg" length="0"/>' if p.get("image") else ''}</item>\n""" for d, p, o in deals[:40])
    with open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8") as f:
        f.write(f"""<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>kaapa.lv: īstas atlaides</title><link>{SITE}/</link>
<atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/><language>lv</language>
<description>Apģērbu un apavu cenas, kas ir zem veikala paša 30 dienu vidējās vai iepriekšējās cenas. Atjauno katru dienu.</description><lastBuildDate>{rfc(updated)}</lastBuildDate>\n{items}</channel></rss>\n""")
    write_drops_page(deals[:60], updated)


PAGE_CSS = """*{box-sizing:border-box}body{margin:0;font:16px/1.55 "Inter Tight",system-ui,sans-serif;color:#16110f;background:#fff}
a{color:inherit}header{background:#9e1b32;color:#fff;padding:14px max(5vw,16px);display:flex;align-items:center;justify-content:space-between;gap:12px}
header img{height:26px;width:auto;display:block}header nav a{color:#fff;text-decoration:none;font-weight:600;font-size:14px;opacity:.9;margin-left:14px}
main{max-width:960px;margin:0 auto;padding:22px max(5vw,16px) 40px}.crumb{font-size:13px;color:#7a706c}.crumb a{text-decoration:none}
h1,h2{font-family:Unbounded,"Inter Tight",sans-serif;letter-spacing:-.02em;line-height:1.12;margin:8px 0}h1{font-size:clamp(24px,4.4vw,36px)}h2{font-size:20px;margin-top:34px}
.top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:28px;align-items:start;margin-top:12px}@media(max-width:720px){.top{grid-template-columns:1fr}}
.fig{background:#f4f1ee;border-radius:18px;overflow:hidden;aspect-ratio:1/1;display:grid;place-items:center}.fig img{width:100%;height:100%;object-fit:contain;mix-blend-mode:multiply}
.price{background:#9e1b32;color:#fff;border-radius:16px;padding:16px 18px;margin:14px 0}.price b{font:800 32px/1 Unbounded,sans-serif}.price span{display:block;margin-top:6px;opacity:.85;font-size:14px}
.save{display:inline-block;background:#e6f4ec;color:#17663a;border-radius:999px;padding:4px 12px;font-weight:700;font-size:14px}
.offs{display:grid;gap:8px;margin-top:10px}.off{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:12px;align-items:center;background:#f4f1ee;border-radius:12px;padding:12px 14px}
.off.win{background:#16110f;color:#fff}.off .s{font-weight:700}.off small{display:block;opacity:.65;font-size:12px}.off b{font-size:18px;white-space:nowrap}
.off a{background:#9e1b32;color:#fff;text-decoration:none;font-weight:700;border-radius:10px;padding:10px 14px;white-space:nowrap}.off.win a{background:#fff;color:#16110f}
.cols,.rel{display:flex;flex-wrap:wrap;gap:8px}.cols a,.rel a{border:1px solid #e8e2df;border-radius:999px;padding:7px 13px;text-decoration:none;font-size:14px}.rel a b{color:#9e1b32}
.note{font-size:13px;color:#7a706c;background:#f4f1ee;border-radius:10px;padding:10px 12px;margin-top:22px}.cta{display:inline-block;margin-top:18px;background:#16110f;color:#fff;text-decoration:none;font-weight:700;border-radius:12px;padding:13px 18px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(210px,44vw),1fr));gap:10px;margin-top:12px}.grid a{display:block;text-decoration:none;background:#f4f1ee;border-radius:14px;padding:12px}
.grid a b{display:block}.grid a span{font-size:13px;color:#7a706c}.grid a em{font-style:normal;color:#9e1b32;font-weight:800;display:block;margin-top:4px}
footer{background:#16110f;color:#cfc8c4;padding:24px max(5vw,16px);font-size:13px}footer a{color:#fff;margin-right:14px}"""
FONTS = '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@800&family=Inter+Tight:wght@400;600;700&display=swap" rel="stylesheet">'


def brand_slug(b):
    return re.sub(r"[^a-z0-9]+", "-", N.norm_text(b or "")).strip("-") or "zimols"


def page_shell(title, desc, canon, body, ld=None, img=""):
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f"""<!DOCTYPE html><html lang="lv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{escape(img or SITE + '/og.png')}">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">{FONTS}{lds}<style>{PAGE_CSS}</style></head>
<body><header><a href="../" aria-label="kaapa sākums"><img src="../logo-white.svg" alt="kaapa" width="111" height="28"></a><nav><a href="../#browse">Visas preces</a><a href="../k/index.html">Kategorijas</a></nav></header>
<main>{body}</main><footer><a href="../">kaapa.lv</a><a href="../about.html">Par kaapa</a><a href="../privacy.html">Privātums</a><a href="https://www.instagram.com/kaapa_latvia/">Instagram</a>
<p>Cenas un preču sasaiste tiek veikta automātiski, tāpēc iespējamas neatbilstības. Noteicošā ir cena veikalā norēķinu brīdī. Par pirkumiem caur saitēm kaapa var saņemt komisiju; tā neietekmē secību.</p>
<p>© 2027 kaapa. Visas tiesības aizsargātas. Zīmolu nosaukumi un preču foto pieder to īpašniekiem.</p></footer></body></html>"""


def write_pages(live, updated):
    """One page per product (Google sees shops, prices and other colours) and one page per brand."""
    live = [p for p in live if any(o.get("price") for o in p.get("offers") or [])]  # products whose offers were all removed get no page
    fams, by_brand = {}, {}
    for p in live:
        fams.setdefault((p["fam"], p["cat"]), []).append(p)
        by_brand.setdefault(p["brand"], []).append(p)
    os.makedirs(os.path.join(ROOT, "b"), exist_ok=True)
    def lowest(p):
        return min((o["price"] for o in p["offers"] if o.get("price")), default=0)
    def shops_of(p):
        return len({o["shop"] for o in p["offers"]})
    def lvd(d):
        return ".".join(reversed(str(d or updated).split("-"))) + "."
    def nshops_lv(n):
        return f'{n} {"veikalā" if n % 10 == 1 and n % 100 != 11 else "veikalos"}'
    rel_cache = {}
    for p in live:
        best = {}
        for o in p["offers"]:
            if o["shop"] not in best or o["price"] < best[o["shop"]]["price"]:
                best[o["shop"]] = o
        offs = sorted(best.values(), key=lambda o: o["price"])
        lo, hi = offs[0]["price"], offs[-1]["price"]
        img = p.get("image") or next((o.get("image") for o in offs if o.get("image")), "")
        cl = colour_lv(p["color"])
        full = f'{p["brand"]} {p["name"]}'
        ns = nshops_lv(len(offs))
        title = f'{full} ({cl}) cena: no {eur(lo)}, {ns} | kaapa'
        desc = f'{full}, krāsa {cl}: salīdzini cenas {ns} Latvijā, lētākā {eur(lo)}. Cenas pārbaudītas {updated}.'
        canon = f'{SITE}/p/{p["id"]}.html'
        ld = {"@context": "https://schema.org", "@type": "Product", "name": full, "brand": {"@type": "Brand", "name": p["brand"]}, "color": cl,
              "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": f"{lo:.2f}", "highPrice": f"{hi:.2f}", "offerCount": len(offs),
                         "offers": [{"@type": "Offer", "price": f'{o["price"]:.2f}', "priceCurrency": "EUR", "url": o["url"], "availability": "https://schema.org/InStock",
                                     "seller": {"@type": "Organization", "name": SHOPNAMES.get(o["shop"], o["shop"])}} for o in offs]}}
        if p.get("code"):
            ld["mpn"] = p["code"]
        if img:
            ld["image"] = img
        if p.get("eans"):
            ld["gtin13"] = p["eans"][0]
        crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "kaapa", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": p["brand"], "item": f'{SITE}/b/{brand_slug(p["brand"])}.html'},
            {"@type": "ListItem", "position": 3, "name": full, "item": canon}]}
        rows = "".join(f'<div class="off{" win" if i == 0 else ""}"><div><span class="s">{escape(SHOPNAMES.get(o["shop"], o["shop"]))}</span>'
                       f'<small>{"veikalā ir izpārdošana, cena var būt jau cita" if o.get("sale") else "pārbaudīts " + lvd(o.get("checked"))}</small></div><b>{eur(o["price"])}</b>'
                       f'<a href="{escape(o["url"])}" rel="nofollow sponsored noopener" target="_blank">Uz veikalu</a></div>' for i, o in enumerate(offs))
        save = f'<span class="save">Starpība starp veikaliem: {eur(hi - lo)}</span>' if len(offs) > 1 and hi - lo >= 1 else ""
        others = [x for x in fams.get((p["fam"], p["cat"]), []) if x["id"] != p["id"]]
        cols = "".join(f'<a href="{x["id"]}.html">{escape(colour_lv(x["color"]))}, no {eur(lowest(x))}</a>' for x in others[:12])
        key = (p["brand"], p["cat"])
        if key not in rel_cache:  # sorted once per brand and category (was once per product: hours for ONLY's 10,000 items)
            ranked, seen_f = [], set()
            for x in sorted((x for x in by_brand.get(p["brand"], []) if x["cat"] == p["cat"]), key=lambda x: (-shops_of(x), lowest(x))):
                if x["fam"] not in seen_f:
                    seen_f.add(x["fam"]); ranked.append(x)
                if len(ranked) >= 10:
                    break
            rel_cache[key] = ranked
        rel = [x for x in rel_cache[key] if x["fam"] != p["fam"]][:8]
        rels = "".join(f'<a href="{x["id"]}.html">{escape(x["name"])} <b>{eur(lowest(x))}</b></a>' for x in rel)
        body = f"""<div class="crumb"><a href="../">kaapa</a> / <a href="../b/{brand_slug(p["brand"])}.html">{escape(p["brand"])}</a> / {escape(CAT_LV.get(p["cat"], p["cat"]))}</div>
<div class="top"><div class="fig">{f'<img src="{escape(img)}" alt="{escape(full)}, {escape(cl)}" referrerpolicy="no-referrer">' if img else ''}</div><div>
<h1>{escape(full)}</h1><div class="crumb">Krāsa: <b>{escape(cl)}</b>{f", artikula nr. <b>{escape(p['code'])}</b>" if p.get("code") else ""}</div>
<div class="price"><b>{eur(lo)}</b><span>lētākā cena, {ns} Latvijā</span></div>{save}
<div class="offs">{rows}</div>
<a class="cta" href="../#p-{p['id']}">Salīdzināt ar piegādi un atlaižu kodiem</a></div></div>
{f'<h2>Citas krāsas</h2><div class="cols">{cols}</div>' if cols else ''}{f'<h2>Vēl {escape(p["brand"])} {escape(CAT_LV.get(p["cat"], "").lower())}</h2><div class="rel">{rels}</div>' if rels else ''}
<p class="note">Cenas un preču sasaisti kaapa veic automātiski, tāpēc retos gadījumos iespējamas neatbilstības. Pirms pirkuma pārbaudi preci veikala lapā. Cenas pārbaudītas {lvd(updated)}</p>"""
        with open(os.path.join(ROOT, "p", f'{p["id"]}.html'), "w", encoding="utf-8") as f:
            f.write(page_shell(title, desc, canon, body, [ld, crumbs], img))
    for f in os.listdir(os.path.join(ROOT, "b")):
        if f.endswith(".html"):
            os.remove(os.path.join(ROOT, "b", f))
    for b, items in by_brand.items():
        items = sorted(items, key=lambda x: (-shops_of(x), lowest(x)))
        multi = sum(1 for x in items if shops_of(x) > 1)
        title = f'{b} cenas Latvijā: {len(items)} preces | kaapa'
        desc = f'Salīdzini {b} apavu un apģērbu cenas Latvijas interneta veikalos: {len(items)} preces{f", {multi} pieejamas vairākos veikalos" if multi else ""}. Cenas atjauno katru dienu.'
        cards = "".join(f'<a href="../p/{x["id"]}.html"><b>{escape(x["name"])}</b><span>{escape(colour_lv(x["color"]))}, {nshops_lv(shops_of(x))}</span><em>no {eur(lowest(x))}</em></a>' for x in items[:400])
        body = f"""<div class="crumb"><a href="../">kaapa</a> / {escape(b)}</div><h1>{escape(b)} cenas Latvijā</h1>
<p>{len(items)} {escape(b)} preces{f", {multi} no tām salīdzināmas vairākos veikalos" if multi else ""}. Cenas pārbaudītas {lvd(updated)}</p><div class="grid">{cards}</div>
<p class="note">Cenas un preču sasaisti kaapa veic automātiski, tāpēc retos gadījumos iespējamas neatbilstības.</p>"""
        with open(os.path.join(ROOT, "b", f"{brand_slug(b)}.html"), "w", encoding="utf-8") as f:
            f.write(page_shell(title, desc, f"{SITE}/b/{brand_slug(b)}.html", body))


GENDER_LV = {"women": "Sieviešu", "men": "Vīriešu", "kids": "Bērnu"}


def write_categories(live, updated):
    """k/<gender>-<type>.html: items of one kind sold by 2+ independent companies, biggest price gap first (what a shopper searches:
    "sieviešu kleitas", "vīriešu džinsi"), plus k/index.html. Only kinds with at least 5 compared items get a page."""
    import quality as Qy
    from ptypes import TYPE_LABEL
    kdir = os.path.join(ROOT, "k")
    os.makedirs(kdir, exist_ok=True)
    def offs(p):
        best = {}
        for o in p["offers"]:
            if o.get("price") and (o["shop"] not in best or o["price"] < best[o["shop"]]["price"]):
                best[o["shop"]] = o
        return sorted(best.values(), key=lambda o: o["price"])
    def lvd(d):
        return ".".join(reversed(str(d or updated)[:10].split("-"))) + "."
    groups = {}
    for p in live:
        g, t = p.get("gender"), p.get("sub")
        if g not in GENDER_LV or not t or t == "citi":
            continue
        if len(Qy.owners_of(p)) < 2:
            continue
        groups.setdefault((g, t), []).append(p)
    pages, keep = [], set()
    for (g, t), items in groups.items():
        if len(items) < 5:
            continue
        rows = []
        for p in items:
            o = offs(p)
            if len(o) < 2:
                continue
            rows.append((o[-1]["price"] - o[0]["price"], p, o))
        rows.sort(key=lambda r: (-r[0], r[1]["id"]))
        label = TYPE_LABEL.get(t, t)
        name = f'{GENDER_LV[g]} {label[0].lower() + label[1:]}'
        slug = f"{g}-{t}"
        big = sum(1 for r in rows if r[0] >= 5)
        title = f'{name}: {len(rows)} salīdzinātas cenas Latvijas veikalos | kaapa'
        desc = (f'{name}, ko pārdod vairāki Latvijas interneta veikali: {len(rows)} tieši tās pašas preces ar cenām katrā veikalā'
                f'{f", {big} ar starpību virs 5 €" if big else ""}. Cenas pārbaudītas {lvd(updated)}')
        cards = "".join(
            f'<a href="../p/{escape(p["id"])}.html">{f"""<img src="{escape(p["image"])}" alt="" loading="lazy" referrerpolicy="no-referrer">""" if p.get("image") else ""}'
            f'<b>{escape(p["name"] if p["name"].lower().startswith(p["brand"].lower()) else p["brand"] + " " + p["name"])}</b><span>{escape(colour_lv(p["color"]))}, {len(o)} veikalos</span>'
            f'<em>no {eur(o[0]["price"])}{f" <s>{eur(o[-1]["price"])}</s>" if gap >= 1 else ""}</em></a>'
            for gap, p, o in rows[:300])
        body = f"""<div class="crumb"><a href="../">kaapa</a> / <a href="index.html">Kategorijas</a> / {escape(name)}</div>
<h1>{escape(name)}: tās pašas preces, dažādas cenas</h1>
<p>{len(rows)} {escape(label.lower())}, ko pārdod vismaz divi neatkarīgi Latvijas interneta veikali. Katra ir tieši tā pati prece: kaapa to sasaista pēc svītrkoda vai ražotāja artikula numura, ne pēc līdzīga nosaukuma. Augšā tās, kur starpība starp veikaliem ir lielākā. Cenas pārbaudītas {lvd(updated)}</p>
<p><a class="cta" href="../#browse">Meklēt un filtrēt pēc izmēra, krāsas un zīmola</a></p>
<div class="grid kg">{cards}</div>
<p class="note">Cenas un preču sasaisti kaapa veic automātiski, tāpēc retos gadījumos iespējamas neatbilstības. Noteicošā ir cena veikalā norēķinu brīdī.</p>"""
        html = page_shell(title, desc, f"{SITE}/k/{slug}.html", body.replace('<div class="grid kg">', '<style>.kg{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}.kg a img{width:100%;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:10px;margin-bottom:8px}.kg em s{color:#7a706c;font-weight:400;margin-left:6px}</style><div class="grid kg">'))
        with open(os.path.join(kdir, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(html)
        keep.add(f"{slug}.html")
        pages.append((g, t, name, len(rows), slug))
    order = {"women": 0, "men": 1, "kids": 2}
    pages.sort(key=lambda x: (order[x[0]], -x[3]))
    hub = "".join(f'<h2>{GENDER_LV[g]}</h2><div class="grid">' + "".join(
        f'<a href="{slug}.html"><b>{escape(name)}</b><em>{n} salīdzinātas</em></a>' for gg, t, name, n, slug in pages if gg == g) + "</div>"
        for g in ("women", "men", "kids") if any(x[0] == g for x in pages))
    with open(os.path.join(kdir, "index.html"), "w", encoding="utf-8") as f:
        f.write(page_shell("Kategorijas: salīdzinātās apģērbu un apavu cenas | kaapa",
                           f"Visas kaapa kategorijas: {sum(x[3] for x in pages)} preces, ko pārdod vairāki Latvijas interneta veikali, ar cenām katrā.",
                           f"{SITE}/k/index.html",
                           f'<div class="crumb"><a href="../">kaapa</a> / Kategorijas</div><h1>Kategorijas</h1><p>Tikai preces, ko pārdod vismaz divi neatkarīgi veikali. Cenas pārbaudītas {lvd(updated)}</p>{hub}'))
    keep.add("index.html")
    for fn in os.listdir(kdir):
        if fn.endswith(".html") and fn not in keep:
            os.remove(os.path.join(kdir, fn))
    return [f"{SITE}/k/{x[4]}.html" for x in pages] + [f"{SITE}/k/index.html"]


BUILT = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(timespec="seconds")  # one stamp per run: open pages reload when it changes


SHARDS = 64
SLIM_OFFER = ("shop", "price", "ref", "refType", "sizes", "inStock")
SLIM_PRODUCT = ("id", "fam", "brand", "name", "cat", "sub", "style", "gender", "color", "hex", "code", "image")


def shard_of(pid):
    return sum(ord(c) for c in pid) % SHARDS  # the browser computes the same number


def write_lists(live, updated):
    """What the browser downloads.
    data/list.json   (packed, see listpack.py) cards, filters and search only (no shop links, dates or match notes), each product with "v",
                     the run in which it last changed
    data/d/NN.json   full products in 64 parts: opening a product loads only its own part
    data/delta.json  products changed or removed in the last 3 days, so a browser that kept the list only downloads these"""
    def toks(t):
        t = "".join(c for c in __import__("unicodedata").normalize("NFKD", (t or "").lower()) if not __import__("unicodedata").combining(c))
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
    lp = os.path.join(DATA, "list.json")
    old = {}
    try:
        old = {p["id"]: p for p in listpack.unpack(json.load(open(lp, encoding="utf-8")))}
    except Exception:
        pass
    prods = []
    for p in live:
        q = slim(p)
        o = old.get(p["id"])
        same = o is not None and json.dumps({k: v for k, v in o.items() if k != "v"}, sort_keys=True, ensure_ascii=False) == json.dumps(q, sort_keys=True, ensure_ascii=False)
        q["v"] = o["v"] if same and o.get("v") else BUILT
        prods.append(q)
    with open(lp, "w", encoding="utf-8") as f:
        json.dump(listpack.pack(prods, updated=updated, built=BUILT), f, ensure_ascii=False, separators=(",", ":"))
    # first screen for first-time visitors: the most compared products, small enough to arrive in a second (data/first.json)
    first = first_screen(prods)
    with open(os.path.join(DATA, "first.json"), "w", encoding="utf-8") as f:
        json.dump(listpack.pack(first, updated=updated, built=BUILT, first=True), f, ensure_ascii=False, separators=(",", ":"))
    # changes of the last 3 days
    since = (__import__("datetime").datetime.fromisoformat(BUILT) - timedelta(days=3)).isoformat(timespec="seconds")
    dp = os.path.join(DATA, "delta.json")
    removed = {}
    try:
        removed = {i: w for i, w in json.load(open(dp, encoding="utf-8")).get("removed", {}).items() if w >= since}
    except Exception:
        pass
    ids = {q["id"] for q in prods}
    for i in old:
        if i not in ids:
            removed[i] = BUILT
    for i in ids:
        removed.pop(i, None)
    with open(dp, "w", encoding="utf-8") as f:
        json.dump(listpack.pack([q for q in prods if q["v"] >= since], since=since, built=BUILT, updated=updated, removed=removed),
                  f, ensure_ascii=False, separators=(",", ":"))
    parts = [{} for _ in range(SHARDS)]
    for p in live:
        parts[shard_of(p["id"])][p["id"]] = p
    os.makedirs(os.path.join(DATA, "d"), exist_ok=True)
    for i, part in enumerate(parts):
        with open(os.path.join(DATA, "d", f"{i:02d}.json"), "w", encoding="utf-8") as f:
            json.dump(part, f, ensure_ascii=False, separators=(",", ":"))


ACTIONS = {}


def write_stats(live, updated):
    """Small numbers file for the About and price-reader pages (they must not download every product)."""
    shops_of = lambda p: {o["shop"] for o in p["offers"]}
    per_shop = {}
    for p in live:
        for sh in shops_of(p):
            per_shop[sh] = per_shop.get(sh, 0) + 1
    multi = [p for p in live if len(shops_of(p)) > 1]
    def spread(p):
        pr = [o["price"] for o in p["offers"]]
        return max(pr) - min(pr)
    ex = sorted((p for p in multi if p.get("image") and spread(p) < 0.6 * min(o["price"] for o in p["offers"])), key=lambda p: (-len(shops_of(p)), -spread(p)))[:6]
    pics = [{"img": p["image"], "name": f'{p["brand"]} {p["name"]}', "id": p["id"]} for p in sorted((p for p in live if p.get("image")), key=lambda p: (-len(shops_of(p)), p["id"]))[:40]]
    out = {"updated": updated, "built": BUILT, "products": len(live), "offers": sum(len(p["offers"]) for p in live), "shops": len(per_shop), "comparable": sum(1 for p in multi if len(__import__("quality").owners_of(p)) > 1), "comparableStorefronts": len(multi),
           "perShop": sorted(([SHOPNAMES.get(k, k), v] for k, v in per_shop.items()), key=lambda x: -x[1]),
           "examples": [{"id": p["id"], "name": f'{p["brand"]} {p["name"]}', "color": colour_lv(p["color"]), "img": p.get("image", ""),
                         "offers": sorted(({"shop": SHOPNAMES.get(sh, sh), "price": min(o["price"] for o in p["offers"] if o["shop"] == sh)} for sh in shops_of(p)), key=lambda x: x["price"])} for p in ex],
           "photos": pics}
    with open(os.path.join(ROOT, "data", "stats.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))


def write_checks(live, updated):
    """Daily list of matches that look wrong, so they can be fixed before visitors notice (data/checks.json)."""
    out = []
    for p in live:
        pr = sorted(o["price"] for o in p["offers"])
        shops = {o["shop"] for o in p["offers"]}
        if len(shops) > 1 and pr[-1] > pr[0] * 1.8:
            out.append({"id": p["id"], "why": f"price gap {pr[0]:.2f} to {pr[-1]:.2f}", "name": f'{p["brand"]} {p["name"]}'})
        if len(p["name"]) < 3 or re.search(r"[()]", p["name"]):
            out.append({"id": p["id"], "why": "odd model name", "name": f'{p["brand"]} {p["name"]}'})
    with open(os.path.join(ROOT, "data", "checks.json"), "w", encoding="utf-8") as f:
        json.dump({"updated": updated, "count": len(out), "items": out[:500]}, f, ensure_ascii=False, indent=0)
    print(f"checks: {len(out)} matches to look at (data/checks.json)")


def write_drops_page(deals, updated):
    """cenu-kritumi.html: the RSS feed's content as a real page (browsers no longer style RSS files)."""
    hwm = ""
    try:
        with open(os.path.join(ROOT, "pages-hero-mark.svg"), encoding="utf-8") as f:
            hwm = f.read()
    except OSError:
        pass
    lvd = ".".join(reversed(updated.split("-"))) + "."
    cards = "".join(f'''<a class="it" href="p/{escape(p["id"])}.html">{f'<img src="{escape(p["image"])}" alt="" loading="lazy" referrerpolicy="no-referrer">' if p.get("image") else '<img src="favicon.svg" alt="">'}
<div><b>{escape(p["brand"] + " " + p["name"])}</b><small>{escape(colour_lv(p["color"]))}, {escape(SHOPNAMES.get(o["shop"], o["shop"]))}: {eur(o["price"])}, iepriekš {eur(o["ref"])}</small></div><span class="p">−{round(d * 100)}%</span></a>''' for d, p, o in deals)
    html = f'''<!DOCTYPE html><html lang="lv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cenu kritumi šodien: īstas atlaides | kaapa</title><meta name="description" content="Apģērbu un apavu īstas atlaides Latvijas veikalos: cenas zem veikala paša 30 dienu vidējās cenas. Atjaunots {lvd}">
<link rel="canonical" href="{SITE}/cenu-kritumi.html"><link rel="alternate" type="application/rss+xml" title="kaapa.lv cenu kritumi" href="{SITE}/feed.xml"><meta property="og:image" content="{SITE}/og.png">
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@800&family=Inter+Tight:wght@400;600;700&display=swap" rel="stylesheet"><link rel="stylesheet" href="pages.css?v=8">
<style>body{{margin:0;font:16px/1.6 "Inter Tight",system-ui,sans-serif}}.how{{background:var(--card);border-radius:22px;padding:22px;margin:0 0 22px}}.how b{{font:800 18px/1.2 Unbounded,sans-serif;display:block;margin-bottom:6px}}
.how .r{{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}}.how code{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:9px 12px;font-size:14px;user-select:all}}.how button{{border:0;background:var(--ink);color:#fff;border-radius:10px;padding:9px 14px;font-weight:700;cursor:pointer}}
.list{{display:grid;gap:10px}}.it{{display:grid;grid-template-columns:72px minmax(0,1fr) auto;gap:14px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:18px;padding:10px 14px;text-decoration:none;color:inherit!important;font-weight:400!important;transition:transform .25s,box-shadow .25s}}
.it:hover{{transform:translateY(-3px);box-shadow:0 12px 30px rgba(0,0,0,.08)}}.it img{{width:72px;height:72px;object-fit:contain;border-radius:12px;background:var(--card);mix-blend-mode:multiply}}
.it b{{display:block;font-weight:700}}.it small{{color:var(--mute)}}.it .p{{font:800 15px/1 Unbounded,sans-serif;color:#fff;background:var(--car);border-radius:999px;padding:8px 12px;white-space:nowrap}}
@media(max-width:560px){{.it{{grid-template-columns:56px minmax(0,1fr) auto}}.it img{{width:56px;height:56px}}}}</style></head>
<body><header class="ph">{hwm}<div class="bar"><a href="./" aria-label="kaapa sākums"><img src="logo-white.svg" alt="kaapa" width="123" height="31"></a><nav><a href="./">Sākums</a><a href="cenu-kritumi.html" aria-current="page">Cenu kritumi</a><a href="about.html">Par kaapa</a></nav></div>
<div class="hd"><div class="kick">Atjaunots {lvd}</div><h1>Cenu kritumi šodien</h1><p class="lede">Tikai īstas atlaides: cena zem veikala paša 30 dienu vidējās vai iepriekšējās cenas.</p></div></header>
<main><div class="how" data-x="none"><b>Seko automātiski</b>Iekopē šo adresi ziņu lasītājā (Feedly, Inoreader vai telefona lietotnē), un jaunie cenu kritumi parādīsies tur paši.<div class="r"><code>{SITE}/feed.xml</code><button type="button" onclick="navigator.clipboard&&navigator.clipboard.writeText('{SITE}/feed.xml').then(()=>this.textContent='Nokopēts')">Kopēt adresi</button></div></div>
<div class="list" data-x="none">{cards or '<p>Šodien īstu atlaižu nav. Paskaties rīt.</p>'}</div></main>
<footer class="pf"><div class="in"><img class="big" src="logo-white.svg" alt="kaapa" width="560" height="142"><div class="links"><a href="./">Sākums</a><a href="about.html">Par kaapa</a><a href="privacy.html">Privātuma politika</a><a href="feed.xml">RSS</a><a href="https://www.instagram.com/kaapa_latvia/">Instagram</a></div>
<small>Cenas un preču sasaiste tiek veikta automātiski, tāpēc iespējamas neatbilstības. Noteicošā ir cena veikalā norēķinu brīdī.</small><small style="display:block;margin-top:10px">© 2027 kaapa. Visas tiesības aizsargātas. Zīmolu nosaukumi un preču foto pieder to īpašniekiem.</small></div></footer><script src="pages.js?v=10" defer></script></body></html>'''
    with open(os.path.join(ROOT, "cenu-kritumi.html"), "w", encoding="utf-8") as f:
        f.write(html)


INDEXNOW_KEY = "70052c3222db2b27d3d232525b830493"  # the same key is published at https://kaapa.lv/70052c3222db2b27d3d232525b830493.txt


def ping_indexnow(urls):
    """Tell Bing, Yandex, Seznam and other IndexNow engines that pages changed. Only from the daily GitHub run."""
    if not os.environ.get("GITHUB_ACTIONS") or not urls:
        return
    body = json.dumps({"host": "kaapa.lv", "key": INDEXNOW_KEY, "keyLocation": f"{SITE}/{INDEXNOW_KEY}.txt",
                       "urlList": list(urls)[:10000]}).encode()
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, method="POST",
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow: {len(urls)} addresses sent, answer {r.status}")
    except Exception as e:  # never fail the run because of a search engine
        print(f"IndexNow: not sent ({e})")


def record_history(products, hist, day):
    """The day's lowest price of every product, among all offers the page shows. Counting only the offers read today
    (as until 30 Dec 2026) made the price jump whenever the cheapest shop's turn to be read was another day."""
    for p in products:
        prices = [o["price"] for o in p["offers"] if o.get("price") and o.get("inStock") is not False] or [o["price"] for o in p["offers"] if o.get("price")]
        if not prices:
            continue
        h = hist.setdefault(p["id"], [])
        if h and h[-1][0] == day:
            h[-1][1] = min(prices)
        else:
            h.append([day, min(prices)])


def clean_history(hist, before="2026-12-31", longest=3):
    """Takes out what the old counting left behind: a rise of at most three points that falls back to exactly the same price."""
    n = 0
    for h in hist.values():
        i = 1
        while i < len(h) - 1:
            base = h[i - 1][1]
            if h[i][1] <= base:
                i += 1
                continue
            j = i
            while j < len(h) and h[j][1] > base:
                j += 1
            if j < len(h) and h[j][1] == base and j - i <= longest and h[j - 1][0] < before:
                for q in range(i, j):
                    h[q][1] = base
                n += 1
            i = j
    return n


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-links", action="store_true")
    ap.add_argument("--feed", action="append", default=[], help="shop=format=url")
    a = ap.parse_args(argv)
    pj = store.load(DATA)
    products = pj["products"]
    hist = json.load(open(os.path.join(DATA, "history.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "history.json")) else {}

    feeds = []
    fj = os.path.join(DATA, "feeds.json")
    if os.path.exists(fj):
        feeds += json.load(open(fj, encoding="utf-8")).get("feeds", [])
    if os.environ.get("FEEDS_JSON"):
        feeds += json.loads(os.environ["FEEDS_JSON"])
    for f in a.feed:
        shop, fmt, url = f.split("=", 2)
        feeds.append(dict(shop=shop, format=fmt, url=url))

    refreshed = set()
    for f in feeds:
        if not f.get("url"):
            continue
        try:
            raw = fetch(f["url"]) if f["url"].startswith("http") else open(f["url"], "rb").read()
            rows = parse(raw, f.get("format", "awin"))
            n, added = apply_feed(products, f["shop"], rows)
            refreshed.add(f["shop"])
            print(f'{f["shop"]}: {len(rows)} rows, {n} offers, {added} new products')
        except Exception as e:  # one broken feed must not stop the others
            print(f'{f["shop"]}: feed failed: {e}', file=sys.stderr)

    if a.check_links:
        print(f"link check: {check_links(products)} offers removed (page gone)")

    if refreshed:
        pj["updated"] = TODAY
        pj["source"] = "feeds"
    read_today = bool(refreshed) or any(o.get("checked") == TODAY for p in products for o in p["offers"])
    dropped = 0
    for p in products:  # every run: a name-only match that the current rules reject leaves the product (another model or generation)
        if len(p["offers"]) < 2:
            continue
        first = p["offers"][0]
        keep = [o for o in p["offers"] if o is first or o.get("match") != "N" or not (
            family_only(p["name"], p.get("brand", "")) or variant_conflict(p["name"], o.get("title", ""), o.get("url", ""))
            or line_conflict(p, o.get("title", ""), o.get("url", "")))]
        dropped += len(p["offers"]) - len(keep)
        p["offers"] = keep
    if dropped:
        print(f"removed {dropped} shop listings that are another model or generation")
    import quality as Q
    wrong_kind = weak = other_brand = 0
    for p in products:  # every run: a listing of another kind of item (swim shorts on a hoodie, a bag on a hoodie) leaves the product
        if len(p["offers"]) < 2:
            continue
        ak = Q.anchor_kind(p)
        keep = [p["offers"][0]]
        for o in p["offers"][1:]:
            ob = canon_brand("", o.get("title", ""))
            nb, pb = N.norm_brand(ob) if ob else "", N.norm_brand(p.get("brand", ""))
            if o.get("match") != "A" and ob and not (nb.startswith(pb) or pb.startswith(nb)) and \
                    (" " + N.norm_text(p.get("brand", "")) + " ") not in (" " + N.norm_text(o.get("title", "")) + " "):
                other_brand += 1  # "Athlecia sporta jaka Hero" on Jack & Jones "Hero": another brand's item
                continue
            if o.get("match") != "A" and Q.kinds_conflict(ak, Q.offer_kind(o), strong=o.get("match") == "B"):
                wrong_kind += 1
                continue
            if o.get("match") == "N" and Q.weak_name(tokens(p["name"]), p.get("cat", "")) and (ak is None or Q.offer_kind(o) is None):
                weak += 1
                continue
            if o.get("match") == "N" and Q.hood_conflict(p["offers"][0].get("title", ""), o.get("title", "")):
                wrong_kind += 1
                continue
            keep.append(o)
        p["offers"] = keep
    print(f"removed {wrong_kind} shop listings of another kind of item, {weak} matched only on a collection name, {other_brand} of another brand")
    ACTIONS["otherBrand"] = other_brand
    filled = 0
    for p in products:  # products made before a brand's code format was known get their maker's code from trusted listings
        if p["offers"] and not p.get("code"):
            texts = [x for o in p["offers"] if o is p["offers"][0] or o.get("match") in ("A", "B")
                     for x in ("" if Q.owner(o["shop"]) in ("aboutyou", "zalando") else o.get("mpn", ""), o.get("title", ""), o.get("url", ""))]
            c = article_code(N.norm_brand(p.get("brand", "")), *texts)
            if c:
                p["code"] = c
                filled += 1
    print(f"filled in {filled} article numbers")
    bs_rx = re.compile(r"^(ONL|ONS|VM|JJE|JJ|JPST|JOR|JCO|JX|VI|PC|NM|JDY|OBJ|SLF|SLH|YAS|KOG|CAR|ONP|MLL)([A-Z][a-z]{2,}|[A-Z]{3,})\b")
    for p in products:  # "VMLuca", "ONLEmmia" (Bestseller's prefixes, as About You writes them) -> "Luca", "Emmia"
        if p.get("name") and N.norm_brand(p.get("brand", "")) in BS_BRANDS:
            m = bs_rx.match(p["name"])
            if m:
                p["name"] = m.group(2).capitalize() + p["name"][m.end():]
    ACTIONS["codesFilled"] = filled
    other_code = sum(drop_other_codes(p) for p in products)
    for p in products:  # a name match whose own maker's number differs ("Only kleita Nova 15222214" vs "Midi svārki Nova 15222223")
        if len(p["offers"]) < 2 or not p.get("code") or N.norm_brand(p.get("brand", "")) not in N.STYLE_ONLY:
            continue
        keep = [p["offers"][0]]
        for o in p["offers"][1:]:
            oc = article_code(N.norm_brand(p.get("brand", "")), o.get("mpn", ""), o.get("title", ""), o.get("url", "")) if o.get("match") == "N" else ""
            if oc and oc.replace("-", "") != p["code"].replace("-", ""):
                other_code += 1
                continue
            keep.append(o)
        p["offers"] = keep
    print(f"removed {other_code} name matches with a different article number")
    ACTIONS["otherCode"] = other_code
    Q.refresh_eans(products)
    merged_ean = Q.merge_same_ean(products)
    print(f"merged {merged_ean} products that share barcodes")
    n_before = len([p for p in products if p["offers"]])
    products = merge_same_code(products)
    merged_code = n_before - len([p for p in products if p["offers"]])
    from reader import SHOPS as READ
    never = {k: re.compile(v["never"]) for k, v in READ.items() if v.get("never")}   # addresses the shop's robots.txt excludes
    for p in products:
        p["offers"] = [o for o in p["offers"] if not (o["shop"] in never and never[o["shop"]].search(o["url"]))]
    import proof
    products, n_split, n_lost = proof.split_unproven(products)
    print(f"split off {n_split} offers without proof that they are the same item ({n_lost} products are no longer compared)")
    ACTIONS["unproven"] = n_split
    ACTIONS.update(nameRule=dropped, wrongKind=wrong_kind, collectionName=weak, mergedBarcode=merged_ean, mergedArticle=merged_code)
    from ptypes import type_and_style, GROUPS, gender
    shoe_types = set(GROUPS[0][1])
    fix = {"jakas": "jacket", "dzemperi": "hoodie", "dzinsi": "jeans"}
    for p in products:  # practical type (kedas, šorti, ...) and style (sport / casual) for browsing
        if not p["offers"]:
            continue
        texts = [p.get("name", ""), p.get("brand", "")] + [o.get("title", "") for o in p["offers"]] + [o.get("url", "") for o in p["offers"]] + [o.get("crumbs", "") for o in p["offers"]]
        sizes = {k for o in p["offers"] for k in (o.get("sizes") or {})}
        p["sub"], p["style"] = type_and_style(p["cat"], texts, sizes)
        if p["cat"] == "apparel":  # an item the broad sorting left among "other": put it where people look for it
            p["cat"] = "shoes" if p["sub"] in shoe_types else fix.get(p["sub"], "apparel")
        p["gender"] = gender(texts, sizes, p["cat"])
    pj["products"] = products
    pj["built"] = BUILT
    live = {p["id"] for p in products}
    if read_today:  # after all the cleaning above, so that a removed wrong match leaves no price behind
        record_history(products, hist, TODAY)
    print(f"price history: {clean_history(hist)} false one-to-three-day jumps taken out")
    hist = {k: v[-180:] for k, v in hist.items() if k in live}  # half a year per product is enough for "30-day" and trends
    store.save(DATA, pj)
    with open(os.path.join(DATA, "history.json"), "w", encoding="utf-8") as f:
        json.dump(hist, f, ensure_ascii=False, separators=(",", ":"))
    write_site(products, pj["updated"])
    live = [p for p in products if p["offers"]]
    snap = Q.snapshot(live, pj.get("reader"), ACTIONS, BUILT)
    Q.print_report(snap, Q.append_run(snap))
    print(f'{len(live)} products live, feeds refreshed: {sorted(refreshed) or "none"}')


if __name__ == "__main__":
    main()
