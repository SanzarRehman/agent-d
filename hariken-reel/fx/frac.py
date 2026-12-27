# real 3D fracture of the pencil tip. 1 unit = 100 px on plane y=0
import bpy,bmesh,math,sys,time,numpy as np
from mathutils import Vector,Quaternion,noise
out=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3]); fr=sys.argv[4]
rng=np.random.default_rng(11)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; D=bpy.data
TIP=Vector((0,0,-.52)); CAM=34.0        # tip pixel y=1012 -> z=(960-1012)/100
FPS=60; N=int(2.25*FPS)
def rad(h): return 1.42+.178*h
def prof():
    L=[(.0,.02),(.55,.03),(1.05,.16),(1.36,.42)]
    return L+[(rad(h),h) for h in np.linspace(.8,14.5,26)]
bm=bmesh.new(); seg=56; rings=[]
for r,h in prof():
    ring=[]
    for j in range(seg):
        a=2*math.pi*j/seg; f=1+.035*math.cos(6*a+.4)+.03*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,h*.6)))
        ring.append(bm.verts.new((r*f*math.cos(a),r*f*math.sin(a)*.95,TIP.z+h)))
    rings.append(ring)
for i in range(len(rings)-1):
    for j in range(seg): bm.faces.new((rings[i][j],rings[i][(j+1)%seg],rings[i+1][(j+1)%seg],rings[i+1][j]))
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
for f in bm.faces: f.smooth=True
# seeds: dense at the tip, sparse above
sd=[]
while len(sd)<215:
    h=rng.exponential(1.3); 
    if h>6.2: continue
    a=rng.uniform(0,6.283); r=rad(h)*math.sqrt(rng.uniform(0,1))*.97; sd.append((r*math.cos(a),r*math.sin(a),TIP.z+h+.05))
for h in (10.5,): sd.append((rng.uniform(-.3,.3),0,TIP.z+h))
sd=np.array(sd)
im=D.images.load(sys.argv[5]); 
EDG=np.load(sys.argv[6])
def uvof(co):
    h=co.z-TIP.z; y=1310-h*100; hw=max(.3,rad(max(h,.0)))*1.03; q=min(1,max(0,co.x/hw*.5+.5)); y2=min(1262,max(y,2)); L=EDG[0][0]*y2+EDG[0][1]+14; R_=EDG[1][0]*y2+EDG[1][1]-22
    return ((L+(R_-L)*q)/1000,1-y2/1320)
def M(name):
    m=D.materials.new(name)
    if not m.node_tree: m.use_nodes=True
    return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
mo,n,l,b=M('outer'); tx=n.new('ShaderNodeTexImage'); tx.image=im; tx.extension='EXTEND'; l.new(tx.outputs[0],b.inputs['Base Color'])
hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=1.15; l.new(tx.outputs[0],hs.inputs['Color']); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='LIGHTEN'; mx.inputs['Factor'].default_value=1; l.new(hs.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.075,.003,.006,1); l.new(mx.outputs[2],b.inputs['Base Color'])
l.new(tx.outputs[0],b.inputs['Emission Color']); em=b.inputs['Emission Strength']
em.default_value=.7; em.keyframe_insert('default_value',frame=1); em.default_value=.18; em.keyframe_insert('default_value',frame=14)
bw=n.new('ShaderNodeRGBToBW'); l.new(tx.outputs[0],bw.inputs[0]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.08; l.new(bw.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.55; b.inputs['Specular IOR Level'].default_value=.05
mi,n,l,b=M('inner'); tc=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3.2; no.inputs['Detail'].default_value=12; no.inputs['Roughness'].default_value=.68; l.new(tc.outputs['Object'],no.inputs['Vector'])
cr=n.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.33; e[0].color=(.10,.004,.007,1); e[1].position=.68; e[1].color=(.42,.022,.03,1); l.new(no.outputs[0],cr.inputs[0]); l.new(cr.outputs[0],b.inputs['Base Color'])
bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.22; l.new(no.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.72
cells=[]
for i,s in enumerate(sd):
    c=bm.copy(); s_=Vector(s); ds=np.linalg.norm(sd-s,axis=1); od=np.argsort(ds)[1:26]
    for f in c.faces: f.material_index=0
    for j in od:
        o=Vector(sd[j]); no_=(o-s_); mid=(o+s_)/2; no_.normalize(); no_=(no_+Vector(rng.normal(0,.07,3))).normalized() if ds[j]>.5 else no_
        g=c.verts[:]+c.edges[:]+c.faces[:]
        if not g: break
        r=bmesh.ops.bisect_plane(c,geom=g,plane_co=mid,plane_no=no_,clear_outer=True)
        ed=[x for x in r['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]
        if ed:
            q=bmesh.ops.holes_fill(c,edges=ed,sides=0)
            for f in q['faces']: f.material_index=1; f.smooth=False
    if len(c.faces)<4: c.free(); continue
    vol=abs(c.calc_volume()); cen=sum((v.co for v in c.verts),Vector())/len(c.verts)
    if vol<1e-4: c.free(); continue
    uv=c.loops.layers.uv.new('u')
    for f in c.faces:
        for lp in f.loops: lp[uv].uv=uvof(lp.vert.co)
    me=D.meshes.new('c'); 
    for v in c.verts: v.co-=cen
    c.to_mesh(me); c.free(); me.materials.append(mo); me.materials.append(mi)
    o=D.objects.new('c',me); o.location=cen; S.collection.objects.link(o)
    bv=o.modifiers.new('b','BEVEL'); bv.width=.018; bv.segments=1; bv.limit_method='ANGLE'
    cells.append((o,cen.copy(),vol))
print('cells',len(cells),flush=True)
# crumbs
crumb=[]
for k in range(6):
    b_=bmesh.new(); bmesh.ops.create_icosphere(b_,subdivisions=1,radius=1)
    for v in b_.verts: v.co*=rng.uniform(.5,1.25); v.co.x*=1.3
    me=D.meshes.new('k'); b_.to_mesh(me); b_.free(); me.materials.append(mi); crumb.append(me)
# motion: violent start, ramps into slow motion
def tau(u): return .055*(1-math.exp(-u/.055))*1.55+.105*u
ORG=TIP+Vector((0,0,-.15))
def go(o,p0,v,k,ax,w,s=None):
    o.rotation_mode='QUATERNION'
    for f in range(0,N+2):
        u=max(0,(f-1)/FPS); T=tau(u); e=(1-math.exp(-k*T))/k
        o.location=p0+v*e+Vector((0,0,-7*T*T)); o.rotation_quaternion=Quaternion(ax,w*e)
        o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
for o,c,vol in cells:
    d=c-ORG; dist=d.length; dr=Vector((d.x*1.5,d.y*1.3-.25,d.z*.42)); dr.normalize()
    sp=108*math.exp(-dist/1.75)*rng.uniform(.65,1.35)/(1+vol*1.4)
    far=max(0,min(1,(dist-2.6)/1.6)); sp*=1-far; v=(dr+Vector(rng.normal(0,.24,3)))*sp+Vector((0,0,7.5))
    ax=Vector(rng.normal(0,1,3)).normalized(); go(o,c,v,4.2,ax,rng.uniform(.6,1.6)*min(8,sp*.3))
for i in range(520):
    a=rng.uniform(0,6.283); el=rng.normal(.12,.42); v=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)))*rng.uniform(8,105)
    o=D.objects.new('d',crumb[i%6]); s=.012+.075*rng.random()**3.2; o.scale=(s,s,s*rng.uniform(.6,1)); S.collection.objects.link(o)
    go(o,ORG+Vector((rng.uniform(-1.2,1.2),rng.uniform(-1,1),rng.uniform(.1,1.3))),v,rng.uniform(4,8),Vector(rng.normal(0,1,3)).normalized(),rng.uniform(1,7))
def area(loc,tgt,sx,sy,e,col,keys=None):
    L=D.lights.new('a','AREA'); L.shape='RECTANGLE'; L.size=sx; L.size_y=sy; L.energy=e; L.color=col; o=D.objects.new('a',L); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
    for f,m in (keys or []): L.energy=e*m; L.keyframe_insert('energy',frame=f)
fade=[(1,1),(70,1),(N-6,0)]
area((-13,-11,7),(0,0,2),5,14,2300,(1,.93,.86),fade); area((14,6,5),(0,0,2),3,18,1300,(1,.4,.34),fade); area((2,-14,-9),(0,0,0),8,5,700,(1,.8,.65),fade)
L=D.lights.new('p','POINT'); L.color=(1,.72,.45); L.shadow_soft_size=.5; o=D.objects.new('p',L); o.location=ORG+Vector((0,-.6,-.2)); S.collection.objects.link(o)
for f,e in((1,4200),(4,4200),(12,900),(28,0)): L.energy=e; L.keyframe_insert('energy',frame=f)
cd=D.cameras.new('c'); co=D.objects.new('c',cd); S.collection.objects.link(co); S.camera=co; co.location=(0,-CAM,0); co.rotation_euler=(math.pi/2,0,0)
cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=36*CAM/19.2; cd.dof.use_dof=True; cd.dof.focus_distance=CAM-.8; cd.dof.aperture_fstop=.055; cd.clip_end=200
w=D.worlds.new('w'); S.world=w; w.color=(0,0,0)
S.render.engine='CYCLES'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.max_bounces=3; S.cycles.device='CPU'
S.render.use_motion_blur=True; S.render.motion_blur_shutter=.6; S.render.film_transparent=True; S.render.use_persistent_data=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=pct; S.view_settings.view_transform='Standard'
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.compression=30
S.frame_start=1; S.frame_end=N
fs=[int(x) for x in fr.split(',')] if ',' in fr else range(1,N+1)
for f in fs:
    t0=time.time(); S.frame_set(f); S.render.filepath=f'{out}/{f:04d}.png'; bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t0,1),flush=True)
