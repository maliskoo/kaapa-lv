"""Photo fingerprints for kaapa's photo search, made in a real (headless) browser.

The visitor's browser fingerprints their photo with MobileCLIP-S0 (transformers.js). Fingerprints made by a
different program came out noticeably different for the very same picture, so the daily run now uses the same
library, the same browser engine and the same steps as the site: draw the photo on a white canvas at most 640 px
wide or tall, then run the model.

Output: data/vec.json (product ids, photo addresses) and data/vec.bin (512 signed bytes per product).
Photos already done are reused; products sold by more shops go first.
"""
from __future__ import annotations

import base64
import json
import os
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
MODEL, DIM = "Xenova/mobileclip_s0", 512
TAG = MODEL + "@browser-canvas640"  # fingerprints made another way are not reused
LIB = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1"
MINUTES = float(os.environ.get("EMBED_MINUTES", "22"))
UA = "Mozilla/5.0 (compatible; kaapa.lv price reader/1.0; +https://kaapa.lv/bot.html)"

# The same steps as aiSims() in index.html
PAGE_JS = """
async () => {
  const T = await import('%s');
  const proc = await T.AutoProcessor.from_pretrained('%s');
  const model = await T.CLIPVisionModelWithProjection.from_pretrained('%s', {dtype: 'q8'});
  window.fp = async (b64, type) => {
    const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
    const url = URL.createObjectURL(new Blob([bytes], {type}));
    try {
      const img = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = url; });
      const cv = document.createElement('canvas');
      const W = img.naturalWidth || img.width, H = img.naturalHeight || img.height, k = Math.min(1, 640 / Math.max(W, H));
      cv.width = Math.round(W * k); cv.height = Math.round(H * k);
      const g = cv.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, cv.width, cv.height); g.drawImage(img, 0, 0, cv.width, cv.height);
      const o = await model(await proc(T.RawImage.fromCanvas(cv)));
      const e = o.image_embeds.data; let n = 0; for (const x of e) n += x * x; n = Math.sqrt(n) || 1;
      return Array.from(e, x => Math.max(-127, Math.min(127, Math.round(x / n * 127))));
    } finally { URL.revokeObjectURL(url); }
  };
  return true;
}
""" % (LIB, MODEL, MODEL)


def photo_of(p):
    return p.get("image") or next((o["image"] for o in p["offers"] if o.get("image")), "")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/avif,image/webp,image/jpeg,image/png,*/*"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read(), (r.headers.get_content_type() or "image/jpeg")


def main():
    deadline = time.time() + MINUTES * 60
    products = json.load(open(os.path.join(DATA, "products.json"), encoding="utf-8"))["products"]
    cache = {}
    try:
        old = json.load(open(os.path.join(DATA, "vec.json"), encoding="utf-8"))
        raw = open(os.path.join(DATA, "vec.bin"), "rb").read()
        if old.get("tag") == TAG and old.get("dim") == DIM:
            if len(raw) == len(old["ids"]) * DIM:  # files from a broken run are not reused
                for i, (pid, img) in enumerate(zip(old["ids"], old["img"])):
                    cache[(pid, img)] = raw[i * DIM:(i + 1) * DIM]
    except Exception:
        pass
    shops = lambda p: len({o["shop"] for o in p["offers"]})
    todo = sorted((p for p in products if p.get("offers") and photo_of(p)), key=lambda p: -shops(p))
    ids, imgs, vecs = [], [], []
    reused = made = failed = late = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto("https://kaapa.lv/404.html", wait_until="domcontentloaded")  # a real page: the model download cache needs one
        page.evaluate(PAGE_JS)
        for p in todo:
            url = photo_of(p)
            if (p["id"], url) in cache:
                ids.append(p["id"]); imgs.append(url); vecs.append(cache[(p["id"], url)]); reused += 1
                continue
            if time.time() > deadline:
                late += 1
                continue
            try:
                data, ctype = fetch(url)
                q = page.evaluate("([b, t]) => window.fp(b, t)", [base64.b64encode(data).decode(), ctype])
                vec = bytes(int(round(x)) & 0xFF for x in q)
                if len(vec) != DIM:
                    raise ValueError(f"fingerprint has {len(vec)} numbers")
                ids.append(p["id"]); imgs.append(url); vecs.append(vec); made += 1  # only once the fingerprint is complete
            except Exception as e:
                failed += 1
                if failed <= 5:
                    print(f"photo not read for {p['id']}: {str(e)[:100]}", file=sys.stderr)
        browser.close()
    assert len(ids) == len(vecs) == len(imgs)
    with open(os.path.join(DATA, "vec.bin"), "wb") as f:
        f.write(b"".join(vecs))
    with open(os.path.join(DATA, "vec.json"), "w", encoding="utf-8") as f:
        json.dump({"model": MODEL, "tag": TAG, "dim": DIM, "ids": ids, "img": imgs}, f, separators=(",", ":"))
    print(json.dumps({"products": len(todo), "saved": len(ids), "reused": reused, "made": made, "failed": failed, "leftForNextRun": late}))


if __name__ == "__main__":
    main()
