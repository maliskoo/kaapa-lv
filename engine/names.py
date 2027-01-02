"""The name of a piece of clothing as people read it: «Gara kleita Marjorie», «Džinsi Power, šauri», «Puszābaki Jaime».

The catalogue keeps each product's working name (p["name"], used for matching). Shops write titles in very different ways, and some
of them are raw machine translations («Rain Vidukļa vidusdaļa Uzliesmojis fit Džinsi»). show(p) reads all the shops' titles of one
product and puts together: what it is, the model's name, and for trousers and the like the cut. Only for showing; matching never uses it.

    python3 engine/names.py 40 [shop]     40 random products: old name -> new name"""
import os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names_en

BEST = ("only", "onlyandsons", "veromoda", "jackjones")          # Latvian titles translated by a machine
MODIVO = ("modivo", "eapavi")
# ---- what it is: pattern in a Latvian title -> (words shown, gender and number: ms fs mp fp) -----------------------------------------
K = r"""
bikini augšdaļa|Bikini augšdaļa|fs
bikini apakšdaļa|Bikini apakšdaļa|fs
bikini komplekts|Bikini|ms
pidžamas bikses|Pidžamas bikses|fp
pidžamas krekls|Pidžamas krekls|ms
pidžamas šorti|Pidžamas šorti|mp
pidžama|Pidžama|fs
naktskrekls|Naktskrekls|ms
rītasvārki|Rītasvārki|mp
peldšorti|Peldšorti|mp
peldbikses|Peldbikses|fp
peldkostīms|Peldkostīms|ms
sporta krūšturis|Sporta krūšturis|ms
krūšturis|Krūšturis|ms
stringu biksītes|Stringu biksītes|fp
stringi|Stringu biksītes|fp
biksītes|Biksītes|fp
sporta apakšbikses|Sporta apakšbikses|fp
bokseršorti|Bokseršorti|mp
apakšbikses|Apakšbikses|fp
apakškrekls|Apakškrekls|ms
smalkas zeķbikses|Zeķbikses|fp
zeķu?bikses|Zeķbikses|fp
zeķes pēdiņas|Pēdiņas|fp
pēdiņas|Pēdiņas|fp
garās zeķes|Garās zeķes|fp
īsās zeķes|Īsās zeķes|fp
sporta zeķes|Sporta zeķes|fp
zeķes|Zeķes|fp
džemperis ar kapuci|Džemperis ar kapuci|ms
džemperis ar rāvējslēdzēju|Džemperis ar rāvējslēdzēju|ms
bez aizdares džemperis|Džemperis|ms
(?:sportisks|sportiska tipa|sporta) džemper(?:is|i)|Sporta džemperis|ms
trikotāžas džemperis|Adīts džemperis|ms
adīts džemperis|Adīts džemperis|ms
džemperis|Džemperis|ms
džemperi|Džemperis|ms
pulovers|Džemperis|ms
svīteris|Džemperis|ms
kardig[aā]ns|Kardigans|ms
adījums|Adīts džemperis|ms
džemperkleita|Adīta kleita|fs
apakškleita|Apakškleita|fs
peldmētelis|Peldmētelis|ms
halāts|Halāts|ms
mājas apģērbs|Mājas apģērbs|ms
termo(?:veļa|apģērbs)|Termoveļa|fs
termobikses|Termobikses|fp
termozeķes|Termozeķes|fp
treniņjaka|Treniņjaka|fs
treniņkrekls|Treniņkrekls|ms
kreklblūze|Blūze|fs
hibrīdjaka|Jaka|fs
virsjaka|Jaka|fs
virskrekls|Virskrekls|ms
kažoks|Kažoks|ms
šortsvārki|Šortsvārki|mp
apakšbikšu komplekts|Apakšbikses|fp
bokseršortu komplekts|Bokseršorti|mp
zeķu komplekts|Zeķes|fp
ķivercepure|Ķivercepure|fs
pirkstaiņi|Cimdi|mp
īsbikses|Šorti|mp
(?:viedtālruņa |telefona )?maciņš|Maciņš|ms
bikini|Bikini|ms
tunika|Tunika|fs
tērps|Tērps|ms
adīta jaka|Adīta jaka|fs
adīta veste|Adīta veste|fs
adīta kleita|Adīta kleita|fs
adīts topiņš|Adīts tops|ms
blūžkleita|Blūžkleita|fs
krekl(?:a )?kleita|Krekla tipa kleita|fs
kokteiļkleita|Kokteiļkleita|fs
vakarkleita|Vakarkleita|fs
vasaras kleita|Vasaras kleita|fs
ikdienas kleita|Ikdienas kleita|fs
pludmales kleita|Pludmales kleita|fs
džinsa kleita|Džinsa kleita|fs
kleita|Kleita|fs
džinsa svārki|Džinsa svārki|mp
plisēti svārki|Plisēti svārki|mp
zīmuļveida svārki|Zīmuļsvārki|mp
mini svārki|Īsi svārki|mp
midi svārki|Midi svārki|mp
maxi svārki|Gari svārki|mp
mini kleita|Īsa kleita|fs
midi kleita|Midi kleita|fs
maxi kleita|Gara kleita|fs
svārki|Svārki|mp
dūnu jaka|Dūnu jaka|fs
ziemas jaka|Ziemas jaka|fs
starpsezonu jaka|Starpsezonu jaka|fs
pārejas jaka|Starpsezonu jaka|fs
ādas imitācijas (?:jaka|bleizers)|Mākslīgās ādas jaka|fs
ādas imitācijas bikses|Mākslīgās ādas bikses|fp
ādas imitācijas svārki|Mākslīgās ādas svārki|mp
ādas imitācijas kleita|Mākslīgās ādas kleita|fs
ādas imitācijas šorti|Mākslīgās ādas šorti|mp
kažokādas imitācijas (?:jaka|kažoks)|Mākslīgās kažokādas jaka|fs
vēja ?jaka|Vējjaka|fs
lietus ?jaka|Lietusjaka|fs
lietusmētelis|Lietusmētelis|ms
slēpošanas jaka|Slēpošanas jaka|fs
(?:funkcionāla )?flīsa jaka|Flīsa jaka|fs
softshell jaka|Softshell jaka|fs
ādas jaka|Ādas jaka|fs
(?:mākslīgās ādas|eko ādas) jaka|Mākslīgās ādas jaka|fs
džinsa jaka|Džinsa jaka|fs
džinsu jaka|Džinsa jaka|fs
bumbvedēja jaka|Bomber jaka|fs
bomber jaka|Bomber jaka|fs
puffer jaka|Pufīga jaka|fs
āra jaka|Āra jaka|fs
sporti?(?:ska|a) jaka|Sporta jaka|fs
parka|Parka|fs
jaka|Jaka|fs
ziemas mētelis|Ziemas mētelis|ms
starpsezonu mētelis|Starpsezonu mētelis|ms
vilnas mētelis|Vilnas mētelis|ms
tren[čc][a-z]*|Trenčs|ms
mētelis|Mētelis|ms
bleizers|Žakete|fs
klasiska žakete|Žakete|fs
žakete|Žakete|fs
uzvalka veste|Uzvalka veste|fs
uzvalks|Uzvalks|ms
žilete|Veste|fs
sporti?sk[as] veste|Sporta veste|fs
dūnu veste|Dūnu veste|fs
veste|Veste|fs
treniņtērps|Treniņtērps|ms
kombinezons/bodijs|Bodijs|ms
bodijs-krekls|Bodijs|ms
bodijs|Bodijs|ms
kombinezons|Kombinezons|ms
t-krekls ar garām piedurknēm|T-krekls ar garām piedurknēm|ms
polo krekls|Polo krekls|ms
(?:performance|sporta|sportiska stila) krekls|Sporta krekls|ms
džinsa krekls|Džinsa krekls|ms
t-krekls|T-krekls|ms
t-krekli|T-krekls|ms
t ?krekls|T-krekls|ms
krekls|Krekls|ms
krekli|Krekls|ms
blūzes|Blūze|fs
blūze|Blūze|fs
sporta topiņš|Sporta tops|ms
topiņš|Tops|ms
tops|Tops|ms
sportbikses|Sporta bikses|fp
auduma bikses|Auduma bikses|fp
čino bikses|Čino bikses|fp
chino bikses|Čino bikses|fp
kargo bikses|Kargo bikses|fp
ādas bikses|Ādas bikses|fp
(?:mākslīgās ādas|eko ādas) bikses|Mākslīgās ādas bikses|fp
sporta bikses|Sporta bikses|fp
treniņbikses|Treniņbikses|fp
slēpošanas bikses|Slēpošanas bikses|fp
softshell bikses|Softshell bikses|fp
āra bikses|Āra bikses|fp
buktētas bikses|Bikses ar ielocēm|fp
klasiskas bikses|Klasiskas bikses|fp
džinsa bikses|Džinsi|mp
bikses|Bikses|fp
džinsa šorti|Džinsa šorti|mp
džinsi|Džinsi|mp
sporta šorti|Sporta šorti|mp
šorti|Šorti|mp
legingi|Legingi|mp
stulpiņi|Legingi|mp
treggings|Legingi|mp
komplekts|Komplekts|ms
cepure ar nagu|Cepure ar nagu|fs
naģene|Cepure ar nagu|fs
platmale|Platmale|fs
hūte|Platmale|fs
bērete|Berete|fs
berete|Berete|fs
panama|Panama|fs
ziemas cepure|Ziemas cepure|fs
cepures?|Cepure|fs
balaklava|Balaklava|fs
balanklava|Balaklava|fs
auduma matu lente|Galvas lente|fs
galvas lente|Galvas lente|fs
slēpošanas cimdi|Slēpošanas cimdi|mp
cimdi|Cimdi|mp
dūraiņi|Dūraiņi|mp
šalles un cepures komplekts|Cepure un šalle|fs
kakla šalle|Šalle|fs
šallīte|Šalle|fs
šalle|Šalle|fs
lakatiņš|Lakats|ms
lakats|Lakats|ms
jostas soma|Jostas soma|fs
somas un mugursomas|Soma|fs
mugursoma[s]?|Mugursoma|fs
pleca soma|Pleca soma|fs
ķivere|Ķivere|fs
brilles|Brilles|fp
crossbody soma|Pleca soma|fs
cross-body soma[s]?|Pleca soma|fs
"?shopper"? tipa soma|Shopper soma|fs
"?clutch"? stila somiņa|Kabatsomiņa|fs
portatīvā datora soma|Datorsoma|fs
ceļojum[ua] soma|Ceļojuma soma|fs
ceļojum[ua] somiņa|Ceļojuma somiņa|fs
brīvdienu soma|Ceļojuma soma|fs
pārnēsajamā soma|Pleca soma|fs
sporta soma|Sporta soma|fs
krūšu soma|Krūšu soma|fs
kosmētikas somiņa|Kosmētikas somiņa|fs
tualetes piederumu soma|Kosmētikas somiņa|fs
telefona somiņa|Telefona somiņa|fs
rokassomiņa|Rokassomiņa|fs
rokassoma|Rokassoma|fs
plecu soma|Pleca soma|fs
somiņa|Somiņa|fs
soma[s]?|Soma|fs
kabīnes koferis|Rokas bagāžas koferis|ms
vidējs koferis|Vidējs koferis|ms
liels koferis|Liels koferis|ms
koferis|Koferis|ms
naudas maks|Maks|ms
karšu maks|Karšu maks|ms
kredītkaršu turētājs|Karšu maks|ms
maks|Maks|ms
atslēgu piekariņš|Atslēgu piekariņš|ms
piekariņš|Piekariņš|ms
sporta josta|Sporta josta|fs
josta[s]?|Josta|fs
siksna|Josta|fs
saulesbrilles|Saulesbrilles|fp
analogais pulkstenis|Pulkstenis|ms
pulkstenis|Pulkstenis|ms
kaklasaite|Kaklasaite|fs
lietussargs|Lietussargs|ms
jātnieku (?:stila|tipa) (?:pus)?zābaki|Jātnieku stila zābaki|mp
sniega (?:zābaki|apavi)|Sniega zābaki|mp
gumijas zābaki|Gumijas zābaki|mp
velingtonas(?: zābaki)?|Gumijas zābaki|mp
čelsijas zābaki|Čelsijas zābaki|mp
čelsijas puszābaki|Čelsijas zābaki|mp
kovboju (?:apavi|zābaki|puszābaki)|Kovboju zābaki|mp
trapper stila apavi|Šņorzābaki|mp
klasiskie šņorzābaki|Šņorzābaki|mp
sienamie zābaki|Šņorzābaki|mp
šņorzābaki|Šņorzābaki|mp
ziemas zābaki|Ziemas zābaki|mp
garie zābaki|Garie zābaki|mp
īsie zābaki|Īsie zābaki|mp
klasiski zābaki|Zābaki|mp
potīšu zābaki|Puszābaki|mp
puszābaki|Puszābaki|mp
botforti|Botforti|mp
zābaki|Zābaki|mp
vaļējas augstpapēžu kurpes|Vaļējas augstpapēžu kurpes|fp
augstpapēžu kurpes|Augstpapēžu kurpes|fp
izejamās kurpes|Izejamās kurpes|fp
kurpes ar šņorēm|Kurpes ar šņorēm|fp
(?:vaļējas|atvērtas) kurpes|Vaļējas kurpes|fp
laiviņas|Laiviņas|fp
balerīnas(?: ar siksniņu)?|Balerīnas|fp
baletkurpes|Balerīnas|fp
mokasīni|Mokasīni|mp
loferi|Loferi|mp
lordsi|Loferi|mp
espadriļ[ij]as|Espadriļas|fp
espadrilles|Espadriļas|fp
siksniņsandales|Siksniņsandales|fp
sandales|Sandales|fp
čības uz pirksta|Iešļūcenes ar pirksta siksniņu|fp
iešļūcenes ar pirkstu atdalītāju|Iešļūcenes ar pirksta siksniņu|fp
iešļūcenes(?:/baseina apavi)?|Iešļūcenes|fp
gumijas čības|Gumijas čības|fp
mājas apavi|Čības|fp
čības|Čības|fp
skriešanas apavi|Skriešanas apavi|mp
pārgājienu apavi|Pārgājienu apavi|mp
futbola apavi|Futbola apavi|mp
basketbola apavi|Basketbola apavi|mp
volejbola apavi|Volejbola apavi|mp
tenisa apavi|Tenisa apavi|mp
(?:trenažieru )?zāles apavi|Treniņu apavi|mp
ūdens sporta veidu apavi|Ūdens apavi|mp
boksa apavi|Boksa apavi|mp
zīdaiņu apavi|Zīdaiņu apavi|mp
augstie brīvā laika apavi|Augstie sporta apavi|mp
zemie brīvā laika apavi|Sporta apavi|mp
brīvā laika apavi(?: bez aizdares)?|Sporta apavi|mp
sporta apavi(?: ar šņorēm)?|Sporta apavi|mp
snīkeri|Sporta apavi|mp
kedas|Kedas|fp
(?:un )?sliponi|Slip-on kedas|fp
tenisenes|Kedas|fp
īsi apavi|Kurpes|fp
kurpes|Kurpes|fp
apavi|Apavi|mp
"""
KINDS = []
for l in K.strip().splitlines():
    a, b, g = l.rsplit("|", 2)
    KINDS.append((re.compile(r"(?<![\w-])(?:" + a + r")(?![\w])", re.I), b, g))
PLAIN = {"Sporta apavi", "Apavi", "Kurpes", "Augstie sporta apavi"}      # says little beside a model's name: «Gazelle», not «Sporta apavi Gazelle»
# English words that already say what it is: then no Latvian word in front
EN = re.compile(r"\b(t-?shirts?|tee|shirt|hoodie|hoody|sweatshirt|sweater|jumper|pullover|cardigan|jacket|coat|parka|vest|gilet|blazer|dress|skirt|jeans|pants|trousers?|chinos?|shorts?|"
                r"leggings|tights|joggers?|bottoms?|tracksuit|jersey|polo|top|bra|bralette|bodysuit|jumpsuit|socks?|beanie|cap|hat|scarf|gloves|mittens|belt|bag|backpack|tote|wallet|"
                r"pouch|boots?|bootie|booties|shoes?|sneakers?|trainers|sandals?|slippers?|slides?|loafers?|pumps|flats?|mules?|clogs?|ballerinas?|sunglasses|briefs|boxers?|thong|swimsuit|bikini|"
                r"crewneck|crew|windbreaker|anorak|poncho|cape|bomber|blouse|tunic|headband|balaclava|suit|romper|kimono|holdall|duffle?|satchel|clutch|keyring|watch)\b", re.I)
COLOUR = (r"(?:tumši |gaiši |spilgti |koši )?(?:meln[sai]|balt[sai]|brūn[sai]|bēš[sai]?|pelēk[sai]|zil[sai]|zaļ[sai]?|zaļš|sarkan[sai]|rozā|violet[sai]|dzelten[sai]|oranž[sai]|zelt[sa]|zelta|"
          r"sudrab[sa]|sudraba|krēmkrāsas|krāsains|krāsaina|daudzkrāsains|bordo|tirkīza|haki|ekrī|écru|ecru|kamieļkrāsas)")
TAIL = re.compile(r"(?:\s+" + COLOUR + r")\s*$", re.I)
FIT_EN = {"skinny": "skinny", "slim": "slim", "super skinny": "skinny", "flared": "flared", "flare": "flared", "bootcut": "flared", "loose": "loose", "oversize": "over", "oversized": "over", "relaxed": "loose",
          "straight": "straight", "straight leg": "straight", "wide leg": "wide", "wide": "wide", "tapered": "taper", "baggy": "baggy", "barrel": "barrel", "mom": "mom", "regular": "", "comfortable": "", "comfort": "", "classic": "", "extra slim": "slim",
          "boxy": "boxy", "cropped": "", "modern": "", "basic": "", "tailored": "", "balloon": "balloon", "curvy": "", "curve": "", "a-line": "", "box": "", "pencil": "", "carrot": "taper", "cigarette": "slim", "girlfriend": "", "boyfriend": "loose", "dad": "loose"}
FITS = re.compile(r"\b(" + "|".join(sorted(map(re.escape, FIT_EN), key=len, reverse=True)) + r")\s+(?:fit|leg)\b|\b(oversized?)\b", re.I)
# the cut, after the name: (ms, fs, mp, fp), or one wording for all
CUT = {"skinny": ("šaurs", "šaura", "šauri", "šauras"), "slim": ("pieguļošs", "pieguļoša", "pieguļoši", "pieguļošas"), "loose": ("vaļīgs", "vaļīga", "vaļīgi", "vaļīgas"), "over": "oversize",
       "straight": ("taisns", "taisna", "taisni", "taisnas"), "wide": "platas staras", "flared": "paplatinātas staras", "taper": "sašaurinātas staras", "baggy": "baggy", "barrel": "barrel piegriezums", "mom": "mom piegriezums",
       "balloon": "balonveida", "high": "augsts viduklis", "low": "zems viduklis", "ankle": "līdz potītēm"}
GI = {"ms": 0, "fs": 1, "mp": 2, "fp": 3}
LEGS = {"Džinsi", "Bikses", "Auduma bikses", "Čino bikses", "Kargo bikses", "Klasiskas bikses", "Sporta bikses", "Šorti", "Džinsa šorti", "Legingi", "Bikses ar ielocēm", "Culotte bikses", "Bermudu šorti", "Ādas bikses", "Mākslīgās ādas bikses", "Treniņbikses"}
# ---- phrases of the machine translation (the Bestseller shops): what they meant ------------------------------------------------------------
B = r"""
vidukļa vidusdaļa|
vidējais kāpums|
vidējs kāpums|
vidējais viduklis|
augsts viduklis|@high
augstceltne|@high
augsts kāpums|@high
zems kāpums|@low
zems viduklis|@low
regulāra piemērotība|
regulārs fit|
izdilis fit|@skinny
super izdilis|@skinny
slim fit|@slim
šaurs fit|@slim
plaša kāju piegulšana|@wide
plata kāju piegulšana|@wide
ar platām kājām|@wide
uzliesmojis fit|@flared
uzliesmojoši pieguļoši|@flared
taisni piemērots|@straight
taisns fit|@straight
relaksēta piemērotība|@loose
relaksēts fit|@loose
relaksēti pieguļoši|@loose
brīvs fit|@loose
plašs fit|@loose
vaļīgs fit|@loose
plati pieguļoši|@loose
bagijs fit|@baggy
mucai piemērots|@barrel
konusveida ietilpināšana|@taper
konusveida piegriezums|@taper
balons fit|@balloon
balonu fit|@balloon
potītes garums|@ankle
mamma fit|@mom
burkānu fit|@taper
cigaretes? fit|@slim
garā kleita|#Gara kleita/fs
īsa kleita|#Īsa kleita/fs
mini kleita|#Īsa kleita/fs
midi kleita|#Midi kleita/fs
garie svārki|#Gari svārki/mp
maxi svārki|#Gari svārki/mp
īsie svārki|#Īsi svārki/mp
mini svārki|#Īsi svārki/mp
midi svārki|#Midi svārki/mp
taisni svārki|#Taisni svārki/mp
trikotāžas pulovers|#Adīts džemperis/ms
trikotāžas tops|#Adīts tops/ms
trikotāžas kleita|#Adīta kleita/fs
trikotāžas veste|#Adīta veste/fs
trikotāžas kardigāns?|#Adīta jaka/fs
trikotāžas bikses|#Adītas bikses/fp
adīt kardigānu|#Adīta jaka/fs
adīt vidukli|#Adīta veste/fs
adīts polo|#Adīts polo krekls/ms
kardigāns?|#Adīta jaka/fs
sporta krekl[si]|#Sporta džemperis/ms
kūrorta krekls|#Vasaras krekls/ms
t-kr[ae]kls ar gar(?:om pīdurknem|ām piedurknēm)|#T-krekls ar garām piedurknēm/ms
long sleeve|#T-krekls ar garām piedurknēm/ms
drukāšana aizmugurē|@back
apdruka aizmugurē|@back
aizmugurē|
augša|#Tops/ms
tranšejas mētelis|#Trenčs/ms
trenča mētelis|#Trenčs/ms
sintētiskās kažokādas jaka|#Mākslīgās kažokādas jaka/fs
sintētiskās kažokādas mētelis|#Mākslīgās kažokādas mētelis/ms
viegla jaka|#Viegla jaka/fs
kapuce|#Džemperis ar kapuci/ms
palazzo bikses|#Palazzo bikses/fp
pielāgotas bikses|#Klasiskas bikses/fp
sneaker|#Sporta apavi/mp
sneakers|#Sporta apavi/mp
strukturēts|
veļa|@linen
dnm|
džinss (?:midi |īsie |garie )?svārki|#Džinsa svārki/mp
džinss|
\d-pakojumu stumbriem|#Bokseršorti/mp
stumbriem|#Bokseršorti/mp
\d-pakojumu boks\w+ (?:biksītes|šorti)|#Bokseršorti/mp
\d-pakojumu zeķes|#Zeķes/fp
\d-pakojumu|
pasniedzējiem|#Sporta apavi/mp
papēži|#Augstpapēžu kurpes/fp
skrējēji|#Sporta bikses/fp
(?:garie jāņi)|#Termobikses/fp
ballītes augšdaļa|#Svētku tops/ms
ballītes kleita|#Svētku kleita/fs
(?:tvertnes|caurules|kamzoles|tunikas|asimetriska|džempera|treniņu) augšdaļa|#Tops/ms
augšdaļa|#Tops/ms
tank-?top|#Tops/ms
uz augšu|#Tops/ms
adīts tops|#Adīts tops/ms
peplum tops|#Tops/ms
smoka tops|#Tops/ms
treniņu tops|#Sporta tops/ms
velveta īsie svārki|#Īsi velveta svārki/mp
velveta bikses|#Velveta bikses/fp
paplatinātas velveta bikses|#Velveta bikses/fp
corduroy bikses|#Velveta bikses/fp
corduroy|@cord
trikotāžas jaka|#Adīta jaka/fs
trikotāžas krekls|#Adīts krekls/ms
rotaļu jaka|#Kombinezons/ms
rotaļu tērps|#Kombinezons/ms
jumpsuit|#Kombinezons/ms
garās līnijas ietilpināšana|
kastes ietilpināšana|
taisns konusveida stiprinājums|@taper
pielāgots viduklis|#Veste/fs
tranšejas viduklis|#Trenčs/ms
\w* ?bumbvedējs|#Bomber jaka/fs
biker jaka|#Ādas jaka/fs
(?:puffer |otw |mon )?gilet|#Veste/fs
žiletes|#Veste/fs
vestes|#Veste/fs
puffer jaka|#Pufīga jaka/fs
club puffer|#Pufīga jaka/fs
vilnas žilete|#Vilnas veste/fs
polo kakls|#Polo krekls/ms
adīt polo kreklu|#Adīts polo krekls/ms
polo|#Polo krekls/ms
overshirt|#Virskrekls/ms
shacket|#Virskrekls/ms
rāvējslēdzēja kapuce|#Džemperis ar kapuci un rāvējslēdzēju/ms
hoodie|#Džemperis ar kapuci/ms
sweatshirts?|#Sporta džemperis/ms
sviedru kardigāns?|#Sporta jaka/fs
sviedru šorti|#Sporta šorti/mp
bermudu šorti|#Bermudu šorti/mp
paperbag šorti|#Šorti/mp
peldēšanas šorti|#Peldšorti/mp
ikdienas šorti|#Šorti/mp
velosipēdu šorti|#Velošorti/mp
kravas bikses|#Kargo bikses/fp
atpūtas bikses|#Sporta bikses/fp
atpūtas apģērbu komplekts|#Mājas apģērba komplekts/ms
2 detaļu komplekts|#Komplekts/ms
nakts komplekts|#Pidžama/fs
skorts?|#Šortsvārki/mp
tunika|#Tunika/fs
lietus pončo|#Lietus pončo/ms
pončo|#Pončo/ms
cape|#Apmetnis/ms
anoraks|#Anoraks/ms
pārejas jaka|#Starpsezonu jaka/fs
čaulas jaka|#Ūdensizturīga jaka/fs
lietderības jaka|#Jaka/fs
poliuretāna jaka|#Mākslīgās ādas jaka/fs
pu jaka|#Mākslīgās ādas jaka/fs
sintētisk[āa]s? zamšādas jaka|#Mākslīgās zamšādas jaka/fs
sintētiskās ādas jaka|#Mākslīgās ādas jaka/fs
zamšādas jaka|#Zamšādas jaka/fs
hibrīda jaka|#Jaka/fs
(?:cieši pieguļošs )?v-kakls|
cieši pieguļošs|@slim
īpaši augsts viduklis|@high
regulāra jostasvieta|
regulār[ia]s? pieguļoš[ia]s?|
relaksētas|@loose
brīvi pieguļoš[ias]+|@loose
taisni pieguļoši|@straight
konusveida pieguļoši|@taper
bagijs der džinsiem|#Džinsi/mp@baggy
mucai piemēroti|@barrel
negabarīta fit|@over
(?:slim fit )?atbilstu|#Uzvalks/ms
hood w\. stīgu regulēšana|
w\. stīgu regulēšana|
izkliedes apkakle|
augsta stand up apkakle|
vienkrāsains|
vienkāršs|
melanža|
apdrukāts|@print
svītrains|@stripe
rūtains|@check
atkārtojošs raksts|@print
krāsu bloki|
logotips|
emblēma|
mežizstrādes|
poplīna krekls|#Krekls/ms
poplīna|
plus size|@plus
only petite|@petite
only tall|@tall
ziemassvētku|
apakšveļas un zeķu dāvanu kaste|#Apakšveļas un zeķu komplekts/ms
cepuru un cimdu dāvanu kaste|#Cepure un cimdi/mp
citi piederumi|
cauruļu šalle|#Kakla sildītājs/ms
kapris|#Kapri bikses/fp
hipsteri|#Biksītes/fp
singlet|#Tops/ms
bikini tops|#Bikini augšdaļa/fs
kleitas krekls|#Krekls/ms
apakšveļa|#Apakšveļa/fs
balaclava|#Balaklava/fs
beanie|#Cepure/fs
flip flops|#Iešļūcenes/fp
round toe sneaker|#Sporta apavi/mp
round toe sandal|#Sandales/fp
mājas čības|#Čības/fp
trikotāžas|
apgriezts fit|
culotte bikses|#Culotte bikses/fp
culotte|#Culotte bikses/fp
puffer mētelis|#Pufīgs mētelis/ms
puffer|
"""
PH = []
for l in B.strip().splitlines():
    a, b = l.split("|", 1) if "#" not in l else (l[:l.rindex("|#")], l[l.rindex("|#") + 1:])
    PH.append((re.compile(r"(?<!\w)(?:" + a + r")(?!\w)", re.I), b))
PH.sort(key=lambda x: -len(x[0].pattern))
WHO = re.compile(r"\b(sieviešu|vīriešu|bērnu|meiteņu|zēnu|jauniešu|unisex|boys|girls|mens?['’`]?s?|womens?['’`]?s?|kids?['’`]?s?|junior|youth|toddlers?|jnr|noos|wmns|wns?['’`]s)\b(?![-’'])", re.I)
CODE = re.compile(r"^(?:(?=\S*\d\S*\d)[A-Z0-9]+(?:[-_/.][A-Z0-9()]+)+|[A-Z]{0,6}\d{5,}[A-Z0-9]*|(?=(?:[A-Z]*\d){2})(?=[A-Z0-9]*[A-Z])[A-Z0-9]{5,})$", re.I)
NOTCODE = re.compile(r"^(?:GT-?\d{4}|GEL-?\S+|XT-?\d|P-?\d{4}|RS-?\w{1,3}|ZX-?\d+|SL-?\d{2}|MT-?\d+|MR-?\d+|KD\d+|MB[.]?\d+|GEN-?\d+|\d{1,3}[a-z]{1,2}|\d+-(?:stripes?|pack|gab)|[a-z]+[-_]\d{1,2}|3/4|\d+/\d+|20\d\d|19\d\d[a-z]?|\d{3,4}[a-z]?v?\d?|\d+-in-\d+|\d+[.,]\d+[a-z]*|\d+-[a-z]{4,})$|^(?-i:[A-Za-z][a-z]+\d{1,2})$", re.I)
# the letters some makers put in front of a model's name: ONLPower, VMBUMPY, JJIchris. Strong ones may go even from a word in capitals
STRONG = {"only & sons": "OSJ ONS", "only": "ONL KOG KMG OLM JDY CAR MMD", "jdy": "JDY", "vero moda": "VM CUR", "selected": "SLF SLH SLM SLW", "mama.licious": "VMM ML", "jack & jones": "JAC(?!K) JPRC JPST JPR JOR JCO JWH JJX JJ", "jjxx": "JX",
          "noisy may": "NM", "pieces": "PC LP PK", "name it": "NMF NMM NKF NKM NBF NBM NLF NLM", "freequent": "FQ", "y.a.s": "YAS", "object": "OBJ", "topshop": "TS", "ichi": "IH", "b.young": "BY"}
SOFT = {"vila": "VI", "kaffe": "KA KC", "cream": "CR", "fransa": "FR", "ichi": "IH IX", "b.young": "BY", "kaffe curve": "KC", "mos mosh": "MM", "saint tropez": "", "culture": "CU", "part two": ""}
VOWEL = re.compile(r"[aeiouy]", re.I)


def fold(s): return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))


def word(w):
    """One word of a model's name: HAILSEY -> Hailsey; GTX, II, 2.0, LA stay."""
    if not w.isupper() or len(w) <= 3 or re.search(r"\d", w) or not VOWEL.search(w): return w
    return "-".join(x.capitalize() for x in w.split("-"))


def low(s): return s if s.startswith("T-") else s[:1].lower() + s[1:]


def words(s): return " ".join(word(w) for w in re.sub(r"(?<=[a-z])-(?=[A-Z]{3})", " ", s).split())


def model(s, brand=""):
    s = s.strip(" '’`\"|,.-"); b = brand.lower()
    for x in STRONG.get(b, "").split():
        m = re.match(x + r"(?=[A-Za-z]{3})", s, re.I); x = re.sub(r"\(.*", "", x)
        if m and (s[:len(x)].isupper() or s[len(x)].isupper() or s[1:].split()[0].islower()) and not (x == "CAR" and not s.startswith("CAR")) and not (x == "TS" and s[2:3] in "aeiouyAEIOUY" and not s[2:3].isupper()):
            r = s[len(x):]; up = s.split()[0].isupper()
            if b == "jack & jones" and x == "JJ" and re.match(r"E(?:[AEIOUY]|[A-Z][a-z]|(?!(.)\1)[A-Z]{6})", r): r = r[1:]
            if up: a, _, z = r.partition(" "); r = a.capitalize() + (" " + z if z else "")
            s = r[:1].upper() + r[1:]; break
    else:
        for x in SOFT.get(b, "").split():
            if re.match(x + r"[A-Z]?[a-z]{3}", s): s = s[len(x):]; s = s[:1].upper() + s[1:]; break
    if b == "jack & jones":
        s = re.sub(r"\bJJ[A-Z]\w+", "", s).strip(); m = re.match(r"I([A-Za-z][a-z]{2,})\b(.*)", s)
        if m and (len(m.group(1)) > 3 or m.group(1).lower() in ("tim", "ted", "rex", "ron")): s = m.group(1).capitalize() + m.group(2)
    if b == "vero moda": s = re.sub(r"^(?:C(?=[bcdfgjkmnpqstvwxz][a-z])|C(?=[BCDFGJKMNPQSTVWXZ][A-Z])|A[Ww](?=[A-Za-z]{3}))", "", s); s = s[:1].upper() + s[1:]
    return words(s)


ALIAS = {"only": ["ONLY PLAY", "Only Play", "ONLY GIRLS", "ONLY KIDS", "ONLY Carmakoma"], "g-star raw": ["G-Star Raw", "G-Star"], "tommy hilfiger": ["Tommy Jeans", "Tommy Hilfiger"], "ralph lauren": ["Polo Ralph Lauren", "Lauren Ralph Lauren", "Polo", "Lauren"], "michael kors": ["MICHAEL Michael Kors", "Michael Kors", "Michael"],
         "lasocki kids": ["Lasocki"], "levi's": ["Levi’s", "Levi's®", "Levis"], "max mara": ["Weekend Max Mara", "Max Mara Leisure", "Weekend"], "boss": ["Hugo Boss", "BOSS Orange", "BOSS Green", "BOSS Black"], "hugo": ["HUGO Blue", "HUGO Red"],
         "ea7 emporio armani": ["EA7"], "guess": ["GUESS Jeans", "Marciano Guess", "Marciano"], "calvin klein": ["Calvin Klein Jeans", "CK Jeans", "CK"], "karl lagerfeld": ["Karl Lagerfeld Jeans"], "the north face": ["TNF"]}


def strip_brand(t, brand):
    """The title without the brand and the lines of it («Calvin Klein Jeans», «Polo Ralph Lauren», «adidas Originals»)."""
    for b in (*ALIAS.get(brand.lower(), ()), brand, brand.replace(" & ", "&"), brand.replace("&", "and"), brand.replace(".", ""), fold(brand)):
        if b: t = re.sub(r"(?<![\w-])" + re.escape(b) + r"(?!-)(?:\s+(?:jeans|underwear|performance|originals|sportswear|kids|junior|girls|swimwear|outlet|men|woman|eve|black label|carmakoma|curve|plus|tall|petite|maternity|golf|tailored|mini))*(?!\w)", " ", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip(" -,|")


def kind_of(t):
    """(words, gender, title without them) of the longest kind named in a Latvian title, the earliest line of K wins."""
    for rx, show_, g in KINDS:
        m = rx.search(t)
        if m: return show_, g, (t[:m.start()] + " " + t[m.end():]).strip()
    return None, None, t


def clean(rest, caps=False):
    """What is left of a title without codes, colours and cuts: (model words, cut)."""
    cut = None; m = FITS.search(rest)
    if m: cut = FIT_EN[(m.group(1) or "over" + m.group(2)[4:]).lower()] or None; rest = FITS.sub(" ", rest)
    rest = WHO.sub(" ", rest); rest = re.sub(r"\s+", " ", rest).strip(" -,|()"); 
    while True:
        n = TAIL.sub("", " " + rest).strip()
        if n == rest: break
        rest = n
    w = rest.split()
    for i, x in enumerate(w):
        x = x.strip(",()")
        if CODE.match(x) and not NOTCODE.match(x) or caps and i + 1 < len(w) and len(x) > 4 and x.isupper() and x.isalpha() and CODE.match(w[i + 1]) and w[i + 1].isupper():
            return " ".join(w[:i]).strip(" -,|"), cut, x
    return " ".join(w).strip(" -,|"), cut, ""


LOW = re.compile(r"^(?!adi[a-z0-9]{3}|ultraboost|terrex)[(]?(?:[a-zāčēģīķļņšūž][\w.)/–-]*|\d+(?:-pāri|-pack)?|,|&)[,)]?$")


def phrase(t):
    """«Auduma bikses Bree», «krūšturis ar stīpiņu Lush»: the first word and the small letters after it say what it is; the rest is the model."""
    w = t.split(); n = 1
    while n < len(w) and LOW.match(w[n]) and not w[n][0].isdigit(): n += 1
    return " ".join(w[:n]), " ".join(w[n:])


def tidy_kind(ph):
    """The kind in our own words: a known one is normalised, a longer phrase keeps its adjectives."""
    ph = WHO.sub("", ph); ph = re.sub(r"\s+", " ", ph).strip(" ,-")
    for rx, show_, g in KINDS:
        m = rx.search(ph)
        if not m: continue
        if len(ph) - len(m.group()) < 3: return show_, g
        a, b = ph[:m.start()].strip(), ph[m.end():].strip()
        if b and not re.match(r"(ar|bez|no|skriešanai|pārgājieniem|soļošanai|treniņiem|vispārējiem)\b", b): b = ""
        if a and re.search(r"\d", a): a = ""
        r = " ".join(x for x in (a, low(show_) if a else show_, b) if x)
        return r[:1].upper() + r[1:], g
    return None, None


def from_phrase(t, brand):
    t = strip_brand(t, brand); ph, rest = phrase(t); k, g = tidy_kind(ph)
    if not k:                                                    # the kind does not stand first: «Softride Enzo 5 skriešanas apavi»
        k, g, rest = kind_of(t)
    m, cut, code = clean(rest, True); m = re.sub(r"^(?:\d+ ?(?:pāri|gab\.?|pack)|[(].*)$", "", m).strip()
    return k, g, model(m, brand), [cut] if cut else [], code


def from_stockmann(t, brand):
    """«Stretch Cotton adīts džemperis ar īsām piedurknēm»: capitals first, then the thing itself in small letters."""
    t = strip_brand(t, brand); w = t.split(); n = len(w)
    while n and LOW.match(w[n - 1]) or n and w[n - 1].lower() == "t-krekls": n -= 1
    k, g = tidy_kind(" ".join(w[n:]))
    if not k: k, g, rest = kind_of(t)
    else: rest = " ".join(w[:n])
    m, cut, code = clean(rest); return k, g, model(m, brand), [cut] if cut else [], code


def from_sport(t, brand):
    """«NIKE COURT VISION LOW SHOES brīvā laika apavi»: only what it is; the English name is good already."""
    k, g, _ = kind_of(strip_brand(t, brand)); return k, g, "", [], ""


def from_aboutyou(t, brand):
    q = re.search(r"(?<=\s)['‘](.+?)['’]\s*$", t); head = t[:q.start()] if q else t
    k, g, rest = kind_of(strip_brand(head, brand)); cut = []
    for rx, c in ((r"platas staras", "wide"), (r"plati gali|paplatināti gali", "flared"), (r"pakapēniski sašaurināts", "taper"), (r"vaļīgs piegriezums|komforta piegriezums", "loose"), (r"šaurs", "skinny"), (r"piegulošs|slim fit", "slim"), (r"baggy", "baggy"), (r"barrel", "barrel"), (r"oversize", "over")):
        if re.search(rx, rest, re.I): cut = [c]; break
    m = ""
    if q:
        m = q.group(1).split("|")[0]; m = strip_brand(m, brand); m, _, code = clean(m); m = model(m, brand)
    return k, g, m, cut, ""


def from_best(t, brand):
    cut, kind, g = [], None, None
    wash = re.search(r"\b(BAGGY|WIDE|LOOSE|FLARED|BARREL|STRAIGHT|SKINNY|BOOTCUT|MOM|SL-STR|TAPERED)\b.*\bDNM\b", t)      # «Tokyo WIDE RH HW JEANS R6054 DNM NOOS»
    if wash:
        c = {"WIDE": "wide", "LOOSE": "loose", "FLARED": "flared", "BOOTCUT": "flared", "SL-STR": "straight", "TAPERED": "taper"}.get(wash.group(1), wash.group(1).lower())
        return "Džinsi", "mp", model(re.sub(r"\s.*", "", t[:wash.start()].strip()), brand), [c] + (["high"] if " HW" in t else []), ""
    t = re.sub(r"\bMINI\b", " ", WHO.sub(" ", t))
    for rx, v in PH:
        m = rx.search(t)
        if not m: continue
        t = t[:m.start()] + " | " + t[m.end():]
        if v.startswith("#"):
            a, _, c = v[1:].partition("@"); a, b = a.rsplit("/", 1)
            if kind is None: kind, g = a, b
            if c: cut.append(c)
        elif v.startswith("@"): cut.append(v[1:])
    if kind is None or kind_of(t)[0] and kind in ("Tops",):
        k, g2, t2 = kind_of(t)
        if k: kind, g, t = k, g2, t2
    elif kind_of(t)[0] and kind == "Džemperis ar kapuci": t = kind_of(t)[2]
    m = re.sub(r"\s+", " ", t.split("|")[0]).strip(); m, c2, _ = clean(m)
    if c2: cut.append(c2)
    m = re.sub(r"\b(JJORIGINAL|JJBASIC|JJI\w+|SBD|AT|SN|CJ|GE|AM|MF|SQ|RA|CB|AKM|IG|NA|PCW)\b.*$", "", m).strip()
    w = m.split()
    if kind and len(w) > 1 and re.search(r"[āčēģīķļņšūž]", w[-1].lower()) and " " not in kind: kind, m = w[-1].capitalize() + " " + low(kind), " ".join(w[:-1])     # «Althea Stepēta jaka»
    return kind, g, model(m, brand), cut, ""


def sentence(s):
    """An English or Latvian description in ordinary letters: «MOCK-NECK T-SHIRT» -> «Mock-neck T-shirt»."""
    s = s.strip()
    if s.isupper(): s = s.lower()
    s = re.sub(r"\bt-?shirt", "T-shirt", s, flags=re.I); s = re.sub(r"\b([vou])-neck\b", lambda m: m.group(1).upper() + "-neck", s, flags=re.I)
    return s[:1].upper() + s[1:]


def details(kind, g, cut, back=False):
    out = []
    if kind in LEGS or g in ("mp", "fp") and kind and "Svārki" not in kind and kind.split()[-1] in ("bikses", "šorti", "džinsi"):
        for c in cut:
            v = CUT.get(c)
            if not v: continue
            v = v if isinstance(v, str) else v[GI[g]]
            if v not in out: out.append(v)
    elif "over" in cut: out.append("oversize")
    for c, v in (("print", "ar apdruku"), ("linen", "lins"), ("cord", "velvets"), ("stripe", "svītrains"), ("check", "rūtains")):
        if c in cut and not ("back" in cut and c == "print"): out.append({"stripe": ("svītrains", "svītraina", "svītraini", "svītrainas"), "check": ("rūtains", "rūtaina", "rūtaini", "rūtainas")}[c][GI[g]] if c in ("stripe", "check") and g else v)
    if "high" in cut and g == "mp" and kind and "svārki" in kind.lower(): out.append("augsts viduklis")
    if "back" in cut: out.append("ar apdruku mugurpusē")
    return out[:2]


SUB = {"tkrekli": ("T-krekls", "ms"), "jakas": ("Jaka", "fs"), "kleitas": ("Kleita", "fs"), "zabaki": ("Zābaki", "mp"), "dzemperi": ("Džemperis", "ms"), "bikses": ("Bikses", "fp"), "somas": ("Soma", "fs"), "dzinsi": ("Džinsi", "mp"), "krekli": ("Krekls", "ms"),
       "sandales": ("Sandales", "fp"), "sorti": ("Šorti", "mp"), "cepures": ("Cepure", "fs"), "zekes": ("Zeķes", "fp"), "jostas": ("Josta", "fs"), "cimdi": ("Cimdi", "mp"), "treninterpi": ("Treniņtērps", "ms"), "legingi": ("Legingi", "mp"), "peldkostimi": ("Peldkostīms", "ms")}
LV_WORD = re.compile(r"[āčēģīķļņšūž]|\b(ar|bez|no|un|kleita|bikses|soma|krekls|tops|josta|maks|cepure|veste|jaka)\b", re.I)


def read(shop, t, brand):
    t = re.sub(r"\s*\|\s*(Sportland|Footshop|Varuste).*$", "", re.sub(r"\([^)]*\)?", " ", t or ""))
    if shop in BEST: return from_best(t, brand)
    return {"aboutyou": from_aboutyou, "stockmann": from_stockmann, "sportland": from_sport, "mysport": from_sport}.get(shop, from_phrase)(t, brand)


# ---- the shelf a kind belongs on (ptypes.py names the shelves) ---------------------------------------------------------------------------
SHELF = [(re.compile(r"^(?:" + a + r")", re.I), b) for a, b in (
    (r"(?!sporta krūšturis)(?:.* )?(?:bokseršorti|apakšbikses|biksītes|krūšturis|pidžama|pidžamas .*|halāts|peldmētelis|rītasvārki|naktskrekls|apakškleita|apakšveļa)$", "vela"),
    (r"(?:.* )?(?:peldkostīms|peldšorti|peldbikses|bikini.*)$", "peldkostimi"), (r"treniņtērps", "treninterpi"), (r"legingi", "legingi"),
    (r"(?:.* )?(?:zeķes|zeķbikses|pēdiņas|termozeķes)$", "zekes"), (r"(?:.* )?(?:cepure|platmale|berete|panama|balaklava|ķivercepure|galvas lente)$|cepure ar nagu", "cepures"),
    (r"(?:.* )?(?:cimdi|dūraiņi|šalle|lakats)$", "cimdi"), (r"(?:sporta )?josta$", "jostas"), (r"saulesbrilles", "brilles"), (r"pulkstenis", "pulksteni"),
    (r"(?:.* )?(?:soma|mugursoma|somiņa|rokassoma|datorsoma|maks|maciņš|koferis)$", "somas"),
    (r"(?:.* )?džemperis(?: ar .*)?$|kardigans|adīta (?:jaka|veste)", "dzemperi"), (r"t-krekls|(?:.* )?tops$|(?:adīts )?polo krekls|(?:sporta|treniņ) ?krekls", "tkrekli"),
    (r"(?:.* )?(?:krekls|blūze|virskrekls)$", "krekli"), (r"(?:.* )?(?:jaka|vējjaka|lietusjaka|treniņjaka|mētelis|lietusmētelis|trenčs|parka|žakete|veste|kažoks|anoraks)$", "jakas"),
    (r"(?:.* )?(?:kleita|blūžkleita|kokteiļkleita|vakarkleita|svārki|zīmuļsvārki)$|krekla tipa kleita", "kleitas"), (r"džinsi", "dzinsi"), (r"(?:.* )?(?:šorti|velošorti)$", "sorti"),
    (r"(?:.* )?(?:bikses|treniņbikses)(?: ar .*| pārgājieniem)?$", "bikses"),
    (r"(?:.* )?(?:sandales|siksniņsandales|iešļūcenes|čības)$|iešļūcenes ar", "sandales"), (r"(?:.* )?(?:zābaki|puszābaki|šņorzābaki|botforti)$", "zabaki"), (r"skriešanas apavi|apavi skriešanai", "skriesana"),
    (r"(?:.* )?(?:kurpes|loferi|mokasīni|laiviņas|balerīnas|espadriļas)$|kurpes ar", "kurpes"), (r"sporta apavi|kedas|slip-on", "kedas"))]
SHOES = {"kedas", "skriesana", "futbols", "basketbols", "zabaki", "sandales", "kurpes"}
ORDER = (*BEST, *MODIVO, "weekend", "liberi", "aboutyou", "stockmann", "eiropasapavi", "sportland", "mysport")


def shelf_of(p):
    """The shelf («jakas», «dzemperi») that the shops' own word for the thing says, or None. «sub» is what the word rules of ptypes.py found."""
    O, sub, src, kind = {}, p.get("sub"), "", None
    for o in p.get("offers", ()): O.setdefault(o.get("shop"), o.get("title") or "")
    for s in ORDER:
        k = s in O and read(s, O[s], p.get("brand", ""))[0]
        if k and (not kind or kind in PLAIN and k not in PLAIN): kind, src = k, s
    t = kind and next((b for rx, b in SHELF if rx.match(kind)), None)
    if not t or t == sub: return None
    said = " ".join(O.values())
    if t in ("bikses", "dzinsi", "sorti") and sub in ("sorti", "legingi"):    # About You calls shorts «Bikses» too: its category path knows better
        return None if src == "aboutyou" or re.search(r"short|šort|bermud|legging|leging|tights", said, re.I) else t
    if sub in ("vela", "peldkostimi", "treninterpi") and t in ("bikses", "sorti", "krekli", "tkrekli", "legingi", "kleitas", "vela") and not (sub == "treninterpi" and src in MODIVO): return None
    if t == "kedas" and sub in SHOES - {"sandales", "kurpes"}: return None
    if t in ("zabaki", "kurpes") and sub in ("skriesana", "futbols", "basketbols"): return None
    return t


def shelf(p):
    try: return shelf_of(p)
    except Exception: return None


def show(p):
    brand, old = p.get("brand", ""), p.get("name", "")
    if not p.get("auto"): return old                              # the names we wrote by hand
    O = {}
    for o in p.get("offers", ()): O.setdefault(o.get("shop"), o.get("title") or "")
    first = next(iter(O), ""); shoes = p.get("cat") == "shoes"; best = any(s in O for s in BEST)
    R = {s: read(s, O[s], brand) for s in ORDER if s in O}
    kind = g = None; name = code = ""; cut = []; src = ""
    for s, (k, g_, m, c, cd) in R.items():
        if k and (not kind or kind in PLAIN and k not in PLAIN): kind, g = k, g_
        if m and not name and len(fold(m)) > 1 and not (s == "stockmann" and len(O) > 1 and kind and EN.search(m)): name, src = m, s
        if c and not cut: cut = c
        if cd and not code: code = cd
    if p.get("sub") in ("sorti", "legingi") and kind and not best and (R.get("aboutyou") and R["aboutyou"][0] == kind or p["sub"] == "sorti" and re.search(r"šorti\b|\bshorts\b", " ".join(O.values()), re.I)) and "bikses" in kind.lower() + "bikses" * (kind == "Džinsi"):   # About You calls shorts «Bikses» too
        kind, g = ("Legingi" if p["sub"] == "legingi" else {"Džinsi": "Džinsa šorti", "Sporta bikses": "Sporta šorti"}.get(kind, "Šorti")), "mp"; cut = [c for c in cut if c not in ("taper", "flared", "straight", "skinny", "slim", "wide", "barrel")]
    if not kind and (name or best): kind, g = SUB.get(p.get("sub"), (None, None))
    if first in ENGLISH and not (kind and name):                   # an English description, or «Perri Sandal RED PATENT»
        t = WHO.sub("", strip_brand(O[first], brand) if first == "tamaris" else O[first]).split("|")[0].strip()
        m = re.match(r"^(.+?) (Flat Shoe|Sandal|Bootie|Boot|Sneaker|Pump|Loafer|Mule|Slide|Heel|Flat|Clog|Bag|Slipper|Ballerina)(?: [A-Z/ -]{3,})?$", t) if first == "stevemadden" else None
        if first == "tamaris" and re.match(r"^.+ [A-Z][a-z'-]+$", t) and not names_en.known(t.split()[-1]): m = re.match(r"^(?P<k>.+) (?P<n>\S+)$", t); m = (m["k"].lower(), m["n"])
        elif m: m = (m.group(2), m.group(1))
        r = names_en.name(m[0] if m else t) or names_en.name(t.lower())
        if r: return r[0] + (" " + m[1] if m else "") + "".join(", " + d for d in details(r[3][:1].upper() + r[3][1:], r[1], r[2]))
        return sentence(t)
    if first in ("sportland", "mysport", "ballzy", "footshop", "puma", "geox", "zalando") and src not in (*MODIVO, *BEST, "weekend", "liberi"):   # the brand's own English name
        n = re.sub(r"(?:\s+(?:" + "|".join(sorted(SPORTLAND, key=len, reverse=True)) + r"))+$", "", clean(strip_brand(old, brand))[0], flags=re.I).strip(" -,|")
        n = re.sub(r"\s+(?:shoes|sneakers)$", "", n, flags=re.I) if shoes and len(n.split()) > 1 else n
        if n and len(n) > 1:
            return n[:1].upper() + n[1:] if shoes or not kind or EN.search(n) or LV_WORD.search(n) else f"{kind} {n}"
    if not kind:
        return model(clean(strip_brand(old, brand))[0], "") or old
    if src == "stockmann" and len(O) == 1: n = name + " " + low(kind)
    elif name and (EN.search(name) and src not in BEST or shoes and kind in PLAIN and re.search(r"[A-Za-z]{3}", name) and (" " in name or brand.lower() in STREET)): n = name
    elif name: n = kind + " " + name
    else: n = kind + (" " + code if code else "")
    n = re.sub(r"\bTh\b", "TH", n) if brand == "Tommy Hilfiger" else n
    if len(n) > 62: n = re.sub(r"[\s,(]+\S*$", "", n[:60])
    return n[:1].upper() + n[1:] + "".join((" " if d[:3] == "ar " and not name else ", ") + d for d in details(kind, g, cut))


FIRST = {k[1].split()[0].lower() for k in KINDS} | set("""gara garš gari garas garās garie īsa īss īsi īsas midi pufīga pufīgs adīts adīta adīti adītas mākslīgās viegla vilnas kokvilnas lina zīda kašmira merino viskozes satīna samta velveta žakarda
    ādas zamšādas džinsa trikotāžas rievots rievota rievoti rievotas svītrains svītraina svītraini svītrainas rūtains rūtaina rūtaini rūtainas stepēts stepēta stepēti stepētas plisēti plisēta plisētas puscaurspīdīgs puscaurspīdīga puscaurspīdīgi ziedains ziedaina
    mākslīga vasaras ziemas sporta šorti taisni svētku bomber biker polo čino kargo ikdienas uggveida starpsezonas lietus slēpošanas pusgarās brazīļu klasiskās krekla sarafāns zempapēžu auskari kaklarota rokassprādze gredzens tauriņš gultasveļa bikškostīms""".split())


STREET = {"adidas", "nike", "new balance", "puma", "vans", "converse", "asics", "reebok", "jordan", "hoka", "on", "salomon", "saucony", "fila", "veja", "under armour", "mizuno", "brooks"}   # «Gazelle» needs no explaining


def full(brand, name):
    """Brand and name in one line: «VERO MODA gara kleita Marjorie», «Nike Air Max 95», never «Lasocki Lasocki»."""
    if name.lower().startswith(brand.lower() + " "): return name
    return f"{brand} {low(name) if name.split(' ')[0].strip(',').lower() in FIRST else name}"


def named(p):
    """The product with its name as people read it; the working name if anything goes wrong."""
    try: n = show(p)
    except Exception: n = ""
    return dict(p, name=n or p.get("name", ""))


ENGLISH = ("soliver", "armani", "pinko", "liujo", "selected", "tamaris", "stevemadden")
SPORTLAND = ("topi un krekli", "jakas un parkas", "un parkas", "mēteļi un parkas", "un krekli", "basketbola bumbas", "futbola bumbas", "tenisa apavi", "tenisa", "volejbola apavi", "volejbola", "futbola", "basketbola", "skriešanas", "parkas un mēteļi", "ziemas",
             "brīvā laika apavi", "skriešanas apavi", "treniņa apavi", "futbola apavi", "basketbola apavi", "apavi", "cepures", "šorti", "bikses", "džemperi", "krekli", "t-krekli", "polo krekli", "sporta krekli", "jakas", "vestes", "zeķes", "somas", "mugursomas",
             "sporta apakšveļa", "apakšveļa", "flīsa apģērbi", "peldkostīmi", "sporta krūšturi", "ceļojumu un sporta somas", "ceļojumu un sporta", "citi aksesuāri", "aksesuāri", "peldēšanas aksesuāri", "ūdenspudeles", "treniņtērpi", "legingi", "svārki", "kleitas", "cimdi",
             "šalles", "jostas", "iešļūcenes", "sandales", "zābaki", "kedas", "topi", "krūšturi", "apakšstilbu aizsargi", "kurpju šņores", "bumbas", "kopšanas līdzekļi", "ķiveres", "slēpes", "stiprinājumi", "parkas", "mēteļi", "treniņa", "sporta", "flīsa", "peldēšanas")


if __name__ == "__main__":
    import random
    import store
    P = [p for p in store.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"))["products"] if p.get("offers")]
    if len(sys.argv) > 2: P = [p for p in P if any(o["shop"] == sys.argv[2] for o in p["offers"])]
    for p in random.sample(P, min(len(P), int(sys.argv[1]) if len(sys.argv) > 1 else 40)):
        print(f'{p["brand"]} | {p["name"]}  ->  {show(p)}')
