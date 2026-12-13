"""
Real price snapshot collected on 2026-12-13 from public Latvian shop pages.

how:
  live   - the shop page was read on the 'checked' date
  stored - a cached copy of the page from the 'checked' date was read
  search - the price was taken from a search-engine snippet (date unknown, may be older)
match:
  B - same manufacturer article number (code visible in the shop URL/page)
  N - same model name and same colour name (no article number available)

Run:  python engine/snapshot.py   -> writes data/products.json and seeds data/history.json
The daily GitHub Action (engine/pipeline.py) keeps these files up to date from affiliate feeds.
"""
import json
import os

TODAY = "2026-12-13"
Z, B = "zalando", "ballzy"
ZU = "https://www.zalando.lv/"
BU = "https://ballzy.eu/en/"


def z(title, price, ref, path, how="live", checked=TODAY, why="Model name and colour match"):
    return dict(shop=Z, title=title, price=price, ref=ref, refType="avg30" if ref else None,
                url=ZU + path, checked=checked, how=how, match="N", why=why)


def b(title, price, old, path, code, how="live"):
    return dict(shop=B, title=title, price=price, ref=old, refType="was" if old else None,
                url=BU + path, checked=TODAY if how == "live" else None, how=how, match="B",
                why=f"Article number {code} in the shop's product code")


S = "2026-10-15"  # stored-copy date reported for some Zalando pages
P = [
    # ------------------------------------------------------------------ sneakers
    ("af1w", "af1", "Nike", "Air Force 1 '07", "shoes", "white", ["#f7f6f2", "#ecebe6", "#d8d6cf"], "CW2288-111", [
        z("Nike Sportswear AIR FORCE 1 07 - Sporta apavi - white", 107.95, 119.95, "nike-sportswear-air-force-1-07-sporta-apavi-white-ni112n022-a11.html"),
        b("AIR FORCE 1 ´07 · White", 119.00, 134.00, "product/air-force-1-07-cw2288-111-8-5-cnf", "CW2288-111", how="search")]),
    ("af1b", "af1", "Nike", "Air Force 1 '07", "shoes", "black", ["#1f1f21", "#2b2b2e", "#111111"], "CW2288-001", [
        z("Nike Sportswear AIR FORCE 1 07 - Sporta apavi - black", 107.95, 119.95, "nike-sportswear-air-force-1-07-sporta-apavi-black-ni112n022-q11.html")]),
    ("af1wb", "af1", "Nike", "Air Force 1 '07", "shoes", "white/black", ["#f7f6f2", "#1c1c1e", "#1c1c1e"], "", [
        z("Nike Sportswear AIR FORCE 1 07 - Sporta apavi - white/black", 89.95, 119.95, "nike-sportswear-air-force-1-sporta-apavi-whiteblack-ni111a0xd-a15.html")]),
    ("dunk", "dunk", "Nike", "Dunk Low Retro", "shoes", "white/black", ["#f5f4f0", "#1d1d1f", "#1d1d1f"], "DD1391-100", [
        b("NIKE DUNK LOW RETRO", 129.00, None, "nike-dunk-low-retro-dd1391-100-9-cnf", "DD1391-100", how="search")]),
    ("am90b", "am90", "Nike", "Air Max 90", "shoes", "black", ["#202022", "#3a3a3e", "#e8e6e0"], "", [
        z("Nike Sportswear AIR MAX 90 - Sporta apavi - black", 119.95, 149.95, "nike-sportswear-air-max-90-sporta-apavi-black-ni111a12e-a11.html")]),
    ("sambaw", "samba", "adidas", "Samba OG", "shoes", "white", ["#f6f4ee", "#1a1a1a", "#b78a56"], "B75806", [
        z("adidas Originals SAMBA OG UNISEX - Treniņu apavi - footwear white/core black/clear granit", 89.95, 119.95, "adidas-originals-samba-sporta-apavi-footwear-whitecore-blackgranit-ad115o03m-a11.html",
          why="Model name and colourway (white/core black/clear granite = B75806) match"),
        b("SAMBA OG · White", 88.00, 129.00, "product/samba-og-b75806-8-cnf", "B75806", how="search")]),
    ("sambab", "samba", "adidas", "Samba OG", "shoes", "black", ["#1d1d1f", "#f2f0ea", "#b78a56"], "B75807", [
        z("adidas Originals SAMBA OG UNISEX - Sporta apavi - core black/footwear white/gum", 101.95, 119.95, "adidas-originals-samba-sporta-apavi-cblackftwwhtgum5-ad115o03m-q11.html")]),
    ("sambacr", "samba", "adidas", "Samba OG W", "shoes", "cream", ["#efe7d6", "#1a1a1a", "#c9a46b"], "", [
        z("adidas Originals SAMBA OG W - Sporta apavi - cream white/core black/sand strata", 83.95, 119.95, "adidas-originals-samba-sporta-apavi-cream-whitecore-black-sand-strata-ad111a2ib-a11.html")]),
    ("gazb", "gaz", "adidas", "Gazelle", "shoes", "black", ["#1d1d1f", "#f2efe6", "#c9a24a"], "", [
        z("adidas Originals GAZELLE UNISEX - Sporta apavi - black", 87.95, 109.95, "adidas-originals-gazelle-sporta-apavi-black-ad112b0h9-q11.html", how="stored", checked=S)]),
    ("gazn", "gaz", "adidas", "Gazelle", "shoes", "navy", ["#22305a", "#f2efe6", "#c9a24a"], "", [
        z("adidas Originals GAZELLE UNISEX - Sporta apavi - collegiate navy/white/gold metallic", 87.95, 109.95, "adidas-originals-gazelle-sporta-apavi-conavywhitegoldmt-ad112b0h9-k11.html", how="stored", checked=S)]),
    ("gazcq", "gazcq", "adidas", "Gazelle CQ2809", "shoes", "black", ["#1f1f21", "#f2efe6", "#e9e6df"], "CQ2809", [
        b("GAZELLE · Black", 74.00, 109.00, "product/gazelle-cq2809-9-cnf", "CQ2809")]),
    ("campb", "campus", "adidas", "Campus 00s", "shoes", "black", ["#1f1f21", "#f2f0ea", "#efe9dc"], "", [
        z("adidas Originals CAMPUS 00S UNISEX - Sporta apavi - core black/footwear white/off white", 89.95, 119.95, "adidas-originals-campus-00s-unisex-sporta-apavi-core-blackfootwear-whiteoff-white-ad115o1j7-q11.html")]),
    ("campg", "campus", "adidas", "Campus 00s", "shoes", "grey", ["#8f9092", "#f2f0ea", "#efe9dc"], "", [
        z("adidas Originals CAMPUS 00S UNISEX - Sporta apavi - grey three/footwear white/off white", 89.95, 119.95, "adidas-originals-campus-unisex-sporta-apavi-grey-threefootwear-whiteoff-white-ad115o1j7-c11.html")]),
    ("nb530", "nb530", "New Balance", "530", "shoes", "white", ["#f3f2ee", "#b9bdc4", "#1f3a6b"], "MR530SG", [
        z("New Balance MR530 - Sporta apavi - white silver", 119.95, None, "new-balance-530-sporta-apavi-whitesilver-118-ne211a0d8-a11.html", how="stored", checked=S,
          why="Model MR530 and colour white/silver (= MR530SG) match"),
        b("NEW BALANCE 530 · White", 99.00, 124.00, "product/new-balance-530-mr530sg-8-cnf", "MR530SG")]),
    ("nb550", "nb550", "New Balance", "550", "shoes", "white/black", ["#f4f3ef", "#1d1d1f", "#efe9dc"], "", [
        z("New Balance 550 UNISEX - Sporta apavi - white/black/off white", 97.95, 139.95, "new-balance-550-unisex-sporta-apavi-weissschwarzoff-white-ne215o05h-a37.html")]),
    ("nb550w", "nb550", "New Balance", "550", "shoes", "white", ["#f4f3ef", "#e8e6e0", "#d6d3cc"], "", [
        z("New Balance 550 UNISEX - Sporta apavi - white", 139.95, None, "new-balance-550-unisex-sporta-apavi-white-ne215o05h-a11.html")]),
    ("nb9060b", "nb9060", "New Balance", "9060", "shoes", "black", ["#202022", "#3b3b3f", "#77777b"], "", [
        z("New Balance U9060 UNISEX - Sporta apavi - black", 151.95, 189.95, "new-balance-9060-unisex-sporta-apavi-black-ne215o0bb-q11.html")]),
    ("nb9060g", "nb9060", "New Balance", "9060", "shoes", "grey", ["#a9a8a3", "#d9d7d1", "#6d6c69"], "", [
        z("New Balance U9060 UNISEX - Sporta apavi - grey", 142.95, 189.95, "new-balance-9060-unisex-sporta-apavi-grey-ne215o0bb-c11.html")]),
    ("chuck70h", "chuck70h", "Converse", "Chuck 70 Hi", "shoes", "black", ["#1f1f21", "#f2eee3", "#1f1f21"], "", [
        z("Converse CHUCK 70 UNISEX - Augstie sporta apavi - black", 75.95, 94.95, "converse-chuck-taylor-all-star-70-hi-augsti-sporta-apavi-black-co415n01g-q11.html")]),
    ("chuck70l", "chuck70l", "Converse", "Chuck 70 Low", "shoes", "black", ["#1f1f21", "#f2eee3", "#1f1f21"], "", [
        z("Converse CHUCK 70 UNISEX - Sporta apavi - black", 71.95, 89.95, "converse-chuck-taylor-all-star-70-sporta-apavi-black-co415o02w-q11.html")]),
    ("oldskool", "oldskool", "Vans", "Old Skool", "shoes", "black", ["#1d1d1f", "#f4f3ef", "#f4f3ef"], "", [
        z("Vans OLD SKOOL UNISEX - Sporta apavi - black", 63.95, 84.95, "vans-old-skool-sporta-apavi-black-va215b000-q11.html")]),
    ("oldskooln", "oldskool", "Vans", "Old Skool", "shoes", "navy", ["#22305a", "#f4f3ef", "#f4f3ef"], "", [
        z("Vans OLD SKOOL UNISEX - Sporta apavi - navy", 63.95, 84.95, "vans-old-skool-sporta-apavi-navy-va215b000-k11.html")]),
    ("gel1130w", "gel1130", "ASICS", "GEL-1130", "shoes", "white", ["#f4f3ef", "#c6c8cc", "#9aa0a8"], "", [
        z("ASICS SportStyle GEL-1130 UNISEX - Sporta apavi - white/pure silver", 99.95, None, "asics-sportstyle-gel-1130-unisex-sporta-apavi-whitepure-silver-a0h15o098-a11.html", how="stored", checked=S)]),
    ("gel1130b", "gel1130", "ASICS", "GEL-1130", "shoes", "black", ["#1f1f21", "#c6c8cc", "#9aa0a8"], "", [
        z("ASICS SportStyle GEL-1130 UNISEX - Sporta apavi - black/pure silver", 74.95, 99.95, "asics-sportstyle-gel-1130-unisex-sporta-apavi-blackpure-silver-a0h15o07o-q11.html", how="stored", checked=S)]),
    # ------------------------------------------------------------------ jeans
    ("l501cym", "l501", "Levi's", "501 Original", "jeans", "dark blue", ["#26355a", "#1f2b4a", "#c99a3c"], "", [
        z("Levi's® 501® ORIGINAL - Džinsi ar taisnām starām - change your mind", 95.95, 119.95, "levis-501-levisoriginal-dzinsi-ar-taisnam-staram-change-your-mind-le221000v-k42.html")]),
    ("l501bs", "l501", "Levi's", "501 Original", "jeans", "light blue", ["#8eaacf", "#7b97bc", "#c99a3c"], "", [
        z("Levi's® 501® ORIGINAL JEANS - Džinsi ar taisnām starām - brightside", 89.95, 119.95, "levis-501-levisoriginal-dzinsi-ar-taisnam-staram-brightside-le221000v-k45.html")]),
    ("l501fw", "l501", "Levi's", "501 Original", "jeans", "blue", ["#5e7fae", "#4f6f9c", "#c99a3c"], "", [
        z("Levi's® 501® ORIGINAL - Džinsi ar taisnām starām - the fairway", 76.95, 109.95, "levis-501-levisoriginal-dzinsi-ar-taisnam-staram-the-fairway-le221000v-k39.html")]),
    ("l501rs", "l501", "Levi's", "501 Original", "jeans", "black", ["#2a2b2f", "#222326", "#9a9a9a"], "", [
        z("Levi's® 501® ORIGINAL - Džinsi ar taisnām starām - rockford steel", 109.95, None, "levis-501-original-dzinsi-ar-taisnam-staram-rockford-steel-le221000v-q13.html")]),
    ("l511wv", "l511", "Levi's", "511 Slim", "jeans", "dark blue", ["#2f3f64", "#263352", "#c99a3c"], "", [
        z("Levi's® 511 SLIM - Pieguloša piegriezuma džinsi - world view", 76.95, 109.95, "levis-511-slim-piegulosa-piegriezuma-dzinsi-dark-blue-denim-le222g096-k15.html")]),
    ("l511sa", "l511", "Levi's", "511 Slim", "jeans", "blue", ["#4f6f9c", "#435f88", "#c99a3c"], "", [
        z("Levi's® 511 SLIM - Pieguloša piegriezuma džinsi - a step ahead", 95.95, 119.95, "levis-511-slim-piegulosa-piegriezuma-dzinsi-a-step-ahead-le222g086-k37.html")]),
    ("ck90ij", "ck90", "Calvin Klein", "90s Straight", "jeans", "indigo", ["#2c3a63", "#243155", "#9a9a9a"], "", [
        z("Calvin Klein Jeans 90S STRAIGHT - Džinsi ar taisnām starām - indigo julius", 79.95, 99.95, "calvin-klein-jeans-90s-straight-dzinsi-ar-taisnam-staram-indigo-julius-c1821n0zs-k11.html")]),
    ("ck90so", "ck90", "Calvin Klein", "90s Straight", "jeans", "stone blue", ["#7a95bb", "#6a84a8", "#9a9a9a"], "", [
        z("Calvin Klein Jeans 90S STRAIGHT - Džinsi ar taisnām starām - stone ocean", 89.95, 119.95, "calvin-klein-jeans-90s-straight-stone-ocean-dzinsi-ar-taisnam-staram-stone-ocean-c1822g17h-k11.html")]),
    # ------------------------------------------------------------------ jackets
    ("nupn", "nup", "The North Face", "1996 Retro Nuptse", "jacket", "navy", ["#232f4d", "#1b2540", "#e9e6df"], "", [
        z("The North Face 1996 RETRO NUPTSE JACKET - Dūnu jaka - summit navy/black", 244.95, 349.95, "the-north-face-1996-retro-nuptse-jacket-dunu-jaka-summit-navyblack-th321u01e-e11.html")]),
    ("nupb", "nup", "The North Face", "1996 Retro Nuptse", "jacket", "black", ["#1b1b1d", "#2a2a2d", "#e9e6df"], "NF0A3C8D", [
        b("M 1996 RETRO NUPTSE JACKET · Black", 279.00, 349.00, "product/m-1996-retro-nuptse-jacket-nf0a3c8d-goe-s-cnf", "NF0A3C8D")]),
    ("saik", "saik", "The North Face", "Saikuru (women)", "jacket", "black", ["#1d1d1f", "#4a4b4f", "#e9e6df"], "", [
        z("The North Face W SAIKURU - Ziemas jaka - TNF black/asphalt grey", 183.95, 244.95, "the-north-face-w-saikuru-ziemas-jaka-tnf-black-asphalt-grey-th321u06t-q11.html")]),
    ("colpb", "colp", "Columbia", "Puffect Hooded", "jacket", "black", ["#1d1d1f", "#2b2b2e", "#9a9a9a"], "", [
        z("Columbia PUFFECT HOODED JACKET UNISEX - Ziemas jaka - black", 71.95, 89.95, "columbia-puffect-hooded-unisex-ziemas-jaka-black-c2343f02x-q12.html")]),
    ("colpi", "colp", "Columbia", "Puffect Hooded", "jacket", "grey", ["#55575c", "#1d1d1f", "#9a9a9a"], "", [
        z("Columbia PUFFECT HOODED JACKET UNISEX - Ziemas jaka - iron/black", 62.95, 89.95, "columbia-puffect-hooded-jacket-ziemas-jaka-ironblack-c2343f02x-c12.html")]),
    ("colp4", "colp4", "Columbia", "Puffect IV Hooded", "jacket", "black", ["#1d1d1f", "#2b2b2e", "#9a9a9a"], "", [
        z("Columbia PUFFECT™ IV HOODED JACKET - Ziemas jaka - black", 118.95, 169.95, "columbia-puffect-iv-hooded-jacket-ziemas-jaka-black-c2322t057-q11.html")]),
    # ------------------------------------------------------------------ hoodies
    ("clubwb", "club", "Nike", "Club Hoodie", "hoodie", "white", ["#f2f1ed", "#e4e2dc", "#1d1d1f"], "", [
        z("Nike Sportswear CLUB HOODIE UNISEX - Džemperis ar kapuci - white/black", 47.95, 64.95, "nike-sportswear-club-hoodie-dzemperis-ar-kapuci-whiteblack-ni122s0sl-a11.html")]),
    ("clubob", "club", "Nike", "Club Hoodie", "hoodie", "navy", ["#1f2740", "#18203a", "#f2f1ed"], "", [
        z("Nike Sportswear CLUB HOODIE UNISEX - Džemperis ar kapuci - obsidian/white", 53.95, 59.95, "nike-sportswear-club-hoodie-dzemperis-ar-kapuci-obsidianwhite-ni122s0sl-q12.html")]),
    ("chaseb", "chase", "Carhartt WIP", "Chase Hoodie", "hoodie", "black", ["#202022", "#18181a", "#c9a64a"], "", [
        z("Carhartt WIP HOODED CHASE - Džemperis ar kapuci - black/gold", 89.95, None, "carhartt-wip-hooded-chase-dzemperis-ar-kapuci-schwarzgold-c1422s0ez-q11.html")]),
    ("chaseg", "chase", "Carhartt WIP", "Chase Hoodie", "hoodie", "grey", ["#8d8d92", "#7d7d82", "#c9a64a"], "", [
        z("Carhartt WIP HOODED CHASE - Džemperis ar kapuci - grey heather/gold", 89.95, None, "carhartt-wip-hooded-chase-dzemperis-ar-kapuci-grey-heather-gold-c1422s0ez-c11.html")]),
    ("chasel", "chase", "Carhartt WIP", "Chase Hoodie", "hoodie", "green", ["#5f6b45", "#525d3b", "#c9a64a"], "", [
        z("Carhartt WIP HOODED CHASE - Džemperis ar kapuci - leaf/gold", 62.95, 89.95, "carhartt-wip-hooded-chase-dzemperis-ar-kapuci-leafgold-coloured-c1422s0ez-m14.html")]),
    ("caras", "caras", "Carhartt WIP", "Hooded American Script", "hoodie", "black", ["#202022", "#18181a", "#e9e6df"], "", [
        z("Carhartt WIP HOODED AMERICAN SCRIPT - Ikdienas džemperis - black", 99.95, None, "carhartt-wip-hooded-american-script-ikdienas-dzemperis-black-c1422s04m-q12.html")]),
    ("trefb", "tref", "adidas", "Trefoil Essentials Hoodie", "hoodie", "black", ["#1f1f21", "#18181a", "#f2f1ed"], "", [
        z("adidas Originals TREFOIL ESSENTIALS HOODIE - Džemperis ar kapuci - black", 54.95, None, "adidas-originals-dzemperis-ar-kapuci-black-ad122s0y5-q11.html")]),
    ("treflb", "trefl", "adidas", "Trefoil Essentials Loose Hoodie", "hoodie", "black", ["#1f1f21", "#18181a", "#f2f1ed"], "", [
        z("adidas Originals TREFOIL ESSENTIALS LOOSE HOODIE UNISEX - black", 46.95, 54.95, "adidas-originals-loose-dzemperis-ar-kapuci-black-ad122s0y9-q11.html")]),
]


def build():
    products = []
    for pid, fam, brand, name, cat, color, hexes, code, offers in P:
        products.append(dict(id=pid, fam=fam, brand=brand, name=name, cat=cat, color=color, hex=hexes,
                             code=code, offers=offers))
    root = os.path.join(os.path.dirname(__file__), "..", "data")
    os.makedirs(root, exist_ok=True)
    with open(os.path.join(root, "products.json"), "w", encoding="utf-8") as f:
        json.dump(dict(updated=TODAY, source="snapshot", products=products), f, ensure_ascii=False, indent=1)
    hist_path = os.path.join(root, "history.json")
    hist = {}
    if os.path.exists(hist_path):
        hist = json.load(open(hist_path, encoding="utf-8"))
    for p in products:
        lo = min(o["price"] for o in p["offers"])
        series = hist.setdefault(p["id"], [])
        if not series or series[-1][0] != TODAY:
            series.append([TODAY, lo])
    with open(hist_path, "w", encoding="utf-8") as f:
        json.dump(hist, f, ensure_ascii=False, separators=(",", ":"))
    n = sum(len(p["offers"]) for p in products)
    print(f"{len(products)} products, {n} offers")


if __name__ == "__main__":
    build()
