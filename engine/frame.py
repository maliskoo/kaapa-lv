"""One top bar and one footer for every page. Pages carry the marks <!--top NAME--> ... <!--/top--> and <!--foot NAME--> ... <!--/foot-->;
this writes the current version between them. Change it here, then: python3 engine/frame.py (and engine/make_en.py for the English page)."""
import os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def logo(i):
    s = re.search(r'(<svg viewBox="0 -790 3844 975".*?</svg>)', open(os.path.join(R, "logo.inline.svg"), encoding="utf-8").read(), re.S).group(1)
    return s.replace("kmf", i)
SEC = [("./", "Apģērbi un apavi"), ("elektronika.html", "Elektronika"), ("riepas.html", "Riepas"), ("skaistums.html", "Skaistums")]
SOC = [("Instagram", "https://www.instagram.com/kaapa_latvia/"), ("Facebook", "https://www.facebook.com/profile.php?id=61597585049798"), ("TikTok", "https://www.tiktok.com/@kaapa_latvia"), ("YouTube", "https://www.youtube.com/@kaapa_latvia")]
MAIL = "oskarsmalisko@gmail.com"
def top(cur="", base=""):
    here = lambda u: ' aria-current="page"' if u == cur else ""
    return (f'<header class="kh"><div class="kw"><a class="kl" href="{base}./" aria-label="kaapa, sākums">{logo("kma")}</a>'
            f'<nav class="ks" aria-label="Sadaļas">' + "".join(f'<a href="{base}{u}">{n}</a>' for u, n in SEC) + "</nav>"
            f'<nav class="kn" aria-label="Par vietni"><a href="{base}ka-salidzinam.html"{here("ka-salidzinam.html")}>Kā salīdzinām</a><a href="{base}about.html"{here("about.html")}>Par kaapa</a></nav></div></header>')
THEME = {"apgerbi": "#9e1b32;--ki:#fff", "info": "#9e1b32;--ki:#fff", "elektronika": "#0B1220;--ki:#fff", "riepas": "#FFC814;--ki:#16110f", "skaistums": "#F7B7C6;--ki:#201318"}
def foot(name="info", base=""):
    li = lambda L: "<ul>" + "".join(f"<li>{x}</li>" for x in L) + "</ul>"; a = lambda u, n, x="": f'<a href="{u if "://" in u or u[:1] == "#" or u[:7] == "mailto:" else base + u}"{x}>{n}</a>'
    own = {"apgerbi": [a("k/index.html", "Visas kategorijas"), a("cenu-kritumi.html", "Cenu kritumi")], "riepas": [a("r/index.html", "Riepas pēc izmēra")]}.get(name, [])
    data = [a("privacy.html", "Privātuma politika")] + (['<button data-act="ck-open">Sīkdatņu iestatījumi</button>', '<button data-act="ck-forget">Dzēst saglabātos datus</button>', '<button data-act="report" data-v="">Ziņot par kļūdu</button>'] if name == "apgerbi" else [a(f"mailto:{MAIL}?subject=K%C4%BC%C5%ABda%20kaapa.lv", "Ziņot par kļūdu")])
    return (f'<footer class="kf" style="--kb:{THEME[name]}"><div class="kw"><div class="kg"><div><p>Tieši tā pati prece, tikai lētāk.</p></div>'
            f'<div><h3>Sadaļas</h3>{li([a(u, n) for u, n in SEC] + own)}</div>'
            f'<div><h3>Par kaapa</h3>{li([a("about.html", "Par kaapa"), a("ka-salidzinam.html", "Kā salīdzinām"), a("bot.html", "Kā nolasām cenas"), a("about.html#veikaliem", "Tev ir veikals?")] + data)}</div>'
            f'<div><h3>Seko līdzi</h3>{li([a(u, n, chr(32) + "rel=" + chr(34) + "noopener" + chr(34)) for n, u in SOC])}</div></div>'
            f'<div class="kb"><p>Cenas nolasām un preces salīdzinām automātiski, tāpēc var gadīties kļūda. Der tā cena, kas ir veikalā pirkuma brīdī.{" Ja pērc veikalā, ko atvēri no kaapa.lv, varam par to saņemt komisiju. Cenu secību tā neietekmē." }</p>'
            f'<p>© 2027 kaapa. Visas tiesības aizsargātas. Zīmolu nosaukumi un preču foto pieder to īpašniekiem.{" <span id=" + chr(34) + "fstamp" + chr(34) + "></span>" if name == "apgerbi" else ""}</p></div>'
            f'{logo("kmb").replace("<svg ", "<svg class=" + chr(34) + "km" + chr(34) + " ", 1)}</div></footer>')
def put(s):
    s = re.sub(r"<!--top ?(\S*)-->.*?<!--/top-->", lambda m: f"<!--top {m[1]}-->{top(m[1])}<!--/top-->", s, flags=re.S)
    return re.sub(r"<!--foot (\S+)-->.*?<!--/foot-->", lambda m: f"<!--foot {m[1]}-->{foot(m[1])}<!--/foot-->", s, flags=re.S)
if __name__ == "__main__":
    for f in sorted(os.listdir(R)):
        if f.endswith(".html") and f != "en.html":
            p = os.path.join(R, f); s = open(p, encoding="utf-8").read(); n = put(s)
            if n != s: open(p, "w", encoding="utf-8").write(n); print("frame:", f)
