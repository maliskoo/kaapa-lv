"""Which offers a comparison of electronics may rest on, and pages that turned into another product (found 30 Dec 2026)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import electronics as E


def off(shop, price, stock=True):
    return dict(shop=shop, price=price, stock=stock, url=f"https://{shop}/x")


def shops(*offers):
    return [o["shop"] for o in E.shown_offers(list(offers))]


def test_out_of_stock_is_not_compared_while_another_shop_has_it():
    assert shops(off("m79", 5.2), off("masterfoto", 169.94, False)) == ["m79"]


def test_nobody_has_it_shows_one_shop():
    assert shops(off("masterfoto", 20, False), off("dateks", 15, False)) == ["dateks"]


def test_unknown_stock_counts_as_available():
    assert shops(off("balticdata", 30, None), off("m79", 28)) == ["m79", "balticdata"]


def test_old_memory_price_left_out():
    assert shops(off("balticdata", 148.95), off("m79", 851), off("proline", 867.9)) == ["m79", "proline"]
    assert shops(off("balticdata", 283.95), off("m79", 1747)) == ["m79"]
    assert shops(off("multicore", 25.6), off("m79", 108), off("balticdata", 112.95), off("proline", 150.9)) == ["m79", "balticdata", "proline"]


def test_placeholder_price_left_out():
    assert shops(off("m79", 111), off("balticdata", 2328.95)) == ["m79"]
    assert shops(off("m79", 2057), off("proline", 11949.9)) == ["m79"]


def test_real_differences_stay():
    assert shops(off("m79", 14.9), off("proline", 46.79), off("balticdata", 58.95), off("multicore", 66.2)) == ["m79", "proline", "balticdata", "multicore"]
    assert shops(off("balticdata", 1.95), off("proline", 2.79), off("m79", 3.3), off("multicore", 13.92)) == ["balticdata", "proline", "m79", "multicore"]
    assert shops(off("balticdata", 111.95), off("m79", 143)) == ["balticdata", "m79"]


REEL = dict(mpn="", eans=["4040849942204"])


def page(**k):
    return dict(dict(name="Goobay CAT 6 kabelis 305m", brand="Goobay", price=12.81, mpn="94220", gtins=[]), **k)


def test_reused_address_is_let_go():
    u = "https://multicore.lv/product/94220_leduro-led-built-panel-12w-2"
    assert not E.same_item(REEL, "", page(gtins=["4750703023368"]), u, "multicore")
    assert E.same_item(REEL, "", page(gtins=["4040849942204"]), u, "multicore")
    assert E.same_item(REEL, "", page(), u, "multicore")  # no barcode on the page: nothing speaks against it


def test_same_maker_code_with_another_barcode_stays():
    it = dict(mpn="MZ-77E1T0BW", eans=["8806090545931"])
    r = dict(name="Samsung 870 EVO SSD", brand="Samsung", price=99, mpn="MZ77E1T0BW", gtins=["8806090545917"])
    assert E.same_item(it, "", r, "https://proline.lv/x", "proline")
    assert not E.same_item(it, "", dict(r, mpn="MZ-77E2T0BW"), "https://proline.lv/x", "proline")


def test_used_goods_are_not_compared_with_new():
    used = dict(off("multicore", 51.1), title="Gigabyte PSU - GP-P650SS ICE GEU1 - 650 W - USED, REFURBISHED, MISSING CABLES")
    assert shops(used, off("m79", 60)) == ["m79"]
    assert E.shown_offers([used]) == []
    r = dict(name=used["title"], brand="Gigabyte", mpn="GP-P650SS ICE GEU1", gtins=[], price=51.1)
    assert E.describe("", r, "https://multicore.lv/product/x", "multicore") == (None, "used or refurbished")
    assert not E.USED.search("Kabelis Goobay, can be used outdoors")


def test_whole_computers():
    """A complete computer is no SSD or cooler, whatever its name lists; machine-translated mice («austiņas») stay mice."""
    import electronics as E
    for name, sub, want in (("Lenovo ThinkCentre M70s Gen 6 Intel Core Ultra 5 225 16 GB DDR5-SDRAM 512 GB SSD Windows 11 Pro SFF PC Black", "ssd", "datori"),
                            ("Portatīvais dators Lenovo Yoga Slim 7 14IPH11 Ultra 7 355 32GB 1TB W11H Seashell", "ssd", "klepjdatori"),
                            ("Personālais dators MSI PRO AP242P 14M i5-14400 16GB 512GB", "dzesetaji", "datori"), ("Samsung 990 PRO 2TB NVMe SSD", "ssd", "ssd"),
                            ("CHERRY XTRFY M64 bezvadu austiņas", "peles", "peles"), ("CoolerMaster barošanas bloks ELITE Platinum 850FM 850 vati", "dzesetaji", "barosana"),
                            ("HP datora plate eMMC 16GB", "ram", "ram"), ("Apple Watch SE 3 GPS 44 mm pusnakts alumīnija korpuss", "korpusi", "viedpulksteni")):
        assert E.settle(dict(name=name, sub=sub)) == want, name


def test_pictures_that_last():
    import electronics as E
    assert E.picture("https://multicore.lv/image/260842140/a.jpg") == "" and E.picture("https://pictures.m79.lv/a.jpg") == "https://pictures.m79.lv/a.jpg" and E.picture(None) == ""
