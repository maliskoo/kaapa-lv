"""SELECTED pages (selected.com/en-lv, read 26 Dec 2026) hold a bare Product (no sizes, no barcodes) first and a
ProductGroup with every colour's sizes and gtin13 in a later block: only the page's own sku's barcodes are taken."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import reader

URL = "https://www.selected.com/en-lv/p/cotton-high-waisted-trousers/16094339_CocaMocha"


def page():
    prod = {"@context": "https://schema.org", "@type": "Product", "name": "COTTON HIGH WAISTED TROUSERS", "sku": "16094339_CocaMocha",
            "color": "Brown", "brand": {"@type": "Brand", "name": "SELECTED"},
            "offers": {"@type": "Offer", "price": 27.95, "priceCurrency": "EUR", "availability": "https://schema.org/InStock"}}
    vs = [{"@type": "Product", "sku": f"16094339_{c}", "color": col, "size": s, "gtin13": g}
          for c, col, s, g in [("Black", "Black", "XS", "5715516405243"), ("Black", "Black", "S", "5715516405250"),
                               ("CocaMocha", "Brown", "XS", "5715606901457"), ("CocaMocha", "Brown", "S", "5715606901464"),
                               ("Vetiver", "Green", "XS", "5715606901600")]]
    grp = {"@context": "https://schema.org", "@type": "ProductGroup", "productGroupID": "16094339", "hasVariant": vs}
    return "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in (prod, grp))


def test_own_sku_barcodes_from_later_group():
    r = reader.parse_page(page(), URL, "apparel")
    assert r["gtins"] == ["5715606901457", "5715606901464"]
    assert r["color"] == "Brown"
    assert r["price"] == 27.95


def test_variant_suffix_addresses_are_product_pages():
    """1,173 of SELECTED's ~3,900 sitemap addresses end in a print/variant number (".../16087638_CashmereBlue_1234955");
    they are live pages, while many plain ones answer 404 (29 Dec 2026)."""
    import re
    pat = re.compile(reader.SHOPS["selected"]["product"])
    assert pat.match("https://www.selected.com/en-lv/p/comfort-fit-shorts/16087638_CashmereBlue_1234955")
    assert pat.match(URL)
    assert not pat.match("https://www.selected.com/en-lv/p/comfort-fit-shorts/16087638_CashmereBlue_x")
