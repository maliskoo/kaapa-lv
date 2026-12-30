import json,urllib.parse,subprocess,sys,shutil
shutil.copy("out/sole-0.png","out/sole-final.png")
d={"img":"sole","bg":"#ffd2b0","ink":"#2b1712","line":"#2b1712","h":"Kas ir kurpes zolē","sub":"Pieci slāņi skriešanas apavos","elbow":30,"c":[
["r","izņemama<br>iekšzole",.70,.262,.262],["r","audums, pie<br>kā šuj virsu",.700,.345,.375],["r","stingra<br>plāksne",.655,.445,.475],["r","mīkstas<br>putas",.700,.520,.575],["r","gumija<br>saķerei",.660,.615,.685]]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/sole.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
