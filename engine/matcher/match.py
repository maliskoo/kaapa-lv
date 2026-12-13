"""
The matching cascade: decides whether two shop listings are THE SAME product
(same model, same colour), and then lines up sizes.

Rule of thumb: an identifier beats a picture, a picture beats a title.

  Tier A  GTIN/EAN equal ............................ exact (model + colour + size)  conf 1.00
  Tier B  brand + style code + colour code equal ..... exact (model + colour)         conf 0.97
  Tier C  brand equal, model numbers equal,
          canonical colour equal, AND the photos are
          near-duplicates with the same colour (ΔE) .. exact (model + colour)         conf 0.85-0.95
  else    shown as "similar", never as "same product"

Every decision keeps its evidence, so the website can explain why two offers
were grouped ("Same EAN", "Same article number CW2288-111", "Photo match 94%").
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np

from . import normalize as N
from .vision import Embedder, compare, load_image


@dataclass
class Offer:
    shop: str
    shop_id: str
    title: str
    brand_raw: str
    color_raw: str
    price: float
    currency: str
    url: str
    image: str | None = None            # path or URL already downloaded to disk
    gtins: dict[str, str] = field(default_factory=dict)   # raw size -> EAN
    mpn: str | None = None
    sizes: dict[str, bool] = field(default_factory=dict)  # raw size -> in stock
    old_price: float | None = None
    # filled by prepare()
    brand: str = ""
    category: str = ""
    color: str | None = None
    color2: str | None = None
    wash: str | None = None
    style: str | None = None
    color_code: str | None = None
    tokens: set[str] = field(default_factory=set)
    sizes_norm: dict[str, bool] = field(default_factory=dict)
    vec: np.ndarray | None = None

    @property
    def key(self) -> str:
        return f"{self.shop}:{self.shop_id}"


def prepare(o: Offer, emb: Embedder | None = None) -> Offer:
    o.brand = N.norm_brand(o.brand_raw)
    o.category = N.guess_category(o.title)
    o.color, o.color2 = N.norm_color(o.color_raw or o.title)
    o.wash = N.wash(o.color_raw) or N.wash(o.title)
    o.style, o.color_code = N.parse_style_code(o.brand, o.mpn, o.title, o.url)
    o.tokens = N.model_tokens(o.title, o.brand)
    o.sizes_norm = {}
    for raw, stock in o.sizes.items():
        s = N.norm_size(raw, o.category)
        if s:
            o.sizes_norm[s] = o.sizes_norm.get(s, False) or stock
    if emb is not None and o.image:
        o.vec = emb.image(load_image(o.image))
    return o


@dataclass
class Decision:
    same: bool
    tier: str
    confidence: float
    evidence: list[str]


def decide(a: Offer, b: Offer, emb: Embedder | None = None) -> Decision:
    ev: list[str] = []

    # ---- Tier A: any shared EAN means identical SKU (EAN is per size+colour)
    shared = set(a.gtins.values()) & set(b.gtins.values())
    if shared:
        return Decision(True, "A", 1.0, [f"Same EAN barcode {sorted(shared)[0]}"])

    # hard vetoes – cheap and save the expensive checks
    if a.brand != b.brand:
        return Decision(False, "-", 0.0, ["Different brand"])
    if a.category != b.category:
        return Decision(False, "-", 0.0, ["Different category"])

    # ---- Tier B: manufacturer style + colour code
    if a.style and b.style:
        if a.style != b.style:
            return Decision(False, "-", 0.0, [f"Different article {a.style} vs {b.style}"])
        if a.color_code and b.color_code:
            if a.color_code == b.color_code:
                return Decision(True, "B", 0.97, [f"Same article number {a.style}-{a.color_code}"])
            return Decision(False, "-", 0.0, [f"Same model, other colourway ({a.color_code} vs {b.color_code})"])
        ev.append(f"Same model code {a.style}")

    # ---- Tier C: attributes must agree before photos are even compared
    na, nb = N.model_numbers(a.tokens), N.model_numbers(b.tokens)
    if na and nb and na != nb:  # "501" vs "511", "90" vs "95"
        return Decision(False, "-", 0.0, [f"Model numbers differ {sorted(na)} vs {sorted(nb)}"])
    if a.color and b.color and a.color != b.color:
        return Decision(False, "-", 0.0, [f"Colour differs ({a.color} vs {b.color})"])
    if a.wash and b.wash and a.wash != b.wash:
        return Decision(False, "-", 0.0, [f"Denim wash differs ({a.wash} vs {b.wash})"])
    # overlap vs the SHORTER title: shops differ in verbosity, not in model words
    ovl = len(a.tokens & b.tokens) / max(1, min(len(a.tokens), len(b.tokens)))
    if ovl < 0.5 and not ev:
        return Decision(False, "-", 0.0, [f"Names too different ({ovl:.0%} overlap)"])
    ev.append(f"Name overlap {ovl:.0%}")

    if emb is None or not (a.image and b.image):
        # without photos, never claim "exact" from text alone
        return Decision(False, "similar", 0.5, ev + ["No photo check possible"])

    vis = compare(load_image(a.image), load_image(b.image), emb, a.vec, b.vec)
    ev.append(f"Photo similarity {vis.cosine:.0%}, colour ΔE {vis.delta_e:.1f}, keypoints {vis.inliers}")
    if not vis.same_color():
        return Decision(False, "similar", 0.4, ev + ["Photo colour differs"])
    if not vis.same_model():
        return Decision(False, "similar", 0.5, ev + ["Photos are not the same model"])
    conf = 0.85 + 0.10 * min(1.0, max(0.0, (vis.cosine - 0.9) / 0.1))
    return Decision(True, "C", round(conf, 2), ev)


# --------------------------------------------------------------------------- clustering
class _UF:
    def __init__(self):
        self.p: dict[str, str] = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


@dataclass
class Product:
    id: str
    brand: str
    title: str
    color: str | None
    category: str
    offers: list[Offer]
    links: list[tuple[str, str, Decision]]

    def best_price(self, size: str | None = None) -> Offer | None:
        pool = [o for o in self.offers if size is None or o.sizes_norm.get(size)]
        return min(pool, key=lambda o: o.price) if pool else None

    def size_grid(self) -> dict[str, dict[str, bool]]:
        """canonical size -> {shop: in stock}. This is what makes 'size' comparable."""
        grid: dict[str, dict[str, bool]] = defaultdict(dict)
        for o in self.offers:
            for s, stock in o.sizes_norm.items():
                grid[s][o.shop] = stock
        return dict(grid)


def blocking_key(o: Offer) -> tuple:
    # only compare offers that could possibly match: same brand + category
    return (o.brand, o.category)


def cluster(offers: list[Offer], emb: Embedder | None = None) -> list[Product]:
    uf = _UF()
    links = []
    blocks: dict[tuple, list[Offer]] = defaultdict(list)
    for o in offers:
        uf.find(o.key)
        blocks[blocking_key(o)].append(o)
    # Tier A also links across blocks (shops sometimes mislabel the brand)
    by_gtin: dict[str, list[Offer]] = defaultdict(list)
    for o in offers:
        for g in o.gtins.values():
            by_gtin[g].append(o)
    for group in by_gtin.values():
        for o in group[1:]:
            if o.shop != group[0].shop:
                uf.union(o.key, group[0].key)
                links.append((group[0].key, o.key, Decision(True, "A", 1.0, ["Same EAN barcode"])))

    for block in blocks.values():
        for i, a in enumerate(block):
            for b in block[i + 1:]:
                if a.shop == b.shop or uf.find(a.key) == uf.find(b.key):
                    continue
                d = decide(a, b, emb)
                if d.same:
                    uf.union(a.key, b.key)
                    links.append((a.key, b.key, d))

    groups: dict[str, list[Offer]] = defaultdict(list)
    for o in offers:
        groups[uf.find(o.key)].append(o)

    products = []
    for root, group in groups.items():
        # a shop may list the same product twice (e.g. sale + regular): keep the cheapest
        per_shop: dict[str, Offer] = {}
        for o in group:
            if o.shop not in per_shop or o.price < per_shop[o.shop].price:
                per_shop[o.shop] = o
        group = sorted(per_shop.values(), key=lambda o: o.price)
        ref = max(group, key=lambda o: len(o.title))
        keys = {o.key for o in group}
        products.append(Product(
            id=root, brand=ref.brand, title=ref.title, color=ref.color, category=ref.category,
            offers=group, links=[l for l in links if l[0] in keys or l[1] in keys]))
    return products
