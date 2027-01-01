# Stadium engine: everything is placed on a rounded-oval path, u = 0..1 around, d = metres outward from the field edge
import bpy,numpy as np,math,sys
from mathutils import Vector
R=np.random.default_rng(7)
class Path:
    def __init__(s,a,b,n=2.35,m=7200):
        t=np.linspace(0,2*np.pi,m+1);c,q=np.cos(t),np.sin(t);p=np.stack([a*np.sign(c)*abs(c)**(2/n),b*np.sign(q)*abs(q)**(2/n)],1)
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];s.L=L[-1];w=np.linspace(0,s.L,m+1)
        s.p=np.stack([np.interp(w,L,p[:,i]) for i in(0,1)],1);g=np.gradient(s.p,axis=0);g[0]=g[-1]=s.p[1]-s.p[-2]
        k=61;kk=np.hanning(k);kk/=kk.sum();g=np.stack([np.convolve(np.r_[g[-k-1:-1,i],g[:,i],g[1:k+1,i]],kk,'same')[k:-k] for i in(0,1)],1)
        g/=np.hypot(*g.T)[:,None];s.n=np.stack([g[:,1],-g[:,0]],1);s.m=m
    def at(s,u,d):
        u=np.mod(np.asarray(u,float),1)*s.m;i=np.minimum(u.astype(int),s.m-1);f=(u-i)[...,None];P=s.p[i]*(1-f)+s.p[i+1]*f;N=s.n[i]*(1-f)+s.n[i+1]*f;return P+N*np.asarray(d,float)[...,None],N
    def len(s,d):return s.L+2*np.pi*d
def coll(n):
    c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
def mesh(name,V,F,mats,C,mi=None,smooth=False,uv=None):
    me=bpy.data.meshes.new(name);V=np.asarray(V,np.float32).reshape(-1,3);me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F])
    for m in(mats if isinstance(mats,(list,tuple)) else [mats]):me.materials.append(m)
    if mi is not None:me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None:
        l=me.uv_layers.new();vi=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',vi);l.data.foreach_set('uv',np.asarray(uv,np.float32)[vi].ravel())
    me.update();o=bpy.data.objects.new(name,me);C.objects.link(o);return o
class B:   # mesh builder
    def __init__(s):s.V=[];s.F=[];s.M=[];s.n=0
    def add(s,V,F,m=0):
        V=np.asarray(V,float).reshape(-1,3);s.V.append(V);s.F+=[[i+s.n for i in f] for f in F];s.M+=[m]*len(F);s.n+=len(V)
    def box(s,c,h,ax=None,m=0):   # centre, half sizes, axes rows
        A=np.eye(3) if ax is None else np.asarray(ax);q=np.array([[x,y,z] for z in(-1,1) for y in(-1,1) for x in(-1,1)])*h
        s.add(q@A+np.asarray(c),[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m)
    def tube(s,a,b,r,m=0,k=6):
        a,b=np.asarray(a,float),np.asarray(b,float);w=b-a;w/=np.linalg.norm(w)+1e-9;x=np.cross(w,[0,0,1.] if abs(w[2])<.95 else [1.,0,0]);x/=np.linalg.norm(x);y=np.cross(w,x);t=np.arange(k)*2*np.pi/k;o=r*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*y)
        s.add(np.r_[a+o,b+o],[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m)
    def make(s,name,mats,C,smooth=False):return mesh(name,np.concatenate(s.V),s.F,mats,C,s.M,smooth)
def sweep(P,u,prof,name,mat,C,mi=None,closed=False,smooth=False,skip=None,uvs=None):
    """extrude a profile [(d,z)..] along the path at positions u"""
    prof=np.asarray(prof,float);n,k=len(u),len(prof);V=np.empty((n,k,3))
    for j,(d,z) in enumerate(prof):V[:,j,:2]=P.at(u,np.full(n,d))[0];V[:,j,2]=z
    F=[];M=[]
    for i in range(n-(0 if closed else 1)):
        for j in range(k-1):
            if skip and skip(i,j):continue
            a=i*k+j;b=((i+1)%n)*k+j;F.append((a,b,b+1,a+1));M.append(mi[j] if mi else 0)
    uv=None
    if uvs is not None:uv=np.stack(np.meshgrid(np.asarray(u)*uvs,np.linspace(0,1,k),indexing='ij'),-1).reshape(-1,2)
    return mesh(name,V,F,mat,C,M,smooth,uv)
# ---------- materials
def mat(name,col=(.5,.5,.5),rough=.6,metal=0,coat=0,emit=None,es=0,noise=0,scale=1,bump=0,trans=0,alpha=1):
    m=bpy.data.materials.new(name);m.use_nodes=True;N,L=m.node_tree.nodes,m.node_tree.links;b=N['Principled BSDF'];s=lambda k,v:setattr(b.inputs[k],'default_value',v)
    s('Base Color',(*col,1));s('Roughness',rough);s('Metallic',metal);s('Coat Weight',coat);s('Transmission Weight',trans);s('Alpha',alpha)
    if emit:s('Emission Color',(*emit,1));s('Emission Strength',es)
    if noise or bump:
        t=N.new('ShaderNodeTexCoord');g=N.new('ShaderNodeNewGeometry');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=8;n.inputs['Roughness'].default_value=.65;L.new(g.outputs['Position'],n.inputs['Vector'])
        if noise:
            r=N.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.3;r.inputs['From Max'].default_value=.7;r.inputs['To Min'].default_value=1-noise;r.inputs['To Max'].default_value=1+noise*.5;L.new(n.outputs[0],r.inputs[0])
            x=N.new('ShaderNodeVectorMath');x.operation='SCALE';x.inputs[0].default_value=col;L.new(r.outputs[0],x.inputs['Scale']);L.new(x.outputs[0],b.inputs['Base Color'])
        if bump:p=N.new('ShaderNodeBump');p.inputs['Strength'].default_value=bump;p.inputs['Distance'].default_value=.02;L.new(n.outputs[0],p.inputs['Height']);L.new(p.outputs[0],b.inputs['Normal'])
    return m
def palette(name,cols,rough=.4,coat=.0):   # each copy picks one of the colours
    m=mat(name,rough=rough,coat=coat);N,L=m.node_tree.nodes,m.node_tree.links;a=N.new('ShaderNodeObjectInfo');r=N.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';e=r.color_ramp.elements
    w=np.cumsum([0]+[c[1] for c in cols]);w=w/w[-1]
    for i,(c,_) in enumerate(cols):
        q=e[i] if i<2 else e.new(w[i]);q.position=w[i];q.color=(*c,1)
    L.new(a.outputs['Random'],r.inputs[0]);L.new(r.outputs[0],N['Principled BSDF'].inputs['Base Color']);return m
def scatter(name,P3,rz,src,C,scale=None):
    """many copies of one object (or a collection of variants) on points"""
    me=bpy.data.meshes.new(name);me.from_pydata(np.asarray(P3).tolist(),[],[]);o=bpy.data.objects.new(name,me);C.objects.link(o);n=len(P3)
    for k,v in(('rz',rz),('sc',np.ones(n) if scale is None else scale)):me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(v,np.float32))
    key='SC_'+src.name;g=bpy.data.node_groups.get(key)
    if g is None:
        g=bpy.data.node_groups.new(key,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N,L=g.nodes,g.links
        i=N.new('NodeGroupInput');q=N.new('NodeGroupOutput');I=N.new('GeometryNodeInstanceOnPoints');isc=isinstance(src,bpy.types.Collection)
        s=N.new('GeometryNodeCollectionInfo' if isc else 'GeometryNodeObjectInfo');s.inputs[0].default_value=src
        if isc:s.inputs['Separate Children'].default_value=True;s.inputs['Reset Children'].default_value=True;I.inputs['Pick Instance'].default_value=True;r=N.new('FunctionNodeRandomValue');r.data_type='INT';[setattr(x,'default_value',v) for x,v in zip([x for x in r.inputs if x.type=='INT'][:2],(0,len(src.objects)-1))];L.new([x for x in r.outputs if x.type=='INT'][0],I.inputs['Instance Index'])
        else:s.inputs['As Instance'].default_value=True
        a=N.new('GeometryNodeInputNamedAttribute');a.data_type='FLOAT';a.inputs[0].default_value='rz';b=N.new('GeometryNodeInputNamedAttribute');b.data_type='FLOAT';b.inputs[0].default_value='sc';x=N.new('ShaderNodeCombineXYZ');L.new(a.outputs[0],x.inputs[2])
        L.new(i.outputs[0],I.inputs['Points']);L.new(s.outputs['Instances' if isc else 'Geometry'],I.inputs['Instance']);L.new(x.outputs[0],I.inputs['Rotation']);L.new(b.outputs[0],I.inputs['Scale']);L.new(I.outputs[0],q.inputs[0])
    o.modifiers.new('s','NODES').node_group=g;return o
# ---------- a real stadium seat: moulded shell with a rounded back, steel bracket.  faces -Y, origin on the step
def seat(mshell,msteel,C,name='seat'):
    W=.44;nu,nv=9,13;pr=np.array([(-.40,.405),(-.405,.425),(-.36,.435),(-.24,.415),(-.12,.405),(-.03,.415),(.03,.455),(.055,.53),(.075,.64),(.095,.74),(.105,.80),(.115,.825),(.135,.825)])
    V=[]
    for off in(0,1):
        for v,(y,z) in enumerate(pr):
            for i in range(nu):
                x=(i/(nu-1)*2-1);ed=abs(x)**4;rad=1-.10*(v in(0,12))-.05*(v in(1,11));yy=y;zz=z
                if v<6:zz+=.028*ed+(.012 if off==0 else -.008)
                else:yy-=.035*ed+(.006 if off==0 else -.016)
                V.append((x*W/2*rad,yy,zz))
    F=[];n=nu*nv
    for v in range(nv-1):
        for i in range(nu-1):a=v*nu+i;F+=[(a,a+1,a+nu+1,a+nu),(n+a,n+a+nu,n+a+nu+1,n+a+1)]
    for v in range(nv-1):
        for i in(0,nu-1):a=v*nu+i;F.append((a,a+nu,n+a+nu,n+a) if i==0 else (a,n+a,n+a+nu,a+nu))
    for i in range(nu-1):F+=[(i,n+i,n+i+1,i+1)];a=(nv-1)*nu+i;F+=[(a,a+1,n+a+1,n+a)]
    b=B();b.add(V,F,0);b.box((0,.0,.22),(.03,.03,.20),m=1);b.box((0,-.14,.39),(.16,.15,.012),m=1);b.box((0,.0,.012),(.09,.07,.012),m=1);return b.make(name,[mshell,msteel],C,True)
# ---------- people, seen from 15 m and further
def person(C,name,mats,pose,seed):
    r=np.random.default_rng(seed);b=B();skin,shirt,pants,hair=0,1,2,3
    def ell(c,h,m,k=10,l=7):
        c=np.asarray(c,float);V=[];F=[]
        for i in range(l+1):
            for j in range(k):a=np.pi*i/l;t=2*np.pi*j/k;V.append(c+np.asarray(h)*[np.sin(a)*np.cos(t),np.sin(a)*np.sin(t),np.cos(a)])
        for i in range(l):
            for j in range(k):F.append((i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k))
        b.add(V,F,m)
    def limb(p,ra,m):
        for q,w,(r0,r1) in zip(p[:-1],p[1:],zip(ra[:-1],ra[1:])):
            q,w=np.asarray(q,float),np.asarray(w,float);d=w-q;d/=np.linalg.norm(d);x=np.cross(d,[.1,.2,1.]);x/=np.linalg.norm(x);y=np.cross(d,x);t=np.arange(8)*np.pi/4;o=np.cos(t)[:,None]*x+np.sin(t)[:,None]*y;b.add(np.r_[q+o*r0,w+o*r1],[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)],m);ell(w,(r1,)*3,m,8,5)
    sit=pose!='stand';hz=.52 if sit else .92;ln=r.uniform(-.05,.03);tw=r.uniform(-.05,.05)
    for z,h in((hz+.06,(.17,.125,.12)),(hz+.24,(.175,.12,.2)),(hz+.42,(.205,.115,.14))):ell((0,ln*(z-hz)*2,z),h,shirt)
    hd=(tw,ln-.03,hz+.75);ell((tw/2,ln,hz+.58),(.055,.055,.09),skin);ell(hd,(.082,.098,.118),skin);ell((hd[0],hd[1]+.02,hd[2]+.03),(.092,.103,.108),hair)
    for s in(-1,1):
        sh=(s*.21,ln,hz+.49)
        if pose=='cheer':limb([sh,(s*.32,ln-.1,hz+.72),(s*r.uniform(.2,.4),ln-.16,hz+1.0)],[.052,.042,.036],shirt if r.random()<.4 else skin)
        elif pose=='clap':limb([sh,(s*.25,-.17,hz+.32),(s*.03,-.33,hz+.45)],[.052,.043,.036],skin)
        else:limb([sh,(s*.26,-.06 if sit else .02,hz+.22),(s*.15,-.30,hz+.1) if sit else (s*.27,-.05,hz-.03)],[.052,.043,.036],skin)
        if sit:limb([(s*.09,-.02,.52),(s*.12,-.42,.53),(s*.12,-.44,.08)],[.085,.068,.05],pants)
        else:limb([(s*.09,0,.92),(s*.12,-.02,.48),(s*.13,.02,.06)],[.088,.062,.045],pants)
    return b.make(name,mats,C,True)
def people(C):
    skin=palette('skin',[((.30,.155,.085),3),((.22,.11,.06),3),((.40,.22,.13),2)],.55);hair=mat('hair',(.012,.010,.009),.5);pants=palette('pants',[((.02,.025,.045),4),((.03,.03,.035),3),((.12,.10,.07),1)],.8)
    shirt=palette('shirt',[((.0,.17,.075),5),((.55,.012,.02),3),((.62,.62,.6),2),((.02,.05,.2),1.4),((.03,.03,.035),1.4),((.6,.33,.03),.7),((.02,.28,.13),2)],.75)
    for i,p in enumerate(['sit','sit','cheer','clap','sit','cheer','stand']):person(C,f'p{i}',[skin,shirt,pants,hair],p,i)
# ---------- field: mown stripes, 30-yard circle, pitch, creases
def field(P,C,rope=5):
    m=mat('grass',(.05,.16,.03),1.);m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12;N,L=m.node_tree.nodes,m.node_tree.links;b=N['Principled BSDF'];g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0])
    def M(op,a,b_=None,c=None):
        x=N.new('ShaderNodeMath');x.operation=op
        for i,v in enumerate((a,b_,c)):
            if v is None:continue
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            else:L.new(v,x.inputs[i])
        return x.outputs[0]
    ringmow=M('SQRT',M('ADD',M('POWER',s.outputs[0],2.),M('POWER',M('MULTIPLY',s.outputs[1],.86),2.)))
    st=M('MULTIPLY_ADD',M('TANH',M('MULTIPLY',M('SINE',M('MULTIPLY',ringmow,math.pi/4.6)),6.)),.5,.5)
    n1=N.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=.07;n1.inputs['Detail'].default_value=6;n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=9;n2.inputs['Detail'].default_value=5
    for n in(n1,n2):L.new(g.outputs['Position'],n.inputs['Vector'])
    f=M('ADD',M('MULTIPLY',st,.42),M('ADD',M('MULTIPLY',M('SUBTRACT',n1.outputs[0],.5),.9),M('MULTIPLY',M('SUBTRACT',n2.outputs[0],.5),.8)))
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].color=(.026,.082,.006,1);e[1].color=(.085,.180,.013,1);L.new(M('ADD',f,.25),r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color']);bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.05;bp.inputs['Strength'].default_value=.7;L.new(n2.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    u=np.arange(360)/360;p=P.at(u,np.zeros(360))[0];o=mesh('grass',np.c_[p,np.zeros(360)],[list(range(359,-1,-1))[::-1]],m,C)
    dirt=mat('pitch',(.42,.31,.19),.9,noise=.16,scale=2.2,bump=.3);worn=mat('worn',(.17,.19,.07),.9,noise=.3,scale=.8);w=mat('line',(.85,.85,.82),.7)
    q=B()
    def rect(x0,y0,x1,y1,z,mm):q.add([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],mm)
    for k in range(-4,5):
        if k:rect(k*3.15-1.5,-11.8,k*3.15+1.5,11.8,.008,2 if k%2 else 0)
    rect(-1.55,-12.2,1.55,12.2,.014,0)
    for s_ in(-1,1):
        y=s_*10.06;rect(-1.32,y-.025,1.32,y+.025,.02,1);yy=s_*8.84;rect(-1.83,yy-.025,1.83,yy+.025,.02,1)
        for x in(-1.32,1.32):rect(x-.025,min(yy,s_*11.3),x+.025,max(yy,s_*11.3),.02,1)
        for x in(-.114,0,.114):q.tube((x,y,0),(x,y,.71),.019,1,8)
    t=np.linspace(0,2*np.pi,241);arc=[]
    for i in range(240):
        a=[(27.4*math.cos(x),8.84*0+27.4*math.sin(x)+(10.06 if math.sin(x)>0 else -10.06)) for x in(t[i],t[i+1])]
        if i%3==0:continue
        d=np.array(a[1])-a[0];d/=np.linalg.norm(d)+1e-9;nn=np.array([-d[1],d[0]])*.05;q.add([(*(np.array(a[0])-nn),.012),(*(np.array(a[1])-nn),.012),(*(np.array(a[1])+nn),.012),(*(np.array(a[0])+nn),.012)],[(0,1,2,3)],1)
    q.make('pitch',[dirt,w,worn],C)
    v=np.arange(361)/360;sweep(P,v,[(-rope-.09,.0),(-rope-.07,.12),(-rope,.17),(-rope+.07,.12),(-rope+.09,0)],'rope',mat('rope',(.8,.8,.78),.6),C,smooth=True)
# ---------- terrace of rows; returns row objects, seat positions, section outlines
def tier(P,name,u0,u1,nsec,d0,z0,rows,dep,rise,mats,C,portal=None,aisle=1.15,pitch=.50):
    """mats: concrete, nosing. nsec sections between u0 and u1, aisle on every section line"""
    U=np.linspace(u0,u1,nsec+1);out=[];seats=[[] for _ in range(nsec)];Lm=P.len(d0+rows*dep/2);hp=1.25/Lm
    u=np.unique(np.round(np.r_[np.concatenate([np.linspace(U[i],U[i+1],9) for i in range(nsec)]),np.concatenate([[x-hp,x+hp] for x in U[1:-1]]) if portal else []],8))
    isp=np.zeros(len(u)-1,bool)
    if portal:
        mid=(u[:-1]+u[1:])/2
        for x in U[1:-1][::portal[2]]:isp|=abs(mid-x)<hp
    for r in range(rows):
        d=d0+r*dep;z=z0+r*rise;gone=portal and portal[0]<=r<portal[1]
        o=sweep(P,u,[(d,z-rise if r else z-1.0),(d,z-.02),(d-.03,z-.02),(d-.03,z),(d+.05,z),(d+dep,z)],f'{name}_{r}',mats,C,mi=[0,1,1,1,0],skip=(lambda i,j:isp[i]) if gone else None);b=B()
        for i,x in enumerate(U):   # half steps in the aisles
            if gone and portal and 0<i<nsec and (i-1)%portal[2]==0:continue
            p,n=P.at(np.array([x]),np.array([d+dep-.21]));n=n[0];t=np.array([-n[1],n[0]]);b.box((*p[0],z+rise/4),(aisle/2-.06,.21,rise/4),[[*t,0],[*n,0],[0,0,1]],1)
        if b.n:s=b.make(f'{name}_st{r}',mats,C);s.parent=o
        out.append((o,r,z))
        for i in range(nsec):
            L=(U[i+1]-U[i])*P.len(d+dep*.6);n=int((L-aisle)/pitch);us=(U[i]+U[i+1])/2+(np.arange(n)-(n-1)/2)*pitch/P.len(d+dep*.6)
            if gone:
                for x in U[1:-1][::portal[2]]:us=us[abs(us-x)>hp*1.25]
            p,nn=P.at(us,np.full(len(us),d+dep*.62));seats[i].append(np.c_[p,np.full(len(us),z),np.arctan2(nn[:,1],nn[:,0])-np.pi/2,np.full(len(us),r)])
    if portal:   # tunnels
        b=B();r0,r1,_=portal
        for x in U[1:-1][::portal[2]]:
            z=z0+(r0-1)*rise;p,n=P.at(np.array([x]),np.array([d0+r0*dep]));n=n[0];t=np.array([-n[1],n[0]]);A=[[*t,0],[*n,0],[0,0,1]];D=(r1-r0)*dep;h=(r1-r0)*rise+rise;c=p[0]
            for s_ in(-1,1):b.box((*(c+t*s_*1.3+n*D/2),z+h/2+.45),(.09,D/2,h/2+.45),A,0)
            b.box((*(c+n*(D+.1)),z+h+.55),(1.39,.12,.55),A,0);b.box((*(c+n*(D/2+2)),z-.05),(1.3,D/2+2,.05),A,0);b.box((*(c+n*(D+3.5)),z+h/2),(1.3,.05,h/2),A,1);b.box((*(c+n*(D+1.5)),z+h-.05),(.5,.12,.03),A,2)
        PORT=b.make(name+'_portals',[mats[0],mat('tun',(.35,.33,.3),.8),mat('tunl',emit=(1,.82,.6),es=25)],C)
    return out,[np.concatenate(s) for s in seats],PORT
def haze(col=(.105,.140,.215),dist=2300,gain=1.):
    # evening haze: everything fades to sky colour with distance, for the camera only
    for m in bpy.data.materials:
        m.cycles.emission_sampling='NONE'
        if not m.node_tree or m.name in('beam',):continue
        N,L=m.node_tree.nodes,m.node_tree.links;o=[n for n in N if n.type=='OUTPUT_MATERIAL'][0];l=o.inputs[0].links
        if not l:continue
        src=l[0].from_socket;d=N.new('ShaderNodeCameraData');p=N.new('ShaderNodeLightPath');q0=N.new('ShaderNodeMath');q0.operation='DIVIDE';q0.inputs[1].default_value=dist;L.new(d.outputs['View Distance'],q0.inputs[0]);q1=N.new('ShaderNodeMath');q1.operation='POWER';q1.inputs[1].default_value=1.7;L.new(q0.outputs[0],q1.inputs[0]);q=N.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=-1;L.new(q1.outputs[0],q.inputs[0]);x=N.new('ShaderNodeMath');x.operation='EXPONENT';L.new(q.outputs[0],x.inputs[0]);y=N.new('ShaderNodeMath');y.operation='SUBTRACT';y.inputs[0].default_value=1;L.new(x.outputs[0],y.inputs[1]);z=N.new('ShaderNodeMath');z.operation='MULTIPLY';L.new(y.outputs[0],z.inputs[0]);L.new(p.outputs['Is Camera Ray'],z.inputs[1])
        e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=gain;mx=N.new('ShaderNodeMixShader');L.new(z.outputs[0],mx.inputs[0]);L.new(src,mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0])
def camera(loc,look,lens=35,roll=0):
    S=bpy.context.scene;c=S.camera
    if c is None:c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(c);S.camera=c;c.data.clip_end=5000;c.data.clip_start=.05
    c.location=loc;c.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;c.data.sensor_fit='VERTICAL';c.data.sensor_height=36;return c
def render(path,w,h,spp,exp=0):
    S=bpy.context.scene;r=S.render;r.engine='CYCLES';c=S.cycles;c.samples=spp;c.use_adaptive_sampling=False;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST';c.transparent_max_bounces=6;c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False;c.use_light_tree=False;r.resolution_x,r.resolution_y=w,h;r.resolution_percentage=100;r.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=exp;r.filepath=path;bpy.ops.render.render(write_still=True)
