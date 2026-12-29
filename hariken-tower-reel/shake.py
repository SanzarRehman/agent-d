import cv2,numpy as np,sys
def track(fr):
    p=None;o=[]
    for f in fr:
        g=cv2.cvtColor(f,6)
        if p is not None:
            q=cv2.goodFeaturesToTrack(p,400,.01,12);n,s,_=cv2.calcOpticalFlowPyrLK(p,g,q,None,winSize=(31,31),maxLevel=4);k=s[:,0]==1
            M,_=cv2.estimateAffinePartial2D(q[k],n[k],ransacReprojThreshold=1.5);s_=np.hypot(M[0,0],M[1,0]);c=np.array([g.shape[1]/2,g.shape[0]/2]);d=M[:,:2]@c+M[:,2]-c;o.append((d[0],d[1],(s_-1)*1000))
        p=g
    return np.array(o)
c=cv2.VideoCapture(sys.argv[1]);V=[]
while 1:
    k,f=c.read()
    if not k:break
    V.append(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA))
np.set_printoptions(precision=1,suppress=True,linewidth=220)
for n,a,b in(('opening',12,118),('living',143,219),('kitchen',233,264),('bedroom',278,354),('bath',368,399),('balcony',413,444),('plan',458,534),('top',548,579)):
    t=track(V[a:b]);j=np.abs(np.diff(t,axis=0));print(n,'jerk mean',j.mean(0),'max',j.max(0),'at',a+j.argmax(0)+1)
