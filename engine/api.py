"""
HTTP API the website talks to.

  GET  /search?q=air force 1 white&size=42.5      -> products by name
  POST /search/image   (multipart file=photo)      -> products by photo
  GET  /product/{id}                               -> offers, size grid, match evidence

Run: uvicorn api:app --reload   (after python ingest.py ... has built catalog.pkl)
"""
from __future__ import annotations

import pickle

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from matcher.search import Catalog
from matcher.vision import Embedder

app = FastAPI(title="Kaapa price comparison")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

with open("catalog.pkl", "rb") as f:
    PRODUCTS = pickle.load(f)
CAT = Catalog(PRODUCTS, Embedder())
BY_ID = {p.id: p for p in PRODUCTS}


def product_json(p, size: str | None = None):
    best = p.best_price(size)
    return {
        "id": p.id, "brand": p.brand, "title": p.title, "color": p.color, "category": p.category,
        "best_price": best.price if best else None, "best_shop": best.shop if best else None,
        "offers": [{
            "shop": o.shop, "price": o.price, "old_price": o.old_price, "currency": o.currency,
            "url": o.url, "sizes": o.sizes_norm, "image": o.image,
        } for o in p.offers],
        "size_grid": p.size_grid(),
        "evidence": [{"a": a, "b": b, "tier": d.tier, "confidence": d.confidence, "why": d.evidence}
                     for a, b, d in p.links],
    }


@app.get("/search")
def search(q: str, color: str | None = None, size: str | None = None):
    return [product_json(p, size) for p in CAT.search_text(q, color, size)]


@app.post("/search/image")
async def search_image(file: UploadFile = File(...)):
    data = await file.read()
    if len(data) > 10_000_000:
        raise HTTPException(413, "Image too large")
    return [{**product_json(r["product"]), "visual": r["visual"], "delta_e": r["delta_e"],
             "verdict": r["verdict"]} for r in CAT.search_image(data)]


@app.get("/product/{pid}")
def product(pid: str, size: str | None = None):
    if pid not in BY_ID:
        raise HTTPException(404)
    return product_json(BY_ID[pid], size)
