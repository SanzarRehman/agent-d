import cv2,numpy as np,sys,os
W,H=1080,1920;FPS=30;BAR=1.875;NF=375;G=np.random.default_rng(5);P=7.2;cv2.setNumThreads(1)
gy=np.arange(P/2,H,P*.866);gx=np.arange(P/2,W,P);X0,Y0=np.meshgrid(gx,gy);X0=X0+(np.arange(len(gy))[:,None]%2)*P/2;X0=X0.ravel();Y0=Y0.ravel();N=len(X0)
def samp(im):
    q=cv2.GaussianBlur(im,(0,0),P*.32);return q[np.clip(Y0,0,H-1).astype(int),np.clip(X0,0,W-1).astype(int)].astype(np.float32)/255
def load(p):
    i=cv2.imread(p,cv2.IMREAD_UNCHANGED);return cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA)
def target(im,keep=None,depth=None,gain=1.):
    c=samp(im[...,:3]);
    if keep is not None:c=c*samp(cv2.merge([keep]*3))[:,:1]
    c=np.clip(c*gain,0,1);l=c.max(1);z=np.zeros(N) if depth is None else depth[np.clip(Y0,0,H-1).astype(int),np.clip(X0,0,W-1).astype(int)]
    r=P*.50*np.clip(l,.0,1)**.42;col=c/np.maximum(l,.05)[:,None]*np.clip(l,.0,1)[:,None]**.72
    return dict(x=X0-W/2,y=Y0-H/2,z=z.astype(np.float32),r=np.where(l<.035,0,r),c=col)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
girl=load('../nb/girl2.jpg');blob=lambda x,y,a,b:np.exp(-(((xx-x)/a)**2+((yy-y)/b)**2)**1.6)
dg=np.maximum.reduce([170*blob(590,800,210,330),110*blob(590,1400,420,520),235*blob(760,1290,210,150)])
dr=load('../nb/dress.jpg');hs=cv2.cvtColor(dr,cv2.COLOR_BGR2HSV);mk=((hs[...,0]>85)&(hs[...,0]<115)&(hs[...,1]>90)).astype(np.uint8)*255
mk=cv2.morphologyEx(mk,cv2.MORPH_CLOSE,np.ones((45,45),np.uint8));mk=cv2.morphologyEx(mk,cv2.MORPH_OPEN,np.ones((15,15),np.uint8));n,lb,st,_=cv2.connectedComponentsWithStats(mk);mk=(lb==1+st[1:,4].argmax()).astype(np.uint8)*255
hg=((dr.astype(int).max(-1)<70)&(yy<240)).astype(np.uint8)*255;wd=((hs[...,0]>8)&(hs[...,0]<22)&(hs[...,1]>105)&(yy>280)&(yy<500)&(xx>400)&(xx<720)).astype(np.uint8)*255
mk=np.maximum(mk,np.maximum(hg,cv2.morphologyEx(wd,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))));dd=cv2.GaussianBlur(mk.astype(np.float32),(0,0),60)/255*150
la=load('../nb/lantern.png');ld=130*blob(540,1000,260,420)
VG=(255*np.clip(.16+blob(500,900,430,900),0,1)*np.clip((1900-yy)/500,.0,1)).astype(np.uint8)
VL=(255*np.clip(blob(540,1000,470,640),0,1)).astype(np.uint8)
a2=lambda i:(i[...,:3].astype(np.float32)*i[...,3:]/255).astype(np.uint8)
t_time=target(a2(load('m_time.png')));t_logo=target(a2(load('m_logo.png')));t_girl=target(girl,VG,dg,.86);t_dress=target(dr,mk,dd,1.45);t_lamp=target(la,VL,ld,1.1)
AM=np.array([77,166,255],np.float32)/255
one=dict(x=G.normal(0,1,N)*11,y=G.normal(0,1,N)*11,z=np.zeros(N,np.float32),r=np.where(np.arange(N)%5==0,1.6,0),c=np.tile(AM,(N,1)))
# timeline: (time the picture is complete-ish, target)
K=[(0,one),(.47,t_time),(BAR,t_girl),(3*BAR,t_dress),(4*BAR,t_lamp),(5*BAR,t_logo)];D=[.5,.55,.8,.7,.7,.8]
def shuf(t,k):   # neighbours travel together in small groups, groups swap places
    b=(X0//54).astype(int)+(Y0//54).astype(int)*21;o=np.random.default_rng(k).permutation(b.max()+1);return np.lexsort((np.arange(N),o[b]))
ph=G.uniform(0,6.283,N);rn=G.normal(0,1,(N,3)).astype(np.float32);dl=G.uniform(0,1,N)
def disc(r):
    k=int(np.ceil(r+1));y,x=np.mgrid[-k:k+1,-k:k+1];return np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32)
RB=np.array([.7,1.1,1.5,1.9,2.3,2.7,3.2,4,5.5,8.]);KR=[disc(r) for r in RB]
def splat(x,y,r,c):
    o=np.zeros((H,W,3),np.float32);ok=(r>.35)&(x>4)&(x<W-6)&(y>4)&(y<H-6);x,y,r,c=x[ok],y[ok],r[ok],c[ok];b=np.abs(r[:,None]-RB[None]).argmin(1)
    for k in np.unique(b):
        m=b==k;xi=x[m].astype(int);yi=y[m].astype(int);fx=x[m]-xi;fy=y[m]-yi;im=np.zeros((H,W,3),np.float32)
        for dx,dy,w in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
            q=(yi+dy)*W+xi+dx
            for ch in range(3):im[...,ch]+=np.bincount(q,w*c[m,ch],H*W).reshape(H,W).astype(np.float32)
        o+=cv2.filter2D(im,-1,KR[k])
    return o
LG=load('m_logo.png').astype(np.float32)
CP=[(BAR+.45,3*BAR,'c1.png'),(3*BAR+.35,4*BAR,'c2.png'),(4*BAR+.35,5*BAR,'c3.png'),(5*BAR+.7,99,'c4.png')];CI={c:load(c).astype(np.float32) for *_,c in CP}
ease=lambda q:np.where(q<.5,4*q**3,1-(-2*q+2)**3/2)
def frame(i):
    t=i/FPS;k=max(j for j,(a,_) in enumerate(K) if a<=t+1e-6);B=K[k][1];b={q:B[q] for q in B}
    if k and t-K[k][0]<D[k]:
        A=K[k-1][1];sA=shuf(A,k);sB=shuf(B,k+50) if k>1 else np.arange(N)
        q=np.clip(((t-K[k][0])/D[k]*1.45-dl*.45),0,1);e=ease(q)[:,None];p=lambda d,s:np.stack([d['x'],d['y'],d['z']],1)[s]
        pa,pb=p(A,sA),p(B,sB);burst=np.sin(np.pi*q)[:,None];an=burst[:,0]*.9;m=pa*(1-e)+pb*e;x_,y_=m[:,0].copy(),m[:,1].copy();m[:,0]=x_*np.cos(an)-y_*np.sin(an);m[:,1]=x_*np.sin(an)+y_*np.cos(an)
        m+=rn*np.array([120,120,380])*burst;m[:,:2]*=1+.35*burst
        x,y,z=m.T;r=(A['r'][sA]*(1-e[:,0])+B['r'][sB]*e[:,0])*(1-.25*burst[:,0]);c=A['c'][sA]*(1-e)+B['c'][sB]*e;c=c*(1-.45*burst)+AM*.45*burst*np.minimum(1,r[:,None])
    else:x,y,z,r,c=b['x'],b['y'],b['z'],b['r'],b['c']
    # alive: a slow breathing wave through the dots, light sweep, gentle camera drift
    u=t-K[k][0];wv=np.sin(x*.009+y*.006-t*3.1);z=z+wv*9+4*np.sin(ph+t*2.2);r=r*(1+.10*wv)
    bt=(t%(BAR/4))/(BAR/4);ring=np.hypot(x,y)-bt*1500;r=r*(1+.16*np.exp(-(ring/95)**2)*(t>.46));lit=np.exp(-(ring/120)**2)[:,None]*(t>.46);c=np.clip(c*(1+.16*lit),0,1.25)
    if k==0:r=r*(1+.6*np.sin(np.pi*min(1,t/.47))) 
    ya=.16*np.sin(t*.85+.4)*(k in(2,3,4));zo=1+.035*u*(k in(2,3,4));cz=1500
    xr=x*np.cos(ya)+(z-60)*np.sin(ya);zr=-x*np.sin(ya)*.6+(z-60)*np.cos(ya);s=cz/(cz-np.clip(zr,-900,1100))*zo
    im=splat(xr*s+W/2,y*s+H/2,r*s,c)
    g=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);im=im+.22*cv2.resize(cv2.GaussianBlur(g,(0,0),5),(W,H))+.20*cv2.resize(cv2.GaussianBlur(g,(0,0),26),(W,H))
    q=min(1,max(0,(t-5*BAR-.75)/.5));im=im*(1-q)+q*.35*cv2.resize(cv2.GaussianBlur(g,(0,0),12),(W,H))
    im=np.where(im>.75,.75+.25*np.tanh((im-.75)/.25),im)
    im=np.array([20,11,6],np.float32)+im*235
    for a,b_,n in CP:
        q=min(1,max(0,(t-a)/.35))*min(1,max(0,(b_-t)/.12));q=q*q*(3-2*q)
        if q>0:
            o=CI[n];M=np.float32([[1,0,0],[0,1,(1-min(1,(t-a)/.35))*30]]);o=cv2.warpAffine(o,M,(W,H));al=o[...,3:]/255*q;im=im*(1-al)+o[...,:3]*al
    q=min(1,max(0,(t-5*BAR-.75)/.5))
    if q>0:
        o=LG;al=o[...,3:]/255*q;im=im*(1-al)+o[...,:3]*al
    return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='t':cv2.imwrite('t.png',np.hstack([cv2.resize(frame(int(i)),(360,640),interpolation=cv2.INTER_AREA) for i in sys.argv[2].split(',')]))
    else:
        for i in range(int(sys.argv[2])+int(sys.argv[1]),NF,4):cv2.imwrite(f'f/{i:04d}.jpg',frame(i),[1,96])
