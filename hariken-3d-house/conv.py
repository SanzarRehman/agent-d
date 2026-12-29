# client IFC -> GLB (one node per element, named by GlobalId) + rooms.json
import ifcopenshell,ifcopenshell.geom,ifcopenshell.util.element as U,json,sys,collections,multiprocessing as mp,numpy as np
f=ifcopenshell.open(sys.argv[1]);out=sys.argv[2]
print('schema',f.schema,'units',[ (u.UnitType,u.Prefix,u.Name) for u in f.by_type('IfcSIUnit')][:3])
print('storeys',[(s.Name,round(s.Elevation or 0,2)) for s in f.by_type('IfcBuildingStorey')])
print(collections.Counter(e.is_a() for e in f.by_type('IfcProduct')).most_common(30))
s=ifcopenshell.geom.settings();s.set('use-world-coords',True)
it=ifcopenshell.geom.iterator(s,f,mp.cpu_count());geo={};it.initialize()
while True:
    g=it.get();v=np.array(g.geometry.verts).reshape(-1,3);geo[g.guid]=(v.min(0),v.max(0),len(g.geometry.faces)//3)
    if not it.next():break
meta={'elements':{},'rooms':[]}
for e in f.by_type('IfcProduct'):
    if e.GlobalId not in geo:continue
    a,b,n=geo[e.GlobalId];c=U.get_container(e);st=c.Name if c else None
    if e.is_a('IfcSpace'):
        st=U.get_aggregate(e).Name;q=U.get_psets(e);ar=next((v for p in q.values() for k,v in p.items() if k in('Area','GSA BIM Area','NetFloorArea') and isinstance(v,(int,float))),None)
        meta['rooms'].append({'id':e.GlobalId,'no':e.Name,'name':e.LongName,'storey':st,'area':ar and round(ar,1),'min':a.round(2).tolist(),'max':b.round(2).tolist()})
    else: meta['elements'][e.GlobalId]={'type':e.is_a(),'name':e.Name,'storey':st,'min':a.round(2).tolist(),'max':b.round(2).tolist(),'tris':n}
json.dump(meta,open(out+'.json','w'),indent=0)
for r in sorted(meta['rooms'],key=lambda r:(r['storey'],r['no'])):print(r['storey'],r['no'],r['name'],r['area'],r['min'],r['max'])
print('furniture',collections.Counter(v['name'].split(':')[0] for v in meta['elements'].values() if 'Furnish' in v['type'] or 'Flow' in v['type']))
print('tris',sum(v['tris'] for v in meta['elements'].values()))
import trimesh
from trimesh.visual.material import PBRMaterial
sc=trimesh.Scene();mats={};use=collections.Counter()
it=ifcopenshell.geom.iterator(s,f,mp.cpu_count(),exclude=[e for e in f.by_type('IfcSpace')+f.by_type('IfcOpeningElement')]);it.initialize()
while True:
    g=it.get();G=g.geometry;V=np.array(G.verts).reshape(-1,3);F=np.array(G.faces).reshape(-1,3);M=np.array(G.material_ids);e=f.by_guid(g.guid)
    for m in np.unique(M):
        mm=G.materials[m] if m>=0 else None;n=(mm.name if mm else 'none')
        if mm and n not in mats:
            c=mm.diffuse;c=(c.r(),c.g(),c.b()) if callable(getattr(c,'r',None)) else tuple(c);t=mm.transparency;t=0 if t!=t else t
            mats[n]=PBRMaterial(name=n,baseColorFactor=[*c,1-t],metallicFactor=0,roughnessFactor=.8,alphaMode='BLEND' if t>.05 else 'OPAQUE',doubleSided=True)
        if n not in mats:mats[n]=PBRMaterial(name=n,baseColorFactor=[.8,.8,.8,1.],doubleSided=True)
        fs=F[M==m];u,inv=np.unique(fs,return_inverse=True);v=V[u][:, [0,2,1]]*[1,1,-1]   # Z-up -> Y-up
        me=trimesh.Trimesh(v,inv.reshape(-1,3),process=False);me.visual=trimesh.visual.TextureVisuals(material=mats[n])
        nm=f'{g.guid}|{e.is_a()}|{n}';sc.add_geometry(me,node_name=nm,geom_name=nm);use[(e.is_a(),n)]+=len(fs)
    if not it.next():break
# clickable floor of every room = bottom faces of its IfcSpace
for e in f.by_type('IfcSpace'):
    if e.Name.startswith('R'):continue
    g=ifcopenshell.geom.create_shape(s,e).geometry;V=np.array(g.verts).reshape(-1,3);F=np.array(g.faces).reshape(-1,3)
    F=F[(V[F][:,:,2].max(1)<V[:,2].min()+.03)];u,inv=np.unique(F,return_inverse=True);v=V[u][:,[0,2,1]]*[1,1,-1]+[0,.012,0]
    me=trimesh.Trimesh(v,inv.reshape(-1,3),process=False);me.visual=trimesh.visual.TextureVisuals(material=PBRMaterial(name='room',baseColorFactor=[.8,.7,.6,1.],doubleSided=True));sc.add_geometry(me,node_name='room|'+e.Name,geom_name='room|'+e.Name)
    print('floor',e.Name,len(F),'area',round(me.area,1))
sc.export(out+'.glb')
for k,v in sorted(use.items()):print(k,v,[round(float(x),2) for x in np.array(mats[k[1]].baseColorFactor)/ (255 if np.array(mats[k[1]].baseColorFactor).max()>1 else 1)])
