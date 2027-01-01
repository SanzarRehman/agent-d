import xml.etree.ElementTree as E,numpy as np,json,cv2,math
nd={};W={};T={}
for f in ['web/osm.xml']+[f'web/t{i}.xml' for i in range(4)]:
    r=E.parse(f).getroot()
    for n in r.iter('node'):
        nd[n.get('id')]=(float(n.get('lat')),float(n.get('lon')));t={x.get('k'):x.get('v') for x in n.iter('tag')}
        if 'light' in str(t).lower() or t.get('man_made') in('mast','tower'):T['n'+n.get('id')]=t
    for w in r.iter('way'):W[w.get('id')]=([x.get('ref') for x in w.iter('nd')],{x.get('k'):x.get('v') for x in w.iter('tag')})
pt=np.array([nd[i] for i in W['121390580'][0]][:-1]);c=(pt.max(0)+pt.min(0))/2;K=np.array([111320*math.cos(math.radians(c[0])),110850])
xy=lambda ids:np.array([((nd[i][1]-c[1])*K[0],(nd[i][0]-c[0])*K[1]) for i in ids if i in nd])
P=xy(W['121390580'][0])[:-1];O=xy(W['121390579'][0])
for k,t in T.items():
    p=xy([k[1:]])[0]
    if np.hypot(*p)<200:print('light?',p.round(),t)
R=900;s=1.5;q=lambda p:np.int32(np.stack([(np.asarray(p)[:,0]+R)*s,(np.asarray(p)[:,1]+R)*s],1));rng=np.random.default_rng(3)
mk=np.zeros((2700,2700),np.uint8);B=[];RD=[]
SO=xy(W['121390579'][0])
for i,(ids,t) in W.items():
    if i in('121390579','121390580','665657767','665657768'):continue
    p=xy(ids)
    if len(p)<2 or np.abs(p).max()>R:continue
    if 'building' in t and len(p)>3:
        A=abs(np.sum(p[:-1,0]*p[1:,1]-p[1:,0]*p[:-1,1]))/2
        if cv2.pointPolygonTest(np.float32(SO),tuple(map(float,p.mean(0))),False)>0 or A<12:continue
        def num(v):
            try:return float(v)
            except:return 0
        h=num(t.get('height')) or 3.2*num(t.get('building:levels')) or float(np.clip(rng.normal(17,5.5),4,32) if A<600 else rng.uniform(9,24));h=min(h,60)
        pp=p[:-1] if np.allclose(p[0],p[-1]) else p
        if np.sum(pp[:,0]*np.roll(pp[:,1],-1)-np.roll(pp[:,0],-1)*pp[:,1])<0:pp=pp[::-1]
        B.append((pp.round(2).tolist(),round(h,1)));cv2.fillPoly(mk,[q(p)],255)
    elif 'highway' in t:
        w={'primary':14,'secondary':11,'tertiary':9,'residential':6,'service':4.5,'trunk':16,'living_street':5}.get(t['highway'],0)
        if w and t.get('tunnel')!='yes':RD.append((p.round(2).tolist(),w));cv2.polylines(mk,[q(p)],False,255,int((w+3)*s))
cv2.fillPoly(mk,[q(SO*1.17)],255);k=cv2.dilate(mk,np.ones((7,7)));ys,xs=np.where(k==0);n=11000;j=rng.choice(len(xs),n);tr=np.c_[xs[j]/s-R,ys[j]/s-R]+rng.uniform(-.3,.3,(n,2))
json.dump({'pitch':P.tolist(),'outer':O.tolist(),'B':B,'R':RD,'T':tr.round(2).tolist()},open('city.json','w'));u,sv,vt=np.linalg.svd(P-P.mean(0));print('buildings',len(B),'roads',len(RD),'long axis deg',np.degrees(np.arctan2(*vt[0][::-1])))
