"""Beauty: one barcode is one item; names only catch a wrong barcode."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import beauty as B  # noqa: E402


def test_barcodes_in_one_form():
    assert B.ean("0000030149649") == B.ean("30149649") == "30149649"      # Drogas pads a short code with zeros
    assert B.ean("3600531720995") == "3600531720995" and B.ean("3600531720996") is None
    assert B.ean("2000000000015") is None                                   # a shop's own in-store code
    assert B.ean12("801100389146") == "8011003891467"                      # Douglas leaves the check digit out
    assert B.ean12("000003014964") == "30149649" and B.ean12("0") is None


def test_kinds_from_the_shops_own_sections():
    k = B.kind
    assert k(["Dekoratīvā kosmētika", "Acis", "Skropstu tušas"], "", "woman") == "skropstu-tusa"
    assert k(["kosmetika", "acim", "skropstu tusas"], "") == "skropstu-tusa"          # an address without the Latvian marks
    assert k(["Dekoratīvā kosmētika", "Vaigu sārtumi"], "pūderveida vaigu sārtums") == "vaigiem"
    assert k(["smarzas", "Smaržas"], "Parfimērijas ūdens sievietēm") == "smarzas-sievietem"
    assert k(["Smaržas", "Vīriešu smaržas"], "dezodorants vīriešiem", "man") == "dezodoranti"
    assert k(["Ķermenis", "Erotika"], "masāžas eļļa") is None and k(["Mutes dobuma kopšana"], "zobu pasta") is None


def test_sizes_and_shades():
    assert B.amount("6,6 ml") == (6.6, "ml") and B.amount("1 l") == (1000, "ml") and B.amount("2 x 50 ml") is None
    assert B.shade_of("(tonis) 003 Passion Juice 6,6 ml") == "003 Passion Juice"
    assert B.strip_brand("Maybelline Lash Sensational", "Maybelline New York") == "Lash Sensational"
    assert B.same_amount((7, "ml"), (7.2, "ml")) and not B.same_amount((50, "ml"), (100, "ml"))


NOTINO = """<script type="application/ld+json">{"@type":"BreadcrumbList","itemListElement":[{"item":{"@id":"/","name":"Sākumlapa"}},{"item":{"name":"Dekoratīvā kosmētika"}},{"item":{"name":"Lūpas"}},{"item":{"name":"Lūpu spīdumi"}}]}</script>
<script id="__APOLLO_STATE__" type="application/json">%s</script>"""


def notino(**over):
    def v(i, e, shade, price, state="CanBeBought", **k):
        return dict(webId=i, eanCode=e, name="Lifter Gel", variantName="Lūpu eļļa spožam mirdzumam", additionalInfo=f"(tonis) {shade} 6,6 ml", gender="woman",
                    url=f"/maybelline-new-york/lifter-gel/p-{i}/", attributes=dict(Shade=dict(name=shade), VoucherDiscount=dict(code="sale", discountedPrice=round(price * .8, 2))),
                    parameters=dict(amount=6.6, package="6,6", unit="ml"), price=dict(value=price, currency="EUR"), colors=["#FDC0A4"],
                    media=dict(mainImage=dict(src=f"maybelline/{e}_01-o/x.jpg")), availability=dict(state=state), **k)
    st = {"CatalogProduct:1": dict(url="/maybelline-new-york/lifter-gel/", brand={"__ref": "Brand:1"}, variants=[{"__ref": "CatalogVariant:1"}, {"__ref": "CatalogVariant:2"}]),
          "Brand:1": dict(name="MAYBELLINE NEW YORK"), "CatalogVariant:1": v(1, "3600531720995", "003 Passion Juice", 7.1), "CatalogVariant:2": v(2, "3600531721022", "006 Strawberry Shake", 6.7, "Unavailable"),
          "CatalogVariant:9": v(9, "3600531721039", "a related product", 1.0)}
    return NOTINO % json.dumps(st)


def test_notino_every_shade_with_the_shelf_price_and_the_code_beside_it():
    rows = B.notino_page(notino(), "https://www.notino.lv/maybelline-new-york/lifter-gel/")
    assert [r["e"] for r in rows] == ["3600531720995", "3600531721022"]     # the related product is not this page's
    a, b = rows
    assert a["p"] == 7.1 and a["cp"] == 5.68 and a["cc"] == "SALE" and a["h"] == "#fdc0a4" and a["k"] == "lupu-spidumi" and a["v"] == "003 Passion Juice"
    assert a["s"] == 1 and b["s"] == 0


def makeup(variants, gtin="8011003993802", out=()):
    p = dict(id=4146, brand=dict(title="Versace"), title="Versace Bright Crystal", subTitle="tualetes ūdens", variants=variants, notAvailableVariants=list(out), media=[],
             breadcrumbs=[dict(title="MAKEUP", link="/"), dict(title="Parfimērija", link="/categorys/3/"), dict(title="Sieviešu parfimērija", link="/categorys/324237/")])
    q = json.dumps(json.dumps({"queries": [{"queryKey": ["shop", "product", 4146], "state": {"data": p}}]}))
    price = next((v["price"]["current"] for v in variants if v.get("isDefault")), 0)
    return f'<meta itemProp="gtin13" content="{gtin}"/><meta itemProp="price" content="{price}"/><script>window.__staticQueryClientHydrationData = JSON.parse({q})</script>'


def test_makeup_barcode_belongs_to_the_variant_shown_first():
    v = lambda t, p, d=False: dict(title=t, price=dict(current=p), inStock=True, isDefault=d)
    r = B.makeup_page(makeup([v("30 ml", 46.22, True), v("50 ml", 57.32), v("90 ml", 76.22)]), "https://makeup.lv/product/4146/")
    assert len(r) == 1 and r[0]["e"] == "8011003993802" and r[0]["p"] == 46.22 and r[0]["q"] == "30 ml" and r[0]["n"] == "Bright Crystal" and r[0]["k"] == "smarzas-sievietem"
    assert B.makeup_page(makeup([v("30 ml", 46.22), v("50 ml", 57.32)]), "https://makeup.lv/product/4146/") == []     # nothing says whose barcode it is
    assert B.makeup_page(makeup([v("30 ml (testeris)", 30, True)]), "https://makeup.lv/product/4146/") == []


DOUGLAS = """<div class="plist"><div class="product_element lv"><a href="https://www.douglas.lv/lv/katalogs/isadora-the-build-up-extra-volume-mascara/?item=65830" ><img class="product-photo" src="https://media.douglas.lv/cache/images/35.webp"/>
<span class="colors clearfix"><span class="color" data-variant-color="65830" style="background: #1A1A1C"></span><span class="color" data-variant-color="65831" style="background: #40292A"></span></span><span class="volume">10 ml</span></a><a data-id="65830"></a></div>
<a class="page" href="?page=2">2</a><a class="page" href="?page=112">112</a><script>x={"availability_status":"Available","backfill":"no","brand":"ISADORA","cart_entry":undefined,"classification":"Skropstu tuša | kuplinoša","color":"Super Black","delivery_mode":undefined,"id":"65830","interaction":"view",
"main_category":"Skropstu tušas (82)","master_id":"38499","master_name":"The Build Up Extra Volume Mascara","name":"The Build Up Extra Volume Mascara","onsale":"1","price":13.79,"price_net":11.4,"price_regular":22.99,"second_id":"733335207870","size":"none","type":"PRODUCT","variant_name":"Super Black","variants":"yes"}</script>"""


def test_douglas_list():
    rows, shades, last = B.douglas_list(DOUGLAS, "make-up")
    assert last == 112 and len(rows) == 1
    r = rows[0]
    assert r["e"] == "7333352078704" and r["p"] == 13.79 and r["q"] == "10 ml" and r["v"] == "Super Black" and r["h"] == "#1a1a1c" and r["s"] == 1 and r["g"] == "d38499"
    assert shades == [("65831", "/lv/katalogs/isadora-the-build-up-extra-volume-mascara/?item=65831", "#40292a")]


def test_drogas_page():
    h = """<script type="application/ld+json">[{"@type":"Product","name":"L`OREAL PARIS Volume Million Lashes Panorama skropstu tuša, Black, 9.9ml","brand":{"name":"L`OREAL PARIS"},"image":"https://media.drogas.lv/x.png","offers":{"price":9.39,"availability":"inStock"}}]</script>
    <script>{"displayUnit":"l","ean":"0000030149649","egiftCard":false}</script>"""
    r = B.drogas_page(h, "https://www.drogas.lv/lv/kosmetika/acim/skropstu-tusas/loreal-paris-volume/p/BP_540062")
    assert r[0]["e"] == "30149649" and r[0]["p"] == 9.39 and r[0]["k"] == "skropstu-tusa" and r[0]["q"] == "9,9 ml"


def test_a_wrong_barcode_does_not_join():
    o = lambda shop, b, q, p: dict(shop=shop, b=b, q=q, p=p)
    assert len(B.agree([o("notino", "Versace", "30 ml", 46), o("makeup", "Versace", "30 ml", 44)])) == 2
    assert B.agree([o("notino", "Versace", "30 ml", 46), o("makeup", "Versace", "90 ml", 76)])[0]["shop"] == "notino"
    assert {x["shop"] for x in B.agree([o("notino", "Givenchy", "50 ml", 80), o("makeup", "Versace", "50 ml", 44), o("douglas", "VERSACE", "50 ml", 60)])} == {"makeup", "douglas"}
    assert len(B.agree([o("notino", "Nivea", "", 2), o("drogas", "NIVEA", "", 12)])) == 1


def test_build_keeps_shades_together(tmp_path, monkeypatch):
    monkeypatch.setattr(B, "BDATA", str(tmp_path / "data" / "skaistums"))
    rows = B.notino_page(notino(), "https://www.notino.lv/maybelline-new-york/lifter-gel/")
    B.save_rows("notino", rows)
    other = dict(rows[1], g="/product/9/", u="/product/9/", p=5.9, s=1, b="Maybelline New York")   # sold out at Notino, in stock at MAKEUP
    B.save_rows("makeup", [other, dict(rows[0], g="/product/8/", u="/product/8/", p=6.2, b="Maybelline New York")])
    B.build()
    f = json.load(open(tmp_path / "data/skaistums/c/lupu-spidumi.json", encoding="utf-8"))
    assert len(f) == 1 and f[0]["b"] == "Maybelline New York" and f[0]["n"] == "Lifter Gel" and [len(x[5]) for x in f[0]["x"]] == [2, 1]
    ix = json.load(open(tmp_path / "data/skaistums/index.json", encoding="utf-8"))
    assert ix["compared"] == 1 and ix["items"] == 2
    page = open(tmp_path / "s" / "maybelline-new-york-lifter-gel.html", encoding="utf-8").read()
    assert "no 6,20 €" in page and "—" not in page
