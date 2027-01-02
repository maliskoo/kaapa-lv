"""kaapa elektronika: computer components and accessories, compared by the maker's part number.

A separate catalogue from clothing (data/elektronika/), so nothing in the fashion matching touches it and the
clothing page stays as fast as it is. The same polite reader is used (robots.txt, 2 s between pages, a shop that
answers 403/429 twice is left alone for the day).

Identity: an item is (brand, maker's part number), e.g. Samsung MZ-V9P2T0BW. A shop's offer joins an item only by
the same part number or the same barcode (EAN), never by name, so every comparison is the exact same part.

  python engine/electronics.py --read --out reads/electronics.ejson     one reading job (all electronics shops, side by side)
  python engine/electronics.py --apply reads                            the merge job: apply results, write the list
  python engine/electronics.py --build                                  rewrite data/elektronika/list.json only
"""
import argparse
import glob
import html
import json
import os
import re
import statistics
import urllib.parse
import sys
import threading
import time
from datetime import date, datetime, timedelta, timezone
from html import unescape

sys.path.insert(0, os.path.dirname(__file__))
import reader as R  # noqa: E402
import store  # noqa: E402
import quality as Q
import frame as FR  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EDATA = os.path.join(ROOT, "data", "elektronika")
TODAY = date.today().isoformat()
STALE_DAYS = 14
NO_RESET = {"euronics": "2026-12-22"}  # forget "no price" marks made before Euronics pages could be read
DISCOVERY_SHARE = 0.35  # at most this part of a run on a cached shop sitemap
REFRESH_SHARE = 0.4

# What the section covers. Order matters: the first match wins ("SSD dzesētājs" is a cooler, not an SSD).
SUBS = [
    # Whole devices first: a laptop's name lists its SSD and RAM, a phone's its storage. Device types are only given
    # when the name has no accessory words (a "case for iPhone 16" or a "laptop bag" is not a phone or a laptop).
    ("klepjdatori", "Klēpjdatori", r"kl[eē]pjdator|portat[iī]v(ais|ie) dator|\blaptop|\bnotebook\b|macbook|chromebook|thinkpad|vivobook|zenbook|ideapad|\bomen \d|\brog (strix|zephyrus|flow)\b.*\d{2}[\"'”]"),
    ("datori", "Stacionārie datori", r"stacion[aā]r(ais|ie) dator|galda dator|desktop (pc|computer)|\bmini ?pc\b|datorkomplekt|\bimac\b|mac mini|all[- ]in[- ]one (pc|dators)"),
    ("telefoni", "Viedtālruņi", r"viedt[aā]lru|smartphone|mobil(ais|ie) telefon|\biphone \d|galaxy [sazm]\d|\bpixel \d|redmi note|xiaomi \d{2}|poco [fxm]\d"),
    ("plansetes", "Planšetdatori", r"plan[sš]et|\btablet\b|\bipad\b|galaxy tab"),
    ("skalruni", "Skaļruņi", r"ska[lļ]ru[nņ]|\bspeaker\b|soundbar|ska[nņ]as josla"),
    ("televizori", "Televizori", r"televizor|smart tv|\b(oled|qled|mini ?led|led) tv\b|\b\d{2}[\"”] .*\btv\b|\btv \d{2}[\"”]"),
    ("konsoles", "Spēļu konsoles", r"sp[eē][lļ]u konsol|playstation 5|\bps5\b(?! (kontrol|controller|pult))|xbox series|nintendo switch(?! (kontrol|controller|pro controller))|steam deck"),
    ("viedpulksteni", "Viedpulksteņi", r"viedpulkste|smart ?watch|apple watch|galaxy watch|fitnesa aproc|fitness tracker|\bgarmin (forerunner|fenix|venu|vivoactive)"),
    ("tikls", "Rūteri un tīkls", r"r[uū]ter|\brouter\b|mesh wi-?fi|wi-?fi (sist[eē]ma|system)|access point|piek[lļ]uves punkt|t[iī]kla komutator|network switch|\b\d+-port.*switch"),
    ("printeri", "Printeri", r"printer|daudzfunkcij|multifunction|\bmfp\b|l[aā]zerprinter"),
    ("dzesetaji", "Dzesētāji", r"dzes[eē]t|cooler|heatsink(?! ssd)|aio |liquid|ventilator|\bfan\b|termopast|thermal paste"),
    ("ssd", "SSD diski", r"\bssd\b|nvme|m\.2 .*tb|cietvielu"),
    ("hdd", "Cietie diski (HDD)", r"\bhdd\b|cietais disks|hard dis[ck]|3\.5\" .*tb"),
    ("ram", "Operatīvā atmiņa", r"\bddr[345]\b|operat[iī]v[aā] atmi|\bram\b|dimm|so-dimm|sodimm"),
    ("gpu", "Videokartes", r"videokart|graphics card|\bgeforce\b|\brtx ?\d{4}|\bgtx ?\d{3,4}|\bradeon\b|\brx ?\d{4}\b|\barc a\d{3}"),
    ("cpu", "Procesori", r"procesor|\bcpu\b|ryzen [3579]|core i[3579]|core ultra|\bxeon\b|threadripper"),
    ("matesplates", "Mātesplates", r"m[aā]tesplat|motherboard|mainboard|\b[abxz]\d{3}[em]?\b.*(atx|itx)"),
    ("barosana", "Barošanas bloki", r"baro[sš]anas bloks|power supply|\bpsu\b|\b\d{3,4} ?w\b.*(80 ?plus|gold|bronze|platinum|modular)"),
    ("korpusi", "Datoru korpusi", r"korpus|computer case|\bpc case\b|tower case|midi tower|mid tower"),
    ("monitori", "Monitori", r"monitor|displejs"),
    ("peles", "Peles", r"\bpele\b|\bpeles\b|\bmouse\b|gaming mouse"),
    ("tastaturas", "Tastatūras", r"tastat[uū]r|klaviat[uū]r|keyboard"),
    ("austinas", "Austiņas", r"austi[nņ]|headset|headphone|earbuds|earphone"),
    ("ladetaji", "Lādētāji", r"l[aā]d[eē]t[aā]j|charger|adapteris .*w\b|gan .*w\b"),
    ("kabeli", "Kabeļi", r"kabel|cable|vads"),
    ("akumulatori", "Ārējie akumulatori", r"power ?bank|[aā]r[eē]jais akumulator|portable battery"),
    ("atminas", "Atmiņas kartes un USB", r"atmi[nņ]as karte|micro ?sd|\bsdxc\b|\bsdhc\b|usb (zibatmi|flash)|zibatmi|flash drive|pendrive"),
    ("kameras", "Web kameras", r"web ?kamer|webcam"),
    ("piederumi", "Vāciņi, stikli un somas", r"(?!)"),        # filled by settle(), never by a shop's category
    ("dalas", "Rezerves daļas un garantijas", r"(?!)"),
]
SUB_RX = [(k, n, re.compile(rx, re.I)) for k, n, rx in SUBS]
SUB_NAMES = {k: n for k, n, _ in SUBS}

BRANDS = {b.lower(): b for b in (
    "AMD", "Intel", "NVIDIA", "ASUS", "MSI", "Gigabyte", "ASRock", "Biostar", "EVGA", "Zotac", "Palit", "Gainward", "PNY",
    "Sapphire", "PowerColor", "XFX", "INNO3D", "Corsair", "Kingston", "Crucial", "G.Skill", "TeamGroup", "Patriot", "ADATA",
    "Lexar", "Samsung", "WD", "Western Digital", "Seagate", "Toshiba", "SanDisk", "Transcend", "Verbatim", "Silicon Power",
    "Noctua", "be quiet!", "Arctic", "Cooler Master", "DeepCool", "Thermalright", "NZXT", "Lian Li", "Fractal Design", "Phanteks",
    "Seasonic", "Chieftec", "Zalman", "SilverStone", "Thermaltake", "Endorfy", "Logitech", "Razer", "SteelSeries", "HyperX",
    "Glorious", "Trust", "Genius", "A4Tech", "Microsoft", "Apple", "Anker", "Baseus", "Belkin", "UGREEN", "Xiaomi", "Huawei",
    "Sony", "JBL", "Sennheiser", "Jabra", "Bose", "Audio-Technica", "Dell", "LG", "AOC", "BenQ", "Philips", "iiyama", "ViewSonic",
    "HP", "Lenovo", "Acer", "Gembird", "Goobay", "Hama", "Sandberg", "TP-Link", "Elgato", "Creative", "Turtle Beach", "Redragon",
    "Keychron", "Ducky", "Cherry", "Rapoo", "Marvo", "Defender", "Canyon", "Natec", "Genesis", "Kensington", "Targus",
    "Google", "OnePlus", "Motorola", "Nokia", "Honor", "Realme", "OPPO", "vivo", "Nothing", "POCO", "Redmi", "TCL", "Hisense",
    "Panasonic", "Sharp", "Nintendo", "Garmin", "Amazfit", "Fitbit", "Polar", "Suunto", "Canon", "Epson", "Brother", "Kyocera",
    "Ubiquiti", "MikroTik", "Netgear", "Zyxel", "D-Link", "Tenda", "Teltonika", "Marshall", "Sonos", "Bang & Olufsen", "Fujitsu",
    "Medion", "Valve", "Xbox", "PlayStation", "Mercusys", "Cudy", "Edifier", "Ultimate Ears", "Harman Kardon",
)}
BRANDS["western digital"] = "WD"
BRANDS["wd"] = "WD"
BRANDS["hyper x"] = "HyperX"
BRANDS["be quiet"] = "be quiet!"
BRANDS["gskill"] = "G.Skill"
BRANDS["g skill"] = "G.Skill"
BRANDS["team group"] = "TeamGroup"
BRANDS["coolermaster"] = "Cooler Master"

# The electronics shops. Product addresses come from the shop's sitemap where it has one; otherwise from its category
# pages (seeds: category links on the home page whose address names a part we cover).
ESHOPS = {
    "m79":      dict(base="https://www.m79.lv", sitemaps=["https://www.m79.lv/sitemap.xml"], child=r"products", mpn_url=r"/p/products/\d+/[^/]+/[^/]+/([^/?#]+)$",
                     product=r"^https://www\.m79\.lv/[^?#]+$"),
    "euronics": dict(base="https://www.euronics.lv", sitemaps=["https://www.euronics.lv/sitemap.xml"], child=r"type=Product",
                     product=r"^https://www\.euronics\.lv/(?!en/|ru/)[^?#]+$", cache_urls=True),
    "dateks":   dict(base="https://www.dateks.lv", product=r"^https://www\.dateks\.lv/cenas/[a-z0-9-]+/\d+-[a-z0-9-]+$",
                     seeds=r"^/cenas/[a-z0-9-]+/?$"),
    "1a":       dict(base="https://www.1a.lv", product=r"^https://www\.1a\.lv/p/[a-z0-9-]+/[a-z0-9]+$",
                     seeds=r"^/c/[a-z0-9-]+(/[a-z0-9-]+)*/?$"),
    "rdveikals": dict(base="https://www.rdveikals.lv", product=r"^https://www\.rdveikals\.lv/products/lv/\d+/\d+/[^?#]+$",
                      seeds=r"^/categories/lv/\d+/[^?#]+$"),
    "aio":      dict(base="https://aio.lv", product=r"^https://aio\.lv/(lv|en)/product--[a-z0-9-]+--\d+$",
                     seeds=r"^/(lv|en)/category--[a-z0-9-]+--\d+$"),    "itworkshop": dict(base="https://itworkshop.lv", sitemaps=["https://itworkshop.lv/sitemap.xml"], child=r"products",
                       product=r"^https://itworkshop\.lv/[a-z0-9-]+$"),
    # Ksenukai: no sitemap; computer categories list 48 parts a page (?page=2...). Part number in the spec table ("Modelis"),
    # trusted only when the same code is also in the product name (elsewhere "Modelis" can be a model family, e.g. "990 PRO").
    # Electro Base: JSON-LD Product with the maker part number (mpn); sitemap index of ?page=N parts, 10,000 addresses each
    "electrobase": dict(base="https://electrobase.lv", sitemaps=["https://electrobase.lv/sitemap.xml"], child=r"sitemap\.xml\?page=",
                        product=r"^https://electrobase\.lv/katalogs/[a-z0-9-]+/[a-z0-9-]+$", cache_urls=True),
    # Smartech (Estonian shop selling in Latvia, on its /lv/ pages): JSON-LD Product with the maker code as sku, gtin and EUR
    # price; 23 Latvian sitemap parts of up to 40,000 addresses each (?cc=lv sets Latvia), read a part at a time
    "smartech": dict(base="https://www.smartech.ee", sitemaps=["https://www.smartech.ee/11_index_sitemap.xml"], child=r"_lv_\d+_sitemap\.xml",
                     product=r"^https://www\.smartech\.ee/lv/products/[^?#]+/(\?cc=lv)?$", cache_urls=True),
    # Master Foto (photo/video shop, also memory cards, headphones, cables, webcams): JSON-LD Product with price and EAN
    # (gtin13); its sku/mpn is often the shop's own code ("141370923VOK"), so those are ignored and the maker code is taken
    # from the end of the name only when the address ends with the same code. Some EANs are written with the US UPC digits
    # moved left ("6196591825574" for 0619659182557): such a barcode is joined by its UPC form when that one is known.
    "masterfoto": dict(base="https://www.masterfoto.lv", sitemaps=["https://www.masterfoto.lv/sitemap.xml"],
                       child=r"/products-lv-(?:active|new|stable|updated)-\d+\.xml", cache_urls=True,
                       product=r"^https://www\.masterfoto\.lv/lv/[a-z0-9-]+/\d+-[a-z0-9-]+\.html$",
                       mpn_skip=r"^\d+VOK$|^\d+$", mpn_name_tail=True, upc_shift=True),
    # Baltic Data (Latvian IT shop): no Product JSON-LD, but every page's parameter table gives the maker code ("Artikuls"),
    # the maker ("Ražotājs") and EAN barcodes ("Svītru kodi"); flat sitemap of ~19,000 Latvian addresses (234 are categories)
    "balticdata": dict(base="https://www.balticdata.lv", sitemaps=["https://www.balticdata.lv/sitemap.xml"],
                       product=r"^https://www\.balticdata\.lv/lv/(?!info/|nitu/)[a-z0-9_-]+/[a-z0-9_/.-]+$", leaf_only=True),
    # Multicore (Latvian IT shop, ~49,000 items from distributors' stock): JSON-LD Product with brand and EUR price with VAT
    # (the cheapest stock line); the maker code (manufacturerCode) and EAN sit in the page's embedded product data.
    # Flat sitemap of all addresses (/product/<code>_<slug>); much of it is software licences and services, which the
    # brand and part filters drop.
    "multicore": dict(base="https://multicore.lv", sitemaps=["https://multicore.lv/sitemap.xml"],
                      product=r"^https://multicore\.lv/product/[^/?#]+$"),
    # Proline (PROLINE BALTIC SIA, Latvian electronics shop): JSON-LD Product with maker code (mpn), EAN/UPC (gtin13/gtin12)
    # and EUR price, delivery in Latvia; robots.txt allows all; sitemap index of 14 product parts of up to 40,000 addresses
    # (Latvian /lv/shop/ pages only), read a part at a time
    "proline": dict(base="https://proline.lv", sitemaps=["https://proline.lv/sitemap-index.xml"], child=r"sitemap-products-\d+\.xml",
                    product=r"^https://proline\.lv/lv/shop/\d+-\d+/[^/?#]+/[^/?#]+\.html$", cache_urls=True),
    # Bite (bite.lv, BITE Latvija, mobile operator's shop; robots allows product pages, crawl-delay 2 s). The sitemap's root
    # answers 403, its parts ?page=1..8 are open (~16,000 addresses in lv/ru/lt, Latvian /lv/ read only). JSON-LD sku is Bite's
    # own code and says InStock even on sold-out pages, so only the page's "product-react-data" block is used: per colour
    # variation the maker code (mpn), EAN and the price "Pērkot uzreiz" (prices.default; "lease" is a monthly instalment).
    # Sold-out pages have no such block. Open-box goods ("Izpakota ierīce", RET_ codes) are skipped.
    "bite":     dict(base="https://www.bite.lv", sitemaps=[f"https://www.bite.lv/sitemap.xml?page={n}" for n in range(1, 9)],
                     product=r"^https://www\.bite\.lv/lv/[a-z0-9-]+/[a-z0-9-]+$", leaf_only=True),
    "ksenukai": dict(base="https://www.ksenukai.lv", product=r"^https://www\.ksenukai\.lv/p/[a-z0-9-]+/[a-z0-9]+$",
                     seeds=r"^/c/datortehnika-preces-birojam(/[a-z0-9-]+)+$", mpn_label="Modelis"),
}
WANT = re.compile(r"ssd|nvme|hdd|disk|atmi|ram|ddr|video|grafik|gpu|procesor|cpu|m[aā]tesplat|motherboard|baro|psu|korpus|"
                  r"dzes|cool|monitor|pele|mouse|tastat|keyboard|austi|headset|l[aā]d[eē]t|charger|kabel|cable|power-?bank|"
                  r"akumulator|karte|usb|kamera|webcam|komponent|component|perif|aksesu|accessor|dator|laptop|notebook|telefon|"
                  r"smartphone|plan[sš]et|tablet|televiz|\btv\b|konsol|playstation|xbox|nintendo|pulkst|watch|r[uū]ter|router|"
                  r"t[iī]kl|printer|ska[lļ]ru|speaker|soundbar", re.I)


def norm_mpn(s):
    s = re.sub(r"[^A-Z0-9]", "", str(s or "").upper())
    return s if 5 <= len(s) <= 30 and re.search(r"\d", s) and re.search(r"[A-Z]", s) else ""


def canon(brand, name=""):
    for cand in (brand, name):
        t = re.sub(r"\s+", " ", str(cand or "")).strip().lower()
        if not t:
            continue
        if t in BRANDS:
            return BRANDS[t]
        for k in sorted(BRANDS, key=len, reverse=True):  # the brand at the start of a title ("Samsung 990 PRO 2TB")
            if t == k or t.startswith(k + " "):
                return BRANDS[k]
    return None


DEVICES = {"klepjdatori", "datori", "telefoni", "plansetes", "televizori", "konsoles", "viedpulksteni", "printeri"}
ACCESSORY = re.compile(r"v[aā]ci[nņ]|maci[nņ]|\bcase\b|\bcover\b|aizsargstikl|aizsargpl[eē]v|screen protector|tempered glass|stilus|\bstylus\b|"
                       r"siksni|\bstrap\b|\bband\b|\bsoma\b|\bbag\b|mugursom|backpack|stat[iī]v|\bstand\b|turet[aā]j|holder|dokstacij|"
                       r"docking|l[aā]d[eē]t[aā]j|charger|adapter|kabel|cable|\bdock\b|kontrolier|controller|pult|toneris|toner|"
                       r"kasetne|cartridge|tinte|\bink\b|papīrs|paper|sienas kronšt|wall mount|kronšteins|tālvadības|remote|stiprin|\\bmount\\b|statn|floor stand", re.I)


PARTS = re.compile(r"rezerves da[lļ]|spare part|replacement (?:part|lcd|screen|battery)|litija jonu akumulators|\b\d{2}(?:\.\d+)? ?wh\b.*akumulator|akumulators? .*(?:klēpjdator|šūn)", re.I)
SERVICE = re.compile(r"warranty|garantij|care ?pack|premium ?care|premier support|on-?site|next business day|\bnbd\b|\bdepot\b|accidental damage|keep your drive|prosupport", re.I)
COVERS = re.compile(r"\b3mk\b|magcase|flexible ?glass|comfortduo|\bfolio\b|aizsargstikl|aizsargpl[eē]v|screen protector|ekr[aā]na aizsarg|tempered|v[aā]ci[nņ]|maci[nņ]|"
                    r"priv[aā]tuma (?:& \w+ )?filtr|privacy filter|\bsleeve\b|\bsoma\b|mugursom|backpack|\b(?:back|book|flip|smart|silicone|clear) (?:case|cover)\b", re.I)
SPECS = re.compile(r"\d ?[GT]B\b|\bSSD\b|\bW1[01]", re.I)


CPU = re.compile(r"\bi[3579][- ]?\d{4,5}|\bi[3579]\b.*\bGB\b|core\W{0,3}(?:tm\W{0,3})?ultra|\bultra ?[579] \d{3}|ryzen|\bceleron|\bpentium|\bxeon|\bM[1-5](?: pro| max)?\b.*\bGB\b|\bN[19]\d{2}\b", re.I)
DESKTOP = re.compile(r"^(?:person[aā]lais|stacion[aā]rais|sp[eē][lļ]u) dators|^dators\b|thinkcentre|optiplex|prodesk|elitedesk|proone|eliteone|\bveriton\b|expertcenter|thinkstation|\bzbox\b|\bmini[- ]?pc\b|"
                     r"\bSFF\b|\btower\b|\bAI?O\b|all-in-one|dell pro (?:slim|micro|tower|max)|\b(?:mini|micro) - ", re.I)
NOTEBOOK = re.compile(r"^portat[iī]v\w+ dator|kl[eē]pjdators\b|\b(?:thinkpad|ideapad|elitebook|probook|zbook|vivobook|zenbook|latitude|macbook|expertbook)\b", re.I)


NOPIC = re.compile(r"://(?:multicore\.lv|(?:www\.)?electrobase\.lv|static2\.m79\.lv)/")   # Multicore gives every picture a new address each day, the other two no longer answer


def picture(u):
    """A picture address that will still open tomorrow, or nothing: then the next shop that sells the same part gives one."""
    return "" if not u or NOPIC.search(u) else u


def whole(n):
    """A complete computer is no SSD, cooler or processor, although its name lists them all: it names a processor and gigabytes."""
    if not (CPU.search(n) and re.search(r"\d ?[GT]B\b|\b\d{1,2}GB|/\d{1,2}/\d{3}", n, re.I)) or PARTS.search(n):
        return None
    return "klepjdatori" if NOTEBOOK.search(n) else "datori" if DESKTOP.search(n) else None


def settle(p):
    """What stands in a device's row but is not one: covers and glass, spare parts and service plans get their own two rows."""
    n, s = p["name"], p["sub"]
    if PARTS.search(n) and s != "akumulatori":
        return "dalas"
    if SERVICE.search(n) and not SPECS.search(n) and not re.search(r"\d ?Hz\b|router", n, re.I):
        return "dalas"
    if COVERS.search(n) and s in DEVICES | {"monitori", "austinas", "ladetaji", "akumulatori"}:
        return "piederumi"
    if s in ("ssd", "hdd", "ram", "dzesetaji", "cpu", "gpu", "korpusi", "matesplates", "peles", "tastaturas", "kabeli", "barosana", "printeri", "ladetaji") and whole(n):
        return whole(n)
    if s in ("dzesetaji", "korpusi") and re.search(r"baro[sš]anas bloks|\bPSU\b|power supply", n, re.I) and re.search(r"\b\d{3,4} ?(?:W|vat)", n, re.I) and not re.search(r"korpuss\b|\bcase\b|chassis", n, re.I):
        return "barosana"
    if s == "korpusi" and re.search(r"viedpulksten|smart ?watch|apple watch", n, re.I):
        return "viedpulksteni"
    if s == "konsoles" and re.search(r"austi[nņ]as\b|\bheadset\b|headphones", n, re.I) and not re.search(r"\bpele|\bmouse|speakerphone|ska[lļ]ru|virtu[aā]l|\bVR", n, re.I):
        return "austinas"
    if s in ("skalruni", "televizori") and re.search(r"^(?:\S+ )?monitors\b|portable.*monitor|datora monitors|viedais .*monitor", n, re.I):
        return "monitori"
    if s in DEVICES and not SPECS.search(n):
        if re.search(r"power supply|baro[sš]anas (?:bloks|avot)", n, re.I):
            return "barosana"
        if re.search(r"tastat[uū]r|klaviat[uū]r|keyboard", n, re.I):
            return "tastaturas"
    return s


def sub_of(*texts):
    t = " ".join(x for x in texts if x)
    name = texts[0] if texts else ""
    acc = bool(ACCESSORY.search(name or t))
    for k, _, rx in SUB_RX:
        if k in DEVICES and acc:
            continue
        if rx.search(t):
            return k
    return None


MPN_RXS = [re.compile(p, re.I) for p in (
    r'"mpn"\s*:\s*"([^"]{4,40})"',
    r"BrandPartCode\s*[-:]\s*([A-Z0-9][A-Z0-9./_-]{3,39})",
    # Only labels that name the maker's code. Plain "Kods"/"Preces kods" on shop pages are promo or shop codes
    # (M79 shows "Kods: HABALV22" on every page, which once glued 100+ different products together).
    r"(?:Ražotāja kods|Ražotāja preces kods|Ražotāja numurs|Manufacturer (?:part )?(?:code|number)|Part number|MPN)"
    r"\s*[:\-]?\s*(?:</[^>]+>\s*<[^>]+>\s*)?([A-Z0-9][A-Z0-9./_-]{3,39})",
)]


def page_mpn(html, r, url="", shop=""):
    skip = ESHOPS.get(shop, {}).get("mpn_skip")

    def ok(v):
        return norm_mpn(v) and not (skip and re.search(skip, str(v).strip(), re.I))
    for v in (r.get("mpn"),):
        if ok(v):
            return str(v).strip()
    if ESHOPS.get(shop, {}).get("mpn_name_tail") and url:
        # the maker code at the end of the name ("... 1050MB/s SDSSDE61-1T00-G25"), trusted only if the address ends with it too
        words = str(r.get("name") or "").split()
        v = words[-1].strip("()[],") if words else ""
        slug = re.sub(r"\.html$", "", url.rstrip("/").rsplit("/", 1)[-1])
        if ok(v) and len(norm_mpn(v)) >= 6 and slug.upper().replace("-", "").endswith(norm_mpn(v)):
            return v
    rx = ESHOPS.get(shop, {}).get("mpn_url")
    if rx and url:
        m = re.search(rx, url)
        v = urllib.parse.unquote_plus(m.group(1)) if m else ""
        if norm_mpn(v):
            return v.strip()
    if isinstance(html, str):
        for rx in MPN_RXS:
            for m in rx.finditer(html):
                if ok(m.group(1)):
                    return m.group(1).strip()
    return ""


def upc_ok(s):
    """A valid 12-digit UPC-A code."""
    if not re.fullmatch(r"\d{12}", s or ""):
        return False
    d = [int(c) for c in s]
    return (10 - (sum(d[0:11:2]) * 3 + sum(d[1:11:2])) % 10) % 10 == d[11]


def upc_forms(eans):
    """"6196591825574" (UPC digits moved left, new check digit) -> "0619659182557", the code other shops print."""
    return ["0" + e[:12] for e in eans if len(e) == 13 and e[0] != "0" and upc_ok(e[:12])]


def describe(html, r, url, shop=""):
    """A shop page -> (key, item fields) or (None, reason)."""
    brand = canon(r.get("brand"), r.get("name"))
    if not brand:
        return None, "brand not covered"
    if USED.search(str(r.get("name") or "")) or "/atjaunotas-preces/" in url:
        return None, "used or refurbished"
    crumbs, where = r.get("crumbs"), url
    if ESHOPS.get(shop, {}).get("leaf_only"):  # the shop's top sections are broad ("Telefoni, Viedpulksteņi" holds FM modulators)
        crumbs, where = str(crumbs or "").split(" > ")[-1], url.rstrip("/").rsplit("/", 1)[-1].replace("_", " ")
    sub = sub_of(r.get("name"), crumbs, where.replace("-", " "))
    if not sub:
        return None, "not a part we cover"
    mpn = page_mpn(html, r, url, shop)
    label = ESHOPS.get(shop, {}).get("mpn_label")
    if label and isinstance(html, str):
        m = re.search(re.escape(label) + r"\s*</t[hd]>\s*<td[^>]*>\s*([A-Za-z0-9][A-Za-z0-9./_-]{3,39})\s*<", html)
        v = m.group(1) if m else ""
        named = re.sub(r"[^A-Z0-9]", "", (str(r.get("name") or "") + " " + url).upper())
        mpn = v if norm_mpn(v) and norm_mpn(v) in named else ""
    eans = [e for e in (r.get("gtins") or ([r["gtin"]] if r.get("gtin") else [])) if e]
    if not norm_mpn(mpn) and not eans:
        return None, "no part number or barcode"
    key = f"{brand.lower()}:{norm_mpn(mpn)}" if norm_mpn(mpn) else f"ean:{eans[0]}"
    name = re.sub(r"\s+", " ", unescape(r.get("name") or "")).strip()[:120]
    return key, dict(brand=brand, name=name, sub=sub, mpn=mpn, eans=eans, image=r.get("image") or "")


# Second-hand and opened goods carry the new item's codes (Multicore: "... 650 W - USED, REFURBISHED, MISSING ..."; Proline has a
# whole section of them) and must not be compared with new ones.
USED = re.compile(r"\bUSED\b|(?i:refurbish|\brenewed\b|\batjaunot[asi]|\blietot[asi]\b|\bopen[- ]box\b|\bb-stock\b)")


def same_item(it, html, r, url, shop=""):
    """Is a known offer's page still about the same part? Shops reuse addresses (Multicore's /94220_leduro-led-panel was joined
    to a Goobay cable reel): when the page's codes are all different from the part's own, it is another product now."""
    key, d = describe(html, r, url, shop)
    if key is None:
        return True  # no codes to judge by
    mine, theirs = norm_mpn(it.get("mpn")), norm_mpn(d["mpn"])
    known = set(it.get("eans") or [])
    eans = set(d["eans"]) | set(upc_forms(d["eans"]))
    if (mine and mine == theirs) or eans & known:
        return True
    return not ((mine and theirs) or (eans and known))


def _inline_refs(html):
    """Some shops (Euronics) keep the price in a separate JSON-LD node that the product only points to
    ("offers": {"@id": "...#offer"}): put the pointed-to node in place so the normal page reader finds the price."""
    def fix(m):
        try:
            d = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        nodes = {}
        def collect(x):
            if isinstance(x, list):
                for i in x:
                    collect(i)
            elif isinstance(x, dict):
                if x.get("@id") and len(x) > 1:
                    nodes[x["@id"]] = x
                for v in x.values():
                    collect(v)
        collect(d)
        def sub(x, depth=0):
            if isinstance(x, list):
                return [sub(i, depth) for i in x]
            if isinstance(x, dict):
                if set(x) == {"@id"} and x["@id"] in nodes and depth < 4:
                    return sub(nodes[x["@id"]], depth + 1)
                return {k: sub(v, depth) for k, v in x.items()}
            return x
        return m.group(1) + json.dumps(sub(d), ensure_ascii=False) + m.group(3)
    return re.sub(r'(<script[^>]+application/ld\+json[^>]*>)(.*?)(</script>)', fix, html, flags=re.S | re.I)


def _q(u):
    return urllib.parse.quote(u, safe=":/?&=%+#~;,@!$'()*[]")


def _bd_val(html, label):
    m = re.search(r'bd-product-detail-param-label">\s*' + re.escape(label) + r'\s*</div>\s*<div class="[^"]*bd-product-detail-param-value[^"]*">(.*?)</div>',
                  html, re.S)
    return m.group(1) if m else ""


def parse_balticdata(html, url):
    """Baltic Data: no Product JSON-LD; the page's parameter table names the maker code ("Artikuls"), the maker
    ("Ražotājs") and the barcodes ("Svītru kodi"), and the price sits in data-product-detail-price."""
    if not isinstance(html, str):
        return None
    pm = re.search(r'data-product-detail-price>\s*([\d\s.,]+?)\s*(?:&nbsp;|\s)*€', html)
    name = re.search(r'bd-product-detail-title-text">(.*?)</span>', html, re.S)
    if not pm or not name:
        return None
    try:
        price = float(re.sub(r"\s", "", pm.group(1)).replace(",", "."))
    except ValueError:
        return None
    clean = lambda s: re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", s))).strip()
    gtins = []
    for e in re.findall(r"<span>\s*(\d{8,14})\s*</span>", _bd_val(html, "Svītru kodi")):
        g = Q.gtin(e)
        if g and not g.startswith("2") and g not in gtins:  # 20..29 prefixes are the shop's own in-store codes
            gtins.append(g)
    img = re.search(r'<meta property="og:image" content="([^"]+)"', html)
    nav = re.search(r'bd-product-detail-breadcrumbs[^>]*>(.*?)</nav>', html, re.S)
    crumbs = " > ".join(clean(x) for x in re.findall(r"<a [^>]*>(.*?)</a>", nav.group(1), re.S)) if nav else ""
    return dict(name=clean(name.group(1)), brand=clean(_bd_val(html, "Ražotājs")), price=price, currency="EUR",
                image=img.group(1) if img else "", gtin=gtins[0] if gtins else "", gtins=gtins, mpn=clean(_bd_val(html, "Artikuls")),
                color="", sizes={}, in_stock=True if "Ielikt grozā" in html else None, crumbs=crumbs[:300])


def parse_multicore(html, url):
    """Multicore: price, name and brand from JSON-LD; maker code and EAN from the embedded product data of this page's
    own product (the block whose productSlug is the address's last part)."""
    r = R.parse_page(html, url, "electronics")
    if not r or not isinstance(html, str):
        return r
    data = unescape(html)
    slug = url.rstrip("/").rsplit("/", 1)[-1]
    at = re.search(r'"productSlug"\s*:\s*"' + re.escape(slug) + '"', data)
    if not at:
        return r
    block = data[at.start():at.start() + 4000]
    nxt = re.search(r'"productSlug"\s*:', block[15:])  # stop at the next product's data (related items)
    block = block[:15 + nxt.start()] if nxt else block
    m = re.search(r'"manufacturerCode"\s*:\s*"([^"]{0,40})"', block)
    e = re.search(r'"ean"\s*:\s*"([^"]*)"', block)  # the first "ean" is this product's own, even when empty
    m = m if m and len(m.group(1).strip()) >= 3 else None
    e = e if e and re.fullmatch(r"\d{8,14}", e.group(1).strip()) else None
    g = Q.gtin(e.group(1)) if e else ""
    r = dict(r)
    if m:
        r["mpn"] = m.group(1).strip()
    if g:
        r["gtin"], r["gtins"] = g, [g]
    c = re.search(r'"categoryUrlPath"\s*:\s*"([^"]+)"', block)
    if c:
        r["crumbs"] = (r.get("crumbs") or "") + " > " + c.group(1).replace("_", " ").replace("/", " > ")
    return r


def parse_bite(html, url):
    """Bite: the page's own variation (currentVariationId) in "product-react-data": maker code, EAN, the full price
    (prices.default.amount; never the monthly "lease" price) and stock. No block = sold out or not a product page."""
    if not isinstance(html, str):
        return None
    m = re.search(r'<script type="application/json" id="product-react-data">(.*?)</script>', html, re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(1))
    except ValueError:
        return None
    v = (d.get("variations") or {}).get(str(d.get("currentVariationId")))
    if not v:
        return None
    sku, title = str(v.get("sku") or ""), str(v.get("title") or "")
    if sku.upper().startswith("RET") or re.search(r"(?i)izpakot", title):
        return None
    pd = ((v.get("prices") or {}).get("default") or {})
    price = pd.get("amount")
    if not isinstance(price, (int, float)) or price <= 0 or pd.get("isMonthly"):
        return None
    ld = R.parse_page(html, url, "electronics") or {}
    g = Q.gtin(str(v.get("ean") or "").strip()) if re.fullmatch(r"\d{8,14}", str(v.get("ean") or "").strip()) else ""
    mpn = str(v.get("mpn") or "").strip()
    brand = (d.get("product") or {}).get("brand") or ld.get("brand") or ""
    name = ld.get("name") or title
    if brand and not str(name).lower().startswith(str(brand).lower()):
        name = f"{brand} {name}"
    leaf = url.rstrip("/").split("/")[-2].replace("-", " ")
    return dict(name=name, brand=brand, price=round(float(price), 2), currency="EUR", image=ld.get("image") or "",
                gtin=g, gtins=[g] if g else [], mpn=mpn if mpn != sku else "", color="", sizes={},
                in_stock=bool(v.get("inStock")), crumbs=leaf)


def parse(html, url):
    if "://www.balticdata.lv/" in (url or ""):
        return parse_balticdata(html, url)
    if "://multicore.lv/" in (url or ""):
        return parse_multicore(html, url)
    if "://www.bite.lv/" in (url or ""):
        return parse_bite(html, url)
    if isinstance(html, str) and "ld&#" in html:  # Euronics writes type="application/ld&#x2B;json" (an HTML-encoded "+")
        html = re.sub(r"ld&#(?:x2[bB]|0*43);json", "ld+json", html)
    r = R.parse_page(html, url, "electronics")
    if not r and isinstance(html, str) and '"@id"' in html and "ld+json" in html:
        r = R.parse_page(_inline_refs(html), url, "electronics")
    return r


# ---------------------------------------------------------------- reading

def product_urls(shop, cfg, polite, seen, st=None):
    pat = re.compile(cfg["product"])
    out = {}
    if cfg.get("cache_urls") and st is not None:
        return cached_urls(shop, cfg, polite, seen, st, pat)
    for sm in cfg.get("sitemaps", []):
        raw = polite.get(sm, binary=True)
        if not isinstance(raw, (bytes, bytearray)):
            continue
        text = raw.decode("utf-8", errors="replace")
        locs = [unescape(x) for x in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", text)]
        children = [l for l in locs if re.search(cfg.get("child", "product"), l, re.I)] if "<sitemapindex" in text else []
        for child in children if children else [sm]:
            if polite.out_of_time() or polite.blocks >= 2:
                break
            for u in (R.sitemap_urls(polite, child, depth=1, budget=[0]) if children else locs):
                if pat.match(u) and u not in seen:
                    out[u] = 1 if WANT.search(u) else 0
    if cfg.get("seeds"):
        home = polite.get(cfg["base"] + "/")
        cats = []
        if isinstance(home, str):
            rx = re.compile(cfg["seeds"])
            cats = [h for h in dict.fromkeys(re.findall(r'href="(?:' + re.escape(cfg["base"]) + r')?(/[^"#?]+)"', home)) if rx.match(h) and WANT.search(h)]
        pages, queue, done = 0, list(cats), set()
        while queue and pages < 1500 and polite.blocks < 2 and not polite.out_of_time():
            c = queue.pop(0)
            if c in done:
                continue
            done.add(c)
            for n in range(1, 60):
                html = polite.get(cfg["base"] + c + (f"?page={n}" if n > 1 else ""))
                pages += 1
                if not isinstance(html, str):
                    break
                new = 0
                for h in re.findall(r'href="([^"#]+)"', html):
                    u = h if h.startswith("http") else cfg["base"] + h
                    u = u.split("?")[0]
                    if pat.match(u) and u not in seen and u not in out:
                        out[u] = 1
                        new += 1
                    elif not h.startswith("http") and re.match(cfg["seeds"], h.split("?")[0]) and WANT.search(h) and h.split("?")[0] not in done:
                        queue.append(h.split("?")[0])  # sub-categories
                if not new:
                    break
        R.log(shop, f"category pages read: {pages}")
    R.log(shop, f"product addresses: {len(out)}, of parts we cover (by address): {sum(out.values())}")
    return sorted(out, key=lambda u: -out[u])


def cached_urls(shop, cfg, polite, seen, st, pat):
    """Shops with a slow, very large sitemap (Euronics asks for long pauses): read the sitemap a part at a time over
    several runs, remember the product addresses we cover, and spend most of each run on prices instead of sitemaps."""
    c = st.get("disc")
    if not c or c.get("at", "") < (date.today() - timedelta(days=7)).isoformat():
        c = st["disc"] = {"at": TODAY, "done": [], "urls": []}
    urls, done = dict.fromkeys(c["urls"]), set(c["done"])
    stop = time.time() + R.SHOP_BUDGET * DISCOVERY_SHARE
    for sm in cfg.get("sitemaps", []):
        if sm in done:
            continue
        raw = polite.get(sm, binary=True)
        if not isinstance(raw, (bytes, bytearray)):
            continue
        text = raw.decode("utf-8", errors="replace")
        locs = [unescape(x) for x in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", text)]
        children = [l for l in locs if re.search(cfg.get("child", "product"), l, re.I)] if "<sitemapindex" in text else [sm]
        for ch in [x for x in children if x not in done]:
            if time.time() > stop or polite.out_of_time() or polite.blocks >= 2:
                break
            got = R.sitemap_urls(polite, ch, depth=1, budget=[0]) if ch != sm else locs
            for u in got:
                if pat.match(u) and WANT.search(u):
                    urls[u] = None
            done.add(ch)
        if all(ch in done for ch in children):
            done.add(sm)
    c["urls"], c["done"] = list(urls), sorted(done)
    todo = [u for u in urls if u not in seen]
    R.log(shop, f"sitemap parts read: {len(done)}, addresses we cover so far: {len(urls)}, not yet read: {len(todo)}")
    return todo


def read_shop(shop, items, state, results, stats):
    cfg = ESHOPS[shop]
    polite = R.Polite(shop, cfg)
    s = dict(refreshed=0, gone=0, failed=0, new=0, created=0, skipped=0, robots_ok=polite.ok)
    stats[shop] = s
    if not polite.ok:
        return
    st = state.setdefault(shop, {"no": {}})
    if shop in NO_RESET and st.get("no_reset") != NO_RESET[shop]:  # pages marked "no price" by a reader bug since fixed
        st["no"], st["no_reset"] = {}, NO_RESET[shop]
    cutoff = (date.today() - timedelta(days=30)).isoformat()
    st["no"] = {u: d for u, d in st["no"].items() if d >= cutoff}
    known = sorted(((k, o) for k, it in items.items() for o in it["offers"] if o["shop"] == shop), key=lambda x: x[1].get("checked") or "")
    budget_refresh = time.time() + R.SHOP_BUDGET * REFRESH_SHARE
    for k, o in known:  # 1. re-check prices, oldest first
        if o.get("checked") == TODAY or time.time() > budget_refresh or polite.blocks >= 2 or polite.out_of_time():
            continue
        html = polite.get(_q(o["url"]))
        if isinstance(html, dict) and html.get("gone"):
            results.append(dict(k="gone", key=k, shop=shop, url=o["url"]))
            s["gone"] += 1
            continue
        r = parse(html, o["url"])
        if not r:
            s["failed"] += 1
            continue
        if not same_item(items[k], html, r, o["url"], shop):  # let go of it now; the next run reads the page as a new offer
            results.append(dict(k="gone", key=k, shop=shop, url=o["url"]))
            s["changed"] = s.get("changed", 0) + 1
            continue
        results.append(dict(k="price", key=k, shop=shop, url=o["url"], price=r["price"], stock=r.get("in_stock")))
        s["refreshed"] += 1
    seen = {o["url"] for _, o in known} | set(st["no"])
    for u in product_urls(shop, cfg, polite, seen, st):  # 2. new offers
        if polite.blocks >= 2 or polite.out_of_time():
            break
        html = polite.get(_q(u))
        r = parse(html, u)
        if not r:
            s["failed"] += 1
            if s["failed"] <= 3:
                R.log(shop, f"no price data on {u[:90]}")
                if isinstance(html, str):
                    t = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
                    R.log(shop, f"  page: {len(html)} chars, title {(t.group(1).strip()[:70] if t else '-')!r}, "
                                f"ld+json {html.count('ld+json')}, Product {html.count('Product')}, price {html.count('price')}")
            if isinstance(html, str):
                st["no"][u] = TODAY
            continue
        key, it = describe(html, r, u, shop)
        if key is None:
            s["skipped"] += 1
            if s["skipped"] <= 3:
                R.log(shop, f"skipped ({it}): {r.get('brand')!r} {r.get('name', '')[:60]!r}")
            st["no"][u] = TODAY
            continue
        results.append(dict(k="offer", key=key, item=it, shop=shop, url=u, title=r["name"][:160], price=r["price"], stock=r.get("in_stock")))
        s["new"] += 1
    s["pages"] = polite.count


def load():
    if store.exists(EDATA):
        return store.load(EDATA)
    return {"updated": "", "products": []}


def items_of(pj):
    return {p["key"]: p for p in pj["products"]}


def read(out):
    pj = load()
    items = items_of(pj)
    state_path = os.path.join(EDATA, "reader-state.json")
    state = json.load(open(state_path, encoding="utf-8")) if os.path.exists(state_path) else {}
    results, stats = [], {}
    only = [x for x in os.environ.get("ELEC_SHOPS", "").replace(" ", "").split(",") if x]
    threads = [threading.Thread(target=read_shop, args=(sh, items, state, results, stats)) for sh in ESHOPS if not only or sh in only]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"results": results, "stats": stats, "state": state}, f, ensure_ascii=False, separators=(",", ":"))
    print(f"electronics: {len(results)} results; {json.dumps(stats)}")


def junk_mpns(products):
    """Codes that several brands share are shop or promo codes, not maker part numbers."""
    brands = {}
    for p in products:
        n = norm_mpn(p.get("mpn"))
        if n:
            brands.setdefault(n, set()).add(p.get("brand"))
    return {n for n, b in brands.items() if len(b) >= 3}


def apply(folder):
    pj = load()
    items = items_of(pj)
    ean_key = {e: k for k, it in items.items() for e in it.get("eans") or []}
    # Two workflows read electronics (the daily job and the quick pass) and may save in either order: keep every shop's
    # last numbers and memory, and take a shop's from a read only if that read actually read the shop.
    stats = dict(pj.get("reader") or {})
    sp = os.path.join(EDATA, "reader-state.json")
    state = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    for path in sorted(glob.glob(os.path.join(folder, "**", "*.ejson"), recursive=True)):
        d = json.load(open(path, encoding="utf-8"))
        for shop, sv in d.get("stats", {}).items():
            stats[shop] = sv
            if shop in d.get("state", {}):
                state[shop] = d["state"][shop]
        for x in d["results"]:
            key = x["key"]
            if x["k"] == "offer":
                it = x["item"]
                if ESHOPS.get(x["shop"], {}).get("upc_shift") and not any(e in ean_key for e in it["eans"]):
                    fixed = [e for e in upc_forms(it["eans"]) if e in ean_key]
                    if fixed:  # the shop's barcode is a known UPC with its digits moved: use the real one
                        it["eans"] = fixed
                        if key.startswith("ean:"):
                            key = f"ean:{fixed[0]}"
                key = key if key in items else next((ean_key[e] for e in it["eans"] if e in ean_key), key)  # same barcode, other part-number spelling
                p = items.get(key)
                if p is None:
                    p = items[key] = dict(key=key, id=R.slug(f"{it['brand']} {it['mpn'] or it['name']}")[:70], brand=it["brand"], name=it["name"],
                                          sub=it["sub"], mpn=it["mpn"], eans=[], image=picture(it["image"]), offers=[], since=TODAY)
                for e in it["eans"]:
                    if e not in p["eans"]:
                        p["eans"].append(e)
                    ean_key.setdefault(e, key)
                if not picture(p.get("image")) and "image" in it:
                    p["image"] = picture(it["image"])
                o = next((o for o in p["offers"] if o["shop"] == x["shop"] and o["url"] == x["url"]), None)
                if o is None:
                    o = dict(shop=x["shop"], url=x["url"], title=x.get("title", ""), match="A" if any(e in ean_key for e in it["eans"]) and key.startswith("ean:") else "B")
                    p["offers"].append(o)
                o.update(price=x["price"], stock=x.get("stock"), checked=TODAY)
            elif key in items:
                p = items[key]
                for o in p["offers"]:
                    if o["shop"] == x["shop"] and o["url"] == x["url"]:
                        if x["k"] == "gone":
                            o["gone"] = True
                        else:
                            o.update(price=x["price"], stock=x.get("stock"), checked=TODAY)
    junk = junk_mpns(items.values())
    for k in [k for k, p in items.items() if norm_mpn(p.get("mpn")) in junk or len(p["offers"]) > 3 * len({o["shop"] for o in p["offers"]})]:
        R.log("electronics", f"dropped glued-together part {k} ({len(items[k]['offers'])} offers); its pages are read again")
        del items[k]
    cutoff = (date.today() - timedelta(days=STALE_DAYS)).isoformat()
    for p in items.values():
        p["offers"] = [o for o in p["offers"] if not o.get("gone") and (o.get("checked") or "") >= cutoff and o.get("price")]
    pj["products"] = [p for p in items.values() if p["offers"]]
    pj["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    pj["reader"] = stats
    os.makedirs(EDATA, exist_ok=True)
    store.save(EDATA, pj)
    with open(os.path.join(EDATA, "reader-state.json"), "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, separators=(",", ":"))
    build(pj)


def history(rows, day):
    """data/elektronika/history.json: {id: [[date, lowest price], ...]}, a new point only when the lowest price changes.
    Kept for parts still listed, at most 120 changes each; the page draws it as steps up to today."""
    path = os.path.join(EDATA, "history.json")
    try:
        hist = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        hist = {}
    live = {}
    for r in rows:
        lo = round(min(o["price"] for o in r["offers"]), 2)
        h = hist.get(r["id"]) or []
        if h and h[-1][0] == day:
            h[-1][1] = lo  # the day's latest reading wins
            if len(h) > 1 and h[-2][1] == lo:
                h.pop()
        elif not h or h[-1][1] != lo:
            h.append([day, lo])
        live[r["id"]] = h[-120:]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(live, f, ensure_ascii=False, separators=(",", ":"))
    return live


SHOP_LV = {"m79": "M79", "euronics": "Euronics", "dateks": "Dateks.lv", "1a": "1a.lv", "rdveikals": "RD Electronics", "aio": "AIO.lv",
           "itworkshop": "ITworkshop.lv", "ksenukai": "Ksenukai", "electrobase": "Electro Base", "smartech": "Smartech", "masterfoto": "Master Foto", "balticdata": "Baltic Data", "multicore": "Multicore", "proline": "Proline", "bite": "Bite"}


def _eur(v):
    return f"{v:,.2f}".replace(",", " ").replace(".", ",") + " €"


def write_pages(rows, updated):
    """e/<id>.html for every part sold by 2+ independent companies (Google finds part numbers), plus sitemap-elektronika.xml.
    Pages of parts no longer compared are removed."""
    from html import escape
    site = "https://kaapa.lv"
    root = os.path.abspath(os.path.join(EDATA, "..", ".."))
    edir = os.path.join(root, "e")
    os.makedirs(edir, exist_ok=True)
    try:
        hist = json.load(open(os.path.join(EDATA, "history.json"), encoding="utf-8"))
    except (OSError, ValueError):
        hist = {}
    owners = lambda r: len({Q.owner(o["shop"]) for o in r["offers"]})
    comp = [r for r in rows if owners(r) > 1 and re.fullmatch(r"[a-z0-9-]{3,120}", r["id"])]
    by_sub = {}
    for r in comp:
        by_sub.setdefault(r["sub"], []).append(r)
    day = (updated or TODAY)[:10]
    lvd = ".".join(reversed(day.split("-"))) + "."
    keep = set()
    for r in comp:
        best = {}
        for o in r["offers"]:
            if o["shop"] not in best or o["price"] < best[o["shop"]]["price"]:
                best[o["shop"]] = o
        offs = sorted(best.values(), key=lambda o: o["price"])
        lo, hi, n = offs[0]["price"], offs[-1]["price"], len(offs)
        ns = f'{n} {"veikalā" if n % 10 == 1 and n % 100 != 11 else "veikalos"}'
        code = r.get("mpn") or ""
        full = f'{r["brand"]} {r["name"]}'.strip()
        if r["name"].lower().startswith(r["brand"].lower()):
            full = r["name"]
        title = f'{full}{f" ({code})" if code and code.lower() not in full.lower() else ""} cena: no {_eur(lo)}, {ns} | kaapa'
        desc = f'{full}: tā pati prece {ns} Latvijā pēc ražotāja koda{" " + code if code else ""}. Lētākā cena {_eur(lo)}, pārbaudīta {lvd}'
        canon = f'{site}/e/{r["id"]}.html'
        ld = {"@context": "https://schema.org", "@type": "Product", "name": full, "brand": {"@type": "Brand", "name": r["brand"]},
              "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": f"{lo:.2f}", "highPrice": f"{hi:.2f}", "offerCount": n,
                         "offers": [{"@type": "Offer", "price": f'{o["price"]:.2f}', "priceCurrency": "EUR", "url": o["url"],
                                     "availability": "https://schema.org/" + ("OutOfStock" if o.get("stock") is False else "InStock"),
                                     "seller": {"@type": "Organization", "name": SHOP_LV.get(o["shop"], o["shop"])}} for o in offs]}}
        if code:
            ld["mpn"] = code
        if r.get("ean"):
            ld["gtin13"] = r["ean"]
        if r.get("image"):
            ld["image"] = r["image"]
        rows_html = "".join(f'<div class="off{" win" if i == 0 else ""}"><div><span class="s">{escape(SHOP_LV.get(o["shop"], o["shop"]))}</span>'
                            f'<small>{"svītrkods sakrīt" if o.get("m") == "A" else "ražotāja kods sakrīt"}{", nav noliktavā" if o.get("stock") is False else ""}</small></div>'
                            f'<b>{_eur(o["price"])}</b><a href="{escape(o["url"])}" rel="nofollow sponsored noopener" target="_blank">Uz veikalu</a></div>'
                            for i, o in enumerate(offs))
        h = hist.get(r["id"]) or []
        hl = ""
        if len(h) > 1:
            low = min(x[1] for x in h)
            since = ".".join(reversed(h[0][0].split("-"))) + "."
            hl = f'<h2>Cenu vēsture</h2><p>Kopš {since} zemākā cena mainījusies {len(h) - 1} reizes; zemākā bija {_eur(low)}, tagad {_eur(lo)}.</p>'
        proof = (f'<div class="proof"><b>Tā pati prece visos {ns}.</b> ' +
                 (f'Ražotāja kods <code>{escape(code)}</code>' if code else "") + (", " if code and r.get("ean") else "") +
                 (f'svītrkods <code>{escape(r["ean"])}</code>' if r.get("ean") else "") +
                 '. Pēc līdzīga nosaukuma neko kopā neliekam.</div>')
        sub = SUB_NAMES.get(r["sub"], r["sub"])
        rel = [x for x in by_sub.get(r["sub"], []) if x["id"] != r["id"]][:8]
        rels = "".join(f'<a href="{x["id"]}.html">{escape(x["name"][:70])}<b>no {_eur(min(o["price"] for o in x["offers"]))}</b></a>' for x in rel)
        save = f'<span class="save">Citur līdz {_eur(hi - lo)} dārgāk</span>' if hi - lo >= 0.5 else ""
        img = f'<img src="{escape(r["image"])}" alt="{escape(full)}" referrerpolicy="no-referrer">' if r.get("image") else ""
        html = f"""<!DOCTYPE html><html lang="lv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{escape(r.get("image") or site + "/og.png")}">
<link rel="icon" href="../favicon.svg" type="image/svg+xml"><link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;600;700&family=Unbounded:wght@800&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>{FR.CSS}</head>
<body class="i-el">{FR.mini_top("el")}</div>
<main><div class="crumb"><a href="../elektronika.html">Elektronika</a> / {escape(sub)} / {escape(r["brand"])}</div>
<div class="top"><div class="fig">{img}</div><div><h1>{escape(full)}</h1>
<div class="price"><b>{_eur(lo)}</b><span>lētākā cena, {ns} Latvijā, pārbaudīta {lvd}</span></div>{FR.axis([o["price"] for o in offs])}{save}
<div class="offs">{rows_html}</div>{proof}<a class="cta" href="../elektronika.html?k={r["sub"]}#e-{r["id"]}">Atvērt kaapa elektronikā, pievienot komplektam</a></div></div>
{hl}{f'<h2>Vēl: {escape(sub.lower())}</h2><div class="rel">{rels}</div>' if rels else ""}</main>{FR.mini_foot("el")}</body></html>"""
        fn = os.path.join(edir, r["id"] + ".html")
        keep.add(r["id"] + ".html")
        try:
            if open(fn, encoding="utf-8").read() == html:
                continue
        except OSError:
            pass
        with open(fn, "w", encoding="utf-8") as f:
            f.write(html)
    for fn in os.listdir(edir):
        if fn.endswith(".html") and fn not in keep:
            os.remove(os.path.join(edir, fn))
    with open(os.path.join(root, "sitemap-elektronika.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for r in comp:
            f.write(f'<url><loc>{site}/e/{r["id"]}.html</loc><lastmod>{day}</lastmod></url>\n')
        f.write("</urlset>\n")
    return len(comp)


LOW_DOUBT = {"balticdata": 0.45, "multicore": 0.45}  # shops seen keeping old prices for goods no longer on their shelf


def shown_offers(offers):
    """The offers a comparison may rest on, cheapest first. Checked 30 Dec 2026 on the 90 biggest price gaps:
    - used, refurbished and opened goods are never shown;
    - out of stock goods are left out while another shop has the part (Master Foto lists 95% of its parts as special orders
      at old prices); when nobody has it, one shop is shown and nothing is compared;
    - a price far below the other shops' middle price, at shops known to keep old prices (memory kits at 1/6 of today's
      price), is left out, and so is a price over 4 times the others' (placeholders: earbuds for 2,328.95 against 111)."""
    offers = sorted((o for o in offers if not USED.search(o.get("title") or "") and "/atjaunotas-preces/" not in o["url"]), key=lambda o: o["price"])
    if not offers:
        return []
    live = [o for o in offers if o.get("stock") is not False]
    if not live:
        return [o for o in offers if o["shop"] == offers[0]["shop"]]
    while True:
        best = {}
        for o in live:
            best.setdefault(o["shop"], o["price"])
        if len(best) < 2:
            return live
        mid = lambda sh: statistics.median(v for k, v in best.items() if k != sh)
        low = [(v / mid(k), k) for k, v in best.items() if mid(k) >= 20 and v < LOW_DOUBT.get(k, 0) * mid(k)]
        high = [(mid(k) / v, k) for k, v in best.items() if v >= 50 and v > 4 * mid(k)]
        if not low and not high:
            return live
        bad = min(low or high)[1]
        live = [o for o in live if o["shop"] != bad]


_KEEP = set("USB SSD HDD RAM LED LCD OLED QLED IPS HDMI NVME SATA RGB ATX ITX DDR DDR3 DDR4 DDR5 DDR3L SODIMM DIMM UHS SDHC SDXC WIFI LAN PCIE GAN PSU CPU GPU TWS ANC NFC HDR UHD QHD FHD VGA DVI RJ45 UTP FTP STP CAT5E CAT6 CAT6A AIO ARGB OEM BOX TB GB MB KVM NAS UPS POE PC TV XL XXL TKL EU UK US EN DE RU LV LT EE AC DC MM CM".split())


def tidy(name, brand="", mpn=""):
    """A shop's title without the leftovers of its warehouse system: "_123456 ", &amp;quot;, a comma at the end, the brand twice, capitals only."""
    n = html.unescape(html.unescape(name or "")).replace("\u00a0", " ").strip()
    n = re.sub(r"^_\d+\s+|^\d{5,}\s+(?=[A-Za-z])", "", n)
    if n.count("|") > 1 and " | " not in n:
        q = [x.strip() for x in n.split("|")]
        n = " ".join(dict.fromkeys(x for x in q[:4] if x))
    n = n.split(" | ")[0]
    n = re.sub(r"(\d)\s*''", r'\1"', n)
    if brand:
        b = re.escape(brand)
        n = re.sub(rf"^({b})\s+[-–]\s+", r"\1 ", n, flags=re.I)
        n = re.sub(rf"^({b})\s+{b}\b", r"\1", n, flags=re.I)
        if len(re.findall(rf"\b{b}\b", n, re.I)) > 1 and re.search(rf"[\s,]+{b}$", n, re.I):
            n = re.sub(rf"[\s,]+{b}$", "", n, flags=re.I)
    if mpn and len(mpn) > 5:
        t = re.sub(rf"\s*/\s*{re.escape(mpn)}(?=\s|$)|[\s,]+[(\[]?{re.escape(mpn)}[)\]]?$", "", n, flags=re.I).strip()
        if len(t) > 20 and re.search(r"\d", t):         # the code has its own line on the page
            n = t
    m = re.match(r"^(.{14,}?)\s+-\s+([A-ZĀČĒĢĪĶĻŅŠŪŽ][^\d,|]{3,44})$", n)
    if m and len(m[2].split()) <= 5:                       # "... - Portatīvais dators": the page's category says it already
        n = m[1]
    L = [c for c in n if c.isalpha()]
    if len(L) > 12 and sum(c.isupper() for c in L) > .8 * len(L):
        n = re.sub(r"[A-ZĀČĒĢĪĶĻŅŠŪŽ]{4,}(?![\w-]*\d)", lambda k: k[0] if k[0] in _KEEP or re.search(r"[\d-]$", n[:k.start()]) else k[0].capitalize(), n)
        if brand:
            n = re.sub(rf"\b{re.escape(brand)}\b", brand, n, flags=re.I)
    return re.sub(r"\s{2,}", " ", n).strip(" ,|;/-–")


def best_name(p):
    """The clearest of the names the shops give one part. The one we have stays unless another is plainly better."""
    b, best = p["brand"], None
    seen = [(p["name"], 1.5)] + [(o.get("title") or "", .6 if o["shop"] in ("euronics", "dateks") else 0) for o in p["offers"]]
    for raw, bonus in seen:
        n = tidy(raw, b, p.get("mpn", ""))
        if len(n) < 6:
            continue
        L = [c for c in raw if c.isalpha()] or ["x"]
        sc = bonus - 5 * (len(L) > 12 and sum(c.isupper() for c in L) > .8 * len(L)) - 4 * (raw.count("|") > 1) - 2 * raw.startswith("_")
        sc += 1.5 * (b.lower() in n.lower()) - max(0, len(n) - 72) / 14 - max(0, 24 - len(n)) / 7
        if best is None or sc > best[0]:
            best = (sc, n)
    return best[1] if best else p["name"]


FIRST_KINDS = ["telefoni", "klepjdatori", "austinas", "televizori", "gpu", "ssd", "monitori", "konsoles", "viedpulksteni", "tastaturas", "skalruni", "peles",
               "plansetes", "cpu", "tikls", "printeri", "ram", "kameras", "ladetaji", "datori"]
LASER_KINDS = ["klepjdatori", "datori", "telefoni", "plansetes", "televizori", "viedpulksteni", "printeri", "skalruni", "ssd", "hdd", "cpu", "monitori",
               "dzesetaji", "korpusi", "ladetaji", "kabeli", "tikls"]


def web(rows, updated, hist):
    """What the page downloads: data/elektronika/start.json (counts, the first 72 things, things for the laser at the top) and
    data/elektronika/k/KIND.json, one kind each, only when somebody looks at that kind or searches."""
    import hashlib
    import random
    makers = {}
    code = lambda r: re.sub(r"[^A-Z0-9]", "", (r["mpn"] or "").upper())
    for r in rows:
        if code(r):
            makers.setdefault(code(r), set()).add(r["brand"])
    slim, ids = [], set()
    for r in rows:  # a code that three makers use says nothing about the thing
        if not r["offers"] or r["id"] in ids or len(makers.get(code(r), ())) > 2:
            continue
        ids.add(r["id"])
        q = {k: v for k, v in r.items() if v not in (None, "", [])}
        q["offers"] = [{k: v for k, v in o.items() if k in ("shop", "price", "url") or (k == "stock" and v is False) or (k == "m" and v == "A")}
                       for o in sorted(r["offers"], key=lambda o: o["price"])]
        if hist.get(r["id"]):
            q["h"] = hist[r["id"]]
        slim.append(q)
    shops = lambda r: len({o["shop"] for o in r["offers"]})
    gap = lambda r: r["offers"][-1]["price"] - r["offers"][0]["price"]
    slim.sort(key=lambda r: (-shops(r), -round(gap(r), 2), r["name"].lower()))
    kdir = os.path.join(EDATA, "k")
    os.makedirs(kdir, exist_ok=True)
    kinds, parts = {}, {}
    for r in slim:
        kinds.setdefault(r["sub"], []).append({k: v for k, v in r.items() if k != "sub"})
    for k, l in kinds.items():
        t = json.dumps(l, ensure_ascii=False, separators=(",", ":"))
        with open(os.path.join(kdir, k + ".json"), "w", encoding="utf-8") as f:
            f.write(t)
        parts[k] = [hashlib.sha1(t.encode()).hexdigest()[:10], len(l)]
    for f in os.listdir(kdir):
        if f[:-5] not in kinds:
            os.remove(os.path.join(kdir, f))
    seen = {k: [r for r in slim if r["sub"] == k and r.get("image") and shops(r) > 1][:9] for k in FIRST_KINDS}
    first = [seen[k][i] for i in range(9) for k in FIRST_KINDS if i < len(seen[k])][:72]
    rnd = random.Random(updated[:10])
    laser = []
    for k in LASER_KINDS:
        l = [r for r in slim if r["sub"] == k and r.get("image") and shops(r) > 1 and re.fullmatch(r"(?=.*\d)(?=.*[A-Za-z])[A-Za-z0-9-]{6,12}", r.get("mpn") or "")
             and r["offers"][-1]["price"] <= 1.8 * r["offers"][0]["price"]]
        laser += rnd.sample(l, min(3, len(l)))
    start = dict(updated=updated, n=[len(slim), sum(shops(r) > 1 for r in slim), len({o["shop"] for r in slim for o in r["offers"]})], parts=parts, first=first, laser=laser)
    with open(os.path.join(EDATA, "start.json"), "w", encoding="utf-8") as f:
        json.dump(start, f, ensure_ascii=False, separators=(",", ":"))
    print(f"electronics first screen: {len(first)} + {len(laser)} things, {len(parts)} kinds")


def build(pj=None):
    """data/elektronika/list.json: what the page shows (one row per part, cheapest first within it)."""
    pj = pj or load()
    rows = []
    for p in pj["products"]:
        offers = shown_offers(p["offers"])
        if not offers:
            continue
        p["sub"] = settle(p)
        if p["sub"] in DEVICES and ACCESSORY.search(p["name"]):  # a mount or case filed under its device's category
            p["sub"] = sub_of(p["name"])
            if not p["sub"]:
                continue
        if p["sub"] == "televizori" and re.search(r"soundbar|ska[nņ]as josla|ska[lļ]ru", p["name"], re.I):
            p["sub"] = "skalruni"
        rows.append(dict(id=p["id"], brand=p["brand"], name=best_name(p), sub=p["sub"], mpn=p["mpn"], image=picture(p.get("image")),
                         **({"ean": p["eans"][0]} if p.get("eans") else {}),
                         offers=[dict(shop=o["shop"], price=o["price"], url=o["url"], stock=o.get("stock"), m=o.get("match", "B")) for o in offers]))
    owners = lambda r: len({Q.owner(o["shop"]) for o in r["offers"]})
    rows.sort(key=lambda r: (-owners(r), r["sub"], r["brand"], r["name"]))
    compared = sum(1 for r in rows if owners(r) > 1)
    per_sub = {}
    for r in rows:
        c = per_sub.setdefault(r["sub"], [0, 0])
        c[0] += owners(r) > 1
        c[1] += 1
    hist = history(rows, (pj.get("updated") or TODAY)[:10])
    out = dict(updated=pj.get("updated", ""), subs=SUB_NAMES, products=rows)
    with open(os.path.join(EDATA, "list.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(EDATA, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(dict(updated=out["updated"], products=len(rows), compared=compared, perSub=per_sub, reader=pj.get("reader", {})), f,
                  ensure_ascii=False, separators=(",", ":"))
    web(rows, out["updated"], hist)
    pages = write_pages(rows, out["updated"])
    print(f"electronics pages: {pages}")
    print(f"electronics list: {len(rows)} parts, {compared} compared across shops; " +
          ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in sorted(per_sub.items())))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--read", action="store_true")
    ap.add_argument("--out", default="reads/electronics.ejson")
    ap.add_argument("--apply")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--web", action="store_true", help="only the files the page downloads, from list.json")
    a = ap.parse_args()
    if a.read:
        read(a.out)
        os._exit(0)
    elif a.apply:
        apply(a.apply)
    elif a.build:
        build()
    elif a.web:
        d_ = json.load(open(os.path.join(EDATA, "list.json"), encoding="utf-8"))
        web(d_["products"], d_["updated"], json.load(open(os.path.join(EDATA, "history.json"), encoding="utf-8")))
