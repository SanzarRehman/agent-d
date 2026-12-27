# Dry, close voice over the music. usage: mixvo6.py take.mp3
import subprocess,sys,numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve
sr=48000;_,m=wavfile.read('snd5.wav');m=m.T.astype(float)/32768;n=m.shape[1];vo=np.zeros(n)
# true silence: on the freeze, and under 'no words / no sales pitch / this is attention'
m*=np.interp(np.arange(n)/sr,[6.35,6.6,7.08,7.12,13.0,14.2,16.95,17.3],[1,0,0,1,1,0,0,1])
F='highpass=f=75,equalizer=f=140:t=q:w=1:g=1.5,equalizer=f=380:t=q:w=1:g=-3,equalizer=f=3200:t=q:w=1:g=2,agate=threshold=-42dB:ratio=3:range=0.06:attack=4:release=90,acompressor=threshold=-18dB:ratio=2:attack=12:release=90'
y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-af',F,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
y=y/np.sqrt((y[np.abs(y)>.02]**2).mean())*.19
# start, end in the take -> time in the film
for a,b,c in((.16,1.44,7.65),(2.04,3.40,9.35),(4.18,5.12,11.0),(5.38,6.06,13.35),(6.48,7.90,14.6),(8.16,8.98,16.2),(9.60,12.38,18.0),(12.94,13.42,21.2),(13.94,18.10,22.4),(18.38,19.44,27.0)):
    pa=.06;pb=.15
    x=y[int((a-pa)*sr):int((b+pb)*sr)].copy();k=int(.015*sr);x[:k]*=np.linspace(0,1,k);k=int(min(pb,.1)*sr);x[-k:]*=np.linspace(1,0,k)
    i=int((c-pa)*sr);vo[i:i+len(x)]+=x;print(c,round((i+len(x))/sr,2))
vo=np.tanh(vo*1.1)/1.1
k=np.exp(-np.arange(int(.28*sr))/(.09*sr));k/=k.sum()
env=fftconvolve((np.abs(vo)>.012).astype(float),np.ones(9600)/9600,'same');duck=1-.68*np.clip(env*2.2,0,1)
M=m*duck*.8+vo;act=np.abs(vo)>.02;print('voice/music dB',round(20*np.log10(np.sqrt((vo[act]**2).mean())/np.sqrt(((m[0]*duck*.8)[act]**2).mean())),1))
M/=max(1,np.abs(M).max()/.98);wavfile.write('mix7.wav',sr,(M.T*32767).astype(np.int16)[:int(29.45*sr)])
wavfile.write('voice_only.wav',sr,(vo*32767).astype(np.int16)[int(7.5*sr):int(28.5*sr)])
