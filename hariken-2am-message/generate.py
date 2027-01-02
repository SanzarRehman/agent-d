"""Make the 2 AM message video with Gemini Omni, one 10 s part per run. THIS COSTS MONEY.
  python3 generate.py check            free: is the key accepted?
  python3 generate.py 1 360p 1.00      make part 1; refuse if total spend could pass $1.00
  python3 generate.py 2 360p 1.00      continue part 1 (then 3 continues 2)
  python3 generate.py 2 360p 1.40 a.png   version 2: start exactly from this picture (the last frame of the part before)
  python3 generate.py 1 1080p 6.00 new       part 1 from words only; parts 2-4 then start from the last picture of the part before
  python3 generate.py 3 1080p 6.00 remaster   same part again, sharper: edits the approved 360p part
The key is never in this file. It is a network secret: host generativelanguage.googleapis.com, header x-goog-api-key.
A failed call is never repeated by itself."""
import base64,json,os,sys,time,urllib.request,urllib.error
B=os.environ.get('OMNI_BASE','https://generativelanguage.googleapis.com');M='gemini-omni-1.2-flash'
H={'Content-Type':'application/json','x-goog-api-key':os.environ.get('GEMINI_KEY','placeholder')}   # a saved network secret replaces the placeholder
RATE={'360p':.0232,'720p':.0695,'1080p':.1043}
here=os.path.dirname(os.path.abspath(__file__));W=os.environ.get('OMNI_OUT',os.path.join(here,'out'));LOG=os.path.join(W,'spend.json')
def call(path,body=None,raw=False,t=900):
    r=urllib.request.Request(path if path.startswith('http') else B+path,json.dumps(body).encode() if body else None,H)
    try:d=urllib.request.urlopen(r,timeout=t).read()
    except urllib.error.HTTPError as e:sys.exit(f'HTTP {e.code}: '+e.read().decode(errors='replace')[:900])
    return d if raw else json.loads(d)
def cost(u):return u['total_output_tokens']*12e-6+u.get('total_thought_tokens',0)*9e-6+u.get('total_input_tokens',0)*1.5e-6
def main():
    if sys.argv[1]=='check':print('key works:',call('/v1beta/models/'+M,t=60).get('name'));return
    n,res,cap=int(sys.argv[1]),sys.argv[2],float(sys.argv[3]);os.makedirs(W,exist_ok=True)
    log=json.load(open(LOG)) if os.path.exists(LOG) else []
    spent=sum(x['usd'] for x in log);worst=RATE[res]*10+.05*n   # new seconds + reading the earlier part (measured: only new seconds are billed)
    if len(sys.argv)>4:worst=RATE[res]*json.load(open(os.path.join(here,'prompts.json')))['v2'].get(str(n),{'sec':10})['sec']+.08
    print(f'spent ${spent:.2f}, this part at most ${worst:.2f}, limit ${cap:.2f}')
    if spent+worst>cap:sys.exit('STOP: could pass the limit. Nothing sent.')
    P=json.load(open(os.path.join(here,'prompts.json')))
    img=sys.argv[4] if len(sys.argv)>4 else None
    rem=img=='remaster';new=img=='new'
    if rem:
        q=P['v2'].get(str(n),{'sec':10});b={'model':M,'previous_interaction_id':[x for x in log if x['part']==n and x['res']=='360p' and (n==1 or x['usage']['total_input_tokens']<5000)][-1]['id'],'input':P['remaster'],'response_format':{'type':'video','resolution':res,'delivery':'uri'}}
    elif new:b={'model':M,'input':P['v2'][str(n)]['text']+'\n\nStyle: '+P['v3_style'],'response_format':{'type':'video','resolution':res,'duration':'10s','aspect_ratio':'9:16','delivery':'uri'}}
    elif img:
        q=P['v2'][str(n)];b={'model':M,'input':[{'type':'image','data':base64.b64encode(open(img,'rb').read()).decode(),'mime_type':'image/png'},{'type':'text','text':q['text']+'\n\nStyle: '+P['v3_style']}],'response_format':{'type':'video','resolution':res,'duration':f"{q['sec']}s",'aspect_ratio':'9:16','delivery':'uri'}}
    else:b={'model':M,'input':P['parts'][n-1]+'\n\nStyle: '+P['style'],'response_format':{'type':'video','resolution':res,'duration':'10s','delivery':'uri'}}
    if img:pass
    elif n==1:b['response_format']['aspect_ratio']='9:16'
    else:b['previous_interaction_id']=[x for x in log if x['part']==n-1 and x['res']==res][-1]['id']
    t0=time.time();r=call('/v1beta/interactions',b)
    u=r.get('usage') or {};tok=u.get('total_output_tokens');usd=cost(u) if tok else worst
    log.append(dict(part=n,res=res,id=r.get('id'),status=r.get('status'),usage=u,usd=round(usd,4),measured=bool(tok)));json.dump(log,open(LOG,'w'),indent=1)
    print(r.get('status'),f'{time.time()-t0:.0f}s',f'cost ${usd:.3f}','' if tok else '(no usage given, worst case assumed)',u)
    v=[c for s in r.get('steps',[]) if s.get('type')=='model_output' for c in s.get('content',[]) if c.get('type')=='video']
    if not v:sys.exit('no video: '+json.dumps(r)[:900])
    f=os.path.join(W,f"{res}_{'remaster' if rem else 'v2_part' if img else 'to_part'}{n}_{len(log)}.mp4")
    if v[0].get('data'):d=base64.b64decode(v[0]['data'])
    else:
        i=v[0]['uri'].split('files/')[1].split(':')[0].split('?')[0]
        for _ in range(120):
            s=call('/v1beta/files/'+i,t=60).get('state')
            if s=='ACTIVE':break
            if s=='FAILED':sys.exit('file failed')
            time.sleep(5)
        d=call(f'/v1beta/files/{i}:download?alt=media',raw=True)
    open(f,'wb').write(d);print('saved',f,len(d))
main()
