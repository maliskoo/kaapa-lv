"""
Normalisation: turns messy shop data into comparable fields.

Every shop writes the same product differently:
  Zalando:   "Nike Sportswear AIR FORCE 1 '07 - Sneaker low - white"   colour "white/white"
  About You: "NIKE Sneaker 'Air Force 1 '07' in Weiß"                  colour "weiß"
  Sportland:"Nike Air Force 1 07 Sneaker"                             colour "WHITE"
The functions here reduce all three to:
  brand="nike", model_tokens={"air","force","1","07"}, color="white", style_code="CW2288", color_code="111"
"""
from __future__ import annotations

import functools
import re
import unicodedata

# --------------------------------------------------------------------------- brands
# Shops add sub-lines ("Nike Sportswear", "Levi's Red Tab") – collapse to the parent brand.
BRAND_ALIASES = {
    "liujo": "liu jo", "liu-jo": "liu jo", "liu.jo": "liu jo", "ea7": "ea7 emporio armani", "steve madden bags": "steve madden",
    "nike sportswear": "nike", "nike performance": "nike", "nike": "nike",
    "levis": "levis", "levi's": "levis", "levi strauss": "levis", "levi's red tab": "levis",
    "adidas originals": "adidas", "adidas performance": "adidas", "adidas sportswear": "adidas",
    "the north face": "the north face", "tnf": "the north face",
    "tommy hilfiger": "tommy hilfiger", "tommy jeans": "tommy hilfiger",
    "calvin klein": "calvin klein", "calvin klein jeans": "calvin klein",
    "new balance": "new balance", "ralph lauren": "ralph lauren", "polo ralph lauren": "ralph lauren",
}


@functools.lru_cache(maxsize=300000)
def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


@functools.lru_cache(maxsize=300000)
def norm_text(s: str | None) -> str:
    s = strip_accents((s or "").lower())
    s = s.replace("’", "'").replace("`", "'")
    return re.sub(r"\s+", " ", s).strip()


@functools.lru_cache(maxsize=100000)
def norm_brand(raw: str | None) -> str:
    b = norm_text(raw)
    if b in BRAND_ALIASES:
        return BRAND_ALIASES[b]
    # longest alias that prefixes the string wins ("adidas originals x ..." -> adidas)
    for alias in sorted(BRAND_ALIASES, key=len, reverse=True):
        if b.startswith(alias):
            return BRAND_ALIASES[alias]
    return b.replace("'", "")


# --------------------------------------------------------------------------- colours
# Canonical palette. Shops write colours in EN / DE / LV / marketing language.
COLOR_WORDS = {
    "black":  ["black", "schwarz", "melns", "melna", "melnā", "noir", "nero", "jet black", "core black", "phantom"],
    "white":  ["white", "weiss", "weiß", "balts", "balta", "baltā", "blanc", "bianco", "offwhite", "off white",
               "off-white", "cloud white", "ecru", "cream", "sail"],
    "grey":   ["grey", "gray", "grau", "pelēks", "pelēka", "pelek", "heather", "anthracite", "charcoal", "melange"],
    "navy":   ["navy", "dark blue", "dunkelblau", "marine", "midnight", "tumši zils", "tumši zila", "obsidian", "denim dark", "dark denim"],
    "blue":   ["blue", "blau", "zils", "zila", "denim blue", "light blue", "sky", "royal", "denim medium", "denim light", "medium denim", "light denim"],
    "beige":  ["beige", "sand", "khaki", "camel", "stone", "taupe", "tan", "bēšs", "bess", "bēša"],
    "brown":  ["brown", "braun", "brūns", "brūna", "chocolate", "cognac", "mocha"],
    "green":  ["green", "grün", "zaļš", "zaļa", "leaf", "olive", "oliv", "sage", "forest", "mint"],
    "red":    ["red", "rot", "sarkans", "sarkana", "burgundy", "bordeaux", "bordo", "wine", "cherry"],
    "pink":   ["pink", "rosa", "rozā", "rose", "blush", "fuchsia"],
    "yellow": ["yellow", "gelb", "dzeltens", "mustard", "lemon"],
    "orange": ["orange", "oranžs", "rust", "terracotta"],
    "purple": ["purple", "lila", "violet", "violets", "lavender", "plum"],
}
_COLOR_LOOKUP = sorted(((norm_text(w), c) for c, ws in COLOR_WORDS.items() for w in ws),
                       key=lambda x: -len(x[0]))

# Jeans washes are colours too, and shops disagree on them – keep the wash separately.
WASH_WORDS = ["rinse", "raw", "dark wash", "mid wash", "medium stonewash", "light wash",
              "stonewash", "bleached", "vintage"]


@functools.lru_cache(maxsize=100_000)
def norm_color(raw: str | None) -> tuple[str | None, str | None]:
    """Returns (primary canonical colour, secondary colour or None).
    "white/black" -> ("white","black"); "Weiß" -> ("white", None)."""
    t = norm_text(raw)
    found: list[str] = []
    for part in re.split(r"[/,&+|-]| and | und ", t):
        part = part.strip()
        for word, canon in _COLOR_LOOKUP:
            if re.search(rf"\b{re.escape(word)}\b", part):
                if canon not in found:
                    found.append(canon)
                break
    if not found:
        return None, None
    return found[0], (found[1] if len(found) > 1 else None)


def wash(raw: str | None) -> str | None:
    t = norm_text(raw)
    return next((w for w in WASH_WORDS if w in t), None)


# --------------------------------------------------------------------------- manufacturer codes
# The single best signal after the EAN. Most big brands put a style code + colour code
# on the label, and many shops publish it (field "mpn", "article number", in the URL, or in the title).
STYLE_PATTERNS = {
    # Nike: CW2288-111  (style CW2288, colourway 111)
    "nike":   re.compile(r"\b([A-Z]{2}\d{4})[-\s]?(\d{3})\b"),
    # adidas: GW2871 – the 6-char article already encodes model+colour
    "adidas": re.compile(r"\b([A-Z]{1,2}\d{4,5})\b()"),
    # Levi's: 00501-0114  (lot 501, finish 0114)
    "levis":  re.compile(r"\b(\d{5})[-\s]?(\d{4})\b"),
    # New Balance: ML574EVG / U9060GRY – model letters+digits, colour suffix letters
    # also "U740NW2", "U19063EN", "NWB480SA": colour with a digit in it; "W880V7" is a model and its version, without the colour
    "new balance": re.compile(r"\b(?![A-Z]{1,3}\d{3,4}V\d{1,2}\b)((?:[A-Z]{1,2}|NWB)\d{3,4}(?=[A-Z]{2})|[UMW]\d{3,4}(?=[A-Z0-9]{0,2}[A-Z]))([A-Z]{2,4}|[A-Z0-9]{3})\b"),
    # The North Face: NF0A3C8D + colour code JK3
    "the north face": re.compile(r"\b(NF0A[0-9A-Z]{4})[-\s]?([0-9A-Z]{3})?\b"),
    "jordan": re.compile(r"\b([A-Z]{2}\d{4})[-\s]?(\d{3})\b"),
    # Tommy Hilfiger / Tommy Jeans: MW0MW33787 (+ colour DW5); Calvin Klein: J30J325498, K60K610000, HW0HW03205
    "tommy hilfiger": re.compile(r"\b([A-Z]{2}0[A-Z]{2}\d{5})\b[-\s]?([A-Z0-9]{3})?"),
    "calvin klein": re.compile(r"\b([A-Z]\d{2}[A-Z]\d{6}|[A-Z]{2}0[A-Z]{2}\d{5})\b[-\s]?([A-Z0-9]{3})?"),
    # GUESS: W4RI23D4Q00, M4YI10K8FQ4 (colour sold separately)
    # (Modivo writes it in two parts, "W7RR58 Z2329"; Marciano styles start with G; bags HWKB8734180)
    # any model (6) + fabric (5) with 2+ digits: shoes "FL8DRAFAL10", belts "BW9266P5330", wallets "SWQG9883137"
    "guess": re.compile(r"\b([A-Z][0-9][A-Z]{1,3}[0-9]{2}[A-Z0-9]{4,6}|HW[A-Z]{2}[0-9]{7}|(?=(?:[A-Z]*[0-9]){2})[A-Z][A-Z0-9]{10})\b()"),
    "carhartt wip": re.compile(r"\b(I0\d{5})\b()"),
    # Puma: 376128_01 / 376128-01 (style + colour)
    "puma": re.compile(r"\b(\d{6})[-_\s](\d{2})\b"),
    "under armour": re.compile(r"\b(1\d{6})[-\s]?(\d{3})\b"),
    "asics": re.compile(r"\b(1[0-2]\d{2}[A-Z]\d{3})[-\s]?(\d{3})?\b"),
    "vans": re.compile(r"\b(VN0[A-Z0-9]{5})[-\s]?([A-Z0-9]{4})?\b"),   # VN000D7Q + colour BKA1, written VN000D7QBKA1 or VN000D7Q-BKA1
    "converse": re.compile(r"\b(A\d{5}C|\d{6}C|M\d{4}C?)\b()"),
    "timberland": re.compile(r"\b(TB0[A-Z0-9]{5,8})\b()"),
    # Desigual: season (2) + line (4 letters) + number (2): "25WWVK38" (Weekend adds "-2000" colour)
    "desigual": re.compile(r"\b(\d{2}[A-Z]{4}\d{2})(?:-(\d{4}))?\b"),
    # Liu Jo: style (6) + fabric (5), its own shop adds colour (5) and size: "TF6082MS63L22222XS"; Modivo "TF6082 MS63L"
    "liu jo": re.compile(r"\b((?=[A-Z0-9]*\d)[A-Z0-9]{2}\d[A-Z0-9]{3}[A-Z0-9]{5})(?:[A-Z0-9]{5}(?:[A-Z0-9]{0,3}|T U))?\b()"),
    # Pinko: article (6 digits) + fabric (4) or shoe code, its own shop adds the colour: "106228A3UZPJ9"; Modivo "106228 A3UZ"
    "pinko": re.compile(r"\b(\d{6}[A-Z][A-Z0-9]{3}|SD\d{4}[A-Z]\d{3})(?:[A-Z0-9]{2,8})?\b()"),
    # Armani lines: style (8) + fabric (7), or style (6) + fabric (5) on shoes and bags; colour code after it in its own shop
    "ea7 emporio armani": re.compile(r"\b((?:[A-Z0-9]{2}\d{6}AF\d{5}|X[A-Z0-9]{5}X[A-Z]\d{3}))(?:[A-Z0-9]{5})?\b()"),
    "ea7": re.compile(r"\b((?:[A-Z0-9]{2}\d{6}AF\d{5}|X[A-Z0-9]{5}X[A-Z]\d{3}))(?:[A-Z0-9]{5})?\b()"),
    "emporio armani": re.compile(r"\b((?:[A-Z0-9]{2}\d{6}AF\d{5}|X[A-Z0-9]{5}X[A-Z]\d{3}))(?:[A-Z0-9]{5})?\b()"),
    "armani exchange": re.compile(r"\b((?:[A-Z0-9]{2}\d{6}AF\d{5}|X[A-Z0-9]{5}X[A-Z]\d{3}))(?:[A-Z0-9]{5})?\b()"),
    "steve madden": re.compile(r"\b(?:SM)?(1[1-3]\d{6})\b()"),
    # Tamaris: style + season after the brand's own normalising in parse_style_code ("T2541147", colour "001")
    "tamaris": re.compile(r"\bT(\d{7})(?:-(\d{3}))?\b"),
    "salomon": re.compile(r"\b(L\d{8})\b()"),
    "dickies": re.compile(r"\b(DK0A[0-9A-Z]{4,8})\b()"),
    # Geox: style D16LQA + material 00081 + colour C0013, written "D16LQA00081C0013" (Geox's own shop) or
    # "D16LQA 00081 C0013" / "D6811D 43 C9999" (Eapavi, Modivo: material without its leading zeros); see parse_style_code
    # Codes whose second half is the colour, written "822434-51052" / "822434 51052" by the shops (Liberi, MySport, Weekend):
    # ECCO style (6) + colour (5); Didriksons style 50xxxx (6) + colour (3); Lenne style (5) + colour (3). The colour half is
    # required, so a bare style number never joins two colours.
    "ecco": re.compile(r"\b(\d{6})[-\s]?(\d{5})\b"),
    "didriksons": re.compile(r"\b(50\d{4})[-\s](\d{3})\b"),
    "lenne": re.compile(r"\b(2\d{4})[-\s](\d{3})\b"),
    "geox": re.compile(r"\b([A-Z][0-9][0-9A-Z]{4}[0-9A-Z]{5})(C[0-9A-Z]{4})\b"),
    # 30 Dec: brands sold by Weekend, MySport, Sportland, Liberi (codes) and Modivo/Eapavi (code in the title)
    # Rieker / Remonte: article (5) + colour (2): "N6352-25", Modivo "CEO-Y07A8-01"
    "rieker": re.compile(r"(?<![A-Z0-9])((?=(?:[A-Z]*\d){3})[A-Z0-9]{5})-(\d{2})(?![A-Z0-9])"),
    "remonte": re.compile(r"(?<![A-Z0-9])((?=(?:[A-Z]*\d){3})[A-Z0-9]{5})-(\d{2})(?![A-Z0-9])"),
    # Skechers: style (5-6, width letter) + colour (2-4 letters): "303654L/BKMT", Sportland "117624_blk" ("Zils" is a Latvian colour word)
    "skechers": re.compile(r"\b(\d{5,6}[A-Z]{0,2})[-\s]+(?!ZILS\b)([A-Z]{2,4})\b"),
    # Champion: article + colour (2 letters, 3 digits): "222006-KK001", Eapavi "S11544-CHA-WW001", Sportland "118917_gs509"
    "champion": re.compile(r"\b([A-Z]?\d{5,6})[-\s](?:CHA[-\s])?([A-Z]{2}\d{3})\b"),
    # L-Fashion (Icepeak, Luhta, Rukka): article (5) + fabric (3) + colour (3); brought to one form in parse_style_code
    "icepeak": re.compile(r"\bLF(\d{8})-(\d{3})\b"), "luhta": re.compile(r"\bLF(\d{8})-(\d{3})\b"), "rukka": re.compile(r"\bLF(\d{8})-(\d{3})\b"),
    # the number names one item with its colour
    "birkenstock": re.compile(r"\b(\d{6,7})\b()"),
    "dr. martens": re.compile(r"\b(?:DM)?(\d{8})\b()"),
    "reebok": re.compile(r"\b(100\d{6}|RK[A-Z0-9]{7,11}|[A-Z]{2}\d{4}|[A-Z]\d{5})\b()"),
    # style, colour apart: Modivo and Eapavi print only the style, the others both ("2089631-839", "211380-001", "1162011-MVR")
    "columbia": re.compile(r"\b([A-Z]{2}\d{4}|[12]\d{6})(?:[-\s](\d{3}))?\b"),
    "jack wolfskin": re.compile(r"\b([1-9]\d{6}|A\d{5})(?:[-\s]([A-Z]?\d{3,4}))?\b"),
    "crocs": re.compile(r"\b(1\d{4}|2[01]\d{4})(?:[-\s]([0-9A-Z]{3}))?\b"),
    "hoka": re.compile(r"\b(1\d{6})F?(?:[-\s]([A-Z]{2,5}))?\b"),
    "gant": re.compile(r"\b([1-9]\d{6,7})(?:[-\s]G?(\d{2,3}))?\b"),
    "ugg": re.compile(r"\b(1\d{6})[A-Z]?(?:[-\s]([A-Z]{3,4}))?\b"),
    "lacoste": re.compile(r"\b(\d{2}[A-Z]{3}\d{4}|[A-Z]{2}\d{4})(?:[-\s]([0-9A-Z]{3}))?\b"),
}
# Bestseller brands share one 8-digit style number (12293763 is a Jack & Jones jumper in every shop); the colour is separate.
for _b in ("jack & jones", "only", "only & sons", "vero moda", "selected", "selected homme", "selected femme", "vila", "pieces", "noisy may",
           "name it", "jjxx", "object", "yas", "y.a.s", "jdy", "only play", "mamalicious", "vero moda curve", "only carmakoma"):
    STYLE_PATTERNS[_b] = re.compile(r"(?<![0-9])((?:1[0-7]|2[0-9])\d{6})(?![0-9])()")
# Brands whose code above names the item but not its colour: an article-number match must also agree on colour.
STYLE_ONLY = {"the north face", "tommy hilfiger", "calvin klein", "guess", "carhartt wip", "dickies", "jack & jones", "only", "only & sons",
              "vero moda", "selected", "selected homme", "selected femme", "vila", "pieces", "noisy may", "name it", "jjxx", "object", "yas",
              "y.a.s", "jdy", "only play", "mamalicious", "vero moda curve", "only carmakoma", "asics", "converse", "tamaris", "desigual", "liu jo", "pinko",
              "ea7", "ea7 emporio armani", "emporio armani", "armani exchange", "steve madden",
              "columbia", "jack wolfskin", "crocs", "hoka", "gant", "ugg", "lacoste", "under armour"}
# The code has two halves (style + fabric) and shops write other items with one half the same: "XW003170 AF18853" is a sweatshirt,
# "XW001848 AF18853" trousers; "AF6099 E1065" and "AF6099 E1168" are two bags. Only the whole code names the item.
WHOLE_CODE = {"liu jo", "pinko", "ea7", "ea7 emporio armani", "emporio armani", "armani exchange", "guess"}
GENERIC_PATTERN = re.compile(r"\b([A-Z0-9]{2,}[-_.]?[A-Z0-9]{3,})\b")


def parse_style_code(brand: str, *texts: str | None) -> tuple[str | None, str | None]:
    """Find (style_code, color_code) in mpn / title / url. Brand-specific first."""
    blob = " ".join(t for t in texts if t).upper()
    if brand == "guess":
        blob = re.sub(r"\b([A-Z][0-9][A-Z]{1,3}[0-9]{2}) ([A-Z0-9]{4,6})\b", r"\1\2", blob)
        # model (6) + fabric (5), Modivo writes them apart: "FLFBAR LEP08", "BW9319 P6135", "W5RA1N D5ACC"
        blob = re.sub(r"\b([A-Z][A-Z0-9]{5}) ([A-Z0-9]{5})\b",
                      lambda m: m.group(1) + m.group(2) if sum(ch.isdigit() for ch in m.group(0)) >= 2 else m.group(0), blob)
    if brand == "liu jo":
        blob = re.sub(r"\b([A-Z0-9]{2}\d[A-Z0-9]{3}) ([A-Z0-9]{5})\b", r"\1\2", blob)
    if brand == "pinko":
        blob = re.sub(r"\b(\d{6}) ([A-Z][A-Z0-9]{3})\b", r"\1\2", blob)
    if brand in ("ea7", "ea7 emporio armani", "emporio armani", "armani exchange"):  # "7X000764 AF29356 UC001", "X3E488 XF271 00002"
        blob = re.sub(r"\b([A-Z0-9]{2}\d{6})[\s-]+(AF\d{5})(?:[\s-]+[A-Z]{1,2}\d{3,4})?\b", r"\1\2", blob)
        blob = re.sub(r"\b(X[A-Z0-9]{5})[\s-]+(X[A-Z]\d{3})(?:[\s-]+[A-Z0-9]{5})?\b", r"\1\2", blob)
    if brand == "geox":  # "D6811D 43 C9999" -> "D6811D00043C9999"
        blob = re.sub(r"\b([A-Z][0-9][0-9A-Z]{4})[\s-]+([0-9A-Z]{1,5})[\s-]+(C[0-9A-Z]{4})\b",
                      lambda m: m.group(1) + (m.group(2).zfill(5) if m.group(2).isdigit() else m.group(2)) + m.group(3), blob)
    if brand == "tamaris":  # Eapavi "1-25411-47", full "1-1-25411-41-001", Weekend "12510741-001" / "112691127-546":
        # width digit(s) + style (5) + season (2) [+ colour (3)] -> "T2541147" (+ colour)
        # the width digit is 1 (standard) or 8 (Comfort line: Tamaris' own shop "8-84710-48-425", Weekend "88520045-001")
        blob = re.sub(r"\b[18][-\s]+(?:[18][-\s]+)?(\d{5})[-\s]+(\d{2})\b", r"T\1\2", blob)
        blob = re.sub(r"\b[18]{1,2}(\d{5})(\d{2})[-\s]+(\d{3})\b", r"T\1\2-\3", blob)
    if brand in ("icepeak", "luhta", "rukka"):  # Liberi "2-50004-553I-618", Weekend "354078339I-990" / "54060542IO-990", MySport "54004 542 390"
        # the single digit in front is the season; the fabric stays, one number comes in two fabrics (Argonia 542, Athens 543)
        blob = re.sub(r"\b(?:\d-?)?(\d{5})-?(\d{3})[A-Z]{1,2}-(\d{3})\b", r"LF\1\2-\3", blob)
        blob = re.sub(r"\b\d?(\d{5}) (\d{3}) (\d{3})\b", r"LF\1\2-\3", blob)
    pat = STYLE_PATTERNS.get(brand)
    if pat:
        m = pat.search(blob)
        if m:
            return m.group(1), (m.group(2) or None)
    return None, None


# --------------------------------------------------------------------------- model tokens
STOP = {"sneaker", "sneakers", "low", "high", "mid", "trainers", "shoe", "shoes", "jeans", "jacket",
        "jacke", "hoodie", "sweatshirt", "t-shirt", "tshirt", "shirt", "the", "in", "and", "with",
        "men", "women", "herren", "damen", "unisex", "kids", "sportswear", "originals", "-", "&",
        # fit / wash / marketing words that one shop writes and another omits
        "straight", "leg", "fit", "regular", "dark", "light", "mid", "wash", "rinse", "stonewash",
        "og", "sweatshirt", "sweat", "pullover"}


def model_tokens(title: str, brand: str) -> set[str]:
    t = norm_text(title).replace("'", " ")
    for alias, canon in BRAND_ALIASES.items():
        if canon == brand:
            t = t.replace(alias.replace("'", " "), " ")
    for words in COLOR_WORDS.values():
        for w in words:
            t = re.sub(rf"\b{re.escape(norm_text(w))}\b", " ", t)
    toks = {w for w in re.findall(r"[a-z0-9]+", t) if w not in STOP}
    return toks


def model_numbers(tokens: set[str]) -> set[str]:
    """Numbers inside model names are decisive: '501' vs '511', 'Air Max 90' vs 'Air Max 95'."""
    return {t for t in tokens if any(ch.isdigit() for ch in t)}


# --------------------------------------------------------------------------- sizes
INT_ORDER = ["XXS", "XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL"]
# men's shoe conversion (Nike chart). UK/US -> EU. Brands differ, so keep brand overrides possible.
US_TO_EU_MEN = {"6": "38.5", "6.5": "39", "7": "40", "7.5": "40.5", "8": "41", "8.5": "42",
                "9": "42.5", "9.5": "43", "10": "44", "10.5": "44.5", "11": "45", "11.5": "45.5", "12": "46"}
UK_TO_EU_MEN = {"5.5": "38.5", "6": "39", "6.5": "40", "7": "40.5", "7.5": "41", "8": "42",
                "8.5": "42.5", "9": "43", "9.5": "44", "10": "44.5", "10.5": "45", "11": "46"}


def norm_size(raw: str, category: str) -> str | None:
    """Return one canonical size string per category:
       shoes -> EU number ("42.5"), jeans -> "W32 L32", tops -> INT letter ("M")."""
    s = norm_text(raw).upper().replace(",", ".")
    s = s.replace("EU ", "").replace("EUR ", "").strip()
    if category == "shoes":
        s = s.replace(" 1/3", ".3").replace(" 2/3", ".7").replace("⅓", ".3").replace("⅔", ".7")
        m = re.match(r"^US\s*M?\s*(\d+(\.5)?)$", s)
        if m:
            return US_TO_EU_MEN.get(m.group(1))
        m = re.match(r"^UK\s*(\d+(\.5)?)$", s)
        if m:
            return UK_TO_EU_MEN.get(m.group(1))
        m = re.match(r"^(\d{2}(\.\d)?)$", s)
        return m.group(1) if m else None
    if category == "jeans":
        m = re.search(r"W?\s*(\d{2})\s*[/X×L ]\s*L?\s*(\d{2})", s)
        if m:
            return f"W{m.group(1)} L{m.group(2)}"
        m = re.match(r"^W?(\d{2})$", s)
        return f"W{m.group(1)}" if m else None
    # apparel
    s = s.replace("XXXL", "3XL").replace("2XL", "XXL")
    if s in INT_ORDER:
        return s
    eu_to_int = {"44": "XS", "46": "S", "48": "M", "50": "L", "52": "XL", "54": "XXL"}  # men's EU
    return eu_to_int.get(s)


def same_kind(a: str, b: str) -> bool:
    """Can a shop item of kind a be the same product as kind b? Zip hoodies are sold as jackets too."""
    return a == b or "apparel" in (a, b) or {a, b} == {"hoodie", "jacket"}


def guess_category(title: str) -> str:
    """shoes | jeans | jacket | hoodie | apparel. Understands English, German and Latvian shop words."""
    t = norm_text(re.sub(r"https?://[^/\s]+", " ", title or ""))  # the shop's domain ("eapavi.lv") says nothing about the item
    if re.search(r"sneaker|trainer|shoe|boot|schuh|loafer|sandal|apav|kurpe|kedas|zabak|botas|ieslucen|cibas|slides\b|sniker|snikeri|espadril|balerin|mokasin|tupele|clogs?\b|loafers?\b", t):
        return "shoes"
    if re.search(r"jeans|denim trousers|dzins", t) or (re.search(r"levi", t) and re.search(r"\b50[1-9]\b|\b51[0-9]\b", t)):
        return "jeans"
    if re.search(r"kapucjaka|kapucjak", t):
        return "hoodie"
    if re.search(r"jacket|jaka|parka|coat|metel|puffer|nuptse|vest", t):
        return "jacket"
    if re.search(r"hood|dzemper|sweat|pullover|fleece", t):
        return "hoodie"
    return "apparel"
