# the Hariken lantern: a small hurricane lamp with a living flame
import bpy,bmesh,math,sys,os
from mathutils import Vector
s=open('../real/bed.py').read();i=s.index('def mat(');j=s.index('WARM=(');src=s[i:j]
T='../real/tex/';random=__import__('random');random.seed(3)
def build(C_,S_):
    g=globals();g['C']=C_;g['S']=S_;exec(src,g)
    amber=mat('lamp_paint',(1,.33,.035),.30,coat=.8,metal=.0);dark=mat('lamp_dark',(.018,.022,.03),.35,metal=.8);br=mat('lamp_brass',(.80,.50,.20),.22,metal=1)
    gl=mat('lamp_glass',(1,1,1),.02,trans=1);gl.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.12
    o=[]
    o.append(lathe(0,0,0,[(0,0),(.50,0),(.54,.03),(.54,.09),(.50,.13),(.47,.30),(.42,.36),(.26,.40),(.24,.44),(0,.44)],amber))
    o.append(lathe(0,0,.13,[(.505,0),(.53,.012),(.53,.035),(.50,.05)],br));o.append(lathe(0,0,.43,[(.24,0),(.31,.02),(.31,.07),(.25,.09),(.12,.10),(.10,.15),(0,.15)],br))
    o.append(lathe(0,0,.52,[(.23,0),(.27,.05),(.345,.20),(.375,.36),(.35,.52),(.27,.66),(.215,.74),(.21,.80),(.20,.80),(.205,.74),(.26,.66),(.34,.52),(.365,.36),(.335,.20),(.26,.05),(.22,0)],gl))
    o.append(lathe(0,0,1.31,[(.20,0),(.29,.0),(.30,.03),(.24,.08),(.22,.20),(.31,.23),(.32,.26),(.20,.34),(.10,.38),(0,.385)],amber));o.append(lathe(0,0,1.31,[(.29,-.012),(.315,0),(.315,.02),(.29,.034)],br))
    def tube(pts,r,m):
        cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=6;q=cu.splines.new('NURBS');q.points.add(len(pts)-1);q.order_u=4;q.use_endpoint_u=True
        for a,b in zip(q.points,pts):a.co=(*b,1)
        x=bpy.data.objects.new('t',cu);C.objects.link(x);cu.materials.append(m);o.append(x)
    for sx in(-1,1):tube([(sx*.42,0,.20),(sx*.56,0,.24),(sx*.60,0,.5),(sx*.60,0,.9),(sx*.58,0,1.25),(sx*.48,0,1.46),(sx*.27,0,1.50)],.038,amber)
    tube([(-.585,0,1.15),(-.66,0,1.45),(-.50,0,1.95),(0,0,2.18),(.50,0,1.95),(.66,0,1.45),(.585,0,1.15)],.014,br)
    for z,r in((.70,.335),(1.02,.385)):
        ring=[(r*math.cos(a*.3307),r*math.sin(a*.3307),z) for a in range(20)];tube(ring,.008,br)
    # flame: teardrop, hot at the base
    f=bpy.data.materials.new('flame');f.use_nodes=True;N,L=f.node_tree.nodes,f.node_tree.links;N.clear();tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');cr=N.new('ShaderNodeValToRGB');e=N.new('ShaderNodeEmission');ou=N.new('ShaderNodeOutputMaterial');L.new(tc.outputs['Generated'],sp.inputs[0]);L.new(sp.outputs[2],cr.inputs[0]);L.new(cr.outputs[0],e.inputs[0]);e.inputs[1].default_value=3.2;L.new(e.outputs[0],ou.inputs[0])
    k=cr.color_ramp.elements;k[0].color=(1,.42,.08,1);k[1].color=(1,.16,.01,1);q=k.new(.35);q.color=(1,.60,.16,1)
    o.append(lathe(0,0,.60,[(.098*math.sin(math.pi*(t/40)**.62)**.9*(1-.25*t/40),.50*t/40) for t in range(41)],f))
    l=bpy.data.lights.new('fl','POINT');l.energy=34;l.color=(1,.56,.22);l.shadow_soft_size=.10;x=bpy.data.objects.new('fl',l);x.location=(0,0,.85);x.visible_camera=x.visible_transmission=x.visible_glossy=False;C.objects.link(x);o.append(x)
    return o
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;build(S.collection,S)
    fl=mat('fl',(.03,.045,.075),.16);box((-40,-40,-.1),(40,40,0),fl)
    for x,y,z,p,c,sz in((-3,-3.4,3.4,120,(.95,.85,.8),2.5),(3.5,1.5,3,190,(.30,.45,1),2),(0,3,3.2,60,(1,.6,.3),2)):
        l=bpy.data.lights.new('a','AREA');l.energy=p;l.color=c;l.size=sz;q=bpy.data.objects.new('a',l);q.location=(x,y,z);q.rotation_euler=(Vector((0,0,.9))-q.location).to_track_quat('-Z','Y').to_euler();C.objects.link(q)
    
    l=bpy.data.lights.new('a','AREA');l.energy=12;l.color=(1,.5,.2);l.size=3;q=bpy.data.objects.new('a',l);q.location=(0,1.6,.05);q.rotation_euler=(math.pi*.75,0,0);q.visible_camera=q.visible_glossy=False;C.objects.link(q)
    S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.006,.012,.035,1)
    cd=bpy.data.cameras.new('c');cd.lens=60;c=bpy.data.objects.new('c',cd);C.objects.link(c);c.location=(1.6,-7.2,1.7);c.rotation_euler=(Vector((0,0,1.02))-c.location).to_track_quat('-Z','Y').to_euler();S.camera=c;cd.dof.use_dof=True;cd.dof.focus_distance=7.3;cd.dof.aperture_fstop=2.8
    r=S.render;r.engine='CYCLES';S.cycles.samples=64;S.cycles.use_denoising=True;S.cycles.max_bounces=14;S.cycles.transmission_bounces=12;S.cycles.caustics_refractive=S.cycles.caustics_reflective=False;S.cycles.sample_clamp_indirect=6;r.resolution_x,r.resolution_y=720,1280;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.45
    r.filepath=os.path.abspath('nb/lantern.png');bpy.ops.render.render(write_still=True)
