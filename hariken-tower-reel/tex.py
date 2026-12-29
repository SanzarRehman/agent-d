import numpy as np,cv2
R=np.random.default_rng(3)
def fbm(h,w,o,ax=1,ay=1,p=.55):
    f=np.zeros((h,w),np.float32);a=1
    for k in o:f+=a*cv2.resize(R.normal(0,1,(max(2,int(k*ay)),max(2,int(k*ax)))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a*=p
    return (f-f.min())/(f.max()-f.min())
# oak veneer (grain runs along v)
def oak(h,w,base=(128,172,206),amp=1.):
    g=fbm(h,w,(6,14,40,120),ax=3,ay=.35);r=np.sin(g*46+fbm(h,w,(3,),1,.3)*8)*.5+.5;fi=fbm(h,w,(300,500),ax=1.6,ay=.05)
    k=(.86+amp*(.12*g+.06*r+.10*fi))[...,None];return np.clip(np.array(base)*k,0,255)
cv2.imwrite('tex/oak.png',oak(2048,2048))
# herringbone floor
S=2048;fl=np.zeros((S,S,3),np.float32);hm=np.ones((S,S),np.float32);L,Wd=512,128;src=[oak(L,Wd*8,(118,158,190)) for _ in range(6)]
def plank(x,y,v):
    k=R.integers(6);o=R.integers(0,7)*Wd;t=src[k][:,o:o+Wd]*R.uniform(.88,1.06);h=np.ones((L,Wd),np.float32);h[:2]=h[-2:]=0;h[:,:2]=h[:,-2:]=0;t=t*(.55+.45*h[...,None])
    if not v:t=t.transpose(1,0,2);h=h.T
    yy=(np.arange(t.shape[0])+y)%S;xx=(np.arange(t.shape[1])+x)%S;fl[np.ix_(yy,xx)]=t;hm[np.ix_(yy,xx)]=h
# simple robust herringbone: per-pixel lookup
yy,xx=np.mgrid[0:S,0:S];cx,cy=xx//Wd,yy//Wd;m=(cx-cy)%8;hor=m<4
bx=np.where(hor,cx-m,cx);by=np.where(hor,cy,cy-(7-m));ux=xx-bx*Wd;uy=yy-by*Wd
u=np.where(hor,uy,ux)%Wd;v=np.where(hor,ux,uy)%L;idx=((bx%16)*31+(by%16)*17+hor*7)
br=R.uniform(.86,1.07,997)[idx%997];kk=R.integers(0,6,997)[idx%997];of=R.integers(0,7,997)[(idx*3)%997]*Wd
st=np.stack(src);fl=st[kk,v,u+of]*br[...,None];e=np.minimum(np.minimum(u,Wd-1-u),np.minimum(v,L-1-v));hm=np.clip(e/2.5,0,1).astype(np.float32);fl*=(.5+.5*hm)[...,None]
cv2.imwrite('tex/floor.png',np.clip(fl,0,255));cv2.imwrite('tex/floor_h.png',hm*255)
# marble
M=2048;yy,xx=np.mgrid[0:M,0:M]/M;w1=fbm(M,M,(3,6),p=.5);w2=fbm(M,M,(4,9,20,45),p=.5);cl=fbm(M,M,(3,7,18,50));V=np.zeros((M,M))
for f,a,o,k,wd in((1.6,.9,.2,.60,120),(2.7,1.25,1.7,.34,190),(4.3,.6,.9,.20,260)):
    q=(xx*np.cos(a)+yy*np.sin(a))*f+w1*1.7+w2*.55+o;d=np.abs((q%1)-.5);V+=k*(np.exp(-d*wd)+.30*np.exp(-d*22))*np.clip(w2*2.2-.55+.3*np.sin(yy*9+o),.05,1)
cv2.imwrite('tex/marble.png',np.clip(np.array([223,230,234])*(1-.07*cl)[...,None]-V[...,None]*np.array([92,96,98]),0,255))
# dusk river view (own painting: far bank, city lights, reflections)
H,Wi=1400,2800;y=np.linspace(0,1,H)[:,None];hz=.56
stops=[(0,(70,28,10)),(.25,(120,56,22)),(.42,(150,92,62)),(.52,(150,120,140)),(hz,(140,140,190))]
sky=np.stack([np.interp(y[:,0],[s[0] for s in stops],[s[1][c] for s in stops]) for c in range(3)],-1)[:,None].repeat(Wi,1).astype(np.float32)
cl=fbm(H,Wi,(4,9,22,60),ax=1.2,ay=3.2);cl=np.clip((cl-.48)*3,0,1)[...,None]*np.clip(1-abs(y-.25)/.4,0,1)[...,None];sky=sky*(1-.5*cl)+np.array([120,86,80])*.45*cl
hy=int(H*hz)
for d,c,a in((60,(110,78,66),1.4),(34,(70,46,36),3.1)):
    n=fbm(1,Wi,(8,20,50),a,1)[0] if False else cv2.resize(R.normal(0,1,(1,int(9*a))).astype(np.float32),(Wi,1),interpolation=cv2.INTER_CUBIC)[0]
    n=(n-n.min())/(n.max()-n.min())
    for x in range(Wi):sky[hy-int(d*(.25+.75*n[x])):hy,x]=c
lt=np.zeros((H,Wi,3),np.float32)
for _ in range(900):
    x=R.integers(0,Wi);yy0=hy-1-int(abs(R.normal(0,7)));b=R.uniform(.25,1)**2;c=np.array([(120,190,255),(190,225,255),(235,240,255)][R.integers(3)])*b;cv2.circle(lt,(int(x),yy0),1,c.tolist(),-1)
for _ in range(26):
    x=R.integers(0,Wi);bw=R.integers(14,40);bh=R.integers(26,95);sky[hy-bh:hy,x:x+bw]=(62,44,38)
    for a in range(hy-bh+4,hy-3,6):
        for b in range(x+3,min(x+bw-3,Wi),6):
            if R.random()<.45:lt[a:a+2,b:b+2]=np.array([110,185,250])*R.uniform(.3,1)
img=np.clip(sky+lt*1.5+cv2.GaussianBlur(lt,(0,0),7)*3,0,255);n=H-hy;ref=img[hy-n:hy][::-1].copy();ref=cv2.GaussianBlur(ref,(0,0),sigmaX=2,sigmaY=26)*1.05
rp=fbm(n,Wi,(40,90,200),ax=1.2,ay=2.2)[...,None];t=np.linspace(0,1,n)[:,None,None];water=ref*(.62+.5*rp)*(1-.45*t)+np.array([58,30,12])*.5*t
lr=cv2.GaussianBlur(lt[hy-n:hy][::-1]*3,(0,0),sigmaX=2.2,sigmaY=60)*7*(.4+rp);img[hy:]=np.clip(water+lr,0,255);cv2.imwrite('tex/dusk.jpg',img,[1,95])
# art: quiet river with one boat
A=np.full((1000,800,3),(222,232,238),np.float32);X=np.arange(800)
def band(y0,amp,f,ph,c):
    yv=(y0+amp*np.sin(X/800*6.28*f+ph)+amp*.4*np.sin(X/800*15*f)).astype(int)
    for x in X:A[yv[x]:,x]=c
cv2.circle(A,(540,270),88,(96,150,222),-1,cv2.LINE_AA);band(470,34,.7,1,(168,182,176));band(570,26,.9,2.6,(118,126,88));band(660,12,.6,.4,(196,208,206));band(800,16,.8,4,(92,92,52))
cv2.fillPoly(A,[np.array([[250,722],[470,722],[430,752],[290,752]])],(48,60,84),cv2.LINE_AA);cv2.fillPoly(A,[np.array([[352,560],[352,716],[448,716]])],(82,120,190),cv2.LINE_AA)
cv2.imwrite('tex/art.png',np.clip(A*(.95+.1*fbm(1000,800,(200,400)))[...,None],0,255))
