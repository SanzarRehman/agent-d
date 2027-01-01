import os,json,base64,urllib.request,sys,re
B=lambda s:f' <break time="{s}s" /> '
T=("Here. One thousand taka. It's yours."+B(.8)+"Now, give it back."+B(.7)+"Felt that?"+B(.5)+
"Ten seconds ago, you had nothing. Now, you have nothing again."+B(.3)+"So why does it hurt?"+B(.7)+
"In 1979, two psychologists, Daniel Kahneman and Amos Tversky, wrote one cold sentence."+B(.4)+"Losses loom larger than gains."+B(.5)+"Their estimate? About twice as large."+B(.6)+
"They called it: Loss Aversion."+B(.8)+"It is why you keep the shirt you never wear."+B(.2)+"Why your old phone is worth more to you than to any buyer."+B(.7)+
"So your client is not asking: what will I gain?"+B(.4)+"Quietly, they are asking: what could I lose?"+B(.8)+
"Don't promise more."+B(.3)+"Make it safe to say yes."+B(1.2)+"Hariken."+B(.3)+"Nothing to lose.")
print(len(T))
b={'text':T,'model_id':'eleven_multilingual_v2','seed':41,'voice_settings':{'stability':.42,'similarity_boost':.8,'style':.2,'use_speaker_boost':True,'speed':1.0}}
q=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/nPczCjzI2devNBz1zQrb/with-timestamps?output_format=mp3_44100_128',json.dumps(b).encode(),{'xi-api-key':os.environ['E'],'Content-Type':'application/json'})
try:d=json.load(urllib.request.urlopen(q,timeout=120))
except urllib.error.HTTPError as e:print(e.code,e.read().decode()[:400]);sys.exit(1)
open('vo.mp3','wb').write(base64.b64decode(d['audio_base64']));a=d['alignment'];json.dump(a,open('al.json','w'))
