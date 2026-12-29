"""The same tyre: brand, model, size, load/speed, studs, run-flat, carmaker mark. Titles as the shops write them (29 Dec 2026)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import tyres as T


def row(shop, title, p=50, **k):
    r = T.tyre(title, u=f"https://{shop}/{title}", p=p, t=title, **k)
    if r:
        r["k"] = shop
    return r


def same(*rows):
    return len(T.group([dict(r) for r in rows])) == 1


def test_same_tyre_written_three_ways():
    a = row("mmkriepas", "205/55R16 Hankook Winter i*cept RS2 W452 91H")
    b = row("amiriepas", "Hankook 205/55 R16 W452 Winter i*cept RS2 91H 3PMSF")
    c = row("autoriepas", "205/55 R16", brand="Hankook", model="Hankook WINTER I*CEPT RS2 (W452)", li="91", si="H")
    assert same(a, b, c)


def test_code_alone_joins_only_when_one_name_carries_it():
    a, b = row("amiriepas", "Westlake 185/65 R15 SW608 88H"), row("riepubode", "Westlake 185/65 R15 SW608 Snowmaster 88H")
    assert same(a, b)
    c = row("mmkriepas", "185/65R15 Westlake SW608 Frostking 88H")
    assert not any(len(g) == 3 for g in T.group([a, b, c]))
    assert all(len(g) == 1 for g in T.group([dict(a), dict(b), dict(c)]))


def test_different_tyres_stay_apart():
    base = row("mmkriepas", "205/55R16 Continental WinterContact TS 870 91H")
    assert same(base, row("amiriepas", "Continental 205/55 R16 WinterContact TS870 91H"))
    for t in ("Continental 205/55 R16 WinterContact TS 870 P 91H", "Continental 205/55 R16 WinterContact TS 860 91H", "Continental 205/55 R16 WinterContact TS 870 94H XL",
              "Continental 205/55 R16 WinterContact TS 870 91T", "Continental 205/60 R16 WinterContact TS 870 91H", "Continental 205/55 R16 WinterContact TS 870 91H AO",
              "Continental 205/55 R16 WinterContact TS 870 SSR 91H"):
        assert not same(base, row("amiriepas", t)), t


def test_studs():
    s = row("mmkriepas", "185/65R15 Sailun Ice Blazer WST1 88T ar radzēm", s="z")
    n = row("amiriepas", "Sailun 185/65 R15 Ice Blazer WST1 88T radžojama", s="z")
    u = row("riepubode", "Sailun 185/65 R15 Ice Blazer WST1 88T")
    assert s["st"] == 1 and n["st"] == 0 and "st" not in u
    assert same(s, u) and same(n, u)          # not said: joins the only known answer
    assert len(T.group([dict(x) for x in (s, n, u)])) == 3   # two answers: cannot be told


def test_vans_words_and_years():
    assert row("m", "185/80R15C Triangle ConneX Van TV701 103/102R")["c"] == 1
    assert row("m", "165/70 R14", brand="Dynamo", model="Dynamo NORDIC ICE", li="81", si="T")["m"] == "NORDIC ICE"
    r = row("a", "Avon 165/70 R14 ZT5 81T DOT2012")
    assert r["y"] == 2012 and r["m"] == "ZT5"
    assert row("m", "235/70R16 Rotalla Enjoyland H/T RF10 106H DOT21")["y"] == 2021
    assert same(row("a", "Zmax 185/65 R15 Winterhawke 1 88T"), row("b", "185/65 R15", brand="Zmax", model="WINTERHAWKE I", li="88", si="T"))
    assert not same(row("a", "Sailun 195/65 R15 Ice Blazer Alpine+ 91T"), row("b", "Sailun 195/65 R15 Ice Blazer Alpine 91T"))
    assert row("a", "Nokian 315/80R22.5 HAKKAPELIITTA TRUCK D 154/150M TL") is None
    assert row("a", "Michelin 180/55 R17 Road 6 73W") is None


def test_old_stock_is_not_the_cheapest_and_typing_errors_go():
    y = T.date.today().year
    o = [dict(k="a", p=30, y=y - 6), dict(k="b", p=60), dict(k="c", p=62)]
    assert T.best(o)["p"] == 60
    assert [x["p"] for x in T.outliers([dict(k="a", p=18.39), dict(k="b", p=250), dict(k="c", p=260)])] == [250, 260]


def test_robots_wildcards():
    r = T.wildcard_rules("User-agent: *\nDisallow: *?page=\nDisallow: /cart\nAllow: /cart/help$\n\nUser-agent: other\nDisallow: /")
    assert not T.rule_ok(r, "https://x.lv/riepas?page=2") and T.rule_ok(r, "https://x.lv/riepas") and not T.rule_ok(r, "https://x.lv/cart") and T.rule_ok(r, "https://x.lv/cart/help")


def test_marks_after_the_index():
    a = row("m", "285/40R22 Pirelli SCORPION Winter 110W XL L FSL", s="z")
    assert a["mk"] == "l" and a["m"] == "SCORPION Winter"
    assert row("m", "245/45R18 Pirelli CINTURATO P7 (P7C2) 100W XL Seal Inside")["mk"] == "seal"
    assert row("m", "185/60R15 Zeta Trailer Z1 94N TIKAI PIEKABĒM") is None


def test_reading_order_prefers_tyres_others_sell():
    w = T.Counter({"17565r14": 300, "hf20117565r14": 5000})
    a = "https://www.riepugaraza.lv/riepas/vasaras-riepas/hifly/hf201-dot2025-17565r14-117857"
    assert T.wanted(w, a) > T.wanted(w, a.replace("hf201", "other"))


def test_an_overpriced_leftover_does_not_inflate_the_saving():
    import tyre_pages as P
    assert [o[1] for o in P.usual([[0, 75], [1, 82], [2, 85], [3, 391]])] == [75, 82, 85]
    assert [o[1] for o in P.usual([[0, 50], [1, 60]])] == [50, 60]
