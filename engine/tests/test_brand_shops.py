"""Brands' own shops (Liu Jo, Pinko, Armani, Steve Madden), the learned reading order, and sold-out pages."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import reader
from matcher import normalize as N


def test_codes_as_modivo_and_the_brand_write_them():
    for brand, modivo, own in (("liu jo", "Liu Jo Sport Džemperis TF6180 MS59L Tumši pelēka", "TF6180MS59L22222XS"),
                               ("pinko", "PINKO Bleizers Amora Giacca 106099 A2ZU Pelēks", "106099A2ZUZ99"),
                               ("ea7", "EA7 Emporio Armani Veste 7W000477 AF12476 UC001 Melns", "7W000477 AF12476 UC001"),
                               ("emporio armani", "Laiviņas Emporio Armani X3E488 XF271 00002 Melns", "X3E488 XF271 00002"),
                               ("steve madden", "Puszābaki Steve Madden Braker SM11005039 Melns", "11005039-04004-003")):
        a, b = N.parse_style_code(brand, modivo)[0], N.parse_style_code(brand, own)[0]
        assert a and a == b, (brand, a, b)
    assert N.parse_style_code("liu jo", "Liu Jo Sport Regular Fit")[0] is None


def test_pinko_product_object():
    d = {"id": 1, "title": "Jacket", "handle": "jacket-104456a3m0z05", "tags": ["CAT1_clothing", "GENDER_donna", "White"], "type": "Clothing/Jackets",
         "featured_image": "//x/y.jpg", "variants": [
             {"option1": "36", "sku": "104456A3M0Z0502501", "available": False, "price": 40000, "barcode": "8053583052685"},
             {"option1": "38", "sku": "104456A3M0Z0502502", "available": True, "price": 54600, "barcode": "8053583052692"}]}
    page = 'Shopify.currency = {"active":"EUR","rate":"1.0"};' + json.dumps(d, separators=(",", ":"))
    r = reader.parse_page(page, "https://www.pinko.com/en-eu/products/jacket-104456a3m0z05", "clothing")
    assert (r["price"], r["color"], r["in_stock"]) == (546.0, "White", True) and r["crumbs"].startswith("Women")
    assert reader.parse_page(page.replace('"EUR"', '"USD"'), "https://www.pinko.com/en-eu/products/jacket-104456a3m0z05") is None


def test_one_address_per_liujo_colour():
    import re
    key = re.compile(reader.SHOPS["liujo"]["key"])
    a, b = (key.search(f"https://www.liujo.com/lv/knit-with-laces-TF6082MS63L22222{z}.html").group(1) for z in ("XS", "T.U."))
    assert a == b == "TF6082MS63L22222"


def test_learned_order_prefers_models_another_company_lists():
    def prod(i, shops):
        return {"id": str(i), "brand": "HUGO", "name": "Kahula", "offers": [
            {"shop": s, "title": t, "url": u} for s, t, u in shops]}
    ps = [prod(i, [("modivo", "HUGO Kleita Kahula 50534754 Melns", "https://modivo.lv/x")]) for i in range(30)]
    T = reader.Targets(ps, "aboutyou")
    named = T.value("https://www.aboutyou.lv/p/hugo/kleita-kahula-32616038")
    other = T.value("https://www.aboutyou.lv/p/hugo/kleita-zorbaxa-32616039")
    own = T.value("https://www.aboutyou.lv/p/edited/kleita-kahula-32616040")
    assert named > other > own == 0
    assert T.value("https://www.aboutyou.lv/p/lun-ir-studio/blauze-hugo-32616041") == 0


def test_half_a_code_never_joins_two_items():
    import pipeline
    def p(i, shop, title):
        return {"id": i, "brand": "Armani Exchange", "name": title, "cat": "apparel", "color": "black", "code": "", "offers": [
            {"shop": shop, "title": title, "url": f"https://{shop}/{i}", "price": 50, "match": "N"}]}
    a, b = p("a", "armani", "Sweatshirt XW003170 AF18853 UC001"), p("b", "modivo", "Sweatshirt XW001848 AF18853 UC001")
    assert not pipeline.article_codes(a) & pipeline.article_codes(b)
    c = p("c", "modivo", "Sweatshirt XW003170 AF18853 UC001")
    assert pipeline.article_codes(a) & pipeline.article_codes(c)


def test_offers_with_another_makers_code_leave_unless_a_barcode_ties_them():
    import pipeline
    o = lambda shop, title, match, g=(): {"shop": shop, "title": title, "match": match, "gtins": list(g), "url": f"https://{shop}/x"}
    p = {"id": "x", "brand": "Liu Jo", "offers": [o("eapavi", "Soma Liu Jo AF6099 E1065 Brūns", "N", ["1"]), o("modivo", "Liu Jo Soma AF6099 E1168 Brūna", "B", ["2"]),
                                                  o("liujo", "Bag AF6099E106522222", "B")]}
    assert pipeline.drop_other_codes(p) == 1 and [x["shop"] for x in p["offers"]] == ["eapavi", "liujo"]
    p = {"id": "y", "brand": "Liu Jo", "offers": [o("eapavi", "AF6099 E1065", "N", ["1"]), o("modivo", "AF6099 E1168", "A", ["1"])]}
    assert pipeline.drop_other_codes(p) == 0


def test_a_products_own_page_is_not_another_variant(tmp_path, monkeypatch):
    monkeypatch.setattr(reader, "DATA", str(tmp_path))
    monkeypatch.setattr(reader.store, "save", lambda *a, **k: None)
    o = {"shop": "mysport", "url": "https://www.mysport.lv/lv/viking-veme-mid-gtx-r-kids-shoes-black.html", "title": "Viking Veme Mid GTX R kids shoes", "price": 54.97, "match": "N"}
    p = {"id": "viking-veme", "brand": "Viking", "name": "Veme Mid GTX R", "cat": "shoes", "color": "black", "auto": True, "offers": [o], "eans": []}
    r = {"name": "Viking Veme Mid GTX R kids shoes black", "price": 49.97, "in_stock": True, "sizes": {}, "image": "", "gtins": [], "color": "black", "mpn": ""}
    prods = [p]
    reader.finish({"products": prods}, prods, [("refresh", p, o, r, None)], {}, {}, str(tmp_path / "state.json"))
    assert p["offers"] and p["offers"][0]["price"] == 49.97
