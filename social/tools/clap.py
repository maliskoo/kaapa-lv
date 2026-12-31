"""clap.py FILE[:a:b] ... -- label | label | ... : what a trained listener model hears in a sound (share per label)"""
import sys,numpy as np,soundfile as sf,onnxruntime as ort,json,subprocess
from tokenizers import Tokenizer
from transformers.audio_utils import mel_filter_bank,spectrogram,window_function
SR=48000
def load(p):
    f,*ab=p.split(':'); r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout; x=np.frombuffer(r,'f4').copy()
    if ab: x=x[int(float(ab[0])*SR):int(float(ab[1])*SR)]
    return x/max(1e-6,np.abs(x).max())*.5
fb=mel_filter_bank(num_frequency_bins=513,num_mel_filters=64,min_frequency=50,max_frequency=14000,sampling_rate=SR,norm="slaney",mel_scale="slaney")
def mel(x):
    n=SR*10
    if len(x)<n: x=np.tile(x,n//len(x)+1)[:n] if len(x)<n//2 else np.pad(x,(0,n-len(x)))
    x=x[:n]; return spectrogram(x,window_function(1024,"hann"),frame_length=1024,hop_length=480,power=2.,mel_filters=fb,log_mel="dB").T.astype('f4')
A=ort.InferenceSession('/tmp/fs/clap_audio.onnx'); X=ort.InferenceSession('/tmp/fs/clap_text.onnx'); TK=Tokenizer.from_file('/tmp/fs/clap/tokenizer.json')
def aud(x):
    i={k.name:k.shape for k in A.get_inputs()}; o=A.run(None,{A.get_inputs()[0].name:mel(x)[None,None]}|({'is_longer':np.array([[False]])} if 'is_longer' in i else {}))[0]; return o[0]/np.linalg.norm(o[0])
def txt(L):
    o=[]
    for s in L:
        e=TK.encode(s); d={'input_ids':np.array([e.ids]),'attention_mask':np.array([e.attention_mask])}; v=X.run(None,{k.name:d[k.name].astype('int64') for k in X.get_inputs()})[0][0]; o.append(v/np.linalg.norm(v))
    return np.array(o)
if __name__=="__main__":
    k=sys.argv.index('--'); L=[s.strip() for s in ' '.join(sys.argv[k+1:]).split('|')]; E=txt(["the sound of "+s for s in L])
    for f in sys.argv[1:k]:
        c=E@aud(load(f)); p=np.exp(c*30); p/=p.sum(); print(f.split('/')[-1]); [print(f"   {p[i]*100:5.1f}%  {c[i]:.3f}  {L[i]}") for i in np.argsort(-p)[:6]]
