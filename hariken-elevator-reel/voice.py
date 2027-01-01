import os,json,base64,urllib.request,sys,re
B=lambda s:f' <break time="{s}s" /> '
T=("Everyone in this building hated the elevator."+B(.3)+"Too slow. Every day, more complaints."+B(.4)+"The engineers said: new motor. New machine. A fortune."+B(.6)+
"Then someone spent almost nothing."+B(.3)+"And the complaints stopped."+B(.7)+"The elevator? Still slow. Exactly the same."+B(.5)+"So what changed?"+B(1.5)+"A mirror."+B(.9)+
"They weren't angry about waiting. They were angry about waiting with nothing."+B(.7)+"Your client is complaining right now."+B(.2)+"Too expensive. Too slow. I'll think about it."+B(.6)+
"It was never about the elevator."+B(.7)+"Hariken."+B(.3)+"Find the mirror.")
print(len(T))
b={'text':T,'model_id':'eleven_multilingual_v2','seed':21,'voice_settings':{'stability':.42,'similarity_boost':.8,'style':.2,'use_speaker_boost':True,'speed':1.0}}
q=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/nPczCjzI2devNBz1zQrb/with-timestamps?output_format=mp3_44100_128',json.dumps(b).encode(),{'xi-api-key':os.environ['E'],'Content-Type':'application/json'})
try:d=json.load(urllib.request.urlopen(q,timeout=120))
except urllib.error.HTTPError as e:print(e.code,e.read().decode()[:400]);sys.exit(1)
open('vo.mp3','wb').write(base64.b64decode(d['audio_base64']));a=d['alignment'];json.dump(a,open('al.json','w'))
