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


def _page(name, brand, price, color, img, mpn=""):
    import json as _j
    ld = {"@type": "Product", "name": name, "brand": {"name": brand}, "image": img, "color": color, "mpn": mpn,
          "offers": {"price": price, "priceCurrency": "EUR", "availability": "https://schema.org/InStock"}}
    return f'<html><script type="application/ld+json">{_j.dumps(ld)}</script></html>'


def test_auto_catalogue_creates_and_joins(tmp_path, monkeypatch):
    """Two shops, one model unknown to kaapa: it becomes one product with both offers; a kids page is not merged."""
    import json, reader
    (tmp_path / "products.json").write_text(json.dumps({"products": []}))
    pages = {
        "https://a.test/sitemap.xml": "<urlset><loc>https://a.test/p/nike-air-max-plus-black-1</loc><loc>https://a.test/p/nike-air-max-plus-j-2</loc></urlset>",
        "https://a.test/p/nike-air-max-plus-black-1": _page("NIKE AIR MAX PLUS SHOES brīvā laika apavi", "Nike", 180, "Melna", "https://img/1.jpg"),
        "https://a.test/p/nike-air-max-plus-j-2": _page("NIKE AIR MAX PLUS GS SHOES", "Nike", 120, "Melna", "https://img/2.jpg"),
        "https://b.test/sitemap.xml": "<urlset><loc>https://b.test/p/nike/air-max-plus-99</loc></urlset>",
        "https://b.test/p/nike/air-max-plus-99": _page("Nike Sportswear Sneakers 'AIR MAX PLUS'", "Nike Sportswear", 169.9, "melns", "https://img/3.jpg"),
    }

    class FakePolite:
        def __init__(self, shop, cfg):
            self.ok, self.count, self.blocks, self.deadline = True, 0, 0, 9e18

        def out_of_time(self):
            return False

        def get(self, url, binary=False):
            self.count += 1
            t = pages.get(url)
            return t.encode() if binary and t else t

    monkeypatch.setattr(reader, "DATA", str(tmp_path))
    monkeypatch.setattr(reader, "Polite", FakePolite)
    monkeypatch.setattr(reader, "SHOPS", {
        "sa": dict(base="https://a.test", sitemaps=["https://a.test/sitemap.xml"], product=r"^https://a\.test/p/.+$", render="static"),
        "sb": dict(base="https://b.test", sitemaps=["https://b.test/sitemap.xml"], product=r"^https://b\.test/p/.+$", render="static")})
    reader.run(["sa", "sb"], 50)
    import store
    P = store.load(str(tmp_path))["products"]
    plus = [p for p in P if p["name"] == "Air Max Plus"]
    assert len(plus) == 1 and sorted(o["shop"] for o in plus[0]["offers"]) == ["sa", "sb"]
    assert plus[0]["brand"] == "Nike" and plus[0]["color"] == "black" and plus[0]["cat"] == "shoes"
    assert any(p["name"] == "Air Max Plus GS" for p in P)  # kids version stays separate


def test_targets_rank_pages_for_products_other_shops_list():
    import reader
    products = [
        {"brand": "Nike", "name": "Air Force 1 '07", "code": "CW2288-111", "offers": [{"shop": "ballzy"}]},
        {"brand": "New Balance", "name": "550", "code": "", "offers": [{"shop": "ballzy"}]},
        {"brand": "adidas", "name": "Samba OG", "code": "B75806", "offers": [{"shop": "sportland"}]},
    ]
    t = reader.Targets(products, "sportland")
    assert t.score("https://shop.lv/nike-air-force-1-07-cw2288-111-white") == 3
    assert t.score("https://shop.lv/sneakers/nike-air-force-1-07-white") == 2
    assert t.score("https://shop.lv/new-balance-550-white-green") == 2
    assert t.score("https://shop.lv/puma-550-socks") == 0  # "550" without the brand is not enough
    assert t.score("https://shop.lv/adidas-samba-og-b75806") == 0  # sportland already lists Samba


def test_kinds_names_and_families():
    from catalog import category, model_name, family
    from matcher import normalize as N
    assert category("adidas Gazelle - Beige | Footshop", "https://www.footshop.eu/en/727-adidas-gazelle/colour-beige") == "shoes"
    assert category("KNU SKOOL", "https://ballzy.eu/en/product/knu-skool-vn000d6zcjk1-045-cnf") == "shoes"
    assert category("W NSW TEE", "https://ballzy.eu/en/product/w-nsw-tee-ii4228-503-m-cnf") == "apparel"  # 503 is no Levi's fit
    assert category("Samba OG T-Shirt") == "apparel"
    assert model_name("Nike Sportswear Zemie brīvā laika apavi 'Air Force 1 '07'", "nike") == "Air Force 1 '07"
    assert model_name("Jordan Tatum 4 (GS", "jordan").endswith("Tatum 4 GS")
    assert family("adidas", "Firebird", "jacket") != family("adidas", "Firebird", "jeans")
    assert N.same_kind("hoodie", "jacket") and not N.same_kind("shoes", "jacket") and not N.same_kind("jeans", "jacket")


def test_sizes_from_magento_pages():
    import reader
    t = r'''"variants\":[{\"attributes\":[{\"code\":\"size\",\"label\":\"36\"}],\"product\":{\"stock_status\":\"OUT_OF_STOCK\"}},{\"attributes\":[{\"code\":\"size\",\"label\":\"36.5\"}],\"product\":{\"stock_status\":\"IN_STOCK\"}}]'''
    assert list(reader.page_sizes(t)) == [("36", False), ("36.5", True)]
    t2 = '"code":"size","label":"Size","options":[{"id":"55","label":"42","products":["11"]},{"id":"56","label":"43","products":[]}]'
    assert list(reader.page_sizes(t2)) == [("42", True), ("43", False)]


def test_busy_server_stops_after_five_503(monkeypatch):
    import reader
    import urllib.error, urllib.request
    calls = []

    def fake_urlopen(req, timeout=0):
        calls.append(req.full_url)
        raise urllib.error.HTTPError(req.full_url, 503, "busy", {}, None)

    p = reader.Polite.__new__(reader.Polite)
    p.shop, p.cfg, p.delay, p.last, p.blocks, p.count, p.busy = "x", {}, 0, 0.0, 0, 0, 0
    p.deadline, p.ok = 1e18, True
    p.rp = type("R", (), {"can_fetch": lambda self, ua, u: True})()
    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    for i in range(20):
        p.get(f"https://example.lv/p{i}")
    assert len(calls) == reader.BUSY_LIMIT and p.blocks >= 2


def test_puma_style_colour_and_barcode():
    html = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Product","name":"Speedcat OG Sneakers Unisex",'
            '"sku":"197670315807","color":"PUMA Black-PUMA White","model":"398846","brand":{"@type":"Brand","name":"PUMA"},'
            '"image":["https://images.puma.com/image/upload/w_2000/global/398846/01/sv01/fnd/EEA/fmt/png/Speedcat"],'
            '"offers":{"@type":"Offer","price":77,"priceCurrency":"EUR","availability":"https://schema.org/InStock"}}</script>')
    r = parse_page(html, "https://eu.puma.com/lv/en/pd/speedcat-og-sneakers-unisex/398846")
    assert r["mpn"] == "398846-01" and r["gtin"].endswith("197670315807") and r["price"] == 77.0


def test_results_file_survives_parallel_saves(tmp_path):
    """Shops of one job save to one file at the same time (Bestseller job, 24 Dec): no save may fail."""
    import json
    import threading
    from reader import dump_results
    path = str(tmp_path / "bestseller.json")
    errors = []

    def save(i):
        try:
            for _ in range(20):
                dump_results(path, [], {f"shop{i}": {"pages": i}}, {})
        except Exception as e:  # pragma: no cover - the failure being guarded against
            errors.append(e)
    threads = [threading.Thread(target=save, args=(i,)) for i in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert not errors
    assert "stats" in json.load(open(path, encoding="utf-8"))


def test_masterfoto_codes():
    """Master Foto: its own sku codes are ignored, the maker code comes from the name when the address ends with it,
    and a barcode with the UPC digits moved left is read in the form other shops print."""
    import electronics as E
    u = "https://www.masterfoto.lv/lv/arejie-cietie-diski-hdd-ssd/62188-sandisk-extreme-portable-1tb-ssd-1050mbs-sdssde611t00g25.html"
    r = {"name": "SanDisk Extreme Portable 1TB SSD 1050MB/s SDSSDE61-1T00-G25", "mpn": "141370923VOK"}
    assert E.page_mpn('"mpn":"141370923VOK"', r, u, "masterfoto") == "SDSSDE61-1T00-G25"
    r2 = {"name": "Intenso microSDHC 32GB Class 10", "mpn": "141371118VOK"}
    assert E.page_mpn('"mpn":"141371118VOK"', r2, "https://www.masterfoto.lv/lv/atminas-kartes/1-intenso-microsdhc-32gb.html", "masterfoto") == ""
    assert E.upc_forms(["6196591825574"]) == ["0619659182557"]
    assert E.upc_forms(["0619659182557"]) == []


def test_balticdata_table():
    """Baltic Data (read 26 Dec 2026): no Product JSON-LD; maker code, maker and barcodes come from the parameter table;
    in-store 2xx barcodes are not EANs; the leaf category decides the type (top section 'Telefoni' holds FM modulators)."""
    import electronics as E

    def row(label, val):
        return (f'<div class="bd-product-detail-param-row"><div class="bd-product-detail-param-label">{label}</div>'
                f'<div class="bd-product-detail-param-value">{val}</div></div>')
    html = ('<nav class="bd-product-detail-breadcrumbs" aria-label="x"><a href="/lv/a">Datortehnika</a> <a href="/lv/a/b">Monitori</a></nav>'
            '<h1><span class="bd-product-detail-title-text">Monitors Benq PD2730S 27 IPS</span></h1>'
            '<span class="bd-product-detail-current-price" data-product-detail-price>1076.95&nbsp;€</span>'
            + row("Artikuls", "9H.LN7LA.TBE") + row("Preces kods", "BD125789") + row("Ražotājs", "BenQ")
            + '<div class="bd-product-detail-param-row"><div class="bd-product-detail-param-label">Svītru kodi</div>'
              '<div class="eanContainer bd-product-detail-param-value bd-product-detail-ean-value"><span>4718755094842</span><span>2000001440117</span></div></div>'
            + 'Ielikt grozā')
    u = "https://www.balticdata.lv/lv/datortehnika/monitori-un-piederumi/monitori/monitors-benq-pd2730s-27-ips"
    r = E.parse(html, u)
    assert (r["brand"], r["mpn"], r["gtins"], r["price"], r["in_stock"]) == ("BenQ", "9H.LN7LA.TBE", ["4718755094842"], 1076.95, True)
    key, it = E.describe(html, r, u, "balticdata")
    assert key == "benq:9HLN7LATBE" and it["sub"] == "monitori"
    r2 = dict(r, name="FM Modulators Baseus T typed S-13 Black", brand="Baseus", mpn="CCMT000101", crumbs="Telefoni, Viedpulksteņi > FM Modulatori")
    assert E.describe("", r2, "https://www.balticdata.lv/lv/mobilie_telefoni_un_viedtalruni/fm-modulatori/fm-modulators-baseus-t-typed-s-13-black", "balticdata")[0] is None


def test_proline_page():
    """proline.lv (29 Dec 2026): JSON-LD Product with mpn, gtin12 and EUR price with VAT; Latvian /lv/shop/ addresses only."""
    import re
    import electronics as E
    u = "https://proline.lv/lv/shop/12268628-13/verbatim/datorpele-verbatim-deluxe-grey.html"
    assert re.match(E.ESHOPS["proline"]["product"], u)
    assert not re.match(E.ESHOPS["proline"]["product"], u.replace("/lv/shop/", "/en/shop/"))
    h = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Product","name":"Datorpele Verbatim Deluxe Grey",'
         '"sku":"12268628","brand":{"@type":"Brand","name":"Verbatim"},"mpn":"49041V","gtin12":"023942490418","offers":{"@type":"Offer",'
         '"price":"21.79","priceCurrency":"EUR","availability":"https://schema.org/InStock"}}</script>'
         '<script type="application/ld+json">{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":['
         '{"@type":"ListItem","position":1,"name":"Sākums"},{"@type":"ListItem","position":2,"name":"Peles"}]}</script>')
    r = E.parse(h, u)
    assert r["price"] == 21.79
    key, it = E.describe(h, r, u, "proline")
    assert key == "verbatim:49041V" and it["sub"] == "peles" and it["eans"] == ["0023942490418"]


def test_sale_on_needs_many_moved_prices():
    from reader import sale_on, page_no
    assert not sale_on([(10, 5)] * 10)                                  # too few pages to say anything
    assert not sale_on([(10, 10)] * 38 + [(10, 5)] * 2)                 # an ordinary day
    assert not sale_on([(10, 10.2)] * 40)                               # cents do not count
    assert sale_on([(80, 40)] * 25 + [(50, 50)] * 15)                   # a shop-wide sale
    assert sale_on([(40, 80)] * 25 + [(50, 50)] * 15)                   # and the end of one
    assert page_no("https://www.aboutyou.lv/p/vans/authentic-30892750") == 30892750 and page_no("https://a.test/x") == "https://a.test/x"


def test_shop_wide_sale_rereads_prices_read_today(tmp_path, monkeypatch):
    """1,100 offers were read this morning at 80 EUR. If the shop's prices still hold, they are left alone; if a sale
    started since, the run re-reads them, compared items first, and remembers which pages it did."""
    import json, reader, store
    T = reader.TODAY

    def go(price, state=None):
        prods = []
        for i in range(1100):
            o = [dict(shop="sa", url=f"https://a.test/p/shoe-{200000 + i}", title=f"Nike Shoe {i}", price=80.0, checked=T, gtins=[], match="A", inStock=True)]
            if i >= 1050:
                o.append(dict(shop="sb", url=f"https://b.test/p/shoe-{i}", title=f"Nike Shoe {i}", price=70.0, checked=T, gtins=[], match="A", inStock=True))
            prods.append(dict(id=f"nike-shoe-{i}", fam=f"nike-shoe-{i}", auto=True, gender="women", hex=[], image="", brand="Nike", name=f"Shoe {i}", cat="shoes", color="black", code="", eans=[], offers=o))
        for f in tmp_path.rglob("*"):
            if f.is_file():
                f.unlink()
        (tmp_path / "products.json").write_text(json.dumps({"products": prods}))
        if state:
            (tmp_path / "reader-state.json").write_text(json.dumps(state))
        asked = []

        class FakePolite:
            def __init__(self, shop, cfg):
                self.ok, self.count, self.blocks, self.deadline = True, 0, 0, 9e18

            def out_of_time(self):
                return False

            def get(self, url, binary=False):
                self.count += 1
                asked.append(url)
                n = url.rsplit("-", 1)[-1]
                t = _page(f"Nike Shoe {int(n) - 200000}", "Nike", price, "melns", "") if "/p/" in url else "<urlset></urlset>"
                return t.encode() if binary else t

        monkeypatch.setattr(reader, "DATA", str(tmp_path))
        monkeypatch.setattr(reader, "Polite", FakePolite)
        monkeypatch.setattr(reader, "SHOPS", {"sa": dict(base="https://a.test", sitemaps=["https://a.test/sitemap.xml"], product=r"^https://a\.test/p/.+$", render="static")})
        reader.run(["sa"], 300)
        P = {p["id"]: p for p in store.load(str(tmp_path))["products"]}
        return [u for u in asked if "/p/" in u], P, json.loads((tmp_path / "reader-state.json").read_text())["sa"]

    asked, P, st = go(80)
    assert len(asked) == reader.SALE_SAMPLE and "sale" not in st
    asked, P, st = go(40)
    assert 260 <= len(asked) <= 300 and len(set(asked)) == len(asked)
    assert all(next(o["price"] for o in P[f"nike-shoe-{i}"]["offers"] if o["shop"] == "sa") == 40 for i in range(1050, 1100))   # compared items: all
    assert st["sale"]["day"] == T and len(st["sale"]["read"]) == len(asked)
    marked = [p for p in P.values() if any(o.get("sale") for o in p["offers"])]                      # the rest say on the site that a sale is on
    assert len(marked) == 1100 - len(asked) and all(o["price"] == 80 for p in marked for o in p["offers"] if o["shop"] == "sa")
    again, _, st2 = go(40, {"sa": st})
    assert not set(again) & set(asked) and len(st2["sale"]["read"]) == len(asked) + len(again)
