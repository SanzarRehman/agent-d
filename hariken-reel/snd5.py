import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
sr=48000;T=30;n=T*sr;t=np.arange(n)/sr;R=np.random.default_rng(8);tp=2*np.pi
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=sr,output='sos'),x)
lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=sr,output='sos'),x)
hp=lambda x,f,o=2:sosfilt(butter(o,f,'high',fs=sr,output='sos'),x)
nz=lambda m:R.normal(0,1,m)
dry=np.zeros((2,n));wet=np.zeros((2,n));mus=np.zeros((2,n));mwet=np.zeros((2,n))
def add(bus,c,x,g=1,pan=0):
    i=int(c*sr); 
    if i>=n:return
    x=x[:n-i]; bus[0,i:i+len(x)]+=x*g*np.cos((pan+1)*np.pi/4)*1.2; bus[1,i:i+len(x)]+=x*g*np.sin((pan+1)*np.pi/4)*1.2
def both(c,x,d,w,pan=0): add(dry,c,x,d,pan); add(wet,c,x,w,pan)
def env(m,a,r):
    e=np.ones(m);a=int(a*sr);r=int(r*sr);e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2;e[-r:]*=np.cos(np.linspace(0,np.pi/2,r))**2;return e
def sweep(d,f0,f1,q=.5,peak=.6,p=2.5):   # moving-band whoosh
    m=int(d*sr);u=np.linspace(0,1,m);x=nz(m);o=np.zeros(m);K=14;edges=np.linspace(0,1,K)
    for k in range(K):
        f=f0*(f1/f0)**edges[k];w=np.exp(-((u-edges[k])*K/1.5)**2);o+=bp(x,f*(1-q/2),min(f*(1+q/2),sr*.45),1)*w
    e=np.where(u<peak,(u/peak)**p,((1-u)/(1-peak))**1.6);o*=e;return o/np.abs(o).max()
def drop(d,f0,f1,k=6,dr=1.6):
    m=int(d*sr);u=np.arange(m)/sr;f=f1+(f0-f1)*np.exp(-u*k*3);x=np.sin(tp*np.cumsum(f)/sr)*np.exp(-u*k/ d*.9);x[:96]*=np.linspace(0,1,96);return np.tanh(x*dr)/np.tanh(dr)*env(m,.001,.05)
def saw(f,m,det=(0,)):
    u=np.arange(m)/sr;o=np.zeros(m)
    for c in det:
        g=f*2**(c/1200);ph=R.uniform(0,6.28)
        for h in range(1,min(18,int(5000/g))+1):o+=np.sin(tp*g*h*u+ph*h)/h
    return o/len(det)
# ---------- 1. opening
air=lp(hp(nz(n),120),900);air/=air.std();add(dry,0,air*np.clip(t/.3,0,1)*(t<5.98)*.006)
both(.38,sweep(.72,240,1500,.8,.72,2),.20,.05,-.15)                    # arm swing
both(.72,sweep(.72,500,5200,.7,.62,2.2),.34,.12,.2);both(.76,sweep(.8,120,420,.9,.65),.38,.08)
both(1.27,drop(1.6,96,30,5),.62,.10)
m=int(4.75*sr);u=np.arange(m)/sr;q=u/u[-1]
dr=lp(saw(41.2,m,(-7,0,6))+.6*saw(61.7,m,(-5,5)),170);dr/=np.abs(dr).max();add(dry,1.25,dr*env(m,1.2,.012)*(.45+.55*q**1.5),.40)
for f,pn,s in((329.6,-.7,0),(349.2,.7,1.1),(493.9,-.3,2.0),(523.3,.35,2.7)):   # tense strings, rising
    tr=.72+.28*np.sin(tp*(5+3*q)*u+s);b=np.clip((u-s)/1.6,0,1)
    g=np.cumsum(f*2**(q**2*1.0/12))/sr;x=sum(np.sin(tp*g*h+s*h)/h**1.25 for h in range(1,9));x=lp(x,1500)
    add(dry,1.25,x*tr*b*(.18+.82*q**2)*env(m,.3,.012),.028,pn);add(wet,1.25,x*tr*b*(.2+.8*q**2)*env(m,.3,.012),.03,-pn)
r=sweep(3.2,300,6500,.5,.995,3.2);both(2.78,r*env(len(r),.1,.008),.13,.03)
c=1.75;gap=.92
while c<5.85:                                                            # heartbeat, slightly accelerating
    v=.34+.30*(c-1.7)/4.2;add(dry,c,lp(drop(.32,78,44,1.2,1.3),180),v);add(dry,c+.19,lp(drop(.28,66,40,1.2,1.3),160),v*.62);c+=gap;gap*=.93
# ---------- 2. freeze
u=np.arange(int(1.6*sr))/sr;ting=sum(a*np.sin(tp*f*u)*np.exp(-u*k) for f,a,k in((2637,1,5),(3951,.5,7),(5274,.25,10),(7040,.12,14)));ting[:60]*=np.linspace(0,1,60)
both(6.0,ting,.035,.07,.25);add(dry,6.0,hp(nz(300),2500)*np.exp(-np.arange(300)/40),.10)
# ---------- 3. minimal groove under the text (96 bpm)
beat=60/96;st=7.15;both(st,drop(1.5,70,36,4),.42,.08)
def pluck(f,d=.5,br=3.2):
    u=np.arange(int(d*sr))/sr;x=sum(np.sin(tp*f*h*u+.2*h)*np.exp(-u*(5+br*h))/h for h in range(1,8));x[:48]*=np.linspace(0,1,48);return x
sq=[110,164.8,220,164.8,246.9,220,164.8,130.8]
c=st+beat;k=0
while c<12.05:
    f=sq[k%8]*2;add(mus,c,lp(pluck(f),1700+250*k**.5),.085,-.35 if k%2 else .35);add(mwet,c,pluck(f),.03,.35 if k%2 else -.35)
    if k%4==0:add(dry,c,lp(drop(.4,72,41,1.6,1.2),220),.40)
    if k%4==2:add(dry,c,bp(nz(2400),1800,7000)*np.exp(-np.arange(2400)/420),.022)
    c+=beat/2;k+=1
m=int(5.2*sr);pd=lp(saw(110,m,(-9,8))+.7*saw(164.8,m,(-7,7))+.5*saw(261.6,m,(-6,8)),620);add(mus,st,pd/np.abs(pd).max()*env(m,1.4,.1),.085,-.2);add(mwet,st,pd/np.abs(pd).max()*env(m,1.4,.1),.05,.3)
for c in(7.75,9.3,10.85,18.2,18.85):both(c-.06,sweep(.42,900,4200,.7,.45,1.5),.030,.03,.2)
rv=sweep(.72,200,7000,.8,.985,2.6);both(11.93,rv*env(len(rv),.05,.006),.24,.03)
# ---------- 4. impact (12.72): transient / crack / body / sub / debris
I=12.72
add(dry,I,hp(nz(900),1500)*np.exp(-np.arange(900)/70),.42);both(I,drop(2.6,150,29,6.5,2.4),.95,.10)
b=lp(nz(int(1.1*sr)),620);b/=b.std();both(I,np.tanh(b*.8)*np.exp(-np.arange(len(b))/sr*7.5),.40,.24)
b=bp(nz(int(.5*sr)),700,3400);b/=b.std();both(I+.004,b*np.exp(-np.arange(len(b))/sr*21),.15,.12)
def chip(f,d):
    m=int(d*5*sr);u=np.arange(m)/sr;x=(np.sin(tp*f*u)+.6*np.sin(tp*f*1.52*u)+.4*np.sin(tp*f*2.31*u))*np.exp(-u/d)+.8*bp(nz(m),f*.7,min(f*2.6,20000),1)*np.exp(-u/(d*.45));return x/np.abs(x).max()
for i in range(34):both(I+abs(R.normal(0,.045)),chip(R.uniform(650,2600),R.uniform(.004,.013)),R.uniform(.05,.17),.035,R.uniform(-.8,.8))   # dry woody crack
for i in range(60):                                                                                                                       # sparse debris
    c=I+.12+R.exponential(.42);both(c,chip(R.uniform(1300,5200),R.uniform(.002,.007)),R.uniform(.008,.045)*np.exp(-(c-I)*.8),.02,R.uniform(-1,1))
d=bp(nz(int(2.0*sr)),1500,8000);both(I+.02,d/d.std()*np.exp(-np.arange(len(d))/sr*3.2),.022,.02)                                        # dust hiss
m=int(2.4*sr);pd=lp(saw(55,m,(-6,6))+.5*saw(82.4,m,(-6,6)),260);add(mus,I+.1,pd/np.abs(pd).max()*env(m,.3,.9),.20)
# ---------- 5. light gathers, product, logo
rv=sweep(.85,700,9000,.7,.98,2.4);both(17.18,rv*env(len(rv),.05,.02),.085,.06)
def ep(f,d=2.6,v=1):
    u=np.arange(int(d*sr))/sr;x=np.sin(tp*f*u+1.1*v*np.exp(-u*4)*np.sin(tp*f*2*u))*np.exp(-u*1.7)+.16*np.sin(tp*f*4*u)*np.exp(-u*7);x[:160]*=np.linspace(0,1,160);return x*env(len(x),.002,.3)
def chord(c,fs,g=.07,stag=.035,d=2.8):
    for i,f in enumerate(fs):add(mus,c+i*stag,ep(f,d),g,(-.5,.5,-.25,.25,0)[i%5]);add(mwet,c+i*stag,ep(f,d),g*.7,(.5,-.5,.25,-.25,0)[i%5])
def warm(c,d,fs,g):
    m=int(d*sr);x=sum(saw(f,m,(-8,0,7)) for f in fs);x=lp(x,900);x/=np.abs(x).max();add(mus,c,x*env(m,.6,.8),g,-.3);add(mwet,c,x*env(m,.6,.8),g*.8,.3)
chord(18.0,(174.6,261.6,329.6,440));warm(18.0,3.2,(87.3,174.6,261.6,329.6),.10);both(18.0,drop(1.2,80,43.6,4,1.2),.32,.05)
rv=sweep(.75,300,5200,.7,.93,2.2);both(20.4,rv,.12,.07,.35)
L=21.1;both(L,drop(2.6,110,32.7,6,1.7),.72,.10);b=lp(nz(int(.6*sr)),900);both(L,b/b.std()*np.exp(-np.arange(len(b))/sr*14),.10,.12)
chord(L,(130.8,196,261.6,329.6,493.9),.085,.045,3.4);warm(L,3.4,(65.4,130.8,196,329.6),.13)
chord(22.32,(220,261.6,329.6,392),.055);warm(22.0,2.4,(110,220,261.6,392),.10);chord(23.65,(174.6,261.6,329.6,440),.055);warm(23.4,2.4,(87.3,174.6,261.6,440),.10)
chord(25.25,(196,293.7,392,493.9),.075);warm(25.0,2.3,(98,196,293.7,392),.12);both(25.25,drop(1.2,90,49,4,1.3),.34,.05)
chord(26.95,(130.8,261.6,392,523.3,659.3),.09,.05,2.8);warm(26.85,2.3,(65.4,130.8,261.6,392),.15);both(26.95,drop(2.2,95,32.7,5,1.4),.5,.08);both(26.97,ting,.018,.045,-.2)
# ---------- space, ducking, master
def ir(d,k,seed,lo=250,hi=6500):
    r=np.random.default_rng(seed);m=int(d*sr);x=r.normal(0,1,m)*np.exp(-np.arange(m)/sr*k);x=lp(hp(x,lo),hi);x=np.concatenate([np.zeros(int(.018*sr)),x]);return x/np.sqrt((x**2).sum())
W=np.stack([fftconvolve(wet[i],ir(2.6,2.6,20+i))[:n] for i in(0,1)]);MW=np.stack([fftconvolve(mwet[i],ir(3,2.2,30+i))[:n] for i in(0,1)])
cut=np.where((t>6.0)&(t<6.9),.0,1);cut=np.convolve(cut,np.ones(480)/480,'same')
W0=W.copy();pre=np.clip((t-5.98)/.02,0,1)*np.clip((6.9-t)/.3,0,1);W=W*(1-.45*pre)
duck=1-.6*np.where(t>=I,np.exp(-(t-I)*3),0)-.35*np.where(t>=L,np.exp(-(t-L)*5),0)
M=dry+W*1.0+(mus+MW)*duck
M=np.stack([hp(x,24) for x in M]);
low=np.stack([lp(x,125) for x in M]);har=np.stack([lp(hp(np.tanh(x*5)*.5,130),900) for x in low])   # phone-audible harmonics from the sub
pres=np.stack([bp(x,900,7000,1) for x in M]);M=M-.62*low+.34*har+.75*pres
M=np.tanh(M*1.7)/1.1
fo=np.clip((29.4-t)/.6,0,1)**1.3;M*=fo;M/=np.abs(M).max()/.89
wavfile.write('snd5.wav',sr,(M.T*32767).astype(np.int16))
for a,b in((0,1),(1.3,3),(3,5.9),(6.1,7),(7.2,12),(12.7,13.2),(13.3,14.6),(15.4,18),(18.5,20),(26,27)):print(a,b,round(20*np.log10(np.sqrt((M[:,int(a*sr):int(b*sr)]**2).mean())+1e-9),1))
