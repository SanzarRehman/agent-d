import json,base64,urllib.request,sys,re,subprocess,os,numpy as np
from scipy.io import wavfile
sys.path.insert(0,'../ph')
B=lambda s:f'<break time="{s}s"/>'
T=("Your client is the same. They buy from you. They go home happy."+B(.5)+" Then someone asks: You paid HOW much?!"+B(.8)+" Now, they need a good answer."+B(.5)+" So give it to them, before they go home."+B(1.2)+" Hariken."+B(.3)+" Make them proud.")
print('characters',len(T))
if not os.path.exists('n.json'):
    b={'text':T,'model_id':'eleven_multilingual_v2','seed':51,'previous_text':"When what we do and what we believe don't match, we change what we believe.",'voice_settings':{'stability':.42,'similarity_boost':.8,'style':.2,'use_speaker_boost':True,'speed':1.0}}
    q=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/nPczCjzI2devNBz1zQrb/with-timestamps?output_format=mp3_44100_128',json.dumps(b).encode(),{'xi-api-key':os.environ['E'],'Content-Type':'application/json'})
    try:d=json.load(urllib.request.urlopen(q,timeout=120))
    except urllib.error.HTTPError as e:print(e.code,e.read().decode()[:300]);sys.exit(1)
    open('n.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d['alignment'],open('n.json','w'))
subprocess.run('ffmpeg -v error -y -i n.mp3 -ar 48000 -ac 1 n.wav',shell=True,check=True)
SR=48000;o=wavfile.read('vo_v2.wav')[1].astype(float);n=wavfile.read('n.wav')[1].astype(float);a=json.load(open('n.json'));t=''.join(a['characters']);m=re.sub(r'<[^>]*>',lambda m:' '*len(m.group()),t)
N=[[x.group(),a['character_start_times_seconds'][x.start()],a['character_end_times_seconds'][x.end()-1]] for x in re.finditer(r'\S+',m)]
W=json.load(open('words_v2.json'));i=next(k for k,w in enumerate(W) if w[0]=='client')-1
r=lambda x:np.sqrt((x[np.abs(x)>300]**2).mean());n*=r(o)/r(n)
A=W[i-1][2]+.22;gap=.50-N[0][1];new=np.concatenate([o[:int(A*SR)],np.zeros(int(gap*SR)),n]);off=A+gap
X=W[:i]+[[w,round(s+off,3),round(q+off,3)] for w,s,q in N]
wavfile.write('vo.wav',SR,new.astype(np.int16));json.dump(X,open('words.json','w'));print('len',len(new)/SR);print(' '.join(f'{w}@{s+.4:.2f}-{q+.4:.2f}' for w,s,q in X[i-2:]))
