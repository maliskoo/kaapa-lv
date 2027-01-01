"""One top bar and one footer for every page. Pages carry the marks <!--top NAME--> ... <!--/top--> and <!--foot NAME--> ... <!--/foot-->;
this writes the current version between them. Change it here, then: python3 engine/frame.py (and engine/make_en.py for the English page)."""
import os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def logo(i):
    s = re.search(r'(<svg viewBox="0 -790 3844 975".*?</svg>)', open(os.path.join(R, "logo.inline.svg"), encoding="utf-8").read(), re.S).group(1)
    return s.replace("kmf", i)
SEC = [("./", "Apģērbi un apavi"), ("elektronika.html", "Elektronika"), ("riepas.html", "Riepas"), ("skaistums.html", "Skaistums")]
SOC = [("Instagram", "https://www.instagram.com/kaapa_latvia/"), ("Facebook", "https://www.facebook.com/profile.php?id=61597585049798"), ("TikTok", "https://www.tiktok.com/@kaapa_latvia"), ("YouTube", "https://www.youtube.com/@kaapa_latvia")]
RPT = '<button type="button" data-report>Ziņot par kļūdu</button>'
def top(cur="", base=""):
    here = lambda u: ' aria-current="page"' if u == cur else ""
    return (f'<header class="kh"><div class="kw"><a class="kl" href="{base}./" aria-label="kaapa, sākums">{logo("kma")}</a>'
            f'<nav class="ks" aria-label="Sadaļas">' + "".join(f'<a href="{base}{u}">{n}</a>' for u, n in SEC) + "</nav>"
            f'<nav class="kn" aria-label="Par vietni"><a href="{base}ka-salidzinam.html"{here("ka-salidzinam.html")}>Kā salīdzinām</a><a href="{base}about.html"{here("about.html")}>Par kaapa</a></nav></div></header>')
_AP = "light-dark(#f7ebe7,#23171a);--ki:light-dark(#16110f,#f4efed);--km:light-dark(#9e1b32,#c22f49)"
THEME = {"apgerbi": _AP, "info": _AP, "elektronika": "#0B1220;--ki:#fff", "riepas": "#fdf4d9;--ki:#1D1F22;--km:#FFC814;--kl:10px solid #FFC814", "skaistums": "#F7B7C6;--ki:#201318"}   # the foot of a page has the colour of its top
def foot(name="info", base=""):
    li = lambda L: "<ul>" + "".join(f"<li>{x}</li>" for x in L) + "</ul>"; a = lambda u, n, x="": f'<a href="{u if "://" in u or u[:1] == "#" or u[:7] == "mailto:" else base + u}"{x}>{n}</a>'
    own = {"apgerbi": [a("k/index.html", "Visas kategorijas"), a("cenu-kritumi.html", "Cenu kritumi")], "riepas": [a("r/index.html", "Riepas pēc izmēra")]}.get(name, [])
    data = [a("privacy.html", "Privātuma politika")] + (['<button data-act="ck-open">Sīkdatņu iestatījumi</button>', '<button data-act="ck-forget">Dzēst saglabātos datus</button>', '<button data-act="report" data-v="">Ziņot par kļūdu</button>'] if name == "apgerbi" else [RPT])
    return (f'<footer class="kf" style="--kb:{THEME[name]}"><div class="kw"><div class="kg"><div><p>Tieši tā pati prece, tikai lētāk.</p></div>'
            f'<div><h3>Sadaļas</h3>{li([a(u, n) for u, n in SEC] + own)}</div>'
            f'<div><h3>Par kaapa</h3>{li([a("about.html", "Par kaapa"), a("ka-salidzinam.html", "Kā salīdzinām"), a("ka-tas-strada.html", "Kā tas strādā"), a("bot.html", "Kā nolasām cenas"), a("about.html#veikaliem", "Tev ir veikals?")] + data)}</div>'
            f'<div><h3>Seko līdzi</h3>{li([a(u, n, chr(32) + "rel=" + chr(34) + "noopener" + chr(34)) for n, u in SOC])}</div></div>'
            f'<div class="kb"><p>Cenas nolasām un preces salīdzinām automātiski, tāpēc var gadīties kļūda. Der tā cena, kas ir veikalā pirkuma brīdī.{" Ja pērc veikalā, ko atvēri no kaapa.lv, varam par to saņemt komisiju. Cenu secību tā neietekmē." }</p>'
            f'<p>© 2027 kaapa. Visas tiesības aizsargātas. Zīmolu nosaukumi un preču foto pieder to īpašniekiem.{" <span id=" + chr(34) + "fstamp" + chr(34) + "></span>" if name == "apgerbi" else ""}</p></div>'
            f'{logo("kmb").replace("<svg ", "<svg class=" + chr(34) + "km" + chr(34) + " ", 1)}</div></footer>' + ("" if name == "apgerbi" else f'<script src="{base}report.js?v=1" defer></script>'))
CSS = '<link rel="stylesheet" href="../frame.css?v=1"><link rel="stylesheet" href="../item.css?v=2">'
def mini_top(sec):
    """short bar for the generated pages (they are many, so every byte counts): sec = ap, el, ri, sk"""
    cur = dict(ap="./", el="elektronika.html", ri="riepas.html", sk="skaistums.html")[sec]; img = "logo.svg" if sec == "ap" else "logo-white.svg"
    return (f'<div class="ih"><div class="bar"><a href="../" aria-label="kaapa, sākums"><img src="../{img}" alt="kaapa" width="123" height="31"></a><div class="secsw" role="navigation" aria-label="Sadaļas">'
            + "".join(f'<a href="../{"" if u == "./" else u}"{" aria-current=" + chr(34) + "true" + chr(34) if u == cur else ""}>{n if u != "./" else "Apģērbi<span class=" + chr(34) + "ua" + chr(34) + "> un apavi</span>"}</a>' for u, n in SEC) + "</div></div>")
def mini_foot(sec):
    own = dict(ap=[("k/index.html", "Visas kategorijas"), ("cenu-kritumi.html", "Cenu kritumi")], el=[], ri=[("r/index.html", "Riepas pēc izmēra")], sk=[])[sec]
    return ('<footer class="if"><div><nav>' + "".join(f'<a href="../{u}">{n}</a>' for u, n in own + [("about.html", "Par kaapa"), ("ka-salidzinam.html", "Kā salīdzinām"), ("privacy.html", "Privātuma politika")]) + f'<a href="{SOC[0][1]}">Instagram</a>{RPT}</nav>'
            '<p>Cenas nolasām un preces salīdzinām automātiski, tāpēc var gadīties kļūda. Der tā cena, kas ir veikalā pirkuma brīdī. Ja pērc caur kaapa.lv, varam saņemt komisiju. Cenu secību tā neietekmē.</p>'
            '<p>© 2027 kaapa. Visas tiesības aizsargātas. Zīmolu nosaukumi un preču foto pieder to īpašniekiem.</p></div></footer><script src="../report.js?v=1" defer></script>')
def axis(prices):
    """every shop's price as a dot on one line, cheapest first"""
    a, z = prices[0], prices[-1]
    return '<div class="ax" aria-hidden="true">' + "".join(f'<i style="left:{(v - a) / (z - a) * 100:.0f}%"></i>' for v in prices) + "</div>" if z - a >= .5 else ""
def put(s):
    b = "/" if "<!--top /404-->" in s else ""        # the error page is shown at any address, so its links start from the root
    s = re.sub(r"<!--top ?(\S*)-->.*?<!--/top-->", lambda m: f"<!--top {m[1]}-->{top(m[1], b)}<!--/top-->", s, flags=re.S)
    return re.sub(r"<!--foot (\S+)-->.*?<!--/foot-->", lambda m: f"<!--foot {m[1]}-->{foot(m[1], b)}<!--/foot-->", s, flags=re.S)
if __name__ == "__main__":
    for f in sorted(os.listdir(R)):
        if f.endswith(".html") and f != "en.html":
            p = os.path.join(R, f); s = open(p, encoding="utf-8").read(); n = put(s)
            if n != s: open(p, "w", encoding="utf-8").write(n); print("frame:", f)
