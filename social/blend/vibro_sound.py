"""A phone buzzing on a table, slowed down while the camera looks inside: python3 blend/vibro_sound.py BUZZ.wav OUT.wav (CC0, FSD50K 369839). Times as in posts/vibro-film.html"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR=48000; D=13; n=SR*D; t=np.arange(n)/SR
x,r=sf.read(sys.argv[1]); x=x.mean(1) if x.ndim>1 else x; x=resample_poly(x,SR,r) if r!=SR else x
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1)); F=lambda s,f,k,o=2: sosfilt(butter(o,f,k,fs=SR,output="sos"),s)
b=x[int(.46*SR):int(1.28*SR)]; b=b/np.sqrt((b**2).mean()); m=int(.05*SR); w=np.linspace(0,1,m); loop=b[:-m].copy(); loop[:m]=loop[:m]*w+b[-m:]*(1-w); long=np.tile(loop,20)   # one steady buzz, looped without a seam
bz=lambda t:np.maximum.reduce([ss(.16,.21,t)*(1-ss(1.55,1.66,t)),ss(2.15,2.20,t)*(1-ss(10.15,10.28,t)),ss(10.75,10.80,t)*(1-ss(11.75,11.88,t))])
sl=ss(2.7,3.6,t)*(1-ss(9.0,9.8,t)); sp=np.exp(np.log(.10)*sl); ph=np.cumsum(sp); v=np.interp(ph%(len(long)-2),np.arange(len(long)),long)
y=v*(1-sl)**1.5+F(v,900,"low")*sl*.30
# inside: a soft low knock every time the weight turns round, and the hum of the coil under it
Q=np.cumsum(bz(t)*(11.3+(1.55-11.3)*sl))/SR; turn=np.where(np.diff(np.floor(2*Q+.5))>0)[0]; rng=np.random.default_rng(2)
for i in turn:
    if sl[i]<.55: continue
    k=np.arange(int(.22*SR))/SR; c=np.sin(2*np.pi*(74*k+9*np.exp(-k*30)))*np.exp(-k*26)*1.5+F(rng.standard_normal(len(k)),[240,900],"band")*np.exp(-k*60)*.9; j=min(n,i+len(k)); y[i:j]+=c[:j-i]*sl[i]*1.15
    s=F(rng.standard_normal(int(.18*SR)),[1700,3400],"band"); s*=np.sin(np.pi*np.linspace(0,1,len(s)))**2*.10; j=min(n,i+len(s)); y[i:j]+=s[:j-i]*sl[i]   # the slide of the weight
y*=bz(t)**.7; y=F(y,60,"high"); sf.write(sys.argv[2],(y/np.abs(y).max()*.8).astype(np.float32),SR)
