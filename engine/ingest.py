"""
Ingest: get offers from each shop.

Use official product feeds wherever possible – they are legal, stable and carry
the EAN, which makes matching exact. Scraping should be the last resort: it breaks
often, and most shops' terms forbid it.

  Shop        Realistic source                                  EAN in feed?
  Zalando     Affiliate feed via Awin / Zalando Partner Program  yes (usually)
  About You   Affiliate feed via Awin / Tradedoubler            yes (usually)
  Sportland   Partner feed (Baltic sports chain)               mostly
  Riga stores Partner feed of in-store price + stock           via article no.
  Others      Awin, Tradedoubler, CJ, Admitad feeds             mostly

Feeds differ in column names; FEED_MAPS maps each one to our fields.
Run:  python ingest.py sample_feeds/*.csv --images images/  -> catalog.pkl
"""
from __future__ import annotations

import argparse
import csv
import os
import pickle
import sys
from pathlib import Path

from matcher.match import Offer, cluster, prepare
from matcher.vision import Embedder

# columns of an Awin-style feed (default) – override per shop where it differs
DEFAULT_MAP = {
    "id": "aw_product_id", "title": "product_name", "brand": "brand_name", "color": "colour",
    "price": "search_price", "old_price": "rrp_price", "currency": "currency",
    "url": "aw_deep_link", "image": "merchant_image_url", "mpn": "mpn",
    "size": "size", "ean": "ean", "stock": "in_stock",
}
FEED_MAPS = {
    "zalando": DEFAULT_MAP,
    "aboutyou": DEFAULT_MAP,
    "sportland": {**DEFAULT_MAP, "id": "article_id", "title": "name", "brand": "brand",
                   "price": "price", "url": "link", "image": "image", "stock": "available"},
}


def read_feed(path: str, shop: str, image_dir: str | None = None) -> list[Offer]:
    """Feeds have one row per SIZE. Group rows into one Offer per (shop product)."""
    m = FEED_MAPS.get(shop, DEFAULT_MAP)
    offers: dict[str, Offer] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pid = r[m["id"]].split("-sz")[0]  # strip size suffix if the shop adds one
            o = offers.get(pid)
            if o is None:
                img = r.get(m["image"]) or None
                if img and image_dir and not img.startswith("http"):
                    img = os.path.join(image_dir, img)
                o = offers[pid] = Offer(
                    shop=shop, shop_id=pid, title=r[m["title"]], brand_raw=r[m["brand"]],
                    color_raw=r.get(m["color"], ""), price=float(r[m["price"]]),
                    old_price=float(r[m["old_price"]]) if r.get(m["old_price"]) else None,
                    currency=r.get(m["currency"], "EUR"), url=r[m["url"]], image=img,
                    mpn=r.get(m["mpn"]) or None)
            size = r.get(m["size"], "")
            if size:
                o.sizes[size] = r.get(m["stock"], "1") in ("1", "true", "yes", "True")
                if r.get(m["ean"]):
                    o.gtins[size] = r[m["ean"]]
            o.price = min(o.price, float(r[m["price"]]))
    return list(offers.values())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("feeds", nargs="+", help="files named <shop>.csv")
    ap.add_argument("--images", default=None)
    ap.add_argument("--out", default="catalog.pkl")
    ap.add_argument("--no-vision", action="store_true")
    a = ap.parse_args(argv)
    emb = None if a.no_vision else Embedder()
    offers = []
    for p in a.feeds:
        shop = Path(p).stem
        offers += [prepare(o, emb) for o in read_feed(p, shop, a.images)]
    products = cluster(offers, emb)
    with open(a.out, "wb") as f:
        pickle.dump(products, f)
    multi = [p for p in products if len(p.offers) > 1]
    print(f"{len(offers)} offers -> {len(products)} products, {len(multi)} found in 2+ shops", file=sys.stderr)
    return products


if __name__ == "__main__":
    main()
