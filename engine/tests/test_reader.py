"""Reader parsing tests with page structures like the shops use (JSON-LD product data, og: tags)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from reader import parse_page, wanted  # noqa: E402
from pipeline import match  # noqa: E402

ZALANDO_LIKE = """<html><head><meta property="og:image" content="https://img01.ztat.net/article/x.jpg">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Product","name":"AIR FORCE 1 07 - Sporta apavi - white",
"brand":{"@type":"Brand","name":"Nike Sportswear"},"color":"white","image":["https://img01.ztat.net/article/a.jpg"],
"offers":[{"@type":"Offer","price":"107.95","priceCurrency":"EUR","availability":"http://schema.org/OutOfStock"},
{"@type":"Offer","price":"107.95","priceCurrency":"EUR","availability":"http://schema.org/InStock"}]}</script></head></html>"""

ABOUTYOU_LIKE = """<script type="application/ld+json">{"@type":"ProductGroup","name":"Nike Sportswear Zemie brīvā laika apavi 'Air Force 1 '07'",
"brand":{"name":"Nike Sportswear"},"color":"balts","image":"https://cdn.aboutstatic.com/file/x.jpg",
"hasVariant":[{"name":"Nike Sportswear Zemie brīvā laika apavi 'Air Force 1 '07' (balts, 42,5)","offers":{"price":99.9,"priceCurrency":"EUR","availability":"https://schema.org/InStock"}},
{"name":"Nike Sportswear Zemie brīvā laika apavi 'Air Force 1 '07' (balts, 43)","offers":{"price":99.9,"priceCurrency":"EUR","availability":"https://schema.org/OutOfStock"}}]}</script>"""

OG_ONLY = """<meta property="og:title" content="NEW BALANCE 530 · White"><meta property="og:image" content="https://ballzy.eu/media/x.jpg">
<meta property="product:price:amount" content="99.00"><meta property="product:price:currency" content="EUR">"""

PRODUCTS = [
    dict(id="af1w", fam="af1", brand="Nike", name="Air Force 1 '07", cat="shoes", color="white", code="CW2288-111", offers=[]),
    dict(id="af1wb", fam="af1", brand="Nike", name="Air Force 1 '07", cat="shoes", color="white/black", code="", offers=[]),
]


def test_jsonld_offer_list_takes_in_stock_price_and_image():
    r = parse_page(ZALANDO_LIKE, "u")
    assert r["price"] == 107.95 and r["in_stock"] and r["image"].endswith("a.jpg") and r["brand"] == "Nike Sportswear"


def test_variants_give_sizes():
    r = parse_page(ABOUTYOU_LIKE, "u", "shoes")
    assert r["price"] == 99.9 and r["sizes"] == {"42.5": True, "43": False}


def test_og_fallback():
    r = parse_page(OG_ONLY, "u")
    assert r["price"] == 99.0 and r["image"].endswith("x.jpg")


def test_non_euro_or_empty_is_rejected():
    assert parse_page(OG_ONLY.replace("EUR", "GBP"), "u") is None
    assert parse_page("<html></html>", "u") is None


def test_url_keywords():
    assert wanted("https://ballzy.eu/en/product/air-force-1-07-cw2288-111-8-5-cnf", ["af1", "samba"]) == ["af1"]
    assert wanted("https://www.mysport.lv/new-balance-530-white.html", ["nb530"]) == ["nb530"]
    assert wanted("https://www.mysport.lv/asics-530-run.html", ["nb530"]) == []


def row(name, color="", url="https://x.lv/p", mpn=""):
    return dict(name=name, url=url, price=100, old=None, image="", brand="Nike", ean="", mpn=mpn, color=color, category="", stock="")


def test_white_does_not_match_white_black():
    p, tier, _ = match(row("AIR FORCE 1 07 - Sporta apavi - white/black"), PRODUCTS)
    assert p["id"] == "af1wb" and tier == "N"
    p, _, _ = match(row("AIR FORCE 1 07 - Sporta apavi - white", color="white"), PRODUCTS)
    assert p["id"] == "af1w"


def test_article_number_wins():
    p, tier, _ = match(row("AIR FORCE 1 ´07", url="https://ballzy.eu/en/product/air-force-1-07-cw2288-111-8-5-cnf"), PRODUCTS)
    assert p["id"] == "af1w" and tier == "B"


def test_sportland_style_page_colour_and_brand_from_text():
    html = """<script type="application/ld+json">{"@type":"Product","name":"NIKE AIR MAX 90 SHOES brīvā laika apavi","offers":{"price":"149.99","priceCurrency":"EUR"}}</script>
    <div class="attr"><span>Krāsa:</span> <span>Melna</span></div>"""
    r = parse_page(html, "u")
    assert r["brand"] == "nike" and r["color"].startswith("Melna")
    am90 = [dict(id="am90b", fam="am90", brand="Nike", name="Air Max 90", cat="shoes", color="black", code="", offers=[])]
    row = dict(name=r["name"], url="u", price=1, old=None, image="", brand=r["brand"], ean="", mpn="", color=r["color"], category="", stock="")
    assert match(row, am90)[0]["id"] == "am90b"


def test_generic_words_and_synonyms():
    chase = [dict(id="chaseb", fam="chase", brand="Carhartt WIP", name="Chase Hoodie", cat="hoodie", color="black", code="", offers=[])]
    row = dict(name="HOODED CHASE SWEAT", url="u", price=1, old=None, image="", brand="Carhartt WIP", ean="", mpn="", color="Black", category="", stock="")
    assert match(row, chase)[0]["id"] == "chaseb"
    low = [dict(id="c", fam="c", brand="Converse", name="Chuck 70 Low", cat="shoes", color="black", code="", offers=[])]
    row.update(name="CHUCK 70 OX", brand="Converse")
    assert match(row, low)[0]["id"] == "c"


def test_variant_words_block_false_matches():
    camp = [dict(id="campb", fam="campus", brand="adidas", name="Campus 00s", cat="shoes", color="black", code="", offers=[])]
    row = dict(name="CAMPUS 00S BETA", url="u", price=54, old=None, image="", brand="adidas", ean="", mpn="", color="Black", category="", stock="")
    assert match(row, camp)[0] is None
    row["name"] = "adidas Originals CAMPUS 00S UNISEX - Sporta apavi - core black"
    assert match(row, camp)[0]["id"] == "campb"
    am = [dict(id="am90b", fam="am90", brand="Nike", name="Air Max 90", cat="shoes", color="black", code="", offers=[])]
    row.update(name="NIKE AIR MAX 90 LTR GS SHOES", brand="nike")
    assert match(row, am)[0] is None


def test_variant_in_url_and_kids_letter():
    from pipeline import variant_conflict
    assert variant_conflict("Campus 00s", "CAMPUS 00S", "https://ballzy.eu/en/product/campus-00s-beta-js3790-10-cnf")
    assert not variant_conflict("Campus 00s", "CAMPUS 00S", "https://ballzy.eu/en/product/campus-00s-hq8708-10-cnf")
    assert variant_conflict("Campus 00s", "ADIDAS ORIGINALS Sporta apavi 'Campus 00s J'", "")
    assert not variant_conflict("Air Force 1 '07", "Nike Sportswear AIR FORCE 1 07 - Sporta apavi - white", "")


def test_women_snow_rugged_variants():
    from pipeline import variant_conflict
    assert variant_conflict("Campus 00s", "CAMPUS 00s W", "")
    assert variant_conflict("Campus 00s", "ADIDAS ORIGINALS Sniega apavi 'Campus 00s'", "")
    assert variant_conflict("Chuck 70 Hi", "CHUCK 70 RUGGED HI", "")
    assert not variant_conflict("Old Skool", "VANS OLD SKOOL SNEAKERS", "https://sportland.lv/product/vans_womens_old_skool_shoes_vn000d6wy281")
