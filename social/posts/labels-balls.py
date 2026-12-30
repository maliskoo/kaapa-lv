import json,urllib.parse,subprocess,sys,shutil
shutil.copy("out/balls-0.png","out/balls-final.png")
d={"img":"balls","bg":"#f3b8c0","ink":"#3a1220","line":"#3a1220","h":"Tik daudz ir<br>5 % kašmira","sub":"No divdesmit kamoliem kašmirs ir viens.","c":[]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/balls.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
