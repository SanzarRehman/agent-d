import bpy,bmesh,math,sys,random,numpy as np
from mathutils import Vector
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection;T='tex/'
def mat(n,col=(.8,.8,.8),rough=.6,tex=None,scale=1,bump=None,noise=None,sheen=0,metal=0,trans=0,emit=None,es=1,coat=0,rot=0,spec=.5):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree;L=N.links;b=N.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Sheen Weight'].default_value=sheen;b.inputs['Transmission Weight'].default_value=trans;b.inputs['Coat Weight'].default_value=coat;b.inputs['Specular IOR Level'].default_value=spec
    if emit:b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=es
    if tex or noise:
        g=N.nodes.new('ShaderNodeTexCoord');mp=N.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3;mp.inputs['Rotation'].default_value=(0,0,rot)
        L.new(g.outputs['UV' if tex else 'Object'],mp.inputs[0])
    if tex:
        i=N.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(bpy.path.abspath('//'+T+tex) if 0 else __import__('os').path.abspath(T+tex));L.new(mp.outputs[0],i.inputs[0]);L.new(i.outputs[0],b.inputs['Base Color'])
    if bump:
        i=N.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(__import__('os').path.abspath(T+bump));i.image.colorspace_settings.name='Non-Color';L.new(mp.outputs[0],i.inputs[0]);bp=N.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.25;bp.inputs['Distance'].default_value=.002;L.new(i.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    if noise:
        s,st,d=noise;n=N.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=6;L.new(mp.outputs[0],n.inputs['Vector']);bp=N.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=d;L.new(n.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def obj(n,bm,m,smooth=False):
    me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(n,me);C.objects.link(o);me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def boxuv(bm,s=1.,swap=False):
    u=bm.loops.layers.uv.verify();ox,oy=random.random()*3,random.random()*3
    for f in bm.faces:
        n=f.normal;a=max(range(3),key=lambda i:abs(n[i]))
        for l in f.loops:
            c=l.vert.co;p=(c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y);l[u].uv=((p[1] if swap else p[0])*s+ox,(p[0] if swap else p[1])*s+oy)
def box(a,b,m,bev=0,seg=3,s=.6,swap=False,name='b'):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=Vector([(a[i]+b[i])/2+v.co[i]*(b[i]-a[i]) for i in range(3)])
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.5,affect='EDGES')
    bm.normal_update();boxuv(bm,s,swap);return obj(name,bm,m,bool(bev) and seg>2)
def cyl(x,y,z0,z1,r,m,r2=None,seg=48):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=z1-z0);bmesh.ops.translate(bm,verts=bm.verts,vec=(x,y,(z0+z1)/2));o=obj('c',bm,m,True);o.data.set_sharp_from_angle(angle=.7);return o
def lathe(x,y,z,prof,m):
    bm=bmesh.new();n=48;R=[[bm.verts.new((x+r*math.cos(6.2832*i/n),y+r*math.sin(6.2832*i/n),z+h)) for i in range(n)] for r,h in prof]
    for a,b in zip(R,R[1:]):
        for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    return obj('l',bm,m,True)
def sphere(x,y,z,r,m):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=r);bmesh.ops.translate(bm,verts=bm.verts,vec=(x,y,z));return obj('s',bm,m,True)
def area(loc,rot,sx,sy,p,col,vis=False):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=p;l.color=col;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=rot;o.visible_camera=vis;o.visible_glossy=vis;o.visible_transmission=vis;C.objects.link(o)
WARM=(1,.76,.52);WARM2=(1,.82,.63)
wall=mat('wall',(.76,.70,.62),.9,noise=(38,.12,.004));ceil=mat('ceil',(.86,.83,.78),.95);oak=mat('oak',rough=.45,tex='oak.png');floor=mat('floor',rough=.36,tex='floor.png',bump='floor_h.png',scale=1)
duv=mat('duv',(.80,.76,.70),.95,noise=(5.5,.55,.035),sheen=.3);teal=mat('teal',(.055,.13,.15),.95,noise=(420,.35,.002),sheen=.5);linen=mat('linen',(.80,.76,.70),.95,noise=(300,.25,.0015),sheen=.3);throw=mat('throw',(.075,.17,.19),1,noise=(260,.6,.004),sheen=.6);clay=mat('clay',(.42,.17,.09),.95,noise=(320,.4,.002),sheen=.4)
rug=mat('rug',(.62,.56,.48),1,noise=(170,1,.012),sheen=.5);black=mat('black',(.012,.012,.014),.35,metal=.6);brass=mat('brass',(.75,.50,.24),.28,metal=1);cer=mat('cer',(.70,.66,.60),.5,noise=(60,.2,.003));glow=mat('glow',emit=WARM2,es=9);art=mat('art',rough=.7,tex='art.png');paper=mat('paper',(.85,.82,.76),.9);dk=mat('dk',(.03,.045,.05),.6)
glass=mat('glass',(1,1,1),0,trans=1)
X,Y,Z=4.4,4.8,2.82
# shell
box((0,0,-.1),(X,Y,0),floor,s=.55);box((0,Y,0),(X,Y+.15,3),wall);box((X,0,0),(X+.15,Y,3),wall);box((0,-.15,0),(X,0,3),wall);box((0,0,Z+.12),(X,Y,Z+.3),ceil)
wy0,wy1=.75,3.95
box((-.2,0,0),(0,wy0,3),wall);box((-.2,wy1,0),(0,Y,3),wall);box((-.2,wy0,2.62),(0,wy1,3),wall)
# dropped ceiling border + hidden LED
b=.55;zc=Z-.16
for a,c in(((0,0,zc),(X,b-.02,zc+.05)),((0,Y-b+.02,zc),(X,Y,zc+.05)),((0,b-.02,zc),(b-.02,Y-b+.02,zc+.05)),((X-b+.02,b-.02,zc),(X,Y-b+.02,zc+.05))):box(a,c,ceil,.003,1)
for a,c in(((b-.02,b-.02,zc),(X-b+.02,b,zc+.10)),((b-.02,Y-b,zc),(X-b+.02,Y-b+.02,zc+.10)),((b-.02,b,zc),(b,Y-b,zc+.10)),((X-b,b,zc),(X-b+.02,Y-b,zc+.10))):box(a,c,ceil,.003,1)
P=math.pi
area((X/2,b-.10,zc+.07),(P,0,0),X-2*b,.05,19,WARM);area((X/2,Y-b+.10,zc+.07),(P,0,0),X-2*b,.05,19,WARM);area((b-.10,Y/2,zc+.07),(P,0,P/2),Y-2*b,.05,19,WARM);area((X-b+.10,Y/2,zc+.07),(P,0,P/2),Y-2*b,.05,19,WARM)
# window: slim frame, glass, dusk view, blue sky light
for y in(wy0,(wy0+wy1)/2-.02,wy1-.045):box((-.13,y,0),(-.07,y+.045,2.62),black,.003,1)
for z in(0,2.575):box((-.13,wy0,z),(-.07,wy1,z+.045),black,.003,1)
box((-.103,wy0,0),(-.097,wy1,2.6),glass)
bm=bmesh.new();u=bm.loops.layers.uv.verify();vs=[bm.verts.new(p) for p in((-16,-24,-11.8),(-16,32,-11.8),(-16,32,16.2),(-16,-24,16.2))];f=bm.faces.new(vs)
for l,c in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):l[u].uv=c
dm=bpy.data.materials.new('dusk');dm.use_nodes=True;N=dm.node_tree;N.nodes.clear();i=N.nodes.new('ShaderNodeTexImage');import os;i.image=bpy.data.images.load(os.path.abspath(T+'dusk.jpg'));e=N.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=.62;o_=N.nodes.new('ShaderNodeOutputMaterial');N.links.new(i.outputs[0],e.inputs[0]);N.links.new(e.outputs[0],o_.inputs[0]);obj('view',bm,dm)
area((-.4,(wy0+wy1)/2,1.4),(0,-P/2,0),2.5,3.1,26,(.30,.48,1))
# curtains (soft folds)
sh=bpy.data.materials.new('sheer');sh.use_nodes=True;N=sh.node_tree;N.nodes.clear();d=N.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(.82,.76,.67,1);t=N.nodes.new('ShaderNodeBsdfTranslucent');t.inputs[0].default_value=(.8,.74,.66,1);mx=N.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.35;oo=N.nodes.new('ShaderNodeOutputMaterial');N.links.new(d.outputs[0],mx.inputs[1]);N.links.new(t.outputs[0],mx.inputs[2]);N.links.new(mx.outputs[0],oo.inputs[0])
def curtain(y0,y1,sd):
    r=random.Random(sd);ph=[r.random()*6 for _ in range(4)];bm=bmesh.new();nu,nv=240,24;g=[]
    for j in range(nv+1):
        z=.015+j/nv*(zc-.02);k=1-.35*j/nv;row=[]
        for i in range(nu+1):
            s=i/nu;y=y0+(y1-y0)*s;w=math.sin(s*(y1-y0)*62+ph[0]+.6*math.sin(s*9+ph[1]));row.append(bm.verts.new((.13+.042*k*w+.012*math.sin(s*23+ph[2]+z*1.3),y+.012*math.cos(s*(y1-y0)*124+ph[3]),z)))
        g.append(row)
    for a,c in zip(g,g[1:]):
        for i in range(nu):bm.faces.new((a[i],a[i+1],c[i+1],c[i]))
    obj('cur',bm,sh,True)
curtain(3.35,4.35,1);curtain(.12,.85,2)
# slatted oak half wall with light on top
bx0=.55;zs=1.28
box((bx0,Y-.03,0),(X,Y-.001,zs),dk)
x=bx0
while x<X-.02:box((x,Y-.062,0),(x+.034,Y-.028,zs),oak,.003,2,s=.5);x+=.052
box((bx0,Y-.10,zs),(X,Y,zs+.022),oak,.003,2,swap=True);area(((bx0+X)/2,Y-.055,zs+.03),(P-.35,0,0),X-bx0-.05,.03,13,WARM)
# bed
cx=2.45;bw=1.75;yh=Y-.17;yf=yh-2.05
for i in range(7):
    w=2.15/7;box((cx-1.075+i*w,yh,.12),(cx-1.075+(i+1)*w,Y-.065,1.14),teal,.032,5)
box((cx-bw/2-.03,yf-.02,.10),(cx+bw/2+.03,yh,.30),teal,.03,4);box((cx-bw/2+.2,yf+.2,0),(cx+bw/2-.2,yh-.1,.1),dk)
mat_=box((cx-bw/2,yf,.30),(cx+bw/2,yh,.56),linen,.06,6)
def coll(o,th=.006):
    bpy.context.view_layer.objects.active=o;m=o.modifiers.new('c','COLLISION');o.collision.thickness_outer=th;o.collision.cloth_friction=25
fl=box((-1,0,-.2),(X+1,Y,0.012),dk);fl.hide_render=True;coll(mat_);coll(fl)
def cloth(x0,x1,y0,y1,z,m,n,th,frames,wr,seed,stiff=12):
    r=np.random.default_rng(seed);bm=bmesh.new();nx=int((x1-x0)*n);ny=int((y1-y0)*n);g=[[bm.verts.new((x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,z+wr*math.sin(i*.31+j*.17+seed)*math.sin(j*.23-i*.11)+r.normal(0,.0015))) for i in range(nx+1)] for j in range(ny+1)]
    for a,c in zip(g,g[1:]):
        for i in range(nx):bm.faces.new((a[i],a[i+1],c[i+1],c[i]))
    o=obj('cloth',bm,m,True);k=o.modifiers.new('cl','CLOTH');s=k.settings;s.quality=6;s.mass=.35;s.tension_stiffness=s.compression_stiffness=stiff;s.shear_stiffness=stiff/2;s.bending_stiffness=.12;s.shrink_min=-.045;s.air_damping=2;k.collision_settings.distance_min=.006;k.collision_settings.use_self_collision=False;k.point_cache.frame_end=frames
    for f in range(1,frames+1):S.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;S.frame_set(1);return o
def thick(o,th):
    s=o.modifiers.new('s','SOLIDIFY');s.thickness=th;s.offset=1;u=o.modifiers.new('u','SUBSURF');u.levels=1;u.render_levels=1
du=cloth(cx-bw/2-.36,cx+bw/2+.36,yf-.34,yh-.62,.62,duv,34,.03,60,.012,1);coll(du,.03);
tr=cloth(cx-bw/2-.44,cx+bw/2+.44,yf+.10,yf+.80,.70,throw,34,.012,55,.008,5,8)
thick(du,.028);thick(tr,.010)
def pillow(x,y,z,w,h,t,tilt,m,seed,rz=0):
    r=np.random.default_rng(seed);n=44;bm=bmesh.new();ph=r.uniform(0,6,6);L=[]
    for sd in(1,-1):
        g=[]
        for j in range(n+1):
            row=[]
            for i in range(n+1):
                u=i/n*2-1;v=j/n*2-1;e=max(0,(1-abs(u)**2.6))*max(0,(1-abs(v)**2.6));pin=1-.075*(1-abs(v)**2)*abs(u)**3;pn2=1-.075*(1-abs(u)**2)*abs(v)**3
                wr=.007*math.sin(9*u+5*v*u+ph[0])*(1-e**2)+.005*math.sin(13*v-6*u+ph[1])*(1-e);row.append(bm.verts.new((u*w/2*pin,v*h/2*pn2,sd*(t/2*e**.42+(wr if e>0 else 0)))))
            g.append(row)
        for a,c in zip(g,g[1:]):
            for i in range(n):bm.faces.new((a[i],a[i+1],c[i+1],c[i]) if sd>0 else (a[i],c[i],c[i+1],a[i+1]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004);o=obj('p',bm,m,True);o.location=(x,y,z);o.rotation_euler=(tilt,0,rz);u=o.modifiers.new('u','SUBSURF');u.render_levels=1
for s in(-1,1):
    pillow(cx+s*.43,yh-.17,.80,.74,.50,.20,1.12,linen,10+s,.03*s);pillow(cx+s*.41,yh-.36,.765,.66,.44,.18,1.0,teal if s<0 else linen,20+s,-.05*s)
pillow(cx-.02,yh-.55,.735,.46,.32,.15,.95,clay,31,.06)
# rug, night tables, lamps
box((.75,.75,0),(3.95,3.55,.022),rug,.008,2)
for s in(-1,1):
    nx=cx+s*1.40;box((nx-.27,Y-.50,.30),(nx+.27,Y-.065,.50),oak,.008,3,swap=True);box((nx-.255,Y-.505,.312),(nx+.255,Y-.497,.488),oak,.003,2,swap=True);box((nx-.06,Y-.513,.478),(nx+.06,Y-.503,.485),brass)
lx=cx-1.40;cyl(lx,Y-.28,.50,.515,.075,brass);cyl(lx,Y-.28,.515,.72,.008,brass);sphere(lx,Y-.28,.80,.095,glow)
rx=cx+1.40;box((rx-.12,Y-.36,.50),(rx+.09,Y-.20,.525),paper,.003,2);box((rx-.10,Y-.35,.525),(rx+.08,Y-.21,.545),clay,.003,2);lathe(rx+.15,Y-.22,.50,[(0,0),(.05,0),(.072,.05),(.066,.12),(.03,.17),(.026,.20),(.034,.215),(.026,.21),(.02,.17)],cer)
for k in range(7):
    a=random.uniform(0,6.28);sp=random.uniform(.05,.17);hh=random.uniform(.24,.42);cu=bpy.data.curves.new('br','CURVE');cu.dimensions='3D';cu.bevel_depth=.0022;q=cu.splines.new('BEZIER');q.bezier_points.add(1);p0,p1=q.bezier_points;p0.co=(rx+.15,Y-.22,.68);p1.co=(rx+.15+math.cos(a)*sp,Y-.24-abs(math.sin(a))*sp*.7,.70+hh);p0.handle_right=(rx+.15,Y-.22,.68+hh*.6);p0.handle_left=p0.co;p1.handle_left=p1.co-Vector((math.cos(a)*.04,0,.09));p1.handle_right=p1.co;o=bpy.data.objects.new('br',cu);C.objects.link(o);cu.materials.append(clay)
    for t in range(9):
        w=.45+t*.065;c=p0.co.lerp(p1.co,w)+Vector((random.uniform(-.02,.02),random.uniform(-.02,.02),(1-w)*w*.18));sphere(c.x,c.y,c.z,random.uniform(.006,.011),linen)
# picture
ax,az=cx,1.98;aw,ah=.62,.78;box((ax-aw/2-.018,Y-.032,az-ah/2-.018),(ax+aw/2+.018,Y-.002,az+ah/2+.018),oak,.002,1)
bm=bmesh.new();u=bm.loops.layers.uv.verify();f=bm.faces.new([bm.verts.new(p) for p in((ax-aw/2,Y-.034,az-ah/2),(ax+aw/2,Y-.034,az-ah/2),(ax+aw/2,Y-.034,az+ah/2),(ax-aw/2,Y-.034,az+ah/2))])
for l,c in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):l[u].uv=c
obj('art',bm,art)
for x,y in((1.35,1.5),(3.05,1.5),(1.35,3.2),(3.05,3.2)):
    cyl(x,y,Z+.10,Z+.119,.038,mat('dl',emit=WARM2,es=14))
    l=bpy.data.lights.new('sp','SPOT');l.energy=42;l.spot_size=1.35;l.spot_blend=.8;l.color=WARM2;l.shadow_soft_size=.04;o=bpy.data.objects.new('sp',l);o.location=(x,y,Z+.09);C.objects.link(o)
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.05,.09,.22,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.3
cd=bpy.data.cameras.new('c');cd.lens=21;cd.sensor_width=36;cam=bpy.data.objects.new('c',cd);C.objects.link(cam);cam.location=(3.72,.32,1.42);cam.rotation_euler=(Vector((1.72,4.3,1.05))-cam.location).to_track_quat('-Z','Y').to_euler();cd.shift_y=.0;S.camera=cam
cd.dof.use_dof=True;cd.dof.focus_distance=3.6;cd.dof.aperture_fstop=5.6
r=S.render;r.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.use_denoising=True;c.max_bounces=10;c.diffuse_bounces=6;c.sample_clamp_indirect=6;c.caustics_reflective=c.caustics_refractive=False
r.resolution_x,r.resolution_y=W,H;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(sys.argv[5]) if len(sys.argv)>5 else 0
r.filepath=__import__('os').path.abspath(out);r.image_settings.file_format='PNG'
if len(sys.argv)>6:bpy.ops.wm.save_as_mainfile(filepath=__import__('os').path.abspath(sys.argv[6]))
if SPP:bpy.ops.render.render(write_still=True)
