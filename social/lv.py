"""python3 lv.py [KEY..]: Latvian check of captions.json. Spelling with the LibreOffice/Hunspell dictionary, plus the phrases we do not want. A person (or Claude) still reads every caption aloud once."""
import json, os, re, sys, urllib.request
from spylls.hunspell import Dictionary            # pip install spylls
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = "/tmp/lv"; os.makedirs(DIR, exist_ok=True)
for f in ("lv_LV.aff", "lv_LV.dic"):
    if not os.path.exists(f"{DIR}/{f}"): urllib.request.urlretrieve(f"https://raw.githubusercontent.com/LibreOffice/dictionaries/master/lv_LV/{f}", f"{DIR}/{f}")
d = Dictionary.from_files(f"{DIR}/lv_LV"); C = json.load(open(f"{HERE}/captions.json")); OK = set("viedpulksteņa viedpulkstenis Līplentei kaapa kaapā Kaapa Modivo Weekend Zalando Euronics Multicore Vero Moda Tessa Elliana Samsung About You Liu Jo Jane OUTPUT SSD USB DOT AA MU PG bingo špikeri špikeri cm TB".split()) | {"eskalatora", "eskalators"}
BAD = [(r"\bne\b[^.]*, bet\b", "ne X, bet Y"), (r"[\u2013\u2014]", "dash"), (r"[\u0400-\u04ff]", "Cyrillic letter"), (r"  ", "double space"), (r"\bdžinsas\b", "write džinsi"), (r"kaapa\.lv", "web address")]
bad = 0
for k in sys.argv[1:] or C:
    t = C[k]; w = [x for x in re.findall(r"[A-Za-zĀ-ž]+", re.sub(r"#\S+", "", t)) if len(x) > 1 and x not in OK and not d.lookup(x)]; r = [n for p, n in BAD if re.search(p, t)]; s = [len(x.split()) for x in re.split(r"[.!?]\s", re.sub(r"#\S+", "", t)) if x.strip()]
    if w or r or max(s) > 22: bad += 1; print(k, "| unknown:", w, "|", r, "| longest sentence", max(s))
print(len(C), "captions,", bad, "to look at")
