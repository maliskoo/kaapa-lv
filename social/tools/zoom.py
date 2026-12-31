import sys,numpy as np,soundfile as sf,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as p
A=sys.argv[2:];fig,ax=p.subplots(len(A),1,figsize=(17,2.6*len(A)),squeeze=False)
for a,s in zip(ax[:,0],A):
    f,b,e=s.split(':');x,r=sf.read(f'/tmp/fs/w/{f}.wav' if '/' not in f else f);x=x.mean(1) if x.ndim>1 else x;b,e=float(b),float(e);x=x[int(b*r):int(e*r)]
    a.specgram(x+1e-7,NFFT=1024,Fs=r,noverlap=768,cmap='magma',vmin=-140,vmax=-60,xextent=(b,e));a.set_ylim(0,14000);c=a.twinx();n=240;m=len(x)//n;env=20*np.log10(np.sqrt((x[:m*n].reshape(m,n)**2).mean(1))+1e-7);c.plot(b+np.arange(m)*n/r,env,'c',lw=.8);c.set_ylim(-100,0);a.set_title(s,fontsize=8,loc='left');a.set_xticks(np.arange(b,e,.1 if e-b<5 else .5));a.tick_params(labelsize=6)
p.tight_layout();p.savefig(sys.argv[1],dpi=68)
