"""Save a few raw pages and the product addresses of candidate shops as a run artifact, to write and test their reading rules."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import reader
OUT = "samples"; os.makedirs(OUT, exist_ok=True)
SHOPS = {
    "liujo": ("https://www.liujo.com", ["/sitemap_index.xml"], r"product", r"/lv/", 60),
    "pinko": ("https://www.pinko.com", ["/sitemap.xml"], r"/en-eu/sitemap_products", r"/en-eu/products/", 10),
    "twinset": ("https://www.twinset.com", ["/sitemap.xml"], r"/en-lv/sitemap_products", r"/en-lv/products/", 12),
    "stevemadden": ("https://stevemadden.eu", ["/sitemap.xml"], r"sitemap_products", r"/products/", 5),
    "armani": ("https://www.armani.com", ["/en-lv/sitemap_index.xml"], r"product", r"/en-lv/", 30),
}
for name, (base, maps, sub, pat, cap) in SHOPS.items():
    P = reader.Polite(name, {"base": base, "delay": 2}); urls, seen = [], set(); maps = [base + m for m in maps]
    while maps and len(seen) < cap and P.blocks < 2:
        m = maps.pop(0)
        if m in seen: continue
        seen.add(m); raw = P.get(m)
        if not isinstance(raw, str): print(name, m, raw); continue
        locs = [x.replace("&amp;", "&") for x in re.findall(r"<loc>\s*([^<\s]+)", raw)]
        maps += [u for u in locs if ".xml" in u and re.search(sub, u)]
        urls += [u for u in locs if ".xml" not in u and re.search(pat, u)]
    urls = sorted(set(urls)); print(name, "sitemaps", len(seen), "addresses", len(urls))
    open(f"{OUT}/{name}.txt", "w").write("\n".join(urls))
    pick = [u for u in urls if not re.search("armani-casa|/$" if name != "armani" else "armani-casa|clubs", u)]
    for i, u in enumerate(pick[len(pick) // 5::max(1, len(pick) // 5)][:4]):
        h = P.get(u); print("  ", u, len(h) if isinstance(h, str) else h)
        if isinstance(h, str): open(f"{OUT}/{name}-{i}.html", "w").write(f"<!-- {u} -->\n" + h)
P = reader.Polite("aboutyou", reader.SHOPS["aboutyou"])
for i, u in enumerate(json.loads(os.environ.get("AY", "[]"))):
    h = P.get(u); print("ay", u, len(h) if isinstance(h, str) else h, bool(isinstance(h, str) and reader.parse_page(h, u, "clothing")))
    if isinstance(h, str): open(f"{OUT}/ay-{i}.html", "w").write(f"<!-- {u} -->\n" + h)
