"""r/<size>.html: one plain page per tyre size for search engines and links, plus r/index.html and sitemap-riepas.xml."""
import html as H, os
from datetime import date
import frame as FR

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SITE, MIN_COMPARED, TOP = "https://kaapa.lv", 5, 40
SEA = {"z": "ziemas", "a": "vissezonas", "v": "vasaras"}


def eur(v):
    return f"{v:.2f}".replace(".", ",") + "\u00a0€"


def usual(offers):
    """Without leftovers priced far above the rest (over 1.6 times the middle price): they would only inflate the saving."""
    mid = offers[(len(offers) - 1) // 2][1]
    return [o for o in offers if o[1] <= 1.6 * mid]


def page(title, desc, path, body):
    e = H.escape
    return (f'<!DOCTYPE html><html lang="lv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#FFC814">'
            f'<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}/r/{path}"><meta property="og:image" content="{SITE}/og.png">'
            f'<link rel="icon" href="../favicon.svg" type="image/svg+xml"><link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@800&family=Inter+Tight:wght@400;600;700&display=swap" rel="stylesheet">'
            f'{FR.CSS}</head><body class="i-ri">{body}{FR.mini_foot("ri")}</body></html>')


def write(meta, sizes):
    rdir = os.path.join(ROOT, "r")
    os.makedirs(rdir, exist_ok=True)
    names = [s["name"] for s in meta["shops"]]
    keep, made = {"index.html"}, []
    for (w, h, d), ts in sorted(sizes.items()):
        rows = []
        for t in ts:
            per = {}
            for o in t["o"]:
                if not (o[4] and o[4] <= date.today().year - 3):
                    per.setdefault(o[0], o)
            if len(per) > 1:
                p = usual(sorted(per.values(), key=lambda o: o[1]))
                if len(p) > 1:
                    rows.append((p[-1][1] - p[0][1], t, p))
        if len(rows) < MIN_COMPARED:
            continue
        rows.sort(key=lambda x: -x[0])
        z, fn = f"{w}/{h} R{d}", f"{w}-{h}-r{d}.html"
        lo = min(p[0][1] for _, _, p in rows)
        tr = "".join(f'<tr><td><b>{H.escape(t["b"])} {H.escape(t["m"])}</b><small>{t["li"]}{t["si"]}{", " + SEA[t["s"]] if t.get("s") in SEA else ""}{", ar radzēm" if "s" in t.get("f", "") else ""}</small></td>'
                     f'<td><b>{eur(p[0][1])}</b><small>{H.escape(names[p[0][0]])}</small></td><td>{eur(p[-1][1])}<small>{H.escape(names[p[-1][0]])}</small></td><td>{eur(g)}</td></tr>' for g, t, p in rows[:TOP])
        body = (f'{FR.mini_top("ri")}<div class="im"><h1>{z} riepu cenas</h1>'
                f'<p>{len(rows)} riepas šajā izmērā pārdod vairāki Latvijas veikali. Lētākā no tām maksā {eur(lo)}.</p><a class="b" href="../riepas.html#{w}-{h}-{d}">Skatīt visas {len(ts)} riepas</a></div></div>'
                f'<main><table><thead><tr><th>Riepa</th><th>Lētāk</th><th>Dārgāk</th><th>Starpība</th></tr></thead><tbody>{tr}</tbody></table></main>')
        with open(os.path.join(rdir, fn), "w", encoding="utf-8") as f:
            f.write(page(f"{z} riepas: cenas {len({o[0] for t in ts for o in t['o']})} Latvijas veikalos | kaapa",
                         f"Salīdzini {z} riepu cenas Latvijas veikalos: {len(rows)} vienādas riepas vairākos veikalos, no {eur(lo)}. Ziemas, vasaras un vissezonas riepas.", fn, body))
        keep.add(fn)
        made.append((d, w, h, fn, z, len(rows)))
    li = "".join(f"<h2>R{d}</h2><ul>" + "".join(f'<li><a href="{fn}">{z}</a></li>' for dd, w, h, fn, z, n in sorted(made) if dd == d) + "</ul>" for d in sorted({m[0] for m in made}))
    with open(os.path.join(rdir, "index.html"), "w", encoding="utf-8") as f:
        f.write(page("Riepu cenas pēc izmēra | kaapa", "Visi riepu izmēri, kuriem salīdzinām cenas Latvijas veikalos.", "index.html",
                     f'{FR.mini_top("ri")}<div class="im"><h1>Riepas pēc izmēra</h1><p>Izmērs ir uzrakstīts uz riepas sāna, piemēram, 205/55 R16.</p></div></div><main>{li}</main>'))
    for f in os.listdir(rdir):
        if f not in keep:
            os.remove(os.path.join(rdir, f))
    with open(os.path.join(ROOT, "sitemap-riepas.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
                "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{date.today()}</lastmod></url>" for u in ["riepas.html", "r/index.html"] + [f"r/{m[3]}" for m in made]) + "</urlset>\n")
    print(f"tyre pages: {len(made)} sizes")
