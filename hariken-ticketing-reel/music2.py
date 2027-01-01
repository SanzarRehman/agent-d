import mido,numpy as np,subprocess,random
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;BPM=128;BT=60/BPM;BAR=4*BT;T=32.2;N=int(T*SR);random.seed(2);R=np.random.default_rng(2)
D_=('D',[38],[57,60,64,65,69]);Bb=('Bb',[34],[57,60,62,65,69]);F_=('F',[29],[57,60,64,67,69]);C_=('C',[36],[55,60,62,64,69]);G_=('G',[31],[58,62,65,69,70]);CH=[D_,D_,Bb,Bb,G_,C_,D_,Bb,F_,C_,D_,Bb,F_,C_,Bb,('F',[29],[57,60,64,65,67])]
def stem(name,prog,notes,gain=.6):
    mf=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();mf.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)));tr.append(mido.Message('program_change',program=prog))
    ev=[]
    for b,d,p,v in notes:ev+=[(max(0,round(b*480)),1,p,int(v)),(round((b+d)*480),0,p,0)]
    ev.sort(key=lambda e:(e[0],e[1]));t=0
    for a,on,p,v in ev:tr.append(mido.Message('note_on' if on else 'note_off',note=p,velocity=v,time=a-t));t=a
    mf.save(f'mus/{name}.mid');subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g',str(gain),'-r',str(SR),'-F',f'mus/{name}.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f'mus/{name}.mid'],check=True,capture_output=True)
    x=wavfile.read(f'mus/{name}.wav')[1].astype(float)/32768;o=np.zeros((N,2));n=min(N,len(x));o[:n]=x[:n];return o
h=lambda:random.uniform(-.012,.012)
pno=[];st=[];bs=[];pl=[]
arp=[0,2,4,2,3,1,4,2]
for k,(nm,b,c) in enumerate(CH):
    B=k*4
    if k<6:
        for i in range(8):
            if k==5 and i>=7:continue
            pno.append((B+i*.5+h(),1.4,c[arp[i]]+(12 if i in(2,6) else 0),44+4*k+(8 if i%4==0 else 0)+random.randint(-4,4)))
        pno.append((B,3.6,b[0]+12,52))
    elif k<15:
        for q in(0,1.5,2.75):
            for p in c[:4]:pno.append((B+q+h(),.9 if q else 1.3,p,66+random.randint(-5,5)-(8 if q==1.5 else 0)))
        for q in(.5,.75,1.5,1.75,2.5,2.75,3.5,3.75):bs.append((B+q,.23,b[0]+(12 if q in(1.75,3.75) else 0),100))
    for p in c[:4]:st.append((B,4.05,p,50+min(k,9)*4 if k<15 else 62))
    if k>=6:st.append((B,4.05,c[3]+12,44))
# melody: small hook answered on the last bars
for b,d,p,v in[(12,1,81,74),(13.5,.5,79,66),(14,1.5,76,72),(16,1,77,76),(17.5,.5,76,66),(18,1.5,74,72),(20,1,81,78),(21.5,.5,84,72),(22,1.5,79,76),(24,1,76,74),(25.5,.5,79,68),(26,1.5,74,74),(28,1,77,78),(29,1,79,80),(30,.9,81,84),(31,.9,84,88)]:
    pl.append((b+12+h(),d,p,v));b+32<60 and pl.append((b+32+h(),d,p,min(110,v+6)))
E0=60
for i,p in enumerate([53,60,65,69,72,76,81]):pno.append((E0+i*.09,7.5,p,78-i*2))
for b,p,v in((63,79,56),(64,81,58),(65.5,77,52),(67,76,46)):pno.append((b,3.5,p,v))
for p in(41,53,60,64,69,76):st.append((E0,8,p,60))
bs.append((E0,5,29,90))
P=stem('p',0,pno);S=stem('s',48,st);S2=stem('pad',89,st);B=stem('b',38,bs);L=stem('l',11,pl);L2=stem('l2',0,[(b,d,p,v-12) for b,d,p,v in pl])
bp=lambda x,lo,hi:sosfilt(butter(2,[lo/(SR/2),hi/(SR/2)],'band',output='sos'),x,axis=0)
lp=lambda x,f:sosfilt(butter(2,f/(SR/2),output='sos'),x,axis=0);hp=lambda x,f:sosfilt(butter(2,f/(SR/2),'high',output='sos'),x,axis=0)
D=np.zeros((N,2));dv=np.zeros((N,2));duck=np.ones(N)
def put(buf,x,t,g=1,pan=0):
    i=int(t*SR);n=min(len(x),N-i)
    if n<=0:return
    x=x[:n] if x.ndim==2 else np.stack([x[:n]*(1-max(0,pan)),x[:n]*(1+min(0,pan))],1);buf[i:i+n]+=g*x
tt=np.arange(int(.42*SR))/SR;kick=np.sin(2*np.pi*(46*tt+ (120/38)*(1-np.exp(-38*tt))))*np.exp(-tt*8.5)*np.minimum(1,(.42-tt)*30);kick+=.25*np.exp(-tt*420)*R.normal(0,.5,len(tt));kick=np.tanh(1.5*kick)/1.2
def nz(d,dec,lo,hi):t=np.arange(int(d*SR))/SR;return bp(R.normal(0,1,len(t)),lo,hi)*np.exp(-t*dec)
clap=sum(np.pad(nz(.22,24 if i==2 else 90,900,5200),(int(i*.011*SR),int((2-i)*.011*SR))) for i in range(3))
for k in range(6,15):
    for b in range(4):
        if k==14 and b==3:continue
        t=k*BAR+b*BT;put(D,kick,t,.80);i=int(t*SR);n=int(.3*SR);duck[i:i+n]=np.minimum(duck[i:i+n],1-.78*np.exp(-np.arange(n)/SR*11))
        if b%2:put(D,clap,t,.27);put(dv,clap,t,.12)
for k in range(2,15):
    for s in range(16):
        if (k==14 and s>12) or False:continue
        if k<6 and s%2:continue
        g=(.05 if s%4==2 else .022)*(.25+.09*k if k<6 else 1)*random.uniform(.85,1.1);put(D,hp(nz(.11 if s%4==2 else .05,34 if s%4==2 else 75,6500,14000),6000),k*BAR+s*BT/4+(.012 if s%2 else 0),g*3,.3*(-1)**s)
# risers and impacts on the picture changes
def riser(d,g,t1):
    n=int(d*SR);x=R.normal(0,1,(n,2));u=np.linspace(0,1,n);o=np.zeros_like(x)
    for i in range(12):
        a,b=i*n//12,(i+1)*n//12;f=400*2**(i/2.4);o+=bp(x,f,min(f*2,15000))*np.interp(np.arange(n),[a-n//12,(a+b)/2,b+n//12],[0,1,0])[:,None]
    put(D,o*(u**2.4)[:,None],t1-d,g);put(dv,o*(u**2.4)[:,None],t1-d,g*.4)
CUTS=[6,8,10,12,15]
riser(BAR*3,.17,6*BAR-.03);riser(BAR*.9,.09,15*BAR-.03);riser(BAR*1.2,.08,12*BAR-.02);riser(BAR,.05,2*BAR-.02)
def boom(t,g):
    q=np.arange(int(2.4*SR))/SR;x=np.sin(2*np.pi*(34*q+(50/9)*(1-np.exp(-9*q))))*np.exp(-q*2.3);put(D,np.tanh(1.4*x),t,g);c=hp(R.normal(0,1,(int(2.2*SR),2)),3500)*np.exp(-np.arange(int(2.2*SR))/SR*2.6)[:,None];put(D,c,t,g*.055);put(dv,c,t,g*.06)

def saw(ps,d,cut,det=.011):   # wide detuned synth chord
    n=int(d*SR);t=np.arange(n)/SR;o=np.zeros((n,2))
    for p in ps:
        f=440*2**((p-69)/12)
        for j in range(7):
            ph=(f*(1+det*(j-3)/3)*t+R.random())%1;x=2*ph-1;pan=(j%3-1)*.6;o+=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
    return lp(o/len(ps)/7,cut)*(np.minimum(1,t*300)*np.minimum(1,(d-t)*60))[:,None]
Y_=np.zeros((N,2));LD=np.zeros((N,2))
for k in range(6,15):
    c=CH[k][2];br=2600+260*(k-6)
    for q,d in((0,.6),(.75,.6),(1.5,.8),(2.5,.6),(3.25,.6)):put(Y_,saw(c[:4]+[c[2]+12],d*BT,br),(k*4+q)*BT,1)
for b,d,p,v in pl:
    if b<60:put(LD,saw([p,p-12],min(d,.45)*BT,4200,.006)*np.exp(-np.arange(int(min(d,.45)*BT*SR))/SR*5)[:,None],b*BT,v/90)
for k in range(2,6):   # beat already pumps in the opening, then a snare roll into the drop
    for b in range(4):
        if k==5 and b==3:continue
        x=kick if k>=4 else lp(kick,320);put(D,x,k*BAR+b*BT,.5);j=int((k*BAR+b*BT)*SR);n=int(.3*SR);duck[j:j+n]=np.minimum(duck[j:j+n],1-.5*np.exp(-np.arange(n)/SR*11))
sn=nz(.13,30,350,7500)+.5*np.sin(2*np.pi*190*np.arange(int(.13*SR))/SR)*np.exp(-np.arange(int(.13*SR))/SR*38)
for m_ in range(24):
    b=20+m_*.25 if m_<8 else 22+(m_-8)*.125
    if b<23.8:put(D,sn,b*BT,.06+.0085*m_)
for a,c_ in zip(CUTS[1:],CUTS):   # fill + whoosh before, crash + sub hit on, every room change
    for q,g in((-1,.16),(-.75,.12),(-.5,.20),(-.25,.26)):put(D,sn,(a*4+q)*BT,g)
    riser(BT*2,.12,a*BAR-.01)
def crash(t,g):
    n=int(1.5*SR);x=hp(R.normal(0,1,(n,2)),4200)*np.exp(-np.arange(n)/SR*3.2)[:,None];put(D,x,t,g);put(dv,x,t,g*.6)
for a in CUTS:crash(a*BAR,.10)
for a in CUTS[1:-1]:boom(a*BAR,.30)
boom(0,.40);boom(2*BAR,.35);boom(6*BAR,.55);boom(15*BAR,.55)
def dhol(t,g,hi=False):   # two-headed drum: deep open stroke, sharp slap
    q=np.arange(int(.32*SR))/SR
    x=(np.sin(2*np.pi*(330*q+(60/60)*(1-np.exp(-60*q))))*np.exp(-q*30)+.7*bp(R.normal(0,1,len(q)),1500,7000)*np.exp(-q*55)) if hi else np.tanh(1.6*np.sin(2*np.pi*(78*q+(70/26)*(1-np.exp(-26*q))))*np.exp(-q*11))+.25*bp(R.normal(0,1,len(q)),300,1500)*np.exp(-q*50)
    put(D,x,t,g,.25 if hi else -.15);put(dv,x,t,g*.35)
for k in range(2,15):
    for b,hi,v in((0,0,1),(.75,1,.6),(1,1,.9),(1.5,0,.8),(2,1,.8),(2.5,0,.9),(2.75,1,.6),(3,1,1),(3.5,1,.7),(3.75,1,.55)):
        if k==5 and b>=3 or k==14 and b>=3:continue
        dhol((k*4+b)*BT+random.uniform(-.004,.004),(.13+.045*min(k-2,3) if k<6 else .30)*v*(.62 if hi else 1),bool(hi))
def clunk(t,g):   # floodlight breaker
    q=np.arange(int(.5*SR))/SR;x=sum(a*np.sin(2*np.pi*f*q)*np.exp(-q*d) for f,a,d in((92,1,14),(410,.4,26),(1130,.25,34),(2290,.16,45)))+.6*bp(R.normal(0,1,len(q)),700,6000)*np.exp(-q*70);put(D,x,t,g);put(dv,x,t,g*.8)
for i_ in range(3):clunk((270+i_*11.25)/24,.42)
for f_ in(128,140,192,200,210,226,231,236,241):clunk(f_/24,.07)
def nrm(x):return x/(np.sqrt((x**2).mean())+1e-9)
tm=np.arange(N)/SR;en=lambda *p:np.interp(tm,[a*BAR for a,_ in p],[v for _,v in p])[:,None]
Dk=duck[:,None]
mix=nrm(hp(Y_,170))*.070*Dk+nrm(hp(LD,350))*.034*Dk+nrm(hp(P,70))*.062*en((0,1.3),(5.9,1.4),(6,1.0),(15,1),(15.01,1.15))*(.5+.5*Dk)+nrm(hp(S,140))*.040*en((0,.35),(5.9,1.3),(6,.8),(15,.9),(16,1),(17,.3))*Dk+nrm(hp(S2,160))*.026*Dk+nrm(lp(B,900))*.078*Dk+nrm(hp(L,300))*.026*Dk+nrm(hp(L2,300))*.030
send=nrm(Y_)*.016+nrm(LD)*.026+nrm(P)*.025+nrm(S)*.02+nrm(L)*.030+nrm(L2)*.02
irn=int(2.6*SR);ir=R.normal(0,1,(irn,2))*np.exp(-np.arange(irn)/SR*2.9)[:,None];ir=hp(lp(ir,6500),250);ir[:int(.018*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
send+=dv;wet=np.stack([fftconvolve(send[:,c],ir[:,c])[:N] for c in(0,1)],1)
m=mix+D*.62+wet*.55
gap=en((0,1),(5.955,1),(5.975,.12),(5.998,.12),(6.0,1),(17,1));m*=gap
m+=.55*hp(m,3000);m=np.tanh(m/np.abs(m).max()*1.7);m*=np.minimum(1,(T-tm)/2.2)[:,None]**1.2;m*=.89/np.abs(m).max()
wavfile.write('mus/music.wav',SR,(m*32767).astype(np.int16))
for k in range(17):a=m[int(k*BAR*SR):int((k+1)*BAR*SR)];print(k,round(20*np.log10(np.sqrt((a**2).mean())+1e-9),1),end=' | ')
