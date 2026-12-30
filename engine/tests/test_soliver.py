"""s.Oliver (soliver.eu): size barcodes, stock and prices of the page's own colour come from the Nuxt data."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import reader


def _page(variants):
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "ProductGroup", "@id": "u#pg", "name": "Midi dress", "brand": {"@type": "Brand", "name": "s.Oliver BLACK LABEL"},
         "productGroupID": "2170500", "hasVariant": [{"@id": "u#p"}, {"@type": "Product", "url": "https://www.soliver.eu/p/dress-200002/", "color": "black"}]},
        {"@type": "Product", "@id": "u#p", "url": "https://www.soliver.eu/p/dress-200001/", "name": "Midi dress",
         "brand": {"@type": "Brand", "name": "s.Oliver BLACK LABEL"}, "color": "soft rose", "mpn": "2170500.4061", "sku": "200001",
         "image": ["https://media.soliver.com/i/soliver/2170500.4061_flat"],
         "offers": [{"@type": "Offer", "price": 89.99, "priceCurrency": "EUR", "availability": "https://schema.org/InStock"}]}]}
    # Nuxt "devalue" array: every value sits at its own index and objects refer to those indexes
    a = [None]

    def enc(x):
        i = len(a)
        a.append(None)
        if isinstance(x, dict):
            a[i] = {k: enc(v) for k, v in x.items()}
        elif isinstance(x, list):
            a[i] = [enc(v) for v in x]
        else:
            a[i] = x
        return i
    root = [{"referenceKey": key, "attributes": {"ean": {"values": {"value": ean}}, "size": {"values": {"value": size}}},
             "price": {"currencyCode": "EUR", "withTax": cents}, "stock": {"quantity": qty}} for key, ean, size, qty, cents in variants]
    a[0] = ["ShallowReactive", enc(root)]
    return ('<script type="application/ld+json">' + json.dumps(ld) + '</script>'
            '<script type="application/json" id="__NUXT_DATA__">' + json.dumps(a) + '</script>')


def test_own_colour_barcodes_sizes_and_price():
    page = _page([("2170500.4061.36", "4099979357259", "36", 9, 8999),
                  ("2170500.4061.38", "4099979357280", "38", 0, 8999),
                  ("2170500.9999.36", "4099979300000", "36", 5, 4999)])   # another colour of the style: not this page's
    r = reader.parse_page(page, "https://www.soliver.eu/p/dress-200001/", "clothing")
    assert r["gtins"] == ["4099979357259", "4099979357280"]
    assert r["price"] == 89.99 and r["in_stock"] is True and r["mpn"] == "2170500.4061"
    assert True in r["sizes"].values() and False in r["sizes"].values()


def test_no_barcodes_no_product():
    page = _page([("2170500.9999.36", "4099979300000", "36", 5, 4999)])
    assert reader.parse_page(page, "https://www.soliver.eu/p/dress-200001/", "clothing") is None
