"""The catalogue on disk: data/products/ in parts, because GitHub refuses any file over 100 MB.

load(DATA) -> the catalogue dict ({"updated", "products": [...], ...}), from data/products/ or the old data/products.json
save(DATA, pj) -> writes data/products/index.json (everything except the products) and part-00.json, part-01.json, ...
                  (each under ~40 MB, products kept in order), then removes data/products.json and parts no longer used
"""
import glob
import json
import os

PART_BYTES = 40_000_000


def _dir(data):
    return os.path.join(data, "products")


def exists(data):
    return os.path.exists(os.path.join(_dir(data), "index.json")) or os.path.exists(os.path.join(data, "products.json"))


def load(data):
    idx = os.path.join(_dir(data), "index.json")
    if os.path.exists(idx):
        pj = json.load(open(idx, encoding="utf-8"))
        products = []
        for i in range(pj.pop("parts")):
            products += json.load(open(os.path.join(_dir(data), f"part-{i:02d}.json"), encoding="utf-8"))
        pj["products"] = products
        return pj
    return json.load(open(os.path.join(data, "products.json"), encoding="utf-8"))


def save(data, pj):
    os.makedirs(_dir(data), exist_ok=True)
    rows = [json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in pj["products"]]
    parts, cur, size = [], [], 0
    for r in rows:
        if cur and size + len(r.encode("utf-8")) > PART_BYTES:
            parts.append(cur)
            cur, size = [], 0
        cur.append(r)
        size += len(r.encode("utf-8")) + 1
    parts.append(cur)
    for i, part in enumerate(parts):
        with open(os.path.join(_dir(data), f"part-{i:02d}.json"), "w", encoding="utf-8") as f:
            f.write("[" + ",".join(part) + "]")
    head = {k: v for k, v in pj.items() if k != "products"}
    head["parts"] = len(parts)
    with open(os.path.join(_dir(data), "index.json"), "w", encoding="utf-8") as f:
        json.dump(head, f, ensure_ascii=False, separators=(",", ":"))
    for old in glob.glob(os.path.join(_dir(data), "part-*.json")):
        n = int(os.path.basename(old)[5:7])
        if n >= len(parts):
            os.remove(old)
    old = os.path.join(data, "products.json")
    if os.path.exists(old):
        os.remove(old)
