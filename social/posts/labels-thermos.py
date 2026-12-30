import json,urllib.parse,subprocess,sys,shutil
shutil.copy("out/thermos-0.png","out/thermos-final.png")
d={"img":"thermos","bg":"#ffd06b","ink":"#14281f","line":"#14281f","h":"Kā strādā termoss","elbow":34,"c":[
["l","vāciņš, no kura<br>var arī dzert",.372,.215,.215],["l","vara kārtiņa<br>atstaro siltumu<br>atpakaļ",.388,.50,.43],["l","tēja",.47,.70,.70],
["r","ar putām<br>pildīts korķis",.545,.315,.225],["r","silikona gredzeni,<br>lai tēja netek ārā",.577,.347,.347],["r","te nav gaisa,<br>tāpēc siltums<br>netiek cauri",.641,.60,.56],["r","ārsiena",.666,.80,.80]]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/thermos.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
