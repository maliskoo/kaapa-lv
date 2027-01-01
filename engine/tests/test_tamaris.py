"""Tamaris codes as Eapavi ("1-25411-47" in the name) and Weekend ("12510741-001") write them: style + season."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from matcher import normalize as N
from catalog import article_code


def test_tamaris_forms():
    assert article_code("tamaris", "Jātnieku Stila Puszābaki 1-25427-41 Melns") == "2542741"
    assert N.parse_style_code("tamaris", "12542741-028") == ("2542741", "028")
    assert N.parse_style_code("tamaris", "112691127-546") == ("2691127", "546")
    assert article_code("tamaris", "tamaris-1-1-25411-41-001") == "2541141"
    assert "tamaris" in N.STYLE_ONLY  # colours must agree: the code names the model, not the colour


def test_guess_model_fabric():
    assert N.parse_style_code("guess", "Guess Laiviņas FLFBAR LEP08 Bēšs")[0] == "FLFBARLEP08"
    assert N.parse_style_code("guess", "FL8DRAFAL10-BLACK")[0] == "FL8DRAFAL10"
    assert N.parse_style_code("guess", "Guess Soma HWJT93 44140 Melns")[0] == "HWJT9344140"
    assert N.parse_style_code("guess", "Guess Soma Melinda Mini Bēšs")[0] is None
    assert N.parse_style_code("guess", "W4RI23D4Q00")[0] == "W4RI23D4Q00"


def test_comfort_line_width_8():
    assert N.parse_style_code("tamaris", "8-84710-48-425") == ("8471048", "425")   # Tamaris' own shop
    assert N.parse_style_code("tamaris", "88520045-001") == ("8520045", "001")     # Weekend


def test_own_shop_page():
    """tamaris.com/en-LV (read 1 Jan 2027): the page's own item is the hidden product-information block; the recommended
    items below carry other prices and must not be taken."""
    import reader
    url = "https://tamaris.com/en-LV/leather-bootie---beige/1-25356-47-341.html"
    blob = ('{"productEAN":"1-25356-47-341","styleName":"Eclair","gender":"Women","priceGross":79.95,"listPrice":99.95,'
            '"stock":9,"id":"1-25356-47-341","productName":"Leather Bootie - beige","productImageUrl":"https://tamaris.com/dw/image/a.jpg?sw=504",'
            '"currency":"EUR","masterID":"1-25356-47","masterIDColor":"1-25356-47-341","color":"341","colorName":"TAUPE","availableSizes":6,'
            '"primaryCategory":"Booties","parentCategory":"Shoes"}').replace('"', "&quot;")
    page = (f'<div class="product-information visually-hidden" data-product="{blob}" data-sku-id="1-25356-47-341-37" '
            'data-eans="[&quot;4064202891633&quot;,&quot;4064202891572&quot;]" data-vgid="1-25356-47-341"> </div>'
            '<meta itemprop="price" content="99.95" />'
            '<div class="product-tile" data-ean="4067777384180"><meta itemprop="price" content="39.95" /></div>')
    r = reader.parse_page(page, url, "shoes")
    assert r["brand"] == "Tamaris" and r["name"] == "Tamaris Leather Bootie Eclair"
    assert r["price"] == 79.95 and r["in_stock"] is True and r["color"] == "beige" and r["shade"] == "Taupe"
    assert r["gtins"] == ["4064202891572", "4064202891633"] and r["crumbs"] == "Women > Shoes > Booties"
    assert article_code("tamaris", r["mpn"]) == "2535647"
    assert reader.parse_page(page, url.replace("341.html", "300.html"), "shoes") is None   # not the address' own item
