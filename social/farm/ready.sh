# ready.sh RUN... : for every film of a run, how many of its parts are done, what is drawing now, what failed (all jobs, also of long runs)
for r in "$@"; do gh run view $r -R maliskoo/kaapa-lv --json status,jobs | python3 -c "
import json,sys,re,collections
d=json.load(sys.stdin); c=collections.OrderedDict(); now=[]; bad=[]
for j in d['jobs']:
    m=re.search(r'\((.+)\)',j['name']); n=m[1] if m else j['name']; s=n.split(',')[0].strip() if ',' in n else re.sub(r'-\d+$','',n)
    k=c.setdefault(s,[0,0]); k[1]+=1; k[0]+=j['conclusion']=='success'
    if j['status']=='in_progress': now.append(n)
    if j['conclusion'] in('failure','cancelled'): bad.append(n)
print('$r',d['status'],' '.join(f'{s}:{a}/{b}' for s,(a,b) in c.items()),'| now:',' ; '.join(now),'| failed:',' ; '.join(bad))"; done
