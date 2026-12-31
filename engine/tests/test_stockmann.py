"""Stockmann (stockmann.lv): maker's code from the spec table, the own colour's barcode from its photo names, sizes and stock."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import reader

URL = "https://www.stockmann.lv/lv-lv/jack-jones-jjeorganic-basic-trikotazas-krekls/18009079479-2.html"


def _page(crumb="Sievietēm", code="12279538", img="5715724940468", price="19.99"):
    ld = {"@context": "https://schema.org/", "@type": "Product", "name": "JjeOrganic Basic trikotāžas krekls",
          "image": [f"https://images.stockmann.com/products/abc/550x734/{img}.jpg", f"https://images.stockmann.com/products/abc/550x734/{img}_2.jpg"],
          "url": URL, "sku": "18009079479-2", "color": "WHITE", "brand": {"@type": "Brand", "name": "Jack & Jones"},
          "offers": {"@type": "Offer", "priceCurrency": "EUR", "price": price, "availability": "https://schema.org/InStock"}}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": crumb, "item": "https://www.stockmann.lv/lv-lv/x"},
        {"@type": "ListItem", "position": 2, "name": "Apģērbs", "item": "https://www.stockmann.lv/lv-lv/y"}]}
    opts = "".join(f'<option value="https://www.stockmann.lv/x?dwvar_18009079479-2_size={z}&amp;pid=1" data-attr-value="{z}" class="{c}" > {z} </option>'
                   for z, c in (("S", ""), ("M", ""), ("XL", "not-available-online")))
    table = f'<tr> <th> <div data-property="manufacturerSKU">Ražotāja daļas numurs</div> </th> <td>{code}</td> </tr>' if code else ""
    return (f'<html><head><script type="application/ld+json">{json.dumps(ld)}</script>'
            f'<script type="application/ld+json">{json.dumps(bc)}</script></head><body>'
            f'<select><option class="js-option-first" value="x?dwvar_1_size=&amp;pid=1"> Izvēlēties izmēru </option>{opts}</select>'
            f'<table>{table}</table></body></html>')


def test_fashion_page():
    assert reader.re.match(reader.SHOPS["stockmann"]["product"], URL)
    r = reader.parse_page(_page(), URL, "clothing")
    assert r["brand"] == "Jack & Jones" and r["price"] == 19.99
    assert r["mpn"] == "12279538" and r["gtins"] == ["5715724940468"]
    assert r["sizes"] == {"S": True, "M": True, "XL": False} and r["in_stock"]


def test_internal_codes_and_other_sections():
    r = reader.parse_page(_page(img="1234560196357"), URL, "clothing")
    assert r["gtins"] == [] and r["mpn"] == "12279538"          # Stockmann's own in-store number is no barcode
    assert reader.parse_page(_page(img="1234560196357", code=""), URL, "clothing") is None   # nothing to prove the item by
    assert reader.parse_page(_page(crumb="Mājai"), URL, "clothing") is None                  # home goods are not read
    assert not reader.re.match(reader.SHOPS["stockmann"]["product"], "https://www.stockmann.lv/lv-lv/mac-221s-mini-ota/1381763054.html")
