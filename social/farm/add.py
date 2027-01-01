"""add.py FILE.json: {key, lv, tr:{lang:[t,d]}, date, note} -> captions, translations, queue"""
import json,sys,re,os
d=json.load(open(sys.argv[1])); os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); k=d["key"]
def put(p,ins):
    s=open(p).read().rstrip(); assert s.endswith("}"); s=s[:-1].rstrip()+",\n "+ins+"\n}\n"; json.loads(s); open(p,"w").write(s)
c=json.load(open("captions.json")); t=json.load(open("translations.json"))
assert k not in c or c[k]==d["lv"], "name is taken: "+k
if k not in c: put("captions.json", json.dumps(k)+": "+json.dumps(d["lv"],ensure_ascii=False))
need=set(t["cold"]); assert set(d["tr"])==need, need^set(d["tr"])
for l,(a,b) in d["tr"].items(): assert len(a)<=100, (l,len(a))
if k not in t: put("translations.json", json.dumps(k)+": "+json.dumps(d["tr"],ensure_ascii=False))
raw=open("queue.json").read(); q=json.loads(raw); L=[(kk,v) for kk,v in q.items() if isinstance(v,list) and v and isinstance(v[0],list)]
if not any(x[1:3]==["film",k] for _,v in L for x in v if isinstance(x,list)):
    [v for _,v in L if any(x[1:3]==["film","cold"] for x in v)][0].append([d["date"],"film",k,d["note"]]); open("queue.json","w").write(json.dumps(q,ensure_ascii=False,indent=0)+("\n" if raw.endswith("\n") else ""))
print("ok",k)
