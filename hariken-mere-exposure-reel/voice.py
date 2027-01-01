import os,json,base64,urllib.request,sys,re
B=lambda s:f' <break time="{s}s" /> '
T=("Look at this shape."+B(.5)+"You feel nothing. Good."+B(.5)+"In forty seconds, you will like it."+B(.8)+
"In 1968, a psychologist named Robert Zajonc showed people symbols that meant nothing."+B(.3)+"Some, only once. Others, again. And again. And again."+B(.6)+
"Then he asked: which ones feel good?"+B(.6)+"They chose the ones they had seen the most."+B(.4)+"No reason. No logic. Only familiarity, disguised as preference."+B(.7)+
"He called it: the Mere Exposure Effect."+B(.8)+"We do not trust what is best."+B(.3)+"We trust what the mind has met before."+B(.9)+
"Now. That shape."+B(.4)+"You have seen it eleven times."+B(1.3)+"Hariken."+B(.3)+"Be familiar.")
print(len(T))
b={'text':T,'model_id':'eleven_multilingual_v2','seed':31,'voice_settings':{'stability':.42,'similarity_boost':.8,'style':.2,'use_speaker_boost':True,'speed':1.0}}
q=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/nPczCjzI2devNBz1zQrb/with-timestamps?output_format=mp3_44100_128',json.dumps(b).encode(),{'xi-api-key':os.environ['E'],'Content-Type':'application/json'})
try:d=json.load(urllib.request.urlopen(q,timeout=120))
except urllib.error.HTTPError as e:print(e.code,e.read().decode()[:400]);sys.exit(1)
open('vo.mp3','wb').write(base64.b64decode(d['audio_base64']));a=d['alignment'];json.dump(a,open('al.json','w'))
