import json,base64,urllib.request,sys,re,subprocess,os,numpy as np
from scipy.io import wavfile
sys.path.insert(0,'../ph')
B=lambda s:f' <break time="{s}s" /> '
T=("You buy new shoes."+B(.3)+"Very expensive."+B(.5)+"They hurt."+B(.7)+"Now, your mind has a problem."+B(.4)+"I am smart. But, I bought bad shoes."+B(.5)+"Both can't be true."+B(.6)+
"You can't return the shoes. So, you change the story."+B(.6)+"Actually... I love them."+B(.8)+"Leon Festinger called it: Cognitive Dissonance."+B(.8)+"When what we do and what we believe don't match, we change what we believe.")
print('characters',len(T))
if not os.path.exists('n.json'):
    b={'text':T,'model_id':'eleven_multilingual_v2','seed':51,'previous_text':"It was expensive, but it will last. I'll start on Sunday.",'next_text':'Your client already said yes.','voice_settings':{'stability':.42,'similarity_boost':.8,'style':.2,'use_speaker_boost':True,'speed':1.0}}
    q=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/nPczCjzI2devNBz1zQrb/with-timestamps?output_format=mp3_44100_128',json.dumps(b).encode(),{'xi-api-key':os.environ['E'],'Content-Type':'application/json'})
    try:d=json.load(urllib.request.urlopen(q,timeout=120))
    except urllib.error.HTTPError as e:print(e.code,e.read().decode()[:300]);sys.exit(1)
    open('n.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d['alignment'],open('n.json','w'))
subprocess.run('ffmpeg -v error -y -i n.mp3 -ar 48000 -ac 1 n.wav',shell=True,check=True)
SR=48000;o=wavfile.read('vo_v1.wav')[1].astype(float);n=wavfile.read('n.wav')[1].astype(float);a=json.load(open('n.json'));t=''.join(a['characters']);m=re.sub(r'<[^>]*>',lambda m:' '*len(m.group()),t)
N=[[x.group(),a['character_start_times_seconds'][x.start()],a['character_end_times_seconds'][x.end()-1]] for x in re.finditer(r'\S+',m)]
W=json.load(open('words_v1.json'));i=next(k for k,w in enumerate(W) if w[0]=='1959,')-1;j=next(k for k,w in enumerate(W) if w[0]=='client')-1
r=lambda x:np.sqrt((x[np.abs(x)>300]**2).mean());n*=r(o)/r(n)
A=W[i-1][2]+.25;B2=W[j][1]-.20;gap=.55-max(0,N[0][1]);e=int(min(len(n),(N[-1][2]+.15)*SR));seg=n[:e].copy();f=int(.03*SR);seg[-f:]*=np.linspace(1,0,f)
new=np.concatenate([o[:int(A*SR)],np.zeros(int(gap*SR)),seg,np.zeros(int(.50*SR)),o[int(B2*SR):]]);off=A+gap;D=(len(new)-len(o))/SR
X=W[:i]+[[w,round(s+off,3),round(q+off,3)] for w,s,q in N]+[[w,round(s+D,3),round(q+D,3)] for w,s,q in W[j:]]
wavfile.write('vo.wav',SR,new.astype(np.int16));json.dump(X,open('words.json','w'));print('D',round(D,4),'len',len(new)/SR);print(' '.join(f'{w}@{s+.4:.2f}-{q+.4:.2f}' for w,s,q in X[i-3:]))
