"""Which offers of a product are proven to be the same item, and which only look alike.

27 Dec 2026, reported by Oskars: "ONLY Poptrash beige" joined Weekend's FOSSIL trousers with ONLY's Pure Cashmere ones: the same
style number and both roughly beige, but another colour. A style number plus a rough colour proves
the item only when the brand has ONE shade that fits; a model name plus a rough colour proves nothing (28 Dec: a Jordan jacket sat with an
adidas hoodie, "Essentials", black). So every pair of offers needs a tie:

  1. a shared barcode, or
  2. the same full article number where that number includes the colour (Nike, adidas, PUMA ...), or
  3. the same style number and the same shade name ("PURECASHMERE"), or
  4. the same style number and rough colour, when the catalogue knows only one shade of it.

Never tied: both shops list barcodes (3+ each) and share none; both show a maker's number and it differs; both name the shade and
it differs. Offers that are not tied to the product's first offer become products of their own (nothing is lost, only not compared).
"""
import re

from matcher import normalize as N
import quality as Q
from catalog import article_code, slug

def code_of(p, o, brand):
    """The maker's number this offer itself shows (About You shows none; its numbers are its own)."""
    if Q.owner(o["shop"]) == "aboutyou":
        return ""
    c = article_code(brand, o.get("mpn") or "", o.get("title") or "", (o.get("url") or "") if brand not in N.STYLE_ONLY else "")
    if not c and o.get("match") == "B":
        m = re.match(r"Article number (\S+)", o.get("why") or "")
        c = m.group(1) if m else ""
    return re.sub(r"[^A-Z0-9]", "", c.upper())


def colour_code(o, brand):
    """The maker's colour code next to a style number ("211380-001", "MW0MW33787-DW5"), only from the shop's code field or a
    Sportland address: in a title the next word may be anything."""
    if brand not in N.STYLE_ONLY or Q.owner(o["shop"]) in ("aboutyou", "zalando"):
        return ""
    t = str(o.get("mpn") or "") or (re.sub(r"[?#].*", "", o.get("url") or "").rstrip("/").split("/")[-1] if o["shop"] == "sportland" else "")
    return re.sub(r"[^A-Z0-9]", "", (N.parse_style_code(brand, re.sub(r"[_/.]", " ", t))[1] or "").upper())


def shade_of(o, brand):
    """The shade name: Weekend writes it after the style number ("15115847-FOSSIL4516519"), Bestseller's own shops on the page."""
    s = colour_code(o, brand)
    if s:
        return s
    s = o.get("shade") or ""
    if not s and o["shop"] == "weekend" and brand in N.STYLE_ONLY:
        m = re.search(r"\d{6,}-([A-Z][A-Z ]{2,}?)\d*(?:-|$)", str(o.get("mpn") or "").upper())
        s = m.group(1) if m else ""
    return re.sub(r"[^A-Z]", "", str(s).upper())


# Brands whose number carries the colour ("CW2288-111", "505356-J05"): nothing else has to agree
COLOUR_IN_CODE = {"nike", "jordan", "puma", "levis", "new balance", "geox", "ecco", "didriksons", "lenne", "rieker", "remonte", "skechers", "champion",
                  "icepeak", "luhta", "rukka"}


def exact_code(p, o, brand):
    """The number (with the shade name where the number names only the style) that proves the item and its colour alone, or ""."""
    c = code_of(p, o, brand)
    if not c:
        return ""
    if brand in N.STYLE_ONLY:
        s = shade_of(o, brand)
        return f"{c}-{s}" if len(s) >= 5 or s and s == colour_code(o, brand) else ""
    return c if brand in COLOUR_IN_CODE and N.parse_style_code(brand, re.sub(r"[_/.]", " ", f'{o.get("mpn") or ""} {o.get("title") or ""} {o.get("url") or ""}'))[1] else ""


# L-Fashion gives a number to another item some seasons later, and shops leave the season digit out: 78266 100 is the shoe "Almonte"
# and the sandal "Anluu". For these the model's name has to be the same too; words that say what kind of thing it is do not count.
NAME_TOO = {"icepeak", "luhta", "rukka"}
PLAIN = set("""icepeak luhta rukka jacket women womens men mens boys girls kids junior unisex bikses black softshell blue cepure ziemas pavasara rudens dark krekls
jaka sieviesu virsjaka nagu metelis parka pants sporta viriesu flisa cimdi pargajieniem apavi trousers grey green midlayer shirt polo pargajienu
pink briva laika zabaki winter termo rokassoma shorts light navy olive yellow orange pirkstaini beanie kleita tops sleposanas coat pusgaras sandales boots
padded zekes veste shoes sorti white puszabaki termozekes soma base layer standarta bluze legingi plum peldbikses bernu anthracite apkakle vilnas beige
mugursoma burgundy starpsezonas svarki running dunu zip brown vest gloves lead merino zenu lavender socks komplekts biksesvarki plecu regular slim relaxed
long short piegriezums funkcionala jauniesu meitenu baltic print tights fleece hood hooded wool down cotton termobikses termokrekls termotops adijums dzemperis
pirkstainiem duraini adita adits aditi planas plans sieviete virietis with without midi sportswear outdoor waterproof""".split())


def model_agrees(a, b):
    wa, wb = ({w for w in re.findall(r"[a-z]{4,}", N.norm_text(o.get("title") or ""))} - PLAIN for o in (a, b))
    return bool(wa & wb)


def same_shade(a, b):
    """"LIGHTGREYMELANGE" and a cut "LIGHTGREYMEL" are one shade; the shop's code field is short."""
    return a == b or (min(len(a), len(b)) >= 6 and (a.startswith(b) or b.startswith(a)))


def barcode_groups(lists):
    out = []
    for s in lists:
        s = set(s)
        if not s:
            continue
        for g in [g for g in out if g & s]:
            s |= g
            out.remove(g)
        out.append(s)
    return out


# rough colours shops mix up: one calls it beige, the next brown or grey ("Pure Cashmere": ONLY says grey, Modivo beige)
NEAR = [{"beige", "brown", "grey", "white"}, {"navy", "blue"}, {"pink", "purple", "red"}, {"yellow", "orange"}]


def near(col):
    out = {col}
    for g in NEAR:
        if col in g:
            out |= g
    return out


class Catalogue:
    """What else the brand has, to know when a rough colour is ambiguous."""

    def __init__(self, products):
        shades, self.cols = {}, {}
        for p in products:
            b, col = N.norm_brand(p.get("brand", "")), N.norm_color(p.get("color") or "")[0]
            for o in p["offers"]:
                c = code_of(p, o, b)
                if c:
                    if b in N.STYLE_ONLY:
                        e = shades.setdefault((b, c, col), ([], set()))
                        self.cols.setdefault((b, c), set()).add(col)
                        if o.get("gtins"):
                            e[0].append(o["gtins"])
                        if shade_of(o, b):
                            e[1].add(shade_of(o, b))
        self.several = {k for k, (g, s) in shades.items() if len(barcode_groups(g)) > 1 or self._names(s) > 1}

    @staticmethod
    def _names(s):
        out = []
        for a in s:
            if not any(same_shade(a, b) for b in out):
                out.append(a)
        return len(out)


def tied(p, a, b, cat, brand, col):
    ga, gb = set(a.get("gtins") or []), set(b.get("gtins") or [])
    if ga & gb:
        return True
    if len(ga) >= 3 and len(gb) >= 3:
        # the full article number (colour included) outranks: shops list different size runs of one item
        ca, cb = code_of(p, a, brand), code_of(p, b, brand)
        return bool(ca and ca == cb and brand not in N.STYLE_ONLY and (brand not in NAME_TOO or model_agrees(a, b)))
    ca, cb = code_of(p, a, brand), code_of(p, b, brand)
    if ca and cb:
        if ca != cb and not (min(len(ca), len(cb)) >= 5 and (ca.startswith(cb) or cb.startswith(ca))):
            return False
        if brand in NAME_TOO and not model_agrees(a, b):
            return False
        if brand not in N.STYLE_ONLY:
            return True
        sa, sb = shade_of(a, brand), shade_of(b, brand)
        if sa and sb:
            return same_shade(sa, sb)
        if (brand, ca, col) in cat.several:
            return False
        # one side names a shade ("FOSSIL") that is no plain colour word, and the style also comes in a neighbouring colour:
        # which of them it is cannot be told
        named = sa or sb
        if named and not N.norm_color(re.sub(r"(BLACK|WHITE|NAVY|BLUE|GREY|GRAY|BROWN|BEIGE|GREEN|RED|PINK|PURPLE|YELLOW|ORANGE)", r" \1 ", named))[0]:
            return not ((cat.cols.get((brand, ca), set()) & near(col)) - {col})
        return True
    return False


def contradicts(p, a, b, brand):
    """Proof that two offers are different items, whatever a third shop says."""
    ga, gb = set(a.get("gtins") or []), set(b.get("gtins") or [])
    if ga & gb:
        return False
    sa, sb = shade_of(a, brand), shade_of(b, brand)
    if sa and sb and not same_shade(sa, sb):
        return True
    ca, cb = code_of(p, a, brand), code_of(p, b, brand)
    return bool(ca and cb and ca != cb and not (min(len(ca), len(cb)) >= 5 and (ca.startswith(cb) or cb.startswith(ca))))


def may_merge(p, q, cat):
    """Two products with the same article number and rough colour: one item only if some pair of their offers is tied."""
    brand, col = N.norm_brand(p.get("brand", "")), N.norm_color(p.get("color") or "")[0]
    pairs = [(a, b) for a in p["offers"] for b in q["offers"]]
    return any(tied(p, a, b, cat, brand, col) for a, b in pairs) and not any(contradicts(p, a, b, brand) for a, b in pairs)


def label(p):
    """Say what proves each offer: the page a product started from has no proof of its own until another shop's page confirms it."""
    brand, n = N.norm_brand(p.get("brand", "")), 0
    for o in p["offers"]:
        if o.get("match") != "N":
            continue
        others = [x for x in p["offers"] if x is not o]
        eans = sorted({e for x in others for e in (x.get("gtins") or [])} & set(o.get("gtins") or []))
        c = code_of(p, o, brand)
        if eans:
            o.update(match="A", why=f"Same barcode {eans[0]}")
        elif c and any(code_of(p, x, brand) == c for x in others):
            o.update(match="B", why=f"Article number {c} in the shop's data")
        else:
            continue
        n += 1
    return n


def split_unproven(products):
    """Offers that are not proven to be the first offer's item start products of their own. Returns (products, how many left)."""
    cat, ids, new, n, lost = Catalogue(products), {p["id"] for p in products}, [], 0, 0
    for p in products:
        os_ = p["offers"]
        if len(os_) < 2:
            continue
        brand, col = N.norm_brand(p.get("brand", "")), N.norm_color(p.get("color") or "")[0]
        left, groups = list(os_), []
        while left:
            comp = [left.pop(0)]
            for barcodes_only in (True, False):  # shared barcodes first, so that everything they prove can speak against a looser tie
                grew = True
                while grew:
                    grew = False
                    for y in list(left):
                        if barcodes_only:
                            ok = any(set(x.get("gtins") or []) & set(y.get("gtins") or []) for x in comp)
                        else:
                            ok = any(tied(p, x, y, cat, brand, col) for x in comp) and not any(contradicts(p, x, y, brand) for x in comp)
                        if ok:
                            comp.append(y)
                            left = [z for z in left if z is not y]
                            grew = True
            groups.append(comp)
        if len(groups) == 1:
            continue
        was = len(Q.owners_of(p)) >= 2
        p["offers"] = groups[0]
        first = p["offers"][0]
        p["eans"] = sorted({e for o in p["offers"] for e in (o.get("gtins") or [])}) or (p.get("eans") if first.get("gtins") is None else [])
        lost += was and len(Q.owners_of(p)) < 2
        for g in groups[1:]:
            base = slug(f"{p['id'][:48]} {g[0]['shop']}")[:58]
            i, k = base, 2
            while i in ids:
                i, k = f"{base}-{k}", k + 1
            ids.add(i)
            g[0] = dict(g[0], match="N", why="Read from the shop's page")
            q = {k2: v for k2, v in p.items() if k2 not in ("offers", "eans", "code", "image", "id")}
            q.update(id=i, auto=True, code=code_of(p, g[0], brand) and article_code(brand, g[0].get("mpn") or "", g[0].get("title") or ""),
                     image=g[0].get("image") or p.get("image"), offers=g, eans=sorted({e for o in g for e in (o.get("gtins") or [])}))
            new.append(q)
            n += 1
    for p in products + new:
        if len(p["offers"]) > 1:
            label(p)
    return products + new, n, lost
