"""
Vision: how the AI "looks" at product photos.

Three different jobs, three different tools:

1. RETRIEVAL  – "which catalogue products look like this photo?"
   A CLIP/SigLIP image encoder turns every product image into a 768-d vector.
   Similar garments land close together. Fast (FAISS), but fuzzy: a white Air Force 1
   and a white Stan Smith are close neighbours. Never trust this alone for "exact".

2. COLOUR CHECK – "is it really the same colour?"
   Embeddings are weak at colour shades. We cut the garment from the background
   and compare its dominant colours in CIELAB space (perceptual distance ΔE).

3. NEAR-DUPLICATE CHECK – "is it the same physical model?"
   Shops usually reuse the brand's official packshots. Two packshots of the
   same SKU match with many geometric keypoint inliers (ORB + RANSAC) and a
   tiny perceptual-hash distance. Different models (501 vs 511) do not.

If open_clip / opencv are not installed, light fallbacks keep the pipeline runnable
(useful for tests), but production should install requirements.txt.
"""
from __future__ import annotations

import io
from dataclasses import dataclass

import numpy as np
from PIL import Image

try:  # heavy, optional
    import torch
    import open_clip
    _HAS_CLIP = True
except Exception:  # pragma: no cover
    _HAS_CLIP = False

try:
    import cv2
    _HAS_CV = True
except Exception:  # pragma: no cover
    _HAS_CV = False


def load_image(src: bytes | str | Image.Image) -> Image.Image:
    if isinstance(src, Image.Image):
        return src.convert("RGB")
    if isinstance(src, bytes):
        return Image.open(io.BytesIO(src)).convert("RGB")
    return Image.open(src).convert("RGB")


# --------------------------------------------------------------------------- 1. embeddings
class Embedder:
    """Image + text embeddings in one space, so a name search and a photo search
    hit the same index. Default model: SigLIP (good at fine-grained product detail)."""

    def __init__(self, model: str = "ViT-B-16-SigLIP", pretrained: str = "webli", device: str | None = None):
        self.dim = 768
        if _HAS_CLIP:
            self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
            self.model, _, self.preprocess = open_clip.create_model_and_transforms(model, pretrained=pretrained)
            self.model.eval().to(self.device)
            self.tokenizer = open_clip.get_tokenizer(model)
            self.dim = self.model.visual.output_dim
        else:
            self.model = None
            self.dim = 4 * 4 * 4 + 64  # fallback: colour histogram + tiny thumbnail

    def image(self, img: Image.Image) -> np.ndarray:
        img = crop_garment(img)
        if self.model is not None:
            with torch.no_grad():
                x = self.preprocess(img).unsqueeze(0).to(self.device)
                v = self.model.encode_image(x)[0].float().cpu().numpy()
        else:
            v = _fallback_vec(img)
        return v / (np.linalg.norm(v) + 1e-9)

    def text(self, q: str) -> np.ndarray:
        if self.model is None:
            raise RuntimeError("text search needs open_clip installed")
        with torch.no_grad():
            v = self.model.encode_text(self.tokenizer([f"a product photo of {q}"]).to(self.device))[0]
        v = v.float().cpu().numpy()
        return v / (np.linalg.norm(v) + 1e-9)


def _fallback_vec(img: Image.Image) -> np.ndarray:
    a = np.asarray(img.resize((64, 64)), dtype=np.float32) / 255.0
    hist, _ = np.histogramdd(a.reshape(-1, 3), bins=(4, 4, 4), range=[(0, 1)] * 3)
    thumb = np.asarray(img.convert("L").resize((8, 8)), dtype=np.float32).ravel() / 255.0
    return np.concatenate([hist.ravel() / hist.sum(), thumb - thumb.mean()])


# --------------------------------------------------------------------------- garment crop
def garment_mask(img: Image.Image) -> np.ndarray:
    """Boolean mask of the garment. Packshots are on plain white/grey studio
    backgrounds, so 'differs from the border colour' is a solid baseline.
    For street photos uploaded by users, swap in a segmentation model
    (e.g. rembg / SAM / a clothes-parsing model) here – the rest is unchanged."""
    a = np.asarray(img, dtype=np.float32)
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, axis=0)
    dist = np.linalg.norm(a - bg, axis=2)
    mask = dist > 28
    if mask.mean() < 0.02:  # nothing found: use the centre 60%
        h, w = mask.shape
        mask[:] = False
        mask[int(h * .2):int(h * .8), int(w * .2):int(w * .8)] = True
    return mask


def crop_garment(img: Image.Image, pad: float = 0.06) -> Image.Image:
    m = garment_mask(img)
    ys, xs = np.where(m)
    if len(xs) == 0:
        return img
    h, w = m.shape
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    px, py = int((x1 - x0) * pad), int((y1 - y0) * pad)
    return img.crop((max(0, x0 - px), max(0, y0 - py), min(w, x1 + px), min(h, y1 + py)))


# --------------------------------------------------------------------------- 2. colour
def _rgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    rgb = rgb / 255.0
    rgb = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    xyz = rgb @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T
    xyz /= np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def dominant_colors(img: Image.Image, k: int = 3) -> list[tuple[np.ndarray, float]]:
    """k-means in LAB over garment pixels. Returns [(lab_centre, share), ...] biggest first."""
    small = img.resize((96, 96))
    mask = garment_mask(small)
    lab = _rgb_to_lab(np.asarray(small, dtype=np.float32))[mask]
    if len(lab) < k:
        return [(lab.mean(0) if len(lab) else np.zeros(3), 1.0)]
    rng = np.random.default_rng(0)
    centres = lab[rng.choice(len(lab), k, replace=False)]
    for _ in range(12):
        lbl = np.argmin(((lab[:, None] - centres[None]) ** 2).sum(-1), 1)
        centres = np.array([lab[lbl == i].mean(0) if (lbl == i).any() else centres[i] for i in range(k)])
    shares = np.bincount(lbl, minlength=k) / len(lbl)
    order = np.argsort(-shares)
    return [(centres[i], float(shares[i])) for i in order]


def color_distance(a: Image.Image, b: Image.Image) -> float:
    """ΔE between the two main garment colours (share-weighted). <10 same colour,
    10–20 same name different shade (e.g. 'sail' vs 'white'), >20 different colour."""
    da, db = dominant_colors(a), dominant_colors(b)
    total = 0.0
    for lab, share in da:
        total += share * min(np.linalg.norm(lab - lb) for lb, _ in db)
    return float(total)


# --------------------------------------------------------------------------- 3. near-duplicate
def phash(img: Image.Image, size: int = 8) -> int:
    g = np.asarray(crop_garment(img).convert("L").resize((size * 4, size * 4)), dtype=np.float32)
    # DCT via numpy (keeps scipy optional)
    n = g.shape[0]
    k = np.arange(n)
    dct_m = np.cos(np.pi * (2 * k[None] + 1) * k[:, None] / (2 * n))
    d = dct_m @ g @ dct_m.T
    low = d[:size, :size].ravel()[1:]
    bits = low > np.median(low)
    return int("".join("1" if x else "0" for x in bits), 2)


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def keypoint_inliers(a: Image.Image, b: Image.Image) -> int:
    """Geometric match count between two packshots. Same SKU photographed by the
    brand -> usually 40+ inliers. Different model with same silhouette -> <15."""
    if not _HAS_CV:
        return -1
    ga = cv2.cvtColor(np.asarray(crop_garment(a).resize((512, 512))), cv2.COLOR_RGB2GRAY)
    gb = cv2.cvtColor(np.asarray(crop_garment(b).resize((512, 512))), cv2.COLOR_RGB2GRAY)
    orb = cv2.ORB_create(1500)
    ka, da = orb.detectAndCompute(ga, None)
    kb, db = orb.detectAndCompute(gb, None)
    if da is None or db is None or len(ka) < 8 or len(kb) < 8:
        return 0
    matches = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(da, db, k=2)
    good = [m for m, n in (p for p in matches if len(p) == 2) if m.distance < 0.75 * n.distance]
    if len(good) < 8:
        return len(good)
    src = np.float32([ka[m.queryIdx].pt for m in good])
    dst = np.float32([kb[m.trainIdx].pt for m in good])
    # mirror shots happen (left vs right shoe) – try both, keep the best
    best = 0
    for flip in (False, True):
        d = dst.copy()
        if flip:
            d[:, 0] = 512 - d[:, 0]
        _, inl = cv2.findHomography(src, d, cv2.RANSAC, 6.0)
        best = max(best, int(inl.sum()) if inl is not None else 0)
    return best


@dataclass
class VisualEvidence:
    cosine: float
    delta_e: float
    phash_dist: int
    inliers: int

    def same_model(self) -> bool:
        if self.inliers >= 35:
            return True
        if self.inliers < 0:  # opencv missing: fall back to hash + cosine
            return self.phash_dist <= 10 and self.cosine >= 0.93
        return self.phash_dist <= 8 and self.cosine >= 0.95

    def same_color(self) -> bool:
        return self.delta_e < 12


def compare(a: Image.Image, b: Image.Image, emb: Embedder,
            va: np.ndarray | None = None, vb: np.ndarray | None = None) -> VisualEvidence:
    va = emb.image(a) if va is None else va
    vb = emb.image(b) if vb is None else vb
    return VisualEvidence(
        cosine=float(va @ vb),
        delta_e=color_distance(a, b),
        phash_dist=hamming(phash(a), phash(b)),
        inliers=keypoint_inliers(a, b),
    )
