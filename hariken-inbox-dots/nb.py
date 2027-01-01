import os,sys,json,base64,urllib.request
out,prompt=sys.argv[1],sys.argv[2]; refs=sys.argv[3:]
M=os.environ.get('M','gemini-nano-banana-3')
parts=[{'inlineData':{'mimeType':'image/png' if r.endswith('png') else 'image/jpeg','data':base64.b64encode(open(r,'rb').read()).decode()}} for r in refs]+[{'text':prompt}]
b={'contents':[{'role':'user','parts':parts}],'generationConfig':{'responseModalities':['IMAGE'],'imageConfig':{'aspectRatio':'9:16','imageSize':'2K'}}}
q=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{M}:generateContent',json.dumps(b).encode(),{'x-goog-api-key':os.environ['K'],'Content-Type':'application/json'})
try: d=json.load(urllib.request.urlopen(q,timeout=170))
except urllib.error.HTTPError as e: print(out,e.code,e.read().decode()[:600]); sys.exit(1)
n=0
for p in d.get('candidates',[{}])[0].get('content',{}).get('parts',[]):
    if 'inlineData' in p and not p.get('thought'):
        x='png' if 'png' in p['inlineData']['mimeType'] else 'jpg'; f=f'{out}.{x}'; open(f,'wb').write(base64.b64decode(p['inlineData']['data'])); print(f); n=1
if not n: print(json.dumps(d)[:600])
