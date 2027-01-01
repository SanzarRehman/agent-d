import numpy as np,mido,subprocess,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;T=49.5;N=int(SR*T);rg=np.random.default_rng(7);tt=np.arange(N)/SR
def syn(name,prog,notes,gain,ch=0):   # notes: (start s, pitch, length s, velocity)
    mf=mido.MidiFile(ticks_per_beat=500);tr=mido.MidiTrack();mf.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=500000));tr.append(mido.Message('program_change',program=prog,channel=ch));ev=[]
    for b,n,d,v in notes:ev+=[(b,1,n,v),(b+d,0,n,0)]
    ev.sort(key=lambda e:(e[0],e[1]));p=0
    for b,on,n,v in ev:t=int(round(b*1000));tr.append(mido.Message('note_on' if on else 'note_off',note=int(n),velocity=int(np.clip(v,1,127)),channel=ch,time=max(0,t-p)));p=max(p,t)
    mf.save(f'{name}.mid');subprocess.run(['fluidsynth','-ni','-q','-R','1','-C','0','-g',str(gain),'-r',str(SR),'-F',f'{name}.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f'{name}.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    x=wavfile.read(f'{name}.wav')[1];x=x.astype(float)/(32768 if x.dtype==np.int16 else 2**31);o=np.zeros((N,2));n=min(N,len(x));o[:n]=x[:n];return o
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def add(o,x,t,g,pan=0):
    i=int(t*SR);n=min(len(x),N-i)
    if n>0 and i>=0:o[i:i+n,0]+=x[:n]*g*(1-max(0,pan));o[i:i+n,1]+=x[:n]*g*(1+min(0,pan))
mix=lambda a,b,u:a+(b-a)*u
pz=[];ce=[];st=[];pn=[];tim=[];be=[];mar=[]
SEEN=[.30,4.75,7.55,9.0,15.89,16.95,18.11,19.95,28.3,30.45,36.45]   # the 11 appearances: same 3 notes every time
def tune(t,v,last=False):
    for k,n in enumerate([74,81,79]+([77] if last else [])):be.append((t+k*.17,n,1.6,v));pn.append((t+k*.17,n,1.2,v-22))
for i,t in enumerate(SEEN):tune(t,74+i*2)
tune(40.50,98);tune(45.15,104,True)
CH=[(38,[62,65,69]),(34,[62,65,70]),(41,[60,65,69]),(36,[60,64,67])]
def groove(a,b,v0,v1,full=0):   # clockwork marimba and bass
    t=a;k=0
    while t<b-.02:
        r,c=CH[int((t-a)//2)%4];u=(t-a)/(b-a);v=mix(v0,v1,u)
        mar.append((t,[c[0],c[2],c[1],c[2]][k%4],.2,v+(12 if k%4==0 else 0)))
        if k%4==0:ce.append((t,r,.34,v+8))
        if k%8==6:ce.append((t,r+7,.16,v))
        if k%16==0:st.extend((t,n,1.97,mix(26,50,u)+full) for n in c)
        if k%4==2:pz.append((t,c[1]+12,.12,v-8))
        t+=.125;k+=1
groove(4.65,13.9,42,62);groove(19.2,26.6,52,74,6);groove(26.75,30.2,44,58);groove(33.9,38.6,52,80,10)
for n,a in((38,15.89),(38,16.95),(38,18.11)):tim.append((a,n,.8,100));ce.append((a,n,.7,96))
for i in range(12):tim.append((18.55+i*.05,38,.05,36+i*5))
for a,c in((31.46,[50,57,62]),(31.69,[46,53,58]),(32.10,[53,57,60]),(32.73,[48,55,60])):st+=[(a,n,.5 if a<32.7 else 1.1,80) for n in c];ce.append((a,c[0]-12,.6,88))
for t in(4.65,7.4,11.25,22.1,24.65,26.75,33.9,36.1):tim.append((t,38,.5,76))
for i in range(11):be.append((41.95+i*.155,62+[0,2,3,5,7,8,10,12,14,15,17][i],.5,54+i*4)) # counting up
def warm(a,ch,d,v):
    st.extend((a,n,d,v) for n in ch);ce.append((a,ch[0]-12,d,v+12))
warm(45.15,[53,57,60,65],1.6,78);warm(46.75,[46,53,58,62],.95,72);warm(47.7,[53,57,60,65],1.5,66)
m=syn('pz',45,pz,.9)*.8+syn('ce',32,ce,.8)*1.1+syn('st',48,st,.55)*.7+syn('pn',0,pn,.9)*.8+syn('tim',47,tim,.9)*.8+syn('be',8,be,.9)*1.25+syn('mar',12,mar,.9)*.95
L=int(.3*SR);e=np.arange(L)/SR;kick=np.sin(2*np.pi*(47*e+2.3*(1-np.exp(-e*30))))*np.exp(-e*12)
for a,b in((4.65,13.9),(19.2,26.6),(33.9,38.6)):
    for i in range(int((b-a)/.5)):add(m,kick,a+i*.5,.24 if i%2==0 else .14)
    for i in range(int((b-a)/.25)):add(m,bp(rg.normal(0,1,1500),5000,11000)*np.exp(-np.arange(1500)/260),a+i*.25,.045 if i%2 else .02,.3)
g=np.ones(N)
for a,b in((38.75,40.45),):g[(tt>a)&(tt<b)]=0
m*=fftconvolve(g,np.ones(960)/960,'same')[:,None]
fx=np.zeros((N,2))
def noise(d,a,b,pk,cr=.9):
    n=int(d*SR);x=np.linspace(0,1,n);env=np.where(x<pk,(x/pk)**2,((1-x)/(1-pk))**1.6);c=np.repeat(rg.random(n//90+1)**3,90)[:n];return bp(rg.normal(0,1,n),a,b)*env*(1-cr*.5+cr*c)
ding=lambda f,d=1.1:(lambda e:(np.sin(2*np.pi*f*e)+.35*np.sin(2*np.pi*f*2.76*e)*np.exp(-e*6))*np.exp(-e*4.5)*np.minimum(1,e*900))(np.arange(int(d*SR))/SR)
tick=bp(rg.normal(0,1,3000),1500,5200)*np.exp(-np.arange(3000)/260);thud=bp(rg.normal(0,1,9000),70,900)*np.exp(-np.arange(9000)/1100)
for t in(4.65,7.4,8.85,11.25,13.95,19.2,22.1,24.65,26.75,33.9,36.1):add(fx,noise(.26,1400,8500,.25),t-.05,.22)
for i in range(6):add(fx,tick,4.8+i*.5,.35,(-.3,.3)[i%2])
add(fx,noise(1.2,900,6000,.06,.9),7.45,.14)                        # old television
for i in range(5):add(fx,tick,11.5+i*.48,.28);                     # slides changing
add(fx,noise(.35,800,6000,.5),14.75,.3)
for i,t in enumerate((15.89,16.95,18.11)):add(fx,thud,t,1.1+i*.15);add(fx,noise(.3,1200,8000,.1),t,.28)
for j in range(15):add(fx,tick,22.2+j*.085,.22,rg.uniform(-.4,.4))
add(fx,noise(.7,200,2500,.3),25.05,.35)
for t in(26.07,26.21):add(fx,noise(.16,900,7000,.3),t-.02,.5)
add(fx,noise(.8,700,6000,.4),28.25,.25)
for i in range(3):add(fx,noise(.75,800,7000,.45),30.35+i*.16,.26,(-.3,0,.3)[i])
for t in(31.46,31.69,32.1,32.73):add(fx,thud,t,.5)
add(fx,thud,40.45,.6)
for i in range(11):add(fx,tick,41.95+i*.155,.4,rg.uniform(-.5,.5))
add(fx,noise(.5,800,8000,.85),44.15,.35);add(fx,ding(1397,2.4),45.66,.11);add(fx,noise(1.9,300,5000,.93,.2),47.55,.35)
v=wavfile.read('vo.wav')[1].astype(float)/32768;v=sosfilt(butter(2,75,'high',fs=SR,output='sos'),v);v=v+.12*sosfilt(butter(1,180,'low',fs=SR,output='sos'),v)
w=int(.12*SR);en=np.sqrt(fftconvolve(v**2,np.ones(w)/w,'same').clip(1e-9));act=en>.01;k=np.where(act,(np.median(en[act])/en.clip(.012))**.35,1).clip(.6,1.7);v=v*fftconvolve(k,np.ones(w)/w,'same')
V=np.zeros(N);i=int(.4*SR);V[i:i+len(v)]=v[:N-i];V*=.14/np.sqrt((v[act]**2).mean())
en=np.sqrt(fftconvolve(V**2,np.ones(w*2)/(w*2),'same').clip(1e-12));h=np.hanning(int(.4*SR));d=fftconvolve(np.clip(en/.07,0,1),h/h.sum(),'same')
on=np.abs(m).sum(1)>1e-3;m*=.105/np.sqrt((m[on]**2).mean());fade=np.clip((T-tt)/.5,0,1)
M=m*((1-.60*d)*fade)[:,None];mixd=V[:,None]+M+fx*((1-.3*d)*fade)[:,None];mixd=np.tanh(mixd*1.15)/1.15
q=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1);a=d>.8;print('peak',abs(mixd).max().round(2),'| talking: voice',q(V[a]),'music',q(M[a]),'fx',q(fx[a]));print('mix per 2s',[q(mixd[i*2*SR:(i+1)*2*SR]) for i in range(24)],'silence',q(mixd[int(39.1*SR):int(39.15*SR)]));wavfile.write('mix.wav',SR,(mixd*32767).astype(np.int16))
