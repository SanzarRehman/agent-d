s=open('shot.py').read().replace("for i in range(int(n0)","""for o in list(bpy.data.objects):
    if o.type!='CAMERA' and o.name!='view':bpy.data.objects.remove(o)
S.world.node_tree.nodes['Background'].inputs[1].default_value=0;c=S.cycles;c.max_bounces=0;c.use_denoising=False;c.use_adaptive_sampling=False
for i in range(int(n0)""",1)
exec(compile(s,'v','exec'))
