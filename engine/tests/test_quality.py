"""Barcodes, item kinds, store owners and barcode merging (engine/quality.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import quality as Q  # noqa: E402
from pipeline import match  # noqa: E402
from reader import parse_page  # noqa: E402


def test_gtin_forms_and_check_digit():
    assert Q.gtin("194500874886") == "0194500874886"      # 12-digit UPC (Footshop) -> 13 digits
    assert Q.gtin("0198731222140") == "0198731222140"     # 13 digits (About You)
    assert Q.gtin("00194500874886") == "0194500874886"    # 14-digit GTIN
    assert Q.gtin("4056566349615") == "4056566349615"     # adidas EAN (Modivo)
    assert Q.gtin("4056566349616") is None                # wrong check digit
    assert Q.gtin("0000000000000") is None and Q.gtin("") is None and Q.gtin("12345") is None


def test_collect_gtins_skips_related_products():
    ld = {"@type": "ProductGroup", "name": "Gazelle", "hasVariant": [
        {"@type": "Product", "gtin": "4056566349615", "offers": {"@type": "Offer", "price": 100}},
        {"@type": "Product", "gtin13": "4056566345457"}],
        "isRelatedTo": [{"@type": "Product", "gtin": "0194500874886"}]}
    assert Q.collect_gtins(ld) == {"4056566349615", "4056566345457"}


def test_parse_page_reads_every_size_barcode():
    # About You: one Product per size, the barcode inside each offer
    html = ('<script type="application/ld+json">[{"@type":"Product","name":"AIR MAX 90","brand":{"name":"Nike"},'
            '"offers":{"@type":"Offer","gtin":"0198731222140","price":149.95,"priceCurrency":"EUR"}},'
            '{"@type":"Product","name":"AIR MAX 90","offers":{"@type":"Offer","gtin":"0198731221259","price":149.95,"priceCurrency":"EUR"}}]</script>')
    r = parse_page(html, "https://www.aboutyou.lv/p/nike/air-max-90-1", "shoes")
    assert r["gtins"] == ["0198731221259", "0198731222140"]
    # Footshop / Modivo: ProductGroup with hasVariant, 12-digit UPCs
    html2 = ('<script type="application/ld+json">{"@type":"ProductGroup","name":"Nike Air Force 1 07","brand":{"name":"Nike"},'
             '"offers":{"price":119.99,"priceCurrency":"EUR"},"hasVariant":[{"@type":"Product","gtin":"194500874886","size":"42"},'
             '{"@type":"Product","gtin":"194500874893","size":"43"}]}</script>')
    r2 = parse_page(html2, "https://www.footshop.eu/en/x.html", "shoes")
    assert r2["gtins"] == ["0194500874886", "0194500874893"]


def test_kinds():
    assert Q.kind_of_texts(["Carhartt WIP Peldšorti 'Chase'"]) == "swim"
    assert Q.kind_of_texts(["Nike sporta soma Gym Club Retro"]) == "bag"
    assert Q.kind_of_texts(["CLUB HOODIE UNISEX - Džemperis ar kapuci - white/black"]) == "warm"
    assert Q.kind_of_texts(["AIR FORCE 1 ´07"]) is None          # the title does not say: no check
    assert Q.kinds_conflict("warm", "swim") and not Q.kinds_conflict("warm", None)
    assert Q.weak_name({"chase"}, "hoodie") and not Q.weak_name({"chase"}, "shoes") and not Q.weak_name({"letterman"}, "jacket")


def _p(pid, shop, title, brand="Nike", name="Club Hoodie", color="white", cat="hoodie", **kw):
    o = dict(shop=shop, title=title, url=f"https://{shop}.example/{pid}", price=50.0, match="N")
    o.update(kw)
    return dict(id=pid, brand=brand, name=name, color=color, cat=cat, offers=[o], auto=True)


def test_match_refuses_other_kind_of_item_and_collection_names():
    hoodie = _p("club", "zalando", "CLUB HOODIE UNISEX - Džemperis ar kapuci - white")
    row = dict(name="Nike sporta soma Gym Club Retro", brand="Nike", url="https://www.weekend.lv/nike-sporta-soma-gym-club-retro-1.html",
               mpn="", ean="", color="white")
    assert match(row, [hoodie])[0] is None
    chase = _p("chase", "zalando", "CHASE - Džemperis ar kapuci - black", brand="Carhartt WIP", name="Chase Hoodie", color="black")
    swim = dict(name="Carhartt WIP Peldšorti 'Chase'", brand="Carhartt WIP", url="https://www.aboutyou.lv/p/carhartt-wip/peldsorti-chase-1",
                mpn="", ean="", color="black")
    assert match(swim, [chase])[0] is None
    crew = dict(name="Carhartt WIP Chase Sweatshirt crewneck", brand="Carhartt WIP", url="u", mpn="", ean="", color="black")
    assert match(crew, [chase])[0] is None
    hooded = dict(name="HOODED CHASE SWEAT", brand="Carhartt WIP", url="u", mpn="", ean="", color="black")
    assert match(hooded, [chase])[0] is chase


def test_match_by_any_shared_size_barcode():
    p = _p("af1", "footshop", "Nike Air Force 1 '07", name="Air Force 1 '07", cat="shoes")
    p["eans"] = ["0194500874886", "0194500874893"]
    row = dict(name="Zemie brīvā laika apavi 'AIR FORCE 1'", brand="Nike", url="https://www.aboutyou.lv/p/x-1", mpn="", ean="",
               eans=["0194500874893"], color="")
    q, tier, why = match(row, [p])
    assert q is p and tier == "A" and "0194500874893" in why


def test_merge_same_ean_and_owners():
    a = _p("ay", "aboutyou", "Calvin Klein Jeans T-Krekls 'CLASSIC'", brand="Calvin Klein", name="Classic", cat="apparel", gtins=["5715422000013", "5715422000020", "5715422000037"])
    b = _p("mo", "modivo", "Calvin Klein Jeans T-krekls J30J325498 Balts", brand="Calvin Klein", name="T-krekls J30J325498", cat="apparel",
           gtins=["5715422000020", "5715422000037"])
    c = _p("ea", "eapavi", "T-krekls Calvin Klein", brand="Calvin Klein", name="T-krekls", cat="apparel", gtins=["5715422000037"])
    for p in (a, b, c):
        p["eans"] = sorted(Q.trusted_eans(p))
    for g in ("5715422000013", "5715422000020", "5715422000037"):
        assert Q.gtin(g) == g
    assert Q.merge_same_ean([a, b, c]) == 2   # About You + Modivo share two sizes, Eapavi joins on its one listed size
    kept = next(p for p in (a, b, c) if p["offers"])
    assert {o["shop"] for o in kept["offers"]} == {"aboutyou", "modivo", "eapavi"}
    assert Q.owners_of(kept) == {"aboutyou", "modivo"}   # Eapavi and Modivo are one company


def test_merge_needs_two_shared_barcodes_when_both_have_many():
    a = _p("x1", "aboutyou", "Nike T-krekls", gtins=["0194500874886", "0194500874893"])
    b = _p("x2", "modivo", "Nike T-krekls", gtins=["0194500874886", "0198731222140"])
    for p in (a, b):
        p["eans"] = sorted(Q.trusted_eans(p))
    assert Q.merge_same_ean([a, b]) == 0   # one shared barcode out of several: could be a parse slip, not proof
