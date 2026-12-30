import json,urllib.parse,subprocess,sys,shutil
shutil.copy("out/pocket-0.png","out/pocket-final.png")
d={"img":"pocket","bg":"#1c2c4a","ink":"#fff4e0","line":"#fff4e0","h":"Kam domāta<br>mazā kabatiņa?","hb":64,"sub":"Kabatas pulkstenim.<br>Tā bija jau pirmajos džinsos 19. gadsimtā.","c":[]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/pocket.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
