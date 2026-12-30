import json,urllib.parse,subprocess,sys,shutil
shutil.copy("out/jar-0.png","out/jar-final.png")
d={"img":"jar","bg":"#37b5ad","ink":"#0d2e2d","line":"#0d2e2d","h":"Ko nozīmē zīmes<br>uz krēma burciņas","elbow":34,"c":[
["l","12 mēneši pēc<br>atvēršanas",.349,.572,.275],["r","burciņās vidēji ir<br>vismaz 50 ml",.486,.481,.275],["r","ražošanas<br>partijas numurs",.517,.689,.885]]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/jar.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
