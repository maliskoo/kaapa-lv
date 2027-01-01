"""
kaapa price reader: reads public product pages of Latvian shops once a day, politely.

Rules it always follows
  * robots.txt of every shop is checked before each request; disallowed pages are never read
  * at least 3 seconds between requests to the same shop (more if the shop's crawl-delay asks)
  * identifies itself as "kaapa.lv price reader" with a link to https://kaapa.lv/bot.html
  * stops reading a shop for the day after it answers 403/429 twice (= the shop does not want it)
  * reads only what a visitor sees: name, price, availability, sizes, product photo address

How it finds products
  * refreshes offers already on kaapa, oldest-checked first (about 60% of the day's pages)
  * discovers more products from the shops' own sitemaps (or, for Zalando, which publishes none,
    its allowed search pages): first pages for kaapa's hand-picked models, then any page of a
    followed brand (catalog.BRANDS)
  * a page that matches no kaapa product becomes a new kaapa product (catalog.make_product) when
    brand, category, colour, price and photo are all clear; the same model from other shops then
    joins it by barcode, article number or name + colour
  * remembers pages it could not use, so they are not re-read for 30 days

Each run reads at most MAX_PAGES pages per shop; coverage grows day by day.
Run: python engine/reader.py [--shops ballzy,aio] [--max 120]
"""
from __future__ import annotations

import argparse
import gzip
import glob
import json
import os
import random
import re
import sys
import threading
import time
import urllib.error
import urllib.request
import urllib.robotparser
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import date, timedelta
from html import unescape

sys.path.insert(0, os.path.dirname(__file__))
from matcher import normalize as N  # noqa: E402
from pipeline import match, variant_conflict, family_only, GENERIC  # noqa: E402
import store  # noqa: E402
from catalog import make_product, url_has_brand, model_name, canon_brand, category, slug, family, HEX  # noqa: E402
import quality as Q  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "data")
TODAY = date.today().isoformat()
UA = "Mozilla/5.0 (compatible; kaapa.lv price reader/1.0; +https://kaapa.lv/bot.html)"
ROBOTS_UA = "kaapa"
MAX_PAGES = 1000   # pages per shop per run; with 2 s between pages this fits the 38-minute shop budget
MIN_DELAY = 2.0   # seconds between requests to one shop; a crawl-delay in its robots.txt always wins
# Seconds per shop per run. All shops in one job (the old way): 38 minutes, side by side. One job per shop (the workflow's
# "read" jobs): READ_MINUTES, up to about 5 hours, at the same pace per shop, so far more pages a day with no more load per minute.
SHOP_BUDGET = int(float(os.environ.get("READ_MINUTES", "38")) * 60)
OUT = None  # --out: write this run's results to a file instead of products.json (one job per shop; --apply merges them)
SALE_SAMPLE, SALE_MOVED, SALE_SHARE = 40, .2, .9   # shop-wide sale: pages tried first, share of prices that moved, share of the run then spent on re-reading
REFRESH_SHARE = 0.45   # share of the day's pages for re-checking known offers; the rest finds new products
STALE_DAYS = 30        # an offer not seen for this long is removed
MAX_PRODUCTS = float("inf")   # no cap on the automatic catalogue (was 6000, then 10000); watch data/products.json size

SHOPS = {
    "ballzy":   dict(base="https://ballzy.eu", sitemaps=["https://ballzy.eu/en/pub/media/sitemap/en_sitemap.xml"], all_pages=True,
                     product=r"^https://ballzy\.eu/en/(product/)?[a-z0-9-]+-cnf(\.html)?$", render="static"),
    "aboutyou": dict(refresh=0.3, base="https://www.aboutyou.lv", sitemaps=["https://www.aboutyou.lv/sitemap/lv/sitemap-index.xml"],
                     product=r"^https://www\.aboutyou\.lv/p/[^?#]+-\d+$", render="browser"),   # plain pages lack the Product data for robots (all 434 refreshes failed on 15 Dec)
    # Bestseller's own Latvian shops (ONLY, VERO MODA, JACK & JONES): the style number is in the address,
    # every size's barcode in the page; the same items Weekend (style numbers), About You and Modivo (barcodes) sell
    "only":       dict(base="https://www.only.com", sitemaps=["https://www.only.com/feeds/lv-lv/sitemap_index.xml"],
                       product=r"^https://www\.only\.com/lv-lv/product/\d{8}_[0-9_]+/[a-z0-9-]+$", render="auto", all_pages=True),
    "veromoda":   dict(base="https://www.veromoda.com", sitemaps=["https://www.veromoda.com/feeds/lv-lv/sitemap_index.xml"],
                       product=r"^https://www\.veromoda\.com/lv-lv/product/\d{8}_[0-9_]+/[a-z0-9-]+$", render="auto", all_pages=True),
    "onlyandsons": dict(base="https://www.onlyandsons.com", sitemaps=["https://www.onlyandsons.com/feeds/lv-lv/sitemap_index.xml"],
                        product=r"^https://www\.onlyandsons\.com/lv-lv/product/\d{8}_[0-9_]+/[a-z0-9-]+$", render="auto", all_pages=True),
    "selected":   dict(base="https://www.selected.com", sitemaps=["https://www.selected.com/en-lv/sitemap/pdp"],
                       product=r"^https://www\.selected\.com/en-lv/p/[a-z0-9-]+/\d{8}_[A-Za-z0-9]+(?:_\d+)?$", render="auto", all_pages=True),
    "jackjones":  dict(base="https://www.jackjones.com", sitemaps=["https://www.jackjones.com/feeds/lv-lv/sitemap_index.xml"],
                       product=r"^https://www\.jackjones\.com/lv-lv/product/\d{8}_[0-9_]+/[a-z0-9-]+$", render="auto", all_pages=True),
    # PVH's own Latvian shops: style + colour code in the address and the data, each size's barcode as the offer's sku
    "tommy":      dict(base="https://lv.tommy.com", sitemaps=["https://lv.tommy.com/sitemap_3_Product_en.xml"],
                       product=r"^https://lv\.tommy\.com/[a-z0-9-]+-[a-z0-9]{10,16}$", render="auto", all_pages=True),
    "calvinklein": dict(base="https://www.calvinklein.lv", sitemaps=["https://www.calvinklein.lv/sitemap_3_Product_en.xml"],
                        product=r"^https://www\.calvinklein\.lv/[a-z0-9-]+-[a-z0-9]{10,16}$", render="auto", all_pages=True),
    # Levi's own Latvian shop (English): the style + colour number at the end of the address ("/p/A34100168")
    "levis":      dict(base="https://www.levi.com", sitemaps=["https://www.levi.com/LV/en/sitemap.xml"],
                       product=r"^https://www\.levi\.com/LV/en/[^?#]+/p/[A-Z0-9]{6,12}$", render="auto", all_pages=True),
    # GUESS Latvia (English section): the style number (mpn) and colour in the page, the style-colour code in the address
    "guess":      dict(base="https://www.guess.com", sitemaps=["https://www.guess.com/sitemap-products_en-lv_1.xml"],
                       product=r"^https://www\.guess\.com/en-lv/[^?#]+/[A-Z0-9]{6,14}-[A-Z0-9]{2,6}\.html$", render="auto", all_pages=True),
    # PUMA's own Latvian shop (English section): style number in the address, colour code in the image, one barcode per colour
    "puma":     dict(base="https://eu.puma.com", sitemaps=["https://eu.puma.com/sitemaps/urls/lv/sitemap_index.xml"],
                     product=r"^https://eu\.puma\.com/lv/en/pd/[^/?#]+/\d{6}$", render="auto", all_pages=True),
    # Geox's own shop for Latvia (English section, EUR prices, LV delivery): style + material + colour code ("D16LQA00081C0013")
    # as mpn in the JSON-LD and at the end of the address; no barcodes. Its sitemap holds only ~160 of the products, so the
    # category pages (52 products a page, ?page=N) are read; the same items Eapavi and Modivo list as "D16LQA 00081 C0013"
    "geox":     dict(base="https://www.geox.com", home="https://www.geox.com/en-LV/", render="static",
                     sitemaps=["https://www.geox.com/en-LV/sitemap_0-product.xml"],
                     listing=r"^/en-LV/(woman|man|girl|boy|kids)/[a-z_]+/([a-z_-]+/)?$", page_fmt="?page={n}",
                     link_rx=r'href="(/en-LV/[a-z0-9_-]+-[A-Z0-9]{16}\.html)"',
                     product=r"^https://www\.geox\.com/en-LV/[a-z0-9_-]+-[A-Z0-9]{16}\.html$"),
    # Tamaris' own shop for Latvia (tamaris.com/en-LV, EUR, LV prices and delivery): ~3,300 shoes in its Latvian product sitemap,
    # one address per style + season + colour ("/1-25358-45-341.html"), every size's barcode in the page. Eapavi and About You
    # list the same barcodes, Weekend the same code. Bags, jewellery and clothing (other code forms) are not read yet.
    "tamaris":  dict(base="https://tamaris.com", sitemaps=["https://tamaris.com/en-ES/sitemap-products_sitemap_tamaris_en_LV.xml"],
                     render="static", all_pages=True, product=r"^https://tamaris\.com/en-LV/[a-z0-9%_-]+/\d-\d{5}-\d{2}-\d{3}\.html$"),
    # Liu Jo's own shop for Latvia (EUR, LV prices): one address per size ("...-TF6082MS63L22222XS.html"); one of them is read
    # per style and colour ("key"). No barcodes; the code is the one Modivo and Eapavi print ("TF6082 MS63L")
    "liujo":    dict(never=r"cart", base="https://www.liujo.com", sitemaps=["https://www.liujo.com/sitemap_index.xml"], render="static", all_pages=True,
                     product=r"^https://www\.liujo\.com/lv/[^/?#]+-[A-Z0-9]{16}(?:T\.U\.|[A-Z0-9]{1,3})\.html$", key=r"-([A-Z0-9]{16})(?:T\.U\.|[A-Z0-9]{1,3})\.html$"),
    # Pinko (Shopify): Latvia belongs to its /en-eu/ market (hreflang en-LV); barcodes per size in the page's product data
    "pinko":    dict(base="https://www.pinko.com", sitemaps=["https://www.pinko.com/sitemap.xml"], render="static", all_pages=True, sub=r"/en-eu/",
                     product=r"^https://www\.pinko\.com/en-eu/products/[a-z0-9-]+$"),
    # Steve Madden's EU shop (one EUR price list, delivers to Latvia); barcodes per size
    "stevemadden": dict(base="https://stevemadden.eu", sitemaps=["https://stevemadden.eu/sitemap.xml"], render="static", all_pages=True,
                        product=r"^https://stevemadden\.eu/products/[a-z0-9-]+$"),
    # s.Oliver Group's EU shop (soliver.eu: EUR prices with VAT, delivers to Latvia, terms page lists it): s.Oliver, BLACK LABEL,
    # QS, comma, Liebeskind. JSON-LD gives the style + colour code ("2170500.4061"); the size barcodes, stock and prices sit in
    # the page's Nuxt data (one variant per size, "2170500.4061.36"); About You lists the same barcodes (4099...).
    "soliver":  dict(base="https://www.soliver.eu", sitemaps=["https://www.soliver.eu/sitemap-products.xml"], render="static", all_pages=True,
                     product=r"^https://www\.soliver\.eu/p/[a-z0-9-]+-\d+/$"),
    # Stockmann Rīga's online shop (stockmann.lv, Salesforce site; robots allows product pages, crawl-delay 2 s). Fashion pages
    # end in "-<colour no>.html"; JSON-LD gives brand, price (public sale prices) and the own colour's photos, which are named
    # after one of that colour's barcodes; the spec table's "Ražotāja daļas numurs" (manufacturerSKU) is the maker's code.
    # Home goods and cosmetics (no colour suffix, or crumbs outside fashion) are not read here.
    "stockmann": dict(base="https://www.stockmann.lv", sitemaps=["https://www.stockmann.lv/sitemapLV.xml"], sub=r"/lv-lv/", render="static",
                      all_pages=True, product=r"^https://www\.stockmann\.lv/lv-lv/[a-z0-9.%-]+/\d{9,12}-\d{1,2}\.html$"),
    # Armani's own shop for Latvia: EA7, Emporio Armani and Armani Exchange only (the lines other shops here sell)
    "armani":   dict(base="https://www.armani.com", sitemaps=["https://www.armani.com/en-lv/sitemap_index.xml"], render="static", all_pages=True,
                     product=r"^https://www\.armani\.com/en-lv/(?:ea7|emporio-armani|armani-exchange)/[^?#]+-cod-[A-Z0-9]+-[A-Z0-9]+-[A-Z0-9]+/$"),
    # Boozt: Latvian-language section only (robots.txt disallows /lv/en/); pages carry size barcodes and Bestseller style numbers
    # Since 27 Dec one page per 45 s (it answered 429 after a few pages at the usual pace); stops for the run after two refusals.
    "boozt":    dict(delay=45, base="https://www.boozt.com", sitemaps=["https://www.boozt.com/lv/lv/sitemap.xml"],
                     product=r"^https://www\.boozt\.com/lv/lv/[a-z0-9-]+/[a-z0-9-]+_\d+(?:/\d+)?$", render="auto"),
    "aio":      dict(base="https://aio.lv", sitemaps=["https://aio.lv/export/sitemap.xml"],
                     product=r"^https://aio\.lv/(lv/|en/|ru/)?product--[^?#]+$", render="static"),
    "mysport":  dict(base="https://www.mysport.lv", sitemaps=["https://www.mysport.lv/media/sitemap_lv.xml"],
                     product=r"^https://www\.mysport\.lv/[^?#]+\.html$", render="static"),
    "sportland": dict(base="https://sportland.lv", sitemaps=["https://sportland.lv/media/sitemap_LV.xml"],
                      product=r"^https://sportland\.lv/product/[^?#]+$", render="browser"),
    # shops found automatically: sitemaps from robots.txt, any page with schema.org Product data counts
    # Eiropas Apavi: product name = brand only; type, colour, sizes, gender and the shop's code are in the page text. Mostly own and
    # small shoe brands nobody else sells ("unlisted": they may be listed without a barcode), for shoppers looking for shoes and bags
    # Liberi (liberi.lv, SIA Liberi): shoes and outdoor clothing (ECCO, Didriksons, Nike, Columbia, Lenne, Reima, Viking), many for
    # children. No JSON-LD: brand, name and price in the page's analytics block and size buttons, maker's code as "Artikuls"
    # ("822434-51052" = ECCO style + colour), colour and gender in the page text. ~1,400 products in one sitemap.
    "liberi":   dict(base="https://liberi.lv", sitemaps=["https://liberi.lv/sitemap.xml"], render="static", all_pages=True,
                     product=r"^https://liberi\.lv/[a-z0-9-]+-a-[0-9A-Za-z-]+/$"),
    "eiropasapavi": dict(base="https://eiropasapavi.lv", sitemaps="robots", render="static", all_pages=True, unlisted=True, rules=2,
                         product=r"^https://eiropasapavi\.lv/products/[^/?#]+-p\d+$"),
    # Eapavi and Modivo publish no sitemap: product links are read from their category pages (?p=2, 3, ...),
    # skipping filtered addresses (":" "%" "cena") that robots.txt asks robots to avoid.
    "eapavi":    dict(base="https://eapavi.lv", sitemaps=[], listing=r"^/c/[a-z0-9/_-]+$", render="static",
                      product=r"^https://eapavi\.lv/p/[a-z0-9-]+$"),
    "modivo":    dict(base="https://modivo.lv", sitemaps=[], listing=r"^/c/[a-z0-9/_-]+$", render="static",
                      product=r"^https://modivo\.lv/p/[a-z0-9-]+$"),
    "answear":   dict(base="https://answear.lv", sitemaps="robots", render="auto"),
    "sinsay":    dict(base="https://www.sinsay.com", sitemaps="robots", render="auto", path="/lv/lv/"),
    "house":     dict(base="https://www.housebrand.com", sitemaps="robots", render="auto", path="/lv/lv/"),
    "pigu220":   dict(base="https://220.lv", sitemaps="robots", render="auto"),
    "varuste":   dict(base="https://varuste.net", sitemaps="robots", render="auto", path="/lv/"),
    # Weekend: pages are drawn by JavaScript, but its public Magento catalogue API (allowed by robots.txt) gives
    # 50 products per request, so a run reads thousands of products with a few hundred polite requests.
    "weekend":   dict(base="https://www.weekend.lv", sitemaps=["https://www.weekend.lv/media/sitemap/sitemap_lv.xml"],
                      product=r"^https://www\.weekend\.lv/[a-z0-9-]+-\d{5,}\.html$", render="static",
                      api="magento_gql", api_id=r"-(\d{5,})\.html$"),
    "footshop":  dict(base="https://www.footshop.eu", sitemaps="robots", render="auto", path="/en/", all_pages=True),
    # Zalando answered "too many requests" after ~32 pages at one page per 9 s; since 27 Dec one page per 45 s (236 pages in a run,
    # none refused), since 28 Dec per 30 s; it still
    # stops for the run after two such answers. Every page has all size barcodes, so women's brands to compare come first.
    "zalando":  dict(base="https://www.zalando.lv", sitemaps=[], delay=30, refresh=0.35,
                     search=["https://www.zalando.lv/apavi/?q={q}", "https://www.zalando.lv/apgerbs/?q={q}"], women=True,
                     product=r"^https://www\.zalando\.lv/[a-z0-9-]+-[a-z0-9]{9}-[a-z0-9]{3}\.html$", render="static"),
}

# Model keywords per product family. A URL is a candidate when it contains all words of one alternative.
KEYS = {
    "af1": [["air-force-1"]], "dunk": [["dunk-low"]], "am90": [["air-max-90"]], "samba": [["samba"]],
    "gaz": [["gazelle"]], "gazcq": [["gazelle"]], "campus": [["campus-00s"], ["campus-00"]],
    "nb530": [["new-balance", "530"], ["mr530"]], "nb550": [["new-balance", "550"], ["bb550"]], "nb9060": [["9060"]],
    "chuck70h": [["chuck", "70"]], "chuck70l": [["chuck", "70"]], "oldskool": [["old-skool"]], "gel1130": [["gel-1130"], ["gel1130"]],
    "l501": [["levi", "501"]], "l511": [["levi", "511"]], "ck90": [["90s", "straight"]], "nup": [["nuptse"]], "saik": [["saikuru"]],
    "colp": [["puffect"]], "colp4": [["puffect"]], "club": [["nike", "club", "hood"], ["club-fleece"]], "chase": [["carhartt", "chase"], ["hooded-chase"]],
    "caras": [["american-script"]], "tref": [["trefoil", "hood"]], "trefl": [["trefoil", "loose"]],
}
SEARCH_Q = {"af1": "nike air force 1 07", "dunk": "nike dunk low retro", "am90": "nike air max 90", "samba": "adidas samba og",
            "gaz": "adidas gazelle", "campus": "adidas campus 00s", "nb530": "new balance 530", "nb550": "new balance 550",
            "nb9060": "new balance 9060", "chuck70h": "converse chuck 70", "oldskool": "vans old skool", "gel1130": "asics gel-1130",
            "l501": "levis 501 original", "l511": "levis 511 slim", "ck90": "calvin klein jeans 90s straight", "nup": "1996 retro nuptse",
            "colp": "columbia puffect", "club": "nike club hoodie", "chase": "carhartt chase hoodie", "tref": "adidas trefoil hoodie"}


# women's clothing other shops here list a lot (barcodes on both sides); a few of these per run, in turn
WOMEN_Q = [f"{b} {k}" for k in ("kleita", "jaka", "džinsi", "bikses", "džemperis", "zābaki") for b in
           ("ralph lauren", "karl lagerfeld", "michael kors", "hugo", "boss", "liu jo", "guess", "tommy hilfiger", "calvin klein", "only", "vero moda", "vila")]
WOMEN_Q_PER_RUN = 14


# ----------------------------------------------------------------------------- polite HTTP
BUSY_LIMIT = 5


def wildcard_rules(txt):
    rules, on, heads = [], False, False
    for line in txt.splitlines():
        k, _, v = line.split("#")[0].partition(":")
        k, v = k.strip().lower(), v.strip()
        if k == "user-agent":
            on = (on if heads else False) or v == "*" or v.lower() in ROBOTS_UA.lower()
            heads = True
        elif k:
            heads = False
            if on and k in ("allow", "disallow") and v:
                rx = "".join(".*" if ch == "*" else "$" if ch == "$" and i == len(v) - 1 else re.escape(ch) for i, ch in enumerate(v))
                rules.append((len(v), k == "allow", re.compile(rx)))
    return rules


def rule_ok(rules, url):
    path = re.sub(r"^https?://[^/]+", "", url) or "/"
    hit = max(((n, a) for n, a, rx in rules if rx.match(path)), default=None)
    return hit is None or hit[1]


class Polite:
    def __init__(self, shop, cfg):
        self.shop, self.cfg = shop, cfg
        self.rp = urllib.robotparser.RobotFileParser(cfg["base"] + "/robots.txt")
        self.delay, self.last, self.blocks, self.count = max(MIN_DELAY, cfg.get("delay", 0)), 0.0, 0, 0
        self.busy = 0  # 502/503/504 answers in a row: the shop is overloaded or limiting us
        self.deadline = time.time() + SHOP_BUDGET
        self.ok, self.rules = True, []
        # Fetch robots.txt with our own identity (Python's default one is refused by many shops).
        try:
            req = urllib.request.Request(cfg["base"] + "/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                txt = r.read().decode("utf-8", errors="replace")
                self.rp.parse(txt.splitlines())
                self.rules = wildcard_rules(txt)   # "*" and "$" in rules, which Python's own reader takes literally
            cd = self.rp.crawl_delay(ROBOTS_UA)
            if cd:
                self.delay = max(self.delay, float(cd))
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):  # the shop refuses us even robots.txt: respect that, read nothing
                log(shop, f"robots.txt refused ({e.code}); skipping shop")
                self.ok = False
            else:  # no robots.txt (404 etc.) means no restrictions
                self.rp.parse([])
        except Exception as e:  # robots.txt unreachable -> do not read this shop today
            log(shop, f"robots.txt unreachable ({type(e).__name__}); skipping shop")
            self.ok = False

    def allowed(self, url):
        return self.ok and self.rp.can_fetch(ROBOTS_UA, url) and rule_ok(getattr(self, "rules", []), url)

    def out_of_time(self):
        return time.time() > self.deadline

    def get(self, url, binary=False):
        if not self.allowed(url) or self.blocks >= 2 or self.out_of_time():
            return None
        wait = self.last + self.delay - time.time()
        if wait > 0:
            time.sleep(wait)
        self.last = time.time()
        self.count += 1
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "lv,en;q=0.8", "Accept-Encoding": "gzip"})
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                raw = r.read()
                for _ in range(3):  # a .gz sitemap can arrive gzipped a second time by the server
                    if raw[:2] != b"\x1f\x8b":
                        break
                    try:
                        raw = gzip.decompress(raw)
                    except OSError:
                        break
                self.busy = 0
                return raw if binary else raw.decode(r.headers.get_content_charset() or "utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                self.blocks += 1
                log(self.shop, f"{e.code} on {url[:90]}" + (" - stopping for today" if self.blocks >= 2 else ""))
            elif e.code in (502, 503, 504):
                # Do not keep knocking on an overloaded (or quietly limiting) shop: 5 in a row ends it for today.
                self.busy += 1
                if self.busy >= BUSY_LIMIT:
                    self.blocks = max(self.blocks, 2)
                log(self.shop, f"HTTP {e.code} on {url[:90]}" + (" - server busy, stopping for today" if self.busy >= BUSY_LIMIT else ""))
            elif e.code not in (404, 410):
                log(self.shop, f"HTTP {e.code} on {url[:90]}")
            return {"gone": True} if e.code in (404, 410) else None
        except Exception as e:
            log(self.shop, f"error {type(e).__name__} on {url[:90]}")
            return None


    def post_json(self, url, payload):
        """Polite POST to a shop's public catalogue API (same delay, robots.txt and block rules as pages)."""
        if not self.allowed(url) or self.blocks >= 2 or self.out_of_time():
            return None
        wait = self.last + self.delay - time.time()
        if wait > 0:
            time.sleep(wait)
        self.last = time.time()
        self.count += 1
        req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST",
                                     headers={"User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json",
                                              "Accept-Language": "lv", "Accept-Encoding": "gzip"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
                if raw[:2] == b"\x1f\x8b":
                    raw = gzip.decompress(raw)
                return json.loads(raw.decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                self.blocks += 1
                log(self.shop, f"{e.code} on the catalogue API" + (" - stopping for today" if self.blocks >= 2 else ""))
            else:
                log(self.shop, f"HTTP {e.code} on the catalogue API")
            return None
        except Exception as e:
            log(self.shop, f"error {type(e).__name__} on the catalogue API")
            return None


_lock = threading.Lock()
_browser_slots = threading.Semaphore(3)
_dump_lock = threading.Lock()  # shops of one job share one results file: one writer at a time


def log(shop, msg):
    with _lock:
        print(f"[{shop}] {msg}", flush=True)


# ----------------------------------------------------------------------------- browser rendering (JS shops)
class Browser:
    """Shared headless Chromium for shops whose pages need JavaScript. Optional: needs `pip install playwright`."""
    def __init__(self):
        self.pw = self.browser = None
        self.lock = threading.Lock()

    def html(self, polite, url):
        if not polite.allowed(url) or polite.blocks >= 2 or polite.out_of_time():
            return None
        with self.lock:
            if self.browser is None:
                try:
                    from playwright.sync_api import sync_playwright
                    self.pw = sync_playwright().start()
                    self.browser = self.pw.chromium.launch(args=["--disable-dev-shm-usage", "--disable-gpu", "--no-zygote"])
                    self.pages = 0
                except Exception as e:
                    log(polite.shop, f"browser not available ({e})")
                    return None
            wait = polite.last + polite.delay - time.time()
            if wait > 0:
                time.sleep(wait)
            polite.last = time.time()
            polite.count += 1
            self.pages = getattr(self, "pages", 0) + 1
            if self.pages % 120 == 0:  # a fresh browser now and then keeps memory flat on long runs
                try:
                    self.browser.close()
                    self.browser = self.pw.chromium.launch(args=["--disable-dev-shm-usage", "--disable-gpu", "--no-zygote"])
                except Exception as e:
                    log(polite.shop, f"browser restart failed ({e})")
                    return None
            page = self.browser.new_page(user_agent=UA, locale="lv-LV")
            page.set_default_timeout(20000)
            try:
                resp = page.goto(url, wait_until="domcontentloaded", timeout=20000)
                if resp and resp.status in (403, 429):
                    polite.blocks += 1
                    return None
                if resp and resp.status in (404, 410):
                    return {"gone": True}
                try:  # product data is usually injected by the app shortly after load
                    page.wait_for_selector('script[type="application/ld+json"], meta[property="product:price:amount"], [itemprop=price]', state="attached", timeout=8000)
                except Exception:
                    page.wait_for_timeout(1500)
                return page.content()
            except Exception as e:
                log(polite.shop, f"render error {type(e).__name__} on {url[:90]}")
                return None
            finally:
                page.close()

    def close(self):
        try:
            if self.browser:
                self.browser.close()
            if self.pw:
                self.pw.stop()
        except Exception:
            pass


# ----------------------------------------------------------------------------- page parsing
LD_RE = re.compile(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)
META_RE = re.compile(r'<meta\s+[^>]*(?:property|name|itemprop)=["\']([^"\']+)["\'][^>]*content=["\']([^"\']*)["\']', re.I)
META_RE2 = re.compile(r'<meta\s+[^>]*content=["\']([^"\']*)["\'][^>]*(?:property|name|itemprop)=["\']([^"\']+)["\']', re.I)


def _walk(x):
    if isinstance(x, list):
        for i in x:
            yield from _walk(i)
    elif isinstance(x, dict):
        yield x
        for k in ("@graph", "mainEntity", "itemListElement", "item"):
            if k in x:
                yield from _walk(x[k])


def _types(d):
    t = d.get("@type", "")
    return t if isinstance(t, list) else [t]


def _num(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def _img(v):
    if isinstance(v, list):
        v = v[0] if v else ""
    if isinstance(v, dict):
        v = v.get("url") or v.get("contentUrl") or ""
    return v if isinstance(v, str) and v.startswith("http") else ""


def _offers(o):
    if isinstance(o, dict) and o.get("@type") == "AggregateOffer":
        inner = o.get("offers")
        return _offers(inner) if inner else [o]
    return o if isinstance(o, list) else ([o] if isinstance(o, dict) else [])


_MAGENTO_VARIANT = re.compile(r'\\?"code\\?"\s*:\s*\\?"(?:size|eu_size|shoe_size|izmers|suurus)\\?"\s*,\s*\\?"label\\?"\s*:\s*\\?"([^"\\]{1,12})\\?"', re.I)
_STOCK = re.compile(r'\\?"stock_status\\?"\s*:\s*\\?"(IN_STOCK|OUT_OF_STOCK)', re.I)
_MAGENTO_OPTIONS = re.compile(r'"code"\s*:\s*"(?:size|eu_size|shoe_size)"[^\[]{0,200}"options"\s*:\s*\[', re.I)


def page_sizes(html):
    """Sizes from shop pages that keep them outside schema.org: Magento GraphQL variants (Ballzy, MySport)
    and classic Magento swatch options. Yields (size label, in stock)."""
    if not isinstance(html, str):
        return
    seen = set()
    for m in _MAGENTO_VARIANT.finditer(html):
        label = m.group(1).strip()
        st = _STOCK.search(html, m.end(), m.end() + 900)
        if not st:  # a size attribute's own name ("Size"), not a variant
            continue
        if label not in seen:
            seen.add(label)
            yield label, bool(st and st.group(1).upper() == "IN_STOCK")
    if seen:
        return
    for m in _MAGENTO_OPTIONS.finditer(html):
        for o in re.finditer(r'"label"\s*:\s*"([^"]{1,12})"\s*,\s*"products"\s*:\s*\[([^\]]*)\]', html[m.start():m.start() + 4000]):
            yield o.group(1), bool(o.group(2).strip())


def _vurl(v):
    o = v.get("offers")
    o = o[0] if isinstance(o, list) and o else o
    u = (o.get("url") if isinstance(o, dict) else None) or v.get("url") or ""
    return re.sub(r"[?#].*$", "", str(u)).rstrip("/").lower()


def own_colour(prod, url):
    """A ProductGroup can hold every colour of a style (Bestseller shops: the Dark Grey page lists 36 sizes of four
    colours, each with its own barcode and address). Only the page's own colour belongs to this product, so keep the
    sizes whose address is this page (or whose code starts with the group id); if none can be told apart, keep no
    sizes, so no other colour's barcode is ever taken. Returns (product block, True if it had to choose)."""
    vs = [v for v in prod.get("hasVariant") or [] if isinstance(v, dict)]
    colours = {N.norm_text(str(v.get("color"))) for v in vs if isinstance(v.get("color"), str) and v.get("color")}
    if len(colours) <= 1:
        return prod, False
    page = re.sub(r"[?#].*$", "", str(url or "")).rstrip("/").lower()
    own = [v for v in vs if _vurl(v) and _vurl(v) == page]
    pg = str(prod.get("productGroupID") or "")
    if not own and pg:
        own = [v for v in vs if re.match(re.escape(pg) + r"(?![0-9A-Za-z])", str(v.get("sku") or ""))]
    if own and len({str(v.get("color")) for v in own}) > 1:
        own = []
    p2 = dict(prod)
    # cannot tell: keep the prices (all colours cost the same here, and a price is still useful) but no barcodes or sizes
    p2["hasVariant"] = own or [{"offers": v.get("offers")} for v in vs if v.get("offers")]
    if own and isinstance(own[0].get("color"), str):
        p2["color"] = own[0]["color"]
    return p2, True


def _join_group(html, prod):
    """SELECTED pages hold a bare Product (no sizes, no barcodes) first and a ProductGroup with every size's gtin13 in a
    later block. Take the group's sizes that are this Product's own (same sku, else same colour); none if unsure."""
    sku, col = str(prod.get("sku") or "").strip(), N.norm_text(str(prod.get("color") or ""))
    for block in LD_RE.findall(html):
        try:
            data = json.loads(block.strip())
        except Exception:
            continue
        for d in _walk(data):
            if d is prod or not isinstance(d, dict) or "ProductGroup" not in _types(d):
                continue
            vs = [v for v in d.get("hasVariant") or [] if isinstance(v, dict)]
            own = [v for v in vs if sku and str(v.get("sku") or "").strip() == sku]
            if not own and col:
                own = [v for v in vs if N.norm_text(str(v.get("color") or "")) == col]
            if not own:
                continue
            p2 = dict(prod)
            p2["hasVariant"] = own
            if d.get("productGroupID") and not p2.get("productGroupID"):
                p2["productGroupID"] = d["productGroupID"]
            return p2
    return prod


def _pinko(html, url):
    """Pinko's pages have no JSON-LD: the Shopify product object of the address' own handle (prices in cents, EUR)."""
    handle = re.sub(r"[?#].*$", "", url).rstrip("/").rsplit("/", 1)[-1]
    if not re.search(r'Shopify\.currency\s*=\s*\{"active":"EUR"', html):
        return None
    for m in re.finditer(r'\{"id":\d+,"title":"', html):
        try:
            d, _ = json.JSONDecoder().raw_decode(html[m.start():])
        except ValueError:
            continue
        if d.get("handle") != handle or not d.get("variants"):
            continue
        vs = d["variants"]
        live = [v for v in vs if v.get("available")]
        price = min((v["price"] for v in (live or vs) if v.get("price")), default=0) / 100
        if not price:
            return None
        colour = next((t for t in d.get("tags") or [] if N.norm_color(t)[0] and len(t) < 25 and not re.search(r"\d|_", t)), "")
        img = str(d.get("featured_image") or "")
        gt = sorted({g for g in (Q.gtin(v.get("barcode")) for v in vs) if g})
        sizes = {}
        for v in vs:
            z = N.norm_size(str(v.get("option1") or ""), "clothing")
            if z:
                sizes[z] = bool(v.get("available")) or sizes.get(z, False)
        men = "GENDER_uomo" in (d.get("tags") or [])
        return dict(name=unescape(d["title"]), brand="Pinko", price=price, currency="EUR", image=("https:" + img) if img.startswith("//") else img,
                    gtin=gt[0] if gt else "", gtins=gt, mpn=str(vs[0].get("sku") or "")[:13], color=colour or unescape(d["title"]), sizes=sizes,
                    in_stock=bool(live), crumbs=("Men" if men else "Women") + " > " + str(d.get("type") or "").replace("/", " > "))
    return None


def _nuxt(html):
    """The page's __NUXT_DATA__ (Nuxt "devalue" array: objects hold indexes into the array) as plain Python values."""
    m = re.search(r'<script[^>]*id="__NUXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return None
    try:
        a = json.loads(m.group(1))
    except ValueError:
        return None
    memo = {}

    def res(i, depth=0):
        if not isinstance(i, int) or i < 0 or i >= len(a) or depth > 40:
            return None
        if i in memo:
            return memo[i]
        x = a[i]
        if isinstance(x, dict):
            out = memo[i] = {}
            out.update({k: res(v, depth + 1) for k, v in x.items()})
        elif isinstance(x, list):
            if x and isinstance(x[0], str) and x[0] in ("ShallowReactive", "Reactive", "Ref", "ShallowRef", "EmptyRef", "EmptyShallowRef"):
                out = memo[i] = res(x[1], depth + 1) if len(x) > 1 else None
            else:
                out = memo[i] = []
                out.extend(res(v, depth + 1) for v in x)
        else:
            out = memo[i] = x
        return out
    return a, res


def _soliver_ld(html, url):
    """s.Oliver pages with several colours hold a ProductGroup whose own colour is a separate Product node (@id "...#product"):
    keep only the breadcrumb and that Product, so the page reads like a one-colour page."""
    keep, own = [], None
    for block in LD_RE.findall(html):
        try:
            data = json.loads(block.strip())
        except ValueError:
            continue
        nodes = data.get("@graph") if isinstance(data, dict) and isinstance(data.get("@graph"), list) else [data]
        for d in nodes:
            if not isinstance(d, dict):
                continue
            if d.get("@type") == "BreadcrumbList":
                keep.append(d)
            elif d.get("@type") == "Product" and (own is None or str(d.get("url") or "").rstrip("/") == url.rstrip("/")):
                own = d
    if own is None:
        return html
    page = "".join('<script type="application/ld+json">' + json.dumps(d) + "</script>" for d in keep + [own])
    m = re.search(r'<script[^>]*id="__NUXT_DATA__"[^>]*>.*?</script>', html, re.S)
    return page + (m.group(0) if m else "")


def _soliver(r, html):
    """s.Oliver: the page's own colour's size variants ("<style>.<colour>.<size>") from the Nuxt data: barcode, size, stock, price."""
    style = (r.get("mpn") or "").strip()
    if not re.fullmatch(r"\d{6,8}\.[0-9A-Z]{2,6}", style):
        return None
    nx = _nuxt(html)
    if not nx:
        return None
    a, res = nx
    gt, sizes, prices, live = set(), {}, [], []
    seen = set()
    for i, x in enumerate(a):
        if not (isinstance(x, dict) and "referenceKey" in x and "attributes" in x and "price" in x):
            continue
        v = res(i)
        key = str(v.get("referenceKey") or "")
        if not key.startswith(style + ".") or key in seen:
            continue
        seen.add(key)
        attrs = v.get("attributes") or {}
        def val(k):
            t = (attrs.get(k) or {}).get("values")
            t = t[0] if isinstance(t, list) and t else t
            return str((t or {}).get("value") or "") if isinstance(t, dict) else ""
        g = Q.gtin(val("ean"))
        if g:
            gt.add(g)
        qty = ((v.get("stock") or {}).get("quantity") or 0)
        ok = isinstance(qty, (int, float)) and qty > 0
        pr = (v.get("price") or {}).get("withTax")
        if isinstance(pr, (int, float)) and pr > 0 and ((v.get("price") or {}).get("currencyCode") in (None, "EUR")):
            prices.append(pr / 100)
            live.append(ok)
        raw = val("size") or key.rsplit(".", 1)[-1]
        # women's EU sizes ("36", "46") stay as written: the clothing size table reads 46 as a men's jacket size (S)
        z = raw if re.fullmatch(r"\d{2}(?:/\d{2})?", raw) else N.norm_size(raw, "clothing")
        if z:
            sizes[z] = ok or sizes.get(z, False)
    if not gt:
        return None
    r["gtins"] = sorted(gt)
    r["gtin"] = r["gtins"][0]
    if sizes:
        r["sizes"] = sizes
    if prices:
        inst = [p for p, ok in zip(prices, live) if ok]
        r["price"], r["in_stock"] = round(min(inst or prices), 2), bool(inst)
    return r


STOCKMANN_FASHION = re.compile(r"^(?:Sievietēm|Vīriešiem|Bērniem|Mode|Apavi|Sports)", re.I)


def _stockmann(r, html):
    """Stockmann: maker's code from the spec table, the own colour's barcode from its photo names, sizes from the first size list.
    Shop-internal barcodes (2..., 123456...) are not barcodes of the maker and are dropped."""
    if r.get("crumbs") and not STOCKMANN_FASHION.search(r["crumbs"]):
        return None
    m = re.search(r'data-property="manufacturerSKU"[^>]*>.{0,200}?<td[^>]*>\s*([^<]{3,40}?)\s*</td>', html, re.S)
    code = unescape(m.group(1)).strip() if m else ""
    r["mpn"] = code if re.search(r"\d", code) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._/-]+", code) else ""
    gt = []
    ld = next((b for b in LD_RE.findall(html) if '"Product"' in b), "")
    for f in re.findall(r"/(\d{12,14})(?:_\d+)?\.(?:jpg|png|webp)", ld):
        g = Q.gtin(f)
        if g and not g.startswith(("2", "123456")) and g not in gt:
            gt.append(g)
    r["gtins"] = gt
    r["gtin"] = gt[0] if gt else ""
    sizes = {}
    first = re.search(r"(<option[^>]*_size=[^&\"]+[^>]*>.*?)(?:</select>)", html, re.S)
    for o in re.finditer(r'<option[^>]*data-attr-value="([^"]+)"[^>]*class="([^"]*)"', first.group(1) if first else ""):
        z = o.group(1).strip()
        z = z if re.fullmatch(r"\d{2}(?:/\d{2})?", z) else (N.norm_size(z, "clothing") or z)
        sizes[z] = sizes.get(z, False) or "not-available-online" not in o.group(2)
    if sizes:
        r["sizes"] = sizes
        if not any(sizes.values()):
            r["in_stock"] = False
    if not r["mpn"] and not gt:
        return None
    return r


def _brand_shop(r, html, url):
    """Details the brands' own shops keep outside the JSON-LD: Liu Jo's style + colour code, Armani's code and colour name."""
    if "www.liujo.com/" in url:
        m = re.search(r"-([A-Z0-9]{16})(?:T\.U\.|[A-Z0-9]{1,3})?\.html", url)
        r["brand"], r["mpn"] = "Liu Jo", m.group(1) if m else r["mpn"]
        top = re.search(r'data-top-level-category="([^"]+)"', html)
        r["crumbs"] = r["crumbs"] or (top.group(1).title() if top else "")
        if r["in_stock"] is False:  # the page is one size's: other sizes may still be there
            r["in_stock"] = None
    elif "//stevemadden.eu/" in url:
        r["brand"] = "Steve Madden"
    elif "www.armani.com/" in url:
        m = re.search(r"/en-lv/([a-z0-9-]+)/.*-cod-([A-Z0-9]+)-([A-Z0-9]+)-([A-Z0-9]+)/?$", url)
        if m:
            r["brand"] = {"ea7": "EA7 Emporio Armani", "emporio-armani": "Emporio Armani", "armani-exchange": "Armani Exchange"}.get(m.group(1), r["brand"])
            code = "".join(m.groups()[1:])
            r["mpn"], r["color"] = f"{m.group(2)} {m.group(3)} {m.group(4)}", ""
            for c in re.finditer(re.escape(code), html):  # "... | Grey | 7W001666AF16413U6100 | ..."
                before = re.sub(r"(\|\s*)+", "|", re.sub(r"<[^>]*>", "|", html[max(0, c.start() - 900):c.start()])).strip("| ")
                word = before.rsplit("|", 1)[-1].strip()
                if 2 < len(word) < 40 and N.norm_color(word)[0]:
                    r["color"] = word
                    break
    return r


def _eiropas(r, html):
    """Eiropas Apavi: "EA" + "Preču veids: Rokassomas" + "Kods: 66956804" -> name "EA Rokassomas 66956804"."""
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S)
    t = re.sub(r"(?:\|\s*)+", "|", re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "|", t))))
    def field(k):
        m = re.search(rf"\|{k}: ?\|([^|]{{1,60}})\|", t)
        return m.group(1).strip() if m else ""
    kind, code, brand = field("Preču veids"), field("Kods"), field("Zīmols") or r["brand"] or r["name"]
    if not kind or not code:
        return None
    path = re.search(r"\|Sākums\|/\|Veikals\|/\|((?:[^|]{2,40}\|/\|)*[^|]{2,40})\|", t)
    crumbs = [c for c in (path.group(1).split("|") if path else []) if c != "/"]
    r.update(name=f"{brand} {kind} {code}", model=f"{kind} {code}", brand=brand, mpn=code, color=field("Krāsa") or r["color"],
             crumbs=" > ".join(crumbs + [{"sievietēm": "Sievietēm", "vīriešiem": "Vīriešiem"}.get(field("Dzimums"), field("Dzimums"))]).strip(" >"))
    sz = re.search(r"\|Izmērs\|((?:\d{2}(?:[.,]5)? ?\|)+)", t)
    if sz:
        r["sizes"] = {z.strip().replace(",", "."): True for z in sz.group(1).split("|") if z.strip()}
    return r


def _liberi(html, url, cat="shoes"):
    """Liberi: no schema.org data. Sizes are radio buttons with their own price and stock ("data-price="64.64&euro;" ...
    data-in-stock="2""), the maker's code is "Artikuls: 1-006412-0000", the brand and name sit in the h1."""
    if not isinstance(html, str):
        return None
    h1 = re.search(r'<h1[^>]*>\s*<span class="product-detail__brand">([^<]+)</span>([^<]+)</h1>', html)
    code = re.search(r'Artikuls:\s*</span>\s*<span>([^<]{3,40})</span>', html)
    if not h1 or not code:
        return None
    r = dict(name="", brand=unescape(h1.group(1)).strip(), price=None, currency="EUR", image="", gtin="", gtins=[], mpn=code.group(1).strip(),
             color="", sizes={}, in_stock=None, crumbs="")
    r["name"] = re.sub(r"\s+", " ", f"{r['brand']} {unescape(h1.group(2))}").strip()
    prices, stock = [], []
    for m in re.finditer(r'<input class="visually-hidden" type="radio" name="variation"([^>]*)>\s*<label[^>]*>(.*?)</label>', html, re.S):
        attrs = m.group(1)
        p = re.search(r'data-price="([\d.,]+)', attrs)
        n = re.search(r'data-in-stock="(\d+)"', attrs)
        if not p:
            continue
        price, avail = _num(p.group(1).replace(",", ".")), bool(n and int(n.group(1)) > 0)
        if price:
            prices.append(price)
            stock.append(avail)
        size = re.sub(r"<[^>]+>|\s+", " ", m.group(2)).strip()
        s = N.norm_size(size, cat) if size else None
        if s:
            r["sizes"][s] = avail or r["sizes"].get(s, False)
    if not prices:
        return None
    instock = [p for p, s in zip(prices, stock) if s]
    r["price"], r["in_stock"] = round(min(instock or prices), 2), bool(instock)
    col = re.search(r'<td>\s*Krāsa\s*</td>\s*<td[^>]*>([^<]{2,40})</td>', html)
    r["color"] = unescape(col.group(1)).strip() if col else ""
    crumbs = [unescape(c).strip() for c in re.findall(r'itemprop="name"[^>]*>([^<]+)<', html)]
    r["crumbs"] = " > ".join(c for c in crumbs if c not in ("Sākums", "Jaunumi"))[:300]
    meta = {k.lower(): unescape(v) for k, v in META_RE.findall(html)}
    meta.update({k.lower(): unescape(v) for v, k in META_RE2.findall(html)})
    img = meta.get("og:image", "")
    r["image"] = re.sub(r"^http://", "https://", img) if img.startswith("http") else ""
    return r


def _tamaris(html, url):
    """Tamaris' own shop for Latvia (tamaris.com/en-LV): no JSON-LD. A hidden "product-information" block holds the page's
    own item as JSON (style + season + colour "1-25358-45-341", price now, list price, colour, gender, categories) and every
    size's barcode in data-eans (4064..., the same barcodes About You and Eapavi list). Recommended items further down the
    page have their own blocks and prices, so only this one is read."""
    if not isinstance(html, str):
        return None
    m = re.search(r'class="product-information[^"]*"[^>]*?data-product="([^"]*)"([^>]*)>', html)
    if not m:
        return None
    try:
        d = json.loads(unescape(m.group(1)))
    except ValueError:
        return None
    code, price = str(d.get("masterIDColor") or d.get("id") or ""), _num(d.get("priceGross"))
    if not re.fullmatch(r"\d-\d{5}-\d{2}-\d{3}", code) or not price or str(d.get("currency") or "EUR") != "EUR" or code not in (url or ""):
        return None
    eans = re.search(r'data-eans="([^"]*)"', m.group(2))
    gt = sorted({g for g in (Q.gtin(x) for x in re.findall(r"\d{8,14}", unescape(eans.group(1)) if eans else "")) if g})
    kind, _, colour = str(d.get("productName") or "").partition(" - ")
    style = re.sub(r"_\d+$", "", str(d.get("styleName") or "")).strip().title()
    stock = d.get("stock")
    return dict(name=re.sub(r"\s+", " ", f"Tamaris {kind} {style}").strip(), brand="Tamaris", price=round(price, 2), currency="EUR",
                image=str(d.get("productImageUrl") or "").split("?")[0], gtin=gt[0] if gt else "", gtins=gt, mpn=code,
                color=colour.strip() or str(d.get("colorName") or ""), shade=str(d.get("colorName") or "").title(), sizes={},
                in_stock=(int(stock) > 0 and int(d.get("availableSizes") or 0) > 0) if isinstance(stock, (int, float)) else None,
                crumbs=" > ".join(str(x) for x in (d.get("gender"), d.get("parentCategory"), d.get("primaryCategory")) if x))


def sale_on(pairs):
    """Did a shop-wide sale start (or end) after its prices were read? pairs = [(price kept, price now)] of offers read
    yesterday or today. On an ordinary day nearly none of them move (0 of 427, 3 of 605); when About You's Christmas sale
    ended, 248 of 390 did."""
    pairs = [(a, b) for a, b in pairs if a and b]
    return len(pairs) >= 20 and sum(abs(b - a) > .03 * a for a, b in pairs) >= SALE_MOVED * len(pairs)


def page_no(url):
    """The number at the end of a shop address: short enough to remember thousands of them for a day."""
    m = re.search(r"(\d{5,})(?:\.html)?$", url or "")
    return int(m.group(1)) if m else url


def parse_page(html, url, cat="shoes"):
    if "//liberi.lv/" in (url or ""):
        return _liberi(html, url, cat)
    if isinstance(html, str) and "//eiropasapavi.lv/" in (url or ""):
        r = _parse_page(html, url, cat)
        return _eiropas(r, html) if r else r
    if isinstance(html, str) and "www.pinko.com/" in (url or ""):
        return _pinko(html, url)
    if "//tamaris.com/" in (url or ""):
        return _tamaris(html, url)
    if isinstance(html, str) and "//www.soliver.eu/" in (url or ""):
        r = _parse_page(_soliver_ld(html, url), url, cat)
        return _soliver(r, html) if r else None
    if isinstance(html, str) and "//www.stockmann.lv/" in (url or ""):
        r = _parse_page(html, url, cat)
        return _stockmann(r, html) if r else None
    r = _parse_page(html, url, cat)
    if r:
        m = re.search(r"//www\.(?:only|veromoda|jackjones|onlyandsons|jjxx|selected)\.com/.*/product/\d+_(\d+)", url or "")
        if m:  # the shade's own name ("Pure Cashmere"), which Weekend writes too; the page's colour field only says "Light Grey"
            sh = re.search(rf'"id":"{m.group(1)}","name":"([^"\\]{{2,40}})","hexCode"', html)
            if sh:
                r["shade"] = unescape(sh.group(1))
    return _brand_shop(r, html, url) if r and re.search(r"//(?:www\.(?:liujo|armani)\.com|stevemadden\.eu)/", url or "") else r


def _parse_page(html, url, cat="shoes"):
    """Returns {name, brand, price, currency, image, gtin, mpn, color, sizes, in_stock} or None."""
    if not isinstance(html, str):
        return None
    meta = {k.lower(): unescape(v) for k, v in META_RE.findall(html)}
    meta.update({k.lower(): unescape(v) for v, k in META_RE2.findall(html)})
    prod = prod_block = None
    for block in LD_RE.findall(html):
        try:
            data = json.loads(block.strip())
        except Exception:
            continue
        for d in _walk(data):
            if any(t in ("Product", "ProductGroup", "IndividualProduct") for t in _types(d)):
                prod, prod_block = d, data
                break
        if prod:
            break
    if prod and not prod.get("hasVariant") and not Q.collect_gtins(prod):
        prod = _join_group(html, prod)
    if prod:
        prod, chose = own_colour(prod, url)
        if chose:
            prod_block = prod  # other blocks on the page may carry the other colours too
    r = dict(name="", brand="", price=None, currency="EUR", image="", gtin="", gtins=[], mpn="", color="", sizes={}, in_stock=None, crumbs="")
    if prod and chose:
        r["own_colour"] = True
    crumbs = []  # the shop's own category path ("Sievietēm > Apavi > Kedas"): who it is for and what kind of item
    for block in LD_RE.findall(html):
        try:
            data = json.loads(block.strip())
        except Exception:
            continue
        for d in _walk(data):
            if "BreadcrumbList" in _types(d):
                for li in d.get("itemListElement") or []:
                    nm = li.get("name") or (li.get("item") or {}).get("name") if isinstance(li, dict) else ""
                    if nm and str(nm) not in crumbs:
                        crumbs.append(str(nm))
            aud = d.get("audience") if isinstance(d, dict) else None
            if isinstance(aud, dict) and aud.get("suggestedGender"):
                crumbs.append(str(aud["suggestedGender"]))
    r["crumbs"] = unescape(" > ".join(crumbs))[:300]
    if prod:
        r["name"] = unescape(str(prod.get("name") or ""))
        b = prod.get("brand")
        r["brand"] = (b.get("name") if isinstance(b, dict) else b) or ""
        if "levi strauss" in str(r["brand"]).lower():  # Levi's own shop names the company
            r["brand"] = "Levi's"
        if str(r["brand"]).strip().lower() == "selected":  # SELECTED's own shop; other shops write SELECTED FEMME / HOMME
            r["brand"] = "SELECTED FEMME"
        if not r["brand"] and "www.geox.com/" in (url or ""):  # Geox's own shop names no brand; its name is "CATRIA WOMAN"
            r["brand"] = "Geox"
            r["name"] = "Geox " + re.sub(r"\s+(WOMAN|MAN|GIRL|BOY|JUNIOR|BABY)$", "", r["name"].strip(), flags=re.I).title()
            slugcol = re.search(r"/en-LV/[a-z0-9_]+-([a-z_]+)-", url)  # "ankle_boots_with_laces-brown-catria_woman-D16..."
            if slugcol:
                r["color"] = slugcol.group(1).replace("_", " ")
        if str(r["brand"]).strip().lower() == "marciano":  # GUESS's own shop; other shops write "Marciano Guess" / "GUESS"
            r["brand"] = "GUESS"
        r["image"] = _img(prod.get("image"))
        # every size's barcode (About You lists one Product per size, Modivo, Eapavi and Footshop a ProductGroup with hasVariant)
        found = Q.collect_gtins(prod_block if isinstance(prod_block, list) else prod)
        r["gtins"] = sorted(found) if len(found) <= 80 else []  # more than 80 is a product list, not one product's sizes
        r["gtin"] = r["gtins"][0] if r["gtins"] else (Q.gtin(prod.get("gtin13") or prod.get("gtin") or prod.get("gtin12")) or "")
        r["mpn"] = str(prod.get("mpn") or prod.get("sku") or prod.get("productGroupID") or "")
        if "eu.puma.com/" in (url or "") and prod.get("model"):
            # PUMA's own shop: the sku is one size's barcode, "model" the style number; the colour code sits in the
            # image address (".../global/398846/01/...") and other shops write "398846-01"
            sku = str(prod.get("sku") or "")
            g = Q.gtin(sku) if re.fullmatch(r"\d{12,14}", sku) else None
            if g and g not in r["gtins"]:
                r["gtins"].append(g)
                r["gtin"] = r["gtin"] or g
            model = re.sub(r"\D", "", str(prod["model"]))
            cm = re.search(rf"/{model}/(\d{{2}})/", r["image"] or "") if model else None
            r["mpn"] = f"{model}-{cm.group(1)}" if cm else model
        r["color"] = str(prod.get("color") or r["color"] or next((v.get("color") for v in prod.get("hasVariant") or []
                                                      if isinstance(v, dict) and isinstance(v.get("color"), str) and v.get("color")), "") or "")
        prices, stock = [], []
        offers = _offers(prod.get("offers") or prod.get("Offers"))  # PVH shops (Tommy Hilfiger, Calvin Klein) write "Offers"
        for o in offers:  # ... and give each size's barcode as the offer's sku
            g = Q.gtin(o.get("gtin13") or o.get("gtin") or (o.get("sku") if re.fullmatch(r"\d{12,14}", str(o.get("sku") or "")) else None))
            if g and g not in r["gtins"] and len(r["gtins"]) < 80:
                r["gtins"].append(g)
        if r["gtins"] and not r["gtin"]:
            r["gtin"] = r["gtins"][0]
        for o in offers:
            p = _num(o.get("price") or o.get("lowPrice"))
            if p:
                prices.append(p)
                r["currency"] = o.get("priceCurrency") or r["currency"]
                stock.append("InStock" in str(o.get("availability", "InStock")))
        for v in prod.get("hasVariant") or []:
            if not isinstance(v, dict):
                continue
            vo = _offers(v.get("offers"))
            vp = next((_num(o.get("price")) for o in vo if _num(o.get("price"))), None)
            avail = any("InStock" in str(o.get("availability", "InStock")) for o in vo) if vo else None
            size = v.get("size")
            if not size:  # "Name (colour, 42,5)" -> "42,5": last ", "-separated part inside the final brackets
                m = re.search(r"\(([^()]*)\)\s*$", str(v.get("name", "")))
                size = m.group(1).split(", ")[-1] if m else None
            if size:
                s = N.norm_size(str(size), cat)
                if s:
                    r["sizes"][s] = bool(avail) or r["sizes"].get(s, False)
            if vp:
                prices.append(vp)
                stock.append(bool(avail))
            if not r["image"]:
                r["image"] = _img(v.get("image"))
        if prices:
            instock = [p for p, s in zip(prices, stock) if s]
            r["price"] = min(instock or prices)
            r["in_stock"] = bool(instock)
    if not r["name"]:
        r["name"] = meta.get("og:title", "")
    if not r["image"]:
        r["image"] = meta.get("og:image", "") if meta.get("og:image", "").startswith("http") else ""
    if r["price"] is None:
        r["price"] = _num(meta.get("product:price:amount") or meta.get("og:price:amount") or meta.get("price"))
        r["currency"] = meta.get("product:price:currency") or meta.get("pricecurrency") or r["currency"]
    if not r["brand"]:
        r["brand"] = meta.get("product:brand", "")
    if not r["brand"]:  # e.g. Sportland: brand only inside the name ("NIKE AIR MAX 90 SHOES")
        nm = N.norm_text(r["name"])
        r["brand"] = next((b for b in ("the north face", "new balance", "carhartt wip", "calvin klein", "tommy hilfiger", "levi's", "levis",
                                       "nike", "adidas", "converse", "vans", "asics", "columbia", "puma") if nm.startswith(b) or f" {b} " in f" {nm} "), "")
    if not r["color"]:  # visible "Krāsa: Melna" / "Colour: Black" on the page
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
        m = re.search(r"(?:Krāsa|Krasa|Colou?r|Цвет)\s*:\s*([A-Za-zĀ-žа-я]+(?:\s*/\s*[A-Za-zĀ-žа-я]+){0,2})", text)
        if m:
            r["color"] = m.group(1).strip()
    if not r["color"]:  # Boozt: the colour in brackets in the title ("YAS Yaslacilla Lace Long Dress - Show (Black/Black) - 71.99 €")
        t = re.search(r"<title[^>]*>[^<]*?\(([^()<]{2,40})\)[^<]*</title>", html or "", re.I)
        if t and N.norm_color(unescape(t.group(1)))[0]:
            r["color"] = unescape(t.group(1)).strip()
    if not r["color"]:  # About You: the page title starts with the colour ("Zaļš Carhartt WIP T-Krekls 'Chase' | ABOUT YOU")
        t = re.search(r"<title[^>]*>([^<]+)</title>", html or "", re.I)
        words = unescape(t.group(1)).split() if t else []
        for n in ((2, 1) if words and N.strip_accents(words[0]).lower() in ("gaisi", "tumsi", "gaiss", "tumss", "spilgti", "pastela") else (1,)):
            if len(words) > n and N.norm_color(" ".join(words[:n]))[0]:
                r["color"] = " ".join(words[:n])
                break
    if not r["sizes"]:
        for size, avail in page_sizes(html):
            ns = N.norm_size(size, cat)
            if ns:
                r["sizes"][ns] = avail or r["sizes"].get(ns, False)
    # Bestseller writes the brand's prefix into the model name ("ONLALMA Midi kleita" = ONLY Alma, "VMTESSY", "JJEBRADLEY")
    m = BESTSELLER_PREFIX.match(r["name"] or "") if N.norm_brand(r["brand"] or "") in BESTSELLER_BRANDS else None
    if m:
        r["name"] = m.group(2).capitalize() + r["name"][m.end():]
    if not r["name"] or not r["price"] or str(r["currency"]).upper() != "EUR":
        return None
    r["price"] = round(r["price"], 2)
    return r


BESTSELLER_BRANDS = {N.norm_brand(b) for b in ("ONLY", "ONLY & SONS", "VERO MODA", "JACK & JONES", "JJXX", "VILA", "PIECES", "NOISY MAY",
                                                  "JDY", "OBJECT", "SELECTED FEMME", "SELECTED HOMME", "Y.A.S", "YAS", "ONLY PLAY",
                                                  "MAMALICIOUS", "NAME IT", "ONLY CARMAKOMA", "VERO MODA CURVE", "KIDS ONLY")}
BESTSELLER_PREFIX = re.compile(r"^(ONL|ONS|VM|JJE|JJ|JPST|JOR|JCO|JX|VI|PC|NM|JDY|OBJ|SLF|SLH|YAS|KOG|CAR|ONP|MLL|NKF|NKM|NMF|NMM)([A-Z]{3,})\b")


GQL_FIELDS = ("id sku name meta_title stock_status small_image{url} categories{url_path} "
              "price_range{minimum_price{regular_price{value} final_price{value}}} "
              "... on ConfigurableProduct{configurable_options{attribute_code values{label value_index}} "
              "variants{attributes{code value_index} product{sku stock_status}}}")


def gql_record(it, cat):
    """One Magento GraphQL product as the same record parse_page() returns."""
    try:
        mp = it["price_range"]["minimum_price"]
        price, regular = float(mp["final_price"]["value"]), float(mp["regular_price"]["value"] or 0)
    except (KeyError, TypeError, ValueError):
        return None
    name = unescape(str(it.get("name") or "")).strip()
    if not name or not price:
        return None
    mt = unescape(str(it.get("meta_title") or ""))
    color = mt[len(name):].rsplit(", ", 1)[-1].strip() if mt.startswith(name) and ", " in mt[len(name):] else ""
    sku = str(it.get("sku") or "")
    # Weekend puts a two-letter brand prefix before the maker's code: NICD7782-001 is Nike CD7782-001
    mpn = sku[2:] if re.fullmatch(r"[A-Z]{2}[A-Z0-9]{3,}\d[A-Z0-9]*(?:-[A-Z0-9]+)?", sku) else sku
    sizes = {}
    labels = {}
    for o in it.get("configurable_options") or []:
        if o.get("attribute_code") == "size":
            labels = {v.get("value_index"): str(v.get("label") or "") for v in o.get("values") or []}
    for v in it.get("variants") or []:
        avail = ((v.get("product") or {}).get("stock_status") == "IN_STOCK")
        lab = next((labels.get(a.get("value_index")) for a in v.get("attributes") or [] if a.get("code") == "size"), None)
        if not lab:  # Weekend leaves attributes empty; the variant code ends with the size: NICD7782-001/36,5
            vs = str((v.get("product") or {}).get("sku") or "")
            lab = vs.rsplit("/", 1)[1] if "/" in vs else None
        if lab:
            z = N.norm_size(lab.replace(" ½", ".5").replace("½", ".5").replace(",", "."), cat)
            if z:
                sizes[z] = avail or sizes.get(z, False)
    in_stock = it.get("stock_status") == "IN_STOCK"
    crumbs = " ".join(sorted({c["url_path"] for c in it.get("categories") or [] if isinstance(c, dict) and c.get("url_path")}))[:300]
    return dict(crumbs=crumbs, name=name, brand=canon_brand("", name) or "", price=round(price, 2), old=round(regular, 2) if regular > price + 0.01 else None,
                currency="EUR", image=((it.get("small_image") or {}).get("url") or ""), gtin="", mpn=mpn, color=color,
                sizes=sizes, in_stock=in_stock)


def api_read(polite, cfg, urls, cats, max_requests):
    """{url: record} for shops read through their catalogue API, 50 products per request."""
    idre = re.compile(cfg["api_id"])
    ids = {}
    for u in urls:
        m = idre.search(u)
        if m and m.group(1) not in ids:
            ids[m.group(1)] = u
    keys, out, req = list(ids), {}, 0
    for i in range(0, len(keys), 50):
        if req >= max_requests or polite.blocks >= 2 or polite.out_of_time():
            break
        chunk = keys[i:i + 50]
        q = "{products(filter:{id:{in:%s}},pageSize:50){items{%s}}}" % (json.dumps(chunk), GQL_FIELDS)
        data = polite.post_json(cfg["base"] + "/graphql", {"query": q})
        req += 1
        if not isinstance(data, dict):
            continue
        for it in (((data.get("data") or {}).get("products") or {}).get("items") or []):
            u = ids.get(str(it.get("id")))
            if u:
                r = gql_record(it, cats.get(u) or N.guess_category(u))
                if r:
                    out[u] = r
    return out


# ----------------------------------------------------------------------------- discovery
def url_key(url):
    return N.norm_text(url).replace("_", "-")


def wanted(url, families):
    u = url_key(url)
    return [f for f in families if any(all(w in u for w in alt) for alt in KEYS.get(f, []))]


def sitemap_urls(polite, url, depth=0, budget=[0], sub=None):
    """Yields page URLs from a sitemap or sitemap index (recursive, size-capped)."""
    if depth > 3 or budget[0] > 300_000_000:
        return
    raw = polite.get(url, binary=True)
    if not isinstance(raw, (bytes, bytearray)):
        return
    budget[0] += len(raw)
    text = raw.decode("utf-8", errors="replace")
    locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", text)
    if not locs:  # plain-text sitemap: one URL per line (About You)
        locs = [l.strip() for l in text.splitlines() if l.strip().startswith("http")]
    if "<sitemapindex" in text or (locs and all(re.search(r"sitemap[^/]*\.(xml|txt)(\.gz)?$", l) for l in locs[:5])):
        if sub:  # only the Latvian market's own sitemaps of an index that lists every country's
            locs = [l for l in locs if re.search(sub, l)]
        prio = sorted(locs, key=lambda l: (0 if re.search(r"product|item|p-|pdp", l, re.I) else 1))
        for child in prio[:60]:
            yield from sitemap_urls(polite, unescape(child), depth + 1, budget, sub)
    else:
        for l in locs:
            yield unescape(l)


# Oskars' priority (27 Dec 2026): sold here almost only by Modivo and Eapavi (one company) and About You, whose size barcodes
# are the only way to compare them. Their unread addresses go first; the learned chance still decides the order among them.
FOCUS = {"ralph-lauren", "karl-lagerfeld", "michael-kors", "hugo", "boss", "liu-jo"}
# words of addresses that say what kind of item it is, not which model
STOP_WORDS = set("""apavi kleita svarki bikses dzinsi jaka krekls krekli tops topi bluze blauze dzemperis dzemperi puloveris adita adits kardigans soma
somina mugursoma josta cepure salle sals cimdi zekes zabaki puszabaki sandales kurpes laivinas laiveles kedas zemie augstie brivalaika ikdienas sporta
ziemas starpsezonu metelis mets veste zakete klasiska klasiskas standarta piegriezums komforta saurinats platas stara staras kombinezons apaksbikses
peldkostims bikini bodijs karsu maks brilles saulesbrilles pulkstenis funkcionala jostas pleca rokas makss t-krekls polokrekls sorti legingi
lv products product html women woman men man the with and for bag dress jacket trousers skirt shirt sweater knit boots shoes sneakers""".split())


class Targets:
    """Models and article codes that kaapa already lists from OTHER shops.

    Sitemap addresses that mention one of them are read first, so every run adds
    second and third prices for products people can already see, instead of
    yet another single-shop listing."""

    def __init__(self, products, shop):
        self.products, self.shop = products, shop
        self.first = {}
        self.brands = {}   # brand address words -> how many products other shops list from it
        self.big = None
        self.models = {}   # brand address words -> model names other shops list ("only" -> {("siesta",), ("nova", "life")})
        self.own = {}      # brand address words -> how many products this shop already has from it
        for p in products:
            if any(o["shop"] == shop for o in p["offers"]):
                b = slug(p.get("brand") or "")
                if b:
                    self.own[b] = self.own.get(b, 0) + 1
                continue
            if not p["offers"]:
                continue
            brand = slug(p.get("brand") or "")
            if brand:
                self.brands[brand] = self.brands.get(brand, 0) + 1
                # the model name without garment, colour and number words: shops write "Only kleita Siesta" and
                # ".../p/only/bikses-siesta-31854682"; brand + model anywhere in the address is enough to read it early
                mt = tuple(t for t in slug(p.get("name") or "").split("-")
                           if t and t not in GENERIC and t not in COLOUR_TOKS and not t.isdigit() and t not in brand.split("-"))
                if mt and len(mt) <= 2 and len("".join(mt)) >= 3:
                    self.models.setdefault(brand, set()).add(mt)
            for kind, text in (("code", p.get("code") or ""), ("name", p.get("name") or "")):
                toks = tuple(t for t in slug(text).split("-") if t)
                if not toks:
                    continue
                if kind == "name" and len(toks) == 1 and len(toks[0]) < 5:
                    toks = None  # "550" or "Gel" alone says nothing; needs the brand next to it (below)
                if toks:
                    self.first.setdefault(toks[0], []).append((toks, 3 if kind == "code" else 2, brand))
                if kind == "name" and brand:
                    bt = tuple(brand.split("-")) + tuple(t for t in slug(text).split("-") if t)
                    self.first.setdefault(bt[0], []).append((bt, 2, ""))

    def brand_weight(self, url, toks=None):
        """How many products other shops list from the brand named in the address (0 if none; brands with 20+ only)."""
        if self.big is None:
            self.big = {}
            for b, n in self.brands.items():
                bt = tuple(t for t in b.split("-") if t)
                if n >= 20 and bt:
                    self.big.setdefault(bt[0], []).append((bt, n))
        toks = toks if toks is not None else [t for t in re.sub(r"[^a-z0-9]+", "-", url.lower()).split("-") if t]
        best = 0
        for i, t in enumerate(toks):
            for bt, n in self.big.get(t, ()):
                if n > best and tuple(toks[i:i + len(bt)]) == bt:
                    best = n
        return best

    def brand_gap(self, url, toks=None):
        """Listings other shops have from the address's brand per listing this shop already has from it. About You
        (26 Dec): GUESS 4,865 elsewhere vs 215 read here, 43% of those compared; its own labels (LUNOIR, Edited,
        Bwldr) 0 elsewhere, 0% compared. High gap = pages most likely to become comparisons."""
        self.brand_weight(url, toks)  # builds self.big
        toks = toks if toks is not None else [t for t in re.sub(r"[^a-z0-9]+", "-", url.lower()).split("-") if t]
        best, best_bt = 0, None
        for i, t in enumerate(toks):
            for bt, n in self.big.get(t, ()):
                if n > best and tuple(toks[i:i + len(bt)]) == bt:
                    best, best_bt = n, bt
        if not best:
            return 0.0
        return best / (1 + self.own.get("-".join(best_bt), 0))

    def learn(self):
        """How often this shop's pages became comparisons, per brand and by how well the address names a model that an
        independent company lists. About You, 27 Dec: HUGO addresses naming a model Modivo writes in its titles
        ("kleita-kahula") matched in 39 of 49, those naming another model in 0 of 60; Michael Kors 11 of 13 against 0 of 11."""
        me, bt = Q.owner(self.shop), {}
        self.words, self.hits, self.left = {}, {}, {}
        lift, rows = {}, []
        for p in self.products:
            b = slug(p.get("brand") or "")
            mine = [o for o in p["offers"] if o["shop"] == self.shop]
            others = [o for o in p["offers"] if Q.owner(o["shop"]) != me]
            if others:
                c = self.words.setdefault(b, {})
                for t in {t for o in others for t in self._words(o.get("title") or "", b)} | set(self._words(p.get("name") or "", b)):
                    c[t] = c.get(t, 0) + 1
                if not mine:
                    self.left[b] = self.left.get(b, 0) + 1
            if mine:
                h = self.hits.setdefault(b, [0, 0])
                h[0] += 1
                h[1] += bool(others)
                rows.append((b, mine[0]["url"], bool(others)))
        n = max(1, len(rows))
        base = (sum(h for _, _, h in rows) + 5) / (n + 50)
        for b, u, h in rows:
            c = lift.setdefault(self.naming(u, b), [0, 0, 0.0])
            c[0] += 1
            c[1] += h
            c[2] += (self.hits[b][1] + 20 * base) / (self.hits[b][0] + 20)  # expected from the brand alone
        prior = {"rare": 1.8, "some": 1.5, "common": 1.2, "none": 0.9, "other": 0.4}
        self.lift = {k: (lift.get(k, [0, 0, 0.0])[1] + 10 * v) / (lift.get(k, [0, 0, 0.0])[2] + 10) for k, v in prior.items()}
        self.base = base

    @staticmethod
    def _words(text, brand):
        skip = set(brand.split("-")) | {"polo", "jeans", "sport"}
        return [t for t in slug(text).split("-") if len(t) >= 3 and t not in GENERIC and t not in COLOUR_TOKS and t not in skip
                and not (t.isdigit() and len(t) < 5)]

    def naming(self, url, brand):
        """Does the address name a model or code an independent company lists for the brand? rare / some / common word,
        "other" (it names something else), "none" (it only says "dress")."""
        ws = [w for w in self._words(re.sub(r"[-_/]\d{6,}(?:\.html)?/?$", "", url.split("//", 1)[-1].split("/", 1)[-1].rsplit("/p/", 1)[-1]), brand)]
        c = self.words.get(brand, {})
        ns = [c[w] for w in ws if w in c]
        if ns:
            return "rare" if min(ns) <= 5 else "some" if min(ns) <= 40 else "common"
        return "other" if any(w not in STOP_WORDS and not w.isdigit() for w in ws) else "none"

    def value(self, url, rank=0):
        """Expected chance that reading this address gives a comparison."""
        if not hasattr(self, "lift"):
            self.learn()
        # About You writes the brand as its own part (/p/hugo/kleita-...): a "Hugo" elsewhere is one of its own labels' model names
        seg = re.search(r"/p/([^/]+)/[^/]+$", url)
        toks = [t for t in re.sub(r"[^a-z0-9]+", "-", (seg.group(1) if seg else url).lower()).split("-") if t]
        self.brand_weight(url, toks)  # builds self.big
        best = None
        for i, t in enumerate(toks[:12]):
            for bt, n in self.big.get(t, ()):
                if (best is None or len(bt) > len(best)) and tuple(toks[i:i + len(bt)]) == bt:
                    best = bt
        if best is None:
            return 0.0
        b = "-".join(best)
        n, h = self.hits.get(b, (0, 0))
        left = self.left.get(b, 0)
        chance = (h + 20 * max(self.base, 0.15)) / (n + 20) * left / (left + 30)  # a brand nobody else has left to match: little to gain
        named = self.naming(url, b)
        return chance * self.lift[named] * (2 if rank >= 3 else 1) * (4 if b in FOCUS and named != "other" else 1)

    def score(self, url):
        toks = [t for t in re.sub(r"[^a-z0-9]+", "-", url.lower()).split("-") if t]
        best = 0
        for i, t in enumerate(toks):
            for seq, sc, _ in self.first.get(t, ()):
                if sc > best and tuple(toks[i:i + len(seq)]) == seq:
                    best = sc
                    if best == 3:
                        return 3
        if not best and self.models:  # brand and model name both in the address
            ts = set(toks)
            for b, ms in self._brands_in(toks):
                for m in ms:
                    if m[0] in ts and any(tuple(toks[j:j + len(m)]) == m for j in range(len(toks))):
                        return 2
        if not best and self.brand_weight(url, toks):  # an item of a brand other shops sell may well be one of theirs
            best = 1
        return best

    def _brands_in(self, toks):
        """(brand, models) for every brand of self.models whose address words appear in toks."""
        if not hasattr(self, "_mfirst"):
            self._mfirst = {}
            for b, ms in self.models.items():
                bt = tuple(t for t in b.split("-") if t)
                if bt:
                    self._mfirst.setdefault(bt[0], []).append((bt, b, ms))
        out = []
        for i, t in enumerate(toks):
            for bt, b, ms in self._mfirst.get(t, ()):
                if tuple(toks[i:i + len(bt)]) == bt:
                    out.append((b, ms))
        return out


COLOUR_TOKS = {t for c, ws in N.COLOR_WORDS.items() for w in list(ws) + [c] for t in slug(w).split("-") if t} | {
    "gaisi", "tumsi", "regular", "fit", "slim", "wide", "leg", "straight", "relaxed", "loose", "oversized", "skinny", "high", "waist"}
WOMEN_RX = re.compile(r"kleit|dress|svark|skirt|bikse|trouser|pants|dzins|jeans|denim|blauz|bluz|blouse|tops?-|topi|jump|kombinez", re.I)
CAT_RX = re.compile(r"apav|sneaker|shoe|kedas|boot|zabak|jaka|jacket|parka|puffer|hood|dzemper|sweat|fleece|metel|coat|krekl|shirt", re.I)


LISTING_PAGES = min(1200, max(160, int(160 * SHOP_BUDGET / (38 * 60))))  # category pages per run (about 70 product links each)


def listing_urls(shop, cfg, polite, pat, seen, targets):
    """Product links from a shop's category pages, for shops without a sitemap. Products other shops list come first."""
    home = polite.get(cfg.get("home") or cfg["base"] + "/")
    if not isinstance(home, str):
        return []
    rx = re.compile(cfg["listing"])
    link_rx, page_fmt = cfg.get("link_rx", r'href="(/p/[^"#?]+)"'), cfg.get("page_fmt", "?p={n}")
    cats = list(dict.fromkeys(h for h in re.findall(r'href="(/[^"#?]+)"', home) if rx.match(h)))
    want = re.compile(r"snik|sport|kedas|apav|zabak|dzins|jak|dzemper|hood|virie|vira|unisex|krekl|bikse|kleit|metel|apgerb|sievie|apgērb|/woman/", re.I)
    cats.sort(key=lambda c: (0 if want.search(c) else 1, c.count("/")))
    links, pages = {}, 0
    for c in cats:
        for n in range(1, 41):
            if pages >= LISTING_PAGES or polite.blocks >= 2 or polite.out_of_time():
                break
            html = polite.get(cfg["base"] + c + (page_fmt.format(n=n) if n > 1 else ""))
            pages += 1
            if not isinstance(html, str):
                break
            new = 0
            for h in re.findall(link_rx, html):
                u = cfg["base"] + h
                if pat.match(u) and u not in seen and u not in links:
                    links[u] = targets.score(u) if targets else 0
                    new += 1
            if not new:
                break
        if pages >= LISTING_PAGES:
            break
    log(shop, f"category pages read: {pages}, product links: {len(links)}, already listed elsewhere: {sum(1 for v in links.values() if v >= 2)}")
    return sorted(links, key=lambda u: -links[u])


def discover(shop, cfg, polite, families, seen, targets=None):
    found = {}
    host = re.escape(re.sub(r"^https?://", "", cfg["base"]))
    pat = re.compile(cfg.get("product") or rf"^https?://{host}{re.escape(cfg.get('path', '/'))}[^?#]*[a-z0-9][^?#]*$", re.I)
    sitemaps = cfg.get("sitemaps") or []
    if sitemaps == "robots":  # the shop lists its sitemaps in robots.txt
        try:
            sitemaps = list(dict.fromkeys(polite.rp.site_maps() or []))
        except Exception:
            sitemaps = []
        if not sitemaps:
            sitemaps = [cfg["base"] + "/sitemap.xml"]
        log(shop, f"sitemaps from robots.txt: {len(sitemaps)}")
    if sitemaps:
        # Every product address in the sitemaps is looked at (About You lists ~340,000, sorted by brand: stopping
        # early meant never reaching ONLY, Vero Moda or Tommy Hilfiger). What gets read first:
        # brands with the biggest gap between listings elsewhere and listings already read here, addresses naming a
        # product other shops list ahead within that, women's clothing first; brands nobody else sells last (order())
        extra, rank, seen_urls = {}, {}, 0
        key = re.compile(cfg["key"]) if cfg.get("key") else None  # shops with one address per size: one per style and colour is enough
        keys = {m.group(1) for m in (key.search(u) for u in seen) if m} if key else set()
        for sm in sitemaps[:6]:
            for u in sitemap_urls(polite, sm, budget=[0], sub=cfg.get("sub")):
                if polite.out_of_time():
                    break
                seen_urls += 1
                if not pat.match(u) or u in seen or u in found or u in extra:
                    continue
                if key:
                    k = key.search(u)
                    if not k or k.group(1) in keys:
                        continue
                    keys.add(k.group(1))
                fams = wanted(u, families)
                if fams:
                    found[u] = fams
                    continue
                sc = targets.score(u) if targets else 0
                if sc >= 2 or (sc == 1 and len(extra) < 250000) or (len(extra) < 20000 and (cfg.get("all_pages") or url_has_brand(u))):
                    extra[u], rank[u] = [], sc
        log(shop, f"sitemap addresses: {seen_urls}, pages for products other shops already list: {sum(1 for v in rank.values() if v >= 2)}, "
                  f"of brands they sell: {sum(1 for v in rank.values() if v == 1)}")

        def order(u):
            # pages most likely to become a comparison first (learned from what this shop's pages gave so far), see Targets.value
            t = N.norm_text(u)
            women, wear = WOMEN_RX.search(t), CAT_RX.search(t)
            if not targets:
                return (-rank[u], 0 if women else 1 if wear else 2)
            return (-targets.value(u, rank[u]) * (1.3 if women else 1.1 if wear else 1), -rank[u])
        for u in sorted(extra, key=order):
            found.setdefault(u, [])
    if cfg.get("listing"):
        found.update({u: [] for u in listing_urls(shop, cfg, polite, pat, seen, targets) if u not in found})
    if cfg.get("women"):  # the shop's own search, best pages only; another part of the list each run
        turn = int(time.time() // 18000) * WOMEN_Q_PER_RUN % len(WOMEN_Q)
        for q in (WOMEN_Q + WOMEN_Q)[turn:turn + WOMEN_Q_PER_RUN]:
            tpl = cfg["search"][0 if q.endswith("zābaki") else 1]
            html = polite.get(tpl.format(q=urllib.request.quote(q)))
            if not isinstance(html, str):
                continue
            hits = [cfg["base"] + h if h.startswith("/") else h for h in
                    re.findall(r'"((?:https://www\.zalando\.lv)?/[a-z0-9-]+-[a-z0-9]{9}-[a-z0-9]{3}\.html)', html)]
            hits = [u for u in dict.fromkeys(hits) if u not in seen and u not in found and pat.match(u)]
            log(shop, f"search {q!r}: {len(hits)} new products")
            for u in hits[:20]:
                found[u] = []
        return found
    for tpl in cfg.get("search", []):
        for fam, q in SEARCH_Q.items():
            if fam not in families:
                continue
            html = polite.get(tpl.format(q=urllib.request.quote(q)))
            if not isinstance(html, str):
                continue
            for u in set(re.findall(r'https://www\.zalando\.lv/[a-z0-9-]+-[a-z0-9]{9}-[a-z0-9]{3}\.html', html)) | {
                    cfg["base"] + p for p in re.findall(r'href="(/[a-z0-9-]+-[a-z0-9]{9}-[a-z0-9]{3}\.html)"', html)}:
                if u not in seen and pat.match(u):
                    fams = wanted(u, families) or [fam]
                    found[u] = fams
    return found


# ----------------------------------------------------------------------------- main
def fill_codes(products):
    """Products made before their brand's code format was known (Geox, 25 Dec) get the maker's code from their first or
    proven listings, as the page build does, so a shop that writes the code another way still finds them by it."""
    from catalog import article_code
    n = 0
    for p in products:
        if p.get("offers") and not p.get("code"):
            texts = [x for o in p["offers"] if o is p["offers"][0] or o.get("match") in ("A", "B")
                     for x in (o.get("mpn", ""), o.get("title", ""), o.get("url", ""))]
            c = article_code(N.norm_brand(p.get("brand", "")), *texts)
            if c:
                p["code"], n = c, n + 1
    return n


def run(shops, max_pages):
    pj = store.load(DATA)
    products = pj["products"]
    fill_codes(products)
    state_path = os.path.join(DATA, "reader-state.json")
    state = json.load(open(state_path, encoding="utf-8")) if os.path.exists(state_path) else {}
    families = sorted({p["fam"] for p in products if not p.get("auto")})
    by_brand = {}
    for p in products:
        by_brand.setdefault(N.norm_brand(p["brand"]), []).append(p)
    ean_index = {e: p for p in products for e in (p.get("eans") or [])}  # barcode -> product, for exact matches across shops
    stats = {}

    def work(shop):
        cfg = SHOPS[shop]
        polite = Polite(shop, cfg)
        st = state.setdefault(shop, {"nomatch": {}})
        if cfg.get("rules") and st.get("rules") != cfg["rules"]:  # the shop is read another way now: pages set aside earlier get a new chance
            st["nomatch"], st["rules"] = {}, cfg["rules"]
        cutoff = (date.today() - timedelta(days=30)).isoformat()
        st["nomatch"] = {u: d for u, d in st["nomatch"].items() if d >= cutoff}
        s = dict(refreshed=0, new=0, gone=0, failed=0, discovered=0, blocked=False, robots_ok=polite.ok)
        if not polite.ok:
            stats[shop] = s
            return []
        known = [(p, o) for p in products for o in p["offers"] if o["shop"] == shop]
        # prices people compare are re-checked first, then the rest, oldest first (shops that cut us off still rotate through all)
        known.sort(key=lambda x: (0 if len(Q.owners_of(x[0])) > 1 and (x[1].get("checked") or "") < TODAY else 1, x[1].get("checked") or ""))
        noprice, unpriced = st.get("noprice") or {}, []
        known_urls = {o["url"] for _, o in known}
        results = []
        partial[shop] = results  # kept even if this shop is cut off by the time limit
        last_ck = [time.time()]

        def checkpoint():
            """Long jobs save what they have every 10 minutes: a job that is stopped keeps its pages."""
            if OUT and time.time() - last_ck[0] > 600:
                last_ck[0] = time.time()
                s["pages"] = polite.count
                ck_stats[shop] = dict(s, partial=True)
                try:  # every shop of this job in one file (shops share OUT); a failed save must never end the shop's work
                    with _dump_lock:
                        everything = [x for sh in list(partial) for x in list(partial[sh])]
                        dump_results(OUT, everything, dict(ck_stats), {sh: state.get(sh, {"nomatch": {}}) for sh in list(partial)})
                except Exception as e:
                    log(shop, f"checkpoint not saved: {type(e).__name__}: {e}")
        browser = Browser() if cfg["render"] == "browser" else None  # one browser per shop thread
        fetch = (lambda u: browser.html(polite, u)) if browser else polite.get
        static_misses = [0]

        def maybe_switch(html, r):
            """render="auto": if plain pages carry no product data, read the rest with a browser (max 3 at once)."""
            nonlocal browser, fetch
            if cfg["render"] != "auto" or browser is not None:
                return
            static_misses[0] = 0 if r else static_misses[0] + (1 if isinstance(html, str) else 0)
            if static_misses[0] >= 8 and _browser_slots.acquire(blocking=False):
                log(shop, "pages need JavaScript: switching to the browser")
                browser = Browser()
                fetch = (lambda u: browser.html(polite, u))

        share = cfg.get("refresh", REFRESH_SHARE)
        refresh_cap = int(max_pages * share)
        refresh_deadline = polite.deadline - SHOP_BUDGET * (1 - share)
        api = cfg.get("api") == "magento_gql"
        if api:
            if not st.get("api"):  # pages marked unreadable before the API reader existed get another chance
                st["nomatch"], st["api"] = {}, 1
            pre = api_read(polite, cfg, [o["url"] for _, o in known], {o["url"]: p["cat"] for p, o in known}, refresh_cap)
            for p, o in known:
                r = pre.get(o["url"])
                if r:
                    results.append(("refresh", p, o, r, None))
                    s["refreshed"] += 1
                else:
                    s["failed"] += 1
            known = []
        # A shop-wide sale moves thousands of prices at once, also those read this morning. A few freshly read offers are
        # tried first; if many of them moved, the run goes to re-reading: compared items first, those read today too.
        sale = st.get("sale") if (st.get("sale") or {}).get("day") == TODAY else None
        reread, early = set((sale or {}).get("read") or []), set()
        if not api and len(known) >= 1000 and cfg.get("delay", 0) <= 5:
            fresh = [x for x in known if (x[1].get("checked") or "") >= (date.today() - timedelta(days=1)).isoformat()
                     and x[1].get("price") and page_no(x[1]["url"]) not in reread]
            pairs = []
            for p, o in random.sample(fresh, min(SALE_SAMPLE, len(fresh))):
                if polite.blocks >= 2 or polite.out_of_time():
                    break
                html = fetch(o["url"])
                r = parse_page(html, o["url"], p["cat"]) if isinstance(html, str) else None
                if r and r.get("price"):
                    pairs.append((o["price"], r["price"]))
                    results.append(("refresh", p, o, r, None))
                    s["refreshed"] += 1
                    early.add(o["url"])
            if sale_on(pairs):
                sale = sale or {"day": TODAY}
            s["moved"] = f"{sum(abs(b - a) > .03 * a for a, b in pairs)}/{len(pairs)}"
            log(shop, f"prices moved since the last reading: {s['moved']}" + (", a shop-wide sale: re-reading first" if sale else ""))
        if sale:
            s["sale"] = True
            share = max(share, SALE_SHARE)
            refresh_cap, refresh_deadline = int(max_pages * share), polite.deadline - SHOP_BUDGET * (1 - share)
            reread |= {page_no(u) for u in early}
            known.sort(key=lambda x: (page_no(x[1]["url"]) in reread, 0 if len(Q.owners_of(x[0])) > 1 else 1, x[1].get("checked") or ""))
        for p, o in known:  # 1. refresh existing offers (oldest first), leaving time to find new products
            if polite.count >= refresh_cap or polite.blocks >= 2 or time.time() > refresh_deadline:
                break
            if noprice.get(o["url"]) == TODAY:
                continue
            if o["url"] in early or (page_no(o["url"]) in reread if sale else o.get("checked") == TODAY and "gtins" in o):
                continue  # read today already: once a day is enough, the time goes to finding new products
            checkpoint()
            html = fetch(o["url"])
            if isinstance(html, dict) and html.get("gone"):
                results.append(("gone", p, o, None, None))
                s["gone"] += 1
                continue
            r = parse_page(html, o["url"], p["cat"])
            if r:
                results.append(("refresh", p, o, r, None))
                s["refreshed"] += 1
                if sale:
                    reread.add(page_no(o["url"]))
            else:
                s["failed"] += 1
                if isinstance(html, str):
                    unpriced.append((p, o))
                if s["failed"] <= 2:
                    log(shop, f"could not read price on {o['url'][:90]} (got {'page' if isinstance(html, str) else html!r:.20})")

        # A page that answers but has no price is a sold-out item (About You sends a "product unavailable" page, ~1,500 a run).
        # Seen on two different days: the offer goes, instead of staying for a month with its old price. Not when most pages
        # of the shop fail: then the shop changed its pages, and nothing is removed.
        if unpriced and s["refreshed"] >= 50 and s["refreshed"] >= 0.3 * len(unpriced):
            for p, o in unpriced:
                if noprice.get(o["url"], TODAY) < TODAY:
                    results.append(("gone", p, o, None, None))
                    s["gone"] += 1
                    noprice.pop(o["url"], None)
                else:
                    noprice[o["url"]] = TODAY
        recent = (date.today() - timedelta(days=STALE_DAYS)).isoformat()
        st["noprice"] = {u: d for u, d in noprice.items() if d >= recent}
        st.pop("sale", None)
        if sale:
            st["sale"] = {"day": TODAY, "read": sorted(reread, key=str)}

        if polite.count < max_pages and polite.blocks < 2 and not polite.out_of_time():  # 2. discover new offers
            cand = discover(shop, cfg, polite, families, known_urls | set(st["nomatch"]), Targets(products, shop))
            s["discovered"] = len(cand)
            if api:
                pre = api_read(polite, cfg, list(cand), {}, max(0, max_pages - polite.count))
                cand = {u: f for u, f in cand.items() if u in pre}
            for u, fams in cand.items():
                if not api and (polite.count >= max_pages or polite.blocks >= 2 or polite.out_of_time()):
                    break
                checkpoint()
                fam_products = [p for p in products if p["fam"] in fams]
                cat = fam_products[0]["cat"] if fam_products else N.guess_category(u)
                if api:
                    html, r = "", pre.get(u)
                else:
                    html = fetch(u)
                    r = parse_page(html, u, cat)
                    maybe_switch(html, r)
                if not r:
                    s["unreadable"] = s.get("unreadable", 0) + 1
                    if s["unreadable"] <= 2:
                        log(shop, f"no price data on {u[:90]} (got {'page' if isinstance(html, str) else html!r:.20})")
                    if isinstance(html, str):
                        st["nomatch"][u] = TODAY
                    continue
                row = dict(name=r["name"], url=u, price=r["price"], old=None, image=r["image"], brand=r["brand"],
                           ean=r["gtin"], eans=r.get("gtins") or [], mpn=r["mpn"], color=r["color"], category="", stock="")
                hit = next((ean_index[e] for e in row["eans"] if e in ean_index), None)  # a size barcode another shop already lists
                if hit is not None:
                    p, tier, why = hit, "A", f"Same barcode {next(e for e in row['eans'] if e in ean_index)}"
                else:
                    p, tier, why = match(row, fam_products or products) if fam_products else (None, None, None)
                if p is None:
                    p, tier, why = match(row, by_brand.get(N.norm_brand(r["brand"]), products) if r["brand"] else products)
                if p is not None and any(x["shop"] == shop and x["url"] != u for x in p["offers"]):
                    # this shop already sells that product on another page: this page is another colour or item
                    # (Bestseller pages listed every colour's barcodes until 25 Dec), so it starts its own product
                    s["same_shop"] = s.get("same_shop", 0) + 1
                    p = None
                if p is None:  # not on kaapa yet: becomes a new product if it can be described exactly
                    np_, reason = make_product(r, u, set(), allow_unlisted=bool(r.get("gtins")) or bool(cfg.get("unlisted")))
                    if np_ is None:
                        s["skipped"] = s.get("skipped", 0) + 1
                        if s["skipped"] <= 3:
                            log(shop, f"not added ({reason}): {r['brand']!r} {r['name'][:60]!r} colour={r['color']!r}")
                        st["nomatch"][u] = TODAY
                        continue
                    results.append(("create", np_, dict(shop=shop, title=r["name"], url=u, match="N", why="Read from the shop's page", crumbs=r.get("crumbs", "")), r, row))
                    s["created"] = s.get("created", 0) + 1
                    continue
                results.append(("new", p, dict(shop=shop, title=r["name"], url=u, match=tier, why=why, crumbs=r.get("crumbs", "")), r, row))
                s["new"] += 1
        if browser:
            browser.close()
            if cfg["render"] == "auto":
                _browser_slots.release()
        s["blocked"] = polite.blocks >= 2
        s["pages"] = polite.count
        stats[shop] = s
        log(shop, f"done: {s}")
        return results

    partial, ck_stats = {}, {}
    ex = ThreadPoolExecutor(max_workers=len(shops))
    futs = {ex.submit(work, sh): sh for sh in shops}
    done, late = wait(futs, timeout=SHOP_BUDGET + 8 * 60)  # a hung page must not take the whole day's work down
    all_results = []
    for f in done:
        try:
            all_results += f.result()
        except Exception as e:
            kept = list(partial.get(futs[f], []))
            print(f"[{futs[f]}] failed: {type(e).__name__}: {e}; keeping the {len(kept)} pages it read")
            all_results += kept
    for f in late:
        kept = list(partial.get(futs[f], []))
        print(f"[{futs[f]}] did not finish in time; keeping the {len(kept)} pages it read before the cut-off")
        all_results += kept
        stats.setdefault(futs[f], {})["late"] = True
    ex.shutdown(wait=False, cancel_futures=True)
    if OUT:  # one job per shop: hand the results to the merge job
        with _dump_lock:
            dump_results(OUT, all_results, stats, {sh: state.get(sh, {"nomatch": {}}) for sh in shops})
        print(f"results saved to {OUT}: {len(all_results)}")
        return
    finish(pj, products, all_results, stats, state, state_path)



def fix_by_barcodes(p):
    """A product with a re-read multi-colour page (its sizes now complete and its own colour only): offers sharing
    barcodes form groups; the biggest group is the product (a tie goes to the earliest offer). Barcode or maker-code
    matches whose barcodes are all outside it are another colour or item: detached, to be matched again. Name matches
    without barcodes stay. The product's barcodes are rebuilt from what is left."""
    withg = [o for o in p["offers"] if o.get("gtins")]
    groups = []
    for o in withg:
        g = set(o["gtins"])
        hit = [k for k in groups if k[0] & g]
        merged = [g, [o]]
        for k in hit:
            merged[0] |= k[0]
            merged[1] += k[1]
            groups.remove(k)
        groups.append(merged)
    if len(groups) > 1:
        order = {id(o): i for i, o in enumerate(p["offers"])}
        f0 = p["offers"][0]
        own = [k for k in groups if any(o is f0 for o in k[1])]
        best = own[0] if own else max(groups, key=lambda k: (len(k[1]), -min(order[id(o)] for o in k[1])))
        keep_ids = {id(o) for o in best[1]}
        keep = []
        for o in p["offers"]:
            if o.get("gtins") and id(o) not in keep_ids:
                print(f"[{o['shop']}] shares no barcode with the rest of {p['id']}: detached, will be matched again")
                continue
            keep.append(o)
        if keep:
            p["offers"] = keep
    first = p["offers"][0] if p["offers"] else None
    p["eans"] = sorted({e for o in p["offers"] if o is first or o.get("match") in ("A", "B") for e in (o.get("gtins") or [])})

def mark_sale(products, all_results, state):
    """A shop-wide sale is on: its offers not read since it began say so on the site ("sale": 1) until they are."""
    on = {sh: set(st["sale"].get("read") or []) for sh, st in state.items() if isinstance(st, dict) and (st.get("sale") or {}).get("day") == TODAY}
    for kind, _, o, *_ in all_results:
        if kind in ("new", "refresh") and o and o.get("shop") in on:
            on[o["shop"]].add(page_no(o["url"]))
    n = 0
    for p in products if on else []:
        for o in p["offers"]:
            if o["shop"] in on and page_no(o["url"]) not in on[o["shop"]]:
                o["sale"] = 1
                n += 1
    if on:
        print(f"shop-wide sale at {', '.join(on)}: {n} offers not read since it began are marked")


def finish(pj, products, all_results, stats, state, state_path):
    """Applies read results to the catalogue and writes products.json and the reader state."""

    ids = {p["id"] for p in products}
    by_brand = {}
    for x in products:
        by_brand.setdefault(N.norm_brand(x["brand"]), []).append(x)
    for i, (kind, p, o, r, row) in enumerate(all_results):  # new products: join one another across shops, or start a product
        if kind != "create":
            continue
        brand_list = by_brand.get(N.norm_brand(p["brand"]), [])
        q, tier, why = match(row, brand_list)
        if q is not None and any(x["shop"] == o["shop"] and x["url"] != o["url"] for x in q["offers"]):
            q = None  # its shop already sells that product on another page: another colour or item, so its own product
        if q is not None:
            o.update(match=tier, why=why)
            all_results[i] = ("new", q, o, r, row)
        elif len(products) < MAX_PRODUCTS:
            p, why_not = make_product(r, o["url"], ids, allow_unlisted=bool(r.get("gtins")) or bool(SHOPS.get(o["shop"], {}).get("unlisted")))
            if p is None:
                print(f"[{o['shop']}] merge could not add {(r.get('name') or '')[:60]!r}: {why_not}")  # the shop job could describe it but the merge cannot (rules changed meanwhile): skip, never stop the merge
                all_results[i] = ("skip", None, o, r, row)
                continue
            ids.add(p["id"])
            products.append(p)
            by_brand.setdefault(N.norm_brand(p["brand"]), []).append(p)
            all_results[i] = ("new", p, o, r, row)
        else:
            all_results[i] = ("skip", p, o, r, row)

    for kind, p, o, r, row in all_results:  # apply on the main thread
        if kind == "skip":
            continue
        if kind == "refresh" and o.get("match") == "N" and o is not p["offers"][0] and family_only(p["name"], p["brand"]):
            print(f"[{o['shop']}] dropping name-only match to an ambiguous model name: {p['name']!r} <- {(r['name'] or '')[:60]!r}")
            p["offers"] = [x for x in p["offers"] if x is not o]
            continue
        # (never the product's first offer: the product was made from that very page, so its own wording cannot contradict it;
        # until 27 Dec ~2,700 items a run were thrown away here and had to be found again)
        if kind == "refresh" and o.get("match") == "N" and o is not p["offers"][0] and variant_conflict(p["name"], r["name"] or o.get("title", ""), o["url"]):
            print(f"[{o['shop']}] dropping earlier match, shop name shows a different variant: {r['name'][:70]!r}")
            p["offers"] = [x for x in p["offers"] if x is not o]
            continue
        if kind == "gone":
            p["offers"] = [x for x in p["offers"] if x is not o]
            continue
        others = sorted(x["price"] for x in p["offers"] if x is not o and x.get("price"))
        if others and o.get("match", "N") == "N":
            mid = others[len(others) // 2]
            if not (0.6 * mid <= r["price"] <= 1.7 * mid):
                print(f"[{o['shop']}] price {r['price']} too far from {mid} for {p['id']}: treating as a different variant")
                if kind == "refresh":
                    p["offers"] = [x for x in p["offers"] if x is not o]
                continue
        if kind == "new":
            if any(x["shop"] == o["shop"] for x in p["offers"]):
                continue  # one offer per shop per product: keep the existing one
            p["offers"].append(o)
        if o.get("price") and r["price"] != o["price"] and o.get("ref") and r["price"] >= o["ref"]:
            o["ref"] = None
        o.update(price=r["price"], checked=TODAY, how="reader", title=r["name"] or o.get("title", ""), crumbs=r.get("crumbs") or o.get("crumbs", ""))
        o.pop("sale", None)
        if r["in_stock"] is not None:
            o["inStock"] = r["in_stock"]
        if r["sizes"]:
            o["sizes"] = r["sizes"]
        if r["image"]:
            o["image"] = r["image"]
            if not p.get("image"):
                p["image"] = r["image"]
        if r.get("shade"):
            o["shade"] = r["shade"]
        if r.get("own_colour"):  # page of a multi-colour group: its own sizes only, even if that leaves none
            o["gtins"] = r.get("gtins") or []
            o["colourfix"] = 1
        else:
            o["gtins"] = r.get("gtins") or o.get("gtins") or []
        if r.get("mpn"):
            o["mpn"] = str(r["mpn"])[:60]  # the maker's article number as the shop gives it (Weekend: "12293763-ODYSSEYGRAY...")
        if r.get("own_colour") and r.get("gtins") and o is p["offers"][0] and p.get("auto") and r.get("color"):
            c1, c2 = N.norm_color(r["color"])  # the product was made from this page: it takes the page's own colour
            if c1:
                p["color"] = f"{c1}/{c2}" if c2 else c1
                p["hex"] = HEX.get(c1, p.get("hex"))
        if r.get("gtins") and (o is p["offers"][0] or o.get("match") in ("A", "B")):
            p["eans"] = sorted(set(p.get("eans") or []) | set(r["gtins"]))

    mark_sale(products, all_results, state)
    for p in products:  # barcodes once a multi-colour page is re-read: rebuilt from the offers, so other colours' ones go
        if any(o.get("colourfix") for o in p["offers"]):
            fix_by_barcodes(p)

    cutoff = (date.today() - timedelta(days=STALE_DAYS)).isoformat()
    for p in products:  # offers nobody could confirm for a month are removed; empty automatic products too
        p["offers"] = [o for o in p["offers"] if (o.get("checked") or TODAY) >= cutoff]
    for p in products:  # a shop item of another kind (shoes in a jacket, a hoodie in a pair of jeans) is never the same product
        if len(p["offers"]) > 1:
            p["offers"] = [o for o in p["offers"] if N.same_kind(category(o.get("title", ""), o.get("url", "")), p["cat"])] or p["offers"][:1]
    pj["products"] = products = [p for p in products if p["offers"] or not p.get("auto")]
    for p in products:  # automatic products: keep names and categories in step with the latest cleaning rules
        if p.get("auto") and p["offers"]:
            t = p["offers"][0].get("title", "")
            nm = model_name(t, canon_brand(p["brand"], t) or "")
            p["name"] = nm  # empty when the shop title holds no model name ("ADIDAS WOMEN"): removed below
            p["cat"] = category(t, p["offers"][0]["url"])
            if nm:
                p["fam"] = family(canon_brand(p["brand"], t) or p["brand"].lower(), nm, p["cat"])
    products[:] = [p for p in products if not p.get("auto") or (p["name"] and p["cat"] in ("shoes", "jeans", "jacket", "hoodie", "apparel"))]
    for p in products:  # the product photo must come from one of its current offers (not from a removed wrong match)
        imgs = [o["image"] for o in p["offers"] if o.get("image")]
        if imgs and p.get("image") not in imgs:
            p["image"] = imgs[0]
    pj["updated"] = TODAY
    pj["reader"] = {"date": TODAY, "shops": stats}
    store.save(DATA, pj)
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, separators=(",", ":"))
    print(json.dumps(stats, indent=1))


def dump_results(path, results, stats, state_part):
    """Results of one shop job as plain JSON: existing products and offers by id and address, new ones in full."""
    out = []
    for kind, p, o, r, row in list(results):
        if kind in ("refresh", "gone"):
            out.append({"k": kind, "pid": p["id"], "shop": o["shop"], "url": o["url"], "r": r})
        elif kind == "new":
            out.append({"k": "new", "pid": p["id"], "o": o, "r": r, "row": row})
        elif kind == "create":
            out.append({"k": "create", "p": p, "o": o, "r": r, "row": row})
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"date": TODAY, "stats": stats, "state": state_part, "results": out}, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, path)


def apply_files(folder):
    """The merge job: applies every shop job's results to the latest catalogue in one go."""
    pj = store.load(DATA)
    products = pj["products"]
    state_path = os.path.join(DATA, "reader-state.json")
    state = json.load(open(state_path, encoding="utf-8")) if os.path.exists(state_path) else {}
    by_id = {p["id"]: p for p in products}
    stats, all_results, lost = {}, [], 0
    files = sorted(glob.glob(os.path.join(folder, "**", "*.json"), recursive=True))
    for path in files:
        try:
            d = json.load(open(path, encoding="utf-8"))
        except Exception as e:
            print(f"{path}: unreadable ({e}); skipped")
            continue
        stats.update(d.get("stats") or {})
        for sh, st in (d.get("state") or {}).items():
            state[sh] = st
        for x in d.get("results") or []:
            k = x.get("k")
            if k in ("refresh", "gone", "new"):
                p = by_id.get(x["pid"])
                if p is None:  # the product left the catalogue meanwhile
                    lost += 1
                    continue
                if k == "new":
                    all_results.append(("new", p, x["o"], x["r"], x["row"]))
                    continue
                o = next((o for o in p["offers"] if o["url"] == x["url"] and o["shop"] == x["shop"]), None)
                if o is None:
                    lost += 1
                    continue
                all_results.append((k, p, o, x.get("r"), None))
            elif k == "create":
                all_results.append(("create", x["p"], x["o"], x["r"], x["row"]))
    print(f"applying {len(all_results)} results from {len(files)} shop files ({lost} referred to listings no longer there)")
    finish(pj, products, all_results, stats, state, state_path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shops", default=",".join(SHOPS))
    ap.add_argument("--max", type=int, default=MAX_PAGES)
    ap.add_argument("--out", help="write results to this file (one job per shop) instead of products.json")
    ap.add_argument("--apply", help="apply all result files in this folder to products.json")
    a = ap.parse_args()
    if a.apply:
        apply_files(a.apply)
    else:
        OUT = a.out
        run([s for s in a.shops.split(",") if s in SHOPS], a.max)
    sys.stdout.flush()
    os._exit(0)  # do not wait for a browser thread that is still stuck
