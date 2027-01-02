"""python3 music.py <folder with the four parts> <out.wav> : one music track + sound effects for the whole 36 s"""
import sys,subprocess,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
D,O=sys.argv[1:3];R=48000;T=36.0;N=int(R*T);rng=np.random.default_rng(4);mus=np.zeros((N,2));fx=np.zeros((N,2))
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
def add(B,t,x,g=1,pan=0):
    i=int(t*R);x=x[:max(0,N-i)];B[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2);B[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)
tt=lambda d:np.arange(int(d*R))/R
def ge(f=82,g=1):t=tt(.5);return g*np.sin(2*np.pi*np.cumsum(f*(1+.55*np.exp(-t*22)+.12*np.exp(-((t-.12)/.05)**2)))/R)*np.exp(-t*8)
def na(f=392):t=tt(.28);return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*d) for k,a,d in((1,.8,22),(2,.55,16),(3,.3,20),(4,.18,28)))*(1-np.exp(-t*900))+bp(rng.normal(0,1,len(t)),1500,6000)*.35*np.exp(-t*160)
def ka():t=tt(.09);return bp(rng.normal(0,1,len(t)),500,2600)*np.exp(-t*55)
def note(m,d,a=.02,r=.3,br=5):
    t=tt(d+r);f=440*2**((m-69)/12);e=np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(d+r-t)/r));return sum(np.sin(2*np.pi*f*k*(1+dt)*t+k)/k**1.5 for k in range(1,br+1) for dt in(-.0016,.0017))*e*.28
def pluck(m,d=1.6):t=tt(d);f=440*2**((m-69)/12);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(2.4+k*1.3))/k**1.2 for k in range(1,7))*.5*np.minimum(1,t*400)
def whoosh(d,lo=300,hi=3500):t=tt(d);e=np.sin(np.pi*t/d)**2.2;return bp(rng.normal(0,1,len(t)),lo,hi)*e
# --- music
b=17.25/36;t0=1.25
for c in(50,57,62):add(mus,0,note(c,1.0,.5,.4,3),.16)
CH=[(50,57,62,65),(46,53,58,62),(53,57,60,65),(48,55,60,64)]
for i in range(36):
    t=t0+i*b;bar=i//4;c=CH[bar%4];lift=.75+.25*min(1,i/20)
    if i%4==0:
        add(mus,t,note(c[0]-12,b*3.9,.02,.12,6),.5*lift)
        for k,m in enumerate(c[1:]):add(mus,t,note(m,b*3.9,.12,.2,5),.13*lift,(-.5,0,.5)[k])
    for s,(g,n,k) in enumerate([(1,1,0),(0,.35,1),(0,.9,0),(.55,.3,1)] if i%2==0 else [(0,.9,0),(.6,.35,1),(0,1,0),(0,.5,1)]):
        x=t+s*b/4
        if g:add(mus,x,ge(82 if i%4<2 else 74),.95*g*lift)
        if n:add(mus,x,na(440 if (i+s)%3 else 587),.24*n*lift,.25 if s%2 else -.25)
        if k:add(mus,x,ka(),.4*lift,.4)
    if i>=8:
        for s in range(2):add(mus,t+s*b/2,pluck(c[1+(i*2+s)%3]+12),.17*lift,(-.6,.6)[s])
add(mus,18.5,ge(58),1.5);add(mus,18.5,note(38,1.2,.01,1.2,6),.5)
for t,m in((21.2,74),(22.2,72),(23.1,69),(23.9,65)):add(mus,t,pluck(m,2.4),.17)           # the light goes out
add(mus,20.6,note(38,3.8,1.2,.6,2),.22)
L=25.05;add(mus,L,ge(65),.9)                                                                # the lantern wakes
for t,c,d in((L,(46,53,58,65,70),1.3),(L+1.3,(48,55,60,67,72),1.25),(27.65,(41,53,57,60,65,69,72),4.0),(31.65,(46,53,58,62,65,70),1.2),(32.75,(41,48,53,57,60,65,72),2.9)):
    for k,m in enumerate(c):add(mus,t,note(m,d,.25 if t<27 else .08,.5 if t<32 else .35,5),.15,(k%3-1)*.5)
for k,m in enumerate((65,69,72,77,81,84)):add(mus,26.6+k*.17,pluck(m),.2,(k%3-1)*.5)
add(mus,27.65,ge(52),1.4)
for t,ms in((29.0,(77,)),(30.0,(81,84)),(31.2,(84,89)),(32.75,(77,81,84,89))):
    for m in ms:add(mus,t,pluck(m,2.2),.24)
# --- sound effects
def rd(f):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{f}','-ar','48000','-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
def put(f,t,g,a=.05,z=.15,cut=None):
    x=rd(f)[:int(cut*R) if cut else None].copy();n=len(x);k=np.arange(n)/R;x*=(np.minimum(1,k/a)*np.minimum(1,(n/R-k)/z))[:,None];i=int(t*R);m=min(n,N-i);fx[i:i+m]+=x[:m]*g
put('360p_to_part1_1.mp4',0,1.0,z=.9,cut=2.4);put('360p_v2_part2_4.mp4',10,.9);put('360p_v2_part3_5.mp4',17,1.15);put('360p_v2_part4_6.mp4',22.67,2.0,z=.5)
for t,d,g in((.95,.8,.8),(2.6,.7,.6),(3.9,.6,.8),(4.5,.6,.8),(5.1,.6,.9),(6.6,.8,.7),(8.8,1.3,.5)):add(fx,t,whoosh(d),g,rng.uniform(-.5,.5))
for t in(6.25,6.42,6.72,6.88):x=tt(.5);add(fx,t,sum(np.sin(2*np.pi*f*x)*a for f,a in((2350,1),(3820,.6),(6100,.3)))*np.exp(-x*13),.1,-.4)
for s in(mus,fx):print('peak',abs(s).max().round(2))
# quick room echo on the music
e=mus.copy()
for d,g in((.031,.25),(.067,.2),(.113,.15),(.191,.1)):k=int(d*R);e[k:]+=mus[:-k,::-1]*g
m=e*.34+fx*.62;k=np.arange(N)/R;m*=np.minimum(1,(T-k)/.5)[:,None];wavfile.write(O+'.raw.wav',R,(m/abs(m).max()*.9).astype(np.float32))
# gentle compression, then loudness -14 with a safe peak
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'.raw.wav','-af','acompressor=threshold=-24dB:ratio=3:attack=4:release=160:makeup=4,aresample=192000,volume=GAINdB,alimiter=limit=0.8:attack=2:release=60:level=false,aresample=48000'.replace('GAIN',sys.argv[3] if len(sys.argv)>3 else '1.8'),O],check=True)
import os;os.remove(O+'.raw.wav')
