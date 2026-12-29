# shot.py scene.blend prefix W H SPP exposure n0 n1 step "x,y,z>tx,ty,tz>lens;..." N focus fstop : smooth camera path rendered as stills
import bpy,sys,os,time,numpy as np
from mathutils import Vector
b,pre,W,H,SPP,ex,n0,n1,st,path,N,foc,fs=sys.argv[1:14]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(b));S=bpy.context.scene;cam=S.camera;N=int(N)
if os.environ.get('ROOF'):   # lift the roof off for the floor-plan view
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0].name in('ceil','dl','dusk'):o.hide_render=True
K=[np.array([float(v) for p in k.split('>') for v in p.split(',')]) for k in path.split(';')]
def cr(u):
    u=u*(len(K)-1);i=min(int(u),len(K)-2);t=u-i;p1,p2=K[i],K[i+1];p0=K[i-1] if i else 2*p1-p2;p3=K[i+2] if i+2<len(K) else 2*p2-p1
    return .5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)
r=S.render;r.use_persistent_data=True;r.resolution_x,r.resolution_y=int(W),int(H);S.cycles.samples=int(SPP);S.cycles.adaptive_threshold=.04;S.cycles.denoising_prefilter='FAST';S.view_settings.exposure=float(ex);S.cycles.seed=0;S.cycles.max_bounces=7;S.cycles.diffuse_bounces=4
cam.data.dof.use_dof=float(fs)>0
if float(fs)>0:cam.data.dof.focus_distance=float(foc);cam.data.dof.aperture_fstop=float(fs)
cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36
for i in ([int(x) for x in os.environ['ONLY'].split(',')] if os.environ.get('ONLY') else range(int(n0),int(n1),int(st))):
    fn=os.path.abspath('%s_%04d.png'%(pre,i))
    if os.path.exists(fn):continue
    v=cr(i/(N-1));cam.location=v[:3];cam.rotation_euler=(Vector(v[3:6])-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=v[6]
    t=time.time();r.filepath=fn;bpy.ops.render.render(write_still=True);print('FRAME',i,round(time.time()-t,1),flush=True)
