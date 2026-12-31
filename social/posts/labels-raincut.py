import json,subprocess,sys,urllib.parse
d=dict(img="raincut",bg="#cfe0e6",ink="#171216",h="Lietusjaka<br>griezumā",c=[["r","lietus piliens",.435,.375,.335],["r","audums",.672,.545,.485],["r","membrāna",.682,.637,.637],["r","odere",.690,.718,.775]])
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/raincut.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
for k,h,ink,x in (("ink1","Kas tas ir?","#ffffff",{}),("ink2","Un<br>tagad?","#171216",{"hb":212}),("ink3","Suns!","#ffffff",{"ht":36})):
    d=dict(img=k,bg="#e9562f",ink=ink,h=h,c=[],**x); subprocess.run([sys.executable,"render.py","posts/callouts.html",f"out/inkq-{k[-1]}.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
