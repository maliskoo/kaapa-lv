"""Liberi (liberi.lv, read 28 Dec 2026): no schema.org data. Price and stock per size in the size buttons, the maker's code as
"Artikuls", colour in the parameter table. ECCO / Didriksons / Lenne codes carry the colour as their second half."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "matcher"))
import reader
from catalog import article_code

URL = "https://liberi.lv/ecco-sieviesu-puszabaki-a-207723-01002/"


def size(vid, label, price, old, stock):
    return (f'<input class="visually-hidden" type="radio" name="variation" id="v{vid}" value="{vid}" data-price="{price}&euro;" '
            f'data-has-discount="true" data-discount-price="{old}&euro;" data-discount-price-in-percent="20" data-in-stock="{stock}" />\n'
            f'      <label class="action-block__variation" for="v{vid}"><span>{label}</span></label>')


PAGE = f"""<html lang="lv"><head><meta property="og:image" content="http://liberi.lv/media/products/main/20772301002_03.png" />
</head><body><ol><li><span itemprop="name">Sākums</span></li><li><span itemprop="name">Sievietēm</span></li>
<li><span itemprop="name">Jaunumi</span></li></ol>
<h1 class="product-detail__title"><span class="product-detail__brand">ECCO</span>Sieviešu puszābaki</h1>
<div class="action-block__params-row"><span class="text-blue-rock">Artikuls: </span><span>207723-01002</span></div>
{size(1, "37", "119.20", "149.00", 0)}
{size(2, "38", "125.00", "156.25", 2)}
{size(3, "39", "125.00", "156.25", 1)}
<table><tr> <td>Krāsa</td> <td class="text-end">Melns</td> </tr></table></body></html>"""


def test_page():
    r = reader.parse_page(PAGE, URL, "shoes")
    assert r["brand"] == "ECCO" and r["name"] == "ECCO Sieviešu puszābaki"
    assert r["mpn"] == "207723-01002" and r["color"] == "Melns"
    assert r["price"] == 125.0 and r["in_stock"] is True  # the cheaper size is sold out
    assert r["sizes"] == {"37": False, "38": True, "39": True}
    assert r["crumbs"] == "Sievietēm" and r["image"].startswith("https://")


def test_no_code_no_record():
    assert reader.parse_page(PAGE.replace("Artikuls:", "Kods:"), URL, "shoes") is None


def test_product_address():
    rx = re.compile(reader.SHOPS["liberi"]["product"])
    assert rx.match("https://liberi.lv/nike-sporta-apavi-flex-a-IF2893-002/")
    assert not rx.match("https://liberi.lv/sievietem/zimoli/ecco-sievietem/")


def test_codes_with_colour():
    assert article_code("ecco", "207723-01002") == article_code("ecco", "207723 01002") == "20772301002"
    assert article_code("didriksons", "505516 147") == article_code("didriksons", "505516-147") == "505516147"
    assert article_code("lenne", "26618-006") == "26618006"
    assert article_code("ecco", "Biom 2.1 X Country GTX") == ""  # no colour half, no code
