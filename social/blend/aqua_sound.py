"""Tyre over the wet glass: a wet road that slows down, water gurgling in the grooves, a soft wet pat for every row of blocks that lands.
python3 blend/aqua_sound.py ROAD.wav GURGLE.wav RUBBER.wav OUT.wav  (CC0, FSD50K 396489, 411761, 335760)"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR=48000; D=13; n=SR*D; t=np.arange(n)/SR; rng=np.random.default_rng(4)
def rd(p):
    x,r=sf.read(p); x=x.mean(1) if x.ndim>1 else x; x=resample_poly(x,SR,r) if r!=SR else x; return x/np.sqrt((x**2).mean())
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
F=lambda s,f,k,o=2: sosfilt(butter(o,f,k,fs=SR,output="sos"),s)
sp=lambda x:(lambda a:a+(470-a)*ss(10.6,12.6,x))(560+(34-560)*ss(.5,2.6,x))      # the same speed as in posts/aqua-film.html
v=sp(t); z=np.cumsum(v)/SR; z0=z[int(4.2*SR)]; z-=z0
road,gur,rub=map(rd,sys.argv[1:4]); q=np.clip(v/560,0,1)**.45
ph=np.cumsum(.22+.78*q)+SR*.4; hiss=np.interp(ph%(len(road)-2),np.arange(len(road)),road)
near=np.exp(-((z+0)/520)**2)                                                      # loudest when it is above the camera
y=(F(F(hiss,160,"high"),4200,"low")*q*.9+F(F(hiss,90,"high"),900,"low")*(1-q)*.42)*(.35+.65*near)
g=np.interp(np.arange(n)*.62+SR*6.5,np.arange(len(gur)),gur); y+=F(F(g,110,"high"),2600,"low")*(1-q)**2*.62*np.clip((t-1.2)/1.5,0,1)
e=np.abs(rub); w=int(.02*SR); e=np.convolve(e,np.ones(w)/w,"same"); pk=[]
while len(pk)<4:
    i=int(e.argmax()); pk.append(i); e[max(0,i-int(.35*SR)):i+int(.35*SR)]=0
front=z+66
for k in range(int(front.min()//37),int(front.max()//37)+1):                      # a row of blocks lands
    i=int(np.searchsorted(front,k*37)); 
    if i<=0 or i>=n-SR or v[i]>150: continue
    p=pk[k%4]; c=rub[max(0,p-900):p+int(.16*SR)]; c=np.interp(np.arange(0,len(c)-1,.5),np.arange(len(c)),c); c=F(F(c,70,"high"),1500,"low"); c*=np.exp(-np.arange(len(c))/SR/.10); j=min(n,i+len(c)); y[i:j]+=c[:j-i]/np.abs(c).max()*1.5
y*=np.clip(t/.05,0,1)*np.clip((D-t)/.5,0,1); sf.write(sys.argv[4],(y/np.abs(y).max()*.8).astype(np.float32),SR)
