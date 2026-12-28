"""Same style number and roughly the same colour is not the same item (reported 27 Dec 2026: ONLY Poptrash beige)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import proof, reader


def o(shop, title, match="N", mpn="", g=(), **k):
    return dict(shop=shop, title=title, match=match, mpn=mpn, gtins=list(g), url=f"https://{shop}/{title.replace(' ', '-')}", price=20, **k)


def prod(i, name, color, offers, brand="ONLY", cat="apparel"):
    return {"id": i, "brand": brand, "name": name, "color": color, "cat": cat, "code": "", "offers": offers, "eans": sorted({e for x in offers for e in x["gtins"]})}


def shops(ps, i):
    return [x["shop"] for x in next(p for p in ps if p["id"] == i)["offers"]]


CASH, BROWN = ["571000000001", "571000000002", "571000000003"], ["571000000011", "571000000012", "571000000013"]


def test_poptrash_fossil_is_not_pure_cashmere():
    p = prod("beige", "Poptrash", "beige", [o("modivo", "ONLY Bikses Poptrash 15115847 Bess", "B", g=CASH), o("aboutyou", "Bikses ONLPoptrash", "A", g=CASH),
                                            o("weekend", "Only bikses Poptrash", "B", "15115847-FOSSIL4516519"), o("only", "Poptrash Bikses", "A", "15115847_4481", CASH, shade="Pure Cashmere")])
    out, n, _ = proof.split_unproven([p])
    assert n == 1 and shops(out, "beige") == ["modivo", "aboutyou", "only"]
    assert any(x["offers"][0]["shop"] == "weekend" for x in out if x["id"] != "beige")  # kept as its own product


def test_same_shade_name_is_proof():
    p = prod("x", "Poptrash", "beige", [o("only", "Poptrash Bikses", mpn="15115847_4481", g=CASH, shade="Pure Cashmere"), o("weekend", "Only bikses Poptrash", "B", "15115847-PURECASHMERE99")])
    assert proof.split_unproven([p])[1] == 0


def test_unknown_shade_with_a_neighbouring_colour_is_not_proof():
    a = prod("beige", "Poptrash", "beige", [o("modivo", "ONLY Poptrash 15115847 Bess", g=CASH), o("weekend", "Only bikses Poptrash", "B", "15115847-FOSSIL1")])
    b = prod("brown", "Poptrash", "brown", [o("modivo", "ONLY Poptrash 15115847 Bruns", g=BROWN)])
    assert proof.split_unproven([a, b])[1] == 1
    c = prod("black", "Poptrash", "black", [o("modivo", "ONLY Poptrash 15115847 Melns", g=CASH), o("weekend", "Only bikses Poptrash", "B", "15115847-BLACK")])
    assert proof.split_unproven([c, b])[1] == 0  # black is black


def test_disjoint_barcodes_and_names_alone():
    p = prod("s", "Spezial", "white", [o("aboutyou", "Spezial", g=CASH), o("modivo", "adidas Spezial", g=BROWN)], brand="adidas", cat="shoes")
    assert proof.split_unproven([p])[1] == 1
    p = prod("w", "Tensaur", "navy", [o("weekend", "adidas Tensaur"), o("aboutyou", "Tensaur")], brand="adidas", cat="shoes")
    assert proof.split_unproven([p])[1] == 1  # a name and a rough colour prove nothing


def test_only_page_gives_the_shade_name():
    html = '<script type="application/ld+json">{"@type":"Product","name":"Poptrash","offers":{"price":"39.99","priceCurrency":"EUR"}}</script>"pantoneHexCode":"#9f9589","id":"4481","name":"Pure Cashmere","hexCode":"#858585"'
    assert reader.parse_page(html, "https://www.only.com/lv-lv/product/15115847_4481/bikses", "clothing")["shade"] == "Pure Cashmere"


def test_a_kind_of_shoe_is_not_a_model_name():
    p = prod("t", "Puszābaki", "navy", [o("weekend", "Tamaris puszābaki", mpn="12505641-827"), o("aboutyou", "Tamaris Puszābaki")], brand="Tamaris", cat="shoes")
    assert proof.split_unproven([p])[1] == 1


def test_first_page_gets_the_proof_that_confirms_it():
    p = prod("w", "Tensaur", "navy", [o("weekend", "a", g=["1", "2"]), o("aboutyou", "b", g=["2"])], brand="adidas", cat="shoes")
    p["offers"][0].update(match="N", why="Read from the shop's page")
    p["offers"][1].update(match="A", why="Same barcode 2")
    assert proof.split_unproven([p])[1] == 0
    assert (p["offers"][0]["match"], p["offers"][0]["why"]) == ("A", "Same barcode 2")
