"""logit.py KEY "META date" "colour note" "TikTok date" ["2027-.. hh:mm for youtube"] : plan into log.json, out of queue.json"""
import json,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
k,meta,note,tt=sys.argv[1:5]; p=R+'log.json'; raw=open(p).read(); l=json.loads(raw)
if any(x[0]==meta and x[2]!=k for x in l['scheduled']): sys.exit('that time is taken in log.json: '+str([x for x in l['scheduled'] if x[0]==meta])+', nothing written')
if meta!='-' and not any(x[0]==meta for x in l['scheduled']): l['scheduled'].append([meta,"film",k,note+("; TikTok "+tt if tt!='-' else '')]); l['scheduled'].sort(key=lambda x:x[0])
ty=l['tiktok_youtube']
if tt!='-': d,h=tt.split(); ty.setdefault(d,[]).append(f"{k} (TikTok {h})")
if len(sys.argv)>5: ty['youtube_waiting']['order'].append(f"{k} {sys.argv[5]}")
ind=1 if '\n "' in raw[:400] else 0
open(p,'w').write(json.dumps(l,ensure_ascii=False,indent=ind)+"\n")
q=R+'queue.json'; o=json.load(open(q)); n=0
for kk,v in o.items():
    if isinstance(v,list) and v and isinstance(v[0],list): b=len(v); o[kk]=[x for x in v if x[1:3]!=["film",k]]; n+=b-len(o[kk])
open(q,'w').write(json.dumps(o,ensure_ascii=False,indent=0)+"\n"); print('logged',k,'removed from queue',n)
