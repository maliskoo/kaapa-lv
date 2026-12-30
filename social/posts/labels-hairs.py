import json,urllib.parse,subprocess,sys,shutil
shutil.copy("out/hairs-0.png","out/hairs-final.png")
d={"img":"hairs","bg":"#ffc814","ink":"#16140c","line":"#16140c","h":"Kāpēc jaunai riepai<br>ir gumijas matiņi?","sub":"Kad riepu veido formā, gaiss iziet pa sīkiem caurumiņiem.<br>Tajos ieplūst arī gumija, un paliek matiņi.","c":[]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/hairs.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
