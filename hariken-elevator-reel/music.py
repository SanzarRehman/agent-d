import numpy as np,mido,subprocess,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;T=42;N=SR*T;rg=np.random.default_rng(7);tt=np.arange(N)/SR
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
pz=[];ce=[];st=[];pn=[];tim=[];be=[]
# tense part: running plucked strings, getting fuller until the money burns
def tense(a,b,roots,v0,v1,low=True):
    t=a;k=0
    while t<b-.02:
        u=(t-a)/(b-a);r=roots[int((t-a)//2)%len(roots)];pz.append((t,r+[12,19,24,19,15,19,24,27][k%8],.13,mix(v0,v1,u)+(14 if k%4==0 else 0)));
        if k%4==0 and low:ce.append((t,r,.26,mix(58,92,u)))
        if k%8==6 and u>.35:ce.append((t,r+7,.13,mix(58,88,u)))
        if u>.25 and k%16==0:st.append((t,r+12,1.95,mix(30,66,u)));st.append((t,r+15,1.95,mix(30,62,u)));st.append((t,r+19,1.95,mix(30,62,u)))
        t+=.125;k+=1
mix=lambda a,b,u:a+(b-a)*u
tense(1.0,11.45,[38,38,34,31,33,33],46,82)
for t in(1.0,1.9,2.95,4.05,6.3,7.8,8.85,10.0):tim.append((t,38,.5,86))
for i in range(12):tim.append((10.7+i*.0625,38,.06,44+i*4))
# someone with a coin: almost nothing
for t,n in((11.9,74),(12.5,77),(13.1,81)):pn.append((t,n,1.2,44))
# sly part: still slow, exactly the same
for i,n in enumerate([50,None,57,None,53,None,57,None,50,None,57,None,56,57,None,None]):
    if n:pz.append((15.9+i*.25,n,.18,62))
for i in range(5):pz.append((18.05+i*.0,50+[0,3,7,12,15][i],.3,50))
for i in range(9):st.append((19.85+i*.12,62+i,.14,34+i*6))
# the mirror: warm, wide, bright
def warm(a,ch,d,v):
    for n in ch:st.append((a,n,d,v))
    ce.append((a,ch[0]-12,d,v+12))
    for i,n in enumerate([ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+24,ch[2]+12,ch[1]+12]):
        if i*.28<d-.1:pn.append((a+i*.28,n,1.6,v+6))
warm(22.62,[53,57,60,64],1.75,70);be+=[(22.62+i*.07,n,2.5,58-i*3) for i,n in enumerate([77,81,84,88,89,93])]
warm(24.35,[55,59,62],1.75,46);pn+=[(26.15,76,2,40),(27.4,72,2.2,36)];ce.append((26.1,45,2.7,46))
tense(28.8,34.8,[38,34,33],44,78)
for t in(28.8,31.1):tim.append((t,38,.5,82))
warm(35.0,[53,57,60],1.95,54);warm(37.05,[48,55,60,64],4.6,74);be+=[(37.3+i*.08,n,3,50-i*3) for i,n in enumerate([72,76,79,84,88])]
for i in range(8):pn.append((38.7+i*.33,[72,76,79,84,79,76,79,84][i],1.5,46))
m=syn('pz',45,pz,.9)*1.0+syn('ce',43,ce,.8)*.9+syn('st',48,st,.55)*.75+syn('pn',0,pn,.9)*.9+syn('tim',47,tim,.9)*.8+syn('be',11,be,.6)*.6
L=int(.3*SR);e=np.arange(L)/SR;kick=np.sin(2*np.pi*(47*e+14*(1-np.exp(-e*30))/30*5))*np.exp(-e*12)
for a,b in((1.0,11.4),(28.8,34.8)):
    for i in range(int((b-a)/.5)):add(m,kick,a+i*.5,.26 if i%2==0 else .15)
    for i in range(int((b-a)/.25)):add(m,bp(rg.normal(0,1,1500),5000,11000)*np.exp(-np.arange(1500)/260),a+i*.25,.05 if i%2 else .025,.3)
g=np.ones(N);g[(tt>11.42)&(tt<11.62)]=.0;g[(tt>20.95)&(tt<22.60)]=0;g[(tt>14.55)&(tt<15.85)]=.0;g=fftconvolve(g,np.ones(960)/960,'same');m*=g[:,None]
fx=np.zeros((N,2))
def noise(d,a,b,pk,cr=.9):
    n=int(d*SR);x=np.linspace(0,1,n);env=np.where(x<pk,(x/pk)**2,((1-x)/(1-pk))**1.6);c=np.repeat(rg.random(n//90+1)**3,90)[:n];return bp(rg.normal(0,1,n),a,b)*env*(1-cr*.5+cr*c)
def slam(t,g):   # heavy metal doors meeting
    n=int(.9*SR);e=np.arange(n)/SR;x=np.sin(2*np.pi*52*e)*np.exp(-e*9)*1.1+sum(np.sin(2*np.pi*f*e+f)*np.exp(-e*k)*a for f,k,a in((143,14,.45),(231,17,.35),(417,24,.25),(689,30,.16),(1210,40,.1)))+bp(rg.normal(0,1,n),300,4000)*np.exp(-e*60)*.8;add(fx,x,t,g)
add(fx,noise(.32,200,3000,.95,.2),0,.5);slam(.30,.60)
ding=lambda f,d=1.1:(lambda e:(np.sin(2*np.pi*f*e)+.35*np.sin(2*np.pi*f*2.76*e)*np.exp(-e*6))*np.exp(-e*4.5)*np.minimum(1,e*900))(np.arange(int(d*SR))/SR)
for t in(1.9,2.95,6.3,11.5,15.9,24.3,26.1,28.8,31.1):add(fx,noise(.26,1400,8500,.25),t-.05,.22)
for i in range(74):add(fx,bp(rg.normal(0,1,1500),900,5200)*np.exp(-np.arange(1500)/240),4.05+1.95*(i/74)**.55,.09,rg.uniform(-.6,.6))
slam(8.02,.42);add(fx,noise(1.4,350,1800,.5),10.0,.35);add(fx,ding(1560,.9),11.92,.07);add(fx,ding(2080,.9),13.15,.07)
for i in range(3):add(fx,noise(.5,500,3500,.3),13.95+i*.07,.14)
tick=bp(rg.normal(0,1,3000),1500,5200)*np.exp(-np.arange(3000)/260)
for i,t in enumerate((21.05,21.8,22.45)):add(fx,tick,t,.55,(-.35,.35,0)[i])
add(fx,ding(1174,2.2),22.62,.16);add(fx,ding(1760,2.0),22.66,.10);add(fx,noise(.9,3000,12000,.05,.3),22.6,.18)
for i in range(9):add(fx,tick,26.3+i*.28,.10*(1-i/12),-.3+.6*(i%2))
for t,f in((31.3,620),(32.52,554),(33.72,494)):add(fx,tick,t,.6);add(fx,ding(f,.8),t+.03,.15)
add(fx,noise(.9,200,2600,.5,.2),35.62,.26);add(fx,noise(.6,200,2600,.4,.2),37.12,.26);add(fx,ding(1318,1.6),37.15,.12);add(fx,ding(1046,1.8),37.45,.12);add(fx,noise(.75,200,3000,.97,.2),41.25,.40)
v=wavfile.read('vo.wav')[1].astype(float)/32768;v=sosfilt(butter(2,75,'high',fs=SR,output='sos'),v);v=v+.12*sosfilt(butter(1,180,'low',fs=SR,output='sos'),v)
w=int(.12*SR);en=np.sqrt(fftconvolve(v**2,np.ones(w)/w,'same').clip(1e-9));act=en>.01;k=np.where(act,(np.median(en[act])/en.clip(.012))**.35,1).clip(.6,1.7);v=v*fftconvolve(k,np.ones(w)/w,'same')
V=np.zeros(N);i=int(.35*SR);V[i:i+len(v)]=v[:N-i];V*=.14/np.sqrt((v[act]**2).mean())
en=np.sqrt(fftconvolve(V**2,np.ones(w*2)/(w*2),'same').clip(1e-12));h=np.hanning(int(.4*SR));d=fftconvolve(np.clip(en/.07,0,1),h/h.sum(),'same')
on=np.abs(m).sum(1)>1e-3;m*=.105/np.sqrt((m[on]**2).mean());fade=np.clip((T-tt)/.5,0,1)
M=m*((1-.60*d)*fade)[:,None];mixd=V[:,None]+M+fx*((1-.3*d)*fade)[:,None];mixd=np.tanh(mixd*1.15)/1.15
q=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1);a=d>.8;print('peak',abs(mixd).max().round(2),'| talking: voice',q(V[a]),'music',q(M[a]),'fx',q(fx[a]));print('mix per 2s',[q(mixd[i*2*SR:(i+1)*2*SR]) for i in range(21)],'silence',q(mixd[int(21.3*SR):int(21.7*SR)]));wavfile.write('mix.wav',SR,(mixd*32767).astype(np.int16))
