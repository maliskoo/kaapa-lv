"""English descriptions (s.Oliver, Armani, Pinko, Liu Jo, SELECTED) as short Latvian names:

    Slim-fit ribbed shirt with a turtleneck            -> Rievots krekls ar augstu apkakli, pieguļošs
    Medium shoulder bag Love Bag One Chevron           -> Pleca soma Love Bag One Chevron
    Wool blend coat with belt                          -> Vilnas maisījuma mētelis ar jostu

Not a translation of every word: it picks out what it is, one or two qualities, the cloth, one or two details and the model's own name.
None when the description does not say what it is."""
import re

# English noun -> (Latvian, gender and number). The one that stands last before «with / in / made of» is the thing itself
KIND = [(re.compile(r"(?<![\w-])(?:" + a + r")(?![\w-])", re.I), b, g) for a, b, g in (l.rsplit("|", 2) for l in r"""
(?:shirt|blouse)[- ]dress(?:es)?|krekla tipa kleita|fs
(?:sweatshirt|sweat) dress|sporta kleita|fs
slip dress|kleita ar lencītēm|fs
pinafore(?: dress)?|sarafāns|ms
(?:knit(?:ted)?|sweater|jumper) dress|adīta kleita|fs
dress(?:es)?|kleita|fs
skorts?|šortsvārki|mp
pencil skirt|zīmuļsvārki|mp
skirt|svārki|mp
jumpsuit|kombinezons|ms
(?:playsuit|romper)|kombinezons ar šortiem|ms
body ?suit|bodijs|ms
trouser suit|bikškostīms|ms
suit jacket|žakete|fs
(?:suit )?blazer|žakete|fs
waistcoat|veste|fs
(?:puffer|padded|down|quilted|outdoor|teddy|knit(?:ted)?|sweat)? ?(?:vest|gilet|bodywarmer)|veste|fs
(?:double-faced |wool )?(?:coat|caban|peacoat)|mētelis|ms
trench(?: ?coat)?|trenčs|ms
rain ?coat|lietusmētelis|ms
parka|parka|fs
puffer(?: jacket)?|pufīga jaka|fs
down jacket|dūnu jaka|fs
(?:bomber|blouson)(?: jacket)?|bomber jaka|fs
(?:denim|jeans) jacket|džinsa jaka|fs
biker jacket|biker jaka|fs
track ?(?:jacket|top)|sporta jaka|fs
sweat ?jacket|sporta jaka|fs
(?:windbreaker|anorak)|vējjaka|fs
(?:shirt jacket|shacket|overshirt)|virskrekls|ms
jacket|jaka|fs
cardigan|kardigans|ms
(?:hoodie|hoody|hooded sweatshirt|hooded sweater|hooded jumper)|džemperis ar kapuci|ms
(?:sweatshirt|sweat|troyer)|sporta džemperis|ms
(?:tank|knitted|knit) ?top|TOP|ms
(?:sweater|jumper|pullover|pullunder)|džemperis|ms
(?:polo(?: ?shirt| t-shirt| sweater| jumper)?)|polo krekls|ms
(?:long[- ]?sleeved? (?:t-?shirt|tee|top)|longsleeve)|T-krekls ar garām piedurknēm|ms
(?:t-?shirts?|tee|shirts? t)|T-krekls|ms
(?:tunic)|tunika|fs
(?:crop |camisole |cami |strap(?:py)? )?(?:top|camisole|singlet)|tops|ms
blouse|blūze|fs
(?:turtle ?neck|roll[- ]?neck)|džemperis ar augstu apkakli|ms
long[- ]sleeves?|T-krekls ar garām piedurknēm|ms
(?:night ?shirt|nightdress|nightgown)|naktskrekls|ms
shirts?|krekls|ms
jersey|krekls|ms
(?:swim(?:ming)? (?:shorts|trunks)|board ?shorts|swim boxers?)|peldšorti|mp
bermudas?(?: shorts)?|bermudu šorti|mp
cycling shorts|velošorti|mp
denim shorts|džinsa šorti|mp
shorts|šorti|mp
jeggings|legingi|mp
(?:leggings|tights)|legingi|mp
jeans|džinsi|mp
(?:joggers?|sweat ?pants|jogging (?:pants|bottoms|trousers)|track ?pants|tracksuit (?:pants|bottoms)|sweat trousers)|sporta bikses|fp
chinos?(?: trousers| pants)?|čino bikses|fp
cargo(?: trousers| pants)|kargo bikses|fp
culottes?(?: trousers| pants| jeans)?|culotte bikses|fp
(?:trousers?|pants?|slacks)|bikses|fp
tracksuit|treniņtērps|ms
(?:pyjama|pajama)s?(?: set)? (?:bottoms|trousers|pants)|pidžamas bikses|fp
(?:pyjama|pajama)s?(?: set)?|pidžama|fs
(?:loungewear set)|mājas apģērba komplekts|ms
suit|uzvalks|ms
socks|zeķes|fp
(?:sneaker|trainer) socks|īsās zeķes|fp
(?:boxer briefs|boxer shorts|boxers?|trunks)|bokseršorti|mp
(?:briefs?|panties|hipsters?|culotte briefs)|biksītes|fp
(?:thongs?|g-string|brazilian(?: briefs?)?)|stringu biksītes|fp
(?:sports bra)|sporta krūšturis|ms
(?:push-up bra|triangle bra|bra|bralette|bustier)|krūšturis|ms
(?:swimsuit|one-piece swimsuit|swim ?wear)|peldkostīms|ms
bikini (?:bottoms?|briefs)|bikini apakšdaļa|fs
bikini top|bikini augšdaļa|fs
bikini|bikini|ms
(?:scarf|stole|snood|loop scarf|neckerchief)|šalle|fs
(?:poncho)|pončo|ms
(?:cape)|apmetnis|ms
(?:kimono)|kimono|ms
(?:bucket hat)|panama|fs
(?:beanie|knit(?:ted)? hat|hat)|cepure|fs
(?:baseball cap|trucker cap|cap|visor)|cepure ar nagu|fs
(?:headband)|galvas lente|fs
(?:gloves|mittens)|cimdi|mp
(?:belt bag|bum ?bag|waist bag|fanny pack)|jostas soma|fs
(?:cross-?body(?: bag)?|shoulder bag|messenger bag|camera bag|hobo(?: bag)?|satchel(?: bag)?|baguette bag)|pleca soma|fs
(?:shopping bag|shopper(?: bag)?|tote(?: bag)?)|shopper soma|fs
(?:back ?pack)|mugursoma|fs
(?:hand ?bag|top-handle bag|bauletto|bowling bag)|rokassoma|fs
(?:travel bag|weekender|duffle?(?: bag)?|holdall|trolley)|ceļojuma soma|fs
(?:clutch(?: bag)?|pochette|mini bag)|somiņa|fs
(?:beauty case|toiletry bag|cosmetic bag|wash ?bag|make-?up bag)|kosmētikas somiņa|fs
(?:laptop bag|briefcase|document case)|datorsoma|fs
(?:phone case|pouch)|maciņš|ms
bag|soma|fs
(?:card ?holder|card case)|karšu maks|ms
(?:wallet|purse|coin purse)|maks|ms
(?:key ?ring|key ?chain|key holder|bag charm|charm)|atslēgu piekariņš|ms
belt|josta|fs
sunglasses|saulesbrilles|fp
(?:neck)?tie|kaklasaite|fs
bow tie|tauriņš|ms
watch|pulkstenis|ms
necklace|kaklarota|fs
bracelet|rokassprādze|fs
earrings?|auskari|mp
ring|gredzens|ms
(?:ankle boots?|booties?|chelsea boots?)|puszābaki|mp
(?:hiking boots?)|pārgājienu zābaki|mp
(?:rubber boots?|wellington boots?|wellies)|gumijas zābaki|mp
(?:cowboy boots?|texan boots?)|kovboju zābaki|mp
(?:snow boots?|winter boots?)|ziemas zābaki|mp
boots?|zābaki|mp
(?:high-top sneakers?)|augstie sporta apavi|mp
flat shoes?|zempapēžu kurpes|fp
(?:sneakers?|trainers?|running shoes|shoes)|sporta apavi|mp
(?:espadrilles?)|espadriļas|fp
(?:flip[- ]?flops?|slides?|sliders?|pool slides)|iešļūcenes|fp
sandals?|sandales|fp
(?:mules?|clogs?)|vaļējas kurpes|fp
(?:moccasins?)|mokasīni|mp
(?:loafers?)|loferi|mp
(?:slingbacks?|pumps?|court shoes|high heels|décolletés?|decollet[eé]s?)|augstpapēžu kurpes|fp
(?:ballet flats|ballerinas?|ballet pumps|flats)|balerīnas|fp
(?:boat shoes)|mokasīni|mp
(?:slippers?)|čības|fp
(?:toe separators?)|iešļūcenes ar pirksta siksniņu|fp
(?:passport holder)|pases maciņš|ms
(?:bedding(?: set)?)|gultasveļa|fs
(?:note case)|maks|ms
(?:lace-ups?(?: shoes)?|derbys?|brogues|oxfords)|kurpes ar šņorēm|fp
""".strip().splitlines())]
ADJ = [(re.compile(r"(?<![\w-])(?:" + a + r")(?![\w-])", re.I), b) for a, b in (l.rsplit("|", 1) for l in r"""
(?:rib(?:bed)?(?:[- ]knit(?:ted)?)?|finely ribbed|fine ribbed)|rievot
(?:striped|pinstriped?)|svītrain
(?:check(?:ed|ered)?|plaid|tartan|houndstooth)|rūtain
(?:floral)|ziedain
(?:quilted)|stepēt
(?:padded)|polsterēt
(?:pleated)|plisēt
(?:reversible)|divpusēj
(?:semi-transparent|semi-sheer|sheer|transparent)|puscaurspīdīg
(?:cable[- ]knit(?:ted)?|knit(?:ted)?|fine[- ]knit(?:ted)?|chunky knit|crochet(?:ed)?)|adīt
(?:midi|midi-length)|MIDI
(?:maxi|long|maxi-length)|gar
(?:mini|short|cropped|shortened)|īs
(?:sequin(?:n?ed)?)|VIZ
""".strip().splitlines())]
CLOTH = [(re.compile(r"(?<![\w-])(?:" + a + r")(?![\w])", re.I), b) for a, b in (l.rsplit("|", 1) for l in r"""
(?:faux|imitation|eco|vegan|fake)[- ]leather|mākslīgās ādas
leather[- ](?:look|effect|like)|mākslīgās ādas
(?:faux|imitation|eco)[- ]suede|mākslīgās zamšādas
suede[- ](?:look|effect|like)|mākslīgās zamšādas
(?:faux|eco|fake|imitation)[- ](?:fur|sheepskin|shearling)|mākslīgās kažokādas
fur[- ](?:look|effect)|mākslīgās kažokādas
wool[- ](?:look|effect|like)|
denim[- ](?:look|effect)|
(?:sheepskin|shearling)|aitādas
merino(?: wool)?|merino vilnas
(?:virgin |pure |new )*wool|vilnas
cashmere|kašmira
alpaca|alpakas vilnas
mohair|mohēras
silk|zīda
linen|lina
(?:nappa|calf|patent|nubuck|saffiano|pebbled|tumbled|grained)?[- ]?(?:leather|nubuck|cowhide)|ādas
suede|zamšādas
corduroy|velveta
velvet|samta
satin|satīna
jacquard|žakarda
tweed|tvīda
boucl[eé]|buklē
muslin|muslīna
chiffon|šifona
tulle|tilla
denim|džinsa
fleece|flīsa
viscose|viskozes
lyocell|liocela
modal|modāla
poplin|poplīna
(?:stretch |organic |pima |pure |supima |heavy |soft )*(?:stretch-)?cotton|kokvilnas
(?:nylon)|neilona
""".strip().splitlines())]
# details after «with»: words -> after «ar» (instrumental)
DET = [(re.compile(r"(?<![\w-])(?:" + a + r")(?![\w-])", re.I), b) for a, b in (l.rsplit("|", 1) for l in r"""
v-neck(?:line)?|V veida izgriezumu
(?:turtleneck|roll ?neck|polo neck|high neck|mock[- ]neck)|augstu apkakli
(?:stand-up collar|band collar|mandarin collar)|stāvapkakli
(?:half-zip|quarter-zip|1/2 zip|1/4 zip|troyer)|īsu rāvējslēdzēju
(?:hood|hooded)|kapuci
(?:sequins?|sequin(?:ned|ed)?)|vizuļiem
(?:lace)|mežģīnēm
(?:rhinestones?|gemstones?|crystals?|diamant[eé]s?)|kristāliņiem
(?:studs|studded)|kniedēm
(?:fringes?|fringed|tassels?)|bārkstīm
(?:ruffles?|ruffled|flounces?|frills?|volants?)|volāniem
(?:bow|bows)|banti
(?:glitter|lurex|glittery|glitter yarn)|spīdumu
(?:embroidery|embroidered|embroideries)|izšuvumu
(?:openwork|ajour|cut-?outs?)|ažūra rakstu
(?:all-over (?:print|pattern|artwork)|print(?:ed)?|prints|artwork|graphic|motif)|apdruku
(?:pattern(?:ed)?|texture pattern)|rakstu
(?:puff(?:ed)? sleeves?|balloon sleeves?)|kuplām piedurknēm
(?:batwing sleeves?|dolman sleeves?)|sikspārņa piedurknēm
(?:3/4[- ](?:length )?sleeves?|three-quarter sleeves?|half-sleeves?)|trīsceturtdaļu piedurknēm
(?:long sleeves?|long-sleeved?)|garām piedurknēm
(?:spaghetti straps|thin straps|straps)|lencītēm
(?:tie belt|belt|belted)|jostu
(?:pleats|pleated detail|pleat details?)|ielocēm
(?:slits?)|šķēlumu
(?:fixed turn-up|turn-ups?)|atlokiem
(?:jewel buttons?|decorative buttons?)|rotājošām pogām
(?:cargo pockets?)|sānu kabatām
(?:logo|monogram|lettering|eagle|eagles|label)|logotipu
""".strip().splitlines())]
CUTS = [(re.compile(r"(?<![\w-])(?:" + a + r")(?![\w-])", re.I), b) for a, b in (l.rsplit("|", 1) for l in r"""
skinny(?:[- ]fit)?|skinny
slim(?:[- ]fit)?|slim
(?:relaxed|loose|comfort)[- ]fit|loose
oversized?(?:[- ]fit)?|over
straight(?:[- ](?:leg|fit))?|straight
(?:extra[- ])?wide(?:[- ]leg)?|wide
(?:flared?(?:[- ](?:leg|fit))?|bootcut)|flared
tapered(?:[- ](?:leg|fit))?|taper
barrel(?:[- ](?:leg|fit))?|barrel
baggy(?:[- ]fit)?|baggy
balloon(?:[- ](?:leg|fit))|balloon
(?:high[- ](?:waist(?:ed)?|rise))|high
(?:low[- ](?:waist(?:ed)?|rise))|low
""".strip().splitlines())]
STOP = re.compile(r"\s(?:with|in|made|from|for|featuring|and|without|at|on|of|by|plus)\s|[,:|]", re.I)
END = {"ms": ("s", "š"), "fs": ("a", "a"), "mp": ("i", "i"), "fp": ("as", "as")}
COMMON = re.compile(r"^(?:T-?shirts?|T|V|V-?neck\S*|O|A|X|U|Plus|The|With|In|And|Of|For|I|II|III|French|Kent|Bermuda|Chelsea|Milano|Punto|Jogg|Fit|Slim|Regular|Loose|Relaxed|Oversized|Logo|Lurex|Oxford|Piqué|Pima|Breton|Norwegian|Christmas|Mid|High|Low|Leg|Rise|Straight|Wide|Flared|Tapered|Skinny|Resort|Comfort|Modern|Extra|Boxy|Lady|Man|Woman|PU|UV|Maxi|Mini|Midi|Size|Mix|Pattern|Elasticated|Structured|Textured|Soft|Cozy|Fitted|Unisex|New|Pack|Set|Basic|Essential|Classic|Winter|Colou?red|Print|Detail|Leather|JOGG|Series|Capsule|Collection)$", re.I)


def known(w):
    """A word of the descriptions themselves, not a model's name."""
    return bool(COMMON.match(w)) or any(rx.fullmatch(w) for L in (KIND, ADJ, CLOTH, DET, CUTS) for rx, *_ in L)


def adj(stem, g):
    if stem == "MIDI": return "midi"
    e = {"ms": "s", "fs": "a", "mp": "i", "fp": "as"}[g]
    if stem == "gar" and g == "ms": e = "š"
    return stem + e


def name(t):
    """(Latvian name without the cut, gender, cuts, kind) or None."""
    t = re.sub(r"[®™]", "", t).strip(); up = t.isupper()
    if up: t = t.lower()
    w = t.split()
    titled = len(w) > 1 and w[1][:1].isupper() and not any(x[:1].islower() and x not in ("with", "in", "and", "a", "an", "the", "of", "from", "for", "made", "on", "at", "to", "featuring") for x in w)
    own = ""
    t = re.sub(r"^(?:(?:two|three|four|five|six|\d+)[- ]?pack|pack of (?:\d+|two|three|four|five)|set of (?:\d+|two|three))(?: of)? +", "", t, flags=re.I)
    m = re.match(r"^([A-Z][\w-]+(?: [A-Z][\w-]+)?): +(.*)$", t)         # «John: Chino shorts»
    if m:
        if not COMMON.match(m.group(1).split()[0]): own = m.group(1)
        t = m.group(2) if not re.search(r"\bfit\b", m.group(1), re.I) else m.group(1) + " " + m.group(2)
    m = re.match(r"^([A-Z][a-z]+)(?: jeans)? */ *(.*)$", t, re.I)           # «Suri / Regular Fit / Mid Rise / Slim Leg»
    if m and not known(m.group(1)): own, t = m.group(1).capitalize(), "jeans " + m.group(2).replace("/", " ")
    if not own and not up and not titled:
        run = []; runs = []
        for i, x in enumerate(t.split()):
            y = x.strip(",.:")
            if y[:1].isupper() and not COMMON.match(y) or run and re.match(r"^\d+$", y): run.append((i, y))
            elif run and y == "Logo" : run.append((i, y))
            else:
                if run: runs.append(run)
                run = []
        if run: runs.append(run)
        runs = [r for r in runs if (r[0][0] > 0 or len(r) > 1) and not all(known(y) or y.isdigit() for _, y in r)]
        if runs and not own:
            r = max(runs, key=len); own = " ".join(y for _, y in r)
            keep = [x for i, x in enumerate(t.split()) if i not in {i for i, _ in r}]; t = " ".join(keep)
    s = STOP.search(" " + t + " "); head = (" " + t + " ")[:s.start()].strip() if s else t; tail = t[len(head):]
    best = None
    for rx, lv, g in KIND:
        if rx.pattern.endswith("(?:jersey)(?![\\w-])") and not re.fullmatch(r".*jersey", head, re.I): continue       # the cloth, unless nothing else is named
        for m in rx.finditer(head):
            k = (m.end(), m.end() - m.start())
            if best is None or k > best[0]: best = (k, lv, g, m)
    if not best:
        for rx, lv, g in KIND:
            m = rx.search(tail)
            if m and (best is None or m.start() < best[3].start()): best = ((0, 0), lv, g, m)
        if not best: return None
        head, tail = t, ""
    _, lv, g, m = best; kind_lv = lv
    if lv == "TOP": lv = "tops"
    rest = (head[:m.start()] + " " + head[m.end():]).strip() if head[m.start():m.end()] == m.group() else head
    full = rest + " " + tail
    q = []
    for rx, st in ADJ:
        x = rx.search(rest)
        if not x or st == "VIZ": continue
        if st in ("īs", "gar") and (re.search(r"\b(?:long|short)[- ]sleeve", rest, re.I) or lv in ("šorti", "bermudu šorti") or g == "mp" and "svārki" not in lv and st == "gar"): continue
        if st == "adīt" and lv in ("adīta kleita", "džemperis", "kardigans") and False: continue
        if any(st[:3] == z[:3] for z in q): continue
        q.append(st)
    cloth = ""
    for src in (rest, tail):
        for rx, c in CLOTH:
            x = rx.search(src)
            if not x: continue
            if src is tail and re.search(r"\b(?:with|lining|trim|details?|inserts?|collar|sole|logo)\b[^,]*$", tail[:x.start()], re.I): continue
            cloth = c
            if c and re.match(r"[- ](?:[\w-]+[- ])?(?:blend|mix)\b", src[x.end():], re.I): cloth += " maisījuma"
            break
        if cloth: break
    if cloth == "džinsa" and lv == "bikses": lv, g = "džinsi", "mp"
    if cloth == "džinsa" and "džins" in lv: cloth = ""
    if cloth.startswith("kokvilnas") and lv in ("T-krekls", "polo krekls", "biksītes", "zeķes", "bokseršorti", "stringu biksītes"): cloth = ""
    if cloth == "flīsa" and "sporta" in lv: cloth = ""
    d = []
    for rx, v in DET:
        x = rx.search(full)
        if not x: continue
        if v in ("kapuci",) and "kapuci" in lv or v == "garām piedurknēm" and ("piedurknēm" in lv or "T-krekls" not in lv) or v == "jostu" and ("josta" in lv or "soma" in lv) or v == "mežģīnēm" and "up" in full[x.end():x.end() + 3]: continue
        if v == "logotipu" and (d or len(q) + bool(cloth) > 1 or own): continue
        if v in ("rakstu", "apdruku") and any(z in ("rakstu", "apdruku", "ažūra rakstu") for z in d): continue
        d.append(v)
    cuts = [c for rx, c in CUTS if rx.search(full)]
    if "sleeveless" in full.lower() and lv not in ("veste", "tops"): d = d[:1]; less = " bez piedurknēm"
    else: less = ""
    parts = [adj(x, g) for x in q[:2]]
    if "T-krekls" in lv or not parts: pass
    out = " ".join(x for x in (*parts, cloth, lv) if x)
    if own and len(own) > 2 and not re.fullmatch(r"(?:EA7|Emporio|Armani|Emporio Armani|Pinko|Liu Jo|Exchange|Giorgio Armani)", own, re.I): out += " " + own; d = d[:1]
    d = d[:2]
    if d: out += (" ar " if " ar " not in " " + lv + " " else " un ") + " un ".join(d)
    return out[:1].upper() + out[1:] + less, g, cuts, lv


if __name__ == "__main__":
    import sys
    for l in sys.stdin: print(l.strip(), "->", name(l.strip()))
