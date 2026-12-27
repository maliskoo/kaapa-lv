"""Multicore (multicore.lv, read 27 Dec 2026): price, name and brand in JSON-LD; maker code and EAN only in the page's
embedded product data (HTML-escaped JSON), in the block of this page's own product (productSlug = last part of the address)."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import electronics as E

URL = "https://multicore.lv/product/mz-77e1t0b-eu_ssd-samsung-870-evo-1tb-sata"


def page():
    ld = {"@context": "https://schema.org", "@type": "Product", "name": "Samsung - SSD - 870 EVO - 1000 GB",
          "brand": {"@type": "Brand", "name": "SAMSUNG"},
          "offers": {"@type": "Offer", "priceCurrency": "EUR", "price": "359.64", "availability": "https://schema.org/InStock"}}
    other = {"productSlug": "x1_other-ssd", "ean": "1111111111116", "manufacturerCode": "OTHER-1"}
    own = {"productSlug": "mz-77e1t0b-eu_ssd-samsung-870-evo-1tb-sata", "categoryUrlPath": "root/Computer_components_and_accessories/Components/SSD_M2",
           "ean": "8806090545917", "manufacturerCode": "MZ-77E1T0B/EU", "vars": [{"price": 35964, "preTaxPrice": 29722}]}
    data = json.dumps({"related": [other], "product": {"data": own}}).replace('"', "&quot;")
    return f'<script type="application/ld+json">{json.dumps(ld)}</script><div data-page="{data}"></div>'


def test_code_and_barcode_from_embedded_data():
    r = E.parse(page(), URL)
    assert r["price"] == 359.64
    assert r["mpn"] == "MZ-77E1T0B/EU"
    assert r["gtins"] == ["8806090545917"]
    key, it = E.describe(page(), r, URL, "multicore")
    assert key == "samsung:MZ77E1T0BEU"
    assert it["sub"] == "ssd"
