"""A ProductGroup with every colour of a style (Jack & Jones page 12290607_2042, read 25 Dec 2026):
only the page's own colour's sizes and barcodes belong to the product."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import reader

ROWS = """Light Grey|5715825862386|XXL|12290607_123,41|12290607_123
Light Grey|5715825862232|XS|12290607_123,59|12290607_123
Dark Grey|5715947358255|L|12290607_2042,62|12290607_2042
Dark Grey|5715947358231|S|12290607_2042,60|12290607_2042
Black|5715825862287|M|12290607_2161,65|12290607_2161
Black|5715825862225|XS|12290607_2161,59|12290607_2161
Light Grey|5715825862331|L|12290607_2381,62|12290607_2381
Light Grey|5715825862249|XS|12290607_2381,59|12290607_2381"""
BASE = "https://www.jackjones.com/lv-lv/product/"


def page(group_id, with_urls=True):
    vs = []
    for line in ROWS.splitlines():
        c, g, s, sku, pid = line.split("|")
        off = {"@type": "Offer", "price": 29.99, "priceCurrency": "EUR", "availability": "https://schema.org/InStock"}
        if with_urls:
            off["url"] = f"{BASE}{pid}/plasa-kaju-piegulsana-sliezu-bikses"
        vs.append({"@type": "Product", "color": c, "gtin13": g, "size": s, "sku": sku, "offers": off})
    ld = {"@context": "https://schema.org", "@graph": [{"@type": "ProductGroup", "name": "Plaša kāju piegulšana Sporta bikses",
          "brand": {"@type": "Brand", "name": "Jack & Jones"}, "productGroupID": group_id, "hasVariant": vs}]}
    return f'<html><head><title>x</title><script type="application/ld+json">{json.dumps(ld)}</script></head></html>'


def test_only_own_colour():
    r = reader.parse_page(page("12290607_2042"), BASE + "12290607_2042/plasa-kaju-piegulsana-sliezu-bikses", "clothing")
    assert r["gtins"] == ["5715947358231", "5715947358255"]
    assert r["color"] == "Dark Grey"


def test_same_colour_name_other_code():
    r = reader.parse_page(page("12290607_2381"), BASE + "12290607_2381/plasa-kaju-piegulsana-sliezu-bikses?x=1", "clothing")
    assert r["gtins"] == ["5715825862249", "5715825862331"]
    assert r["color"] == "Light Grey"


def test_by_group_id_without_urls():
    r = reader.parse_page(page("12290607_2161", with_urls=False), "https://example.com/p/1", "clothing")
    assert r["gtins"] == ["5715825862225", "5715825862287"]
    assert r["color"] == "Black"


def test_cannot_tell_keeps_no_barcodes():
    r = reader.parse_page(page("", with_urls=False), "https://example.com/p/1", "clothing")
    assert r["gtins"] == []


def _o(shop, match, gtins, fix=0):
    o = {"shop": shop, "match": match, "gtins": gtins, "url": f"https://{shop}/x"}
    if fix:
        o["colourfix"] = 1
    return o


def test_fix_by_barcodes_groups():
    # ONLY & SONS Mark (26 Dec): Weekend first without barcodes; ONLY's page is another colour
    p = {"id": "mark", "offers": [_o("weekend", "N", []), _o("only", "B", ["1", "2"], 1),
                                   _o("aboutyou", "A", ["5", "6"]), _o("onlyandsons", "A", ["5", "6"], 1)]}
    reader.fix_by_barcodes(p)
    assert [o["shop"] for o in p["offers"]] == ["weekend", "aboutyou", "onlyandsons"]
    assert p["eans"] == ["5", "6"]
    # Maya: first offer has barcodes, so its group is the product; the other-colour code match goes
    p = {"id": "maya", "offers": [_o("aboutyou", "N", ["1", "2"]), _o("veromoda", "B", ["8", "9"], 1),
                                   _o("weekend", "B", []), _o("modivo", "A", ["1", "2"])]}
    reader.fix_by_barcodes(p)
    assert [o["shop"] for o in p["offers"]] == ["aboutyou", "weekend", "modivo"]
