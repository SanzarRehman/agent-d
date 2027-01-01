import os,json,base64,urllib.request,sys
B=' <break time="%.1fs" /> '
T=("Your client will never tell you why they really buy."+B%.5+"Not because they're lying."+B%.4+"Because they don't know."+B%.9+
"A fast-food chain once wanted to sell more milkshakes. So they asked customers what to improve. They improved it."+B%.5+"Nothing changed."+B%.8+
"Then a researcher stopped asking, and started watching."+B%.4+"In the morning, people bought a milkshake, then drove to work. They weren't buying a drink."+B%.4+"They were buying company, for a long, boring road."+B%.9+
"Nobody buys the thing."+B%.3+"They buy what the thing does to their day."+B%.8+
"So stop asking what your client wants. Ask what their morning feels like."+B%.7+
"That is where every good brand begins."+B%.8+"Hariken."+B%.4+"We start, inside the mind.")
print(len(T),'chars')
b={'text':T,'model_id':'eleven_multilingual_v2','seed':11,'voice_settings':{'stability':.45,'similarity_boost':.8,'style':.15,'use_speaker_boost':True,'speed':.95}}
q=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/nPczCjzI2devNBz1zQrb/with-timestamps?output_format=mp3_44100_128',json.dumps(b).encode(),{'xi-api-key':os.environ['E'],'Content-Type':'application/json'})
try:d=json.load(urllib.request.urlopen(q,timeout=120))
except urllib.error.HTTPError as e:print(e.code,e.read().decode()[:400]);sys.exit(1)
open('vo.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d['alignment'],open('al.json','w'))
