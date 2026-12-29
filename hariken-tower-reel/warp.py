# in-between frames for the bedroom: every pixel's true 3D point is looked up in the two nearest full-quality renders
import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np,sys,importlib.util
W,H=1080,1920
def cams(path,N):
    K=[np.array([float(v) for p in k.split('>') for v in p.split(',')]) for k in path.split(';')]
    def cr(u):
        u=u*(len(K)-1);i=min(int(u),len(K)-2);t=u-i;p1,p2=K[i],K[i+1];p0=K[i-1] if i else 2*p1-p2;p3=K[i+2] if i+2<len(K) else 2*p2-p1
        return .5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)
    return [cr(i/(N-1)) for i in range(N)]
def proj(P,v):
    f=v[3:6]-v[:3];f=f/np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f);q=P-v[:3].astype(np.float32);z=q@f.astype(np.float32);k=v[6]/36*H
    return (q@r.astype(np.float32))/z*k+W/2-.5,-(q@u.astype(np.float32))/z*k+H/2-.5,z
def pos(p,i):
    import OpenEXR
    with OpenEXR.File(f'{p}p_{i:04d}.exr') as f:
        c=f.channels();x=c['RGB'].pixels if 'RGB' in c else np.stack([c[k].pixels for k in 'RGB'],-1)
    return x.astype(np.float32)-100
BX=[(3.23,3.31,-.2,.05,2.24,2.32),(4.14,4.22,-.2,.05,2.24,2.32),(4.36,4.6,.43,.51,2.24,2.32),(4.36,4.6,1.34,1.42,2.24,2.32),(.93,1.15,-5.37,-4.38,.07,.28),(3.25,3.47,-5.37,-4.38,.07,.28)]
def clean(im,P):   # paint out black specks where two solid parts share one surface
    m=np.zeros(im.shape[:2],bool)
    for x0,x1,y0,y1,z0,z1 in BX:m|=(P[...,0]>x0)&(P[...,0]<x1)&(P[...,1]>y0)&(P[...,1]<y1)&(P[...,2]>z0)&(P[...,2]<z1)
    m&=im.max(-1)<48
    return cv2.inpaint(im,cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8)),5,cv2.INPAINT_TELEA) if m.any() else im
def run(p,path,N,step,out,only=None):
    C=cams(path,N);import glob;keys=sorted(int(f[-8:-4]) for f in glob.glob(f'{p}_*.png'));I={};PP={};EM={}
    for i in (only or range(N)):
        a=min(int(np.searchsorted(keys,i,'right'))-1,len(keys)-2);ks=[keys[a],keys[a+1]];t=(i-ks[0])/(ks[1]-ks[0]);ex=[keys[q] for q in(a-2,a-1,a+2,a+3) if 0<=q<len(keys)];P=pos(p,i);num=0;den=0;fb=0
        for k,w,bk in [(ks[0],1-t,2e-5),(ks[1],t,2e-5)]+[(q,2e-3,0) for q in ex]:   # farther pictures only fill what the two nearest cannot see
            if k not in I:PP[k]=pos(p,k);I[k]=clean(cv2.imread(f'{p}_{k:04d}.png'),PP[k]).astype(np.float32);d=np.linalg.norm(PP[k]-C[k][:3].astype(np.float32),axis=-1);K3=np.ones((3,3),np.uint8);EM[k]=1-cv2.dilate(((cv2.dilate(d,K3)-cv2.erode(d,K3))/d>.035).astype(np.uint8),K3).astype(np.float32)
            x,y,z=proj(P,C[k]);x=x.astype(np.float32);y=y.astype(np.float32);c=cv2.remap(I[k],x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            q=cv2.remap(PP[k],x,y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=(1e3,)*3);e=np.linalg.norm(q-P,axis=-1)/np.maximum(z,.3);ok=np.exp(-(e/.012)**2);ok=cv2.GaussianBlur(ok,(3,3),0)
            g=cv2.remap(EM[k],x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0);m=(w+(1e-3 if bk else 0))*(ok*(g**2+(.004 if bk else 0))+bk);num=num+c*m[...,None];den=den+m
        im=num/den[...,None];vf=f'{p}v_{i:04d}.png'
        if os.path.exists(vf):
            m=cv2.GaussianBlur(((P[...,0]<-10)|(P[...,1]<-12)).astype(np.float32),(3,3),.6)[...,None];im=im*(1-m)+cv2.imread(vf).astype(np.float32)*.96*m
        cv2.imwrite(f'{out}_{i:04d}.jpg',np.clip(im,0,255),[1,97])
        for k in [k for k in I if k<min(ks+ex)]:I.pop(k);PP.pop(k);EM.pop(k)
if __name__=='__main__':
    import re;S=dict(re.findall(r'^(\w)="(.*)"$',open('p2.sh').read(),re.M));p=sys.argv[1];run('f2/'+p,S[p],int(sys.argv[2]),int(sys.argv[3]),'f2/w'+p,[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None)
