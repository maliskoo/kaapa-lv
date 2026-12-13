"""
Search: name -> products, photo -> products.

Photo search flow (what happens when a user uploads a picture):
  1. crop the garment (vision.crop_garment / a segmentation model for street photos)
  2. embed it -> 768-d vector
  3. nearest neighbours over ALL offer images (FAISS, cosine)
  4. roll offers up to their Product cluster (max score per product)
  5. re-rank the top products by colour ΔE against the upload
  6. return: best guess + alternatives. A photo can show model and colour,
     but never the size – the site always asks the user to choose the size.
"""
from __future__ import annotations

import numpy as np
from rapidfuzz import fuzz

from . import normalize as N
from .match import Product
from .vision import Embedder, color_distance, load_image

try:
    import faiss
    _HAS_FAISS = True
except Exception:  # pragma: no cover
    _HAS_FAISS = False


class Catalog:
    def __init__(self, products: list[Product], emb: Embedder | None):
        self.products = products
        self.emb = emb
        self.rows: list[tuple[int, int]] = []  # (product idx, offer idx) per vector
        vecs = []
        for pi, p in enumerate(products):
            for oi, o in enumerate(p.offers):
                if o.vec is not None:
                    self.rows.append((pi, oi))
                    vecs.append(o.vec.astype("float32"))
        self.mat = np.stack(vecs) if vecs else np.zeros((0, emb.dim if emb else 1), "float32")
        self.index = None
        if _HAS_FAISS and len(vecs):
            self.index = faiss.IndexFlatIP(self.mat.shape[1])  # use IndexHNSWFlat beyond ~1M images
            self.index.add(self.mat)

    def _knn(self, v: np.ndarray, k: int) -> list[tuple[int, float]]:
        k = min(k, len(self.rows))
        if k == 0:
            return []
        if self.index is not None:
            sims, ids = self.index.search(v[None].astype("float32"), k)
            return list(zip(ids[0].tolist(), sims[0].tolist()))
        sims = self.mat @ v
        top = np.argsort(-sims)[:k]
        return [(int(i), float(sims[i])) for i in top]

    # ------------------------------------------------------------------ by name
    def search_text(self, q: str, color: str | None = None, size: str | None = None, limit: int = 20):
        qn = N.norm_text(q)
        want_color, _ = N.norm_color(q)
        want_color = color or want_color
        scored = []
        for p in self.products:
            hay = f"{p.brand} {N.norm_text(p.title)} {' '.join(o.style or '' for o in p.offers)}"
            s = fuzz.token_set_ratio(qn, hay) / 100
            if want_color and p.color != want_color:
                s *= 0.4
            if size and not any(o.sizes_norm.get(size) for o in p.offers):
                s *= 0.5
            scored.append((s, p))
        if self.emb is not None and self.emb.model is not None:  # semantic boost ("white leather sneaker")
            hits = self._knn(self.emb.text(q), 200)
            best: dict[int, float] = {}
            for row, sim in hits:
                pi = self.rows[row][0]
                best[pi] = max(best.get(pi, 0), sim)
            scored = [(s + 0.5 * best.get(i, 0), p) for i, (s, p) in enumerate(scored)]
        scored.sort(key=lambda x: -x[0])
        return [p for s, p in scored[:limit] if s > 0.35]

    # ------------------------------------------------------------------ by photo
    def search_image(self, data: bytes, limit: int = 8):
        if self.emb is None:
            raise RuntimeError("photo search needs an Embedder")
        img = load_image(data)
        hits = self._knn(self.emb.image(img), 100)
        best: dict[int, tuple[float, int]] = {}
        for row, sim in hits:
            pi, oi = self.rows[row]
            if sim > best.get(pi, (-1, 0))[0]:
                best[pi] = (sim, oi)
        top = sorted(best.items(), key=lambda x: -x[1][0])[: limit * 2]
        results = []
        for pi, (sim, oi) in top:
            p = self.products[pi]
            o = p.offers[oi]
            de = color_distance(img, load_image(o.image)) if o.image else 30.0
            score = sim - 0.006 * de  # colour mismatch pushes down
            results.append({"product": p, "visual": round(sim, 3), "delta_e": round(de, 1), "score": score})
        results.sort(key=lambda r: -r["score"])
        for r in results:
            r["verdict"] = ("likely exact" if r["visual"] >= 0.9 and r["delta_e"] < 12
                            else "similar style")
        return results[:limit]
