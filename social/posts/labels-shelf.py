import json,urllib.parse,subprocess,sys,shutil
shutil.copy("out/shelf-0.png","out/shelf-final.png")
d={"img":"shelf","bg":"#ff9a7d","ink":"#3a0f16","line":"#3a0f16","h":"Ja četri veikali<br>būtu viens plaukts","sub":"ONLY džemperis Elsa, cenas 2026. gada 30. decembrī","c":[]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/shelf.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
