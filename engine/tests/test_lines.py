import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pipeline as PL  # noqa: E402


def P(name, title, url="", cat="jeans"):
    return {"name": name, "cat": cat, "offers": [{"title": title, "url": url}]}


def test_big_and_tall_is_another_item():
    assert PL.line_conflict(P("501 Original", "501 ORIGINAL JEANS"), "Levi's Big & Tall Standarta Džinsi '501 Original'")


def test_same_line_written_differently_is_fine():
    assert not PL.line_conflict(P("OLMBang", "Only Maternity Barrel bikses 'OLMBang'"), "OLMBANG Uzliesmojis fit Bikses")
    assert not PL.line_conflict(P("Plus Mike", "Jack & Jones Plus džinsa bikses Mike"), "Plus Size JJIMIKE NOOS PLS")


def test_petite_and_tall():
    assert PL.line_conflict(P("Kamma", "Vero Moda Tall Plati gali Bikses 'KAMMA'"), "Vero Moda bikses Kamma")
    assert PL.line_conflict(P("Wauw", "Only Petite Šaurs Džinsi 'WAUW'"), "ONLY Džinsi Wauw 15219241 Zils Skinny Fit")


def test_shoes_are_not_lines():
    assert not PL.line_conflict(P("Air Max Plus", "Nike Air Max Plus", cat="shoes"), "Air Max Plus TN")


def test_types_straps_tops_belts():
    import ptypes
    t = lambda *x: ptypes.type_and_style("apparel", list(x))[0]
    assert t("Aude Īsa kleita", "https://only.com/lv-lv/product/15374742/u-kakls-platas-siksnas-isa-kleita") == "kleitas"
    assert t("TSELLA Augša", "https://veromoda.com/lv-lv/product/x/regulara-piemerotiba-u-kakls-platas-siksnas-augsa") == "tkrekli"
    assert t("Tara Augša", "Vero Moda Blūze Tara 10346962") == "krekli"
    assert t("Josta Calvin Klein Dress Plaque 35mm") == "jostas"
    assert t("JDY bikses Say", "mw-linen-belt-shorts-wvn") != "jostas"


def test_underwear_type():
    import ptypes
    t = lambda *x: ptypes.type_and_style("apparel", list(x))[0]
    assert t("HUGO Pidžama Nite 50570157 Melns") == "vela"
    assert t("Calvin Klein Underwear Klasiskās biksītes LV00QF8524") == "vela"
    assert t("Tommy Hilfiger bokseri 3 pāri") == "vela"
    assert t("NIKE PRO DRI-FIT FITNESS SHORTS sporta apakšveļa") != "vela"
    assert t("Tommy Hilfiger bikini biksītes") == "peldkostimi"
    assert t("Asics Core Train Print Bra, Black | Sporta Krūšturis") != "vela"
