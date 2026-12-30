import json,urllib.parse,subprocess,sys,shutil
shutil.copy("out/scale-0.png","out/scale-final.png")
d={"img":"scale","bg":"#d3c6f5","ink":"#231540","line":"#231540","h":"Viens svars,<br>divas cenas","sub":"Liu Jo zābaki Jane 01, viens un tas pats svītrkods. Cenas 30. decembrī.","c":[]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/scale.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
