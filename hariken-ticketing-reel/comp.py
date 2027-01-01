import cv2,numpy as np,json,math,sys,subprocess,os
W,H=1080,1920;NF=765;G=json.load(open('geo2.json'));CAM=np.array(G['cam']);cv2.setNumThreads(2);R=np.random.default_rng(3)
OV={n:cv2.imread(f'ov/{n}.png',-1).astype(np.float32) for n in('t1','t2','t3','t4','t5','t6','place','s0','s1','s2','s3','seat','end','book','done','ticket')}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VG=(1-.30*np.clip((((xx-W/2)/W)**2*1.5+((yy-H/2)/H)**2*1.9),0,1))[...,None]
SC=np.clip((640-yy)/640,0,1)[...,None]**1.1   # soft dark behind the titles
GR=[cv2.GaussianBlur(R.normal(0,1,(H,W)).astype(np.float32),(0,0),.7)[...,None]*2.6 for _ in range(6)]
def noise(seed,n=6):
    r=np.random.default_rng(seed);o=np.zeros((1200,1200),np.float32);a=1.
    for k in range(n):s=3*2**k;q=r.random((s,s)).astype(np.float32);q=np.pad(q,((0,1),(0,1)),'wrap');o+=a*cv2.resize(q,(1200,1200),interpolation=cv2.INTER_CUBIC);a*=.52
    return (o-o.min())/(o.max()-o.min())
CL=[noise(5),noise(9)]
S01=lambda x:0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)
def proj(P3,f):
    x,y,z,yaw,pit,ln=CAM[f];P=np.atleast_2d(np.asarray(P3,float))-[x,y,z];a,b=math.radians(yaw),math.radians(pit);F=np.array([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]);r=np.array([math.sin(a),-math.cos(a),0]);u=np.cross(r,F);d=P@F;s=ln/36*H/np.maximum(d,.01);return np.stack([W/2+P@r*s,H/2-P@u*s],1),d
def paste(im,o,al,dx=0,dy=0):
    if al<=0:return im
    if dx or dy:o=cv2.warpAffine(o,np.float32([[1,0,dx],[0,1,dy]]),(W,H))
    a=o[...,3:]/255*al;return im*(1-a)+o[...,:3]*a
def text(im,n,f,a,b):   # slides up and fades
    if not a<=f<b:return im
    q=S01((f-a)/9);e=S01((b-f)/6);return paste(im,OV[n],q*e,0,(1-q)*46-(1-e)*24)
glow=np.zeros((257,257),np.float32);gy,gx=np.mgrid[-128:129,-128:129].astype(np.float32);rr=np.hypot(gx,gy);glow=np.exp(-rr/16)*.75+np.exp(-(rr/7)**2)+.30*np.exp(-np.abs(gy)/1.6-np.abs(gx)/46);glow*=np.clip(1-rr/128,0,1)
glow=np.dstack([glow*1.0,glow*.95,glow*.86])
def stamp(im,x,y,g,s,sp=glow):
    n=int(257*s)|1
    if n<5:return
    q=cv2.resize(sp,(n,n));x0,y0=int(round(x-n/2)),int(round(y-n/2));a,b,c,d=max(0,x0),max(0,y0),min(W,x0+n),min(H,y0+n)
    if c>a and d>b:im[b:d,a:c]+=g*q[b-y0:d-y0,a-x0:c-x0]
STAND=[(0,360,lambda a:140<=a<214),(1,382.5,lambda a:214<=a<328),(2,405,lambda a:50<=a<140),(3,427.5,lambda a:a>=328 or a<50)]
# fireworks: 3D sparks behind the far roof, on the beat
FW=[];BT=11.25
for k,(t0,an,h,c) in enumerate([(585,196,92,(60,150,255)),(596,170,112,(90,220,120)),(607.5,214,100,(70,70,255)),(618.75,184,122,(200,225,255)),(630,162,96,(60,150,255)),(635.6,204,116,(90,220,120)),(641,178,104,(70,70,255)),(652.5,152,118,(60,150,255)),(652.5,192,128,(200,225,255)),(658,170,96,(90,220,120))]):
    n=230;v=R.normal(0,1,(n,3));v/=np.linalg.norm(v,axis=1)[:,None];v*=R.uniform(.82,1.05,(n,1))*58;FW.append((t0,np.array([205*math.cos(math.radians(an)),205*math.sin(math.radians(an)),h]),v,np.array(c,np.float32),R.uniform(.8,1.3,n)))
def fire(im,f):
    lay=np.zeros((H,W,3),np.float32);any_=False
    for t0,c,v,col,life in FW:
        t=(f-t0)/24
        if t<-.55 or t>1.9:continue
        any_=True
        if t<0:
            p,d=proj([c+[0,0,(-(-t/.55)**1.6)*c[2]*.55]],f)
            if d[0]>1:cv2.circle(lay,tuple(int(q) for q in p[0]),2,(120,190,255),-1,cv2.LINE_AA)
            continue
        for tr in range(5):   # tail
            s=max(0,t-tr*.035);k=(1-math.exp(-2.6*s))/2.6;P=c+v*k*2.0+np.array([0,0,-5.5*s*s]);p,d=proj(P,f);b=np.clip(1-t/(1.55*life),0,1)**1.3*(1-tr*.18)*(.75+.25*np.sin(f*2.1+np.arange(len(v))))
            hot=np.clip(1-t*3,0,1)
            for (x,y),q in zip(p,b):
                if 0<=x<W and 0<=y<H and q>.03:cv2.circle(lay,(int(x*8),int(y*8)),int(8*(2.3-.25*tr)),tuple(float(z) for z in (col*(1-hot)+255*hot)*q),-1,cv2.LINE_AA,3)
    if any_:
        g=cv2.resize(lay,(W//4,H//4),interpolation=cv2.INTER_AREA);lay=lay*1.25+1.6*cv2.resize(cv2.GaussianBlur(g,(0,0),5),(W,H))+1.1*cv2.resize(cv2.GaussianBlur(g,(0,0),22),(W,H));im=im+lay
    return im
def zoomblur(im,b):
    return sum(cv2.warpAffine(im,np.float32([[1+b*j/9,0,-W/2*b*j/9],[0,1+b*j/9,-H/2*b*j/9]]),(W,H),borderMode=cv2.BORDER_REFLECT) for j in range(10))/10
SPEED=np.zeros(NF)
def frame(f,src='fr/%04d.png'):
    if f>=675:   # ending
        im=np.zeros((H,W,3),np.float32)+np.array([24,14,8],np.float32);q=S01((f-675)/16);r=np.exp(-(((xx-W/2)/620)**2+((yy-930)/520)**2))[...,None];im+=r*np.array([46,30,20],np.float32)*(.7+.3*q);im=paste(im,OV['end'],q,0,(1-q)*30);fl=max(0,1-(f-675)/9)**2;im=im*(1-fl)+np.array([255,248,238])*fl;return np.clip(im+GR[f%6]*.5,0,255).astype(np.uint8)
    im=cv2.imread(src%f).astype(np.float32);im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4);im+=.45*(im-cv2.GaussianBlur(im,(0,0),1.5))
    # film grade: deeper blacks, richer colour, warm highlights against blue dusk
    pre=1-S01((f-268)/24);x=np.clip(im/255,0,1)**(1-.30*pre);x=x+(.50-.12*pre)*(x*x*(3-2*x)-x);l=x@np.array([.11,.59,.30],np.float32);x=l[...,None]+(x-l[...,None])*1.10;x*=1+(l[...,None]-.35)*np.array([-.10,.0,.10],np.float32);im=np.clip(x,0,1)*255
    mv=0 if f==0 else np.linalg.norm(CAM[f,:3]-CAM[f-1,:3])/max(12,np.linalg.norm(CAM[f,:3]-np.array(G['hero'])));b=min(.045,max(0,mv-.02)*.6) if 452<f<528 else 0
    if b>.006:im=zoomblur(im,b)
    # lamps: halo and streak where the tower heads are really visible
    on=[0 if f<270+(i%3)*11.25 else 1+.9*math.exp(-(f-270-(i%3)*11.25)/6) for i in range(6)]
    base=im.copy();lit=np.zeros((H,W,3),np.float32)
    for (mx,my),o in zip(G['masts'],on):
        p,d=proj([(mx,my,58)],f);u,v=p[0]
        if o and d[0]>5 and -60<u<W+60 and -60<v<H+60:
            a,c=int(np.clip(u,8,W-9)),int(np.clip(v,8,H-9));vis=np.clip((base[c-8:c+9,a-8:a+9].min(2).max()-205)/40,0,1);sz=np.clip(900/d[0],.8,6.0);stamp(lit,u,v,150*o*vis*min(1,240/d[0]+.35),sz)
    im+=lit
    br=np.maximum(cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA)-188,0);im+=.55*cv2.resize(cv2.GaussianBlur(br,(0,0),6),(W,H))+.50*cv2.resize(cv2.GaussianBlur(br,(0,0),26),(W,H))
    # thin clouds the camera falls through
    if f<86:
        for k,(c,z0,s) in enumerate(((CL[0],0,1.0),(CL[1],18,1.6))):
            t=(f+z0)/86;zz=s*(1+3.2*max(0,t)**2.2);M=np.float32([[zz*1.7,0,W/2-600*zz*1.7-90+f*1.1],[0,zz*1.7,H/2-600*zz*1.7]]);q=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);a=(np.clip((q-.50)/.34,0,1)**1.4*(.80 if k==0 else .55)*(1-S01((f-46-14*k)/26)))[...,None];im=im*(1-a)+np.array([176,150,128],np.float32)*a
    # pick a stand: each one lights up on the beat
    for k,t0,ok in STAND:
        t1=t0+22.5+(24 if k==3 else 0)
        if t0<=f<t1:
            q=S01((f-t0)/4)*S01((t1-f)/(5 if k<3 else 14));m=np.zeros((H,W),np.uint8)
            for s in G['sec']:
                if ok(s['ang']):
                    for n in('low','up'):cv2.fillPoly(m,[np.int32(proj(s[n],f)[0]*8)],255,cv2.LINE_AA,3)
            m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));ed=cv2.subtract(cv2.dilate(m,np.ones((7,7),np.uint8)),cv2.erode(m,np.ones((3,3),np.uint8)));mf=(m.astype(np.float32)/255)[...,None];ef=(ed.astype(np.float32)/255)[...,None];pul=1+.35*math.exp(-(f-t0)/5);im=im*(1-.30*q*(1-mf));tint=im*.55+np.array([40,120,255],np.float32)*.50*pul;im=im*(1-mf*q*.80)+tint*mf*q*.80;im=im*(1-ef*q)+np.array([150,205,255],np.float32)*ef*q
            g=cv2.GaussianBlur(cv2.resize(ed,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32),(0,0),7);im+=(cv2.resize(g,(W,H))*q*.9)[...,None]*np.array([.25,.6,1.],np.float32)
            y,xq=np.where(m>0)
            if len(y):
                # tag beside the stand, inside the safe area
                tx,ty={0:(-230,0),1:(0,330),2:(0,-330),3:(230,0)}[k];cx,cy=np.clip(xq.mean()+tx*.0,250,W-250),np.clip(y.mean()+ty*.0,520,1500);im=paste(im,OV[f's{k}'],q*S01((f-t0)/6),cx-540,cy-960)
    if 560<f<675:im=fire(im,f)
    # a line of light marks the row being built
    for a,b_,n,o0 in((92,122,'low',0),(120,156,'up',0)):
        if a<=f<b_+10:
            q=min(1,(f-a)/(b_-a));al=S01((f-a)/4)*(1-S01((f-b_)/10));A=np.concatenate([np.array(s[n][:9])*(1-q)+np.array(s[n][9:][::-1])*q for s in sorted(G['sec'],key=lambda s:s['i'])]);p,_=proj(A,f);l=np.zeros((H,W),np.uint8);cv2.polylines(l,[np.int32(p*8)],True,255,3,cv2.LINE_AA,3);g=cv2.resize(l,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32);l=l.astype(np.float32)+1.5*cv2.resize(cv2.GaussianBlur(g,(0,0),2.5),(W,H))+1.6*cv2.resize(cv2.GaussianBlur(g,(0,0),10),(W,H));im+=l[...,None]*np.array([.22,.58,1.],np.float32)*al
    im=im*VG
    for t0,g in((270,.24),(281.25,.17),(292.5,.32)):
        if f>=t0:im=im+(255-im)*g*math.exp(-(f-t0)/2.6)*np.array([.96,.97,1.])
    sc=0
    for n,a,b_ in(('t1',14,250),('t3',274,352)):
        if a<=f<b_:sc=max(sc,S01((f-a)/9)*S01((b_-f)/6))
    im=im*(1-.42*sc*SC)
    im=text(im,'place',f,10,250)
    for n,a,b_ in(('t1',14,250),('t3',274,352)):im=text(im,n,f,a,b_)
    if 522<=f<556:
        p,d=proj([np.array(G['hero'])+[0,0,1.02]],f);im=paste(im,OV['seat'],S01((f-522)/7)*S01((552-f)/6),float(np.clip(p[0,0],290,W-290)-540),float(p[0,1]-1070-20))
    # book it: card, tap on the beat, confirmation, ticket
    TAP=607.5
    if 584<=f<634:
        a=S01((f-584)/9)*(1-S01((f-625)/8));dy=(1-S01((f-584)/9))*120
        im=paste(im,OV['book' if f<TAP else 'done'],a,0,dy)
        if TAP-13<=f<TAP+16:
            u=(f-TAP)/16;g=np.zeros((H,W),np.float32)
            rad=int(34-10*S01((f-TAP+5)/5)) if f<TAP else int(24+150*u);cv2.circle(g,(846,1416),rad,1.,-1 if f<TAP else 7,cv2.LINE_AA);al=(.75*S01((f-TAP+13)/6) if f<TAP else .85*(1-u))*g[...,None];im=im*(1-al)+255*al
    if f>=626:
        u=min(1,(f-626)/12);e=1+2.0*(u-1)**3+1.0*(u-1)**2;im=paste(im,OV['ticket'],S01((f-626)/6),0,(1-e)*420)
    im=im+GR[f%6]
    if f<12:im*=S01((f+2)/14)
    return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='t':
        src=sys.argv[4] if len(sys.argv)>4 else 'fr/%04d.png';cv2.imwrite(sys.argv[3],np.hstack([cv2.resize(frame(int(i),src),(440,782),interpolation=cv2.INTER_AREA) for i in sys.argv[2].split(',')]))
    else:   # part a..b to a lossless-ish piece
        a,b=int(sys.argv[2]),int(sys.argv[3]);q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-crf','9','-preset','veryfast','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'part_{a:04d}.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b):q.stdin.write(frame(f).tobytes())
        q.stdin.close();q.wait()
