"""The sparkler as you hear it, then the same recording slowed down for the slow part: python3 blend/sparkler_sound.py IN.wav OUT.wav (CC0, FSD50K 316682)"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR=48000; x,r=sf.read(sys.argv[1]); x=x.mean(1) if x.ndim>1 else x; x=resample_poly(x,SR,r) if r!=SR else x; x/=np.sqrt((x**2).mean())
D=12; n=SR*D; t=np.arange(n)/SR; ss=lambda a,b:(lambda k:k*k*(3-2*k))(np.clip((t-a)/(b-a),0,1))
sl=ss(2.0,3.0)*(1-ss(9.2,9.9))
def lp(s,f,o=2): return sosfilt(butter(o,f,"low",fs=SR,output="sos"),s)
def hp(s,f,o=2): return sosfilt(butter(o,f,"high",fs=SR,output="sos"),s)
# one read head whose speed follows the film: 1 in real time, .16 in the slow part
sp=np.exp(np.log(.16)*sl); ph=SR*2.0+np.cumsum(sp); y=np.interp(ph,np.arange(len(x)),x)
y=hp(y,140)*(1-sl)+lp(hp(y,60),1500)*sl*.55
# the burst of the grain in front of the camera: the loudest crackle of the recording, slowed
i=np.argmax(np.abs(x[SR:-SR]))+SR; c=np.interp(np.arange(0,SR*.16,.22),np.arange(int(SR*.16)),x[i-400:i-400+int(SR*.16)]); c=lp(c,2600)*np.exp(-np.arange(len(c))/SR/.13); c/=np.abs(c).max()
a=int(8.05*SR)-int(400/.22); y[a:a+len(c)]+=c*7.
y*=np.clip(t/.03,0,1)*np.clip((D-t)/.12,0,1); sf.write(sys.argv[2],(y/np.abs(y).max()*.8).astype(np.float32),SR)
