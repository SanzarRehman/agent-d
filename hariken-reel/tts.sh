# tts.sh out voice model text [stability]
python3 - "$@" <<'P'
import sys,json,os,urllib.request
o,v,m,t=sys.argv[1:5]; st=float(sys.argv[5]) if len(sys.argv)>5 else .5
b={'text':t,'model_id':m,'language_code':'bn','voice_settings':{'stability':st,'similarity_boost':.8,'style':0,'use_speaker_boost':True}}
q=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128',json.dumps(b).encode(),{'xi-api-key':os.environ['E'],'Content-Type':'application/json'})
try: d=urllib.request.urlopen(q,timeout=90).read(); open(o,'wb').write(d); print(o,len(d))
except urllib.error.HTTPError as e: print(o,e.code,e.read().decode()[:400])
P
