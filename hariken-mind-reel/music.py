import numpy as np,mido,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;T=50;N=SR*T;BT=60/72;BAR=4*BT;rg=np.random.default_rng(4)
def syn(name,prog,notes,gain,rev=True):
    mf=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();mf.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(72)));tr.append(mido.Message('program_change',program=prog))
    ev=[]
    for b,n,d,v in notes:ev+= [(b,1,n,v),(b+d,0,n,0)]
    ev.sort(key=lambda e:(e[0],e[1]));p=0
    for b,on,n,v in ev:t=int(round(b*480));tr.append(mido.Message('note_on' if on else 'note_off',note=n,velocity=int(v),time=max(0,t-p)));p=max(p,t)
    mf.save(f'{name}.mid');subprocess.run(['fluidsynth','-ni','-q','-R','1' if rev else '0','-C','0','-g',str(gain),'-r',str(SR),'-F',f'{name}.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f'{name}.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    x=wavfile.read(f'{name}.wav')[1];x=x.astype(float)/(32768 if x.dtype==np.int16 else 2**31);o=np.zeros((N,2));n=min(N,len(x));o[:n]=x[:n];return o
# 15 bars of 3.33 s. thoughtful minor, opening to major at "Nobody buys the thing" (bar 9)
CH=[(45,[57,60,64]),(41,[57,60,65]),(48,[55,60,64]),(40,[56,59,64]),(45,[57,60,64]),(38,[57,62,65]),(41,[57,60,65]),(40,[56,59,64]),
    (41,[57,60,65]),(43,[55,59,62]),(45,[57,60,64]),(41,[57,60,65]),(43,[55,59,62]),(48,[55,60,64]),(48,[55,60,67])]
pn=[];st=[];ce=[];hi=[]
for b,(r,c) in enumerate(CH):
    q=b*4;open_=b>=8
    for k,n in enumerate([c[0],c[1],c[2],c[1]+12,c[2],c[1],c[2],c[1]+12] if open_ else [c[0],c[2],c[1]+12,c[2]]):
        d=.5 if open_ else 1;pn.append((q+k*d,n,1.9,(50 if k%4==0 else 38)+(6 if open_ else 0)+rg.integers(-3,4)))
    pn.append((q,r,3.8,48));
    for n in c:st.append((q,n,4.05,38+b*1.6))
    ce.append((q,r,4,52+b*1.5))
for q,n,d in [(2,76,2),(6,77,2),(10,79,1.5),(12,76,3),(18,81,2),(22,77,2),(26,76,2),(30,71,2),(32,72,1),(33,76,1),(34,77,2),(36,79,2),(38,74,2),(40,76,2),(42,72,2),(44,77,2),(46,76,2),(48,74,2),(50,79,2),(52,84,4),(56,79,4)]:hi.append((q,n,d,46))
m=syn('pn',0,pn,.9)*1.0+syn('hi',0,hi,.9)*.85+syn('st',48,st,.55)*.75+syn('ce',42,ce,.6)*.7
tt=np.arange(N)/SR
def add(o,x,t,g,pan=0):
    i=int(t*SR);n=min(len(x),N-i)
    if n>0:o[i:i+n,0]+=x[:n]*g*(1-max(0,pan));o[i:i+n,1]+=x[:n]*g*(1+min(0,pan))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
# clock tick on the beat in the thinking part, soft heart pulse under it
tick=bp(rg.normal(0,1,2400),2200,6500)*np.exp(-np.arange(2400)/170);tock=bp(rg.normal(0,1,2400),1300,4200)*np.exp(-np.arange(2400)/210)
L=int(.34*SR);e=np.arange(L)/SR;heart=np.sin(2*np.pi*(46*e+9*(1-np.exp(-e*26))/26*6))*np.exp(-e*13)*np.minimum(1,e*300)
beat=np.zeros((N,2))
for k in range(60):
    t=k*BT
    if 3.3<t<29.2 or 33.9<t<37:add(beat,tick if k%2 else tock,t,.16,.3 if k%2 else -.3)
    if k%4==0:add(beat,heart,t,.50);add(beat,heart,t+.30,.30)
    elif k%4==2 and t>29:add(beat,heart,t,.38)
m=m+beat
fx=np.zeros((N,2))
def swish(d,a,b,pk):   # paper sliding: noise with crackle, rising then falling
    n=int(d*SR);x=np.linspace(0,1,n);env=np.where(x<pk,(x/pk)**2,((1-x)/(1-pk))**1.6);cr=np.repeat(rg.random(n//90+1)**3,90)[:n];return bp(rg.normal(0,1,n),a,b)*env*(.45+.9*cr)
for t in(11.0,15.05,20.35,29.45,34.15,36.95):add(fx,swish(.62,900,7500,.5),t-.31,.34);add(fx,heart,t,.55)
for t in(3.45,5.3,7.9,13.45,17.1,23.85,25.65,31.25,40.1,43.2):add(fx,swish(.30,1400,8500,.25),t-.06,.20);add(fx,heart,t,.40)
def pops(ts,g=.10):
    for t in ts:add(fx,bp(rg.normal(0,1,1700),700,3800)*np.exp(-np.arange(1700)/230),t,g,rg.uniform(-.5,.5))
pops([8.2+i*.11 for i in range(13)]);pops([11.4+i*.1 for i in range(15)],.07);pops([13.6+i*.13 for i in range(8)],.13);pops([15.15+i*.07 for i in range(5)],.15);pops([31.9+i*.13 for i in range(6)],.12);pops([43.44+i*.045 for i in range(8)],.12);pops([30.1],.16)
add(fx,swish(1.0,1600,9500,.35),24.62,.55)            # the tear
add(fx,swish(1.5,250,2400,.82),6.45,.42);add(fx,swish(1.6,250,2400,.85),41.75,.45)  # flying in
add(fx,swish(1.3,500,3600,.5),37.1,.20);add(fx,swish(1.0,350,2200,.5),40.5,.20)     # curtains, door
# voice: gentle low cut, light warmth, even level; no echo
v=wavfile.read('vo.wav')[1].astype(float)/32768;v=sosfilt(butter(2,75,'high',fs=SR,output='sos'),v);v=v+.12*sosfilt(butter(1,180,'low',fs=SR,output='sos'),v)
w=int(.12*SR);en=np.sqrt(fftconvolve(v**2,np.ones(w)/w,'same').clip(1e-9));act=en>.01;g=np.where(act,(np.median(en[act])/en.clip(.012))**.35,1).clip(.6,1.7);g=fftconvolve(g,np.ones(w)/w,'same');v=v*g
V=np.zeros(N);i=int(.6*SR);V[i:i+len(v)]=v;V*=.13/np.sqrt((v[act]**2).mean())
en=np.sqrt(fftconvolve(V**2,np.ones(w*2)/(w*2),'same').clip(1e-12));d=fftconvolve(np.clip(en/.07,0,1),np.hanning(int(.5*SR))/np.hanning(int(.5*SR)).sum(),'same')
m*= .088/np.sqrt((m**2).mean());fade=np.minimum(1,tt/.8)*np.clip((T-tt)/2.2,0,1)
mix=V[:,None]+m*((1-.60*d)*fade)[:,None]+fx*((1-.25*d))[:,None]
mix=np.tanh(mix*1.15)/1.15;print('peak',abs(mix).max().round(2));q=lambda x:round(20*np.log10(np.sqrt((x**2).mean())),1)
a=d>.8;print('while talking: voice',q(V[a]),'music',q((m*(1-.5*d)[:,None])[a]),'fx',q(fx[a]));wavfile.write('mix.wav',SR,(mix*32767).astype(np.int16))
