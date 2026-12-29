"""Look at a candidate shop once from GitHub's servers: robots.txt answer, sitemaps, and what a product page carries.
Uses the reader's own identity, pace and robots.txt rules. Prints only; saves nothing."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import reader

TARGETS = json.loads(os.environ["PROBE"])  # [{"base": "...", "sitemaps": ["/sitemap.xml"], "pattern": "regex"}]
for t in TARGETS:
    base = t["base"].rstrip("/")
    print("=" * 20, base)
    P = reader.Polite("probe", {"base": base, "delay": 2})
    if not P.ok:
        continue
    print("crawl-delay:", P.delay, "| robots sitemaps:", (P.rp.site_maps() or [])[:12])
    if t.get("only"):  # just these pages, kept whole
        os.makedirs("samples", exist_ok=True)
        for i, u in enumerate(t["only"]):
            h = P.get(u)
            print("  PAGE", i, u, "allowed" if P.allowed(u) else "NOT ALLOWED", len(h) if isinstance(h, str) else h)
            if isinstance(h, str):
                open(f"samples/{t['save']}-{i}.html", "w").write(f"<!-- {u} -->\n" + h)
        continue
    maps = [m if m.startswith("http") else base + m for m in t.get("sitemaps", [])] or (P.rp.site_maps() or [])[:6]
    pages, seen = [], set()
    while maps and len(seen) < 10 and P.blocks < 2:
        m = maps.pop(0)
        if m in seen:
            continue
        seen.add(m)
        raw = P.get(m)
        if not isinstance(raw, str):
            print("  sitemap", m, "->", raw)
            continue
        locs = [x.replace("&amp;", "&") for x in re.findall(r"<loc>\s*([^<\s]+)", raw)] or re.findall(r"^https?://\S+", raw, re.M)
        print("  sitemap", m, len(locs), locs[:3])
        pat = re.compile(t.get("pattern") or r".")
        pages += [u for u in locs if not re.search(r"\.xml|\.txt", u) and pat.search(u)]
        subs = [u for u in locs if re.search(r"\.xml", u)]
        lv = sorted({x.group(0) for u in locs for x in [re.search(r"/(?:[a-z]{2}[-_/])?(?:lv|LV)(?:[-_/][a-z]{2})?/", u)] if x})
        print("    Latvian sections:", lv[:6])
        subs = [u for u in subs if re.search(t.get("sub", "."), u)]
        maps += subs[:6]
    pages += t.get("pages", [])
    print("  product addresses:", len(pages))
    if t.get("save"):  # keep the address list and a few raw pages as a run artifact, to write the shop's reading rules
        os.makedirs("samples", exist_ok=True)
        open(f"samples/{t['save']}.txt", "w").write("\n".join(pages))
        for i, u in enumerate(pages[len(pages) // 12::max(1, len(pages) // 12)][:12]):
            h = P.get(u)
            if isinstance(h, str):
                open(f"samples/{t['save']}-{i}.html", "w").write(f"<!-- {u} -->\n" + h)
    for u in (pages[len(pages) // 3:][:1] + pages[len(pages) // 2:][:1] + pages[-1:]):
        h = P.get(u)
        print("  PAGE", u, "allowed" if P.allowed(u) else "NOT ALLOWED", type(h).__name__, len(h) if isinstance(h, str) else h)
        if not isinstance(h, str):
            continue
        r = reader.parse_page(h, u, "clothing")
        print("   parsed:", json.dumps({k: (v if k != "sizes" else len(v)) for k, v in (r or {}).items()}, ensure_ascii=False)[:700])
        for b in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', h, re.S)[:5]:
            print("   LD:", re.sub(r"\s+", " ", b)[:260])
        if t.get("grep"):
            print("   grep:", [re.sub(r"\s+", " ", h[max(0, m.start() - 80):m.end() + 160]) for m in list(re.finditer(t["grep"], h))[:4]])
        print("   codes:", sorted(set(re.findall(r'"(?:gtin13|gtin|ean|barcode|sku|mpn|styleNumber)"\s*:\s*"?([^",}]+)', h)))[:12])
