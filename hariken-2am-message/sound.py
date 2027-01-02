"""python3 sound.py <folder with the parts> <out.wav> [gain dB] : the soundtrack, cut only from Gemini's own recordings (no computer-made sounds)
T1 = the sound of test 1 (room, cloth, rickshaw bell, tabla, then the lantern note). P2-P4 = effects recorded with each new part."""
import sys,os,subprocess,numpy as np
from scipy.io import wavfile
D,O=sys.argv[1:3];G=sys.argv[3] if len(sys.argv)>3 else '6.5';R=48000;N=36*R;M=np.zeros((N,2))
def rd(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{f}','-ar','48000','-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
T1,P2,P3,P4=map(rd,('360p_to_part3_3.mp4','360p_v2_part2_4.mp4','360p_v2_part3_5.mp4','360p_v2_part4_6.mp4'))
def put(x,a,b,t,g,i=.05,o=.3):
    x=x[int(a*R):int(b*R)];n=len(x);k=np.arange(n)/R;e=np.sin(np.pi/2*np.clip(k/i,0,1))*np.sin(np.pi/2*np.clip((n/R-k)/o,0,1));s=int(t*R);n=min(n,N-s);M[s:s+n]+=(x*e[:,None]*g)[:n]
put(T1,0,18.2,0,1,.02,.6)                                   # room, tap, cloth, rickshaw bell, tabla, street
put(P2,0,7.04,10,.75,.3,.4)                                 # steam, through the bus
put(P3,0,6.04,17,1.2,.3,.4);put(P4,0,7.04,22.6,2.2,.3,.5)   # petals, quiet shop; paper, flame
put(T1,18.4,20.9,19.4,2.2,.8,.8);put(T1,18.4,20.9,21.0,2.2,.8,.8)   # crickets
put(T1,20.9,30.03,21.4,1.5,.4,1.2)                          # falling tone, the lantern wakes, warm note
for j in range(5):put(P4,5.5,7.0,28.9+j*1.3,2.6,.2,.2)      # the flame keeps crackling
for t in(29.0,30.0,31.2):put(T1,.98,1.24,t,1.1,.01,.08)     # the same phone tap for each chat message
put(T1,26.35,30.03,32.55,1.3,.12,1.5)                       # the same warm note for the last line
M*=np.minimum(1,(36-np.arange(N)/R)/.6)[:,None];wavfile.write(O+'.raw.wav',R,M.astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'.raw.wav','-af',f'acompressor=threshold=-20dB:ratio=2:attack=15:release=250,aresample=192000,volume={G}dB,alimiter=limit=0.8:attack=4:release=120:level=false,aresample=48000',O],check=True);os.remove(O+'.raw.wav')
