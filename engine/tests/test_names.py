"""Names as people read them (engine/names.py): one line per way a shop writes its titles."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import names

CASES = [
    # shop, brand, title, kind of thing in the catalogue, what we show
    ("only", "ONLY", "Rain Vidukļa vidusdaļa Uzliesmojis fit Džinsi", "apparel", "Džinsi Rain, paplatinātas staras"),
    ("only", "ONLY", "Linda Mucai piemērots Bikses", "apparel", "Bikses Linda, barrel piegriezums"),
    ("veromoda", "VERO MODA", "Marjorie Garā kleita", "apparel", "Gara kleita Marjorie"),
    ("veromoda", "VERO MODA", "Elina Augša", "apparel", "Tops Elina"),
    ("veromoda", "VERO MODA", "CTESSA Augstceltne Bikses", "apparel", "Bikses Tessa, augsts viduklis"),
    ("jackjones", "Jack & Jones", "7-pakojumu Stumbriem Boys", "apparel", "Bokseršorti"),
    ("jackjones", "JJXX", "Freya t-krakls ar garom pīdurknem", "apparel", "T-krekls ar garām piedurknēm Freya"),
    ("jackjones", "Jack & Jones", "Plus Size Drukāšana aizmugurē Kapuce", "apparel", "Džemperis ar kapuci ar apdruku mugurpusē"),
    ("aboutyou", "ONLY", "ONLY Šaurs Džinsi 'ONLPower'", "apparel", "Džinsi Power, šauri"),
    ("aboutyou", "AllSaints", "AllSaints Adīta jaka 'SOLMAR'", "apparel", "Adīta jaka Solmar"),
    ("aboutyou", "On", "On Zemie brīvā laika apavi 'Cloudnova Form 2'", "shoes", "Cloudnova Form 2"),
    ("modivo", "VERO MODA", "Vero Moda Auduma bikses Bree 10304898 Zils Loose Fit", "apparel", "Auduma bikses Bree, vaļīgas"),
    ("modivo", "Tommy Hilfiger", "Tommy Hilfiger Dūnu jaka WW0WW46788 Bēšs Regular Fit", "apparel", "Dūnu jaka WW0WW46788"),
    ("eapavi", "Clarks", "Snīkeri Clarks Meare Eve 26328099 Melns", "shoes", "Meare Eve"),
    ("eapavi", "Rieker", "Puszābaki Rieker 05342-22 Brūns", "shoes", "Puszābaki 05342-22"),
    ("eapavi", "ASICS", "Skriešanas apavi Asics GEL-KAYANO 33 1011C167 Balts", "shoes", "Skriešanas apavi Gel-Kayano 33"),
    ("weekend", "VILA", "Vila adījums Ambelle", "apparel", "Adīts džemperis Ambelle"),
    ("weekend", "Icepeak", "Icepeak bikses pārgājieniem Beaufort", "apparel", "Bikses pārgājieniem Beaufort"),
    ("stockmann", "ONLY", "KogLimone Life T-krekls", "apparel", "Limone Life T-krekls"),
    ("soliver", "s.Oliver", "Slim-fit ribbed shirt with a turtleneck", "apparel", "Rievots krekls ar augstu apkakli"),
    ("soliver", "s.Oliver", "Wool blend coat with belt", "apparel", "Vilnas maisījuma mētelis ar jostu"),
    ("pinko", "Pinko", "Medium shoulder bag Love Bag One Chevron", "apparel", "Pleca soma Love Bag One Chevron"),
    ("tamaris", "Tamaris", "Tamaris Leather Heeled sandal Ambada", "shoes", "Ādas sandales Ambada"),
]


def prod(shop, brand, title, cat, name="X", sub=None): return dict(brand=brand, name=name, cat=cat, sub=sub, auto=True, offers=[dict(shop=shop, title=title)])


def test_names():
    bad = [(t, names.show(prod(s, b, t, c)), want) for s, b, t, c, want in CASES if names.show(prod(s, b, t, c)) != want]
    assert not bad, bad


def test_hand_written_names_stay():
    p = prod("aboutyou", "adidas", "ADIDAS ORIGINALS Zemie brīvā laika apavi 'Samba OG'", "shoes", "Samba OG"); p.pop("auto")
    assert names.show(p) == "Samba OG"


def test_never_stops_the_run():
    assert names.named(dict(brand="X", name="Y", auto=True, offers=[dict(shop="only", title=None)]))["name"]
    assert names.named(dict(brand=None, name="Y", auto=True, offers=None))["name"] == "Y"


def test_shelf():
    for shop, title, sub, want in (("aboutyou", "QS Džemperis", "jakas", "dzemperi"), ("aboutyou", "HUGO Blūze 'Evergreen'", "kedas", "krekli"), ("aboutyou", "adidas Šaurs Sporta bikses 'Adi365'", "sorti", None),
                                   ("only", "Laura Tranšejas mētelis", "rotaslietas", "jakas"), ("eapavi", "Sandales Keen Seacamp II Cnx 1014470 Sarkans", "zabaki", "sandales"), ("eapavi", "Snīkeri Clarks Meare 263 Melns", "skriesana", None),
                                   ("weekend", "Calvin Klein sporta krūšturis", "tkrekli", None), ("weekend", "Jack Wolfskin bikses pārgājieniem Mahani Shorts", "sorti", None)):
        assert names.shelf_of(prod(shop, "", title, "apparel", sub=sub)) == want, title


def test_full():
    assert names.full("VERO MODA", "Gara kleita Marjorie") == "VERO MODA gara kleita Marjorie"
    assert names.full("Nike", "Air Max 95") == "Nike Air Max 95"
    assert names.full("Lasocki", "Lasocki Kids") == "Lasocki Kids"


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); print("ok", k)
