"""python3 edit_full.py <folder with the 1080p parts> <text folder> <mix.wav> <out.mp4> : the full quality edit, 36.5 s"""
import sys,subprocess,cv2,numpy as np,lens
from multiprocessing.pool import ThreadPool as Pool
D,X,W,O=sys.argv[1:5];F=['1080p_v2_part1_8.mp4','1080p_v2_part2_9.mp4','1080p_v2_part3_10.mp4','1080p_v2_part4_11.mp4'];NF=876
def read(p):
    src=raw(F[p]);return src if p==1 else POOL.imap(lens.job,((p,f,i) for i,f in enumerate(src)),4)
def raw(f):
    c=cv2.VideoCapture(f'{D}/{f}')
    while 1:
        ok,i=c.read()
        if not ok:return
        yield i
# a second lantern outside the shop was already lit in part 3: make it look unlit. frame, x, y, flame width
K=np.array([(24,396,869,42),(32,389,867,43),(36,379,866,43),(44,359,862,46),(48,347,861,50),(52,329,859,60),(56,309,856,71),(60,284,850,79),(64,245,843,91),(68,209,836,91),(72,162,827,115),(76,114,815,120),(80,58,803,125),(84,8,792,130),(88,-46,780,135),(92,-110,768,140)],float)
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32)
def unlit(f,i):
    if not 27<=i<=92:return f
    x,y,w=(np.interp(i,K[:,0],K[:,k]) for k in(1,2,3));g=f.astype(np.float32);d2=((xx-x)**2+((yy-y)*.85)**2)
    halo=np.exp(-d2/(2*(2.3*w)**2))[...,None];g*=1-halo*np.array([.18,.42,.6],np.float32)
    core=(1/(1+np.exp((np.sqrt(d2)-1.15*w)/(.13*w))))[...,None];L=g.mean(2,keepdims=True);T=46*(1-np.exp(-L/60));q=T*np.array([1.0,1.03,1.0],np.float32)+(g-L)*.12
    return np.clip(g*(1-core)+q*core,0,255).astype(np.uint8)
def frames():
    last=None
    for p in(0,1,2):
        gain=None;buf=[]
        for i,f in enumerate(read(p)):
            if p==2:f=unlit(f,i)
            if p and i==0:gain=last.mean((0,1))/f.mean((0,1));continue     # same picture as the last one: skip it
            if p and i<14:f=np.clip(f*(1+(gain-1)*(1-i/14)),0,255).astype(np.uint8)
            last=f
            if p==2 and i>=136:buf.append(f)
            else:yield f
    H=[]
    for i,f in enumerate(read(3)):
        H=(H+[f])[-30:]
        if i<8:a=(i+1)/9;yield cv2.addWeighted(buf[i],1-a,f,a,0)
        else:yield f
    q=H[::-1][1:]+H[1:];i=0
    while 1:yield q[i%len(q)];i+=1
T={n:cv2.imread(f'{X}/{n}.png',-1).astype(np.float32) for n in'q0 a b c g m1 m2 m3 e1 e2'.split()}
C=[('q0',.15,1.72,.12,.12),('a',4.1,7.9,.3,.3),('b',21.0,24.8,.35,.3),('c',25.5,28.3,.25,.3),('g',28.5,99,.6,.1),('m1',29.1,32.6,.18,.3),('m2',30.1,32.6,.18,.3),('m3',31.3,32.6,.18,.3),('e1',32.95,99,.35,.1),('e2',33.55,99,.35,.1)]
POOL=Pool(4)
R=(lambda a:a[a.index('--at')+1].split(','))(sys.argv) if '--at' in sys.argv else None      # --at 1,2,3 : only save these seconds as pictures
if not R:ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-i',W,'-vf','scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','17','-maxrate','18M','-bufsize','30M','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t','36.5','-movflags','+faststart',O],stdin=subprocess.PIPE)
for n,f in enumerate(frames()):
    if n>=NF:break
    t=n/24
    if R and not any(int(float(r)*24)==n for r in R):continue
    u=np.clip((t-28.2)/1.3,0,1);u=u*u*(3-2*u)
    if u>0:f=cv2.warpAffine(f,np.float32([[1,0,0],[0,1,-270*u]]),(1080,1920),borderMode=cv2.BORDER_REPLICATE)
    for m,a,z,i,o in C:
        v=min(1,(t-a)/i,(z-t)/o)
        if v<=0:continue
        v=v*v*(3-2*v);I=T[m];y=0 if m=='g' else int((1-min(1,(t-a)/i))**2*34)
        if y:I=np.roll(I,y,0)
        al=I[...,3:]/255*v;f=f*(1-al)+I[...,:3]*al
    f=np.clip(f,0,255).astype(np.uint8)
    if R:cv2.imwrite(f'{O}_{t:05.2f}.png',cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA))
    else:ff.stdin.write(f.tobytes())
if R:POOL.terminate();sys.exit()
ff.stdin.close();c=ff.wait();POOL.terminate();sys.exit(c)
