"""cut.py ID A B NAME [HP]: one uncut piece of a real recording -> social/sfx/real/NAME.ogg"""
import sys,soundfile as sf,numpy as np,subprocess
from scipy.signal import butter,sosfiltfilt
i,a,b,n=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; hp=float(sys.argv[5]) if len(sys.argv)>5 else 60
x,r=sf.read(f'/tmp/fs/w/{i}.wav'); x=x.mean(1) if x.ndim>1 else x; x=sosfiltfilt(butter(2,hp,'high',fs=r,output='sos'),x)[int(a*r):int(b*r)]; m=int(.01*r); x[:m]*=np.linspace(0,1,m); x[-3*m:]*=np.linspace(1,0,3*m)
sf.write('/tmp/_c.wav',x/np.abs(x).max()*.7,r); subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/_c.wav','-c:a','libvorbis','-q:a','6',f'/home/claude/gl/social/sfx/real/{n}.ogg'],check=True)
