import numpy as np,mido,subprocess,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;T=50.5;N=int(SR*T);rg=np.random.default_rng(7);tt=np.arange(N)/SR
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
pz=[];ce=[];st=[];pn=[];tim=[];be=[];mar=[];lo=[]
def gain(t,v=88):   # every gain: two notes up
    for k,n in enumerate([74,81]):be.append((t+k*.13,n,1.8,v));pn.append((t+k*.13,n,1.4,v-20))
def loss(t,v=104):  # every loss: the same notes, falling, low and heavy
    for k,n in enumerate([45,38]):lo.append((t+k*.15,n,.9 if k else .15,v));lo.append((t+k*.15,n+12,.9 if k else .15,v-10))
    tim.append((t+.15,38,1,min(127,v+6)))
MAJ=[(38,[62,66,69]),(43,[62,67,71]),(40,[64,67,71]),(45,[61,64,69])];MIN=[(38,[62,65,69]),(34,[62,65,70]),(43,[62,67,70]),(45,[61,64,69])]
def groove(a,b,v0,v1,CH,full=0):
    t=a;k=0
    while t<b-.02:
        r,c=CH[int((t-a)//2)%4];u=(t-a)/(b-a);v=mix(v0,v1,u)
        pz.append((t,[c[0],c[2],c[1]+12,c[2]][k%4],.14,v+(12 if k%4==0 else 0)))
        if k%2==0:mar.append((t,c[(k//2)%3]+12,.2,v-12))
        if k%4==0:ce.append((t,r,.34,v+10))
        if k%8==6:ce.append((t,r+7,.16,v+2))
        if k%16==0:st.extend((t,n,1.97,mix(28,52,u)+full) for n in c)
        t+=.125;k+=1
groove(.05,3.8,44,64,MAJ);gain(.35,76);gain(2.5,104);loss(4.38,122)
for i,t in enumerate((5.5,5.66)):tim.append((t,38-5*i,.3,80))
loss(5.87,92)
for i in range(5):pn.append((6.85+i*.8,[62,65,69,65,62][i],1.4,44));st.append((6.85+i*.8,50,.8,36))
be.append((10.15,62,1,60));be.append((10.3,62,1,60))
st+=[(10.95,n,1.7,56) for n in(50,53,57,61)]
groove(12.65,19.6,50,74,MIN);gain(15.5,54);gain(16.35,54)
for i in range(16):tim.append((19.7+i*.12,38,.12,44+i*5))
loss(19.75,100);st+=[(19.7,n,2.4,84) for n in(38,45,50,53,57)]
groove(22.25,25.0,50,64,MIN);gain(22.4,62);loss(22.75,88);gain(23.68,92)
for a,c in((25.15,[50,57,62]),(25.93,[46,53,58]),(26.41,[45,52,57,61])):st+=[(a,n,.7 if a<26 else 1.3,82) for n in c];ce.append((a,c[0]-12,.7,90))
loss(25.93,80)
groove(27.9,34.2,46,66,MIN);gain(32.25,70);loss(32.85,66);groove(34.3,37.4,54,70,MAJ);gain(36.1,80);loss(35.42,70)
for i in range(13):tim.append((37.5+i*.27,33,.1,50+i*3 if i%2==0 else 34+i*2))
st+=[(37.5,n,3.4,58) for n in(38,45,50,53)];loss(39.45,110)
groove(41.0,42.1,64,78,MIN);loss(42.1,84)
def warm(a,ch,d,v):
    st.extend((a,n,d,v) for n in ch);ce.append((a,ch[0]-12,d,v+12))
    for i,n in enumerate([ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+24]):
        if i*.25<d:pn.append((a+i*.25,n,1.4,v-4))
warm(43.3,[43,50,55,59],1.2,64);warm(44.5,[45,52,57,61],1.3,68);gain(44.05,86);warm(45.95,[50,57,62,66],1.55,84);gain(46.1,110);warm(47.5,[43,50,59,62],1.0,70);warm(48.5,[45,52,57,61],1.95,62);gain(49.95,60)
m=syn('pz',45,pz,.9)*.9+syn('ce',32,ce,.8)*1.1+syn('st',48,st,.55)*.7+syn('pn',0,pn,.9)*.8+syn('tim',47,tim,.9)*.85+syn('be',8,be,.9)*1.2+syn('mar',12,mar,.9)*.8+syn('lo',58,lo,.8)*.75
L=int(.3*SR);e=np.arange(L)/SR;kick=np.sin(2*np.pi*(47*e+2.3*(1-np.exp(-e*30))))*np.exp(-e*12)
for a,b in((.05,3.8),(12.65,19.6),(22.25,25),(27.9,37.4),(41,42.1)):
    for i in range(int((b-a)/.5)):add(m,kick,a+i*.5,.24 if i%2==0 else .14)
    for i in range(int((b-a)/.25)):add(m,bp(rg.normal(0,1,1500),5000,11000)*np.exp(-np.arange(1500)/260),a+i*.25,.045 if i%2 else .02,.3)
g=np.ones(N);g[(tt>3.84)&(tt<4.36)]=0;g[(tt>45.45)&(tt<45.9)]=0
m*=fftconvolve(g,np.ones(960)/960,'same')[:,None];fx=np.zeros((N,2))
def noise(d,a,b,pk,cr=.9):
    n=int(d*SR);x=np.linspace(0,1,n);env=np.where(x<pk,(x/pk)**2,((1-x)/(1-pk))**1.6);c=np.repeat(rg.random(n//90+1)**3,90)[:n];return bp(rg.normal(0,1,n),a,b)*env*(1-cr*.5+cr*c)
ding=lambda f,d=1.1:(lambda e:(np.sin(2*np.pi*f*e)+.35*np.sin(2*np.pi*f*2.76*e)*np.exp(-e*6))*np.exp(-e*4.5)*np.minimum(1,e*900))(np.arange(int(d*SR))/SR)
tick=bp(rg.normal(0,1,3000),1500,5200)*np.exp(-np.arange(3000)/260);thud=bp(rg.normal(0,1,9000),70,900)*np.exp(-np.arange(9000)/1100)

for t in(5.5,6.75,10.95,12.65,14.15,17.5,19.7,22.25,25.05,27.9,30.7,34.3,37.5,41.0,42.85):add(fx,noise(.26,1400,8500,.25),t-.05,.22)
add(fx,noise(.5,900,7000,.6,1),.95,.16);add(fx,noise(.18,1500,9000,.2,1),1.68,.35);add(fx,noise(.3,700,6000,.8),3.9,.35)   # paper in the hand
add(fx,noise(.45,1200,10000,.12,1.0),4.36,.95);add(fx,thud,4.37,1.3)                     # ripped away
add(fx,noise(.35,600,7000,.1,1.0),5.86,.6);add(fx,thud,5.87,1.0)
for i in range(6):add(fx,noise(.28,1000,8000,.3,1),12.66+i*.17,.28)
for i in range(16):add(fx,tick,17.55+i*.11,.34,rg.uniform(-.4,.4))
add(fx,ding(2200,.9),19.0,.10);add(fx,noise(2.0,60,420,.9,.3),19.7,.8);add(fx,thud,23.68,.9);add(fx,thud,22.7,.7)
for i in range(3):add(fx,noise(.7,800,7000,.45),25.08+i*.14,.24,(-.3,0,.3)[i])
add(fx,noise(.6,150,1800,.5,.6),27.95,.3);add(fx,thud,32.25,.5);add(fx,thud,32.85,.5)
for t in(35.40,35.54,42.10,42.24):add(fx,noise(.16,900,7000,.3),t-.02,.5)
for i in range(18):add(fx,noise(.11,500,5000,.4,.6),37.6+i*.17,.16+.16*(i>10),min(.8,max(0,(i-10)*.1)))   # wings
for i in range(6):add(fx,thud,41.05+i*.17,.35)
add(fx,noise(.35,400,5000,.5),43.2,.35);add(fx,thud,43.65,.5)
for i in range(3):add(fx,noise(.22,900,8000,.5),45.8+i*.16,.34-.07*i,(-.4,.4,0)[i])
add(fx,noise(.6,900,8000,.6),49.4,.32);add(fx,noise(.18,1500,9000,.2,1),50.25,.2)
v=wavfile.read('vo.wav')[1].astype(float)/32768;v=sosfilt(butter(2,75,'high',fs=SR,output='sos'),v);v=v+.12*sosfilt(butter(1,180,'low',fs=SR,output='sos'),v)
w=int(.12*SR);en=np.sqrt(fftconvolve(v**2,np.ones(w)/w,'same').clip(1e-9));act=en>.01;k=np.where(act,(np.median(en[act])/en.clip(.012))**.35,1).clip(.6,1.7);v=v*fftconvolve(k,np.ones(w)/w,'same')
V=np.zeros(N);i=int(.4*SR);V[i:i+len(v)]=v[:N-i];V*=.14/np.sqrt((v[act]**2).mean())
en=np.sqrt(fftconvolve(V**2,np.ones(w*2)/(w*2),'same').clip(1e-12));h=np.hanning(int(.4*SR));d=fftconvolve(np.clip(en/.07,0,1),h/h.sum(),'same')
on=np.abs(m).sum(1)>1e-3;m*=.105/np.sqrt((m[on]**2).mean());fade=np.clip((T-tt)/.5,0,1)
M=m*((1-.60*d)*fade)[:,None];mixd=V[:,None]+M+fx*((1-.3*d)*fade)[:,None];mixd=np.tanh(mixd*1.15)/1.15
q=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1);a=d>.8;print('peak',abs(mixd).max().round(2),'| talking: voice',q(V[a]),'music',q(M[a]),'fx',q(fx[a]));print('mix per 2s',[q(mixd[i*2*SR:(i+1)*2*SR]) for i in range(25)],'silence',q(mixd[int(5.0*SR):int(5.3*SR)]));wavfile.write('mix.wav',SR,(mixd*32767).astype(np.int16))
