import re,sys
s=open('shot.py').read().replace(".png'%(pre,i)",".exr'%(pre,i)")
s=s.replace("for i in range(int(n0)","""m=bpy.data.materials.new('P');m.use_nodes=True;n=m.node_tree;n.nodes.clear();g=n.nodes.new('ShaderNodeNewGeometry');a=n.nodes.new('ShaderNodeVectorMath');a.inputs[1].default_value=(100,100,100);e=n.nodes.new('ShaderNodeEmission');o=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(g.outputs['Position'],a.inputs[0]);n.links.new(a.outputs[0],e.inputs[0]);n.links.new(e.outputs[0],o.inputs[0])
S.view_layers[0].material_override=m;S.world.node_tree.nodes['Background'].inputs[1].default_value=0
for o in list(bpy.data.objects):
    if o.type=='LIGHT' or (o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='glass'):bpy.data.objects.remove(o)
c=S.cycles;c.max_bounces=0;c.use_denoising=False;c.use_adaptive_sampling=False;c.filter_width=.01;c.sample_clamp_direct=0;c.sample_clamp_indirect=0
r.image_settings.file_format='OPEN_EXR';r.image_settings.color_mode='RGB';r.image_settings.color_depth='32'
for i in range(int(n0)""",1)
exec(compile(s,'pos','exec'))
