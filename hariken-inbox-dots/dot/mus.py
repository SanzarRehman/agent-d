import numpy as np
from scipy.io import wavfile
s,x=wavfile.read('../../hariken-tower-reel/mus/music.wav');x=x.astype(np.float64)/(32768 if x.dtype==np.int16 else 1 if x.dtype.kind=='f' else 2**31);B=1.875;F=int(.006*s);n=int(12.5*s);o=np.zeros((n+s,2))
for d,a,l in((0,2,1),(1,3,3),(4,12,1),(5,13,1.75)):
    i=int(d*B*s);j=int(a*B*s);m=int(l*B*s);q=x[max(0,j-F):j+m].copy();k=i-(F if j>=F else 0)
    e=np.ones(len(q));e[:F]=np.linspace(0,1,F);e[-F:]=np.linspace(1,0,F)
    if k<0:q,e=q[-k:],e[-k:];k=0
    q=q[:len(o)-k];o[k:k+len(q)]+=q*e[:len(q),None]
o=o[:n];f=int(1.2*s);o[-f:]*=np.linspace(1,0,f)[:,None]**1.5;print('peak',abs(o).max());wavfile.write('m.wav',s,(np.clip(o,-1,1)*32767).astype(np.int16))
