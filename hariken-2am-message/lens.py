"""Real-lens look for the sleeping owner: the plane, lantern, phone and counter stay in focus, the man and shelves go soft."""
import cv2,numpy as np
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);rng=np.random.default_rng(7)
G=[cv2.GaussianBlur(rng.normal(0,1,(1920,1080)).astype(np.float32),(0,0),.8) for _ in range(9)];G=[g/g.std() for g in G]
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def lens(f,n,amt,edge,top,plane=True,sig=3.2):
    """edge: right side of the lantern, top: bottom of the shutter, amt 0..1"""
    if amt<=0:return f
    g=f.astype(np.float32);soft1=cv2.GaussianBlur(g,(0,0),1.15);base=soft1+(g-soft1)*.3                    # takes the double sharpening out everywhere
    m=ss(edge,edge+70,xx)*(1-ss(1325,1430,yy))*ss(top,top+50,yy)
    if plane:                                                                                               # find the paper plane and keep it in focus
        L=cv2.GaussianBlur(g,(0,0),4);b=((L[...,2]>165)&(L[...,1]>105)).astype(np.uint8);b[:,:int(edge)]=0;b[:int(top)+120]=0;b[1440:]=0
        k,l,st,_=cv2.connectedComponentsWithStats(b);p=np.zeros_like(b)
        for i in range(1,k):
            if st[i,4]>5500:p[l==i]=1
        p=cv2.GaussianBlur(cv2.dilate(p,np.ones((31,31),np.uint8)).astype(np.float32),(0,0),9);m*=1-np.clip(p*1.15,0,1)
    w=1-m                                                                                                   # blur only with background pixels, so the plane does not smear
    bl=cv2.GaussianBlur(g*np.maximum(m,.02)[...,None],(0,0),sig)/cv2.GaussianBlur(np.maximum(m,.02),(0,0),sig)[...,None]
    bl+=(cv2.GaussianBlur(bl,(0,0),14)-bl)*.12;o=base*w[...,None]+bl*m[...,None];o+=G[n%9][...,None]*2.2
    return np.clip(g*(1-amt)+o*amt,0,255).astype(np.uint8)
def part3(f,i):return lens(f,i,float(ss(98,124,np.float32(i))),np.interp(i,[98,112,143],[240,215,205]),np.interp(i,[98,143],[470,420]))
E0=[0,60,80,90,100,112,124,136,167];ER=[205,205,205,205,290,430,600,735,735];TP=[405,385,370,350,300,243,160,80,0]
def part4(f,i):return lens(f,i+3,1.,np.interp(i,E0,ER),np.interp(i,E0,TP),i<128)
def face1(f,i):                                                                                             # the customer: a little softer skin
    a=float(1-ss(52,66,np.float32(i)))
    if a<=0:return f
    g=f.astype(np.float32);b=cv2.GaussianBlur(g,(0,0),1.5);return np.clip(g+(b-g)*.62*a+G[i%9][...,None]*1.6*a,0,255).astype(np.uint8)
def job(a):k,f,i=a;return {0:face1,2:part3,3:part4}[k](f,i)
