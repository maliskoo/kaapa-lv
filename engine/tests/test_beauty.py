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


def test_american_codes_at_douglas_are_whole():
    assert B.ean12("192608260969") == "0192608260969" and B.ean12("020714001230") in ("0020714001230", None, B.ean("020714001230"))
    assert B.ean12("327487251957") == B.ean("3274872519" + "57" + B.ean12("327487251957")[-1])     # Givenchy: the check digit is added
    nyx = [dict(e="", z=z) for z in ("800897003135", "800897827106", "800897836610")]                # Italian-looking, but every one is a whole code
    assert all(B.upc_ok(r["z"]) for r in nyx) and [r["e"] for r in B.settle_upc(nyx)] == ["0" + r["z"] for r in nyx]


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


def page(shop, name, brand, price, crumbs, gtin="", image="", body="", **offer):
    ld = {"@graph": [{"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": c} for i, c in enumerate(["Sākums", *crumbs])]},
                     {"@type": "Product", "name": name, "brand": {"@type": "Brand", "name": brand}, "gtin13": gtin, "image": [image], "offers": {"price": price, "priceCurrency": "EUR", "availability": "https://schema.org/InStock", **offer}}]}
    return f'<script type="application/ld+json">{json.dumps(ld)}</script>{body}'


def test_pharmacy_page():
    h = page("benu", "LA ROCHE-POSAY Effaclar Duo+ M krēms, 40 ml", "LA ROCHE-POSAY", 19.99, ["E - APTIEKA", "Skaistums un ādas kopšana", "Sejas kopšana", "Krēmi"], "3337875863377")
    r = B.shop_page(h, "https://www.benu.lv/p/effaclar", "benu")
    assert r[0]["e"] == "3337875863377" and r[0]["k"] == "kremi" and r[0]["n"] == "Effaclar Duo+ M" and r[0]["t"] == "krēms" and r[0]["q"] == "40 ml" and r[0]["p"] == 19.99
    h = page("benu", "HERBADENT mutes skalojamais līdzeklis 400ml", "HERBADENT", 13.99, ["Higiēna", "Mutes higiēna"], "8594021370713")
    assert B.shop_page(h, "https://www.benu.lv/p/herbadent", "benu") == []
    assert B.shop_page(page("benu", "Krēms sāpēm 50 g", "X", 5, ["Bezrecepšu medikamenti", "Sāpēm"], "8594021370713"), "https://www.benu.lv/p/x", "benu") == []


EURO = (r'<script>push([1,"{\"product\":{\"price\":{\"price\":%d,\"regularPrice\":%d,\"pricePerUnit\":null},\"otherOptions\":{\"isNew\":false},'
        r'\"discount\":{\"promoUrls\":[],\"isPercentage\":false,\"amountDiscountText\":\"\",\"promoTitle\":\"%s\",\"isLoyalty\":%s,\"isCoupon\":%s,\"isSale\":false},\"metaData\":{}}}"])</script>')


def test_euroaptieka_price_for_everybody():
    basket = "Iepērkoties vismaz 9 EUR vērtībā."
    assert B.euro_price(EURO % (1199, 1199, "", "false", "null")) == (11.99, None)
    assert B.euro_price(EURO % (1650, 2538, basket, "false", "false")) == (16.5, None)                # Avène Anti-Redness: a discount for everybody
    assert B.euro_price(EURO % (3117, 5668, basket, "true", "false")) == (56.68, 31.17)               # Uriage Age Lift: only for members of the club
    assert B.euro_price(EURO % (5474, 7299, "Iepērkoties virs 29 EUR un ievadot kodu: BRINUMS", "false", "true")) == (72.99, None)   # only with a code
    assert B.euro_price(EURO % (500, 800, basket, "false", "false")) == (8.0, None)                   # alone it does not reach the 9 euros
    assert B.euro_price("<b>12,90</b>") is None


def test_internetaptieka_sale_price():
    d = [{"@type": "Product", "name": "Eucerin Hyaluron-Filler nakts krēms sejai, 50 ml", "gtin13": "4005800382802", "offers": {"price": 67.99, "priceCurrency": "EUR"}, "brand": {"name": "Eucerin"}},
         {"@type": "BreadcrumbList", "itemListElement": [{"name": "Kosmētika"}, {"name": "Sejas krēmi"}]}]
    page = '<meta property="product:price:amount" content="%s"><script type="application/ld+json">' + json.dumps(d) + "</script><p>%s</p>"
    read = lambda h: B.shop_page(h, "https://internetaptieka.lv/lv/eucerin", "internetaptieka")
    r = read(page % ("47.59", "<span>Cena ar atlaidi:</span> <b>47,59€</b> Iepriekšējā cena: 67,99€ (30% atlaide)"))
    assert r[0]["p"] == 47.59 and r[0]["pv"] == B.BSHOPS["internetaptieka"]["pv"]
    assert read(page % ("67.99", "67,99€"))[0]["p"] == 67.99                                          # no discount
    assert read(page % ("47.59", "Cena ar atlaidi: 50,00€")) == []                                    # tag and text disagree: not believed


def test_rows_read_the_old_way_are_not_read(tmp_path, monkeypatch):
    f = tmp_path / "x.jsonl"
    f.write_text('{"e":"1","p":67.99}\n{"e":"2","p":47.59,"pv":2}\n', encoding="utf-8")
    monkeypatch.setattr(B, "rows_path", lambda shop: str(f))
    assert [r["e"] for r in B.load_rows("internetaptieka")] == ["2"] and [r["e"] for r in B.load_rows("benu")] == ["1"]


def test_euroaptieka_writes_cents():
    d = [{"@type": "Product", "name": "EUCERIN roku krēms 5% UreaRepair, 75 ml", "gtin13": "4005800000003", "offers": {"price": 1290, "priceCurrency": "EUR"}, "brand": {"name": "EUCERIN"}},
         {"@type": "BreadcrumbList", "itemListElement": [{"name": "Ādas un matu kosmētika"}, {"name": "Ķermeņa kopšana"}, {"name": "Roku krēmi"}]}]
    h = '<b>12,90 €</b><script>push([0,{"type":"application/ld+json","children":%s}])</script>' % json.dumps(json.dumps(d)) + EURO % (1290, 1290, "", "false", "null")
    r = B.shop_page(h, "https://www.euroaptieka.lv/p/eucerin", "euroaptieka")
    assert r[0]["p"] == 12.9 and r[0]["k"] == "rokam"
    assert B.shop_page(h.replace("12,90", "129,00"), "https://www.euroaptieka.lv/p/eucerin", "euroaptieka") == []      # the page shows another price: not believed


def test_stockmann_shades_and_card_prices():
    sw = "".join(f'<span data-attr-value="{n}" class=" color-value swatch-item {c}" style="background-image: url(https://images.stockmann.com/products/x/550x734/{e}.jpg)"></span>' for n, e, c in
                 (("06 ROSE HAZE", "3614274254372", "selectable"), ("10 STARDUST LOVE", "3614274254389", "unselectable")))
    crumbs = ["Kosmētika", "Dekoratīvā kosmētika", "Sejai", "Vaigu sārtumi"]
    h = page("stockmann", "Make Me Blush Bold Blurring Blush vaigu sārtums", "Yves Saint Laurent", "56.00", crumbs, body='<div class="prices">Original Price 56,00 €</div>' + sw)
    r = B.shop_page(h, "https://www.stockmann.lv/lv-lv/ysl/1.html", "stockmann")
    assert [(x["e"], x["v"], x["s"]) for x in r] == [("3614274254372", "06 Rose Haze", 1), ("3614274254389", "10 Stardust Love", 0)] and r[0]["k"] == "vaigiem" and r[0]["t"] == "vaigu sārtums"
    assert B.shop_page(h.replace("Original Price", "sākot no Original Price"), "https://www.stockmann.lv/lv-lv/ysl/1.html", "stockmann") == []   # shades at different prices
    h = page("stockmann", "Happy Maska auduma maska", "KOCOSTAR", "2.30", ["Kosmētika", "Ādas kopšana", "Sejas kopšana", "Maskas"], "3337875863377", body='<div class="prices">Pastāvīgā Klienta cena 2,30 € Norm. 2,90 €</div>', priceSpecification={"price": "2.90"})
    r = B.shop_page(h, "https://www.stockmann.lv/lv-lv/koc/2.html", "stockmann")
    assert r[0]["p"] == 2.9 and r[0]["cp"] == 2.3 and r[0]["k"] == "sejas-maskas"       # everybody's price first, the card's beside it


def test_a_wrong_barcode_does_not_join():
    o = lambda shop, b, q, p: dict(shop=shop, b=b, q=q, p=p)
    assert len(B.agree([o("douglas", "Versace", "30 ml", 46), o("stockmann", "Versace", "30 ml", 44)])) == 2
    assert B.agree([o("douglas", "Versace", "30 ml", 46), o("stockmann", "Versace", "90 ml", 76)])[0]["shop"] == "douglas"
    assert {x["shop"] for x in B.agree([o("douglas", "Givenchy", "50 ml", 80), o("stockmann", "Versace", "50 ml", 44), o("benu", "VERSACE", "50 ml", 60)])} == {"stockmann", "benu"}
    assert len(B.agree([o("douglas", "Nivea", "", 2), o("benu", "NIVEA", "", 12)])) == 1


def test_build_keeps_shades_together(tmp_path, monkeypatch):
    monkeypatch.setattr(B, "BDATA", str(tmp_path / "data" / "skaistums"))
    r = lambda e, g, p, v="", s=1, b="MAYBELLINE NEW YORK": dict(e=e, b=b, n="Lifter Gel", t="lūpu spīdums", v=v, q="6,6 ml", k="lupu-spidumi", g=g, u="/" + g, p=p, i="", s=s, d=B.TODAY)
    B.save_rows("douglas", [r("3600531720995", "d1", 7.1, "003 Passion Juice"), r("3600531721022", "d1", 6.7, "006 Strawberry Shake", 0)])
    B.save_rows("stockmann", [r("3600531721022", "x", 5.9, b="Maybelline New York"), r("3600531720995", "y", 6.2, b="Maybelline New York")])   # one shade sold out at Douglas
    B.build()
    f = json.load(open(tmp_path / "data/skaistums/c/lupu-spidumi.json", encoding="utf-8"))
    assert len(f) == 1 and f[0]["b"] == "Maybelline New York" and f[0]["n"] == "Lifter Gel" and [len(x[5]) for x in f[0]["x"]] == [2, 1]
    ix = json.load(open(tmp_path / "data/skaistums/index.json", encoding="utf-8"))
    assert ix["compared"] == 1 and ix["items"] == 2
    page_ = open(tmp_path / "s" / "maybelline-new-york-lifter-gel.html", encoding="utf-8").read()
    assert "no 6,20 €" in page_ and "\u2014" not in page_


def test_names_split_where_the_latvian_description_starts():
    for name, want in {"Nuxuriance Ultra Barojošs dienas krēms sausai ādai": ("Nuxuriance Ultra", "barojošs dienas krēms sausai ādai"),
                       "SEBIACLEAR Serums taukainai, jutīgai ādai": ("SEBIACLEAR", "serums taukainai, jutīgai ādai"),
                       "Jūrmala SPF 50 UVA+UVB sauļošanās aizsargbalzams": ("Jūrmala SPF 50 UVA+UVB", "sauļošanās aizsargbalzams"),
                       "Micelārais ūdens Make-UP noņemšanai": ("Micelārais ūdens Make-UP noņemšanai", ""),
                       "nomierinoša pēdu maska 1 pāris": ("Nomierinoša pēdu maska", ""),
                       "EXPRESS BEAUTY Sejas maska ar pieniņu 2 x": ("EXPRESS BEAUTY", "sejas maska ar pieniņu"),
                       "Dercos pretblaugznu šampūns": ("Dercos", "pretblaugznu šampūns"),
                       "Studio Fix Concealer korektors": ("Studio Fix Concealer", "korektors")}.items():
        assert B.split_type(name) == want, name
    assert B.calm("BASE CASTOR OIL") == "Base Castor Oil" and B.calm("EAU THERMALE SPF50+") == "Eau Thermale SPF50+" and B.calm("Lash Clash") == "Lash Clash" and B.brand_show(["BEAUTY OF JOSEON"]) == "Beauty of Joseon"


def test_two_shades_on_one_barcode_do_not_join():
    assert not B.same_shade("Cardigan Chic", "Static Bling")
    for a, b in (("Icegleam", "ICE GLEAM"), ("Universal", "Universelle"), ("1 Rose", "1 Cotton Candy"), ("01", "Black"), ("Stolen Glance", "Stole"), ("", "Black"), ("05 Le Rouge", "5")):
        assert B.same_shade(a, b), (a, b)


def test_a_section_that_names_two_kinds_is_settled_by_the_description():
    assert B.kind(["Skaistums un ādas kopšana", "Sejas krēmi un serumi"], "nakts krēms") == "kremi" and B.kind(["Skaistums un ādas kopšana", "Sejas krēmi un serumi"], "koncentrāts") == "serumi"


def test_a_short_code_with_a_second_check_digit_is_the_short_code():
    assert B.ean("0000422469478") == "42246947" == B.ean("42246947") == B.ean("0000042246947")
