"""python3 edit.py <folder with the four parts> <text folder> <mix.wav> <out.mp4> : joins the parts, smooths the joins, adds the text"""
import sys,subprocess,cv2,numpy as np
D,X,W,O=sys.argv[1:5];F=['360p_to_part1_1.mp4','360p_v2_part2_4.mp4','360p_v2_part3_5.mp4','360p_v2_part4_6.mp4'];P=[]
for f in F:
    c=cv2.VideoCapture(f'{D}/{f}');L=[]
    while 1:
        ok,i=c.read()
        if not ok:break
        L.append(i.astype(np.float32))
    P.append(L)
S=P[0][:]
for j in(1,2):                                   # colour step at the join fades out over 14 frames
    g=S[-1].mean((0,1))/P[j][0].mean((0,1));S+=[f*(1+(g-1)*max(0,1-i/14)) for i,f in enumerate(P[j])]
k=8;A=S[-k:];S=S[:-k]+[A[i]*(1-(i+1)/(k+1))+P[3][i]*((i+1)/(k+1)) for i in range(k)]+P[3][k:]
H=P[3][-34:];q=H[::-1][1:]+H[1:];i=0             # the burning lantern keeps burning: forwards and backwards
while len(S)<864:S.append(q[i%len(q)]);i+=1
T={n:cv2.imread(f'{X}/{n}.png',-1).astype(np.float32) for n in'q0 a b c g m1 m2 m3 e1 e2'.split()}
C=[('q0',.12,1.12,.12,.1),('a',3.2,6.9,.3,.3),('b',21.2,24.5,.35,.3),('c',25.25,28.2,.25,.3),('g',28.4,99,.5,.1),('m1',28.9,32.35,.18,.3),('m2',29.9,32.35,.18,.3),('m3',31.1,32.35,.18,.3),('e1',32.7,99,.35,.1),('e2',33.3,99,.35,.1)]
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-i',W,'-vf','scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','19','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t','36','-movflags','+faststart',O],stdin=subprocess.PIPE)
for n in range(864):
    t=n/24;f=cv2.resize(np.clip(S[n],0,255),(1080,1920),interpolation=cv2.INTER_CUBIC);f=f*1.35-cv2.GaussianBlur(f,(0,0),3)*.35
    for m,a,z,i,o in C:
        v=min(1,(t-a)/i,(z-t)/o)
        if v<=0:continue
        v=v*v*(3-2*v);I=T[m];y=0 if m=='g' else int((1-min(1,(t-a)/i))**2*34)
        if y:I=np.roll(I,y,0)
        al=I[...,3:]/255*v;f=f*(1-al)+I[...,:3]*al
    ff.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
ff.stdin.close();sys.exit(ff.wait())
