"""Which offers of a product are proven to be the same item, and which only look alike.

27 Dec 2026, reported by Oskars: "ONLY Poptrash beige" joined Weekend's FOSSIL trousers with ONLY's Pure Cashmere ones: the same
style number and both roughly beige, but another colour. A style number plus a rough colour, or a model name plus a rough colour,
proves the item only when the brand has ONE shade / ONE model that fits. So every pair of offers needs a tie:

  1. a shared barcode, or
  2. the same full article number where that number includes the colour (Nike, adidas, PUMA ...), or
  3. the same style number and the same shade name ("PURECASHMERE"), or
  4. the same style number and rough colour, when the catalogue knows only one shade of it, or
  5. the same model name and rough colour, when no other model of the brand with that name and colour exists.

Never tied: both shops list barcodes (3+ each) and share none; both show a maker's number and it differs; both name the shade and
it differs. Offers that are not tied to the product's first offer become products of their own (nothing is lost, only not compared).
"""
import re

from matcher import normalize as N
import quality as Q
from catalog import article_code, slug

# fit and cut words shops add to a model name; they do not make another model
FIT = {"regular", "slim", "fit", "loose", "relaxed", "comfort", "straight", "skinny", "box", "oversize", "wide", "tapered", "regulara", "piemerotiba",
       "brivs", "taisni", "piemerots", "piegulums", "cropped", "standard", "classic", "women", "men", "kids", "junior", "sievietem", "viriesiem"}

# words that only say what kind of thing it is: "Tamaris puszābaki" (boots) names no model, so it proves nothing
KIND = set("""apavi zabaki puszabaki kurpes kedas snikeri sandales laivinas iesluceines ieslucenes cibas balerinas mokasini augstpapezu papezu isie garie garas gara
ziemas vasaras rudens pavasara starpsezonu sporta brivalaika briva brivaa laika ikdienas izejamas klasiskas kleita svarki mini midi maxi bikses auduma dzinsi dzinsa jaka
metelis mets veste bleizers zakete krekls krekli kreklkleita bluze topins tops dzemperis dzemperi dzempersveteris kapuci kardigans sorti legingi kombinezons soma somina
mugursoma maks josta cepure salle cimdi zekes peldkostims vela apaksvela pidzama jacket coat dress skirt pants trousers jeans shirt tshirt hoodie sweater bag boots shoes
sneakers sandals ar un no the with and tumsi gaisi melns balts zils bruns pelceks peleks bess zals rozs sarkans black white blue grey beige brown green pink red navy""".split())


def code_of(p, o, brand):
    """The maker's number this offer itself shows (About You shows none; its numbers are its own)."""
    if Q.owner(o["shop"]) == "aboutyou":
        return ""
    c = article_code(brand, o.get("mpn") or "", o.get("title") or "", (o.get("url") or "") if brand not in N.STYLE_ONLY else "")
    if not c and o.get("match") == "B":
        m = re.match(r"Article number (\S+)", o.get("why") or "")
        c = m.group(1) if m else ""
    return re.sub(r"[^A-Z0-9]", "", c.upper())


def shade_of(o, brand):
    """The shade name: Weekend writes it after the style number ("15115847-FOSSIL4516519"), Bestseller's own shops on the page."""
    s = o.get("shade") or ""
    if not s and o["shop"] == "weekend" and brand in N.STYLE_ONLY:
        m = re.search(r"\d{6,}-([A-Z][A-Z ]{2,}?)\d*(?:-|$)", str(o.get("mpn") or "").upper())
        s = m.group(1) if m else ""
    return re.sub(r"[^A-Z]", "", str(s).upper())


def same_shade(a, b):
    """"LIGHTGREYMELANGE" and a cut "LIGHTGREYMEL" are one shade; the shop's code field is short."""
    return a == b or (min(len(a), len(b)) >= 6 and (a.startswith(b) or b.startswith(a)))


def name_key(p):
    t = {w for w in slug(p.get("name") or "").split("-") if len(w) > 1 and not re.fullmatch(r"\d{5,}|[a-z]?\d+[a-z]{0,3}\d{2,}", w)}
    try:
        from pipeline import GENERIC
    except ImportError:
        GENERIC = set()
    return frozenset(w for w in t if w not in FIT and w not in GENERIC and w not in N.STOP and w not in KIND)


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
    """What else the brand has, to know when a rough colour or a model name is ambiguous."""

    def __init__(self, products):
        shades, self.names, self.cols = {}, {}, {}
        for p in products:
            b, col = N.norm_brand(p.get("brand", "")), N.norm_color(p.get("color") or "")[0]
            key, codes = name_key(p), set()
            for o in p["offers"]:
                c = code_of(p, o, b)
                if c:
                    codes.add(c)
                    if b in N.STYLE_ONLY:
                        e = shades.setdefault((b, c, col), ([], set()))
                        self.cols.setdefault((b, c), set()).add(col)
                        if o.get("gtins"):
                            e[0].append(o["gtins"])
                        if shade_of(o, b):
                            e[1].add(shade_of(o, b))
            proof = codes or (len(p.get("eans") or []) >= 3)
            if proof:
                kind = Q.anchor_kind(p) if p["offers"] else None
                self.names.setdefault((b, col), []).append((key, p["id"], codes, kind))
        self.several = {k for k, (g, s) in shades.items() if len(barcode_groups(g)) > 1 or self._names(s) > 1}

    @staticmethod
    def _names(s):
        out = []
        for a in s:
            if not any(same_shade(a, b) for b in out):
                out.append(a)
        return len(out)

    def other_model(self, p, brand, col):
        """Another item of the brand, in this colour, whose name holds every word of this one ("Poptrash", black: seven of them)."""
        key = name_key(p)
        if not key:
            return True
        kind = Q.anchor_kind(p)
        return any(i != p["id"] and k and key <= k and (kind is None or kd is None or kd == kind) for k, i, _, kd in self.names.get((brand, col), ()))


def tied(p, a, b, cat, brand, col, ambiguous_name):
    ga, gb = set(a.get("gtins") or []), set(b.get("gtins") or [])
    if ga & gb:
        return True
    if len(ga) >= 3 and len(gb) >= 3:
        # the full article number (colour included) outranks: shops list different size runs of one item
        ca, cb = code_of(p, a, brand), code_of(p, b, brand)
        return bool(ca and ca == cb and brand not in N.STYLE_ONLY)
    ca, cb = code_of(p, a, brand), code_of(p, b, brand)
    if ca and cb:
        if ca != cb and not (min(len(ca), len(cb)) >= 5 and (ca.startswith(cb) or cb.startswith(ca))):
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
    return not ambiguous_name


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
    return any(tied(p, a, b, cat, brand, col, True) for a, b in pairs) and not any(contradicts(p, a, b, brand) for a, b in pairs)


def split_unproven(products):
    """Offers that are not proven to be the first offer's item start products of their own. Returns (products, how many left)."""
    cat, ids, new, n, lost = Catalogue(products), {p["id"] for p in products}, [], 0, 0
    for p in products:
        os_ = p["offers"]
        if len(os_) < 2:
            continue
        brand, col = N.norm_brand(p.get("brand", "")), N.norm_color(p.get("color") or "")[0]
        amb = cat.other_model(p, brand, col)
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
                            ok = any(tied(p, x, y, cat, brand, col, amb) for x in comp) and not any(contradicts(p, x, y, brand) for x in comp)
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
    return products + new, n, lost
