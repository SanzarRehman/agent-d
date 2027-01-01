import numpy as np,mido,subprocess,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;T=55.5;N=int(SR*T);rg=np.random.default_rng(7);tt=np.arange(N)/SR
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
pz=[];ce=[];st=[];pn=[];tim=[];be=[];mar=[];lo=[];bs=[]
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

def sly(a,b,v):   # a sneaking bassoon line
    t=a;L=[50,None,53,None,57,56,57,None,50,None,53,None,58,57,53,None];k=0
    while t<b-.1:
        n=L[k%16]
        if n:bs.append((t,n,.17,v))
        t+=.25;k+=1
groove(.05,3.0,40,54,MIN);sly(.05,3.0,74);groove(3.1,7.25,48,62,MIN);sly(3.1,7.25,76)
for t in(3.1,4.6,7.3):tim.append((t,38,.5,76))
groove(7.3,8.45,60,66,MIN)
st+=[(9.15,n,1.4,72) for n in(50,57,62,65)];tim+=[(9.15+i*.06,38,.06,50+i*7) for i in range(8)]
groove(10.68,13.0,50,62,MIN);sly(10.68,13.0,74)
for i in range(4):mar.append((13.2+i*.5,62,.3,58));mar.append((13.45+i*.5,57,.3,46))   # boring, boring
for i,n in enumerate([62,66,69,74,78,81,86]):mar.append((15.87+i*.05,n,.2,64+i*4))
be+=[(16.68,86,1,92),(16.82,90,1,96)];groove(15.25,17.5,44,56,MAJ)
groove(17.6,21.5,52,70,MAJ)
for i in range(11):be.append((18.1+i*.1,69+[0,2,3,5,7,8,10,12,14,15,17][i],.4,60+i*4))
be.append((20.9,74,1.5,80))
for i in range(9):tim.append((21.7+i*.25,38,.2,46+i*5))
st+=[(21.7,n,2.1,62) for n in(50,53,56,59)]
groove(24.0,26.3,64,76,MAJ,10);be+=[(24.0+i*.1,n,1,96) for i,n in enumerate((74,78,81,86))]
groove(26.35,28.2,50,58,MAJ);be+=[(26.85,74,1,84),(26.98,81,1.4,88)];lo+=[(28.72,38,.5,90),(28.72,50,.5,80)];groove(29.9,31.6,56,70,MAJ)
be+=[(30.5+i*.08,n,1.4,90) for i,n in enumerate((74,78,81,86,90))]
for a,c in((31.85,[50,57,62]),(33.06,[46,53,58]),(33.86,[45,52,57,61])):st+=[(a,n,.9 if a<33.8 else 1.3,82) for n in c];ce.append((a,c[0]-12,.8,90))
groove(35.35,37.8,50,64,MAJ)
# the joke: when they don't match, the music is really out of tune; when the belief moves, it resolves
st+=[(37.9,n,1.15,100) for n in(61,62,63,68,69,70)];lo+=[(37.9,n,1.1,96) for n in(37,38,50,51)];tim.append((37.9,38,1,118))
st+=[(39.71,n,1.3,86) for n in(50,57,62,66,69)];ce.append((39.71,38,1.3,100));be+=[(39.71+i*.07,n,1.8,96) for i,n in enumerate((74,78,81,86))]
groove(40.9,42.45,56,68,MAJ);tim.append((42.52,38,.6,112));be+=[(42.6,81,1,80),(42.7,86,1,84)]
for i in range(8):pn.append((43.45+i*.4,[74,69,65,69,74,70,65,68][i],1.6,44))
st+=[(43.4,n,3.0,44) for n in(50,53,57)];be.append((45.15,80,2,54))
groove(46.5,47.5,58,74,MIN);st+=[(46.5,n,1.0,72) for n in(38,45,50,53)]
def warm(a,ch,d,v):
    st.extend((a,n,d,v) for n in ch);ce.append((a,ch[0]-12,d,v+12))
    for i,n in enumerate([ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+24]):
        if i*.25<d:pn.append((a+i*.25,n,1.4,v-4))
warm(47.55,[50,57,62,66],1.3,80);warm(48.9,[43,50,55,59],1.1,70);warm(50.65,[50,57,62,66],1.6,84);warm(52.3,[43,50,59,62],1.0,70);warm(53.3,[45,52,57,61],1.9,60)
be+=[(50.7+i*.09,n,2,92) for i,n in enumerate((74,78,81,86))]
m=syn('pz',45,pz,.9)*.9+syn('ce',32,ce,.8)*1.1+syn('st',48,st,.55)*.7+syn('pn',0,pn,.9)*.8+syn('tim',47,tim,.9)*.85+syn('be',9,be,.9)*.8+syn('mar',12,mar,.9)*.9+syn('lo',58,lo,.8)*.7+syn('bs',70,bs,.9)*.9
L=int(.3*SR);e=np.arange(L)/SR;kick=np.sin(2*np.pi*(47*e+2.3*(1-np.exp(-e*30))))*np.exp(-e*12)
for a,b in((.05,7.2),(10.68,13),(17.6,21.5),(24,26.3),(29.9,31.6),(35.35,37.8),(40.9,42.4)):
    for i in range(int((b-a)/.5)):add(m,kick,a+i*.5,.24 if i%2==0 else .14)
    for i in range(int((b-a)/.25)):add(m,bp(rg.normal(0,1,1500),5000,11000)*np.exp(-np.arange(1500)/260),a+i*.25,.045 if i%2 else .02,.3)
g=np.ones(N)
for a,b in((8.5,9.1),(28.35,28.68),(39.1,39.68),(50.1,50.6)):g[(tt>a)&(tt<b)]=0
m*=fftconvolve(g,np.ones(960)/960,'same')[:,None];fx=np.zeros((N,2))
def noise(d,a,b,pk,cr=.9):
    n=int(d*SR);x=np.linspace(0,1,n);env=np.where(x<pk,(x/pk)**2,((1-x)/(1-pk))**1.6);c=np.repeat(rg.random(n//90+1)**3,90)[:n];return bp(rg.normal(0,1,n),a,b)*env*(1-cr*.5+cr*c)
ding=lambda f,d=1.1:(lambda e:(np.sin(2*np.pi*f*e)+.35*np.sin(2*np.pi*f*2.76*e)*np.exp(-e*6))*np.exp(-e*4.5)*np.minimum(1,e*900))(np.arange(int(d*SR))/SR)
tick=bp(rg.normal(0,1,3000),1500,5200)*np.exp(-np.arange(3000)/260);thud=bp(rg.normal(0,1,9000),70,900)*np.exp(-np.arange(9000)/1100)


def whistle(t,d,f0,f1,g):   # the nose grows
    n=int(d*SR);x=np.linspace(0,1,n);f=f0*(f1/f0)**(x**.8)*(1+.012*np.sin(2*np.pi*7*x*d*1.5));p=2*np.pi*np.cumsum(f)/SR;w=(np.sin(p)+.18*np.sin(2*p)+.05*rg.normal(0,1,n))*np.minimum(1,x*25)*np.minimum(1,(1-x)*9);add(fx,w,t,g)
whistle(.60,.42,480,900,.10);whistle(1.26,.36,800,1250,.10);whistle(3.35,.45,480,950,.07);whistle(4.05,.35,850,1300,.08);whistle(6.2,.38,500,1250,.09);whistle(7.92,.24,500,1400,.10)
for i in range(4):whistle(12.26+i*.08,.3,520+i*90,980+i*130,.05)
whistle(32.55,.5,480,1100,.07);whistle(54.5,.85,1300,480,.07)
for t in(3.1,4.6,7.3,9.15,10.68,13.15,15.25,17.6,21.65,24.0,26.35,31.75,35.35,40.9,43.4,46.5):add(fx,noise(.26,1400,8500,.25),t-.05,.22)
add(fx,noise(.22,500,4000,.1,.5),2.05,.55);add(fx,thud,2.05,.6)                     # egg
a=np.arange(int(.62*SR))/SR;ring_=(np.sin(2*np.pi*1850*a)+.6*np.sin(2*np.pi*2470*a))*(.5+.5*np.sign(np.sin(2*np.pi*22*a)));add(fx,ring_*np.minimum(1,a*80),3.12,.055);add(fx,thud,3.82,1.0)
add(fx,noise(.25,700,6000,.1),6.57,.6);add(fx,thud,7.0,.6);add(fx,noise(.3,900,8000,.1,1),8.0,.8);add(fx,thud,8.0,.8)
for i in range(4):add(fx,noise(.16,900,7000,.4),9.15+i*.13,.3)
for i in range(4):add(fx,noise(.3,900,7000,.4,1),11.65+i*.13,.2,(-.5,-.2,.2,.5)[i])
for i in range(5):add(fx,tick,13.35+i*.42,.35)
for i in range(11):add(fx,noise(.12,900,7000,.3,1),18.1+i*.1,.32)
add(fx,noise(.3,900,7000,.3),20.0,.35);add(fx,ding(1480,1),20.95,.07)
add(fx,thud,26.85,.7);add(fx,noise(.25,900,7000,.3),28.1,.3)
for i in range(8):add(fx,tick,28.72+i*.085,.25)
for i in range(8):add(fx,tick,29.9+i*.08,.4,(-.4,.4)[i%2])
add(fx,thud,30.4,.8)
for i in range(3):add(fx,noise(.8,800,7000,.45),31.78+i*.16,.24,(-.3,0,.3)[i])
add(fx,thud,37.9,1.5);add(fx,noise(.4,300,5000,.05,.9),37.9,.55);add(fx,noise(.35,700,6000,.5),39.1,.3);add(fx,tick,39.71,1.0);add(fx,thud,39.71,1.0)
add(fx,thud,42.52,1.6)
for i in range(7):add(fx,tick,43.6+i*.45,.25,(-.3,.3)[i%2])
add(fx,noise(1.1,60,420,.9,.3),46.45,.6);add(fx,thud,47.55,.9);add(fx,noise(.9,300,4000,.2,.6),48.62,.3)
add(fx,noise(.45,900,8000,.5),50.3,.35);add(fx,thud,50.72,.4)
v=wavfile.read('vo.wav')[1].astype(float)/32768;v=sosfilt(butter(2,75,'high',fs=SR,output='sos'),v);v=v+.12*sosfilt(butter(1,180,'low',fs=SR,output='sos'),v)
w=int(.12*SR);en=np.sqrt(fftconvolve(v**2,np.ones(w)/w,'same').clip(1e-9));act=en>.01;k=np.where(act,(np.median(en[act])/en.clip(.012))**.35,1).clip(.6,1.7);v=v*fftconvolve(k,np.ones(w)/w,'same')
V=np.zeros(N);i=int(.4*SR);V[i:i+len(v)]=v[:N-i];V*=.14/np.sqrt((v[act]**2).mean())
en=np.sqrt(fftconvolve(V**2,np.ones(w*2)/(w*2),'same').clip(1e-12));h=np.hanning(int(.4*SR));d=fftconvolve(np.clip(en/.07,0,1),h/h.sum(),'same')
on=np.abs(m).sum(1)>1e-3;m*=.105/np.sqrt((m[on]**2).mean());fade=np.clip((T-tt)/.5,0,1)
M=m*((1-.60*d)*fade)[:,None];mixd=V[:,None]+M+fx*((1-.3*d)*fade)[:,None];mixd=np.tanh(mixd*1.15)/1.15
q=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1);a=d>.8;print('peak',abs(mixd).max().round(2),'| talking: voice',q(V[a]),'music',q(M[a]),'fx',q(fx[a]));print('mix per 2s',[q(mixd[i*2*SR:(i+1)*2*SR]) for i in range(27)],'silence',q(mixd[int(5.0*SR):int(5.3*SR)]));wavfile.write('mix.wav',SR,(mixd*32767).astype(np.int16))
