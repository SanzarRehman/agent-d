import cv2, numpy as np, sys, subprocess, math
from multiprocessing import Pool
W,H,FPS=1080,1920,60; T_END=7.0
def load(f,lo):
    a=cv2.imread(f).astype(np.float32); return np.clip((a-lo)*255/(255-lo),0,255)
I={k:load(f'nb/{k}.jpg',lo) for k,lo in dict(hand_w=14,mid=20,tip=16,needle=12,syr=17).items()}
def anchor(im,down,x0,x1,th=45):
    g=im.max(2); s=g[:,int(x0*g.shape[1]):int(x1*g.shape[1])]; rows=np.where((s>th).sum(1)>=3)[0]
    y=rows.max() if down else rows.min()
    r=np.where(s[y-6 if down else y+10]>th)[0]; return (r.mean()+x0*g.shape[1],float(y))
A=dict(hand_w=anchor(I['hand_w'],1,.25,.38),mid=anchor(I['mid'],1,.4,.6),tip=anchor(I['tip'],1,.3,.7),needle=anchor(I['needle'],0,.4,.6),syr=anchor(I['syr'],0,.45,.55,70))
def ss(a,b,t): t=min(1,max(0,(t-a)/(b-a))); return t*t*t*(t*(6*t-15)+10)
def put(acc,k,scale,x,y,w):
    if w<=.003: return
    im=I[k]; s=scale*W/im.shape[1]; ax,ay=A[k]
    if s<.7: # antialias
        im=cv2.GaussianBlur(im,(0,0),.35/s)
    M=np.float32([[s,0,x*W-ax*s],[0,s,y*H-ay*s]])
    o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    np.maximum(acc,0,out=acc); acc+=np.clip(o,0,255)*w
Z0=.66
def frame(t):
    t=min(t,6.0)
    z=ss(.86,1.34,t); m=min(1,max(0,(t-1.3)/4.7)); m_=1-(1-m)**1.12
    Z=Z0*(24/Z0)**z*(1+.15*m_)
    trem=.0012*math.sin(t*23)+.0008*math.sin(t*37+1)
    lift=-.012*ss(.15,.55,t); u=min(1,max(0,(t-.55)/.42)); stab=.125*u*u*(3-2*u)
    yp=.415+lift+stab+trem*(1-z)
    yn=.60
    mp=.125+(.476-.125)*m_; mn=1.03+(.522-1.03)*m_
    yp=yp+(mp-yp)*z; yn=yn+(mn-yn)*z
    x=.5+.0009*math.sin(t*1.7)*(z>0)
    P=np.zeros((H,W,3),np.float32); N=np.zeros_like(P)
    # crossfades in log-zoom
    lz=math.log(Z); f=lambda a,b:ss(math.log(a),math.log(b),lz)
    a1=f(1.5,3.0); a2=f(9,17); b1=f(3,7)
    put(P,'hand_w',Z*1800/1530,x+trem*.5*(1-z),yp,1-a1); put(P,'mid',Z/3.67,x,yp,a1*(1-a2)); put(P,'tip',Z/22,x,yp,a2)
    put(N,'syr',Z,x,yn,1-b1); put(N,'needle',1.35*Z/22,x,yn,b1)
    if t>1.3: N*=.55+.5*ss(3.5,5.9,t)
    return np.maximum(P,N)
yy,xx=np.mgrid[0:H,0:W]; vig=(1-.35*np.clip((((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.62))**2)-.45,0,1))[...,None].astype(np.float32)
def render(i):
    cv2.setNumThreads(1); t=i/FPS; n=20 if .84<t<1.36 else (8 if .5<t<=.84 else 1)
    a=sum(frame(t+(j/n)*.75/FPS) for j in range(n))/n
    a*=vig; r=np.random.default_rng(min(i,int(6*FPS)))
    g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)*4.2
    a+= (g*(.25+.75*np.clip(a.max(2)/90,0,1)))[...,None]
    return np.clip(a,0,255).astype(np.uint8)
if __name__=='__main__':
    print(A)
    if sys.argv[1]=='test':
        fr=[render(int(float(t)*FPS)) for t in sys.argv[2].split(',')]
        cv2.imwrite('ct.png',np.hstack([cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA) for f in fr])); sys.exit()
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
    with Pool(4) as q:
        for f in q.imap(render,range(int(T_END*FPS)),chunksize=2): p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
