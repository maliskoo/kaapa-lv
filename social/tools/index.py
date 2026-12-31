"""index of the whole freesound copy: which parquet file and row holds which recording (reads only the small text columns)"""
import requests,io,sys,os,time,json,threading,queue
import pyarrow.parquet as pq
DS="benjamin-paine/freesound-laion-640k";B=f"https://huggingface.co/datasets/{DS}/resolve/main/"
S=requests.Session()
def loc(f):
    while True:
        r=S.head(B+f,allow_redirects=False,timeout=40)
        if r.status_code in(301,302,307,308):
            u=r.headers['location']
            if u.startswith('/'): 
                r=S.head("https://huggingface.co"+u,allow_redirects=False,timeout=40)
                if r.status_code not in(301,302,307,308): time.sleep(20); continue
                u=r.headers['location']
            return u,int(r.headers.get('x-linked-size') or 0)
        if r.status_code==404: raise SystemExit(404)
        time.sleep(30)
class H(io.RawIOBase):
    def __init__(s,f): s.u,s.n=loc(f); s.p=0; s.c=[]; s.n=s.n or int(S.get(s.u,headers={"Range":"bytes=0-0"},timeout=40).headers['content-range'].split('/')[1])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def read(s,k=-1):
        if k is None or k<0: k=s.n-s.p
        if k==0: return b""
        for a,d in s.c:
            if a<=s.p and s.p+k<=a+len(d): r=d[s.p-a:s.p-a+k]; s.p+=k; return r
        m=max(k,1<<17); a=max(0,min(s.p,s.n-m)); 
        for t in range(5):
            try:
                r=S.get(s.u,headers={"Range":f"bytes={a}-{min(s.n,a+m)-1}"},timeout=300); assert r.status_code==206,r.status_code; break
            except Exception as e:
                if t==4: raise
                time.sleep(3)
        s.c=s.c[-6:]+[(a,r.content)]; d=r.content[s.p-a:s.p-a+k]; s.p+=len(d); return d
    def readinto(s,b): d=s.read(len(b)); b[:len(d)]=d; return len(d)
if __name__=="__main__":
    f=[x['rfilename'] for x in S.get(f"https://huggingface.co/api/datasets/{DS}",timeout=60).json()['siblings'] if x['rfilename'].endswith('.parquet')]
    Q=queue.Queue(); [Q.put(x) for x in f if not os.path.exists("/tmp/fs/ix/"+os.path.basename(x)+".json")]; print(len(f),Q.qsize(),flush=True)
    def w():
        while True:
            try: x=Q.get_nowait()
            except queue.Empty: return
            try:
                h=H(x); P=pq.ParquetFile(h); o=[]
                for g in range(P.num_row_groups):
                    t=P.read_row_group(g,columns=["title","description","freesound_id","license"]).to_pydict()
                    o+=[[t["freesound_id"][i],t["title"][i],(t["description"][i] or "")[:160],t["license"][i],g,i] for i in range(len(t["title"]))]
                json.dump(o,open("/tmp/fs/ix/"+os.path.basename(x)+".json","w")); print(x,len(o),P.num_row_groups,h.n>>20,flush=True)
            except Exception as e: print("ERR",x,repr(e)[:160],flush=True); time.sleep(5)
    T=[threading.Thread(target=w) for _ in range(int(sys.argv[1]) if len(sys.argv)>1 else 3)]; [t.start() for t in T]; [t.join() for t in T]
