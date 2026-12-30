"""
Builds en.html (English) from index.html (Latvian, the main page).
After changing index.html run:  python engine/make_en.py
Every Latvian text in PAIRS is swapped back to English; EXTRA handles text that exists only in the Latvian page.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

PAIRS=[
 ('Clothing<span class="ua"> and shoes</span></a><a href="elektronika.html">Electronics</a><a href="riepas.html">Tyres</a><a href="skaistums.html">Beauty</a>',
  'Apģērbi<span class="ua"> un apavi</span></a><a href="elektronika.html">Elektronika</a><a href="riepas.html">Riepas</a><a href="skaistums.html">Skaistums</a>'),
 ('<h2>Categories</h2><div class="cgrid"',
  '<h2>Kategorijas</h2><div class="cgrid"'),
 ('<p class="hint">The price is lower than what the same shop asked before, on average over 30 days or last time.</p><button data-act="nav" data-v="sale">All real discounts</button>',
  '<p class="hint">Cena ir zemāka par to, ko tas pats veikals prasīja iepriekš, vidēji 30 dienās vai pēdējo reizi.</p><button data-act="nav" data-v="sale">Visas īstās atlaides</button>'),
 ('<small>${esc(p.brand)}, ${esc(p.color)}</small><b>${esc(p.name)}</b><span class="dp">',
  '<small>${esc(p.brand)}, ${esc(col(p.color))}</small><b>${esc(p.name)}</b><span class="dp">'),
 ("${best.refType==='avg30'?'against the 30-day average':'against the previous price'}",
  "${best.refType==='avg30'?'pret 30 dienu vidējo cenu':'pret iepriekšējo cenu'}"),
 ('alt="Clothing tag with a style number, colour, size and barcode"',
  'alt="Apģērba birka ar modeļa numuru, krāsu, izmēru un svītrkodu"'),
 ('<div><h2>How we know it is the same item</h2>\n  <p class="lead">Shops give the same shoes different names, so we do not trust the name. We put prices together only when the barcode or the style number matches.</p>\n  <dl><div><dt>Barcode</dt><dd>Every style, colour and size has its own.</dd></div>\n  <div><dt>Style number</dt><dd>The brand gives it to a style and colour together. It is on the box and the label.</dd></div>\n  <div><dt>Never mixed</dt><dd>Another colour, a similar style, kids\' and special versions.</dd></div>\n  <div><dt>Price</dt><dd>As it is in the shop, without delivery. Delivery terms are next to it.</dd></div>\n  <div><dt>Photo search</dt><dd>The photo stays on your device. The most similar items come first.</dd></div></dl>\n  <a class="hmore" href="ka-salidzinam.html">More about how we compare (in Latvian)</a>',
  '<div><h2>Kā zinām, ka tā ir tā pati prece</h2>\n  <p class="lead">Veikali vienus un tos pašus apavus sauc dažādi, tāpēc nosaukumam neticam. Cenas liekam kopā tikai tad, ja sakrīt svītrkods vai modeļa numurs.</p>\n  <dl><div><dt>Svītrkods</dt><dd>Katram modelim, krāsai un izmēram savs.</dd></div>\n  <div><dt>Modeļa numurs</dt><dd>Zīmols to dod modelim un krāsai kopā. Tas ir uz kastes un etiķetes.</dd></div>\n  <div><dt>Kopā neliekam</dt><dd>Citu krāsu, līdzīgu modeli, bērnu un īpašās versijas.</dd></div>\n  <div><dt>Cena</dt><dd>Tāda, kāda tā ir veikalā, bez piegādes. Piegādes noteikumi ir blakus.</dd></div>\n  <div><dt>Meklēšana ar foto</dt><dd>Foto paliek tavā ierīcē. Vispirms rādām līdzīgākās preces.</dd></div></dl>\n  <a class="hmore" href="ka-salidzinam.html">Vairāk par to, kā salīdzinām</a>'),
 ('<div class="kg"><div><p>Exactly the same item, just cheaper.</p></div><div><h3>Sections</h3><ul><li><a href="./">Clothing and shoes</a></li><li><a href="elektronika.html">Electronics</a></li><li><a href="riepas.html">Tyres</a></li><li><a href="skaistums.html">Beauty</a></li><li><a href="k/index.html">All categories</a></li><li><a href="cenu-kritumi.html">Price drops</a></li></ul></div><div><h3>About kaapa</h3><ul><li><a href="about.html">About kaapa</a></li><li><a href="ka-salidzinam.html">How we compare</a></li><li><a href="bot.html">How we read prices</a></li><li><a href="about.html#veikaliem">Do you run a shop?</a></li><li><a href="privacy.html">Privacy policy</a></li><li><button data-act="ck-open">Cookie settings</button></li><li><button data-act="ck-forget">Delete my saved data</button></li><li><button data-act="report" data-v="">Report a problem</button></li></ul></div><div><h3>Follow</h3><ul><li><a href="https://www.instagram.com/kaapa_latvia/" rel="noopener">Instagram</a></li><li><a href="https://www.facebook.com/profile.php?id=61597585049798" rel="noopener">Facebook</a></li><li><a href="https://www.tiktok.com/@kaapa_latvia" rel="noopener">TikTok</a></li><li><a href="https://www.youtube.com/@kaapa_latvia" rel="noopener">YouTube</a></li></ul></div></div><div class="kb"><p>We read prices and match items automatically, so a mistake can happen. The price in the shop at the time of purchase is the one that counts. If you buy in a shop you opened from kaapa.lv, we may earn a commission. It never changes the order of prices.</p><p>© 2027 kaapa. All rights reserved. Brand names and product photos belong to their owners. <span id="fstamp"></span></p></div>',
  '<div class="kg"><div><p>Tieši tā pati prece, tikai lētāk.</p></div><div><h3>Sadaļas</h3><ul><li><a href="./">Apģērbi un apavi</a></li><li><a href="elektronika.html">Elektronika</a></li><li><a href="riepas.html">Riepas</a></li><li><a href="skaistums.html">Skaistums</a></li><li><a href="k/index.html">Visas kategorijas</a></li><li><a href="cenu-kritumi.html">Cenu kritumi</a></li></ul></div><div><h3>Par kaapa</h3><ul><li><a href="about.html">Par kaapa</a></li><li><a href="ka-salidzinam.html">Kā salīdzinām</a></li><li><a href="bot.html">Kā nolasām cenas</a></li><li><a href="about.html#veikaliem">Tev ir veikals?</a></li><li><a href="privacy.html">Privātuma politika</a></li><li><button data-act="ck-open">Sīkdatņu iestatījumi</button></li><li><button data-act="ck-forget">Dzēst saglabātos datus</button></li><li><button data-act="report" data-v="">Ziņot par kļūdu</button></li></ul></div><div><h3>Seko līdzi</h3><ul><li><a href="https://www.instagram.com/kaapa_latvia/" rel="noopener">Instagram</a></li><li><a href="https://www.facebook.com/profile.php?id=61597585049798" rel="noopener">Facebook</a></li><li><a href="https://www.tiktok.com/@kaapa_latvia" rel="noopener">TikTok</a></li><li><a href="https://www.youtube.com/@kaapa_latvia" rel="noopener">YouTube</a></li></ul></div></div><div class="kb"><p>Cenas nolasām un preces salīdzinām automātiski, tāpēc var gadīties kļūda. Der tā cena, kas ir veikalā pirkuma brīdī. Ja pērc veikalā, ko atvēri no kaapa.lv, varam par to saņemt komisiju. Cenu secību tā neietekmē.</p><p>© 2027 kaapa. Visas tiesības aizsargātas. Zīmolu nosaukumi un preču foto pieder to īpašniekiem. <span id="fstamp"></span></p></div>'),

('<nav class="secsw" aria-label="Section"><a aria-current="page" href="en.html">Clothing</a><a href="elektronika.html">Electronics</a><a href="riepas.html">Tyres</a><a href="skaistums.html">Beauty</a></nav>','<nav class="secsw" aria-label="Sadaļa"><a aria-current="page" href="./">Apģērbi<span class="ua"> un apavi</span></a><a href="elektronika.html">Elektronika</a><a href="riepas.html">Riepas</a><a href="skaistums.html">Skaistums</a></nav>'),
('<html lang="en">','<html lang="lv">'),
('<title>Kaapa clothing price comparison</title>','<title>kaapa: apģērbu un apavu cenu salīdzināšana</title>'),
('<meta name="description" content="kaapa.lv compares clothing prices across shops that deliver to Latvia or have a store in Riga, and finds the exact same item.">','<meta name="description" content="kaapa.lv salīdzina apģērbu un apavu cenas veikalos, kas piegādā uz Latviju vai kam ir veikals Rīgā, un atrod tieši to pašu preci.">'),
('<meta property="og:title" content="kaapa.lv: same clothes, every shop, cheapest first">','<meta property="og:title" content="kaapa.lv: tās pašas drēbes visos veikalos, lētākās cenas vispirms">'),
('<meta property="og:description" content="Prices of the same item at Zalando, About You, Sportland, Modivo and more, cheapest first.">','<meta property="og:description" content="Vienas un tās pašas preces cenas Zalando, About You, Sportland, Modivo un citos veikalos, lētākā vispirms.">'),
('aria-label="kaapa.lv home"','aria-label="kaapa sākums"'),

('aria-label="Saved items"><svg','aria-label="Saglabātās preces"><svg'),('<span>Saved</span>','<span>Saglabātie</span>'),
('aria-label="Price alerts"><svg','aria-label="Cenu brīdinājumi"><svg'),('<span>Alerts</span>','<span>Brīdinājumi</span>'),
('<h1 aria-label="Same clothes at every shop, for the lowest price"><span aria-hidden="true">Same clothes</span><span class="tw" aria-hidden="true"><span id="tw">at every shop</span><i class="caret"></i></span></h1>','<h1 aria-label="Tās pašas drēbes visos veikalos, par mazāko cenu"><span aria-hidden="true">Tās pašas drēbes</span><span class="tw" aria-hidden="true"><span id="tw">visos veikalos</span><i class="caret"></i></span></h1>'),
('<p class="plong">Type a name or add a photo. We find the same model in the same colour at other shops and show you where it costs less.</p>','<p class="plong">Ieraksti nosaukumu vai pievieno foto. Atradīsim to pašu modeli tajā pašā krāsā citos veikalos un parādīsim, kur tas maksā mazāk.</p>'),
('placeholder="e.g. Levi\'s 501" aria-label="Search clothes"','placeholder="piem. Levi\'s 501" aria-label="Meklēt apģērbu"'),
('</svg>Photo</button>','</svg>Foto</button>'),('<button class="go" type="submit" aria-label="Search"><span>Search</span>','<button class="go" type="submit" aria-label="Meklēt"><span>Meklēt</span>'),('<p class="pshort">See which shop sells the same item for less.</p>','<p class="pshort">Parādām, kurā veikalā tā pati prece maksā vismazāk.</p>'),
('<div class="stamp" id="stamp">Loading prices…</div>','<div class="stamp" id="stamp">Ielādē cenas…</div>'),
('aria-label="Open Nike Air Force 1 \'07 white"','aria-label="Atvērt preci"'),
('<h2>Real discounts right now</h2>','<h2>Īstas atlaides šobrīd</h2>'),

('aria-label="Filters"><div class="fhead"><h2>Filters</h2><button data-act="fclose">Close</button></div><div id="fin"></div><button class="fshow" data-act="fclose" id="fshow">Show results</button>','aria-label="Filtri"><div class="fhead"><h2>Filtri</h2><button data-act="fclose">Aizvērt</button></div><div id="fin"></div><button class="fshow" data-act="fclose" id="fshow">Rādīt rezultātus</button>'),
('<h2 id="rtitle">All products</h2><button id="fbtn" data-act="fopen">Filters</button>','<h2 id="rtitle">Visas preces</h2><button id="fbtn" data-act="fopen">Filtri</button>'),
('<label for="sort" class="hint">Sort</label><select id="sort"><option value="pop">Most shops first</option><option value="door">Lowest price</option><option value="disc">Biggest real discount</option><option value="match">Best photo match</option></select>',
 '<label for="sort" class="hint">Kārtot</label><select id="sort"><option value="pop">Visvairāk veikalu</option><option value="door">Zemākā cena</option><option value="disc">Lielākā īstā atlaide</option><option value="match">Līdzīgākais foto</option></select>'),

('<h2 id="shopsh">Shops with live prices</h2>','<h2 id="shopsh">Veikali ar aktuālām cenām</h2>'),
('<p class="hint" style="margin:-6px 0 18px;max-width:70ch">We check these shops\' prices on their Latvian websites every morning.</p>',
 '<p class="hint" style="margin:-6px 0 18px;max-width:70ch">Šo veikalu cenas katru rītu pārbaudām to Latvijas mājaslapās.</p>'),
('<b>Run a shop?</b><p>List your products on kaapa for free. Send the same XML feed you already use for salidzini.lv, kurpirkt.lv or Google Shopping, and your prices update every morning.</p></div><a href="https://github.com/maliskoo/kaapa-lv/issues/new?title=Add%20my%20shop&amp;body=Shop%20name%3A%0AFeed%20address%3A%0AFeed%20format%20(salidzini%20%2F%20kurpirkt%20%2F%20google)%3A" target="_blank" rel="noopener">Add my shop</a>',
 '<b>Tev ir veikals?</b><p>Pievieno savas preces kaapa.lv bez maksas. Atsūti to pašu XML plūsmu, ko jau sūti uz salidzini.lv, kurpirkt.lv vai Google Shopping, un cenas atjaunosies katru rītu.</p></div><a href="mailto:oskarsmalisko@gmail.com?subject=Pievienot%20veikalu%20kaapa.lv&amp;body=Veikala%20nosaukums%3A%0APl%C5%ABsmas%20adrese%3A%0AForm%C4%81ts%20(salidzini%20%2F%20kurpirkt%20%2F%20google)%3A">Pievienot veikalu</a>'),

('<h3>Sections</h3><ul><li><a href="en.html">Clothes and shoes</a></li><li><a href="elektronika.html">Electronics</a></li><li><a href="riepas.html">Tyres</a></li><li><a href="skaistums.html">Beauty</a></li><li><a href="k/index.html">All categories</a></li><li><a href="cenu-kritumi.html">Price drops</a></li></ul>','<h3>Sadaļas</h3><ul><li><a href="./">Apģērbi un apavi</a></li><li><a href="elektronika.html">Elektronika</a></li><li><a href="riepas.html">Riepas</a></li><li><a href="skaistums.html">Skaistums</a></li><li><a href="k/index.html">Visas kategorijas</a></li><li><a href="cenu-kritumi.html">Cenu kritumi</a></li></ul>'),


('<dialog class="pd" id="pd" aria-label="Product"><button class="xbtn" data-act="close" aria-label="Close">×</button>','<dialog class="pd" id="pd" aria-label="Prece"><button class="xbtn" data-act="close" aria-label="Aizvērt">×</button>'),
('© 2027 kaapa. All rights reserved. Brand names and product photos belong to their owners.','© 2027 kaapa. Visas tiesības aizsargātas. Zīmolu nosaukumi un preču foto pieder to īpašniekiem.'),
('aria-label="Previous item"','aria-label="Iepriekšējā prece"'),('aria-label="Next item"','aria-label="Nākamā prece"'),
('aria-label="Saved items and alerts"><div class="drin"','aria-label="Saglabātie un brīdinājumi"><div class="drin"'),
# ---- JS
("const CATN={shoes:'Sneakers',jeans:'Jeans',jacket:'Jackets',hoodie:'Hoodies',apparel:'Other'};","const CATN={shoes:'Apavi',jeans:'Džinsi',jacket:'Jakas',hoodie:'Džemperi',apparel:'Citi'};\nconst CLV={white:'balta',black:'melna',grey:'pelēka',navy:'tumši zila',blue:'zila',green:'zaļa',beige:'bēša',red:'sarkana',brown:'brūna',pink:'rozā',yellow:'dzeltena',orange:'oranža',purple:'violeta',multi:'daudzkrāsaina',cream:'krēmkrāsa',indigo:'indigo',rinse:'tumši zila',stone:'gaiša'};\nconst col=c=>String(c||'').split('/').map(x=>CLV[x.trim().toLowerCase()]||x).join(' / ');"),
("hudijs:'hoodie',hoody:'hoodie'};","hudijs:'hoodie',hoody:'hoodie',apavi:'shoes',dzemperis:'hoodie',dzemperi:'hoodie',jakas:'jacket',kurpes:'shoes',bals:'white',balti:'white',melni:'black',sarkans:'red',sarkana:'red',bezs:'beige',besa:'beige',bruns:'brown',zala:'green',zali:'green',peleki:'grey',peleka:'grey',roza:'pink'};"),
("const SW={white:'#f4f3ef',black:'#1c1c1e',navy:'#24305a',grey:'#8d8d92',green:'#4f6a45',blue:'#5e7fae'};","const SW={white:'#f4f3ef',black:'#1c1c1e',navy:'#24305a',grey:'#8d8d92',green:'#4f6a45',blue:'#5e7fae',beige:'#c8b79a',red:'#a3242f',brown:'#6b4a33',pink:'#e7b7c0',yellow:'#e3c34f',orange:'#e07b39',purple:'#7a5b9a'};"),
("const TIER={A:'Barcode match',B:'Article no. match',N:'At this shop'};","const TIER={A:'Sakrīt svītrkods',B:'Sakrīt artikula nr.',N:'Šajā veikalā'};"),
("d.toLocaleDateString('en-GB',","d.toLocaleDateString('lv-LV',"),
("shipTxt='+ '+eur(dl.fee)+' delivery'}else shipTxt='delivery fee under '+eur(dl.freeOver)}else if(dl.freeOver!=null)shipTxt='free delivery';","shipTxt='+ '+eur(dl.fee)+' piegāde'}else shipTxt='maksas piegāde pasūtījumiem līdz '+eur(dl.freeOver)}else if(dl.freeOver!=null)shipTxt='bezmaksas piegāde';"),
("function fresh(o){if(o.inStock===false)return['old','Sold out at the last check'];if(o.how==='search')return['old','Seen in search results, check today\\'s price'];if(o.sale)return['old','The shop is having a sale, the price may have changed'];if(!o.checked)return['old','Date unknown'];const d=pd(o.checked),age=Math.round((pd(today)-d)/864e5);return[age>7?'old':'',`Checked ${age<=0?'today':age===1?'yesterday':fmtD(d)}`]}",
 "function fresh(o){if(o.inStock===false)return['old','Pēdējās pārbaudes laikā izpārdots'];if(o.how==='search')return['old','Redzēts meklēšanas rezultātos, pārbaudi šodienas cenu'];if(o.sale)return['old','Veikalā ir izpārdošana, cena var būt jau cita'];if(!o.checked)return['old','Datums nav zināms'];const d=pd(o.checked),age=Math.round((pd(today)-d)/864e5);return[age>7?'old':'',`Pārbaudīts ${age<=0?'šodien':age===1?'vakar':fmtD(d)}`]}"),
("alt=\"${esc(p.brand+' '+p.name+', '+p.color)}\" loading","alt=\"${esc(p.brand+' '+p.name+', '+col(p.color))}\" loading"),
("role=\"img\" aria-label=\"${esc(p.brand+' '+p.name+', '+p.color)}\"","role=\"img\" aria-label=\"${esc(p.brand+' '+p.name+', '+col(p.color))}\""),
("const hay=norm(`${p.brand} ${p.name} ${p.color} ${p.code}","const hay=norm(`${p.brand} ${p.name} ${p.color} ${col(p.color)} ${p.code}"),
("<h3>Category</h3>","<h3>Kategorija</h3>"),
('<label for="fmax">Price up to <span id="fmaxv">${F.max>=400?\'any\':\'€\'+F.max}</span></label>','<label for="fmax">Maksimālā cena: <span id="fmaxv">${F.max>=400?\'jebkura\':F.max+\'\\u00a0€\'}</span></label>'),
("<h3>Brand</h3>","<h3>Zīmols</h3>"),("<h3>Colour</h3>","<h3>Krāsa</h3>"),
("><span style=\"background:${SW[c]||'#ccc'}\"></span>${esc(c)}</button>","><span style=\"background:${SW[c]||'#ccc'}\"></span>${esc(col(c))}</button>"),
("<h3>Shops with prices</h3>","<h3>Veikali ar cenām</h3>"),
(">Real discounts only</label>",">Tikai īstas atlaides</label>"),
("$('#rtitle').textContent=photo?'Closest to your photo':F.q?`${N} result${n===1?'':'s'} for \"${F.q}\"`:F.sub?`${SUBN[F.sub]}, ${N}`:F.grp?`${GRPN[F.grp]}, ${N}`:F.cat?`${CATN[F.cat]}, ${N}`:`All products, ${N}`;\n $('#fshow').textContent=`Show ${N} result${n===1?'':'s'}`;","$('#rtitle').textContent=photo?'Līdzīgākais tavam foto':F.q?`„${F.q}”: ${N} ${n%10===1&&n%100!==11?'rezultāts':'rezultāti'}`:F.sub?`${SUBN[F.sub]}, ${N}`:F.grp?`${GRPN[F.grp]}, ${N}`:F.cat?`${CATN[F.cat]}, ${N}`:`Visas preces, ${N}`;\n $('#fshow').textContent=`Rādīt ${N} ${n%10===1&&n%100!==11?'rezultātu':'rezultātus'}`;"),
("act.push(['max','',`Up to €${F.max}`]);","act.push(['max','',`Līdz ${F.max}\\u00a0€`]);"),
("F.colors.forEach(c=>act.push(['color',c,c]));","F.colors.forEach(c=>act.push(['color',c,col(c)]));"),
("if(F.sale)act.push(['sale','','Real discounts']);","if(F.sale)act.push(['sale','','Īstas atlaides']);"),
('aria-label="Remove filter ${esc(l)}"','aria-label="Noņemt filtru ${esc(l)}"'),('<button class="clr" data-act="clear">Clear all</button>','<button class="clr" data-act="clear">Notīrīt visu</button>'),
("<span class=\"cl\">${esc(p.color)}, ${nShopsOf(offs)} shop${nShopsOf(offs)>1?'s':''}</span>","<span class=\"cl\">${esc(col(p.color))}, ${nShopsOf(offs)} ${nShopsOf(offs)%10===1&&nShopsOf(offs)%100!==11?'veikals':'veikali'}</span>"),
("<span class=\"hint\">at ${esc(shopOf(best).name)}</span>","<span class=\"hint\">${esc(shopOf(best).name)}</span>"),
("aria-label=\"Save ${esc(p.brand+' '+p.name)}\"","aria-label=\"Saglabāt ${esc(p.brand+' '+p.name)}\""),

("return ks.length?`<p class=\"hint\">In stock at the last check: ${ks.map(k=>`<b style=\"color:var(--ink)\">${esc(k)}</b>`).join(', ')}. Confirm your size at the shop.</p>`:`<p class=\"hint\">Sizes and stock change by the hour, so pick your size at the shop.</p>`}",
 "return ks.length?`<p class=\"hint\">Pēdējās pārbaudes laikā pieejamie izmēri: ${ks.map(k=>`<b style=\"color:var(--ink)\">${esc(k)}</b>`).join(', ')}. Pirms pirkuma pārbaudi izmēru veikalā.</p>`:`<p class=\"hint\">Izmēri un krājumi mainās katru stundu, tāpēc izmēru izvēlies veikalā.</p>`}"),
("if(h.length<2)return`<p>Price history starts building from ${h.length?fmtD(pd(h[0][0])):'today'}: kaapa records the lowest price every day.</p>`;","if(h.length<2)return`<p>Cenu vēsture tiek veidota kopš ${h.length?fmtD(pd(h[0][0])):'šodienas'}: kaapa katru dienu pieraksta zemāko cenu.</p>`;"),
("return`<p>${now<=lo?'<b style=\"color:var(--ok)\">Lowest price kaapa has seen.</b>':`Now ${eur(now)}. Lowest ${eur(lo)} on ${fmtD(pd(h[loI][0]))}.`}</p>","return`<p>${now<=lo?'<b style=\"color:var(--ok)\">Zemākā cena, ko kaapa ir fiksējis.</b>':`Tagad ${eur(now)}. Zemākā ${eur(lo)} (${fmtD(pd(h[loI][0]))}).`}</p>"),
('aria-label="Price history line"','aria-label="Cenu vēstures līnija"'),
("${DRAFT?'Preview of promo codes from the owner page. Only you see this.':'Example promo codes for this preview. They are not real codes.'}","${DRAFT?'Atlaižu kodu priekšskatījums no īpašnieka lapas. To redzi tikai tu.':'Atlaižu kodu piemēri priekšskatījumam. Tie nav īsti kodi.'}"),
("<span class=\"tag\">${p.offers.length} shop${p.offers.length>1?'s':''}</span>","<span class=\"tag\">${p.offers.length} ${p.offers.length%10===1&&p.offers.length%100!==11?'veikals':'veikali'}</span>"),
("aria-pressed=\"${fav}\" aria-label=\"Save\">","aria-pressed=\"${fav}\" aria-label=\"Saglabāt\">"),
("<div class=\"code\">${p.code?`Article number <b>${esc(p.code)}</b>, `:''}colour <b>${esc(p.color)}</b></div>","<div class=\"code\">${p.code?`Artikula nr. <b>${esc(p.code)}</b>, `:''}krāsa <b>${esc(col(p.color))}</b></div>"),
("<span>cheapest at ${esc(shopOf(best).name)}</span>","<span>lētākā cena, ${esc(shopOf(best).name)}</span>"),
("best.dd.saved?`includes code ${best.dd.pr.code} (−${eur(best.dd.saved)})`:'',best.dd.shipTxt].filter(Boolean).join(', '))||'Shop price'}","best.dd.saved?`ar kodu ${best.dd.pr.code} (−${eur(best.dd.saved)})`:'',best.dd.shipTxt].filter(Boolean).join(', '))||'Veikala cena'}"),
("${fam.length>1?`<div class=\"lab\">Colour</div>","${fam.length>1?`<div class=\"lab\">Krāsa</div>"),
("aria-label=\"${esc(f.color)}\" title=\"${esc(f.color)}\"","aria-label=\"${esc(col(f.color))}\" title=\"${esc(col(f.color))}\""),
("<div class=\"lab\">Size</div>${sizeLine(p)}","<div class=\"lab\">Izmērs</div>${sizeLine(p)}"),
("<button data-act=\"share\">Copy link to this item</button>","<button data-act=\"share\">Kopēt saiti uz preci</button>"),
("<h3>Price history</h3>","<h3>Cenu vēsture</h3>"),
("<h3>${al?'Price alert set':'Price alert'}</h3><label for=\"atgt\">Tell me when the price to my door drops below</label>","<h3>${al?'Cenu brīdinājums ieslēgts':'Cenu brīdinājums'}</h3><label for=\"atgt\">Paziņot, kad cena nokrītas zem</label>"),
("<button type=\"submit\">${al?'Update':'Set alert'}</button>","<button type=\"submit\">${al?'Mainīt':'Ieslēgt'}</button>"),
("<p>${al?`Watching since ${fmtD(new Date(al.ts))}. `:''}You'll see it under Alerts when prices update. Or follow every price drop with the <a href=\"feed.xml\">RSS feed</a>.</p>","<p>${al?`Sekojam kopš ${fmtD(new Date(al.ts))}. `:''}Kad cenas atjaunosies, rezultātu redzēsi sadaļā „Brīdinājumi”. Visiem cenu kritumiem vari sekot arī <a href=\"feed.xml\">RSS plūsmā</a>.</p>"),
("<small>Your kaapa code for</small>","<small>Tavs kaapa kods veikalam</small>"),
("aria-label=\"Close\">×</button></div>\n <div class=\"pmbody\">","aria-label=\"Aizvērt\">×</button></div>\n <div class=\"pmbody\">"),
("${DRAFT?'Preview of your unsaved promo code.':'Example code for this preview, not a real code.'}","${DRAFT?'Tava nesaglabātā koda priekšskatījums.':'Koda piemērs priekšskatījumam, nav īsts kods.'}"),
("<small>Promo code</small>","<small>Atlaižu kods</small>"),
("pr.text||(pr.percent?`−${pr.percent}% at checkout`:'Use at checkout')","pr.text||(pr.percent?`−${pr.percent}% norēķinoties`:'Izmanto norēķinoties')"),
("`<span>Code ${esc(pr.code)}</span><b>−${eur(dd.saved)}</b>`:pr.minSpend&&o.price<pr.minSpend?`<span>Code needs an order of ${eur(pr.minSpend)}+</span><b></b>`:''}${dd.ship?`<span>Delivery</span>","`<span>Kods ${esc(pr.code)}</span><b>−${eur(dd.saved)}</b>`:pr.minSpend&&o.price<pr.minSpend?`<span>Kods derīgs pasūtījumiem no ${eur(pr.minSpend)}</span><b></b>`:''}${dd.ship?`<span>Piegāde</span>"),
("<span class=\"tot\">Your price</span>","<span class=\"tot\">Tava cena</span>"),
(">Copy code & go to ${esc(s.name)}</a>",">Kopēt kodu un atvērt ${esc(s.name)}</a>"),
(">Continue without the code</a>",">Turpināt bez koda</a>"),
("pr.expires?`Valid until ${fmtD(pd(pr.expires))}.`:'',pr.terms||''].filter(Boolean).join(' '))} Paste the code at checkout. kaapa may earn a commission from this link.","pr.expires?`Derīgs līdz ${fmtD(pd(pr.expires))}.`:'',pr.terms||''].filter(Boolean).join(' '))} Ielīmē kodu, norēķinoties veikalā. Par pirkumiem, kas veikti, izmantojot šo saiti, kaapa var saņemt komisiju."),
("<div class=\"warn\">Preference cookies are off, so this list is forgotten when you leave. <button data-act=\"ck-open\">Cookie settings</button></div>","<div class=\"warn\">Izvēļu sīkdatnes ir izslēgtas, tāpēc šis saraksts netiks saglabāts pēc lapas aizvēršanas. <button data-act=\"ck-open\">Sīkdatņu iestatījumi</button></div>"),
("<small>${esc(p.color)}, from ${eur(pr)}</small></button><button class=\"rm\" data-act=\"fav\" data-id=\"${esc(id)}\">Remove</button>","<small>${esc(col(p.color))}, no ${eur(pr)}</small></button><button class=\"rm\" data-act=\"fav\" data-id=\"${esc(id)}\">Noņemt</button>"),
("'<p class=\"hint\">Tap the heart on any product to save it here.</p>'","'<p class=\"hint\">Pieskaries sirsniņai pie preces, lai to saglabātu šeit.</p>'"),
("<small>Below ${eur(a.target)}, now ${eur(n)}</small><span class=\"pill ${ok?'ok':'wait'}\">${ok?'Price reached':'Watching'}</span></button><button class=\"rm\" data-act=\"delalert\" data-v=\"${i}\">Delete</button>","<small>Zem ${eur(a.target)}, tagad ${eur(n)}</small><span class=\"pill ${ok?'ok':'wait'}\">${ok?'Cena sasniegta':'Sekojam'}</span></button><button class=\"rm\" data-act=\"delalert\" data-v=\"${i}\">Dzēst</button>"),
("'<p class=\"hint\">Open a product and set a price alert to watch it here.</p>'","'<p class=\"hint\">Atver preci un ieslēdz cenu brīdinājumu, lai tai sekotu šeit.</p>'"),
("<h2>Your kaapa</h2><button data-act=\"drclose\" aria-label=\"Close\">×</button>","<h2>Tavs kaapa</h2><button data-act=\"drclose\" aria-label=\"Aizvērt\">×</button>"),
(">Saved (${D.fav.length})</button>",">Saglabātie (${D.fav.length})</button>"),(">Alerts (${D.alerts.length})</button>",">Brīdinājumi (${D.alerts.length})</button>"),
("</svg>Cookies on kaapa.lv</h2>","</svg>Sīkdatnes vietnē kaapa.lv</h2>"),
("<p>We need a few cookies to run the site. With your permission we also remember your saved items and price alerts, count visits anonymously, and tell partner shops that you came from kaapa, which earns us a commission. You can change this any time under Cookie settings in the footer. <a href=\"privacy.html\">Privacy policy</a></p>",
 "<p>Dažas sīkdatnes ir nepieciešamas vietnes darbībai. Ar tavu atļauju mēs arī atceramies saglabātās preces un cenu brīdinājumus, anonīmi skaitām apmeklējumus un paziņojam partnerveikaliem, ka pāreja notikusi no kaapa (tā mēs saņemam komisiju). Izvēli vari mainīt jebkurā laikā lapas apakšā, sadaļā „Sīkdatņu iestatījumi”. <a href=\"privacy.html\">Privātuma politika</a></p>"),
("<label><b>Necessary</b><small>Keep the site working and remember this choice.</small><input type=\"checkbox\" checked disabled aria-label=\"Necessary, always on\"></label>","<label><b>Nepieciešamās</b><small>Nodrošina vietnes darbību un atceras šo izvēli.</small><input type=\"checkbox\" checked disabled aria-label=\"Nepieciešamās, vienmēr ieslēgtas\"></label>"),
("<label><b>Preferences</b><small>Remember your saved items and price alerts on this device.</small>","<label><b>Izvēles</b><small>Atceras tavas saglabātās preces un cenu brīdinājumus šajā ierīcē.</small>"),
("<label><b>Analytics</b><small>Anonymous visit counts so we know which features help. Not active yet.</small>","<label><b>Analītika</b><small>Anonīma apmeklējumu skaitīšana, lai zinām, kas noder. Vēl nav aktīva.</small>"),
("<label><b>Partner shops</b><small>Affiliate networks set a cookie when you click to a shop, so the sale is credited to kaapa. Prices stay the same.</small>","<label><b>Partnerveikali</b><small>Partneru tīkli saglabā sīkdatni, kad dodies uz veikalu, lai pirkums tiktu pieskaitīts kaapa. Cenas nemainās.</small>"),
("<button data-act=\"ck-reject\">Reject all</button><button class=\"ghost\" data-act=\"${open?'ck-save':'ck-more'}\">${open?'Save choices':'Settings'}</button><button data-act=\"ck-accept\">Accept all</button>","<button data-act=\"ck-reject\">Noraidīt visas</button><button class=\"ghost\" data-act=\"${open?'ck-save':'ck-more'}\">${open?'Saglabāt izvēli':'Iestatījumi'}</button><button data-act=\"ck-accept\">Pieņemt visas</button>"),
("toast(pref?'Saved. kaapa will remember your lists.':'Saved. Only necessary cookies are used.')","toast(pref?'Saglabāts. kaapa atcerēsies tavus sarakstus.':'Saglabāts. Tiek izmantotas tikai nepieciešamās sīkdatnes.')"),
("<b>Search with a photo</b><p>Upload a photo of clothing or shoes and we find the same model. Or try a shop photo:</p>","<b>Meklē ar foto</b><p>Augšupielādē apģērba vai apavu foto, un mēs atradīsim to pašu modeli. Vari arī izmēģināt ar veikala foto:</p>"),
("</svg>Upload photo</button>","</svg>Augšupielādēt foto</button>"),
("<h3>Compare</h3><label class=\"ck tg\"><input type=\"checkbox\" data-act=\"multi\" ${F.multi?'checked':''}>In 2+ shops<span>","<h3>Salīdzināšana</h3><label class=\"ck tg\"><input type=\"checkbox\" data-act=\"multi\" ${F.multi?'checked':''}>Vairākos veikalos<span>"),
("`<span class=\"sv\">Up to ${eur(sp)} more elsewhere</span>`","`<span class=\"sv\">Citur līdz ${eur(sp)} dārgāk</span>`"),
("alt=\"Your photo\"><div><b>${aiPct&&aiPct<100?`Loading image recognition: ${aiPct}%`:'Recognising the item in your photo…'}</b><p>${aiPct&&aiPct<100?'First time only, about 12 MB. Your photo stays on your device.':'Your photo stays on your device.'}</p>","alt=\"Tavs foto\"><div><b>${aiPct&&aiPct<100?`Ielādē attēlu atpazīšanu: ${aiPct}%`:'Atpazīst preci foto…'}</b><p>${aiPct&&aiPct<100?'Tikai pirmo reizi, apmēram 12 MB. Tavs foto paliek tavā ierīcē.':'Tavs foto paliek tavā ierīcē.'}</p>"),
("<b>That image could not be read.</b><p>Try a JPEG or PNG.</p></div><button class=\"x\" data-act=\"pclear\">Close</button>","<b>Šo attēlu neizdevās nolasīt.</b><p>Pamēģini JPEG vai PNG.</p></div><button class=\"x\" data-act=\"pclear\">Aizvērt</button>"),
("$('#fmaxv').textContent=F.max>=400?'any':'€'+F.max;","$('#fmaxv').textContent=F.max>=400?'jebkura':F.max+'\\u00a0€';"),
("toast('Enter a price');","toast('Ievadi cenu');"),
("toast(alertNow(a)<=a.target?'Alert set, and that price is available now':'Price alert set')","toast(alertNow(a)<=a.target?'Brīdinājums ieslēgts, un šāda cena ir pieejama jau tagad':'Cenu brīdinājums ieslēgts')"),
("toast(i>=0?'Removed from saved':'Saved');","toast(i>=0?'Noņemts no saglabātajiem':'Saglabāts');"),
("toast(ok?`Code ${b.dataset.code} copied. Paste it at checkout.`:'Copy the code above before checkout.')","toast(ok?`Kods ${b.dataset.code} nokopēts. Ielīmē to norēķinoties.`:'Nokopē kodu augstāk pirms norēķiniem.')"),
(".then(()=>toast('Link copied'))",".then(()=>toast('Saite nokopēta'))"),
("photoSearch(svgUrl(p),`Shop photo: ${p.brand} ${p.name}`)","photoSearch(svgUrl(p),`Veikala foto: ${p.brand} ${p.name}`)"),
("toast('Your saved items and alerts were deleted')","toast('Tavas saglabātās preces un brīdinājumi izdzēsti')"),
("const ex={zalando:{code:'EXAMPLE10',text:'−10% on full-price items',percent:10,minSpend:50,expires:'',terms:'Example only.'},ballzy:{code:'EXAMPLE15',text:'−15% on your first order',percent:15,minSpend:null,expires:'',terms:'Example only.'}};",
 "const ex={zalando:{code:'PIEMERS10',text:'−10% precēm bez atlaides',percent:10,minSpend:50,expires:'',terms:'Tikai piemērs.'},ballzy:{code:'PIEMERS15',text:'−15% pirmajam pasūtījumam',percent:15,minSpend:null,expires:'',terms:'Tikai piemērs.'}};"),
("toast('Showing example promo codes')","toast('Rāda atlaižu kodu piemērus')"),
("$('#stamp').textContent='Prices could not load. Please refresh the page.';$('#grid').innerHTML='<div class=\"empty\"><b>Prices could not load</b>Please refresh the page.</div>';","$('#stamp').textContent='Cenas neizdevās ielādēt. Lūdzu, pārlādē lapu.';$('#grid').innerHTML='<div class=\"empty\"><b>Cenas neizdevās ielādēt</b>Lūdzu, pārlādē lapu.</div>';"),
("$('#stamp').textContent=`${P.length.toLocaleString('en-GB')} products, ${nOff.toLocaleString('en-GB')} prices from ${nShops} shops, checked ${upd}`;\n $('#fstamp').textContent=`Prices checked ${upd}. They can change at any time; the shop's price at checkout counts.`;\n $('#gnote').textContent=`Prices are read every morning from the shops' Latvian websites. Last read: ${upd}.`;","$('#stamp').textContent=`${P.length.toLocaleString('lv-LV')} preces, ${nOff.toLocaleString('lv-LV')} cenas no ${nShops} veikaliem, pārbaudīts ${upd}`;\n $('#fstamp').textContent=`Cenas pārbaudītas ${upd}. Tās var mainīties jebkurā brīdī, noteicošā ir cena veikalā norēķinu brīdī.`;\n $('#gnote').textContent=`Cenas katru rītu nolasām veikalu Latvijas mājaslapās. Pēdējo reizi: ${upd}.`;"),
("<div class=\"tags\"><div class=\"nm\">${esc(hp.brand+' '+hp.name)}, ${esc(hp.color)}</div>","<div class=\"tags\"><div class=\"nm\">${esc(hp.brand+' '+hp.name)}, ${esc(col(hp.color))}</div>"),


]
EXTRA = [
    (re.compile(r"const RPT=\{.*?\};\n"), "const RPT={h:'Report a problem',sub:'What is wrong?',item:'Item',pc:[['match','Not the same item'],['price','Wrong price'],['stock','Sold out or unavailable'],['link','Shop link does not work'],['size','Wrong sizes'],['photo','Wrong photo or colour'],['cat','Wrong category or gender'],['other','Other']],sc:[['broken','Page is broken or looks wrong'],['search','Search does not find an item'],['photosearch','Photo search does not work'],['shop','A shop or brand is missing'],['other','Other']],d:'Description (optional)',ph:'For example, which shop and what exactly does not match',send:'Send',cancel:'Cancel',pick:'Pick a category.',ok:'Thank you! Report sent, we will look at it.',fail:'Could not send. Please try again in a moment.',wait:'Report already sent. Wait a moment before the next one.'};\n"),
    (re.compile(r"const col=c=>.*?;\n"), "const col=c=>String(c||'');\n"),
    (re.compile(r"const WHY=w=>.*?;\n"), "const WHY=w=>String(w||'');\n"),
    ('<span>40\u00a0€</span><span>400+\u00a0€</span>','<span>€40</span><span>€400+</span>'),
    ('<meta property="og:locale" content="lv_LV">','<meta property="og:locale" content="en_GB">'),
    ("const MULTIL='Vairākos veikalos',EMPTYQ='„%q” vēl nav mūsu katalogā',EMPTYF='Nekas neatbilst šiem filtriem',EMPTYT='Katalogs aug katru dienu. Pamēģini kādu no šiem:',EMPTYC='Notīrīt filtrus';","const MULTIL='In 2+ shops',EMPTYQ='\u201c%q\u201d is not in our catalogue yet',EMPTYF='Nothing matches these filters',EMPTYT='The catalogue grows every day. Try one of these:',EMPTYC='Clear filters';"),
    ('<p class="autonote">Cenas un preču sasaisti kaapa veic automātiski, tāpēc retos gadījumos iespējamas neatbilstības. Pirms pirkuma pārbaudi preci veikala lapā. <button','<p class="autonote">kaapa finds prices and links products automatically, so the occasional mismatch can happen. Check the item on the shop page before you buy. <button'),
    ("`<div class=\"savep\">Ietaupi ${eur(hiD-nowP)}, salīdzinot ar dārgāko veikalu</div>`","`<div class=\"savep\">Save ${eur(hiD-nowP)} compared with the priciest shop</div>`"),
    ('<div class="stick"><div><small>Lētākā cena</small>','<div class="stick"><div><small>Cheapest price</small>'),
    ('data-shop="${esc(best.shop)}">Uz veikalu</a></div>`;','data-shop="${esc(best.shop)}">Go to shop</a></div>`;'),
    ('data-shop="${esc(best.shop)}">Uz veikalu ${esc(shopOf(best).name)} <span','data-shop="${esc(best.shop)}">Go to ${esc(shopOf(best).name)} <span'),
    ("const LIVEMSG='Cenas atjauninātas: %n preces no %s veikaliem';","const LIVEMSG='Prices updated: %n items from %s shops';"),
    ("FSR={brand:'Meklēt zīmolu',shop:'Meklēt veikalu',none:'Nekas neatbilst'}","FSR={brand:'Search brands',shop:'Search shops',none:'No match'}"),
    ("const SUBN={\"kedas\": \"Kedas\", \"skriesana\": \"Skriešanas apavi\", \"futbols\": \"Futbola apavi\", \"basketbols\": \"Basketbola apavi\", \"zabaki\": \"Zābaki\", \"sandales\": \"Sandales un čības\", \"kurpes\": \"Kurpes\", \"tkrekli\": \"T-krekli un topi\", \"krekli\": \"Krekli\", \"dzemperi\": \"Džemperi un hūdiji\", \"jakas\": \"Jakas un mēteļi\", \"dzinsi\": \"Džinsi\", \"bikses\": \"Bikses\", \"sorti\": \"Šorti\", \"legingi\": \"Legingi\", \"treninterpi\": \"Treniņtērpi\", \"kleitas\": \"Kleitas un svārki\", \"peldkostimi\": \"Peldkostīmi\", \"vela\": \"Apakšveļa un pidžamas\", \"zekes\": \"Zeķes\", \"cepures\": \"Cepures\", \"somas\": \"Somas un mugursomas\", \"cimdi\": \"Cimdi un šalles\", \"jostas\": \"Jostas\", \"brilles\": \"Saulesbrilles\", \"rotaslietas\": \"Rotaslietas\", \"pulksteni\": \"Pulksteņi\", \"citi\": \"Citi\"},SUBG=[[\"apavi\", \"Apavi\", [\"kedas\", \"skriesana\", \"futbols\", \"basketbols\", \"zabaki\", \"sandales\", \"kurpes\"]], [\"apgerbs\", \"Apģērbs\", [\"tkrekli\", \"krekli\", \"dzemperi\", \"jakas\", \"dzinsi\", \"bikses\", \"sorti\", \"legingi\", \"treninterpi\", \"kleitas\", \"peldkostimi\", \"vela\"]], [\"aksesuari\", \"Aksesuāri\", [\"zekes\", \"cepures\", \"somas\", \"cimdi\", \"jostas\", \"brilles\", \"rotaslietas\", \"pulksteni\", \"citi\"]]],STYLEN={sport:'Sporta',casual:'Ikdienas'},VEIDS='Veids',STILS='Stils',STVISI='Visi';","const SUBN={\"kedas\": \"Sneakers\", \"skriesana\": \"Running shoes\", \"futbols\": \"Football boots\", \"basketbols\": \"Basketball shoes\", \"zabaki\": \"Boots\", \"sandales\": \"Sandals and slides\", \"kurpes\": \"Dress shoes\", \"tkrekli\": \"T-shirts and tops\", \"krekli\": \"Shirts\", \"dzemperi\": \"Sweatshirts and hoodies\", \"jakas\": \"Jackets and coats\", \"dzinsi\": \"Jeans\", \"bikses\": \"Trousers\", \"sorti\": \"Shorts\", \"legingi\": \"Leggings\", \"treninterpi\": \"Tracksuits\", \"kleitas\": \"Dresses and skirts\", \"peldkostimi\": \"Swimwear\", \"vela\": \"Underwear and nightwear\", \"zekes\": \"Socks\", \"cepures\": \"Hats and caps\", \"somas\": \"Bags and backpacks\", \"cimdi\": \"Gloves and scarves\", \"jostas\": \"Belts\", \"brilles\": \"Sunglasses\", \"rotaslietas\": \"Jewellery\", \"pulksteni\": \"Watches\", \"citi\": \"Other\"},SUBG=[[\"apavi\", \"Shoes\", [\"kedas\", \"skriesana\", \"futbols\", \"basketbols\", \"zabaki\", \"sandales\", \"kurpes\"]], [\"apgerbs\", \"Clothing\", [\"tkrekli\", \"krekli\", \"dzemperi\", \"jakas\", \"dzinsi\", \"bikses\", \"sorti\", \"legingi\", \"treninterpi\", \"kleitas\", \"peldkostimi\", \"vela\"]], [\"aksesuari\", \"Accessories\", [\"zekes\", \"cepures\", \"somas\", \"cimdi\", \"jostas\", \"brilles\", \"rotaslietas\", \"pulksteni\", \"citi\"]]],STYLEN={sport:'Sport',casual:'Casual'},VEIDS='Type',STILS='Style',STVISI='All';"),
    ("const GENDN={women:'Sievietēm',men:'Vīriešiem',kids:'Bērniem'},KAM='Kam',KAMN='Rāda preces, ko veikals norādījis šai grupai. Unisex preces ir gan sievietēm, gan vīriešiem.',CATALL='Visas',SORTL='Kārtot',KAAPA='Tikai kaapa',PRICEMAX='līdz %s';","const GENDN={women:'Women',men:'Men',kids:'Kids'},KAM='For',KAMN='Shows items the shop marks for this group. Unisex items count for both women and men.',CATALL='All',SORTL='Sort',KAAPA='Only on kaapa',PRICEMAX='up to %s';"),
    ("const OFFT={h:'Cenas %n veikalos',best:'Lētākā',go:'Uz veikalu',code:'Saņemt kodu',was:'bija',avg:'vid.',real:'Īsta atlaide',with:'ar kodu',why:'Kāpēc tā pati prece?',calls:'Veikalā saucas'};","const OFFT={h:'Prices at %n shops',best:'Cheapest',go:'Go to shop',code:'Get the code',was:'was',avg:'avg.',real:'Real discount',with:'with code',why:'Why is it the same item?',calls:'The shop calls it'};"),
    ("const PHT={res:'Rezultāti pēc tava foto',clear:'Notīrīt foto',yours:'Tavs foto'};","const PHT={res:'Results for your photo',clear:'Clear photo',yours:'Your photo'};"),
    ("SZG=['Apģērbs','Apavi','Džinsi, jostasvieta','Citi']","SZG=['Clothing','Shoes','Jeans, waist','Other']"),
    ("const SZ={h:'Izmērs',n:'Rādām preces, kurām izvēlētais izmērs ir pieejams. Preces bez izmēru datiem paliek sarakstā beigās.',u:'Izmērs jāpārbauda veikalā',a:'Izmērs '};","const SZ={h:'Size',n:'Showing items with your size in stock. Items without size data stay at the end of the list.',u:'Check the size at the shop',a:'Size '};"),
    ("toLocaleString('lv-LV')", "toLocaleString('en-GB')"),
    ("const eur=n=>Number(n).toFixed(2).replace('.',',')+'\\u00a0€';", "const eur=n=>'€'+Number(n).toFixed(2);"),
    ("Rādīt vēl (", "Show more ("), ("'Mazāk zīmolu'", "'Fewer brands'"), ("'Visi zīmoli ('", "'All brands ('"),
    ('<link rel="canonical" href="https://kaapa.lv/">', '<link rel="canonical" href="https://kaapa.lv/en.html">'),
    ('<meta property="og:url" content="https://kaapa.lv/">', '<meta property="og:url" content="https://kaapa.lv/en.html">'),
    ('<a href="./" data-lang="lv" lang="lv">LV</a><b aria-current="true">EN</b>', '<b aria-current="true">LV</b><a href="en.html" data-lang="en" lang="en">EN</a>'),
    ("${esc(s.note)}", "${esc(s.note_en||s.note)}"), ("${esc(s.where)}", "${esc(s.where_en||s.where)}"),
    ("const LANG='lv';", "const LANG='en';"),
    ('content:" lētākā";', 'content:" cheapest";'),
    ('href="https://github.com/maliskoo/kaapa-lv/issues/new?title=Add%20my%20shop&amp;body=Shop%20name%3A%0AFeed%20address%3A%0AFeed%20format%20(salidzini%20%2F%20kurpirkt%20%2F%20google)%3A" target="_blank" rel="noopener"',
     'href="mailto:oskarsmalisko@gmail.com?subject=Add%20my%20shop%20to%20kaapa.lv&amp;body=Shop%20name%3A%0AFeed%20address%3A%0AFeed%20format%20(salidzini%20%2F%20kurpirkt%20%2F%20google)%3A"'),
]


def build():
    s = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    miss = [b[:70] for a, b in PAIRS if b not in s]
    if miss:
        print("Latvian text not found (index.html changed? update PAIRS):\n  " + "\n  ".join(miss), file=sys.stderr)
    for a, b in PAIRS:
        s = s.replace(b, a)
    # the language switch is swapped last, so it is written here the way it appears on the Latvian page
    s = s.replace('<b aria-current="true">LV</b><a href="en.html" data-lang="en" lang="en">EN</a>', '<a href="./" data-lang="lv" lang="lv">LV</a><b aria-current="true">EN</b>')
    for a, b in EXTRA:
        if isinstance(a, re.Pattern):
            s = a.sub(lambda m: b, s, count=1)
        elif a.startswith('<a href="./" data-lang'):
            continue
        else:
            s = s.replace(a, b)
    open(os.path.join(ROOT, "en.html"), "w", encoding="utf-8").write(s)
    print("en.html written", "(with gaps)" if miss else "")


if __name__ == "__main__":
    build()
