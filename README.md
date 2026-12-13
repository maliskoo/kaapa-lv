# kaapa.lv

A clothing price comparison site for Latvia. It finds the same item in the same colour and size
across 12 shops, cheapest first. Search works by name or by photo.

- `index.html`: the whole website. It is one file with no build step, served by GitHub Pages.
- `engine/`: the Python matching engine (feeds → same-product clusters → search API). GitHub Pages does not run it.
  See `engine/README.md`.

> The website currently uses sample products and prices built into `index.html`.
> To show live prices, host the engine (see "Going live" below).

## Publish on GitHub Pages with kaapa.lv

1. **Create the repo.** On github.com, click New repository, name it `kaapa.lv` (any name works) and make it Public.
2. **Upload the files.** Unzip this folder, then either drag every file into "uploading an existing file" on the repo page,
   or run:
   ```bash
   cd kaapa.lv
   git init && git add . && git commit -m "kaapa.lv"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/kaapa.lv.git
   git push -u origin main
   ```
   Keep the hidden files `.nojekyll` and `CNAME`. On a Mac, press Cmd+Shift+. to show them in Finder.
3. **Turn on Pages.** Go to repo Settings → Pages → Build and deployment. Under Source choose *Deploy from a branch*,
   then pick branch `main` and folder `/ (root)` and click Save.
   The custom domain field should already show `kaapa.lv`, because it comes from the `CNAME` file. If it is empty, type it in and Save.
4. **Point the domain.** Add these records at the registrar or DNS host where you bought kaapa.lv. Delete any old
   A or AAAA records for `@` first.

   | Type | Host | Value |
   |---|---|---|
   | A | @ | 185.199.108.153 |
   | A | @ | 185.199.109.153 |
   | A | @ | 185.199.110.153 |
   | A | @ | 185.199.111.153 |
   | AAAA | @ | 2606:50c0:8000::153 |
   | AAAA | @ | 2606:50c0:8001::153 |
   | AAAA | @ | 2606:50c0:8002::153 |
   | AAAA | @ | 2606:50c0:8003::153 |
   | CNAME | www | YOUR-USERNAME.github.io |

5. **Turn on HTTPS.** DNS can take up to 24 hours. Once Settings → Pages shows the DNS check as successful,
   tick **Enforce HTTPS**.
6. **Recommended: verify the domain.** Go to your GitHub profile Settings → Pages → Add a domain. This stops anyone else
   from claiming kaapa.lv on GitHub.

Check the DNS from a terminal: `dig kaapa.lv +noall +answer -t A` should list the four 185.199.x.153 addresses.

## Updating the site

Edit `index.html` and commit. Pages redeploys in about a minute.

## Going live with real prices

1. Join the affiliate programs for the shops. Online shops send feeds through networks like Awin.
   Riga stores need a direct partner feed of in-store price and stock.
2. Run the engine on a small server (any VPS, Render, Fly.io or Railway):
   `pip install -r engine/requirements.txt`, then `python engine/ingest.py feeds/*.csv`, then `uvicorn api:app`.
   Re-run the ingest step at least daily.
3. Give the API a subdomain such as `api.kaapa.lv`. Then, in `index.html`, replace the sample `RAW` product list
   with a `fetch('https://api.kaapa.lv/search?q=...')` call.
4. Before launch, add a privacy policy page (cookies, affiliate tracking, price alerts by email) and your company details.
