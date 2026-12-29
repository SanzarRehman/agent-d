import bpy,bmesh,math,sys,random,os,numpy as np
from mathutils import Vector
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);random.seed(8)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
def mat(n,col=(.8,.8,.8),rough=.5,metal=0,emit=None,es=1,trans=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Transmission Weight'].default_value=trans
    if emit:b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=es
    return m
class Q:   # many boxes in one mesh, one material
    def __init__(s):s.v=[];s.f=[]
    def box(s,a,b):
        n=len(s.v);s.v+=[(x,y,z) for z in(a[2],b[2]) for y in(a[1],b[1]) for x in(a[0],b[0])];s.f+=[tuple(n+i for i in q) for q in((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5))]
    def done(s,n,m):
        me=bpy.data.meshes.new(n);me.from_pydata(s.v,[],s.f);me.materials.append(m);o=bpy.data.objects.new(n,me);C.objects.link(o);return o
WARM=(1,.66,.34)
white=mat('white',(.78,.77,.74),.55);glass=mat('glass',(.02,.03,.045),.06,.0);dark=mat('dark',(.02,.022,.026),.35,.5);stone=mat('stone',(.32,.29,.25),.6);wood=mat('wood',(.33,.17,.075),.5);rail=mat('rail',(.35,.42,.48),.08,.3)
win=[mat('w%d'%i,(.1,.1,.1),.4,emit=c,es=e) for i,(c,e) in enumerate([((1,.50,.17),1.5),((1,.56,.24),.8),((1,.64,.34),1.9),((1,.72,.48),.45)])]
FH=3.4;N=38;A,B=11.5,9.5;z0=11
sl,gl,rl,fr,cur=Q(),Q(),Q(),Q(),Q();ws=[Q() for _ in win]
for k in range(N):
    z=z0+k*FH;j=.5*math.sin(k*.55)   # softly waving balconies
    ax,ay=A+1.9+j,B+1.7-j*.6
    sl.box((-ax,-ay,z),(ax,ay,z+.34));gl.box((-A+.3,-B+.3,z+.34),(A-.3,B-.3,z+FH))
    for s in(-1,1):
        rl.box((-ax+.05,s*(ay-.07)-.02,z+.34),(ax-.05,s*(ay-.07)+.02,z+1.38));rl.box((s*(ax-.07)-.02,-ay+.05,z+.34),(s*(ax-.07)+.02,ay-.05,z+1.38))
    for face in range(4):
        L=A if face<2 else B;n=8 if face<2 else 7;w=2*(L-.3)/n
        home=[random.random()<.34 for _ in range(4)]
        for i in range(n):
            u0=-L+.3+i*w;s=1 if face%2 else -1
            def P(u,d,zz):return (u,s*(B-.3+d),zz) if face<2 else (s*(A-.3+d),u,zz)
            def bx(q,u,v,d0,d1,za,zb):
                a,b=P(u,d0,za),P(v,d1,zb);q.box(tuple(map(min,a,b)),tuple(map(max,a,b)))
            bx(fr,u0-.045,u0+.045,.0,.10,z+.34,z+FH)
            if home[i*4//n] and random.random()<.86:
                q=ws[random.choices(range(4),(4,4,2,2))[0]];bx(q,u0+.05,u0+w-.05,.01,.03,z+.42,z+FH-.12)
                if random.random()<.5:
                    c=random.uniform(.2,.5)*w;bx(cur,u0+.05,u0+.05+c,.032,.05,z+.42,z+FH-.12)
                bx(fr,u0+.05,u0+w-.05,.03,.055,z+2.5,z+2.56)
    # party fins
    for x in(-A/3,A/3):
        for s in(-1,1):sl.box((x-.13,min(s*(B-.3),s*(ay-.1)),z+.34),(x+.13,max(s*(B-.3),s*(ay-.1)),z+FH))
zt=z0+N*FH
sl.box((-A-2.2,-B-2,zt),(A+2.2,B+2,zt+.5));fr.box((-A+.6,-B+.6,zt+.5),(A-.6,B-.6,zt+5.6));sl.box((-A,-B,zt+5.6),(A,B,zt+6.1))
sl.done('slab',white);gl.done('glass',glass);rl.done('rail',rail);fr.done('frame',dark);cur.done('cur',mat('cur',(.7,.55,.38),.9,emit=(1,.6,.3),es=.5))
for q,m in zip(ws,win):q.done('win',m)
# crown sign
for s,r in((-1,0),(1,math.pi)):
    cu=bpy.data.curves.new('t','FONT');cu.body='HARIKEN';cu.size=3.1;cu.align_x='CENTER';cu.align_y='CENTER';cu.space_character=1.25;cu.extrude=.05;cu.materials.append(mat('sign',emit=(1,.80,.55),es=9));o=bpy.data.objects.new('t',cu);o.location=(0,s*(B-.5),zt+3.1);o.rotation_euler=(math.pi/2,0,r);C.objects.link(o)
    cu=cu.copy();o=bpy.data.objects.new('t',cu);cu.size=2.6;o.location=(s*(A-.5),0,zt+3.1);o.rotation_euler=(math.pi/2,0,-s*-math.pi/2);C.objects.link(o)
# podium
p=Q();p.box((-25,-20,0),(25,20,.7));p.box((-23.5,-18.5,9.6),(23.5,18.5,10.9));p.done('pod',white)
g=Q();g.box((-20,-15,.7),(20,15,9.6));g.done('lob',mat('lob',(.2,.12,.06),.4,emit=(1,.60,.30),es=1.5))
f=Q()
for i in range(82):
    x=-20+i*40/81;[f.box((x-.12,s*15.3-.35,.7),(x+.12,s*15.3+.35,9.6)) for s in(-1,1)]
for i in range(62):
    y=-15+i*30/61;[f.box((s*20.3-.35,y-.12,.7),(s*20.3+.35,y+.12,9.6)) for s in(-1,1)]
f.done('fins',wood)
def lamp(x,y,z,p,c=WARM,r=.3):
    l=bpy.data.lights.new('p','POINT');l.energy=p;l.color=c;l.shadow_soft_size=r;o=bpy.data.objects.new('p',l);o.location=(x,y,z);C.objects.link(o)
for x in range(-22,23,11):
    for s in(-1,1):lamp(x,s*19.6,8.6,900)
for y in(-12,0,12):
    for s in(-1,1):lamp(s*24.2,y,8.6,900)
# land, river
nt=lambda m:(m.node_tree.nodes,m.node_tree.links)
def plane(pts,m,n='pl'):
    me=bpy.data.meshes.new(n);me.from_pydata(pts,[],[tuple(range(len(pts)))]);me.materials.append(m);o=bpy.data.objects.new(n,me);C.objects.link(o);return o
land=mat('land',(.045,.075,.035),.95);riv=mat('riv',(.008,.018,.045),.10);Nn,Ln=nt(riv);t=Nn.new('ShaderNodeTexCoord');mp=Nn.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.05,.16,.1);no=Nn.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.2;no.inputs['Detail'].default_value=7;bp=Nn.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.6;Ln.new(t.outputs['Object'],mp.inputs[0]);Ln.new(mp.outputs[0],no.inputs['Vector']);Ln.new(no.outputs[0],bp.inputs['Height']);Ln.new(bp.outputs[0],Nn['Principled BSDF'].inputs['Normal'])
shore=lambda x:78+9*math.sin(x*.011)+5*math.sin(x*.029+1)
xs=list(range(-900,901,12));plane([(x,shore(x),0) for x in xs]+[(900,-500,0),(-900,-500,0)],land);plane([(-12000,20,-2.5),(12000,20,-2.5),(12000,2600,-2.5),(-12000,2600,-2.5)],riv)
w=Q();[w.box((x,shore(x+6)-1,-3),(x+12.5,shore(x+6)+1.2,1.0)) for x in xs];w.done('quay',stone)
# roads as smooth ribbons with light trails and lamps
road=mat('road',(.03,.031,.035),.45);kerb=mat('kerb',(.3,.28,.25),.7);lawn=mat('lawn',(.05,.12,.035),.95)
def ribbon(P,w0,w1,z,m,closed=True):
    n=len(P);V=[];F=[]
    for i,p in enumerate(P):
        a=P[(i-1)%n] if closed or i else P[i];b=P[(i+1)%n] if closed or i<n-1 else P[i];d=Vector((b[0]-a[0],b[1]-a[1])).normalized();nr=(-d.y,d.x);V+=[(p[0]+nr[0]*w0,p[1]+nr[1]*w0,z),(p[0]+nr[0]*w1,p[1]+nr[1]*w1,z)]
    for i in range(n if closed else n-1):j=(i+1)%n;F.append((2*i,2*i+1,2*j+1,2*j))
    me=bpy.data.meshes.new('r');me.from_pydata(V,[],F);me.materials.append(m);o=bpy.data.objects.new('r',me);C.objects.link(o)
def sq(a,b,e=5,n=240):return [(a*math.copysign(abs(math.cos(t))**(2/e),math.cos(t)),b*math.copysign(abs(math.sin(t))**(2/e),math.sin(t))-4) for t in(6.28318*i/n for i in range(n))]
R1=sq(47,38);R2=[(x,-62+7*math.sin(x*.012)) for x in range(-600,601,10)];R3=[(shore(y)*0+88+10*math.sin(y*.02),y) for y in range(-500,63,8)]
ribbon(sq(40,31),0,.8,.12,kerb)
plane([(x,y,.06) for x,y in sq(40,31)],lawn)
red=mat('red',emit=(1,.10,.03),es=5);wh=mat('wh',emit=(1,.86,.66),es=6);strip=mat('strip',emit=(1,.62,.30),es=5);pole=mat('pole',(.05,.05,.05),.5)
for P,w,cl in((R1,5,True),(R2,8,False),(R3,7,False)):
    ribbon(P,-w,w,.05,road,cl);ribbon(P,-w-.6,-w,.14,kerb,cl);ribbon(P,w,w+.6,.14,kerb,cl);ribbon(P,w+.6,w+.72,.2,strip,cl)
    lanes=[(-w*.62,red),(-w*.28,red),(w*.28,wh),(w*.62,wh)] if w>5 else [(-1.7,red),(1.7,wh)]
    for o,m in lanes:
        n=len(P);i=random.randint(0,12)
        while i<n-8:
            k=random.randint(4,14);seg=P[i:i+k];
            if len(seg)>2:[ribbon(seg,o+q-.055,o+q+.055,.62,m,False) for q in(-.6,.6)]
            i+=k+random.randint(5,26)
    st=11 if cl else 5
    for i in range(0,len(P),st):
        a=P[i];b=P[(i+1)%len(P)];d=Vector((b[0]-a[0],b[1]-a[1])).normalized();x,y=a[0]-d.y*(w+1.6),a[1]+d.x*(w+1.6)
        if abs(x)>260 or y<-190:continue
        q=Q();q.box((x-.07,y-.07,0),(x+.07,y+.07,7.5));q.done('po',pole);q=Q();q.box((x-.35,y-.35,7.45),(x+.35,y+.35,7.6));q.done('he',wh);lamp(x,y,7.2,420,(1,.70,.42))
# reflecting pool in front
pl=mat('pool',(.01,.05,.07),.05,emit=(.05,.32,.42),es=.35);q=Q();q.box((-15,-31,.1),(15,-24.5,.35));q.done('pr',white);q=Q();q.box((-14.4,-30.4,.3),(14.4,-25.1,.4));q.done('pw',pl)
# trees
leaf=mat('leaf',(.07,.16,.045),.9);bark=mat('bark',(.06,.04,.025),.9);tm=[]
for v in range(4):
    r=np.random.default_rng(v);bm=bmesh.new()
    for _ in range(950):
        d=r.normal(0,1,3);d/=np.linalg.norm(d);c=d*r.uniform(.55,1)*np.array([1.5,1.5,1.7])*(1+.18*math.sin(d[0]*5+v)*math.cos(d[1]*4))+[0,0,3.6];a=r.normal(0,.15,3);b=r.normal(0,.15,3);bm.faces.new([bm.verts.new(c+x) for x in(a,b,-a,-b)])
    me=bpy.data.meshes.new('t');bm.to_mesh(me);me.materials.append(leaf);bm2=bmesh.new();bmesh.ops.create_cone(bm2,segments=7,radius1=.14,radius2=.06,depth=2.6);bmesh.ops.translate(bm2,verts=bm2.verts,vec=(0,0,1.3));mb=bpy.data.meshes.new('b');bm2.to_mesh(mb);mb.materials.append(bark);tm.append((me,mb))
def tree(x,y,s):
    for me in random.choice(tm):
        o=bpy.data.objects.new('t',me);o.location=(x,y,0);o.scale=(s,s,s*random.uniform(.9,1.2));o.rotation_euler=(0,0,random.uniform(0,6));C.objects.link(o)
for i,(x,y) in enumerate(sq(34.5,26.5)):
    if i%7==0 and not(abs(x)<17 and y<0):tree(x,y,random.uniform(.9,1.4))
def near(x,y):return min(min((x-a)**2+(y-b)**2 for a,b in P) for P in(R1,R2,R3))
n=0
while n<520:
    x,y=random.uniform(-260,260),random.uniform(-190,72)
    if near(x,y)>150 and (abs(x)>58 or abs(y+4)>50) and y<shore(x)-5:tree(x,y,random.uniform(1.1,2.3));n+=1
# neighbours, far bank with lights, hills
nb=mat('nb',(.05,.055,.07),.6);b=Q();l=[Q(),Q()]
def bld(x,y,w,d,h,fl=3.6,p=.24,cs=3.2,z=0):
    b.box((x-w/2,y-d/2,z),(x+w/2,y+d/2,z+h))
    for k in range(int(h/fl)-1):
        for i in range(int(w/cs)):
            if random.random()<p*.6:
                u=x-w/2+(i+.5)*cs;q=random.choice(l);q.box((u-cs*.32,y-d/2-.1,z+k*fl+1.3),(u+cs*.32,y-d/2,z+k*fl+fl-.4))
for _ in range(260):
    x=random.uniform(-900,900);y=random.uniform(1500,1900);bld(x*4,y,random.uniform(26,60),30,random.uniform(18,120)*random.choice((.5,.6,1,1.2)),5,.4,5)
b.done('nb',nb);l[0].done('l0',mat('l0',emit=(1,.55,.24),es=1.0));l[1].done('l1',mat('l1',emit=(1,.74,.5),es=.7))
fl=Q()
for _ in range(2400):
    x=random.uniform(-4200,4200);y=1470+abs(random.gauss(0,60));s=random.uniform(.9,2.6);z=random.uniform(1,12);fl.box((x-s,y-s,z),(x+s,y+s,z+2*s))
fl.done('fl',mat('fl',emit=(1,.58,.26),es=5))
hm=mat('hill',(.03,.045,.085),1,emit=(.045,.07,.17),es=.55)
for y,h,sd in((2300,120,1),(2560,210,5)):
    r=np.random.default_rng(sd);xs2=np.linspace(-9000,9000,340);z=sum(a*np.sin(xs2*f+p) for a,f,p in((.5,.0017,sd),(.3,.0041,sd*2.1),(.14,.011,sd*.7),(.06,.031,sd)));z=(z-z.min())/(z.max()-z.min());plane([(x,y,h*(.18+.82*q)) for x,q in zip(xs2,z)]+[(9000,y,-10),(-9000,y,-10)],hm)
plane([(-12000,1460,-1),(12000,1460,-1),(12000,2600,-1),(-12000,2600,-1)],land)
# dusk sky with thin cloud bands
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;N_,L_=wd.node_tree.nodes,wd.node_tree.links;bg=N_['Background'];tc=N_.new('ShaderNodeTexCoord');sp=N_.new('ShaderNodeSeparateXYZ');cr=N_.new('ShaderNodeValToRGB');L_.new(tc.outputs['Generated'],sp.inputs[0]);L_.new(sp.outputs[2],cr.inputs[0]);e=cr.color_ramp.elements
e[0].position=0;e[0].color=(.42,.27,.36,1);e[1].position=.75;e[1].color=(.004,.018,.085,1)
for ps,c in((.05,(.30,.24,.45,1)),(.13,(.10,.17,.50,1)),(.32,(.022,.075,.33,1))):q=e.new(ps);q.color=c
mp=N_.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.3,1.3,8.5);no=N_.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.9;no.inputs['Detail'].default_value=9;no.inputs['Roughness'].default_value=.56;no.inputs['Distortion'].default_value=.5;c2=N_.new('ShaderNodeValToRGB');c2.color_ramp.elements[0].position=.49;c2.color_ramp.elements[1].position=.70;mx=N_.new('ShaderNodeMixRGB');mx.inputs[2].default_value=(.035,.05,.13,1)
ml=N_.new('ShaderNodeMath');ml.operation='MULTIPLY';ml.inputs[1].default_value=.8;L_.new(tc.outputs['Generated'],mp.inputs[0]);L_.new(mp.outputs[0],no.inputs['Vector']);L_.new(no.outputs[0],c2.inputs[0]);L_.new(c2.outputs[0],ml.inputs[0]);L_.new(ml.outputs[0],mx.inputs[0]);L_.new(cr.outputs[0],mx.inputs[1]);L_.new(mx.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.15
sn=bpy.data.lights.new('sun','SUN');sn.energy=.35;sn.color=(.55,.65,1);sn.angle=.6;o=bpy.data.objects.new('sun',sn);o.rotation_euler=(.9,0,-.7);C.objects.link(o)
cd=bpy.data.cameras.new('c');cd.lens=27;cd.clip_end=20000;cam=bpy.data.objects.new('c',cd);C.objects.link(cam);cam.location=(-112,-205,72);cam.rotation_euler=(Vector((6,0,69))-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam
r=S.render;r.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.max_bounces=5;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False;c.use_light_tree=True
r.resolution_x,r.resolution_y=W,H;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(sys.argv[5]) if len(sys.argv)>5 else .4
r.filepath=os.path.abspath(out);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tower.blend'))
if SPP:bpy.ops.render.render(write_still=True)
