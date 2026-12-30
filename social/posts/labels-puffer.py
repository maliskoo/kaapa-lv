import json,urllib.parse,subprocess,sys
d={"img":"puffer","bg":"#bfe0ea","ink":"#10222b","line":"#10222b","h":"Ko nozīmē 80/20","hb":56,"sub":"80 % dūnu, 20 % spalvu. Parasti, jo lielāks pirmais skaitlis,<br>jo jaka siltāka un vieglāka.","elbow":34,"c":[
["r","šuve, te jaka<br>silda vismazāk",.612,.133,.105],["r","dūnas",.605,.255,.255],["r","odere",.668,.455,.395],
["l","blīvs neilons<br>tur dūnas iekšā",.37,.585,.662],["r","dūna silda",.745,.722,.722],["l","spalva<br>tur formu",.338,.763,.795]]}
subprocess.run([sys.executable,"render.py","posts/callouts.html","out/puffer.jpg","1080x1350","0","d="+urllib.parse.quote(json.dumps(d,ensure_ascii=False))],check=True)
