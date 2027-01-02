"""Bite (bite.lv, read 2 Jan 2027): JSON-LD sku is Bite's own code and says InStock even when sold out; the page's
"product-react-data" block holds per colour variation the maker code, EAN, the full price and stock."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import electronics as E

URL = "https://www.bite.lv/lv/peles-paliktni/razer-sphex-v3-large"
LD = {"@context": "https://schema.org", "@graph": [{"@type": "Product", "name": "Razer Sphex V3 Large", "sku": "68788BLACK_AC",
      "brand": {"@type": "Brand", "name": "Razer"},
      "offers": {"@type": "Offer", "price": "32.40", "priceCurrency": "EUR", "availability": "https://schema.org/InStock"}}]}


def page(var=None, current=17243):
    var = var or {"17243": {"id": 17243, "sku": "68788BLACK_AC", "mpn": "RZ02-03820200-R3M1", "ean": "8886419319191",
                            "title": "Sphex V3 | Large", "inStock": True,
                            "prices": {"lease": {"price": "1,25 €", "isMonthly": True, "amount": None},
                                       "default": {"price": "32,40 €", "amount": 32.4, "isMonthly": False}}}}
    data = {"productId": 13305, "currentVariationId": current, "variations": var, "product": {"brand": "Razer"}}
    return (f'<script type="application/ld+json">{json.dumps(LD)}</script>'
            f'<script type="application/json" id="product-react-data">{json.dumps(data)}</script>')


def test_maker_code_barcode_and_full_price():
    assert re.match(E.ESHOPS["bite"]["product"], URL)
    assert not re.match(E.ESHOPS["bite"]["product"], URL.replace("/lv/", "/ru/"))
    r = E.parse(page(), URL)
    assert r["price"] == 32.4 and r["mpn"] == "RZ02-03820200-R3M1" and r["gtins"] == ["8886419319191"]
    key, it = E.describe(page(), r, URL, "bite")
    assert key == "razer:RZ0203820200R3M1"


def test_sold_out_page_without_block_is_not_read():
    """A sold-out page keeps its JSON-LD with "InStock" and a price; it has no react block."""
    html = f'<script type="application/ld+json">{json.dumps(LD)}</script><b>Izpārdots</b>'
    assert E.parse(html, URL) is None


def test_open_box_and_monthly_only_are_skipped():
    v = json.loads(json.dumps({"1": {"sku": "RET_68788", "mpn": "RZ02-03820200-R3M1", "ean": "8886419319191", "title": "Izpakota ierīce",
                                     "inStock": True, "prices": {"default": {"amount": 20.0, "isMonthly": False}}}}))
    assert E.parse(page(v, 1), URL) is None
    v = {"1": {"sku": "X", "mpn": "ABC-123", "ean": "", "title": "t", "inStock": True,
               "prices": {"lease": {"amount": 5.0, "isMonthly": True}}}}
    assert E.parse(page(v, 1), URL) is None
