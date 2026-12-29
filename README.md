# kaapa.lv

Clothing price comparison for Latvia: the same item in the same colour across shops,
ranked by the **price to your door** (promo code and delivery included).

Everything here is free: GitHub Pages hosts the site and GitHub Actions updates prices every day.

## What's where
| Path | What it is |
|---|---|
| `index.html` | The whole website. It reads the files in `data/`. |
| `admin.html` | Owner page: promo codes, affiliate links, delivery terms. Saves to `data/shops.json` through the GitHub API. |
| `data/products.json` | Products and shop offers (real prices, links, checked date). |
| `data/shops.json` | 13 shops: type, delivery, affiliate link, promo code. |
| `data/feeds.json` | Public product feeds the daily job reads. |
| `data/history.json` | Lowest price per product per day (price history). |
| `engine/pipeline.py` | The daily job: feeds → matching → offers, history, RSS, sitemap, product pages. |
| `engine/snapshot.py` | The real-price snapshot collected 13 Dec 2026 from zalando.lv and ballzy.eu. |
| `engine/matcher/` | Matching engine (EAN → article number → photo); `engine/proof.py` keeps only proven offers together. |
| `.github/workflows/daily.yml` | Runs the pipeline every morning, plus a weekly link check. |
| `p/`, `feed.xml`, `sitemap.xml` | Generated: shareable product pages, real-discount RSS, sitemap. |

## Promo-code pop-ups
1. Open **kaapa.lv/admin.html**.
2. Paste a GitHub fine-grained token with access to this repo and "Contents: Read and write" permission.
3. For each shop where you are an affiliate, fill in the promo code, discount %, minimum order, expiry date and
   your affiliate link. Put `{url}` where the product address goes.
4. Click **Preview on the site**, then **Save to kaapa.lv**.

Shops with a code show a pop-up with the code and a "Copy code & go to shop" button. The price to your door
then includes the discount. Expired codes switch off by themselves. To preview the pop-up without codes,
open `kaapa.lv/#promo-demo`.

## Daily price reader (no shop involvement needed)
`engine/reader.py` runs every morning on GitHub Actions. It refreshes every offer on kaapa and discovers the same
products at other shops through their sitemaps (Zalando: its search pages, because it publishes no sitemap).
It reads the page's own product data: price, stock, sizes and the photo address.

It obeys each shop's robots.txt, waits at least 3 s between requests, reads at most 120 pages per shop per day,
stops on 403/429, and explains itself at kaapa.lv/bot.html (shops can opt out there). Shops it reads: Ballzy, About You,
AiO.lv, MySport, Sportland (rendered in a headless browser) and Zalando. Sports Direct's robots.txt disallows
product pages, so it is not read. Results per shop are saved in `data/products.json` → `reader`.

## Prices: how they stay fresh, for free
This is how salidzini.lv and kurpirkt.lv do it: **shops send a product feed**, and the comparison site reads it every day.
kaapa reads the same formats, so shops can reuse the feed they already have:

- `salidzini`: salidzini.lv XML (`<products><product>`)
- `kurpirkt`: kurpirkt.lv / ceno.lv XML (`<root><item>`)
- `google`: Google Merchant Center XML
- `awin`: Awin and other affiliate CSV feeds

Add public feed URLs to `data/feeds.json`:
```json
{"feeds":[{"shop":"sportland","format":"salidzini","url":"https://example.lv/salidzini.xml"}]}
```
Affiliate feeds contain your API key, so put those in **Settings → Secrets and variables → Actions → New repository
secret**, named `FEEDS_JSON`, with the same list: `[{"shop":"aboutyou","format":"awin","url":"https://productdata.awin.com/…"}]`.

The workflow runs at 05:17 every day. You can also start it by hand under **Actions → kaapa daily prices → Run workflow**.

## Run locally
```bash
python3 -m http.server 8000          # then open http://localhost:8000
python3 engine/pipeline.py --feed sportland=salidzini=/path/to/feed.xml
```

## Languages
`index.html` is the Latvian page (main). `en.html` is generated from it: after editing `index.html`, run
`python engine/make_en.py`. The LV/EN switch in the header remembers the visitor's choice.

## Automatic catalogue
Every product page the reader can describe exactly (followed brand, sneakers/jeans/jackets/hoodies, colour,
price, photo) becomes a kaapa product (`engine/catalog.py`). Other shops' pages for the same model join it by
barcode or article number. About 60% of each day's pages re-check known prices; the rest find new products.

## Rights
© 2026-2027 Oskars Mališko, kaapa. All rights reserved, see `LICENSE`. The repository is public to serve the website, not to be reused.
