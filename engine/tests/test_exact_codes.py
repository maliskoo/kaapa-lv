"""30 Dec 2026: numbers that name the item and its colour join shops even when the rough colours differ; what they must not join."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as PL  # noqa: E402
import proof  # noqa: E402
from catalog import OWN_NUMBERS, article_code  # noqa: E402
from matcher import normalize as N  # noqa: E402


def prod(pid, brand, color, shop, title, mpn="", cat="clothes", **o):
    return dict(id=pid, brand=brand, name=title, cat=cat, color=color, code=article_code(N.norm_brand(brand), mpn, title),
                offers=[dict(shop=shop, title=title, mpn=mpn, url=f"https://{shop}.lv/{pid}", price=20.0, match="N", **o)])


@pytest.mark.parametrize("brand,a,b", [
    ("rieker", "N1305-00", "Puszābaki Rieker CEO-N1305-00 Melns"),
    ("skechers", "406513N-BBLM", "Sandales Skechers Razor Splash 406513N/BBLM Melns"),
    ("icepeak", "852861839I-990", "52861 839 990"),
    ("icepeak", "2-51002-542IO-390", "51002 542 390"),
    ("columbia", "2100881-010", "Pārgājienu apavi Columbia Fairbanks Mid 2100881 Melns"),
    ("jack wolfskin", "4052011-6000", "Sandales Jack Wolfskin Wave Breaker M 4052011 Melns"),
    ("crocs", "207006-485", "Iešļūcenes Crocs Crocband Clog K 207006 Tumši zils"),
    ("hoka", "1168717-ALBR", "Skriešanas apavi Hoka Challenger 8 1168717 Gaiši zils"),
])
def test_two_ways_to_write_one_number(brand, a, b):
    assert article_code(brand, a) and article_code(brand, a) == article_code(brand, b)


def test_shade_name_joins_although_rough_colours_differ():
    ps = [prod("a", "Vero Moda", "grey", "veromoda", "Malou 10266982", "10266982_134", shade="Moon Rock"),
          prod("b", "Vero Moda", "beige", "weekend", "Vero Moda lietusmētelis Malou", "10266982-MOONROCK4644887")]
    out = PL.merge_same_code(ps)
    assert len(out) == 1 and {o["shop"] for o in out[0]["offers"]} == {"veromoda", "weekend"}


def test_other_shade_stays_apart():
    ps = [prod("a", "Vero Moda", "brown", "veromoda", "Malou 10266982", "10266982_134", shade="Moon Rock"),
          prod("b", "Vero Moda", "brown", "weekend", "Vero Moda lietusmētelis Malou", "10266982-CHOCOLATE4644887")]
    assert len(PL.merge_same_code(ps)) == 2


def test_makers_colour_code_speaks_against_a_rough_colour():
    """Nuptse NF0A3C8D in GOE and 4G3: both "black" to us, two jackets."""
    a = dict(shop="ballzy", title="M 1996 RETRO NUPTSE JACKET", mpn="NF0A3C8D_GOE_S_CNF", url="https://ballzy.eu/x")
    b = dict(shop="sportland", title="THE NORTH FACE 1996 RETRO NUPTSE JACKET", mpn=None, url="https://sportland.lv/th_nuptse_jacket_nf0a3c8d_4g3")
    assert proof.shade_of(a, "the north face") == "GOE" and proof.shade_of(b, "the north face") == "4G3"
    assert proof.contradicts({"code": "NF0A3C8D"}, a, b, "the north face")


def test_l_fashion_number_used_again_for_another_model():
    ps = [prod("a", "Icepeak", "black", "mysport", "Icepeak Almonte Mr Mid Cut Men's Shoes, Black", "78266 100 990", "shoes"),
          prod("b", "Icepeak", "black", "weekend", "Icepeak sandales Anluu Mr", "978266100I-990", "shoes")]
    assert ps[0]["code"] == ps[1]["code"] and len(PL.merge_same_code(ps)) == 2
    ps[1]["offers"][0]["title"] = "Icepeak puszābaki Almonte Mr"
    assert len(PL.merge_same_code(ps)) == 1


def test_one_shop_two_items_with_own_barcodes():
    a = {"offers": [dict(shop="modivo", url="u1", gtins=["1"])]}
    assert PL.two_items_of_one_shop(a, {"offers": [dict(shop="modivo", url="u2", gtins=["2"])]})
    assert not PL.two_items_of_one_shop(a, {"offers": [dict(shop="modivo", url="u2", gtins=["1", "2"])]})
    assert not PL.two_items_of_one_shop(a, {"offers": [dict(shop="weekend", url="u3", gtins=["2"])]})


def test_shops_own_numbers_and_model_versions_are_not_codes():
    assert OWN_NUMBERS.search("https://www.aboutyou.lv/p/only/x-1") and OWN_NUMBERS.search("https://www.zalando.lv/x.html")
    assert not OWN_NUMBERS.search("https://www.weekend.lv/x.html")
    assert not N.parse_style_code("new balance", "W880V7")[0]
    assert N.parse_style_code("new balance", "U740NW2") == ("U740", "NW2")
