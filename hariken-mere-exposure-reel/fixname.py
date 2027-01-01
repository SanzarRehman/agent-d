import json,base64,urllib.request,sys,re,subprocess,os,numpy as np
from scipy.io import wavfile
sys.path.insert(0,'../ph')
if not os.path.exists('n.json'):
    T="In 1968, a psychologist named Robert Zye-unts showed people symbols that meant nothing."
    b={'text':T,'model_id':'eleven_multilingual_v2','seed':31,'previous_text':'In forty seconds, you will like it.','next_text':'Some, only once. Others, again.','voice_settings':{'stability':.42,'similarity_boost':.8,'style':.2,'use_speaker_boost':True,'speed':1.0}}
    q=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/nPczCjzI2devNBz1zQrb/with-timestamps?output_format=mp3_44100_128',json.dumps(b).encode(),{'xi-api-key':os.environ['E'],'Content-Type':'application/json'})
    d=json.load(urllib.request.urlopen(q,timeout=120));open('n.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d['alignment'],open('n.json','w'))
subprocess.run('ffmpeg -v error -y -i n.mp3 -ar 48000 -ac 1 n.wav; ffmpeg -v error -y -i vo.mp3 -ar 48000 -ac 1 vo0.wav',shell=True,check=True)
SR=48000;o=wavfile.read('vo0.wav')[1].astype(float);n=wavfile.read('n.wav')[1].astype(float);a=json.load(open('n.json'));t=''.join(a['characters'])
N=[[x.group(),a['character_start_times_seconds'][x.start()],a['character_end_times_seconds'][x.end()-1]] for x in re.finditer(r'\S+',t)]
W=json.load(open('words0.json' if os.path.exists('words0.json') else 'words.json'));json.dump(W,open('words0.json','w'))
i=next(k for k,w in enumerate(W) if w[0]=='In' and k>8);j=i+len(N);assert W[j][0]=='Some,',W[j]
A,B=6.75,13.20;r=lambda x:np.sqrt((x[np.abs(x)>300]**2).mean());n*=r(o[int(7.1*SR):int(13*SR)])/r(n)
off=(W[i][1]-A)-N[0][1];pad=np.zeros(int(off*SR)) if off>0 else np.zeros(0);seg=np.concatenate([pad,n[:int((N[-1][2]+.02)*SR)+int(.10*SR)]]);f=int(.02*SR);seg[-f:]*=np.linspace(1,0,f)
new=np.concatenate([o[:int(A*SR)],seg,np.zeros(int(.12*SR)),o[int(B*SR):]]);d=(len(new)-len(o))/SR
M=[[W[i+k][0],round(x[1]+A+off,3),round(x[2]+A+off,3)] for k,x in enumerate(N)];W2=W[:i]+M+[[w,round(s+d,3),round(e+d,3)] for w,s,e in W[j:]]
wavfile.write('vo.wav',SR,new.astype(np.int16));json.dump(W2,open('words.json','w'));print('shift',round(d,3),'length',round(len(new)/SR,2));print(' '.join(f'{w}@{s+.4:.2f}' for w,s,e in W2))
