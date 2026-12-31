"""jumps.py FRAMESDIR : pictures that do not fit between their neighbours (a farm machine now and then swaps plain colours, 1 in 15 did on 31 Dec)
Colour is compared, not shape: movement changes little in the overall colours, a swapped material changes much."""
import sys,os,numpy as np
from PIL import Image
d=sys.argv[1];F=sorted(f for f in os.listdir(d) if f.endswith(('.jpg','.png')));H=[]
for f in F:
    a=np.asarray(Image.open(f'{d}/{f}').convert('RGB').resize((108,192)))//32; h=np.bincount((a[...,0]*64+a[...,1]*8+a[...,2]).ravel().astype(int),minlength=512)/a[...,0].size; H.append(h)
H=np.array(H);R=[]
for i in range(1,len(H)-1): R.append((np.abs(H[i]-(H[i-1]+H[i+1])/2).sum()-.5*np.abs(H[i+1]-H[i-1]).sum(),F[i]))
# a part that goes missing now and then in the same machine's pictures (every 5th, every 15th): small colour groups that fall away and come back
for c in range(512):
    if H[:,c].max()<.002: continue
    for i in range(1,len(H)-1):
        m_=min(H[i-1,c],H[i+1,c])
        if m_>.006 and H[i,c]<.35*m_: R.append((.5+m_-H[i,c],F[i]))
R=[(max(r for r,g in R if g==f_),f_) for f_ in sorted({g for _,g in R})]
m=np.median([r for r,_ in R]); bad=[(round(float(r),3),f) for r,f in R if r>max(.06,m+.06)]
print(len(F),'pictures;','do not fit:',sorted(bad,reverse=True)[:30] or 'none')
