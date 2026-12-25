# espectro real da música, 42 bandas a 30 por segundo: python3 tools/bands.py musica.wav saida.json
import sys,json,numpy as np
from scipy.io import wavfile
sr,x=wavfile.read(sys.argv[1]);x=x.astype(float);x=x.mean(1) if x.ndim>1 else x;n=4096;w=np.hanning(n);x=np.pad(x,(n//2,n));e=np.geomspace(40,12000,43);f=np.fft.rfftfreq(n,1/sr);o=[]
for i in range(int((len(x)-n*1.5)/sr*30)+1):
    s=abs(np.fft.rfft(x[int(i*sr/30):][:n]*w));o.append([s[max(0,np.searchsorted(f,a)-1):np.searchsorted(f,b)+1].max() for a,b in zip(e,e[1:])])
o=20*np.log10(np.array(o)+1);p=np.percentile(o,97,0);o=np.clip((o-p+30)/33,0,1)**3
for i in range(1,len(o)):o[i]=np.maximum(o[i],o[i-1]*.78)
json.dump((o*255).astype(int).tolist(),open(sys.argv[2],'w'),separators=(',',':'))
