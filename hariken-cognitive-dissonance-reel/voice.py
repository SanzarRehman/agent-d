import os,json,base64,urllib.request,sys,re
B=lambda s:f' <break time="{s}s" /> '
T=("You lied to yourself today. Before breakfast."+B(.6)+"Five more minutes."+B(.3)+"It was expensive, but it will last."+B(.3)+"I'll start on Sunday."+B(.7)+
"In 1959, Leon Festinger paid students to lie."+B(.4)+"The task was painfully boring. They had to say: it was fun."+B(.5)+
"Some got twenty dollars. Some got only one."+B(.6)+"Later, who believed the lie?"+B(.7)+"The ones who got one dollar."+B(.5)+
"Twenty dollars is a reason. One dollar is not. So the mind invented one."+B(.7)+"He called it: Cognitive Dissonance."+B(.8)+
"When what we do and what we believe don't match, the belief moves."+B(.7)+"Your client already said yes. Tonight, they will ask: was I right?"+B(.6)+
"Give them the reason. Before doubt does."+B(1.2)+"Hariken."+B(.3)+"Make them right.")
print(len(T))
b={'text':T,'model_id':'eleven_multilingual_v2','seed':51,'voice_settings':{'stability':.42,'similarity_boost':.8,'style':.2,'use_speaker_boost':True,'speed':1.0}}
q=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/nPczCjzI2devNBz1zQrb/with-timestamps?output_format=mp3_44100_128',json.dumps(b).encode(),{'xi-api-key':os.environ['E'],'Content-Type':'application/json'})
try:d=json.load(urllib.request.urlopen(q,timeout=120))
except urllib.error.HTTPError as e:print(e.code,e.read().decode()[:400]);sys.exit(1)
open('vo.mp3','wb').write(base64.b64decode(d['audio_base64']));a=d['alignment'];json.dump(a,open('al.json','w'))
