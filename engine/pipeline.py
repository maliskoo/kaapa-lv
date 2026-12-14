"""
kaapa daily pipeline: free, automated, runs on GitHub Actions (see .github/workflows/daily.yml).

What it does every day:
  1. Downloads product feeds listed in data/feeds.json (public URLs) and in the FEEDS_JSON
     secret (private affiliate feed URLs that contain API keys).
     Accepted formats - the same ones Latvian shops already make:
        salidzini   <products><product>...   (salidzini.lv XML)
        kurpirkt    <root><item>...          (kurpirkt.lv / ceno.lv XML)
        awin        Awin / affiliate CSV
        google      Google Merchant RSS/XML (<rss><channel><item> with g: fields)
  2. Matches each feed row to kaapa products: EAN -> article number -> name + colour.
     Rows that match nothing become new products (clothes and shoes only).
  3. Replaces that shop's offers with the fresh ones (checked today).
  4. Appends today's lowest price per product to data/history.json (only when prices were refreshed).
  5. Optionally (--check-links, weekly) drops offers whose shop page returns 404/410.
  6. Writes feed.xml (RSS of real discounts), sitemap.xml and a shareable page per product in p/.

Run locally:  python engine/pipeline.py [--check-links] [--feed shop=format=url ...]
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import functools
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from html import escape

sys.path.insert(0, os.path.dirname(__file__))
from matcher import normalize as N  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "data")
SITE = "https://kaapa.lv"
TODAY = date.today().isoformat()
UA = {"User-Agent": "kaapa.lv-feedbot/1.0 (+https://kaapa.lv)"}
CLOTHING = re.compile(r"sneaker|trainer|shoe|apav|kurpe|boot|jeans|džins|dzins|denim|jacket|jaka|parka|coat|mētel|hood|džemper|dzemper|sweat|t-shirt|krekl|pants|bikse|clothing|apģērb|apgerb", re.I)


# ----------------------------------------------------------------------------- download + parse
def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def _t(el, *names):
    for n in names:
        x = el.find(n)
        if x is not None and (x.text or "").strip():
            return x.text.strip()
    return ""


def _num(s):
    s = (s or "").replace("EUR", "").replace("€", "").replace(",", ".").strip()
    m = re.search(r"\d+(\.\d+)?", s)
    return float(m.group(0)) if m else None


def parse(raw: bytes, fmt: str) -> list[dict]:
    rows = []
    if fmt in ("salidzini", "kurpirkt", "ceno"):
        root = ET.fromstring(raw)
        for it in list(root.iter("product")) + list(root.iter("item")):
            rows.append(dict(name=_t(it, "name"), url=_t(it, "link"), price=_num(_t(it, "price")),
                             old=_num(_t(it, "old_price", "price_old")), image=_t(it, "image"),
                             brand=_t(it, "manufacturer", "brand"), ean=_t(it, "ean", "gtin"),
                             mpn=_t(it, "mpn", "model"), color=_t(it, "color"),
                             category=_t(it, "category_full", "category"),
                             stock=_t(it, "in_stock", "stock")))
    elif fmt == "google":
        ns = {"g": "http://base.google.com/ns/1.0"}
        root = ET.fromstring(raw)
        for it in root.iter("item"):
            g = lambda k: (it.findtext(f"g:{k}", default="", namespaces=ns) or "").strip()
            sale, price = _num(g("sale_price")), _num(g("price"))
            rows.append(dict(name=_t(it, "title") or g("title"), url=_t(it, "link") or g("link"),
                             price=sale or price, old=price if sale else None, image=g("image_link"),
                             brand=g("brand"), ean=g("gtin"), mpn=g("mpn"), color=g("color"),
                             category=g("product_type") or g("google_product_category"),
                             stock=g("availability")))
    else:  # awin / generic CSV
        text = raw.decode("utf-8-sig", errors="replace")
        for r in csv.DictReader(io.StringIO(text)):
            k = lambda *ns: next((r[n] for n in ns if r.get(n)), "")
            rows.append(dict(name=k("product_name", "name", "title"), url=k("aw_deep_link", "merchant_deep_link", "link", "url"),
                             price=_num(k("search_price", "price", "store_price")), old=_num(k("rrp_price", "product_price_old", "old_price")),
                             image=k("merchant_image_url", "aw_image_url", "image"), brand=k("brand_name", "brand"),
                             ean=k("ean", "product_GTIN", "gtin"), mpn=k("mpn", "model_number"), color=k("colour", "color"),
                             category=k("merchant_category", "category_name", "category"), stock=k("in_stock", "stock_status")))
    return [r for r in rows if r["name"] and r["url"].startswith("http") and r["price"]]


# ----------------------------------------------------------------------------- matching
GENERIC = {"hoodie", "hooded", "hood", "hoody", "sweat", "sweatshirt", "jacket", "jeans", "shoes", "shoe", "sneaker", "sneakers",
           "trainers", "mens", "men", "womens", "women", "unisex", "the", "and", "with"}
SYNONYM = {"ox": "low", "high": "hi"}


@functools.lru_cache(maxsize=200_000)
def tokens(s):
    """Model words only: garment words are dropped (category is checked separately), synonyms unified."""
    out = set()
    for w in re.findall(r"[a-z0-9]+", N.norm_text(s)):
        w = SYNONYM.get(w, w)
        if len(w) > 1 and w not in GENERIC:
            out.add(w)
    return out


# Words that turn a model into a different product (variant, kids size, material edition).
VARIANT = {"beta", "lv8", "se", "prm", "premium", "prem", "lx", "mid", "high", "hi", "low", "gtx", "gore", "tex", "goretex", "flyease",
           "next", "nature", "nn", "crsnt", "shadow", "platform", "bold", "stack", "indoor", "pro", "wtr", "gs", "ps", "td", "kids",
           "kid", "junior", "jr", "plus", "lift", "move", "wide", "vintage", "deluxe", "dlx", "tech", "utility", "react", "sp", "lo",
           "mule", "slip", "boot", "winter", "ess", "trnd", "velvet", "ltr", "leather", "suede", "fleece", "crsnt", "jacquard", "knit",
           "parka", "vest", "gilet", "short", "shorts", "pant", "pants", "tee", "shirt", "polo", "zip", "crew", "baby", "toddler", "bungee","rugged","lugged","cord","sniega","ziemas","zabaki","siltinati"}


KIDS_MARK = re.compile(r"(?<![A-Za-z0-9])(J|C|I|EL|CF|K|W|M)(?![A-Za-z0-9])")


def url_words(url):
    """Words of the last part of a product URL, without article codes ('campus-00s-beta-js3790-10-cnf' -> campus 00s beta)."""
    slug = re.sub(r"[?#].*$", "", url or "").rstrip("/").split("/")[-1]
    return " ".join(w for w in re.split(r"[-_.]", slug) if w and not re.search(r"\d.*[a-z]|[a-z].*\d", w) or w in ("00s", "1906"))


def variant_conflict(product_name, row_name, url=""):
    """True when the shop's name or page address shows a variant the kaapa product is not:
    'Campus 00s BETA', kids sizes ('Campus 00s J', 'GS'), editions ('LTR', 'SE')."""
    pt = tokens(product_name)
    rt = tokens(row_name) | tokens(url_words(url))
    if (rt - pt) & VARIANT:
        return True
    return bool(KIDS_MARK.search(row_name or "")) and not KIDS_MARK.search(product_name)


def match(row, products):
    """Returns (product, tier, why) or (None, ...). EAN > article number > name + colour."""
    brand = N.norm_brand(row["brand"]) if row["brand"] else None
    blob = f'{row["name"]} {row["mpn"]} {row["url"]}'.upper()
    kind = N.guess_category(f'{row["name"]} {row.get("url", "")}')
    for p in products:
        if row["ean"] and row["ean"] in p.get("eans", []):
            return p, "A", f'Same EAN barcode {row["ean"]}'
    for p in products:
        code = (p.get("code") or "").upper()
        if brand and N.norm_brand(p["brand"]) != brand or not N.same_kind(kind, p.get("cat", "")):
            continue
        if code and len(code) >= 5 and (code in blob or code.replace("-", "_") in blob or code.replace("-", "") in blob.replace("-", "")):
            return p, "B", f"Article number {p['code']} in the shop's product data"
    rc, rc2 = N.norm_color(row["color"] or row["name"])
    if row["color"] and not rc2:
        rc2 = N.norm_color(row["name"])[1] if N.norm_color(row["name"])[0] == rc else None
    rt = tokens(row["name"])
    for p in products:
        if brand and N.norm_brand(p["brand"]) != brand or not N.same_kind(kind, p.get("cat", "")):
            continue
        pt = tokens(p["name"])
        nums_p, nums_r = N.model_numbers(pt), N.model_numbers(rt)
        if nums_p and nums_r and not nums_p <= nums_r:
            continue
        if not pt or len(pt & rt) / len(pt) < 1:
            continue
        if variant_conflict(p["name"], row["name"], row.get("url", "")):
            continue
        pc, pc2 = N.norm_color(p["color"])
        if pc and rc and pc == rc and pc2 == rc2:  # both colours must agree: white != white/black
            return p, "N", "Model name and colour match"
    return None, None, None


def new_product(row, shop):
    brand = row["brand"] or row["name"].split()[0]
    color, _ = N.norm_color(row["color"] or row["name"])
    cat = N.guess_category(row["name"] + " " + row["category"])
    model = re.sub(re.escape(brand), "", row["name"], flags=re.I).strip(" -·") or row["name"]
    pid = re.sub(r"[^a-z0-9]+", "-", N.norm_text(f"{brand} {model}"))[:48].strip("-") + "-" + shop[:2]
    hexes = {"white": ["#f4f3ef", "#e8e6e0", "#d6d3cc"], "black": ["#1f1f21", "#2b2b2e", "#9a9a9a"], "navy": ["#24305a", "#1b2540", "#e9e6df"],
             "blue": ["#5e7fae", "#4f6f9c", "#c99a3c"], "grey": ["#8d8d92", "#7d7d82", "#e9e6df"], "green": ["#4f6a45", "#43593a", "#e9e6df"],
             "beige": ["#c8b79a", "#b9a787", "#3a3a3a"], "red": ["#a3242f", "#8d1f29", "#e9e6df"], "brown": ["#6b4a33", "#5a3e2b", "#e9e6df"]}
    return dict(id=pid, fam=pid, brand=brand, name=model,
                cat=cat if cat in ("shoes", "jeans", "jacket", "hoodie") else "hoodie", color=color or "multi",
                hex=hexes.get(color or "", ["#9a9a9a", "#7d7d82", "#e9e6df"]), code=row["mpn"] or "", eans=[row["ean"]] if row["ean"] else [], offers=[])


def apply_feed(products, shop, rows):
    fresh = {}
    added = 0
    for r in rows:
        if not CLOTHING.search(f'{r["name"]} {r["category"]}'):
            continue
        p, tier, why = match(r, products)
        if p is None:
            p = new_product(r, shop)
            if any(x["id"] == p["id"] for x in products):
                continue
            products.append(p)
            added += 1
            tier, why = "A" if r["ean"] else "N", "Listed by the shop's own feed"
        if r["ean"]:
            p.setdefault("eans", [])
            if r["ean"] not in p["eans"]:
                p["eans"].append(r["ean"])
        o = dict(shop=shop, title=r["name"], price=round(r["price"], 2), ref=r["old"] if r["old"] and r["old"] > r["price"] else None,
                 refType="was" if r["old"] else None, url=r["url"], checked=TODAY, how="feed", match=tier, why=why)
        if p["id"] not in fresh or o["price"] < fresh[p["id"]]["price"]:
            fresh[p["id"]] = o
    for p in products:
        p["offers"] = [o for o in p["offers"] if o["shop"] != shop]
        if p["id"] in fresh:
            p["offers"].append(fresh[p["id"]])
    return len(fresh), added


# ----------------------------------------------------------------------------- link check
def check_links(products):
    gone = 0
    for p in products:
        keep = []
        for o in p["offers"]:
            try:
                req = urllib.request.Request(o["url"], method="HEAD", headers=UA)
                urllib.request.urlopen(req, timeout=20)
                keep.append(o)
            except urllib.error.HTTPError as e:
                if e.code in (404, 410):
                    gone += 1
                else:
                    keep.append(o)  # 403/429 = shop blocks bots; not proof the item is gone
            except Exception:
                keep.append(o)
        p["offers"] = keep
    return gone


# ----------------------------------------------------------------------------- outputs
SHOPNAMES = {}


CAT_LV = {"shoes": "Apavi", "jeans": "Džinsi", "jacket": "Jakas", "hoodie": "Džemperi", "apparel": "Citi"}
COLOUR_LV = {"white": "balta", "black": "melna", "grey": "pelēka", "navy": "tumši zila", "blue": "zila", "green": "zaļa", "beige": "bēša",
             "red": "sarkana", "brown": "brūna", "pink": "rozā", "yellow": "dzeltena", "orange": "oranža", "purple": "violeta", "multi": "daudzkrāsaina"}


def colour_lv(c):
    return " / ".join(COLOUR_LV.get(x.strip().lower(), x.strip()) for x in str(c or "").split("/"))


def eur(v):
    return f"€{v:.2f}".replace(".", ",")


def write_pages(products, updated):
    """One real page per product: readable content + schema.org Product/AggregateOffer for search engines."""
    os.makedirs(os.path.join(ROOT, "p"), exist_ok=True)
    try:
        for s_ in json.load(open(os.path.join(DATA, "shops.json"), encoding="utf-8"))["shops"]:
            SHOPNAMES[s_["id"]] = s_["name"]
    except Exception:
        pass
    live = [p for p in products if p["offers"]]
    keep = {f'{p["id"]}.html' for p in live}
    for f in os.listdir(os.path.join(ROOT, "p")):
        if f.endswith(".html") and f not in keep:
            os.remove(os.path.join(ROOT, "p", f))
    for p in live:
        offs = sorted(p["offers"], key=lambda o: o["price"])
        lo, hi = offs[0]["price"], offs[-1]["price"]
        img = p.get("image") or next((o.get("image") for o in offs if o.get("image")), "")
        cl = colour_lv(p["color"])
        nshops = f'{len(offs)} {"veikalā" if len(offs) % 10 == 1 and len(offs) % 100 != 11 else "veikalos"}'
        title = f'{p["brand"]} {p["name"]} ({cl}): cenas no {eur(lo)}'
        desc = f'{p["brand"]} {p["name"]}, krāsa {cl}, {nshops} Latvijā, no {eur(lo)}. Cenas pārbaudītas {updated}.'
        ld = {"@context": "https://schema.org", "@type": "Product", "name": f'{p["brand"]} {p["name"]}', "brand": {"@type": "Brand", "name": p["brand"]},
              "color": p["color"], "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": f"{lo:.2f}", "highPrice": f"{hi:.2f}",
                                              "offerCount": len(offs), "offers": [{"@type": "Offer", "price": f'{o["price"]:.2f}', "priceCurrency": "EUR", "url": o["url"],
                                                                                    "seller": {"@type": "Organization", "name": SHOPNAMES.get(o["shop"], o["shop"])}} for o in offs]}}
        if p.get("code"):
            ld["mpn"] = p["code"]
        if img:
            ld["image"] = img
        if p.get("eans"):
            ld["gtin13"] = p["eans"][0]
        rows = "".join(f'<tr><td>{escape(SHOPNAMES.get(o["shop"], o["shop"]))}</td><td><b>{eur(o["price"])}</b></td><td>{escape(o.get("checked") or "")}</td>'
                       f'<td><a href="{escape(o["url"])}" rel="nofollow sponsored noopener" target="_blank">Uz veikalu</a></td></tr>' for o in offs)
        html = f"""<!DOCTYPE html><html lang="lv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | kaapa</title><meta name="description" content="{escape(desc)}">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{SITE}/p/{p['id']}.html">
{f'<meta property="og:image" content="{escape(img)}">' if img else ''}<link rel="canonical" href="{SITE}/p/{p['id']}.html"><link rel="icon" href="../favicon.svg" type="image/svg+xml">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>body{{margin:0;font:16px/1.5 system-ui,sans-serif;color:#16110f;background:#fff}}header{{background:#9e1b32;color:#fff;padding:14px 20px}}header a{{display:inline-block;line-height:0}}header img{{height:26px;width:auto}}
main{{max-width:860px;margin:0 auto;padding:20px}}h1{{font-size:28px;line-height:1.15;margin:8px 0}}img{{max-width:100%;max-height:340px;display:block;margin:10px 0;object-fit:contain}}
table{{width:100%;border-collapse:collapse;margin:16px 0}}td{{padding:10px 6px;border-top:1px solid #e8e2df}}td a{{color:#9e1b32;font-weight:700}}.cta{{display:inline-block;background:#9e1b32;color:#fff;padding:12px 18px;border-radius:10px;text-decoration:none;font-weight:700}}p{{color:#6b625f}}</style></head>
<body><header><a href="../"><img src="../logo-white.svg" alt="kaapa" width="111" height="28"></a></header><main><p>{escape(p["brand"])}, {CAT_LV.get(p["cat"], p["cat"])}</p><h1>{escape(p["brand"] + " " + p["name"])} ({escape(cl)})</h1>
{f'<img src="{escape(img)}" alt="{escape(p["brand"] + " " + p["name"])}" referrerpolicy="no-referrer">' if img else ''}
<p><b style="color:#9e1b32;font-size:22px">no {eur(lo)}</b> {nshops}{f", artikula nr. {escape(p['code'])}" if p.get("code") else ""}</p>
<table>{rows}</table><a class="cta" href="../#p-{p['id']}">Salīdzināt ar atlaižu kodiem un piegādi kaapa</a>
<p>Cenas nolasām no veikalu Latvijas mājaslapām, un tās var mainīties jebkurā brīdī. Noteicošā ir cena veikalā norēķinu brīdī.</p></main></body></html>"""
        with open(os.path.join(ROOT, "p", f'{p["id"]}.html'), "w", encoding="utf-8") as f:
            f.write(html)
    urls = [f"{SITE}/", f"{SITE}/en.html", f"{SITE}/about.html"] + [f'{SITE}/p/{p["id"]}.html' for p in live]
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        f.writelines(f"<url><loc>{u}</loc><lastmod>{updated}</lastmod></url>\n" for u in urls)
        f.write("</urlset>\n")
    deals = []
    for p in live:
        for o in p["offers"]:
            if o.get("ref") and o["price"] < o["ref"]:
                deals.append((1 - o["price"] / o["ref"], p, o))
    deals.sort(key=lambda x: -x[0])
    items = "".join(f"""<item><title>{escape(f'-{round(d*100)}% {p["brand"]} {p["name"]} ({colour_lv(p["color"])}) {eur(o["price"])}')}</title>
<link>{SITE}/p/{p['id']}.html</link><guid isPermaLink="false">{p['id']}-{o['shop']}-{o['price']}</guid>
<description>{escape(f'{eur(o["price"])} iepriekš {eur(o["ref"])}, {SHOPNAMES.get(o["shop"], o["shop"])}')}</description></item>\n""" for d, p, o in deals[:40])
    with open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8") as f:
        f.write(f"""<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>kaapa.lv īstas atlaides</title><link>{SITE}/</link>
<description>Apģērbu un apavu cenas zem veikala paša atsauces cenas, atjauno katru dienu.</description><lastBuildDate>{updated}</lastBuildDate>\n{items}</channel></rss>\n""")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-links", action="store_true")
    ap.add_argument("--feed", action="append", default=[], help="shop=format=url")
    a = ap.parse_args(argv)
    pj = json.load(open(os.path.join(DATA, "products.json"), encoding="utf-8"))
    products = pj["products"]
    hist = json.load(open(os.path.join(DATA, "history.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "history.json")) else {}

    feeds = []
    fj = os.path.join(DATA, "feeds.json")
    if os.path.exists(fj):
        feeds += json.load(open(fj, encoding="utf-8")).get("feeds", [])
    if os.environ.get("FEEDS_JSON"):
        feeds += json.loads(os.environ["FEEDS_JSON"])
    for f in a.feed:
        shop, fmt, url = f.split("=", 2)
        feeds.append(dict(shop=shop, format=fmt, url=url))

    refreshed = set()
    for f in feeds:
        if not f.get("url"):
            continue
        try:
            raw = fetch(f["url"]) if f["url"].startswith("http") else open(f["url"], "rb").read()
            rows = parse(raw, f.get("format", "awin"))
            n, added = apply_feed(products, f["shop"], rows)
            refreshed.add(f["shop"])
            print(f'{f["shop"]}: {len(rows)} rows, {n} offers, {added} new products')
        except Exception as e:  # one broken feed must not stop the others
            print(f'{f["shop"]}: feed failed: {e}', file=sys.stderr)

    if a.check_links:
        print(f"link check: {check_links(products)} offers removed (page gone)")

    if refreshed:
        pj["updated"] = TODAY
        pj["source"] = "feeds"
    if refreshed or any(o.get("checked") == TODAY for p in products for o in p["offers"]):
        for p in products:
            fresh = [o["price"] for o in p["offers"] if o.get("checked") == TODAY]
            if fresh:
                s = hist.setdefault(p["id"], [])
                if s and s[-1][0] == TODAY:
                    s[-1][1] = min(fresh)
                else:
                    s.append([TODAY, min(fresh)])
    pj["products"] = products
    live = {p["id"] for p in products}
    hist = {k: v[-180:] for k, v in hist.items() if k in live}  # half a year per product is enough for "30-day" and trends
    with open(os.path.join(DATA, "products.json"), "w", encoding="utf-8") as f:
        json.dump(pj, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(DATA, "history.json"), "w", encoding="utf-8") as f:
        json.dump(hist, f, ensure_ascii=False, separators=(",", ":"))
    write_pages(products, pj["updated"])
    print(f'{sum(1 for p in products if p["offers"])} products live, feeds refreshed: {sorted(refreshed) or "none"}')


if __name__ == "__main__":
    main()
