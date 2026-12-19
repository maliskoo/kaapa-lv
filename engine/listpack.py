"""Compact form of data/list.json and data/delta.json (format k=2).

The browser downloads the product list on every first visit, so it is packed:
repeated words (brands, categories, shops, colours, sizes, photo addresses) are stored once in tables
and each product is a short array that points into them. pack() and unpack() are exact inverses
for the slim products that pipeline.write_lists produces; index.html has the same unpack in JavaScript.

Product row:  [id, fam, brand, name, cat, sub, style, gender, color, hex, code, imgBase, imgRest, t, v, offers]
  fam   a number when the id starts with it (the length), otherwise the text
  table fields (brand, cat, sub, style, gender, color, hex, imgBase, v) are table positions, -1 when missing
  text fields (name, code, imgRest, t) are "" when missing
Offer row:    [shop, price, ref, refType, sizes, inStock]
  ref: number or null; refType: table position or -1; inStock: 2 true, 1 false, 0 missing
  sizes: "" or comma-separated size-table positions in base 36, "-" in front when that size is sold out
"""

TABLES = ("brand", "cat", "sub", "style", "gender", "color", "hex", "img", "v", "shop", "refType", "size")


class _T:
    def __init__(self):
        self.items, self.pos = [], {}

    def __call__(self, x):
        if x in (None, ""):
            return -1
        k = self.pos.get(x)
        if k is None:
            k = self.pos[x] = len(self.items)
            self.items.append(x)
        return k


def _b36(n):
    s = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = ""
    while True:
        n, r = divmod(n, 36)
        out = s[r] + out
        if not n:
            return out


def _split_img(u):
    if not u:
        return None, ""
    i = u.rfind("/")
    return (u[:i + 1], u[i + 1:]) if i > 0 else (None, u)


def pack(products, **head):
    T = {k: _T() for k in TABLES}
    rows = []
    for p in products:
        fam = p.get("fam", "")
        famv = len(fam) if fam and p["id"].startswith(fam) else fam
        base, rest = _split_img(p.get("image"))
        offers = []
        for o in p.get("offers", []):
            sz = o.get("sizes") or {}
            szs = ",".join(("" if ok else "-") + _b36(T["size"](k)) for k, ok in sz.items())
            st = o.get("inStock")
            offers.append([T["shop"](o.get("shop")), o.get("price"), o.get("ref"), T["refType"](o.get("refType")), szs,
                           0 if st is None else (2 if st else 1)])
        rows.append([p["id"], famv, T["brand"](p.get("brand")), p.get("name", ""), T["cat"](p.get("cat")), T["sub"](p.get("sub")),
                     T["style"](p.get("style")), T["gender"](p.get("gender")), T["color"](p.get("color")),
                     T["hex"](",".join(p["hex"]) if p.get("hex") else None), p.get("code", ""), T["img"](base), rest,
                     p.get("t", ""), T["v"](p.get("v")), offers])
    out = dict(head)
    out.update(k=2, D={k: T[k].items for k in TABLES}, P=rows)
    return out


def unpack(d):
    """Back to the plain list of slim products (also accepts the old plain format)."""
    if d.get("k") != 2:
        return d.get("products", [])
    D = d["D"]
    g = lambda t, i: D[t][i] if i is not None and i >= 0 else None
    out = []
    for r in d["P"]:
        pid, famv = r[0], r[1]
        p = {"id": pid, "fam": pid[:famv] if isinstance(famv, int) else famv}
        for key, t, i in (("brand", "brand", 2), ("cat", "cat", 4), ("sub", "sub", 5), ("style", "style", 6),
                          ("gender", "gender", 7), ("color", "color", 8)):
            v = g(t, r[i])
            if v is not None:
                p[key] = v
        if r[3]:
            p["name"] = r[3]
        h = g("hex", r[9])
        if h:
            p["hex"] = h.split(",")
        if r[10]:
            p["code"] = r[10]
        base = g("img", r[11])
        if base or r[12]:
            p["image"] = (base or "") + r[12]
        offers = []
        for o in r[15]:
            q = {"shop": g("shop", o[0])}
            if o[1] is not None:
                q["price"] = o[1]
            if o[2] is not None:
                q["ref"] = o[2]
            rt = g("refType", o[3])
            if rt:
                q["refType"] = rt
            if o[4]:
                q["sizes"] = {D["size"][int(x.lstrip("-"), 36)]: not x.startswith("-") for x in o[4].split(",")}
            if o[5]:
                q["inStock"] = o[5] == 2
            offers.append(q)
        p["offers"] = offers
        if r[13]:
            p["t"] = r[13]
        v = g("v", r[14])
        if v:
            p["v"] = v
        if not p["fam"]:
            del p["fam"]
        out.append(p)
    return out
