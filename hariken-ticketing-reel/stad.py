# Sher-e-Bangla, Mirpur: concept model from the OpenStreetMap outline and visitor photos
from core import *;import json,os
Q=json.load(open('city.json'));RAD=math.radians
_a=RAD(-38.26);_M=np.array([[math.cos(_a),math.sin(_a)],[-math.sin(_a),math.cos(_a)]]);rot=lambda p:np.asarray(p,float)@_M   # turn the map so the pitch runs along Y (south tent roof at -Y, main road on the left)
Q['pitch']=rot(Q['pitch']);Q['B']=[(rot(p),h) for p,h in Q['B']];Q['R']=[(rot(p),w) for p,w in Q['R']];Q['T']=rot(Q['T'])
class Poly(Path):
    def __init__(s,p,m=7200):
        p=np.asarray(p);a=np.arctan2(p[:,1],p[:,0]);p=p[np.argsort(a)];p=np.r_[p,p[:1]];L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];w=np.linspace(0,L[-1],2049)[:-1]
        z=np.interp(w,L,p[:,0])+1j*np.interp(w,L,p[:,1]);f=np.fft.fft(z);k=np.fft.fftfreq(2048,1/2048);z=np.fft.ifft(f*np.exp(-(k/5.5)**4));z=np.r_[z,z[:1]];L=np.r_[0,np.cumsum(abs(np.diff(z)))];s.L=L[-1];s.m=m;w=np.linspace(0,s.L,m+1)
        s.p=np.stack([np.interp(w,L,z.real),np.interp(w,L,z.imag)],1);g=np.roll(s.p[:-1],-20,0)-np.roll(s.p[:-1],20,0);g/=np.hypot(*g.T)[:,None];n=np.stack([g[:,1],-g[:,0]],1);s.n=np.r_[n,n[:1]]
    def ang(s,deg):   # u where the oval crosses a compass-style angle (0 = east, 90 = north)
        a=np.degrees(np.arctan2(s.p[:-1,1],s.p[:-1,0]));return np.abs((a-deg+180)%360-180).argmin()/s.m
P=Poly(Q['pitch']);NS=44;U0=P.ang(0)
secang=lambda i:math.degrees(math.atan2(*P.at(np.array([U0+(i+.5)/NS]),np.array([10.]))[0][0][::-1]))%360
ANG=[secang(i) for i in range(NS)];inr=lambda a,x,y:(a-x)%360<=(y-x)%360
sel=lambda a,b:[i for i in range(NS) if inr(ANG[i],a,b)]
PAV=sel(158,214);TENT=sel(214,328);REDR=sel(122,158);BLUR=sel(38,72);MEDIA=sel(76,120);SS=[min(range(NS),key=lambda i:abs((ANG[i]-a+180)%360-180)) for a in(90,270)]
LOW=dict(d0=3.4,z0=1.5,rows=13,dep=.84,rise=.38);UP=dict(d0=12.6,z0=10.4,rows=16,dep=.84,rise=.52)
MASTS=[(-86,104),(-122,20),(-96,-88),(86,104),(122,24),(98,-86)]
HERO=[0,0,9.]
W_={}   # everything the animation needs
def build(city=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=coll('main');K=coll('src');K.hide_render=True;PC=coll('ppl');PC.hide_render=True
    conc=mat('conc',(.33,.32,.30),.88,noise=.4,scale=.45,bump=.25);nose=mat('nose',(.47,.46,.43),.8,noise=.2,scale=2);white=mat('white',(.50,.50,.48),.55,noise=.12,scale=.7);steel=mat('steel',(.55,.56,.57),.38,metal=.7);dark=mat('dark',(.012,.013,.014),.8)
    st=mat('sts',(.25,.25,.26),.45,metal=1);SEAT={k:seat(palette('sh_'+k,c,.34,.15),st,K,'seat_'+k) for k,c in dict(blue=[((.004,.16,.36),3),((.004,.12,.30),2)],green=[((.0,.15,.062),4),((.004,.19,.08),2)],red=[((.62,.045,.012),3),((.52,.03,.012),2)],white=[((.34,.36,.36),3),((.27,.29,.29),2),((.38,.39,.37),1)]).items()}
    # field; the cricket pitch runs north-south
    field(P,C,rope=9)
    v=np.arange(NS*10+1)/(NS*10)+U0
    sweep(P,v,[(0,0),(1.6,-.02),(1.6,1.25),(1.8,1.25),(1.8,.4),(3.4,.4)],'wall',[mat('apron',(.16,.15,.13),.9,noise=.3,scale=.5),white],C,mi=[0,1,1,1,0])
    # low LED boards in front of the wall
    img=lambda n:bpy.data.images.load(os.path.abspath(n))
    def led(name,im,rep,es):
        m=mat(name,(0,0,0),.3);N,L=m.node_tree.nodes,m.node_tree.links;t=N.new('ShaderNodeTexImage');t.image=img(im);t.interpolation='Cubic';u=N.new('ShaderNodeUVMap');x=N.new('ShaderNodeMapping');x.inputs['Scale'].default_value=(rep,1,1);x.name='map';L.new(u.outputs[0],x.inputs[0]);L.new(x.outputs[0],t.inputs[0]);b=N['Principled BSDF'];L.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=es;m['es']=es;return m
    LED=[led('led1','tex_fascia.png',-17,1.5),led('led2','tex_fascia.png',-14,1.6)];W_['led']=LED
    b1=sweep(P,v,[(-1.0,.03),(-.75,.95)],'boards',LED[0],C,uvs=1);sweep(P,v,[(-.75,.95),(-.7,.95),(-.6,0)],'boardsb',dark,C)
    # fence
    f=B();n=int(P.L/3);uu=np.arange(n)/n;a,nn=P.at(uu,np.full(n,1.7))
    for (x,y),(p,q) in zip(a,nn):f.tube((x,y,1.2),(x,y,3.5),.035,0,5);f.tube((x,y,3.5),(x+p*.45,y+q*.45,3.85),.025,0,4)
    vv=np.arange(n+1)/n;a,_=P.at(vv,np.full(n+1,1.7))
    for z in(1.6,2.55,3.5):
        for i in range(n):f.tube((*a[i],z),(*a[i+1],z),.02,0,4)
    f.make('fence',steel,C);wire=mat('wire',(.4,.41,.42),.5,metal=.8,alpha=.13);sweep(P,vv,[(1.7,1.25),(1.7,3.5)],'wire',wire,C)
    # the two levels
    lo,ls,p1=tier(P,'low',U0,U0+1,NS,mats=[conc,nose],C=C,portal=(6,10,3),pitch=.53,**LOW);up,us,p2=tier(P,'up',U0,U0+1,NS,mats=[conc,nose],C=C,portal=(5,9,2),pitch=.53,**UP);W_['rows']=lo+[(o,r+15,z) for o,r,z in up]+[(p1,9,0),(p2,23,0)]
    # upper deck: advert band, soffit with raking beams, outer wall, gallery behind the lower rows
    dk=[];d1=UP['d0'];zt=UP['z0'];dB=UP['d0']+16*.84;zB=zt+15*.52
    dk.append(sweep(P,v,[(d1-.1,zt-1.75),(d1-.1,zt-.12)],'band',LED[1],C,uvs=1))
    dk.append(sweep(P,v,[(d1-.1,zt-1.75),(d1+.25,zt-1.75),(d1+.6,zt-1.3),(dB,zB-1.3),(dB+2.6,zB-1.3),(dB+2.6,0)],'soffit',[white,conc],C,mi=[0,0,1,1,0]))
    dk.append(sweep(P,v,[(d1-.1,zt-.12),(d1,zt),(d1+.05,zt)],'cap',white,C));dk.append(sweep(P,v,[(dB-.1,zB),(dB+2.7,zB),(dB+2.7,zB+1.1),(dB+2.9,zB+1.1),(dB+2.9,zB-3)],'top',[conc,white],C,mi=[0,1,1,1]))
    dk.append(sweep(P,v,[(LOW['d0']+13*.84-.1,1.5+12*.38),(20.5,1.5+12*.38),(20.5,zt+2.6)],'gallery',[conc,white],C,mi=[0,1]))
    b=B();g=B();n=NS*2;uu=U0+np.arange(n)/n;a,nn=P.at(uu,np.zeros(n))
    for p,q in zip(a,nn):
        t=np.array([-q[1],q[0]]);A=[[*t,0],[*q,0],[0,0,1]];pp=lambda d,z:(*(p+q*d),z)
        s=(zB-zt)/(dB-d1);ax=np.array([q[0],q[1],s]);ax/=np.linalg.norm(ax);xx=np.array([*t,0]);b.box(pp((d1+dB)/2+.6,(zt+zB)/2-1.75),(.22,(dB-d1)/2*1.1,.42),[xx,ax,np.cross(xx,ax)],0)
        b.box(pp(14.7,zt/2+1.8),(.24,.24,zt/2-1.4),A,0);b.box(pp(dB+2.2,zB/2-.6),(.3,.35,zB/2-.7),A,0)
        for z in(4.2,8.2,12.2,15.4):   # outer face: lit windows between the columns
            tt=p+q*(dB+2.72);c2=P.at(np.array([0]),np.array([0]))
    dk.append(b.make('beams',white,C))
    for z0,z1 in((.0,1.0),(3.6,5.2),(8.0,9.6),(12.4,14.0)):dk.append(sweep(P,v,[(dB+2.65,z0),(dB+3.5,z0),(dB+3.5,z1),(dB+2.65,z1)],f'band{z0}',white,C))
    n=NS*4;a,nn=P.at(U0+np.arange(n)/n,np.full(n,dB+3.0));win=mat('win',(.05,.05,.05),.5,emit=(1,.78,.48),es=1.1);wd=mat('wind',(.02,.024,.028),.4)
    for i,(p,q) in enumerate(zip(a,nn)):
        t=np.array([-q[1],q[0]]);g.box((*p,8),(.22,.3,8),[[*t,0],[*q,0],[0,0,1]],2)
        for z in(2.3,6.6,11,15.5):
            c=p-q*.33+t*P.len(29)/n/2;g.box((*c,z),(P.len(29)/n*.47,.05,1.25),[[*t,0],[*q,0],[0,0,1]],0 if R.random()<.12 else 1)
    dk.append(g.make('outerwin',[win,wd,white],C))
    # gallery lights under the upper deck
    g=B();n=NS*3;a,nn=P.at(U0+(np.arange(n)+.5)/n,np.full(n,17.2))
    for p,q in zip(a,nn):t=np.array([-q[1],q[0]]);g.box((*p,11.05),(.75,.09,.03),[[*t,0],[*q,0],[0,0,1]])
    tl=mat('tube',emit=(1,.93,.82),es=14);dk.append(g.make('galleryl',tl,C));W_['tube']=tl;tl['es']=14.
    W_['deck']=[o for o in dk if o]
    # pavilion: glass boxes and a thin flat roof on the west side
    pv=[];gl=mat('glass',(.10,.16,.17),.06,emit=(1,.86,.66),es=.55,coat=.5);W_['pav']=[]
    for i in PAV:
        vs=U0+np.linspace(i/NS,(i+1)/NS,9);o=[sweep(P,vs,[(20.4,15.2),(20.4,15.9),(20.45,15.9),(20.45,18.9),(20.4,18.9),(20.4,19.4),(29.3,19.4),(29.3,12)],f'box{i}',[white,gl],C,mi=[0,0,1,1,0,0,0]),sweep(P,vs,[(12.2,21.3),(12.2,21.75),(30.5,22.6),(30.5,22.1),(12.2,21.3)],f'flat{i}',white,C)];b=B()
        for s in(0,.25,.5,.75):
            p,q=P.at(np.array([U0+(i+s)/NS]),np.array([20.38]));p,q=p[0],q[0];t=np.array([-q[1],q[0]]);b.box((*p,17.4),(.06,.08,1.5),[[*t,0],[*q,0],[0,0,1]])
            if s==0:b.tube((*(p-q*.3),15.3),(*(p-q*.3),21.6),.16);b.tube((*(p+q*8.6),19),(*(p+q*8.6),22.2),.16)
            c=p-q*3.6;b.box((*c,21.25),(1.1,.07,.03),[[*t,0],[*q,0],[0,0,1]],1)
        o.append(b.make(f'mul{i}',[white,tl],C));W_['pav'].append((i,o))
    # tent roofs: a scalloped white membrane per bay, raking steel masts and cables
    mem=mat('membrane',(.56,.52,.44),.6,noise=.10,scale=.35);N=mem.node_tree.nodes;tr=N.new('ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(.8,.8,.76,1);mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=.30;L=mem.node_tree.links;L.new(N['Principled BSDF'].outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs[0])
    W_['tent']=[];nu,nd=17,11
    for i in TENT:
        V=[]
        for a_ in range(nu):
            s=a_/(nu-1)
            for b_ in range(nd):
                t=b_/(nd-1);d=30.2-t*(19.5-3.0*math.sin(math.pi*s));arch=math.sin(math.pi*s);z=21.6+4.6*math.sin(t*1.45)+arch*(1.2+1.9*t)-(1-arch)*.9*math.sin(math.pi*t);p,_=P.at(np.array([U0+(i+s)/NS]),np.array([d]));V.append((*p[0],z))
        o=[mesh(f'mem{i}',V,[(a_*nd+b_,(a_+1)*nd+b_,(a_+1)*nd+b_+1,a_*nd+b_+1) for a_ in range(nu-1) for b_ in range(nd-1)],mem,C,smooth=True)];b=B()
        for s in(0,1):
            p,q=P.at(np.array([U0+(i+s)/NS]),np.array([0.]));p,q=p[0],q[0];pp=lambda d,z:(*(p+q*d),z)
            if s and (i+1)%NS in TENT:continue
            b.tube(pp(25.6,zB),pp(22,24.7),.2,0,8);b.tube(pp(25.6,zB),pp(28.6,22.6),.16);b.tube(pp(18,25.8),pp(18,28.2),.06)
            T_=[pp(d,z) for d,z in((30.2,21.5),(25,24.0),(20,25.4),(15,26.0),(10.7,26.0))];Bt=[pp(d,z-1.3) for d,z in((29.4,21.3),(25,23.4),(20,24.6),(15,25.3))]
            for x,y in zip(T_[:-1],T_[1:]):b.tube(x,y,.13)
            for x,y in zip(Bt[:-1],Bt[1:]):b.tube(x,y,.09)
            for k in range(4):b.tube(T_[k],Bt[k],.05);b.tube(Bt[k],T_[k+1],.05)
        p0=[P.at(np.array([U0+(i+s)/NS]),np.array([14.5]))[0][0] for s in np.linspace(.08,.92,5)]
        for x,y in zip(p0[:-1],p0[1:]):b.tube((*x,25.6),(*y,25.6),.07)
        for x in p0:b.box((*x,25.3),(.35,.35,.05),m=1)
        o.append(b.make(f'truss{i}',[white,tl],C));W_['tent'].append((i,o))
    # painted metal roofs at the north corners, media centre with small white tents
    for nm,ids,col in(('redroof',REDR,(.16,.028,.026)),('blueroof',BLUR,(.05,.30,.50))):
        m=mat(nm,col,.45,noise=.25,scale=.4,metal=.2)
        for i in ids:
            vs=U0+np.linspace(i/NS,(i+1)/NS,9);b=B();o=[sweep(P,vs,[(13.2,24.9),(13.2,25.1),(30.6,21.9),(30.6,21.7),(13.2,24.9)],f'{nm}{i}',m,C)]
            for s in np.arange(6)/6:
                p,q=P.at(np.array([U0+(i+s)/NS]),np.array([0.]));p,q=p[0],q[0];b.tube((*(p+q*13.2),25.2),(*(p+q*30.6),22.0),.09,0)
                if s in(0,.5):b.tube((*(p+q*25.6),zB),(*(p+q*25.6),22.7),.14,0);b.tube((*(p+q*25.6),19.5),(*(p+q*16),24.3),.09,0)
            o.append(b.make(f'{nm}f{i}',white,C));W_['pav'].append((i,o))
    for i in MEDIA:
        vs=U0+np.linspace(i/NS,(i+1)/NS,9);o=[sweep(P,vs,[(16.5,12.8),(16.5,13.6),(16.55,13.6),(16.55,16.6),(16.5,16.6),(16.5,17.0),(16.55,17.0),(16.55,20.0),(16.5,20.0),(16.5,20.6),(30.4,20.6),(30.4,12)],f'media{i}',[white,gl],C,mi=[0,0,1,1,0,0,1,1,0,0,0])];b=B()
        for s in np.arange(8)/8:
            p,q=P.at(np.array([U0+(i+s)/NS]),np.array([16.5]));p,q=p[0],q[0];b.box((*p,16.8),(.05,.07,3.3),[[-q[1],q[0],0],[*q,0],[0,0,1]])
        p,q=P.at(np.array([U0+(i+.5)/NS]),np.array([23.]));p=p[0];q=q[0];t=np.array([-q[1],q[0]]);Rg=[];nr=9
        for k in range(nr):
            f=k/(nr-1);h=21.6+6.2*(1-f)**2.3
            for a_ in range(24):
                g_=2*np.pi*a_/24;w=max(.02,f)*(6.6*(1/max(abs(math.cos(g_)),abs(math.sin(g_))))**.75);Rg.append((*(p+t*math.cos(g_)*w+q*math.sin(g_)*w*.95),h))
        o.append(mesh(f'cone{i}',Rg,[(k*24+a_,(k+1)*24+a_,(k+1)*24+(a_+1)%24,k*24+(a_+1)%24) for k in range(nr-1) for a_ in range(24)],mem,C,smooth=True));b.tube((*p,20.6),(*p,30.6),.09,0)
        for x,y in((-1,-1),(1,-1),(1,1),(-1,1)):c=p+t*x*5.6+q*y*5.4;b.tube((*c,20.6),(*c,21.8),.09,0)
        o.append(b.make(f'mediaf{i}',white,C));W_['pav'].append((i,o))
    # sightscreens at both ends
    for i in SS:
        vs=U0+np.linspace((i-.75)/NS,(i+1.75)/NS,20);sweep(P,vs,[(1.9,.5),(1.9,9.3),(2.3,9.3),(2.3,.5)],f'sight{i}',dark,C)
    # big screens
    scr=mat('screen',(0,0,0),.3);N=scr.node_tree.nodes;t=N.new('ShaderNodeTexImage');t.image=img('tex_screen.png');u=N.new('ShaderNodeUVMap');scr.node_tree.links.new(u.outputs[0],t.inputs[0]);scr.node_tree.links.new(t.outputs[0],N['Principled BSDF'].inputs['Emission Color']);N['Principled BSDF'].inputs['Emission Strength'].default_value=2.2;scr['es']=2.2;W_['led'].append(scr);W_['scr']=[]
    for a in(332,34,121):
        p,q=P.at(np.array([P.ang(a)]),np.array([27.]));p,q=p[0],q[0];t=np.array([-q[1],q[0]]);w,h=8.5,4.8;b=B();f=p-q*.4;V=[(*(f-t*w*k),z) for k,z in((-1,22),(1,22),(1,22+2*h),(-1,22+2*h))]
        o=mesh(f'scr{a}',V,[(0,1,2,3)],scr,C,uv=[(0,0),(1,0),(1,1),(0,1)]);b.box((*(p+q*.35),22+h),(w+.35,.6,h+.35),[[*t,0],[*q,0],[0,0,1]],0)
        for k in(-1,1):b.box((*(p+q*.6+t*k*5),19.5),(.3,.3,2.6),[[*t,0],[*q,0],[0,0,1]],1)
        W_['scr'].append([o,b.make(f'scrb{a}',[dark,white],C)])
    # floodlight towers: tapered pole, tilted head with 8 x 10 lamps, a real light in each head, a soft beam
    lamp=mat('lamp',(.8,.8,.8),.2,emit=(1,.97,.92),es=0);W_['lamp']=lamp;hd=mat('head',(.20,.21,.22),.5,metal=.6);W_['mast']=[]
    bm=bpy.data.materials.new('beam');bm.use_nodes=True;N,L=bm.node_tree.nodes,bm.node_tree.links;N.clear();ou=N.new('ShaderNodeOutputMaterial');ad=N.new('ShaderNodeAddShader');tp=N.new('ShaderNodeBsdfTransparent');em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(.80,.90,1,1);uvn=N.new('ShaderNodeUVMap');sx=N.new('ShaderNodeSeparateXYZ');lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5
    def mm(o,a,b_):
        x=N.new('ShaderNodeMath');x.operation=o
        for i_,v_ in enumerate((a,b_)):
            if isinstance(v_,(int,float)):x.inputs[i_].default_value=v_
            else:L.new(v_,x.inputs[i_])
        return x.outputs[0]
    L.new(uvn.outputs[0],sx.inputs[0]);st_=N.new('ShaderNodeValue');st_.name='power';st_.outputs[0].default_value=0;e_=mm('MULTIPLY',mm('MULTIPLY',mm('POWER',mm('SUBTRACT',1.,sx.outputs[1]),2.2),mm('POWER',mm('SUBTRACT',1.,lw.outputs['Facing']),2.5)),st_.outputs[0]);L.new(e_,em.inputs[1]);L.new(tp.outputs[0],ad.inputs[0]);L.new(em.outputs[0],ad.inputs[1]);L.new(ad.outputs[0],ou.inputs[0]);W_['beam']=bm
    W_['spot']=[]
    for k,(x,y) in enumerate(MASTS):
        H=58;pos=np.array([x,y,H],float);aim=np.array([x*.10,y*.10,0]);f=aim-pos;f/=np.linalg.norm(f);r_=np.cross(f,[0,0,1.]);r_/=np.linalg.norm(r_);u_=np.cross(r_,f);b=B();q=(x,y)
        for z0,z1,r0 in((0,14,.75),(14,28,.62),(28,42,.5),(42,57,.38)):b.tube((x,y,z0),(x,y,z1),r0,0,14)
        A=[r_,f,u_];b.box(pos-f*.45,(6.2,.18,4.6),A,1)
        for i in range(10):
            for j in range(8):c=pos+r_*(i-4.5)*1.2+u_*(j-3.5)*1.1;b.tube(c-f*.3,c+f*.12,.47,1,12);n_=12;t=np.arange(n_)*2*np.pi/n_;b.add(c+f*.10+.43*(np.cos(t)[:,None]*r_+np.sin(t)[:,None]*u_),[tuple(range(n_-1,-1,-1)),tuple(range(n_))],2)
        o=[b.make(f'mast{k}',[steel,hd,lamp],C)];l=bpy.data.lights.new(f'fl{k}','AREA');l.shape='RECTANGLE';l.size=11;l.size_y=8;l.color=(1,.965,.91);l.spread=RAD(120);l.energy=0;lo_=bpy.data.objects.new(f'fl{k}',l);lo_.location=pos+f*.6;lo_.rotation_euler=Vector(f).to_track_quat('-Z','Y').to_euler();C.objects.link(lo_);W_['spot'].append(l)
        nb=40;V=[];UV=[]
        for w in range(9):
            t=w/8;c=pos+f*(1+t*88)
            for a_ in range(nb):g_=2*np.pi*a_/nb;V.append(c+(5+t*27)*np.cos(g_)*r_+(4+t*20)*np.sin(g_)*u_);UV.append((a_/nb,t))
        bo=mesh(f'beam{k}',V,[(w*nb+a_,(w+1)*nb+a_,(w+1)*nb+(a_+1)%nb,w*nb+(a_+1)%nb) for w in range(8) for a_ in range(nb)],bm,C,smooth=True,uv=UV);bo.visible_shadow=bo.visible_diffuse=bo.visible_glossy=False;o.append(bo);W_['mast'].append(o)
    # seats and crowd by section
    W_['sec']=[];hi=min([i for i in range(NS)],key=lambda i:abs((ANG[i]-8+180)%360-180));a=us[hi];j=np.argsort(abs(a[:,4]-4)*100+np.hypot(*(a[:,:2]-a[:,:2].mean(0)).T))[0];HERO[:2]=a[j,:2];W_['hero']=(hi,j,a[j])
    for tn,LS in(('low',ls),('up',us)):
        for i,A in enumerate(LS):
            near=min(abs((i-s+NS/2)%NS-NS/2) for s in SS)
            if tn=='low' and near<=1:continue
            if tn=='up' and i in PAV:A=A[A[:,4]<8]
            if tn=='up' and i in MEDIA:A=A[A[:,4]<4]
            c=('red' if tn=='up' and i%7 not in(3,) else 'green') if i in PAV else 'green' if i in TENT else 'blue' if i in BLUR+MEDIA+REDR else 'white';o=scatter(f'seat_{tn}{i}',A[:,:3],A[:,3],SEAT[c],C)
            W_['sec'].append(dict(t=tn,i=i,seat=o,A=A))
    # ---------- the real neighbourhood
    g=mat('ground',(.12,.115,.085),.95,noise=.5,scale=.05);u=np.linspace(0,2*np.pi,97)[:-1];pi,_=P.at(np.arange(720)/720,np.full(720,1.5));V=np.r_[np.c_[pi,np.full(720,-.03)],[(2600*math.cos(t),2600*math.sin(t),-.03) for t in np.arctan2(pi[:,1],pi[:,0])]];mesh('ground',V,[(i,720+i,720+(i+1)%720,(i+1)%720) for i in range(720)],g,C)
    # inside the ring while nothing stands yet
    sweep(P,v,[(2,.0),(34,.0)],'plaza',mat('plaza',(.16,.15,.135),.9,noise=.4,scale=.15),C)
    if city:
        V=[];F=[];M=[];UV=[];rd=[]
        for p,h in Q['B']:
            p=np.array(p);n=len(p);k=len(V);r=R.random();a=0
            for i in range(n):
                A_,B_=p[i],p[(i+1)%n];l=np.hypot(*(B_-A_));k=len(V);V+=[(*A_,0),(*B_,0),(*B_,h),(*A_,h)];UV+=[(a,0),(a+l,0),(a+l,h),(a,h)];a+=l;F.append((k,k+1,k+2,k+3));M.append(0);rd+=[r]*4
            k=len(V);V+=[(*q,h) for q in p];UV+=[(0,0)]*n;rd+=[r]*n;F.append(tuple(range(k,k+n)));M.append(1)
            if n<9 and h>8:   # stair head and water tank, as on every Dhaka roof
                c=p.mean(0);w=min(2.2,.22*math.sqrt(abs(np.ptp(p[:,0])*np.ptp(p[:,1]))));t=R.uniform(-.3,.3);
                for dx,s_,hh in((w*.5,w,2.7),(-w*1.4,w*.45,1.6)):
                    k=len(V);q=[(c[0]+dx+s_*i,c[1]+s_*j) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];V+=[(*e,h) for e in q]+[(*e,h+hh) for e in q];UV+=[(0,0)]*8;rd+=[r]*8;F+=[(k+i,k+(i+1)%4,k+4+(i+1)%4,k+4+i) for i in range(4)]+[(k+4,k+5,k+6,k+7)];M+=[1]*5
        m=mat('bld',rough=.85);N,L=m.node_tree.nodes,m.node_tree.links;bs=N['Principled BSDF'];uv=N.new('ShaderNodeUVMap');at=N.new('ShaderNodeAttribute');at.attribute_name='rnd';s=N.new('ShaderNodeSeparateXYZ');L.new(uv.outputs[0],s.inputs[0])
        def mt(o,a,b_=0,c_=None):
            x=N.new('ShaderNodeMath');x.operation=o
            for i_,v_ in enumerate((a,b_,c_)):
                if v_ is None:continue
                if isinstance(v_,(int,float)):x.inputs[i_].default_value=v_
                else:L.new(v_,x.inputs[i_])
            return x.outputs[0]
        cx,cy=mt('DIVIDE',s.outputs[0],2.9),mt('DIVIDE',s.outputs[1],3.2);fx,fy=mt('FRACT',cx),mt('FRACT',cy);inw=mt('MULTIPLY',mt('COMPARE',fx,.5,.21),mt('COMPARE',fy,.52,.21));cb=N.new('ShaderNodeCombineXYZ');L.new(mt('FLOOR',cx),cb.inputs[0]);L.new(mt('FLOOR',cy),cb.inputs[1]);L.new(mt('MULTIPLY',at.outputs['Fac'],997),cb.inputs[2]);wn=N.new('ShaderNodeTexWhiteNoise');L.new(cb.outputs[0],wn.inputs[0])
        lit=mt('MULTIPLY',inw,mt('GREATER_THAN',wn.outputs[0],.85));cr=N.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].color=(1,.55,.20,1);e[1].color=(.70,.86,1,1);e[1].position=.9;q=e.new(.55);q.color=(1,.76,.44,1);L.new(wn.outputs[1],cr.inputs[0]);L.new(cr.outputs[0],bs.inputs['Emission Color']);L.new(mt('MULTIPLY',lit,.95),bs.inputs['Emission Strength'])
        wc=N.new('ShaderNodeValToRGB');e=wc.color_ramp.elements;e[0].color=(.40,.34,.27,1);e[1].color=(.58,.57,.54,1);q=e.new(.4);q.color=(.40,.20,.13,1);q=e.new(.7);q.color=(.33,.42,.46,1);L.new(at.outputs['Fac'],wc.inputs[0]);mi_=N.new('ShaderNodeMix');mi_.data_type='RGBA';L.new(inw,mi_.inputs[0]);L.new(wc.outputs[0],mi_.inputs[6]);mi_.inputs[7].default_value=(.02,.025,.03,1);L.new(mi_.outputs[2],bs.inputs['Base Color'])
        o=mesh('city',V,F,[m,mat('roof',(.30,.285,.265),.9,noise=.5,scale=.12)],C,M,uv=UV);o.data.attributes.new('rnd','FLOAT','POINT').data.foreach_set('value',np.asarray(rd,np.float32))
        # roads with pools of street light
        V=[];F=[];UV=[];carp=[]
        for p,w in sorted(Q['R'],key=lambda r:r[1]):
            p=np.array(p);t=np.gradient(p,axis=0);t/=np.hypot(*t.T)[:,None]+1e-9;n=np.stack([-t[:,1],t[:,0]],1);L_=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];k=len(V);z=.02+w*.002
            for a_,b_,l in zip(p,n,L_):V+=[(*(a_-b_*w/2),z),(*(a_+b_*w/2),z)];UV+=[(l,0),(l,1)]
            F+=[(k+2*i,k+2*i+2,k+2*i+3,k+2*i+1) for i in range(len(p)-1)]
            if w>=9:
                for l in np.arange(R.uniform(0,9),L_[-1],R.uniform(11,16)):
                    s_=R.choice([-1,1]);x=np.array([np.interp(l,L_,p[:,0]),np.interp(l,L_,p[:,1])]);d=np.array([np.interp(l,L_,t[:,0]),np.interp(l,L_,t[:,1])]);nn=np.array([-d[1],d[0]]);x=x-nn*s_*w*R.uniform(.12,.34)
                    if P.L and np.hypot(*x)>118:carp.append((*x,.1,math.atan2(d[1],d[0])+(0 if s_>0 else math.pi)))
        m=mat('road',(.045,.045,.048),.7);N,L=m.node_tree.nodes,m.node_tree.links;bs=N['Principled BSDF'];uv=N.new('ShaderNodeUVMap');s=N.new('ShaderNodeSeparateXYZ');L.new(uv.outputs[0],s.inputs[0]);f_=mt('ABSOLUTE',mt('SUBTRACT',mt('FRACT',mt('DIVIDE',s.outputs[0],26.)),.5));gl_=mt('POWER',mt('SUBTRACT',1.,mt('MULTIPLY',f_,1.3)),2.);bs.inputs['Emission Color'].default_value=(1,.70,.42,1);L.new(mt('MULTIPLY_ADD',gl_,.055,.035),bs.inputs['Emission Strength']);mesh('roads',V,F,m,C,uv=UV)
        b=B();b.box((0,0,.55),(2.1,.85,.4),m=0);b.box((-.2,0,1.15),(1.1,.75,.3),m=0)
        for y in(-.6,.6):b.box((2.12,y,.6),(.05,.2,.12),m=1);b.box((-2.12,y,.7),(.05,.2,.1),m=2)
        car=b.make('car',[palette('carp',[((.5,.5,.5),2),((.05,.05,.06),2),((.3,.02,.02),1),((.02,.12,.05),1)],.25,.6),mat('hl',emit=(1,.95,.85),es=22),mat('tl',emit=(1,.03,.02),es=12),mat('pool',(.05,.05,.05),.8,emit=(1,.88,.66),es=.10)],K);carp=np.array(carp);W_['cars']=(scatter('cars',carp[:,:3],carp[:,3],car,C),carp);print('cars',len(carp))
        # trees
        b=B();rr=np.random.default_rng(4);import mathutils
        ico=[(0,0,1)]+[(math.cos(a_*1.2566+(q*.628))*.894,math.sin(a_*1.2566+(q*.628))*.894,z) for q,z in((0,.447),(1,-.447)) for a_ in range(5)]+[(0,0,-1)]
        fi=[(0,i+1,(i+1)%5+1) for i in range(5)]+[(i+1,i+6,(i+1)%5+1) for i in range(5)]+[((i+1)%5+1,i+6,(i+1)%5+6) for i in range(5)]+[(11,(i+1)%5+6,i+6) for i in range(5)]
        for _ in range(46):c=rr.normal(0,1,3)*[1.25,1.25,.85]+[0,0,5.4];b.add(np.array(ico)*rr.uniform(.5,1.05)*rr.uniform(.8,1.2,(12,3))+c,fi,0)
        b.tube((0,0,0),(0,0,4.6),.2,1);tree=b.make('tree',[mat('leaf',(.075,.15,.040),.8,noise=.5,scale=1.4),mat('bark',(.08,.055,.04),.9)],K);T=np.array(Q['T']);T=T[np.hypot(*T.T)<860];scatter('trees',np.c_[T,np.zeros(len(T))],R.uniform(0,6.28,len(T)),tree,C,R.uniform(1.0,2.1,len(T)))
    w=S.world=bpy.data.worlds.new('w');w.use_nodes=True;N,L=w.node_tree.nodes,w.node_tree.links;bg=N['Background'];tc=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');cr=N.new('ShaderNodeValToRGB');L.new(tc.outputs['Generated'],s.inputs[0]);L.new(s.outputs[2],cr.inputs[0]);e=cr.color_ramp.elements;e[0].color=(.20,.19,.215,1);e[1].color=(.024,.052,.125,1);e[1].position=.80;q=e.new(.10);q.color=(.115,.155,.245,1);q=e.new(.35);q.color=(.050,.090,.180,1);
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,3.4);L.new(tc.outputs['Generated'],mp.inputs[0]);cn=N.new('ShaderNodeTexNoise');cn.inputs['Scale'].default_value=2.1;cn.inputs['Detail'].default_value=9;cn.inputs['Roughness'].default_value=.58;cn.inputs['Distortion'].default_value=.35;L.new(mp.outputs[0],cn.inputs[0]);ck=N.new('ShaderNodeMapRange');ck.interpolation_type='SMOOTHSTEP';ck.inputs[1].default_value=.46;ck.inputs[2].default_value=.72;ck.inputs[4].default_value=.75;L.new(cn.outputs[0],ck.inputs[0]);cm=N.new('ShaderNodeMix');cm.data_type='RGBA';L.new(ck.outputs[0],cm.inputs[0]);L.new(cr.outputs[0],cm.inputs[6]);cc=N.new('ShaderNodeValToRGB');z=cc.color_ramp.elements;z[0].color=(.34,.23,.20,1);z[1].color=(.040,.055,.095,1);z[1].position=.45;L.new(s.outputs[2],cc.inputs[0]);L.new(cc.outputs[0],cm.inputs[7]);L.new(cm.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=1.7;haze()
    return S
def lights(k):   # k: brightness of each tower 0..1
    for l,v in zip(W_['spot'],k):l.energy=4.6e4*v
    m=sum(k)/len(k);W_['lamp'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=90*max(k);W_['beam'].node_tree.nodes['power'].outputs[0].default_value=.085*m
if __name__=='__main__':
    import time;t=time.time();build();print('build',round(time.time()-t),'s seats',sum(len(s['A']) for s in W_['sec']),'pav',PAV,'tent',TENT,'ss',SS);lights([1]*6)
    p=W_['hero'][2];A=[s for s in W_['sec'] if s['t']=='up' and abs((ANG[s['i']]-8+180)%360-180)<6][0];print('seat',A['i'],p)
    V={'a':((0,-40,620),(0,-4,0),46),'b':((-60,-420,250),(0,10,0),42),'c':((p[0]+.3,p[1],p[2]+1.35),(-20,-14,5),21),'d':((60,20,26),(-60,-60,8),26)}
    w,h,n=[int(x) for x in sys.argv[2].split(',')]
    for k in sys.argv[1]:t=time.time();camera(*V[k]);render(f'{os.getcwd()}/v_{k}.png',w,h,n,.0);print(k,round(time.time()-t,1))
