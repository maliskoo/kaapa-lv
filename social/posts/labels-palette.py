import json,urllib.parse,subprocess,sys,shutil
shutil.copy("out/palette-0.png","out/palette-final.png")
d={"img":"palette","bg":"#f7b7c6","ink":"#201318","h":"Kurš tonis ir tavs?","sub":"Kaapā tagad ir arī kosmētika.<br>Izvēlies krāsu un salīdzini cenas.","c":[]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/palette.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
