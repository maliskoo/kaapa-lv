"""Eiropas Apavi names its products with the brand only; type, code, colour and gender come from the page text."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import reader
from catalog import make_product
from ptypes import type_and_style, gender

URL = "https://eiropasapavi.lv/products/TFS-p863137854"


def page(brand="TF'S", kind="Atvērtas kurpes", code="26225771", colour="Melna", who="sievietēm"):
    ld = {"@context": "http://schema.org/", "@type": "Product", "name": brand, "image": "https://x/y.jpg", "brand": brand, "sku": code,
          "offers": {"@type": "Offer", "priceCurrency": "EUR", "price": "48.99", "availability": "http://schema.org/InStock"}}
    rows = [("Zīmols:", brand), ("Kods:", code), ("Krāsa:", colour), ("Preču veids:", kind), ("Dzimums:", who)]
    return (f'<title>{brand}</title><script type="application/ld+json">{json.dumps(ld)}</script><a>Sākums</a><i>/</i><a>Veikals</a><i>/</i>'
            "<a>Sieviešu apavi</a><i>/</i><a>Vasaras apavi</a><b>€48.99</b><b>Izmērs</b><i>36 </i><i>37 </i><b>Pārdošanā</b>"
            + "".join(f"<div><b>{k} </b><i>{v}</i></div>" for k, v in rows))


def test_name_type_and_gender():
    r = reader.parse_page(page(), URL)
    assert (r["price"], r["color"], sorted(r["sizes"])) == (48.99, "Melna", ["36", "37"])
    p, why = make_product(r, URL, set(), allow_unlisted=True)
    assert p and p["brand"] == "TF'S" and p["name"] == "Atvērtas kurpes 26225771", why
    texts = [p["name"], p["brand"], r["name"], URL, r["crumbs"]]
    assert type_and_style(p["cat"], texts, set(r["sizes"]))[0] != "futbols"
    assert gender(texts, set(r["sizes"]), p["cat"]) == "women"


def test_unlisted_brand_needs_permission():
    r = reader.parse_page(page(), URL)
    assert make_product(r, URL, set(), allow_unlisted=False)[0] is None
    assert reader.SHOPS["eiropasapavi"]["unlisted"]
