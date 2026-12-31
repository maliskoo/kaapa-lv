"""lib.py find 'regex' ['regex' ...] : public domain recordings by title/description  |  lib.py get ID ... -> /tmp/fs/w/ID.wav
Index of 640 thousand real recordings (benjamin-paine/freesound-laion-640k), built by index.py"""
import json,glob,os,sys,re,pickle,html
P="/tmp/fs/all.pkl"
if not os.path.exists(P):
    A={}
    for f in glob.glob("/tmp/fs/ix/*.json"):
        for i,t,d,l,g,k in json.load(open(f)):
            if l==0: A[i]=(t or "",html.unescape(d or "").replace("\n"," "),os.path.basename(f)[:-5],g,k)
    pickle.dump(A,open(P,"wb"))
A=pickle.load(open(P,"rb"))
if sys.argv[1]=="find":
    print(len(A),"CC0")
    for rx in sys.argv[2:]:
        print("==",rx); r=re.compile(rx,re.I); n=0
        for i,(t,d,*_) in sorted(A.items(),key=lambda x:(not r.search(x[1][0]),x[0])):
            if r.search(t+" "+d): print(i,"|",t[:55],"|",d[:130]); n+=1
            if n>=int(os.environ.get("N",40)): break
else:
    sys.path.insert(0,"/tmp/fs"); from index import H; import pyarrow.parquet as pq
    os.makedirs("/tmp/fs/w",exist_ok=True)
    for i in map(int,sys.argv[2:]):
        o=f"/tmp/fs/w/{i}.wav"
        if not os.path.exists(o):
            t,d,f,g,k=A[i]; F=pq.ParquetFile(H("data/"+f)); a=F.read_row_group(g,columns=["audio"]).column(0)[k].as_py(); open(o+".x","wb").write(a["bytes"]); os.system(f"ffmpeg -y -v error -i {o}.x -ar 48000 -c:a pcm_s24le {o}; rm {o}.x")
        print(i,os.popen(f"ffprobe -v error -show_entries format=duration:stream=channels -of csv=p=0 {o}").read().split(),A[i][0],"|",A[i][1][:120],flush=True)
