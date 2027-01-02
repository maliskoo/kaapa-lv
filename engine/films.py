"""The page "Kā tas strādā" (ka-tas-strada.html) with our short films, and a row of four of them on every section page.
Films: f/NAME.mp4 (540x960) and f/NAME.webp (the picture), made by  python3 engine/films.py media NAME...  from social/out.
A new film: add a line to FILMS (words as in social/captions.json, without hashtags; the first sentence is a question), run media, then  python3 engine/films.py"""
import html, json, os, re, subprocess, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# key, second of the picture, question, answer
FILMS = {
 "apgerbi": [
  ("zipper", 1.6, "Kā strādā rāvējslēdzējs?", "Katram zobiņam vienā pusē ir izcilnis, otrā pusē bedrīte. Slīdnis tos saspiež kopā, un katrs izcilnis ieguļas blakus zobiņa bedrītē."),
  ("loft", None, "Ko nozīmē skaitlis 700 uz dūnu jakas?", "Dūnas saspiež zem diska un atlaiž. Jo augstāk tās to paceļ, jo lielāks skaitlis. Silda gaiss starp dūnām, tāpēc silta jaka var būt viegla."),
  ("denim", 7.4, "Kāpēc džinsi ārpusē ir zili, bet iekšpusē gandrīz balti?", "Zilais diegs iet pāri trim baltajiem un tikai tad zem viena. Tāpēc zilais paliek ārpusē, bet baltais iekšpusē."),
  ("stretch", None, "Kāpēc vieni džinsi pie ceļiem izstaipās, bet citi atkal saraujas?", "Paskaties uz etiķetes, vai tur ir elastāns. Tas ir gumijots pavediens, ap kuru aptīta kokvilna. Kad to pastiepj un atlaiž, tas savelk audumu atpakaļ. Parasti pietiek ar vienu vai diviem procentiem."),
  ("knit", 6.5, "Kā salabot noskrējušu aci džemperī?", "Paņem tamboradatu. Sāc ar apakšējo cilpu un velc tai cauri nākamo diegu, un tā rindu pa rindai līdz augšai. Pēdējo cilpu piešuj, lai acs nenoskrien vēlreiz."),
  ("ladder", 12.6, "Kā apturēt noskrējušu aci zeķbiksēs?", "Uzpilini tai galā mazliet caurspīdīgas nagu lakas. Laka salīmē diegus, un acs tālāk neskrien. Ļauj lakai nožūt, pirms velc zeķbikses."),
  ("quilt", None, "Kāpēc dūnu jaka ir sašūta rindās?", "Bez šuvēm dūnas sakrīt apakšā, un augša paliek tukša. Siltuma kamerā redzams, ka tieši tur siltums iet prom. Šuves notur dūnas savās vietās."),
  ("layers", None, "Kāpēc trīs plānas kārtas silda labāk nekā viena bieza?", "Siltumu notur gaiss starp kārtām. Pirmā kārta ir plāna un piegulst ādai, otrā ir mīksta un pūkaina, bet trešā aiztur vēju."),
  ("tennis", None, "Kāpēc dūnu jaka pēc mazgāšanas ir plakana?", "Slapjas dūnas salīp kunkuļos. Žāvē jaku veļas žāvētājā zemā temperatūrā un iemet klāt trīs tīras tenisa bumbiņas, tās kunkuļus izsit. Vispirms gan ieskaties etiķetē, vai to drīkst žāvēt."),
  ("rain", None, "Kā jaka nelaiž cauri lietu, bet pati elpo?", "Zem auduma ir plāna membrāna ar sīkām porām. Lietus pilienam tās ir daudz par mazu, bet sviedru tvaiks tiek cauri."),
  ("static", None, "Kāpēc mati saceļas gaisā, kad noņem cepuri?", "Berzējoties pret cepuri, mati uzlādējas un cits citu atgrūž. Palīdz ūdens: mazliet samitrini matus, un tie atkal nogulsies."),
  ("salt", None, "Kāpēc uz zābakiem ziemā paliek balti traipi?", "Izkusušais sniegs iesūcas ādā, ūdens izžūst, bet ielas sāls paliek. Sajauc divas daļas ūdens ar vienu daļu galda etiķa un noslauki zābakus ar mitru drānu. Pēc tam iezied tos ar ādas krēmu."),
  ("foot", None, "Kāpēc apavus labāk pirkt vakarā?", "Dienas laikā pēdas mazliet uztūkst. Kurpes, kas no rīta ir tieši laikā, vakarā jau spiež."),
  ("heel", None, "Kāpēc tievs papēdis nenolūzt?", "Plastmasa viena pati salūztu. Papēža iekšpusē ir tērauda caurulīte, un tā notur visu svaru."),
  ("pleat", None, "Kā top plisēti svārki?", "Audumu ieliek starp divām salocītām kartona loksnēm, saspiež un karsē ar tvaiku. Kad tas atdziest, ieloces paliek."),
  ("snap", None, "Kas klikšķ spiedpogā?", "Tajā ir atsperīgs stieples gredzens. Kad pogu aizspiež, gredzens pārlec pāri tapai un to satur."),
  ("sequin", None, "Kā divpusējie vizuļi maina krāsu?", "Katrs vizulis ir piešūts tikai vienā malā, tāpēc tas var apgriezties uz otru pusi. Pārvelc ar roku, un audums maina krāsu."),
  ("hang", None, "Kāpēc adītu džemperi nevajag kārt uz pakaramā?", "Tas izstaipās no sava svara un ar katru dienu kļūst garāks. Labāk saloki to un noliec plauktā."),
  ("velcro", None, "Kāpēc līplente tā čirkst?", "Vienā pusē ir sīki āķīši, otrā pusē cilpiņas. Troksnis rodas tad, kad simtiem cilpiņu cita pēc citas noraujas no āķīšiem."),
  ("stitch", None, "Kā šujmašīna izveido vienu dūrienu?", "Adata ieved augšējo diegu zem auduma, āķis to apved apkārt spolītei, un abi diegi saķeras kopā.")],
 "elektronika": [
  ("pulse", None, "Kāpēc viedpulksteņa aizmugurē mirgo zaļa gaisma?", "Asinis zaļo gaismu uzsūc. Ar katru sirdspukstu asiņu ir vairāk, un atpakaļ atstarojas mazāk gaismas. Tā pulkstenis saskaita pulsu."),
  ("robot", None, "Kā robots putekļsūcējs zina, kur ir siena?", "Tornītī griežas lāzers un mēra attālumu uz visām pusēm. No šiem punktiem robots izveido istabas karti un apbrauc apkārt pat sunim."),
  ("usbc", None, "Kāpēc USB-C var iespraust uz abām pusēm?", "Kontakti ir divās vienādās rindās, tāpēc tie sakrīt arī tad, ja vadu apgriež otrādi."),
  ("cable", None, "Kāpēc viens USB-C vads lādē ātri, bet otrs lēni?", "Lēnajā ir četri tievi vadiņi. Ātrajā vadi ir resnāki, un spraudnī ir čips, kas lādētājam pasaka, cik daudz strāvas drīkst dot. Klēpjdatoram meklē vadu, uz kura rakstīts 100 W vai 240 W."),
  ("quiet", None, "Kā austiņas noklusina troksni?", "Mazs mikrofons dzird skaņu no ārpuses, un austiņas uzreiz atskaņo tās spoguļattēlu. Abas skaņas viena otru dzēš, un ausī paliek klusums."),
  ("pixel", 4.3, "Kā telefona ekrāns parāda baltu krāsu?", "Balta punktiņa tajā nav neviena. Ir tikai sarkani, zaļi un zili. Kad tie visi spīd kopā, acs redz baltu."),
  ("frost", None, "Kāpēc telefons salā pēkšņi izslēdzas?", "Aukstumā baterija dod mazāk strāvas, un telefons izslēdzas, kaut gan baterija vēl nav tukša. Sasildi to iekškabatā, un tas atkal strādās. Lādē tikai tad, kad telefons ir sasilis."),
  ("port", None, "Kāpēc vads neieiet telefonā līdz galam?", "Bieži pie vainas ir kabatas pūkas, kas sablīvējas ligzdas dibenā. Izslēdz telefonu un uzmanīgi izņem tās ar koka zobu bakstāmo. Adatu neņem, metāls var sabojāt kontaktus."),
  ("oled", None, "Kāpēc viens televizors tumsā rāda pelēku, bet otrs īsti melnu?", "LCD ekrānam gaisma deg aiz attēla, un mazliet tās vienmēr izlien cauri. OLED ekrānā katrs punktiņš spīd pats un var nodzist pavisam."),
  ("drift", None, "Kāpēc spēles varonis iet pats, kaut sviru neviens neaiztiek?", "Zem sviras sīka birstīte slīd pa melnu celiņu un ar laiku to nodeldē. Pults tad jūt kustību, kuras nav. Svirās ar magnētu (Hall Effect) nekas neberžas, tāpēc tās kalpo ilgāk."),
  ("tilt", None, "Kā telefons zina, ka to pagrieza?", "Tajā ir sīks sensors ar kustīgu silīcija plāksnīti. Kad telefonu pagriež, plāksnīte nobīdās uz leju un ekrāns pagriežas līdzi."),
  ("touch", None, "Kāpēc telefons nejūt cimdu?", "Zem stikla ir vadiņu režģis, kas sajūt elektrību pirkstā. Vilna notur pirkstu par tālu. Cimdā ar vara diegu pirkstgalā telefons strādā."),
  ("vibro", 2.0, "Kāpēc telefons zvanot rāpo pa galdu?", "Tajā ir mazs atsvars uz atsperēm. Elektromagnēts to rausta šurpu turpu 150 līdz 300 reižu sekundē, un līdzi trīc viss telefons."),
  ("eink", 7.0, "Kā e-grāmatu lasītājs uzraksta burtus?", "Ekrānā ir sīkas kapsulas ar baltām un melnām daļiņām. Strāva paceļ augšā vienas vai otras."),
  ("key", None, "Kas notiek, kad nospied taustiņu?", "Atspere saspiežas, divas metāla plāksnītes saskaras, un dators saņem burtu."),
  ("ink", None, "Kā printeris no četrām krāsām uztaisa bildi?", "Sīks sildītājs uzvāra tintē burbuli, un burbulis izspiež ārā pilienu. Tuvumā redzi tikai punktus, no tālienes tas ir suns."),
  ("kettle", None, "Kā tējkanna zina, ka ūdens vārās?", "Tvaiks pa rokturi nonāk līdz divu metālu plāksnītei. Sakarstot tā strauji izliecas uz otru pusi un nospiež slēdzi.")],
 "riepas": [
  ("valve", None, "Kā riepas ventilis notur gaisu?", "Ventilī ir adatiņa ar atsperi. Kad pieliek pumpi, adatiņa nospiežas un gaiss tiek iekšā. Kad pumpi noņem, atspere ventili uzreiz aizver."),
  ("belt", None, "Kas ir riepas iekšpusē?", "Zem gumijas ir divas kārtas tērauda stieplīšu, zem tām stipri diegi no vienas malas līdz otrai, bet malās stiepļu gredzeni."),
  ("black", None, "Kāpēc riepas ir melnas?", "Kaučuks pats ir gaišs, un pirmās riepas bija gandrīz baltas. Kad gumijai sāka piejaukt sodrējus, riepas kļuva apmēram desmit reizes izturīgākas."),
  ("sipe", None, "Kāpēc ziemas riepai ir tik daudz sīku iegriezumu?", "Bremzējot tie atveras kā žaunas, un katra mala iekožas sniegā. Bez tiem riepa pa sniegu vienkārši slīd."),
  ("aqua", 5.0, "Kā riepa izspiež ūdeni?", "Protektora klucīši piespiežas ceļam, un ūdens pa rievām aizskrien uz sāniem. Ja rievas ir nodilušas, ūdenim nav kur palikt, un riepa sāk slīdēt."),
  ("vent", 2.6, "Kāpēc jaunai riepai ir gumijas matiņi?", "Kad riepu veido formā, gaiss iziet pa sīkiem caurumiņiem, un tajos ieplūst arī gumija. Matiņi neko nedara, un braucot tie paši nodilst."),
  ("ice", None, "Kā radzes palīdz uz ledus?", "Katra radze ir cieta metāla tapiņa. Tā iespiežas ledū un neļauj riepai slīdēt.")],
 "skaistums": [
  ("laka", 4.0, "Kas grab nagu lakas pudelītē?", "Divas tērauda lodītes. Laka stāvot nosēžas, un tās samaisa krāsu, kad pudelīti pakrata."),
  ("micel", None, "Kā micelārais ūdens noņem tušu?", "Ūdenī peld sīkas molekulas ar divām pusēm: viena turas pie ūdens, otra pie taukiem. Tās pieķeras tušai no visām pusēm un aiznes to vates plāksnītē."),
  ("cool", None, "Kam fēnam zilā poga?", "No karstuma mati kļūst lokani, bet savu formu tie patur tikai tad, kad atdziest. Tāpēc beigās uzpūt vēsu gaisu, un cirtas noturēsies ilgāk."),
  ("shimmer", None, "Kāpēc mirdzošās acu ēnas labāk uzklāt ar pirkstu vai mitru aplikatoru?", "Tajās ir plānas plāksnītes, un katra ir kā mazs spogulis. Kamēr tās birst, katra guļ citādi. Kad tās piespiež, visas sagulst plakani un spīd reizē."),
  ("powder", None, "Kāpēc presēts pūderis nebirst ārā?", "Irdenu pūderi ieber metāla trauciņā, un tērauda zīmogs to saspiež tik cieši, ka graudiņi turas kopā. Ota paņem tikai pašu virspusi."),
  ("perfume", 3.0, "Kas notiek, kad nospied smaržu pudelīti?", "Virzulis izspiež smaržas pa sprauslu. Kad pogu atlaid, atspere to paceļ, lodīte atveras un pa caurulīti ieplūst nākamā deva."),
  ("lash", None, "Kāpēc skropstu tušas birstīte iznāk gandrīz tīra?", "Tūbiņas kaklā ir mīksts gredzens. Tas noslauka lieko tušu, lai skropstas nesaliptu."),
  ("lipstick", None, "Kā lūpu krāsa izbīdās no futrāļa?", "Pagriežot apakšu, divas tapiņas slīd pa spirālveida rievu un ceļ lūpu krāsu uz augšu."),
  ("stripe", None, "Kā zobu pastā rodas svītras?", "Baltā pasta tek pa caurulīti tūbiņas vidū, un zilā tai pievienojas pa maziem caurumiņiem. Šo paņēmienu izgudroja 1955. gadā."),
  ("tube", None, "Vai krēms tūbiņā tiešām ir beidzies?", "Pārgriez tūbiņu, un iekšā vēl atradīsi krēmu vairākām reizēm.")],
 "ikdiena": [
  ("reflect", None, "Kāpēc atstarotājs tumsā tā spīd?", "Iekšā ir sīki stūrīši. Gaisma no tiem atlec tieši atpakaļ pie mašīnas, no kuras nāca. Bez atstarotāja šoferis gājēju tumsā ierauga tikai no kādiem 30 metriem, ar atstarotāju jau no 100 līdz 150 metriem."),
  ("pen", None, "Kā pildspalva atceras, vai gals ir ārā?", "Ar katru klikšķi dzeltenā detaļa pagriežas par astotdaļu apļa. Vienreiz tā nostājas uz pakāpiena, nākamreiz ieslīd rievā, un gals pazūd."),
  ("barcode", None, "Ko kase redz svītrkodā?", "Baltās svītras atstaro sarkano gaismu, melnās to uzsūc. No tā kase nolasa 13 ciparus. Parasti vienai un tai pašai precei tie visos veikalos ir vienādi."),
  ("sock", None, "Kur pazūd otra zeķe?", "Bieži tā iesprūst gumijas krokā aiz veļasmašīnas durvīm. Atliec gumiju un paskaties. Ja tur nav, pajautā kaķim."),
  ("coin", None, "Kāpēc iepirkumu ratiņos jāieliek monēta?", "Tā atspiež divas sviras, un atslēga tiek vaļā. Kad atslēgu iespraudīsi atpakaļ, tā izstums monētu ārā."),
  ("lock", None, "Kāpēc slēdzeni atver tikai īstā atslēga?", "Slēdzenē ir piecas tapiņas. Pareizā atslēga paceļ katru tieši vajadzīgajā augstumā, un tikai tad cilindrs var pagriezties."),
  ("escalator", None, "Kur paliek eskalatora pakāpieni?", "Augšā tie kļūst plakani, pabrauc zem grīdas, apgriežas apkārt lielam zobratam un ar kājām gaisā brauc atpakaļ lejā."),
  ("tick", None, "Kas pulkstenī tikšķ?", "Zobratu pārmaiņus aptur divi mazi rubīni. Katrs tikšķis ir zobs, kas atsitas pret rubīnu.")]}
GROUP = {"apgerbi": ("Apģērbi un apavi", "./", "Apģērbu un apavu cenas"), "elektronika": ("Tehnika", "elektronika.html", "Tehnikas cenas"), "riepas": ("Riepas", "riepas.html", "Riepu cenas"),
         "skaistums": ("Skaistums", "skaistums.html", "Kosmētikas cenas"), "ikdiena": ("Ikdiena", "", "")}
ROW = {"apgerbi": ["static", "zipper", "quilt", "loft"], "elektronika": ["robot", "pulse", "cable", "tilt"], "riepas": ["black", "belt", "sipe", "valve"], "skaistums": ["laka", "micel", "shimmer", "powder"]}
CUT = {"zipper": (["-ss", "3.1", "-to", "12.0"], "", "afade=t=in:d=0.15,afade=t=out:st=8.5:d=0.4"), "knit": ([], "crop=iw*.8:ih*.8:iw*.1:0,", "")}   # on the site without the name on a jacket and a jumper: clothing with this name belongs to another brand
ALL = {k: (q, a) for L in FILMS.values() for k, _, q, a in L}
e = lambda s: html.escape(s, quote=True)
nb = lambda s: e(s).replace("USB-C", '<span style="white-space:nowrap">USB-C</span>')
def length(k):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(R, "f", k + ".mp4")], capture_output=True, text=True).stdout or 0)
def media(names):
    out = os.path.join(R, "social", "out"); os.makedirs(os.path.join(R, "f"), exist_ok=True)
    for L in FILMS.values():
        for k, t, _, _ in L:
            if names and k not in names: continue
            cut = CUT.get(k, ([], "", ""))
            big = next((p for p in (f"{out}/{k}.mp4", f"{out}/{k}-post.mp4") if os.path.exists(p)), None); mp4, pic = f"{R}/f/{k}.mp4", f"{R}/f/{k}.webp"
            if big and not os.path.exists(mp4):
                subprocess.run(["ffmpeg", "-v", "error", "-y", *cut[0], "-i", big, "-vf", cut[1] + "scale=540:960:flags=lanczos,format=yuv420p", *(["-af", cut[2]] if cut[2] else []), "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-maxrate", "1100k", "-bufsize", "2200k", "-g", "50", "-c:a", "aac", "-b:a", "96k", "-ac", "2", "-movflags", "+faststart", "-map_metadata", "-1", mp4], check=True)
            cover = f"{out}/{k}-cover.jpg"
            src = ["-i", cover] if t is None and os.path.exists(cover) and k not in CUT else ["-ss", str(t or 1), "-i", mp4 if k in CUT else big or mp4]
            subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-frames:v", "1", "-vf", "scale=540:960:flags=lanczos", "-c:v", "libwebp", "-quality", "80", pic], check=True)
PLAY = '<svg viewBox="0 0 12 14" aria-hidden="true"><path d="M1 1v12l10-6z" fill="currentColor"/></svg>'
def pic(k, sizes): return f'<img src="f/{k}.webp" alt="" width="540" height="960" loading="lazy" decoding="async">'
def page():
    secs, ld = [], []
    for g, L in FILMS.items():
        n, u, t = GROUP[g]
        cards = "".join(f'<article class="kin-i" id="{k}"><a class="kin-p" href="f/{k}.mp4" data-f="{k}" aria-label="Skatīties filmu: {e(q)}">{pic(k, "")}<i>{PLAY}</i></a><div><h3>{nb(q)}</h3><p>{e(a)}</p></div></article>' for k, _, q, a in L)
        link = f'<p><a href="{u}">{t}</a></p>' if u else ""
        secs.append(f'<section class="kin-s"><div class="w"><div class="kin-h"><h2>{n}</h2>{link}</div><div class="kin-g">{cards}</div></div></section>')
        for k, _, q, a in L:
            ld.append({"@type": "VideoObject", "name": q, "description": a, "thumbnailUrl": f"https://kaapa.lv/f/{k}.webp", "contentUrl": f"https://kaapa.lv/f/{k}.mp4", "url": f"https://kaapa.lv/ka-tas-strada.html#{k}", "uploadDate": "2027-01-01T12:00:00+02:00", "duration": f"PT{round(length(k))}S"})
    d = "Īsas 3D filmas bez vārdiem: kas notiek rāvējslēdzējā, riepas ventilī, telefona ekrānā vai lūpu krāsas futrālī."
    p = os.path.join(R, "ka-tas-strada.html"); old = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    keep = lambda a, b: m[0] if (m := re.search(re.escape(a) + r".*?" + re.escape(b), old, re.S)) else a + b
    s = f'''<!DOCTYPE html><html lang="lv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kā tas strādā: īsas filmas par ikdienas lietām | kaapa</title><meta name="description" content="{d}"><link rel="canonical" href="https://kaapa.lv/ka-tas-strada.html"><meta property="og:title" content="Kā tas strādā | kaapa"><meta property="og:description" content="{d}"><meta property="og:image" content="https://kaapa.lv/og.png"><meta property="og:type" content="website">
<link rel="icon" href="favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#ffffff">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@800&family=Inter+Tight:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="frame.css?v=1"><link rel="stylesheet" href="info.css?v=1"><link rel="stylesheet" href="films.css?v=1">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False)}</script></head><body>
{keep("<!--top ka-tas-strada.html-->", "<!--/top-->")}
<main>
<section class="o"><div class="w"><h1>Kā tas strādā</h1>
<p class="lead">Īsas filmas bez vārdiem par to, kas notiek ikdienas lietu iekšpusē.</p></div></section>
{"".join(secs)}
</main>
{keep("<!--foot info-->", "<!--/foot-->")}
<script src="films.js?v=2" defer></script></body></html>
'''
    open(p, "w", encoding="utf-8").write(s)
def rows():
    for g, f in (("apgerbi", "index.html"), ("elektronika", "elektronika.html"), ("riepas", "riepas.html"), ("skaistums", "skaistums.html")):
        p = os.path.join(R, f); s = open(p, encoding="utf-8").read()
        cards = "".join(f'<a href="ka-tas-strada.html#{k}"><span class="kin-p">{pic(k, "")}<i>{PLAY}</i></span><b>{nb(ALL[k][0])}</b></a>' for k in ROW[g])
        b = f'<!--films--><section class="kin4" aria-labelledby="f4h"><div class="kw"><div class="kin4t"><h2 id="f4h">Kā tas strādā</h2><a href="ka-tas-strada.html">Visas filmas</a></div><div class="kin4g">{cards}</div></div></section><!--/films-->'
        n = re.sub(r"<!--films-->.*?<!--/films-->", lambda m: b, s, flags=re.S)
        if n != s: open(p, "w", encoding="utf-8").write(n); print("row:", f)
if __name__ == "__main__":
    if sys.argv[1:2] == ["media"]: media(sys.argv[2:])
    page(); rows(); subprocess.run([sys.executable, os.path.join(R, "engine", "frame.py")], check=True)
