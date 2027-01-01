# usage: anim.py W H SPP start stop step   (frames, 24 per second; one bar = 45 frames)
import sys,os,json,time;import stad;from stad import *;from scipy.interpolate import PchipInterpolator as PI
END=675;cl=lambda x:min(1,max(0,x))
def back(q):q=cl(q);return 1+2.0*(q-1)**3+1.0*(q-1)**2   # rises, slight overshoot, settles
eo=lambda q:1-(1-cl(q))**3
HE=stad.W_
def path(hero):
    p=np.array(hero[2][:3]);h=hero[2][3]-math.pi/2;yb=math.degrees(h)   # hero[3]: seat turn; outward direction
    out=np.array([math.cos(hero[2][3]+math.pi/2),math.sin(hero[2][3]+math.pi/2),0]);yo=math.degrees(math.atan2(out[1],out[0]))
    # bird's eye and orbit: frame, turn, angle above ground, distance, target height, lens
    A=np.array([(0,-128,88.5,1300,0,46),(45,-116,88.5,940,0,46),(90,-100,88,700,0,46),(135,-78,66,560,4,44),(180,-52,46,480,8,43),(225,-24,34,430,10,42),(270,0,29,400,12,42),(315,-22,33,410,12,42),(360,-58,52,470,8,43),(400,-84,74,560,2,44),(450,-92,82,585,0,44)],float)
    f=PI(A[:,0],A[:,1:]);T=np.arange(0,451);o=f(T);az,el=np.radians(o[:,0]),np.radians(o[:,1]);D=o[:,2:3]*np.stack([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],1);loc=D+np.c_[np.zeros((451,2)),o[:,3]];cam=np.c_[loc,o[:,0]+180,-o[:,1],o[:,4]]
    e=cam[-1];q=lambda d,z:p-out*d+[0,0,z]   # d metres in front of the seat
    B=np.array([(450,*e),(472,-8,-40,330,e[3]-14,-76,40),(496,8,-8,120,40,-46,34),(516,*q(26,16),yo+6,-25,30),(532,*q(3.3,1.75),yo,-19,30),(543,*q(2.7,1.45),yo,-16,31),
        (556,*q(1.3,2.0),yo+75,-9,25),(570,*q(.25,1.42),yo+168,-4,21),(585,*q(.12,1.34),yo+190,-3.5,20),(610,*q(.12,1.34),yo+212,-2,20),(640,*q(.12,1.36),yo+178,-1,20),(662,*q(.12,1.38),yo+165,3,20),(675,*q(.12,1.40),yo+163,6,20)],float)
    g=PI(B[:,0],B[:,1:]);return np.r_[cam[:450],g(np.arange(450,END+1))],p,out
def cam_set(c):
    x,y,z,yaw,pit,ln=c;yw,pt=math.radians(yaw),math.radians(pit);k=camera((x,y,z),(x+math.cos(yw)*math.cos(pt),y+math.sin(yw)*math.cos(pt),z+math.sin(pt)),ln)
    from mathutils import Euler;k.rotation_mode='XYZ';k.rotation_euler=Euler((math.pi/2+pt,0,yw-math.pi/2));k.data.clip_start=.03
def setup():
    S=build();W=W_
    for o,r,z in W['rows']:o['z']=0
    hi,j,a=W['hero'];s=[s for s in W['sec'] if s['t']=='up' and s['i']==hi][0];sc=np.ones(len(s['A']));sc[j]=0;s['mask']=sc
    m=mat('chosen',(.95,.16,.008),.4,emit=(1,.20,.01),es=1.1);m.cycles.emission_sampling='NONE';h=seat(m,bpy.data.materials['sts'],bpy.data.collections['main'],'hero');h.location=a[:3];h.rotation_euler[2]=a[3];W['heroobj']=h
    l=bpy.data.lights.new('hl','POINT');l.energy=0;l.color=(1,.45,.12);l.shadow_soft_size=.3;o=bpy.data.objects.new('hl',l);out=np.array([math.cos(a[3]+math.pi/2),math.sin(a[3]+math.pi/2),0]);o.location=a[:3]-out*.35+[0,0,1.15];bpy.data.collections['main'].objects.link(o);W['hlight']=l
    return S
def show(o,on):
    if o.hide_render==on:o.hide_render=not on
def order(i):return ((i-33+NS/2)%NS)/NS   # sweep once around, starting under the south roof
def pose(o,t0,dz,n,f):
    q=(f-t0)/n;show(o,q>0)
    if q>0:
        z=dz*(1-back(q))
        if abs(o.location[2]-z)>1e-4:o.location[2]=z
def state(f):
    W=W_
    for o,r,z in W['rows']:
        t0=92+r*2.0;pose(o,t0,-15,20,f)
        for c in o.children:show(c,f>t0)
    for k,o in enumerate(W['deck']):pose(o,128+k*2.2,-26,24,f)
    for s in W['sec']:
        t0=(152 if s['t']=='low' else 163)+order(s['i'])*40;o=s['seat'];q=(f-t0)/12
        if q<=0:show(o,False);continue
        show(o,True);key=min(1,q)
        if s.get('k')!=key:
            s['k']=key;n=len(s['A']);v=np.array([max(0.,back(key*1.6-.6*x)) for x in np.linspace(0,1,n)])*s.get('mask',1);o.data.attributes['sc'].data.foreach_set('value',v.astype(np.float32));o.data.update();o.update_tag()
    for i,os_ in W['tent']:
        for o in os_:pose(o,198+((i-26)%NS)*2.2,46,17,f)
    for i,os_ in W['pav']:
        for o in os_:pose(o,192+((25-i)%NS)*1.6,40 if 'box' not in o.name and 'media' not in o.name else -14,17,f)
    for k,os_ in enumerate(W['mast']):
        for o in os_:pose(o,226+k*5,-66,24,f)
    for k,os_ in enumerate(W['scr']):
        for o in os_:pose(o,240+k*4,30,16,f)
    for o in bpy.data.objects:
        if o.name.startswith('sight') or o.name in('fence','wire'):show(o,f>140)
    # floodlights strike in pairs on the beat, then settle
    k=[]
    for i in range(6):
        t0=270+(i%3)*11.25;d=f-t0;k.append(0 if d<0 else (.55 if d<2 else .25 if d<4 else 1+.25*math.exp(-(d-4)/7)))
    lights(k);on=cl((f-262)/6)
    for m in W['led']:
        N=m.node_tree.nodes;N['Principled BSDF'].inputs['Emission Strength'].default_value=m['es']*on*.8
        if 'map' in N:N['map'].inputs['Location'].default_value=(f*.006,0,0)
    W['tube'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=W['tube']['es']*cl((f-200)/30)*.7
    h=f>=500;show(W['heroobj'],f>165);bpy.data.materials['chosen'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.55*cl((f-470)/20)*(1-cl((f-548)/12)*.8);W['hlight'].energy=7*cl((f-480)/20)*(1-cl((f-550)/12))
    if 'cars' in W:
        o,c=W['cars'];t=f/24*9.;q=c[:,:3].copy();off=((t+np.arange(len(c))*3.7)%26)-13;q[:,0]+=np.cos(c[:,3])*off;q[:,1]+=np.sin(c[:,3])*off;e=np.minimum(1,(13-np.abs(off))/2.5);o.data.attributes['sc'].data.foreach_set('value',e.astype(np.float32));o.data.vertices.foreach_set('co',q.astype(np.float32).ravel());o.data.update();o.update_tag()
    # exposure follows the eye: brighter dusk before the lights come on
    return .85-.85*cl((f-268)/22) if f<300 else 0.0
if __name__=='__main__':
    w,h,spp=map(int,sys.argv[1:4]);fr=[int(x) for x in sys.argv[4].split(',')] if ',' in sys.argv[4] else list(range(*map(int,sys.argv[4:7])));S=setup();CAM,p,out=path(W_['hero'])
    if not os.path.exists('geo2.json') or fr[0]==0:
        sec=[]
        for i in range(NS):
            u=np.linspace(i/NS,(i+1)/NS,9)+U0;pl={}
            for n,d in(('low',LOW),('up',UP)):
                a0,_=P.at(u,np.full(9,d['d0']));a1,_=P.at(u,np.full(9,d['d0']+d['rows']*d['dep']));pl[n]=[[*x,d['z0']+.5] for x in a0.tolist()]+[[*x,d['z0']+d['rows']*d['rise']+.5] for x in a1[::-1].tolist()]
            sec.append(dict(i=i,ang=ANG[i],**pl))
        json.dump(dict(cam=CAM.tolist(),sec=sec,masts=MASTS,hero=p.tolist(),out=out.tolist(),hi=W_['hero'][0],PAV=PAV,TENT=TENT,BLUR=BLUR,MEDIA=MEDIA),open('geo2.json','w'))
    os.makedirs('fr',exist_ok=True)
    for f in fr:
        fn=f'{os.getcwd()}/{"tf" if "," in sys.argv[4] else "fr"}/{f:04d}.png'
        if os.path.exists(fn) and ',' not in sys.argv[4]:continue
        t=time.time();ex=state(f);cam_set(CAM[f]);S.cycles.seed=f%7;render(fn,w,h,spp,ex);print('FRAME',f,round(time.time()-t,1),flush=True)
