"""Two quick sprays, one slow one seen from the inside, two quick ones: python3 blend/perfume_sound.py SPRAY.ogg GURGLE.wav CLICK.ogg OUT.wav (CC0, FSD50K 344664, 411761, 412546). Times as PR in posts/perfume-film.html"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR=48000; D=13; n=SR*D; t=np.arange(n)/SR; rng=np.random.default_rng(6)
def rd(p):
    x,r=sf.read(p); x=x.mean(1) if x.ndim>1 else x; x=resample_poly(x,SR,r) if r!=SR else x; return x/np.abs(x).max()
F=lambda s,f,k,o=2: sosfilt(butter(o,f,k,fs=SR,output="sos"),s); ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
sp,gu,ck=map(rd,sys.argv[1:4]); y=np.zeros(n); e=np.convolve(np.abs(sp),np.ones(480)/480,"same"); a0=int(np.argmax(e>.12*e.max())); sp=sp[max(0,a0-200):]
def put(at,x,g):
    i=int(at*SR); j=min(n,i+len(x)); y[i:j]+=x[:j-i]*g
PR=[[.55,.72,1.05,1.35],[3.7,6.1,6.9,9.3],[10.45,10.62,10.9,11.2],[11.45,11.62,11.95,12.3]]
for a,b,c,d in PR:
    if b-a<1:
        x=sp[:int(.62*SR)].copy(); x*=np.minimum(1,np.arange(len(x))/SR/.004)*(1-ss(.34,.62,np.arange(len(x))/SR)); put(a+.02,x,1.); put(b-.02,F(ck[:int(.08*SR)],2600,"low"),.35); put(d-.05,F(ck[:int(.08*SR)],1800,"low"),.22)
    else:
        w=np.arange(int((b-a+.5)*SR))/SR; st=sp[int(.045*SR):int(.215*SR)]; st=st/np.convolve(np.abs(st),np.ones(1200)/1200,"same").clip(.02); st/=np.abs(st).max(); k=len(st); ph=(np.arange(len(w))*.30)%(k-1); xf=np.interp(ph,np.arange(k),st); xs=np.interp((ph+k/2)%(k-1),np.arange(k),st); m=np.sin(np.pi*ph/(k-1))**2; x=xf*np.sqrt(m)+xs*np.sqrt(1-m)   # the same hiss, slower and without a seam
        x=F(F(x,120,"high"),2600,"low")*ss(.35,.9,w)*(1-ss(b-a-.1,b-a+.45,w)); put(a,x,.55); put(a-.02,F(ck[:int(.1*SR)],900,"low"),.5); put(b,F(ck[:int(.1*SR)],700,"low"),.45)
        q=np.interp(np.arange(int((d-c)*SR))*.8+SR*7.2,np.arange(len(gu)),gu); w=np.arange(len(q))/SR; put(c,F(F(q,140,"high"),2300,"low")*ss(0,.5,w)*(1-ss(d-c-.5,d-c,w)),1.05)      # the pump drinks
        for z in np.linspace(c+.15,d-.25,7): put(z,F(ck[:int(.06*SR)],1500,"low"),.05)
y=F(y,70,"high"); y*=np.clip((D-t)/.3,0,1); sf.write(sys.argv[4],(y/np.abs(y).max()*.8).astype(np.float32),SR)
