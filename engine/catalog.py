"""
Automatic catalogue: turns a product page that no kaapa product matches yet into a new kaapa product.

A page becomes a product only when kaapa can describe it exactly:
  * a known brand (see BRANDS), a supported category (sneakers, jeans, jackets, hoodies),
  * a clear colour, a price in euro and a product photo.
The model name is cleaned of shop wording ("brīvā laika apavi", "UNISEX - Sporta apavi - black") so the
same model from another shop matches it later by article number, barcode or name + colour.
"""
from __future__ import annotations

import functools
import re

from matcher import normalize as N

# canonical brand -> how kaapa shows it. Words as they appear in shop page addresses are derived from these.
BRANDS = {
    "nike": "Nike", "adidas": "adidas", "new balance": "New Balance", "converse": "Converse", "vans": "Vans",
    "asics": "ASICS", "puma": "PUMA", "reebok": "Reebok", "jordan": "Jordan", "salomon": "Salomon", "hoka": "HOKA",
    "saucony": "Saucony", "on running": "On", "timberland": "Timberland", "dr. martens": "Dr. Martens", "dr martens": "Dr. Martens",
    "ugg": "UGG", "birkenstock": "Birkenstock", "crocs": "Crocs", "veja": "Veja", "karhu": "Karhu", "mizuno": "Mizuno",
    "the north face": "The North Face", "columbia": "Columbia", "helly hansen": "Helly Hansen", "napapijri": "Napapijri",
    "fjallraven": "Fjällräven", "patagonia": "Patagonia", "carhartt wip": "Carhartt WIP", "carhartt": "Carhartt WIP",
    "levis": "Levi's", "levi's": "Levi's", "calvin klein": "Calvin Klein", "tommy hilfiger": "Tommy Hilfiger",
    "ralph lauren": "Ralph Lauren", "lacoste": "Lacoste", "hugo boss": "BOSS", "boss": "BOSS", "champion": "Champion",
    "fila": "FILA", "kappa": "Kappa", "ellesse": "Ellesse", "stone island": "Stone Island", "stussy": "Stüssy",
    "dickies": "Dickies", "wrangler": "Wrangler", "lee": "Lee", "g-star": "G-Star RAW", "diesel": "Diesel",
    "jack & jones": "Jack & Jones", "jack jones": "Jack & Jones", "under armour": "Under Armour", "guess": "GUESS",
    # sold by several Latvian shops at once (Eapavi, Modivo, Weekend, Sportland, MySport, About You), so they add comparisons
    "skechers": "Skechers", "ecco": "ECCO", "merrell": "Merrell", "brooks": "Brooks", "geox": "Geox", "tamaris": "Tamaris",
    "rieker": "Rieker", "viking": "Viking", "reima": "Reima", "icepeak": "Icepeak", "4f": "4F", "hummel": "Hummel",
    "diadora": "Diadora", "superdry": "Superdry", "pepe jeans": "Pepe Jeans", "tommy jeans": "Tommy Jeans", "lyle & scott": "Lyle & Scott",
    "fred perry": "Fred Perry", "peak performance": "Peak Performance", "keen": "KEEN", "salewa": "Salewa", "craft": "Craft",
    "clarks": "Clarks", "onitsuka tiger": "Onitsuka Tiger", "joma": "Joma", "umbro": "Umbro", "le coq sportif": "Le Coq Sportif",
    "jack wolfskin": "Jack Wolfskin", "gant": "GANT", "kangol": "Kangol", "mammut": "Mammut", "arc'teryx": "Arc'teryx",
    "arcteryx": "Arc'teryx", "rossignol": "Rossignol", "didriksons": "Didriksons", "luhta": "Luhta", "rukka": "Rukka",
    "lenne": "Lenne", "kuoma": "Kuoma",
    # everyday fashion sold by several of the same shops (Weekend, Modivo, About You, Zalando)
    "only": "ONLY", "only & sons": "Only & Sons", "vero moda": "VERO MODA", "selected homme": "SELECTED", "selected femme": "SELECTED",
    "vila": "VILA", "pieces": "Pieces", "noisy may": "Noisy May", "name it": "name it", "jjxx": "JJXX", "mango": "MANGO",
    "hugo": "HUGO", "michael kors": "Michael Kors", "armani exchange": "Armani Exchange", "emporio armani": "Emporio Armani",
    "ea7": "EA7 Emporio Armani", "liu jo": "Liu Jo", "desigual": "Desigual", "marc o'polo": "Marc O'Polo", "marc opolo": "Marc O'Polo",
    "s.oliver": "s.Oliver", "comma": "comma", "qs": "QS", "liebeskind": "Liebeskind Berlin", "esprit": "Esprit", "mavi": "Mavi", "replay": "Replay", "scotch & soda": "Scotch & Soda",
    "barbour": "Barbour", "woolrich": "Woolrich", "karl lagerfeld": "Karl Lagerfeld", "dkny": "DKNY", "tom tailor": "Tom Tailor",
    "jack wills": "Jack Wills", "new era": "New Era", "von dutch": "Von Dutch", "converse x": "Converse", "lindex": "Lindex",
    "trussardi": "Trussardi", "versace jeans couture": "Versace Jeans Couture", "moschino": "Moschino", "love moschino": "Love Moschino",
    "billabong": "Billabong", "quiksilver": "Quiksilver", "roxy": "Roxy", "o'neill": "O'Neill", "oneill": "O'Neill", "protest": "Protest",
    "rip curl": "Rip Curl", "volcom": "Volcom", "hunter": "Hunter", "timberland pro": "Timberland", "aigle": "Aigle", "sorel": "Sorel",
    "y.a.s": "Y.A.S", "yas": "Y.A.S", "jdy": "JDY", "object": "OBJECT", "only play": "ONLY PLAY", "mamalicious": "Mamalicious",
    "kaffe": "Kaffe", "culture": "Culture", "soaked in luxury": "Soaked in Luxury", "part two": "Part Two", "inwear": "InWear", "b.young": "b.young",
    "ichi": "ICHI", "saint tropez": "Saint Tropez", "fransa": "Fransa", "minus": "Minus", "co'couture": "Co'Couture", "neo noir": "Neo Noir",
    "gestuz": "Gestuz", "samsoe samsoe": "Samsøe Samsøe", "ganni": "GANNI", "envii": "Envii", "msch copenhagen": "MSCH Copenhagen",
    "pinko": "Pinko", "twinset": "Twinset", "max mara": "Max Mara", "weekend max mara": "Max Mara", "morgan": "Morgan", "calvin klein jeans": "Calvin Klein", "polo ralph lauren": "Ralph Lauren", "ellesse ": "Ellesse",
}
CANON = {"arcteryx": "arc'teryx", "calvin klein jeans": "calvin klein", "polo ralph lauren": "ralph lauren", "marc opolo": "marc o'polo", "selected femme": "selected homme", "weekend max mara": "max mara", "converse x": "converse", "yas": "y.a.s", "oneill": "o'neill", "timberland pro": "timberland", "ellesse ": "ellesse", "carhartt": "carhartt wip", "levi's": "levis", "dr martens": "dr. martens", "jack jones": "jack & jones", "boss": "hugo boss"}
SUPPORTED = ("shoes", "jeans", "jacket", "hoodie", "apparel")


@functools.lru_cache(maxsize=200000)
def canon_brand(raw: str, name: str = "") -> str | None:
    """'ADIDAS ORIGINALS' -> 'adidas'; brand from the name when the shop gives none. None if not a kaapa brand."""
    for text in (raw, name):
        b = N.norm_brand(text)
        if not b:
            continue
        for k in sorted(BRANDS, key=len, reverse=True):
            nk = N.norm_text(k)
            if b == nk or b.startswith(nk + " "):
                return CANON.get(k, k)
        if text is name:  # brand somewhere in the name: the one named first wins ("3 pieces socks Nike" is Nike)
            t = " " + N.norm_text(name) + " "
            hits = []
            for k in BRANDS:
                nk = N.norm_text(k)
                i = t.find(" " + nk + " ")
                if i >= 0 and (i == 0 or nk not in WORD_BRANDS):  # brands that are also everyday words only count first
                    hits.append((i, -len(nk), k))
            if hits:
                return CANON.get(min(hits)[2], min(hits)[2])
    return None


# Brand names that are also ordinary words in shop titles ("only", "pieces", "mango"): they count only at the start of a title.
WORD_BRANDS = {"only", "pieces", "vila", "mango", "morgan", "name it", "hugo", "lee", "craft", "keen", "viking", "on running",
               "champion", "replay", "boss", "esprit", "kappa", "umbro"}


_BRAND_URL_RX = re.compile(r"(?:^|[/_-])(?:" + "|".join(sorted({re.escape(re.sub(r"[^a-z0-9]+", "-", N.norm_text(k)).strip("-"))
                                                           for k in BRANDS if len(re.sub(r"[^a-z0-9]+", "-", N.norm_text(k)).strip("-")) >= 3}, key=len, reverse=True)) + r")(?:$|[/_-])")


def url_has_brand(url: str) -> bool:
    """One precompiled pattern for all brands: sitemaps have hundreds of thousands of addresses."""
    return bool(_BRAND_URL_RX.search(url.lower()))


SHOP_WORDS = [
    # Latvian shop wording
    "brīvā laika apavi", "sporta apavi", "skriešanas apavi", "augstie sporta apavi", "zemie sporta apavi", "zemie brīvā laika apavi",
    "augstie brīvā laika apavi", "zāles apavi", "pārgājienu apavi", "futbola apavi", "basketbola apavi", "treniņa apavi", "apavi", "kedas",
    "džinsi", "džemperis ar kapuci", "sporta džemperis", "džemperis", "jaka ar kapuci", "ziemas jaka", "starpsezonu jaka", "āra jaka",
    "virsjaka", "jaka", "parka", "mētelis", "zemie", "augstie", "vīriešu", "sieviešu", "bērnu", "unisex", "zāles", "treniņa", "futbola",
    "skriešanas", "pārgājienu", "basketbola", "piegulošs", "pakapēniski sašaurināts piegriezums", "taisns piegriezums", "brīvs piegriezums",
    "big & tall", "sportland", "bikses", "cimdi", "sandales", "džemperi", "jakas", "zābaki", "treniņtērpi", "treniņtērps", "šorti",
    "zeķes", "cepure", "soma", "mugursoma", "krekls", "t-krekls", "veste", "legingi", "sportisks", "sportiska", "sportiski", "sportiskas", "zemie sporta", "laika",
    "ādas kedas", "ādas", "zamšādas", "iešļūcenes", "čības", "kapučjaka", "treniņbikses", "treniņjaka", "ziemas zābaki", "tipa", "platas staras", "standarta", "vaļīgs piegriezums", "brīvā laika", "taisns",
    # English shop wording
    "men's", "women's", "kid's", "kids'", "mens", "womens", "kids", "men", "women", "boys", "girls", "junior",
    "trail running", "running", "hiking", "training", "walking", "football", "low-top", "high-top", "lace up",
    "sneakers", "sneaker", "trainers", "shoes", "shoe", "hoodie", "hooded sweatshirt", "sweatshirt", "jacket", "jeans",
    "originals", "sportswear", "performance", "lifestyle",
]
KEEP_UPPER = {"2e", "4e", "2a", "psv", "tdv", "og", "gtx", "lx", "se", "sp", "nn", "xt", "wip", "ii", "iii", "iv", "gs", "ps", "td", "lv8", "prm", "x", "cs", "tr", "gt", "ess", "rs", "xc", "sg", "fg", "ag", "tf", "ic"}
NOT_CLOTHES = re.compile(r"\b(socks?|sox|zeķ\w*|zek\w*|tracksuit|treniņtērp\w*|trenintērp\w*|set|pants?|bikses|shorts?|šort\w*|sort\w*|leggings?|tights|cap|cepure|beanie|bag|soma|backpack|mugursoma|gloves?|cimdi\w*|ball|bumba|insoles?|zolīt\w*|laces|šņores|sandal\w*|slides?|čības|flip.?flops?|t-shirt|tee|krekls|top|bra|krūšturis|swim\w*|peld\w*)\b", re.I)
WINTER = re.compile(r"\b(sniega|ziemas)\b", re.I)


def _strip_words(s: str, words) -> str:
    for w in sorted(set(words), key=len, reverse=True):
        rx = re.compile(rf"(?<![\w']){re.escape(w)}(?![\w])", re.I)
        while True:  # match without accents, cut in the original (same length for Latvian letters)
            plain = N.strip_accents(s)
            mm = rx.search(plain) if len(plain) == len(s) else rx.search(s)
            if not mm:
                break
            s = s[:mm.start()] + " " + s[mm.end():]
    return s


@functools.lru_cache(maxsize=200000)
def model_name(name: str, brand: str) -> str:
    """Shop title -> clean model name. "ADIDAS ORIGINALS Brīvā laika apavi 'SAMBA OG'" -> "Samba OG"."""
    s = re.sub(r"[´’`‘]", "'", name or "")
    s = re.sub(r"\s+", " ", re.sub(r"[®™©]", "", s)).strip()
    outside = s
    whole = re.search(r"(?:^|\s)['\"“](.{2,60}?)['\"”]\s*$", s)  # 'AIR FORCE 1 '07' keeps its inner apostrophe
    quoted = [whole.group(1)] if whole else re.findall(r"(?:^|\s)['\"“]([^'\"”]{2,60})['\"”](?=\s|$|\))", s)
    if quoted:  # About You puts the model in quotes: take the last quoted part
        s = quoted[-1]
        if WINTER.search(outside) and "winter" not in s.lower():
            s += " Winter"
    s = re.split(r"\s+[-–|]\s+|,\s", s)[0]  # Zalando "MODEL - Sporta apavi - black", MySport "Model Men's Shoes, black"
    s = re.sub(r"\((big & tall|kids?)\)", " ", s, flags=re.I)
    words_out = [N.norm_text(w) for w in SHOP_WORDS] + [w.lower() for w in SHOP_WORDS]
    aliases = [N.norm_text(a) for a, c in N.BRAND_ALIASES.items() if c == brand] + [N.norm_text(k) for k, c in BRANDS.items() if CANON.get(k, k) == brand]
    aliases += [a.replace("'", "") for a in aliases if "'" in a]
    s = _strip_words(s, aliases)
    s = re.sub(r"^\s*w'\s*", "W' ", s, flags=re.I)  # Carhartt WIP women's line "W' Saledo"
    s = _strip_words(s, words_out)
    s = re.sub(r"\s+", " ", s).strip(" -·,|/()'")
    if s.count("(") != s.count(")"):  # "Tatum 4 (GS" after the shop's size note was cut
        s = re.sub(r"\s+", " ", s.replace("(", " ").replace(")", " ")).strip()
    if not s or N.norm_text(s) in {"w", "w'", "m", "s", "vest", "x"}:
        return ""
    shout = sum(1 for w in s.split() if w.isupper() and len(w) > 2) >= max(1, len(s.split()) // 2)
    out = []
    for w in s.split(" "):
        lw = w.lower()
        if lw in KEEP_UPPER:
            out.append(lw.upper())
        elif any(ch.isdigit() for ch in w):
            out.append(lw if len(w) <= 6 else w)
        elif shout or w.islower():
            out.append("-".join(x[:1].upper() + x[1:].lower() for x in w.split("-")))
        else:
            out.append(w)
    return " ".join(out)


HEX = {"white": ["#f4f3ef", "#e8e6e0", "#d6d3cc"], "black": ["#1f1f21", "#2b2b2e", "#9a9a9a"], "navy": ["#24305a", "#1b2540", "#e9e6df"],
       "blue": ["#5e7fae", "#4f6f9c", "#c99a3c"], "grey": ["#8d8d92", "#7d7d82", "#e9e6df"], "green": ["#4f6a45", "#43593a", "#e9e6df"],
       "beige": ["#c8b79a", "#b9a787", "#3a3a3a"], "red": ["#a3242f", "#8d1f29", "#e9e6df"], "brown": ["#6b4a33", "#5a3e2b", "#e9e6df"],
       "pink": ["#e7b7c0", "#d79aa6", "#f4f3ef"], "yellow": ["#e3c34f", "#cfae3a", "#2b2b2e"], "orange": ["#e07b39", "#c96a2d", "#f4f3ef"],
       "purple": ["#7a5b9a", "#684d85", "#f4f3ef"]}


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", N.norm_text(s)).strip("-")


OWN_NUMBERS = re.compile(r"//(?:www\.)?(?:aboutyou|zalando)[a-z-]*\.")   # these shops print their own number, not the maker's


def article_code(brand: str, *texts: str) -> str:
    # a shop's own product id at the end of an address ("...-31976076", "-1115299.html") is not the maker's number
    texts = [re.sub(r"[-/]\d{6,}(?:\.html)?/?(?:[?#].*)?$", " ", t or "") for t in texts]
    a, b = N.parse_style_code(brand, *[re.sub(r"[_/.]", " ", t or "") for t in texts])
    if not a:
        return ""
    if brand in ("nike", "levis", "jordan", "puma") and b:
        return f"{a}-{b}"
    if brand in ("new balance", "vans", "geox", "ecco", "didriksons", "lenne", "rieker", "remonte", "skechers", "champion", "icepeak", "luhta", "rukka") and b:
        return a + b
    return a


# Shoe models that shops list without any "shoe" word ("adidas Gazelle - Beige", "KNU SKOOL")
SHOE_MODELS = re.compile(r"\b(gazelle|samba|spezial|campus|superstar|stan smith|forum (low|mid|high|84)|sl ?72|ozweego|ultraboost|nmd|adizero|"
                         r"knu skool|old skool|sk8|slip-on|authentic|air force 1|air max|dunk|blazer|cortez|vomero|pegasus|p-6000|"
                         r"(air )?jordan \d|tatum|luka \d|chuck|all star|run star|gel[- ]|gt-\d|nimbus|kayano|speedcross|xt-[46]|"
                         r"suede|palermo|speedcat|clyde|club c|classic leather|9060|2002r|1906r|990v|530|550|574|327|480|740|"
                         r"handball|bw army|court|retro|clog)\b", re.I)
GARMENT = re.compile(r"\b(jacket|jaka|hood|hoodie|dzemper|džemper|sweat|fleece|jeans|džins|dzins|denim|shirt|krekl|pants|bikses|"
                     r"shorts?|šort|vest|veste|parka|coat|tee|top|dress|kleit|skirt|svārk|socks?|zeķ|cap|cepure|bag|soma)", re.I)


def category(name: str, url: str = "") -> str:
    """shoes | jeans | jacket | hoodie, or apparel for everything else (socks, trousers, t-shirts, bags...)."""
    both = N.strip_accents(name or "") + " " + (name or "")
    if NOT_CLOTHES.search(both):
        return "apparel"
    cat = N.guess_category(f"{name} {url}")
    if cat == "apparel" and not GARMENT.search(both) and SHOE_MODELS.search(N.strip_accents(f"{name} {url}").replace("-", " ")):
        return "shoes"
    if cat == "apparel" and not GARMENT.search(both) and re.search(r"new balance\s*\d{3,4}", both, re.I):
        return "shoes"
    if cat == "jeans" and not re.search(r"jeans|denim|dzins|džins", N.strip_accents(f"{name} {url}"), re.I) and not re.search(r"levi", f"{name} {url}", re.I):
        return "apparel"  # a bare 50x/51x number is a Levi's fit, not "New Balance 509" or a shop's size code
    return cat


def family(brand: str, name: str, cat: str) -> str:
    """Colour variants of one model: same brand, model name and kind of item (a Firebird jacket is not a Firebird trouser)."""
    return slug(f"{BRANDS.get(brand, brand)} {name} {cat}")[:60]


def make_product(r: dict, url: str, existing_ids: set, allow_unlisted: bool = False) -> tuple[dict | None, str]:
    """Product from a parsed page, or (None, reason).
    allow_unlisted: a brand we do not follow may start a product when the page carries size barcodes (they prove which item
    it is, so other shops can join it exactly) and the item is clothing, shoes or a bag/hat, not cosmetics or homeware."""
    brand = canon_brand(r.get("brand", ""), r.get("name", ""))
    display = None
    if not brand and allow_unlisted and r.get("brand"):
        from quality import kind_of_texts
        if kind_of_texts([r.get("name", ""), url] + ([r.get("crumbs", "")] if r.get("model") else [])) not in (None, "jewellery", "watch", "glasses"):
            brand = N.norm_brand(r["brand"])
            raw = re.sub(r"\s+", " ", str(r["brand"])).strip()
            display = raw if not raw.isupper() or len(raw) <= 4 else raw.title()
    if not brand:
        return None, "brand not followed"
    cat = category(r.get("name", ""), url)
    if cat not in SUPPORTED:
        return None, f"category {cat}"
    color, color2 = N.norm_color(r.get("color") or "")
    if not color:
        color, color2 = N.norm_color(r.get("name") or "")
    if not color:
        return None, "no colour"
    if not r.get("image"):
        return None, "no photo"
    name = model_name(r.get("name", ""), brand)
    if 0 < len(name.replace(" ", "")) <= 3:  # "Go", "WE", "LS" alone say nothing: keep the shop's words for the item ("Go T-krekls")
        rest = re.sub(re.escape(brand), " ", r.get("name", ""), flags=re.I) if brand else r.get("name", "")
        rest = re.sub(r"\s+", " ", re.sub(r"[|,(].*$", "", rest)).strip(" -")
        if 3 < len(rest) <= 60:
            name = rest[:1].upper() + rest[1:]
    if r.get("model"):  # the shop names only the brand; its reader built the name from the item's kind and the shop's code
        name = r["model"][:60]
    if len(name) < 2 or len(name) > 60:
        return None, "unclear model name"
    fam = family(brand, name, cat)
    pid = slug(f"{fam} {color} {color2 or ''}")[:60]
    base, i = pid, 2
    while pid in existing_ids:
        pid, i = f"{base}-{i}", i + 1
    p = dict(id=pid, fam=fam, brand=display or BRANDS.get(brand, brand), name=name, cat=cat,
             color=f"{color}/{color2}" if color2 else color, hex=HEX.get(color, ["#9a9a9a", "#7d7d82", "#e9e6df"]),
             code=article_code(brand, "" if OWN_NUMBERS.search(url or "") else r.get("mpn", ""), r.get("name", ""), url), eans=list(r.get("gtins") or ([r["gtin"]] if r.get("gtin") else [])),
             image=r["image"], auto=True, offers=[])
    return p, ""
