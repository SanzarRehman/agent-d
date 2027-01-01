import cv2,numpy as np,sys
B=[];J=[];p=None;v=[]
for part in sys.argv[1:]:
    c=cv2.VideoCapture(part)
    while 1:
        ok,i=c.read()
        if not ok:break
        g=cv2.cvtColor(cv2.resize(i,(180,320),interpolation=3),6)[60:];B.append(g.mean())
        if p is not None:v.append(np.median(cv2.calcOpticalFlowFarneback(p,g,None,.5,3,19,2,7,1.5,0).reshape(-1,2),0))
        p=g
B=np.array(B);v=np.array(v);k=np.abs(B[1:-1]-(B[:-2]+B[2:])/2);j=np.hypot(*(v[1:-1]-(v[:-2]+v[2:])/2).T);print('frames',len(B),'darkest',B[12:].min().round(1))
for a in range(0,len(B)-2,45):print(a,'flicker max',k[a:a+45].max().round(2),'@',a+k[a:a+45].argmax()+1,' jerk max',j[a:a+45].max().round(2) if len(j[a:a+45]) else '')
