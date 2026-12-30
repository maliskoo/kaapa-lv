"""Nail varnish shaken in its bottle: pigment, clear solvent and two steel balls on a grid. Unit = width of the bottle (about 25 mm).
Writes /tmp/laka/NNN.bin (pigment, light, pearl; bytes) and /tmp/laka/poses.json for posts/laka-film.html. About 10 minutes."""
import numpy as np, json, sys
from scipy.ndimage import map_coordinates, shift, gaussian_filter
from scipy.fft import dctn, idctn
FPS=25; DUR=11.6; N=int(DUR*FPS); H=float(sys.argv[1]) if len(sys.argv)>1 else .008
LO=np.array([-.45,-.46,-.21]); HI=np.array([.45,.52,.21]); S=np.round((HI-LO)/H).astype(int); X,Y,Z=[LO[i]+(np.arange(S[i])+.5)*H for i in range(3)]
GX,GY,GZ=np.meshgrid(X,Y,Z,indexing='ij'); F=np.float32; rng=np.random.default_rng(4)
def noise(sig,seed):
    a=gaussian_filter(np.random.default_rng(seed).standard_normal(S).astype(F),sig/H,mode='wrap'); return a/a.std()
LEVEL=-.185                                                                  # how high the settled pigment stands
def settled(y0=LEVEL,rho=1.,amp=.006,w=.010): return (rho/(1+np.exp((GY-y0-amp*n0)/w))).astype(F)
n0=np.repeat(noise(.07,1)[:,:1,:],S[1],1)
pearl0=(.5+.16*noise(.030,2)+.10*noise(.013,3)).clip(0,1).astype(F)
smooth=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
# film time -> real time: slow in the middle
def speed(t): return 1-.915*smooth(1.62,1.86,t)*(1-smooth(6.25,6.55,t))
W=2*np.pi*3.9; A=1.25; T0=1.46
def pose(tau):                                                               # height, tilt of the bottle at real time tau
    up=smooth(1.02,1.42,tau)*(1-smooth(TE-.02,TE+.42,tau)); amp=smooth(T0,T0+.10,tau)*(1-smooth(TE-.22,TE-.02,tau)); s=A*amp*np.sin(W*(tau-T0)); q=.62*amp*np.sin(W*.78*(tau-T0)+2.2); th=-.06*up+.16*amp*np.sin(W*(tau-T0)*.55+.4)
    return np.array([-np.sin(th)*s+np.cos(th)*q+.10*up,np.cos(th)*s+np.sin(th)*q+1.15*up]),th
ts=np.arange(0,DUR,1/2000); taus=np.concatenate([[0],np.cumsum([speed(t)/2000 for t in ts])]); tau_of=lambda t:float(np.interp(t,np.append(ts,DUR),taus)); TE=tau_of(7.95); FALL=8.75
STEM=(.036,-.10,-.30)                                                        # radius, end of the stem, end of the brush
R=.082; bp=np.array([[-.17,LO[1]+R+.002,.05],[.12,LO[1]+R+.002,-.04]]); bv=np.zeros((2,3)); hits=[]
def effective(tau):                                                          # what the liquid feels inside the bottle: gravity minus the acceleration of the bottle, in the bottle's own axes
    e=.0015; a=(pose(tau+e)[0]-2*pose(tau)[0]+pose(tau-e)[0])/e**2; th=pose(tau)[1]; g=np.array([-a[0],-392-a[1]]); c,s=np.cos(th),np.sin(th); return np.array([c*g[0]+s*g[1],-s*g[0]+c*g[1],0.])
def balls(tau,dt):
    n=max(1,int(np.ceil(dt/.0002))); h=dt/n; tr=[]
    for k in range(n):
        g=effective(tau+k*h)*.87; g[2]=260*np.sin(tau*37+1.)
        for b in range(2):
            v=np.linalg.norm(bv[b]); bv[b]+=h*(g*(1.,.86)[b]-(.42*v+5.)*bv[b]); bp[b]+=h*bv[b]
            for a in range(3):
                l,u=LO[a]+R+.022*(a!=1),HI[a]-R-.022*(a!=1)
                if bp[b,a]<l or bp[b,a]>u:
                    imp=abs(bv[b,a]); bp[b,a]=np.clip(bp[b,a],l,u); bv[b,a]*=-.48; bv[b,(a+1)%3]+=.22*imp*np.sin(tau*911+b*2.3)
                    if imp>1.5: hits.append((tau+k*h,float(imp)))
            d=bp[b].copy(); d[1]=0 if bp[b,1]>STEM[1] else 9; q=np.linalg.norm(d)
            if q<R+STEM[0]:
                nn=d/q; bp[b]+=nn*(R+STEM[0]-q); vn=bv[b]@nn
                if vn<0: bv[b]-=1.3*vn*nn
        d=bp[1]-bp[0]; q=np.linalg.norm(d)
        if q<2*R:
            nn=d/q; m=(2*R-q)/2; bp[0]-=nn*m; bp[1]+=nn*m; vn=(bv[1]-bv[0])@nn
            if vn<0: bv[0]+=.75*vn*nn; bv[1]-=.75*vn*nn; hits.append((tau+k*h,float(-vn)))
        tr.append(bp.copy())
    return tr
den=settled(); prl=pearl0.copy(); V=[np.zeros(S,F) for _ in range(3)]; I=np.indices(S).astype(F)
lam=sum((2*np.cos(np.pi*k/n)-2) for k,n in zip(np.meshgrid(*[np.arange(n) for n in S],indexing='ij'),S)); lam[0,0,0]=1; lam=lam.astype(F)
def samp(f,c): return map_coordinates(f,c,order=1,mode='nearest')
stem=((GX**2+GZ**2<(STEM[0]+.002)**2)&(GY>STEM[1]))|((GX**2+GZ**2<(STEM[0]*1.5)**2)&(GY>STEM[2])&(GY<=STEM[1]))
def step(tau,dt):
    global den,prl
    tr=balls(tau,dt); g=effective(tau+dt/2)
    for a in range(3): V[a]+=(dt*.085*g[a])*(den-den.mean())
    k=float(np.clip(np.abs(g[1]+392)/900,0,1.2)); 
    for b in range(2):
        for q in tr[::max(1,len(tr)//3)]:
            m=np.exp(-np.maximum(np.sqrt((GX-q[b,0])**2+(GY-q[b,1])**2+(GZ-q[b,2])**2)-R,0)/.012); w=m*.55
            for a in range(3): V[a]+=w*(bv[b,a]-V[a])
    for a in range(3): V[a][stem]=0
    for a in range(3):                                                       # nothing goes through the glass
        sl=[slice(None)]*3
        for e in (0,-1): sl[a]=e; V[a][tuple(sl)]=0
    div=sum(np.gradient(V[a],axis=a) for a in range(3)); p=idctn(dctn(div,type=2)/lam,type=2)
    for a in range(3): V[a]-=np.gradient(p.astype(F),axis=a)
    c=[I[a]-dt/H*V[a] for a in range(3)]; f=[I[a]+dt/H*V[a] for a in range(3)]
    def adv(q,sharp):
        n=samp(q,c)
        if not sharp: return n
        e=.5*(q-samp(n,f)); r=n+samp(e,c)                                    # MacCormack, kept between its neighbours
        return np.clip(r,n-.18,n+.18).clip(0,1)
    den=adv(den,True); prl=adv(prl,True); nv=[adv(V[a],False) for a in range(3)]
    for a in range(3): V[a][:]=nv[a]*np.exp(-dt*3.)
def light(q):                                                                # light comes from the left, above and in front
    L=np.array([-.50,.62,.60]); o=q.copy()
    for b in range(2): o=np.maximum(o,((GX-bp[b,0])**2+(GY-bp[b,1])**2+(GZ-bp[b,2])**2<R*R)*.9)
    o=np.maximum(o,stem*.8); T=np.ones(S,F); ds=H/L[2]
    for k in range(S[2]-2,-1,-1): T[:,:,k]=shift(T[:,:,k+1]*np.exp(-24*ds*o[:,:,k+1]),(L[0]/L[2]*-1.*-1.*-1.,-L[1]/L[2]),order=1,mode='nearest')
    return T
def save(i): np.stack([den,light(den),prl],-1).transpose(2,1,0,3).clip(0,1).__mul__(255).astype(np.uint8).tofile(f'/tmp/laka/{i:03d}.bin')
P=[]; tau=0.; mean=float(den.mean())
for i in range(N):
    t=i/FPS; sub=[]
    if t<1.40: idx=0; 
    elif t<8.40: idx=i
    else: idx=i
    t1=tau_of(t); t2=tau_of(t+1/FPS)
    if .98<t<8.6:
        n=max(1,int(np.ceil((t2-t1)/(.0045 if t<6.6 else .0066)))); snap=[bp.copy()]
        if i>int(1.4*FPS)-1 or t>=1.40:
            for k in range(n): step(t1+(t2-t1)*k/n,(t2-t1)/n); snap.append(bp.copy())
        SHT=.12+.58*(1-(1-speed(t+.02))/.915); snap=[np.array(q) for q in snap]; f_=lambda x:(lambda i,u:snap[i]*(1-u)+snap[min(i+1,len(snap)-1)]*u)(int(x),x-int(x))
        sub=[f_(j/12*SHT*(len(snap)-1)) for j in range(12)]
        if t>6.7:
            q=smooth(6.7,8.2,t); m=.10*q; den=(den*(1-m)+mean*m).astype(F)
            if t>7.6: prl=(prl*(1-.04)+pearl0*.04).astype(F)
    else: sub=[bp.copy()]*12; SHT=.5
    if t>=FALL:                                                              # hours pass: the pigment sinks again
        u=np.clip((t-FALL)/(DUR-.25-FALL),0,1); u=1-(1-u)**1.7; y0=HI[1]+.03+(LEVEL-HI[1]-.03)*u; frac=np.clip((y0-LO[1])/(HI[1]-LO[1]),.02,1); r=min(1,mean/frac) if u<1 else 1.
        r=r+(1-r)*smooth(.7,1,u); den=settled(y0,r,.006+.022*4*u*(1-u),.010+.05*(1-u)); prl=(pearl0*u+prl*(1-u)).astype(F)
        k=smooth(.05,.6,u); bp[:]=bp*(1-k)+k*np.array([[-.17,LO[1]+R+.002,.05],[.12,LO[1]+R+.002,-.04]])
    if t<1.40 and i>0: pass
    else: save(i)
    P.append({"f":idx if idx else 0,"tau":[tau_of(t+j/12/FPS*SHT) for j in range(12)],"b":[np.round(s,4).tolist() for s in sub]})
    for j in range(12):
        q,th=pose(P[-1]["tau"][j]); P[-1].setdefault("p",[]).append([round(float(q[0]),4),round(float(q[1]),4),round(float(th),4)])
    if i%20==0: print(i,round(t1,3),round(float(den.min()),3),round(float(den.max()),3),bp.round(2).tolist(),flush=True)
to_film=lambda tau:float(np.interp(tau,taus[:-1],ts))
json.dump({"n":[int(v) for v in S],"lo":LO.tolist(),"hi":HI.tolist(),"r":R,"P":P,"hits":[[round(to_film(a),3),round(b,2)] for a,b in hits]},open('/tmp/laka/poses.json','w'))
