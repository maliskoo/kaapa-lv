# Kaapa matching engine

Finds **the same clothing item** (same model, same colour, matching sizes) across shops such as
Zalando, About You, Sportland, Sports Direct and Nike Outlet Riga, and lets people search by **name or photo**.

## How it decides "this is the same product"

An identifier beats a picture, and a picture beats a title.

| Tier | Signal | Means | Confidence |
|---|---|---|---|
| A | Same EAN/GTIN barcode | Same model, same colour, same size | 1.00 |
| B | Same brand + style code + colour code (e.g. Nike `CW2288-111`, Levi's `00501-0114`) | Same model and colour | 0.97 |
| C | Brand, category, model numbers (501 ≠ 511), colour name and denim wash all agree, **and** the photos are near-duplicates (keypoint inliers or pHash + embedding) with the same colour (ΔE < 12) | Same model and colour | 0.85–0.95 |
| — | Anything weaker | Shown only as "similar", never as the same product | — |

Hard vetoes run first: different brand, a different style code, a different colourway code,
different model numbers, a different colour or wash. That keeps out the classic mistakes:
a black Samba matched to a white Samba, or 501 jeans matched to 511 jeans.

**Sizes** are mapped to one scale per category (`normalize.norm_size`): shoes to EU
(US 9 = UK 8 = EU 42.5 on Nike's men's chart), jeans to `W32 L32`, tops to XS–3XL. The product
then has a size grid: size → shop → in stock. So "cheapest in 42.5" is a real comparison.

## How photo search works (`matcher/search.py`, `matcher/vision.py`)
1. Cut the garment out of the background. Packshots: border-colour mask. User street photos:
   plug in a segmentation model at `garment_mask()`.
2. Embed it with SigLIP (`ViT-B-16-SigLIP`). Text and images share one vector space, so a name
   search and a photo search use the same index.
3. FAISS nearest neighbours over every offer image, rolled up to products.
4. Re-rank by colour distance (CIELAB k-means on garment pixels).
5. Return a best guess plus alternatives. A photo shows the model and colour, never the size,
   so the site always asks the user to choose a size.

## Run
```bash
pip install -r requirements.txt
python tests/make_samples.py && python -m pytest -q tests     # 8 tests, synthetic data
python ingest.py feeds/zalando.csv feeds/aboutyou.csv feeds/sportland.csv --images images/
uvicorn api:app --reload        # GET /search?q=  POST /search/image  GET /product/{id}
```
Without torch/open_clip the engine falls back to a simple colour-histogram embedding, so the
tests run anywhere. Install the full requirements before using real photos.

## Data sources: read this before building
- Use **affiliate product feeds** (Awin, Tradedoubler, CJ, the shops' own partner programs).
  They are legal, they carry the EAN that makes Tier A possible, and they pay commission on clicks.
  That commission is the business model.
- **Stores in Riga** (Nike Outlet, adidas Outlet, Sports Direct, Bang Bang) publish no online prices: they need a partner feed of in-store price and stock.
- **BestSecret** and other login-only shops are left out, because their prices are not public.
- **About You Outlet** is free to join; its deal prices come through the partner feed.
- Show the price date and refresh feeds at least daily, because fashion prices change all the time.
