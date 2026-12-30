import json,urllib.parse,subprocess,sys,shutil
shutil.copy("out/ruler-0.png","out/ruler-final.png")
d={"img":"ruler","bg":"#2f54e6","ink":"#ffffff","line":"#ffffff","h":"1 TB un 931 GB<br>ir viens un tas pats","sub":"Ražotājs skaita pa 1000, bet Windows skaita pa 1024.","c":[]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/ruler.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
