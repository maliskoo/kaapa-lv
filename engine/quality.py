"""Match evidence and honest numbers.

* Store owners: two storefronts of one company (Eapavi and Modivo are both MODIVO S.A.) are one source when we count
  products "compared across stores". data/shops.json gives each shop an optional "group".
* Item type: a hoodie is never the same product as swim shorts or a bag, even when the model words agree.
* Barcodes: shops publish one manufacturer barcode (GTIN/EAN) per size. Two shops listing the same barcode sell the same
  item, so barcodes are the strongest evidence and are matched first.
* Run report: data/runs.json keeps the numbers of every run, so growth and match quality can be shown, not claimed.
"""
from __future__ import annotations

import json
import os
import re

from matcher import normalize as N
from ptypes import type_and_style, WEAR_RULES, _norm

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "data")

# ----------------------------------------------------------------------------- store owners
_OWNER: dict[str, str] = {}


def owner(shop: str) -> str:
    """The company behind a storefront ("eapavi" and "modivo" -> "modivo")."""
    if not _OWNER:
        try:
            for s in json.load(open(os.path.join(DATA, "shops.json"), encoding="utf-8"))["shops"]:
                _OWNER[s["id"]] = s.get("group") or s["id"]
        except Exception:
            _OWNER["_"] = "_"
    return _OWNER.get(shop, shop)


def owners_of(p) -> set:
    return {owner(o["shop"]) for o in p.get("offers", [])}


# ----------------------------------------------------------------------------- item type
# Practical types (ptypes) folded into kinds that can never be the same product as one another.
# Hoodies and jackets share one kind (zip hoodies are sold as jackets), so do T-shirts and shirts.
KIND = {
    "kedas": "shoes", "skriesana": "shoes", "futbols": "shoes", "basketbols": "shoes", "zabaki": "shoes", "sandales": "shoes", "kurpes": "shoes",
    "tkrekli": "tee", "krekli": "tee", "dzemperi": "warm", "jakas": "warm",
    "dzinsi": "trousers", "bikses": "trousers", "sorti": "shorts", "kleitas": "dress",
    "peldkostimi": "swim", "treninterpi": "set", "zekes": "socks", "cepures": "hat", "somas": "bag", "cimdi": "gloves",
    "jostas": "belt", "brilles": "glasses", "rotaslietas": "jewellery", "pulksteni": "watch",
}


def kind_of_texts(texts, cat: str | None = None) -> str | None:
    """The kind an item's own words describe, or None when they do not say ("AIR FORCE 1 ´07")."""
    texts = [t for t in texts if t]
    if not texts:
        return None
    t = " " + " ".join(_norm(x) for x in texts) + " "
    for sub, rx in WEAR_RULES:  # "apavu maisiņš" (shoe bag), "Sporta josta" (belt), "Shoe Bag 11l": the accessory word decides
        if KIND.get(sub) in ACCESSORY and re.search(rx, t):
            return KIND[sub]
    c = cat or N.guess_category(" ".join(texts))
    sub, _ = type_and_style(c, texts)
    if sub == "kedas" and c != "shoes":
        return None
    if sub == "kleitas":  # dresses and skirts share a browsing type but are different items
        has_skirt, has_dress = re.search(r"svark|skirt", t), re.search(r"kleit|dress|kombinez|jumpsuit|playsuit", t)
        if has_skirt and not has_dress:
            return "skirt"
    return KIND.get(sub)


def offer_kind(o) -> str | None:
    return kind_of_texts([o.get("title", ""), o.get("url", "")])


_ANCHOR: dict = {}


def anchor_kind(p) -> str | None:
    """Kind of a product from its first (anchor) offer and its name: later offers may be wrong, so they do not count.
    Remembered per product and first offer: matching asks this for thousands of products on every page."""
    if not p.get("offers"):
        return CAT_KIND.get(p.get("cat", ""))
    o = p["offers"][0]
    key = (p.get("id"), o.get("url"), p.get("name"), p.get("cat"))
    if key not in _ANCHOR:
        k = kind_of_texts([o.get("title", ""), o.get("url", ""), p.get("name", "")])
        _ANCHOR[key] = k or CAT_KIND.get(p.get("cat", ""))
    return _ANCHOR[key]


CAT_KIND = {"shoes": "shoes", "hoodie": "warm", "jacket": "warm", "jeans": "trousers"}
_HOOD = re.compile(r"hood|kapuc|kapuci", re.I)
_CREW = re.compile(r"\bcrew ?(neck)?\b|apalo kakl|round neck", re.I)


ACCESSORY = {"socks", "hat", "bag", "gloves", "belt", "glasses", "jewellery", "watch"}


def group_of(k: str | None) -> str | None:
    return None if not k else "shoes" if k == "shoes" else "accessory" if k in ACCESSORY else "clothes"


def kinds_conflict(a: str | None, b: str | None, strong: bool = False) -> bool:
    """Different kinds of item. strong=True (an article number agrees): only shoes vs clothes vs accessories counts, since
    shops name clothing loosely (Weekend calls shorts "bikses" and biker shorts "legingi")."""
    if strong:
        return bool(group_of(a) and group_of(b) and group_of(a) != group_of(b))
    return bool(a and b and a != b)


def hood_conflict(text_a: str, text_b: str) -> bool:
    """A hooded top and a crewneck of one collection are two products ("Hooded Chase Sweat" vs "Chase Sweatshirt" crewneck)."""
    ha, hb = bool(_HOOD.search(text_a or "")), bool(_HOOD.search(text_b or ""))
    ca, cb = bool(_CREW.search(text_a or "")), bool(_CREW.search(text_b or ""))
    return (ha and cb and not hb) or (hb and ca and not ha)


# Collection words that many different garments share ("Chase" hoodie, "Chase" swim shorts, "Club" hoodie, "Club" bag).
COLLECTION = {"chase", "club", "essential", "essentials", "logo", "classic", "basic", "basics", "original", "originals", "monogram",
              "trefoil", "script", "tech", "fleece", "core", "icon", "sport", "sportswear", "small", "big", "mini", "signature",
              "heritage", "graphic", "print", "stripe", "stripes", "tee", "crew", "pullover", "retro", "vintage", "premium", "gym",
              "training", "everyday", "lounge", "plain", "regular", "slim", "oversized", "relaxed", "loose", "boxy", "standard"}


def weak_name(tokens: set, cat: str) -> bool:
    """A clothing name made only of collection words cannot tell one garment from another on its own: it may only match
    when both shops clearly name the same kind of garment."""
    return cat != "shoes" and bool(tokens) and tokens <= COLLECTION


# ----------------------------------------------------------------------------- barcodes
def _gtin_ok(d: str) -> bool:
    body, check = d[:-1], int(d[-1])
    total = sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(reversed(body)))
    return (10 - total % 10) % 10 == check


def gtin(v) -> str | None:
    """One barcode in one form: 12-digit UPC and 14-digit GTIN become 13 digits; wrong check digits are refused."""
    d = re.sub(r"\D", "", str(v or ""))
    if len(d) == 14 and d.startswith("0"):
        d = d[1:]
    if len(d) == 12:
        d = "0" + d
    if len(d) not in (8, 13) or set(d) == {"0"} or not _gtin_ok(d):
        return None
    return d


_GTIN_KEYS = ("gtin", "gtin8", "gtin12", "gtin13", "gtin14", "ean", "ean13", "isbn")
_SKIP_KEYS = {"isRelatedTo", "isSimilarTo", "isAccessoryOrSparePartFor", "isConsumableFor", "itemListElement", "review",
              "aggregateRating", "breadcrumb", "potentialAction", "brand", "manufacturer", "seller"}


def collect_gtins(node, out: set | None = None, depth: int = 0) -> set:
    """Every barcode of one product's structured data: the product, its sizes (hasVariant) and their offers.
    Related and similar products on the page are skipped, so their barcodes never count."""
    out = set() if out is None else out
    if depth > 8:
        return out
    if isinstance(node, list):
        for x in node:
            collect_gtins(x, out, depth + 1)
    elif isinstance(node, dict):
        for k, v in node.items():
            if k in _SKIP_KEYS:
                continue
            if k.lower() in _GTIN_KEYS and isinstance(v, (str, int)):
                g = gtin(v)
                if g:
                    out.add(g)
            elif isinstance(v, (dict, list)):
                collect_gtins(v, out, depth + 1)
    return out


def trusted_eans(p) -> set:
    """Barcodes a product can be matched on: from its first offer, barcode matches and article-number matches only.
    A name-only match may be wrong, so its barcodes are kept on the offer but not used to match other shops."""
    out = set(p.get("eans") or []) if not p.get("offers") else set()
    for i, o in enumerate(p.get("offers", [])):
        if i == 0 or o.get("match") in ("A", "B"):
            out.update(o.get("gtins") or [])
    out.update(e for e in (p.get("feed_eans") or []))
    return out


def refresh_eans(products):
    for p in products:
        if p.get("offers"):
            p["eans"] = sorted(trusted_eans(p) | set(e for e in (p.get("eans") or []) if not any(o.get("gtins") for o in p["offers"])))


def merge_same_ean(products) -> int:
    """One product per item: products that share barcodes (same brand) become one; their shops' offers move to the kept one."""
    by_ean: dict[str, list] = {}
    for p in products:
        if not p.get("offers"):
            continue
        for e in trusted_eans(p):
            by_ean.setdefault(e, []).append(p)
    parent = {id(p): p for p in products}

    def root(p):
        while parent[id(p)] is not p:
            p = parent[id(p)]
        return p

    pairs = {}
    for e, ps in by_ean.items():
        for q in ps[1:]:
            a, b = ps[0], q
            if a is b:
                continue
            key = (min(id(a), id(b)), max(id(a), id(b)))
            pairs.setdefault(key, [a, b, 0])[2] += 1
    for a, b, shared in pairs.values():
        if N.norm_brand(a.get("brand", "")) != N.norm_brand(b.get("brand", "")):
            continue
        need = min(2, len(trusted_eans(a)), len(trusted_eans(b)))
        if shared < need:
            continue
        ra, rb = root(a), root(b)
        if ra is not rb:
            parent[id(rb)] = ra
    groups: dict[int, list] = {}
    for p in products:
        if p.get("offers"):
            groups.setdefault(id(root(p)), []).append(p)
    merged = 0
    for ps in groups.values():
        if len(ps) < 2:
            continue
        ps.sort(key=lambda p: (-len(owners_of(p)), bool(p.get("auto")), -len(p["offers"]), p["id"]))
        keep = ps[0]
        shops = {o["shop"] for o in keep["offers"]}
        for p in ps[1:]:
            for o in p["offers"]:
                if o["shop"] in shops:
                    continue
                shared = sorted(set(o.get("gtins") or []) & trusted_eans(keep))
                o.update(match="A", why=f"Same barcode {shared[0]}" if shared else "Same barcode as another size")
                keep["offers"].append(o)
                shops.add(o["shop"])
            p["offers"] = []
            merged += 1
        keep["eans"] = sorted(trusted_eans(keep))
    return merged


# ----------------------------------------------------------------------------- run report
def snapshot(live, reader=None, actions=None, built="") -> dict:
    """The numbers of one run. "multiOwner" (independent companies) is the honest count of compared products."""
    dist_shops, dist_owners = {}, {}
    tiers = {"A": 0, "B": 0, "N": 0}
    per_shop = {}
    multi_owner = []
    for p in live:
        ns, no = len({o["shop"] for o in p["offers"]}), len(owners_of(p))
        dist_shops[ns] = dist_shops.get(ns, 0) + 1
        dist_owners[no] = dist_owners.get(no, 0) + 1
        if no > 1:
            multi_owner.append(p)
            for o in p["offers"][1:]:
                t = o.get("match", "N")
                tiers[t if t in tiers else "N"] = tiers.get(t if t in tiers else "N", 0) + 1
        for sh in {o["shop"] for o in p["offers"]}:
            d = per_shop.setdefault(sh, {"products": 0, "compared": 0, "withBarcodes": 0})
            d["products"] += 1
            d["compared"] += no > 1
        for o in p["offers"]:
            if o.get("gtins"):
                per_shop.setdefault(o["shop"], {"products": 0, "compared": 0, "withBarcodes": 0})["withBarcodes"] += 1

    def proof(p):  # weakest link of a compared product decides how sure we are
        ts = {o.get("match", "N") for o in p["offers"][1:]}
        return "barcode" if ts <= {"A"} else "article" if ts <= {"A", "B"} else "name"
    conf = {"barcode": 0, "article": 0, "name": 0}
    for p in multi_owner:
        conf[proof(p)] += 1
    rd = {}
    for sh, s in ((reader or {}).get("shops") or {}).items():
        rd[sh] = {k: s.get(k) for k in ("pages", "refreshed", "new", "created", "same_shop", "skipped", "failed", "unreadable", "discovered", "blocked", "late", "moved", "sale") if s.get(k)}
    # The selling point: a woman looking for a dress or trousers finds many of them compared across shops
    focus = {}
    for p in live:
        if p.get("gender") in ("women", "unisex") and p.get("cat") != "shoes" and p.get("sub"):
            d = focus.setdefault(p["sub"], [0, 0])
            d[0] += 1
            d[1] += len(owners_of(p)) > 1
    return {
        "built": built, "products": len(live), "offers": sum(len(p["offers"]) for p in live),
        "women": {k: {"listed": v[0], "compared": v[1]} for k, v in sorted(focus.items(), key=lambda x: -x[1][1])},
        "multiShop": sum(v for k, v in dist_shops.items() if k > 1), "multiOwner": len(multi_owner),
        "owners": {str(k): v for k, v in sorted(dist_owners.items())},
        "proof": conf, "links": tiers,
        "withBarcodes": sum(1 for p in live if p.get("eans")),
        "perShop": dict(sorted(per_shop.items(), key=lambda x: -x[1]["products"])),
        "reader": {"date": (reader or {}).get("date"), "shops": rd},
        "actions": actions or {},
    }


def append_run(snap: dict, keep: int = 400) -> dict | None:
    """Adds this run to data/runs.json and returns the previous run (for "since last run" lines)."""
    path = os.path.join(DATA, "runs.json")
    try:
        runs = json.load(open(path, encoding="utf-8"))
    except Exception:
        runs = []
    prev = runs[-1] if runs else None
    runs.append(snap)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(runs[-keep:], f, ensure_ascii=False, separators=(",", ":"))
    return prev


def print_report(snap: dict, prev: dict | None):
    d = lambda k: f" ({snap[k] - prev[k]:+d})" if prev and k in prev else ""
    print(f"RUN REPORT {snap['built']}")
    print(f"  products {snap['products']}{d('products')}, shop listings {snap['offers']}{d('offers')}")
    print(f"  compared across independent companies: {snap['multiOwner']}{d('multiOwner')} "
          f"(by storefront {snap['multiShop']}); proof: barcode {snap['proof']['barcode']}, article no. {snap['proof']['article']}, name {snap['proof']['name']}")
    print(f"  companies per product: {snap['owners']}; products with barcodes: {snap['withBarcodes']}{d('withBarcodes')}")
    w = snap.get("women", {})
    print("  women's clothing compared / listed: " + ", ".join(f"{k} {v['compared']}/{v['listed']}" for k, v in list(w.items())[:10]))
    for sh, s in snap["perShop"].items():
        r = snap["reader"]["shops"].get(sh, {})
        print(f"  {sh:13} products {s['products']:5} compared {s['compared']:4} barcodes {s['withBarcodes']:5}  read: {r}")
    if snap["actions"]:
        print(f"  cleaning: {snap['actions']}")
