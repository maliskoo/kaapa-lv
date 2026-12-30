"""Practical product types and style for browsing (kedas, skriešanas apavi, t-krekli, šorti, ...; sporta / ikdienas).

Read from the shops' own titles and page addresses (Latvian, English, Russian and German shop wording).
The broad category ("cat": shoes, jeans, jacket, hoodie, apparel) stays as it is: matching relies on it.
"""
from __future__ import annotations

import re
import unicodedata


def _norm(s: str) -> str:
    s = re.sub(r"https?://[^/\s]+", " ", s or "")  # the shop's domain ("eapavi.lv") says nothing about the item
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"teniskurp\w*", "kedas", s)  # Latvian shops call sneakers "teniskurpes": not dress shoes ("kurpes"), not tennis
    return re.sub(r"[^a-z0-9а-я]+", " ", s)


# (type, words); the first rule that matches wins, so specific kinds come before general ones
SHOE_RULES = [
    ("futbols", r"futbol|football|soccer|bucos|\bfg\b|\bag\b fg|\btf\b|turf|\bic\b indoor|predator|mercurial|phantom|copa |tiempo|futsal|zales futbol"),
    ("basketbols", r"basketbol|basketball"),
    ("skriesana", r"skriesan|running|\brun\b|trail|pegasus|vomero|invincible|ultraboost|adizero|supernova|gel nimbus|gel kayano|gel cumulus|novablast|fresh foam|cloud ?(monster|surfer|runner)|ghost \d|glycerin|speedcross|mach \d|clifton|bondi|\bhoka\b|gt ?2000|gt ?1000|nimbus|kayano|cumulus|gel excite|gel contend|gel pulse|novablast|superblast|react infinity|structure \d|zoom fly|vaporfly|alphafly|boston \d|endorphin|ride \d|triumph \d|kinvara|wave rider|rincon|arahi|mafate|solar ?boost|solar ?glide|adistar|duramo|runfalcon|galaxy \d|response (super|run)|downshifter|revolution \d|winflo|quest \d|velocity nitro|deviate nitro|magnify nitro|fuelcell|propel|\b880\b|\b1080\b|\bpegasus"),
    ("zabaki", r"zabak|boot|stivel|ботин|сапог|puszabak|snow ?boot|ziemas apavi|winter shoe|chelsea|timberland 6|uggs?\b|pargajienu|hiking|trekking|gore tex boot"),
    ("sandales", r"sandal|slide|iesluc|cibas|flip ?flop|clog|crocs|tapoc|шлеп|сланц|mule\b|kroksi"),
    ("kurpes", r"kurpes|loafer|oxford|derby|brogue|mokasin|moccasin|balerin|ballerina|laivinas|espadril|туфл"),
    ("kedas", r""),  # every other shoe: sneakers, lifestyle and training shoes
]
WEAR_RULES = [
    ("pulksteni", r"pulkstenis|pulksteni|\bwatch(es)?\b|smartwatch|часы|armbanduhr"),
    ("rotaslietas", r"rotaslie|kaklarot|auskar|gredzen|aproce|rokassprad|piekari|necklace|earring|\bring\b|bracelet|pendant|jewel|украшен|серьг|кольц|браслет|schmuck"),
    ("brilles", r"brilles|sunglass|eyewear|очки|sonnenbrille"),
    ("jostas", r"\bsiksna\b|josta\b|jostas\b(?! soma)|\bbelt\b(?! ?bag|ed\b| shorts?| dress| skirt)|ремень|gürtel"),  # not "platas siksnas" (a dress's straps), "belt shorts"
    ("vela", r"^(?!.*(?:peld|swim|bikini|sport|running|base ?layer|termo|merino|\bsoma\b|\bbag\b|treninterp|\btights\b|legging|legingi|\bsocks?\b|\bzekes\b|\bpro dri|nike pro|brief ?lined|training|asics))"
             r".*(?:pidzam|pyjama|pajama|nightwear|naktskrekl|naktsterp|apaksvel|lingerie|\bstring[iua]\b|\bbiksites\b|brazilu stila|bokser|\bboxers?\b|\bbriefs?\b|\btrunks?\b|halat|bathrobe|ritasvark|krusturis|\bbralette\b)"),
    ("treninterpi", r"treninterp|sporta komplekt|tracksuit|track suit|спортивный костюм|jogging suit|2 piece set|piece set"),
    ("peldkostimi", r"peld(kostim|bikses|sorti)|swim|bikini|купальн|плавк|badeanzug"),
    ("zekes", r"zekes|sock|носк|socken"),
    ("cepures", r"cepure|beanie|\bcap\b|kepka|bucket hat|\bhat\b|panama|шапк|кепк|mütze|headband|galvas saite|balaclava"),
    ("cimdi", r"cimdi|glove|mitten|salle|scarf|perchatk|перчат|шарф|neck ?warmer|buff\b|gaiter"),
    ("legingi", r"legging|legingi|tights|леггинс|тайтс|velosipedist|bike short"),
    ("kleitas", r"kleita|dress|svark|skirt|плать|юбк|kombinezon|jumpsuit|playsuit"),
    ("tkrekli", r"\b[sl]s (crew|tee|top|t shirt|shirt)\b|short sleeve crew|\bss tee\b|short ?sleeve (top|t ?shirt|tee|shirt|polo|crew)|short sleeve$"),  # "SS CREW", "SHORT-SLEEVE TOP" are T-shirts
    ("jakas", r"jaka\b|jakas|jacket|parka|coat|metel|puffer|vestes?\b|vest\b|anorak|bomber|windbreaker|vejjak|softshell|gilet|kurtk|куртк|пальто|жилет|nuptse|virsjaka|zakete|blazer|bleizer"),
    ("sorti", r"\bshorts?\b(?! ?sleeve)|\bsorti\b|jorts|шорт"),
    ("dzinsi", r"dzinsi\b|dzinsa bikses|\bjeans\b|джинсы"),
    ("bikses", r"sweat ?pants|joggers?\b|\bpants?\b|bikses|trousers?|track ?pants|брюк|штан"),
    ("dzemperi", r"dzemper|hood|hoodie|sweat|kapuc|pullover|pulover|fleece|flisa|cardigan|kardigan|jacina|kofta|кофт|толстовк|свитер|худи|crewneck|1 4 zip|half zip|quarter zip|full zip|adijums|knit|\bcrew\b(?! sock)|crewneck"),
    ("tkrekli", r"^(?!.*\bbluz|.*\bblouse|.*\bkrekl|.*\bshirt)(?=.*\baugsa\b)"),  # Bestseller's "Augša" (a top), unless a blouse or shirt
    ("tkrekli", r"apakskrekl|sporta krekl|peldesanas krekl|rash ?guard|t ?krekl|t ?shirt|\btee\b|\btop\b|\btops\b|singlet|tank|topin|longsleeve|long sleeve|футбол|майк|jersey|krustur|sports bra|\bbra\b|polo"),
    ("krekli", r"krekls|krekli|shirt|блуз|рубаш|bluze|blouse|flannel|kreklkleita"),
    ("sorti", r"sorti|shorts?\b(?! ?sleeve)|jorts|шорт|bermud"),
    ("somas", r"\bsoma\b|somas|maisin|drawstr|gym ?sack|\b\d{1,3}l\b|rokassom|mugursom|backpack|\bbag\b|bags|tote|waist ?bag|duffel|рюкзак|сумк|rucksack|\bmaks\b|wallet|kosmetik"),
    ("dzinsi", r"dzins|jeans|denim|джинс"),
    ("bikses", r"bikses|trouser|pants|jogger|cargo|chino|брюк|штан|sweatpant|track pant|bottoms|\bpant\b"),
]
SPORT = re.compile(r"sport(?!s?wear casual)|skriesan|running|trening|trenin|training|futbol|football|basketbol|basketball|tenis|tennis|fitness|gym\b|yoga|joga|treninterp|tracksuit|dri ?fit|climacool|aeroready|heat ?gear|legging|legingi|sports bra|velo|cycling|trail|hiking|pargajien|outdoor|ski\b|slepos|snowboard|swim|peld|compression|tights|"
                   r"run\b|marathon|training shoe|cross ?fit|handbol|volejbol|volleyball|golf|badminton|squash|padel|hokej|hockey|boxing|boks")
SPORT_TYPES = {"futbols", "basketbols", "skriesana", "treninterpi", "legingi", "peldkostimi"}

TYPE_LABEL = {  # Latvian labels; the English page translates them
    "kedas": "Kedas", "skriesana": "Skriešanas apavi", "futbols": "Futbola apavi", "basketbols": "Basketbola apavi",
    "zabaki": "Zābaki", "sandales": "Sandales un čības", "kurpes": "Kurpes",
    "tkrekli": "T-krekli un topi", "krekli": "Krekli", "dzemperi": "Džemperi un hūdiji", "jakas": "Jakas un mēteļi",
    "dzinsi": "Džinsi", "bikses": "Bikses", "sorti": "Šorti", "legingi": "Legingi", "treninterpi": "Treniņtērpi",
    "kleitas": "Kleitas un svārki", "peldkostimi": "Peldkostīmi", "vela": "Apakšveļa un pidžamas", "zekes": "Zeķes", "cepures": "Cepures",
    "somas": "Somas un mugursomas", "cimdi": "Cimdi un šalles", "jostas": "Jostas", "brilles": "Saulesbrilles",
    "rotaslietas": "Rotaslietas", "pulksteni": "Pulksteņi", "citi": "Citi",
}
GROUPS = [  # how the filter shows them
    ("apavi", ["kedas", "skriesana", "futbols", "basketbols", "zabaki", "sandales", "kurpes"]),
    ("apgerbs", ["tkrekli", "krekli", "dzemperi", "jakas", "dzinsi", "bikses", "sorti", "legingi", "treninterpi", "kleitas", "peldkostimi", "vela"]),
    ("aksesuari", ["zekes", "cepures", "somas", "cimdi", "jostas", "brilles", "rotaslietas", "pulksteni", "citi"]),
]


BRAND_NOISE = re.compile(r"\btf s\b|\btfs\b|\btf's\b|sportland|mysport|sports ?direct|sportsdirect|intersport|sportisimo|https?|www|\blv\b|\bcom\b|\beu\b|"
                         r"tommy jeans|calvin klein jeans|ck jeans|levi s|jack jones|g star raw|jeans co|true religion")
SHOE_SIGNAL = re.compile(r"apavi|shoes?\b|sneaker|trainers?\b|boots?\b|zabak|kedas|sandal|iesluc|clog|crocs|loafer|kurpes|slides?\b|"
                         r"mules?\b|sniker|espadril|balerin|mokasin|tupele|\b1460\b|\b1461\b|chelsea|обув|кроссов|schuh")


SHOE_NAMES = re.compile(r"\bugg\b|saucony|\bhoka\b|birkenstock|crocs|dr martens|air jordan|\bzoom\b|sabrina \d|terrex (free|swift|ax|trail|agravic)|\bon cloud|cloudmonster|cloudsurfer|cloudrunner|\bnitro\b|birkenstock|arizona|boston clog|\b1954r\b|abzorb|mafate|"
                        r"\bbook \d|clifton|bondi|speedgoat|gel |\bair max|air force|dunk |jordan \d|samba|gazelle|campus|spezial|\bnmd|yeezy|old skool|"
                        r"chuck|\b(5|9)\d0\b|\b2002r\b|\b1906|\b327\b|\b574\b|suede classic|palermo|speedcat|\bxt 6|\bxt 4")


def shoe_sizes(sizes) -> bool:
    """Most sizes look like shoe sizes (EU 34-50, e.g. "42.5")."""
    nums = []
    for z in sizes or []:
        try:
            nums.append(float(str(z).replace(",", ".")))
        except ValueError:
            pass
    return len(nums) >= 3 and sum(34 <= n <= 50 for n in nums) >= 0.8 * len(list(sizes))


_NOUN = [("bikses", r"\b(?:sweat|track)?pants?\b|\btrousers?\b|\bjoggers?\b|\bbikses\b"), ("dzinsi", r"\bjeans\b|\bdzinsi\b"), ("sorti", r"\bshorts\b|\bsorti\b"), ("legingi", r"\bleggings?\b|\blegingi\b|\btights\b"),
         ("tkrekli", r"\bt ?shirts?\b|\btee\b|\bt ?krekls\b"), ("dzemperi", r"\bhoodie\b|\bsweatshirt\b|\bdzemperis\b"), ("jakas", r"\bjacket\b|\bjaka\b|\bcoat\b|\bparka\b|\bmetelis\b"),
         ("kleitas", r"\bdress\b|\bskirt\b|\bkleita\b|\bsvarki\b|\bskort\b|jumpsuit|kombinezon|playsuit"), ("", r"tracksuit|treninterp|\bset\b|komplekt|pyjama|pajama|pidzam|\bbriefs?\b|\bboxers?\b|apaksbiks|swim|peld|\bjosta\b|korigejos|bodij")]   # "" = words that keep the sorting as it was


def named(name: str, typ: str) -> str:
    """A product whose own name holds one garment word is that garment, whatever shelf a shop put it on ("... Cuffed Pants" listed among dresses)."""
    if typ in ("vela", "treninterpi", "peldkostimi") or typ == "legingi" and "short" in name.lower():
        return typ
    t = " " + _norm(name) + " "
    f = {k for k, rx in _NOUN if re.search(rx, t)}
    return f.pop() or typ if len(f) == 1 else typ


def type_and_style(cat: str, texts: list[str], sizes=None) -> tuple[str, str]:
    """("kedas", "casual") etc. from the broad category, the shops' titles/addresses and the sizes of one product."""
    t = BRAND_NOISE.sub(" ", " " + " ".join(_norm(x) for x in texts if x) + " ")
    if cat == "apparel" and (SHOE_SIGNAL.search(t) or SHOE_NAMES.search(t) or shoe_sizes(sizes)) and not re.search(r"\bsock|zekes|soma\b|bag\b|backpack", t):
        cat = "shoes"  # shoes the broad sorting left among "other" items
    if cat == "shoes":
        typ = next(k for k, rx in SHOE_RULES if not rx or re.search(rx, t))
    else:
        typ = next((k for k, rx in WEAR_RULES if re.search(rx, t)), None)
        if typ is None:
            typ = {"jeans": "dzinsi", "jacket": "jakas", "hoodie": "dzemperi"}.get(cat, "citi")
        elif cat == "jeans" and typ == "bikses":
            typ = "dzinsi"
        if cat == "jacket" and typ in ("dzemperi", "tkrekli", "bikses", "krekli"):
            typ = "jakas" if not re.search(r"hood|kapuc|fleece|flisa", t) else "dzemperi"
    # "sporta apavi" and Nike/adidas "Sportswear" are what Latvian shops call any sneaker or lifestyle piece: not a sign of sport
    ts = re.sub(r"sporta apavi|sports? shoes?|sportswear|sport style|sportstyle|sneakers?|brivaa? laika|sporta dzemper|sporta jaka|sporta krekl|sporta zekes|\bjordan sport\b", " ", t)
    if cat == "shoes":
        sporty = typ in SPORT_TYPES or re.search(r"training|trening|trenin|trail|hiking|pargajien|tenis|tennis|volejbol|volleyball|handbol|"
                                                  r"zales apavi|indoor|golf|fitness|gym\b|cross ?fit|walking|nuujas|skiing|slepos", ts)
    else:
        sporty = typ in SPORT_TYPES or SPORT.search(ts)
    style = "sport" if sporty else "casual"
    return typ, style


# Who it is for. Kids first ("Kids", "GS", "Bērnu"), then women / men; both or "unisex" -> unisex.
KIDS = re.compile(r"bernu|berniem|bernie|\bberni\b|zidain|mazul|\bkids?\b|\bjunior\b|\bjr\b|\bgs\b|\bps\b|\btd\b|toddler|\bbaby\b|youth|детск|kinder|"
                  r"big kid|little kid|zenu|meitenem|meitenu|puikam|zeniem|\bgirls?\b|\bboys?\b|\bteen")
WOMEN = re.compile(r"sievie[stm]\w*|sieviesu|\bwom[ae]n|\bwomens\b|\bwmns\b|\bwmn\b|ladies|damen|женск|\bher\b|\bfemale|\bdames\b")
MEN = re.compile(r"virie[stm]\w*|viriesu|\bmen\b|\bmens\b|\bman\b|herren|мужск|\bhis\b|\bmale\b|\bhomme\b")
ONLY_WOMEN = re.compile(r"kleita|\bdress\b|svark|skirt|sports? bra|\bbra\b|krustur|bikini|bodijs|\bbody\b|blouse|bluze|leggings? women")


def gender(texts, sizes=None, cat="") -> str:
    """"kids", "women", "men", "unisex" or "" from the shops' titles, addresses and category paths, and the sizes sold."""
    t = BRAND_NOISE.sub(" ", " " + " ".join(_norm(x) for x in texts if x) + " ")
    if KIDS.search(t):
        return "kids"
    w, m = bool(WOMEN.search(t)), bool(MEN.search(t))
    w = w or any(re.match(r"\s*w(?: s)?\s", _norm(x)) for x in texts if x)  # Ballzy: "W NIKE AIR MAX 95", "W's ..."
    m = m or any(re.match(r"\s*m(?: s)?\s", _norm(x)) for x in texts if x)  # Ballzy: "M J STAR GFX SS CREW"
    if not (w or m) and ONLY_WOMEN.search(t):
        w = True  # dresses, skirts, bras: women's items even when no shop says so
    nums = []
    for z in sizes or []:
        try:
            nums.append(float(str(z).replace(",", ".")))
        except ValueError:
            pass
    shoe = [n for n in nums if 15 <= n <= 50]
    if cat == "shoes" and len(shoe) >= 3 and not (w or m):
        if max(shoe) <= 36:
            return "kids"
        if min(shoe) <= 38 and max(shoe) >= 44:
            return "unisex"  # sold from small women's to large men's sizes
    if "unisex" in t or (w and m):
        return "unisex"
    return "women" if w else "men" if m else ""
