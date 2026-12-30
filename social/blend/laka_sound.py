"""The rattle for laka-film: every contact of a ball with the glass from laka_sim.py becomes one real tap on a glass bottle (CC0, FSD50K 186531, tapping on a glass bottle),
muffled by the liquid; in the slow part the taps are played slower and deeper. Writes sfx/real/laka-rattle.ogg."""
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample
D=json.load(open('/tmp/laka/poses.json')); a,r=sf.read('/tmp/fsd/w/186531.wav'); a=a.mean(1) if a.ndim>1 else a
taps=[a[int((t-.004)*r):int((t+.30)*r)] for t in (1.49,2.02,2.59,3.71,4.78,5.95,7.05)]; taps=[t/np.abs(t).max() for t in taps]
DUR=11.6; o=np.zeros(int(DUR*r)+r*2); rng=np.random.default_rng(3)
lp=lambda x,f:sosfilt(butter(2,f/(r/2),output='sos'),x); hp=lambda x,f:sosfilt(butter(2,f/(r/2),'high',output='sos'),x)
def slow(t): s=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a)))); return 1-.915*s(1.62,1.86,t)*(1-s(6.25,6.55,t))
last=-1; n=0
H=sorted(D['hits']); 
for t,v in H:
    k=slow(t); gap=.022 if k>.5 else .30
    if t-last<gap or v<2.2: continue
    last=t; n+=1; rate=(1.18+.22*rng.random()) if k>.5 else .30+.05*rng.random()
    x=taps[rng.integers(len(taps))]; y=np.interp(np.arange(0,len(x),rate),np.arange(len(x)),x); y=y*np.exp(-np.arange(len(y))/r*(26 if k>.5 else 7))
    g=min(1,(v/16)**.8)*(1 if k>.5 else .55); y=lp(y,7200 if k>.5 else 2600)*g; i=int(t*r); o[i:i+len(y)]+=y[:len(o)-i]
    if k<=.5: last+=0
# the liquid itself: soft low swash while it is thrown about
nz=lp(rng.standard_normal(len(o)),520); nz/=np.abs(nz).max(); T=np.arange(len(o))/r; env=np.interp(T,[0,1.4,1.55,1.8,2.2,6.2,6.6,7.8,8.2,20],[0,0,.5,.35,.10,.10,.5,.5,0,0])*(.55+.45*np.sin(2*np.pi*7.6*T)); o+=nz*env*.10
o=hp(o,140)[:int(DUR*r)]; o/=np.abs(o).max()*1.05; sf.write('/tmp/laka/rattle.wav',o,r); print(n,'taps')
