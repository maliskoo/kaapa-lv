"""Run: python tests/make_samples.py && python -m pytest -q tests"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ingest import read_feed  # noqa: E402
from matcher import normalize as N  # noqa: E402
from matcher.match import cluster, decide, prepare  # noqa: E402
from matcher.vision import Embedder  # noqa: E402

HERE = os.path.dirname(__file__)
EMB = Embedder()
OFFERS = {}
for shop in ("zalando", "aboutyou", "sportland"):
    for o in read_feed(os.path.join(HERE, "feeds", f"{shop}.csv"), shop, os.path.join(HERE, "images")):
        OFFERS[o.shop_id] = prepare(o, EMB)


def test_normalisation():
    assert N.norm_brand("Nike Sportswear") == N.norm_brand("NIKE") == "nike"
    assert N.norm_color("weiß")[0] == N.norm_color("white/white")[0] == "white"
    assert N.norm_size("EU 42,5", "shoes") == N.norm_size("US 9", "shoes") == "42.5"
    assert N.norm_size("W32/L32", "jeans") == N.norm_size("32/32", "jeans") == "W32 L32"
    assert N.parse_style_code("nike", "Nike Air Force 1 07 Sneaker CW2288-111") == ("CW2288", "111")


def test_tier_a_same_ean():
    d = decide(OFFERS["Z1"], OFFERS["A1"], EMB)
    assert d.same and d.tier == "A"


def test_tier_b_article_number():
    d = decide(OFFERS["Z1"], OFFERS["B1"], EMB)
    assert d.same and d.tier == "B"


def test_other_colourway_rejected():
    assert not decide(OFFERS["Z2"], OFFERS["A2"], EMB).same


def test_501_vs_511_rejected():
    d = decide(OFFERS["Z3"], OFFERS["A4"], EMB)
    assert not d.same and "Model numbers" in d.evidence[0]


def test_tier_c_photo_match():
    d = decide(OFFERS["Z3"], OFFERS["A3"], EMB)
    assert d.same and d.tier == "C", d.evidence
    d = decide(OFFERS["Z4"], OFFERS["B2"], EMB)
    assert d.same and d.tier == "C", d.evidence


def test_lookalike_only_similar():
    d = decide(OFFERS["Z4"], OFFERS["A5"], EMB)
    assert not d.same, d.evidence


def test_cluster_and_size_grid():
    products = cluster(list(OFFERS.values()), EMB)
    af1 = next(p for p in products if "air force" in p.title.lower())
    assert {o.shop for o in af1.offers} == {"zalando", "aboutyou", "sportland"}
    assert af1.best_price("42.5").shop == "sportland"
    assert set(af1.size_grid()["42.5"]) == {"zalando", "aboutyou", "sportland"}


def test_geox_code_both_ways():
    from catalog import article_code
    full = "D6811D00043C9999"
    assert article_code("geox", "Jātnieku stila puszābaki Geox D Esmeena D6811D 43 C9999 Melns") == full
    assert article_code("geox", "https://eapavi.lv/p/puszabaki-geox-d-esmeena-d6811d-43-c9999-melns-0000306091832") == full
    assert article_code("geox", "https://www.geox.com/en-LV/ankle_boots-black-esmeena_woman-D6811D00043C9999.html") == full
    assert article_code("geox", "GEOX Sporta apavi 'Kirya B | D92BPB 02214 | 40 (EU)'") == ""  # no colour code: not the full item
