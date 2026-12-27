"""Shopify-type shops: which markets exist, and does the country list include Latvia (delivery) and in what currency?"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import reader
for base, page in (("https://www.karllagerfeld.com", "/products/b4w30137998-k-studio-autograph-monochrome-shoulder-bag-black-white"),
                   ("https://www.pinko.com", "/products/medium-shoulder-bag-love-bag-puff-maxi-quilt-100038a0f2c50q"),
                   ("https://www.twinset.com", "/en-lv/products/velvet-joggers-242ll2pee-00481"),
                   ("https://stevemadden.eu", "/products/checklist-bootie-black")):
    print("=" * 10, base)
    P = reader.Polite("markets", {"base": base, "delay": 2})
    if not P.ok:
        continue
    x = P.get(base + "/sitemap.xml") or ""
    print("sections:", sorted(set(re.findall(re.escape(base) + r"/([a-z]{2}(?:-[a-z]{2,4})?)/sitemap", x))))
    h = P.get(base + page)
    if not isinstance(h, str):
        print("page:", h); continue
    r = reader.parse_page(h, base + page, "clothing") or {}
    print("page price", r.get("price"), r.get("currency"), "gtins", len(r.get("gtins") or []), "mpn", r.get("mpn"), "|", {k: v for k, v in re.findall(r"Shopify\.(country|currency|locale)\s*=\s*([^;]{1,80})", h)})
    for m in list(re.finditer(r"Latvia|Latvija|Lettonia|hreflang=\"[a-z]{2}-(?:LV|lv)\"", h))[:4]:
        print("  LV:", re.sub(r"\s+", " ", h[max(0, m.start() - 160):m.end() + 160]))
    for path in ("/policies/shipping-policy", "/pages/shipping", "/pages/shipping-returns", "/pages/delivery"):
        s = P.get(base + path)
        if isinstance(s, str):
            t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))
            for m in list(re.finditer(r"Latvia", t))[:2]:
                print("  ", path, "...", t[max(0, m.start() - 250):m.end() + 200])
    if base.endswith("lagerfeld.com") or base.endswith("pinko.com"):  # same page as a visitor who chose Latvia in the shop's own country list
        import urllib.request
        try:
            req = urllib.request.Request(base + page + "?country=LV", headers={"User-Agent": reader.UA})
            hh = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
            q = reader.parse_page(hh, base + page, "clothing") or {}
            print("  ?country=LV:", q.get("price"), q.get("currency"), {k: v for k, v in re.findall(r"Shopify\.(country|currency)\s*=\s*([^;]{1,80})", hh)})
        except Exception as e:
            print("  ?country=LV:", type(e).__name__, e)
