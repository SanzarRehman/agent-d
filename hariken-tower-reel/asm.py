import cv2,numpy as np,subprocess,sys
W,H=1080,1920;CUT=[(0,'f/A_%04d.png'),(135,'f2/wL_%04d.jpg'),(225,'f2/wK_%04d.jpg'),(270,'f2/wW_%04d.jpg'),(360,'f2/wB_%04d.jpg'),(405,'f2/wO_%04d.jpg'),(450,'f2/wT_%04d.jpg'),(540,'f/F_%04d.png'),(585,None)];NF=712;OFF={0:20,3:12,6:12}
R=np.random.default_rng(1);GR=[cv2.GaussianBlur(R.normal(0,1,(H,W)).astype(np.float32),(0,0),.7)[...,None]*3.2 for _ in range(5)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vg=(1-.20*(((xx-W/2)/W)**2*1.6+((yy-H/2)/H)**2*2.2))[...,None]
def zoom(im,s,cx=W/2,cy=H/2):return cv2.warpAffine(im,np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def frame(i):
    k=max(j for j,(a,_) in enumerate(CUT) if a<=i);a,p=CUT[k]
    if p is None:im=cv2.imread(f'ov/e/{i:04d}.png')[...,:3].astype(np.float32)
    else:
        im=cv2.imread(p%(i-a+OFF.get(k,0))).astype(np.float32)
        if im.shape[0]!=H:im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
        if k in(0,7):im+=.35*(im-cv2.GaussianBlur(im,(0,0),1.3))
        e=CUT[k+1][0];n=i-a;l=e-i   # frames since the cut / until the next one
        blur=0
        if k==0 and i>119:blur=((i-119)/16)**2*.22
        elif k and l<=5:blur=((6-l)/6)**2*.20
        if k and n<7:blur=max(blur,(1-n/7)**2*(.20 if k==1 else .17))
        if blur>.004:im=sum(zoom(im,1+blur*j/11) for j in range(12))/12
        bl=cv2.GaussianBlur(np.maximum(cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA)-185,0),(0,0),11);im+=.55*cv2.resize(bl,(W,H))
        im=im*vg+GR[i%5]
    f=np.interp(i,[127,134.5,136,148],[0,.96,.96,0])
    for c_,_ in CUT[2:]:f=max(f,np.interp(i,[c_-1,c_,c_+5],[0,.42,0]))
    if f>0:im=im*(1-f)+np.array([200,232,255],np.float32)*f
    if p is not None:
        o=cv2.imread(f'ov/t/{i:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32);al=o[...,3:]/255;im=im*(1-al)+o[...,:3]*al
    if i<10:im*=(i+3)/13
    return np.clip(im,0,255).astype(np.uint8)
if len(sys.argv)>2:
    fs=[int(x) for x in sys.argv[2].split(',')];cv2.imwrite(sys.argv[1],np.hstack([cv2.resize(frame(i),(360,640),interpolation=cv2.INTER_AREA) for i in fs]));sys.exit()
q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-i','mus/music.wav','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-af','volume=-2.5dB','-ar','48000','-shortest','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
for i in range(NF):q.stdin.write(frame(i).tobytes())
q.stdin.close();q.wait()
