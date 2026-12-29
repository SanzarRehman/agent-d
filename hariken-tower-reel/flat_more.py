stone=mat('stone',rough=.25,tex='marble.png',scale=.5);stone2=mat('stone2',rough=.32,tex='marble.png',scale=.42,rot=1.2);tile=mat('tile',(.60,.55,.48),.35,noise=(3,.05,.002));grey=mat('grey',(.13,.15,.17),.95,noise=(300,.3,.002),sheen=.5);cream=mat('cream',(.74,.69,.61),.95,noise=(260,.35,.003),sheen=.4);white=mat('whitec',(.86,.85,.82),.18,coat=.6);navy=mat('navy',(.035,.05,.065),.42);leaf=mat('leafi',(.035,.10,.03),.5);soil=mat('soil',(.03,.02,.015),1);mirror=mat('mirror',(.92,.92,.92),.02,metal=1);deck=mat('deck',(.23,.15,.09),.6,noise=(9,.2,.004));capm=mat('capm',(.02,.026,.035),.7);scr=mat('scr',(.004,.004,.006),.08);steel=mat('steel',(.5,.5,.5),.25,metal=1)
def arc(x,y,ri,ro,a0,a1,z0,z1,m,bev=.03,n=40,sc=1.):
    bm=bmesh.new();Rg=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n;c_,s_=math.cos(a),math.sin(a);Rg.append([bm.verts.new((x+q*c_,y+q*s_*sc,z)) for q,z in((ri,z0),(ro,z0),(ro,z1),(ri,z1))])
    for a,c in zip(Rg,Rg[1:]):
        for k in range(4):bm.faces.new((a[k],c[k],c[(k+1)%4],a[(k+1)%4]))
    bm.faces.new(Rg[0]);bm.faces.new(Rg[-1][::-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);o=obj('arc',bm,m,True)
    if bev:b_=o.modifiers.new('b','BEVEL');b_.width=bev;b_.segments=5;b_.limit_method='ANGLE';b_.angle_limit=.9
    return o
def plant(x,y,z,h,n,sd,spread=.55,lw=.026):
    q=random.Random(sd);bm=bmesh.new()
    for i in range(int(n*2.2)):
        a=q.uniform(0,6.283);b_=q.uniform(.25,1);L_=q.uniform(.22,.42)*h;p0=Vector((x+math.cos(a)*spread*b_*.35*h,y+math.sin(a)*spread*b_*.35*h,z+h*q.uniform(.35,1)*(1-.25*b_)));d_=Vector((math.cos(a),math.sin(a),q.uniform(-.2,.9))).normalized();sd_=d_.cross(Vector((0,0,1))).normalized();P_=[]
        for t in range(6):
            u_=t/5;c_=p0+d_*L_*u_-Vector((0,0,L_*.55*u_*u_));w_=lw*h*math.sin(math.pi*min(.97,u_*.9+.08));P_.append((bm.verts.new(c_-sd_*w_+Vector((0,0,w_*.3))),bm.verts.new(c_),bm.verts.new(c_+sd_*w_+Vector((0,0,w_*.3)))))
        for a_,c_ in zip(P_,P_[1:]):bm.faces.new((a_[0],c_[0],c_[1],a_[1]));bm.faces.new((a_[1],c_[1],c_[2],a_[2]))
    obj('plant',bm,leaf,True)
    for i in range(5):cyl(x+q.uniform(-.03,.03),y+q.uniform(-.03,.03),z,z+h*.75,.008,clay)
def pot(x,y,rr,h,m):lathe(x,y,0,[(0,0),(rr*.8,0),(rr,h*.5),(rr*.95,h),(rr*.86,h),(rr*.86,h*.9),(0,h*.9)],m)
def spot(x,y,p,z=Z+.09,sz=1.35):
    cyl(x,y,z+.01,z+.03,.038,bpy.data.materials['dl']);l=bpy.data.lights.new('sp','SPOT');l.energy=p;l.spot_size=sz;l.spot_blend=.8;l.color=WARM2;l.shadow_soft_size=.04;o=bpy.data.objects.new('sp',l);o.location=(x,y,z);C.objects.link(o)
def frame_art(x,y,z,w,h,ax_,sg,tx=art):   # flat picture on a wall
    n=.03
    if ax_=='y':box((x-w/2-.02,min(y,y+sg*n),z-h/2-.02),(x+w/2+.02,max(y,y+sg*n),z+h/2+.02),oak);pp=[(x-w/2*-sg*-1,y+sg*(n+.002),z-h/2),(x+w/2*-sg*-1,y+sg*(n+.002),z-h/2),(x+w/2*-sg*-1,y+sg*(n+.002),z+h/2),(x-w/2*-sg*-1,y+sg*(n+.002),z+h/2)]
    else:box((min(x,x+sg*n),y-w/2-.02,z-h/2-.02),(max(x,x+sg*n),y+w/2+.02,z+h/2+.02),oak);pp=[(x+sg*(n+.002),y-sg*-w/2*-1,z-h/2),(x+sg*(n+.002),y+sg*-w/2*-1,z-h/2),(x+sg*(n+.002),y+sg*-w/2*-1,z+h/2),(x+sg*(n+.002),y-sg*-w/2*-1,z+h/2)]
    bm=bmesh.new();u=bm.loops.layers.uv.verify();f=bm.faces.new([bm.verts.new(p) for p in pp])
    for l,c_ in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):l[u].uv=c_
    obj('art',bm,tx)
def coved(x0,x1,y0,y1,b,p):
    for a,c_ in(((x0,y0,zc),(x1,y0+b-.02,zc+.05)),((x0,y1-b+.02,zc),(x1,y1,zc+.05)),((x0,y0+b-.02,zc),(x0+b-.02,y1-b+.02,zc+.05)),((x1-b+.02,y0+b-.02,zc),(x1,y1-b+.02,zc+.05)),((x0+b-.02,y0+b-.02,zc),(x1-b+.02,y0+b,zc+.10)),((x0+b-.02,y1-b,zc),(x1-b+.02,y1-b+.02,zc+.10)),((x0+b-.02,y0+b,zc),(x0+b,y1-b,zc+.10)),((x1-b,y0+b,zc),(x1-b+.02,y1-b,zc+.10))):box(a,c_,ceil,.003,1)
    box((x0,y0,Z+.12),(x1,y1,Z+.3),ceil);w_,h_=x1-x0-2*b,y1-y0-2*b
    area(((x0+x1)/2,y0+b-.10,zc+.07),(P,0,0),w_,.05,p*w_/3.3,WARM);area(((x0+x1)/2,y1-b+.10,zc+.07),(P,0,0),w_,.05,p*w_/3.3,WARM);area((x0+b-.10,(y0+y1)/2,zc+.07),(P,0,P/2),h_,.05,p*h_/3.7,WARM);area((x1-b+.10,(y0+y1)/2,zc+.07),(P,0,P/2),h_,.05,p*h_/3.7,WARM)
LX,LY0,LY1=7.8,-6.6,-.15
# --- shell of living, dining, kitchen
box((0,LY0,-.1),(LX,LY1+.15,0),floor,s=.55);box((X,0,-.1),(LX,3.6,0),tile)
WL=[((0,LY0-.15,0),(LX+.15,LY0,3)),((LX,LY0,0),(LX+.15,3.75,3)),((X+.15,-.15,0),(LX,0,3)),((X+.15,3.6,0),(LX,3.75,3)),((-.2,LY1-.55,0),(0,LY1+.15,3)),((-.2,LY0-.15,0),(0,LY0+.55,3)),((-.2,LY0+.55,2.62),(0,LY1-.55,3))]
for a_,c_ in WL:box(a_,c_,wall)
for a_,c_ in WL+W2+[((0,Y,0),(X+.15,Y+.15,3)),((-.2,0,0),(0,Y+.15,3))]:box((a_[0],a_[1],3.0),(c_[0],c_[1],3.012),capm,name='cap')
coved(0,LX,LY0,LY1,.6,17)
wy0b,wy1b=LY0+.55,LY1-.55
for k in range(5):
    y=wy0b+(wy1b-wy0b-.045)*k/4
    if k!=2:box((-.13,y,0),(-.07,y+.045,2.62),black,.003,1)
for z in(0,2.575):box((-.13,wy0b,z),(-.07,wy1b,z+.045),black,.003,1)
area((-.4,(wy0b+wy1b)/2,1.4),(0,-P/2,0),2.5,5.2,20,(.34,.48,1))
# door linings
for a_,c_ in(((3.25,-.17,0),(3.29,.02,2.3)),((4.16,-.17,0),(4.2,.02,2.3)),((3.25,-.17,2.26),(4.2,.02,2.3)),((X-.02,.45,0),(X+.17,.49,2.3)),((X-.02,1.36,0),(X+.17,1.4,2.3)),((X-.02,.45,2.26),(X+.17,1.4,2.3))):box(a_,c_,oak,.003,2)
# north wall of living: slatted oak panel, tv, floating console
box((.75,-.18,0),(3.1,-.151,zc),dk);x=.75
while x<3.08:box((x,-.212,0),(x+.034,-.178,zc),oak,.003,2,s=.5);x+=.052
box((1.15,-.26,1.0),(2.75,-.215,1.9),scr,.006,2);box((.85,-.62,.32),(3.0,-.22,.56),oak,.01,3,swap=True);area((1.92,-.40,.30),(0,0,0),2.0,.05,5,WARM)
lathe(1.05,-.42,.56,[(0,0),(.06,0),(.09,.07),(.07,.17),(.03,.22),(.035,.25),(.02,.24)],cer);box((2.45,-.5,.56),(2.75,-.3,.59),paper,.003,2);box((2.48,-.49,.59),(2.72,-.31,.615),teal,.003,2)
# lounge
box((.75,-5.3,0),(3.65,-1.15,.024),rug,.008,2)
def sofa(x0,x1,y0,y1,m):   # back along low-y side
    box((x0,y0,.08),(x1,y1,.26),m,.04,5);n=3;w_=(x1-x0-.36)/n
    for i in range(n):box((x0+.18+i*w_+.006,y0+.24,.25),(x0+.18+(i+1)*w_-.006,y1-.01,.46),m,.055,6);box((x0+.18+i*w_+.008,y0+.12,.44),(x0+.18+(i+1)*w_-.008,y0+.36,.82),m,.075,6)
    box((x0,y0,.1),(x0+.18,y1,.60),m,.06,6);box((x1-.18,y0,.1),(x1,y1,.60),m,.06,6);box((x0,y0,.1),(x1,y0+.16,.70),m,.06,6)
sofa(.95,3.45,-5.35,-4.4,cream)
for x,m_,sd in((1.33,teal,41),(1.62,clay,42),(3.05,teal,43)):pillow(x,-4.86,.66,.46,.42,.16,-1.05,m_,sd,.1)
def barrel(x,y,a):
    cyl(x,y,.0,.06,.24,dk);cyl(x,y,.08,.30,.36,grey);lathe(x,y,.30,[(0,.13),(.26,.13),(.31,.10),(.32,.04),(.31,0)],grey);arc(x,y,.31,.42,a+.75,a+6.283-.75,.10,.74,grey,.05)
barrel(1.35,-2.05,-1.35);barrel(2.75,-1.95,-1.95)
lathe(2.0,-3.35,0,[(0,0),(.20,0),(.17,.05),(.15,.28),(.46,.30),(.47,.32),(.46,.335),(0,.335)],stone2);lathe(2.62,-3.05,0,[(0,0),(.16,0),(.14,.05),(.12,.36),(.30,.38),(.31,.40),(.30,.415),(0,.415)],oak)
box((1.86,-3.5,.335),(2.12,-3.3,.36),paper,.003,2);box((1.88,-3.48,.36),(2.1,-3.32,.38),clay,.003,2);lathe(2.62,-3.05,.415,[(0,0),(.05,0),(.075,.05),(.05,.11),(.03,.12),(.02,.10)],cer)
cyl(.55,-5.85,0,.02,.15,brass);cyl(.55,-5.85,.02,1.42,.009,brass);sphere(.55,-5.85,1.55,.15,glow)
pot(.5,-.75,.20,.42,cer);plant(.5,-.75,.38,1.35,46,5)
frame_art(2.2,LY0,1.65,1.0,1.25,'y',1)
# dining
tx0,tx1,ty0,ty1=4.55,5.45,-4.55,-2.15
box((tx0,ty0,.715),(tx1,ty1,.755),oak,.012,4,swap=True)
for y in(ty0+.45,ty1-.45):box((tx0+.18,y-.04,0),(tx1-.18,y+.04,.715),black,.01,3)
def chair(x,y,a,m):
    for dx,dy in((-.17,-.17),(.17,-.17),(-.17,.17),(.17,.17)):cyl(x+dx,y+dy,0,.43,.011,black,.013)
    box((x-.225,y-.225,.42),(x+.225,y+.225,.50),m,.036,5);arc(x,y,.215,.262,a-1.2,a+1.2,.50,.80,m,.02)
for y in(-4.05,-3.35,-2.65):chair(tx0-.18,y,math.pi,grey);chair(tx1+.18,y,0,grey)
for y in(-4.05,-3.35,-2.65):
    for x in(tx0+.2,tx1-.2):lathe(x,y,.755,[(0,.004),(.08,.004),(.125,.016),(.128,.02),(.08,.010),(0,.010)],cer);lathe(x,y,.765,[(0,.002),(.05,.002),(.075,.022),(.078,.026),(.045,.010),(0,.010)],white)
def branches(x,y,z,n,sd,hh=(.3,.55)):
    q_=random.Random(sd)
    for k in range(n):
        a=q_.uniform(0,6.283);sp_=q_.uniform(.08,.26);h_=q_.uniform(*hh);cu=bpy.data.curves.new('br','CURVE');cu.dimensions='3D';cu.bevel_depth=.0025;q=cu.splines.new('BEZIER');q.bezier_points.add(1);p0,p1=q.bezier_points;p0.co=(x,y,z);p1.co=(x+math.cos(a)*sp_,y+math.sin(a)*sp_,z+h_);p0.handle_right=(x,y,z+h_*.6);p0.handle_left=p0.co;p1.handle_left=p1.co-Vector((math.cos(a)*.05,math.sin(a)*.05,.1));p1.handle_right=p1.co;o=bpy.data.objects.new('br',cu);C.objects.link(o);cu.materials.append(clay)
        for t in range(11):
            w=.4+t*.06;c_=p0.co.lerp(p1.co,w)+Vector((q_.uniform(-.025,.025),q_.uniform(-.025,.025),(1-w)*w*.2));sphere(c_.x,c_.y,c_.z,q_.uniform(.007,.014),linen)
vz=[(0,0),(.06,0),(.09,.07),(.08,.17),(.035,.24),(.03,.29),(.04,.31),(.03,.30),(.02,.25)]
lathe(5.0,-3.35,.755,vz,cer);branches(5.0,-3.35,1.02,9,3)
box((4.985,-4.3,1.93),(5.015,-2.4,1.955),brass)
for y in(-4.0,-3.35,-2.7):cyl(5.0,y,1.955,Z+.12,.003,black);sphere(5.0,y,1.84,.10,glow)
# kitchen along the far wall
kx=LX
for a_,c_ in(((kx-.62,-6.55,.0),(kx,-5.35,zc)),((kx-.62,-1.75,0),(kx,-.17,zc))):
    n=2 if c_[1]<-5 else 3;w_=(c_[1]-a_[1])/n
    for i in range(n):box((a_[0],a_[1]+i*w_+.002,.08),(c_[0],a_[1]+(i+1)*w_-.002,c_[2]),navy,.004,2);box((a_[0]-.012,a_[1]+(i+1)*w_-.05,.9),(a_[0]-.002,a_[1]+(i+1)*w_-.035,1.7),brass)
    box((a_[0]+.04,a_[1],0),c_[:2]+(.08,),dk)
box((kx-.6,-5.35,.08),(kx,-1.75,.86),navy,.004,2);box((kx-.56,-5.35,0),(kx,-1.75,.08),dk);box((kx-.64,-5.35,.86),(kx,-1.75,.90),stone,.004,2)
for i in range(5):box((kx-.605,-5.35+i*.72+.71,.1),(kx-.598,-5.35+i*.72+.72,.85),black)
box((kx-.02,-5.35,.90),(kx-.002,-1.75,1.62),stone);box((kx-.36,-5.35,1.62),(kx,-1.75,1.66),oak,.004,2);box((kx-.36,-5.35,2.12),(kx,-1.75,zc),oak,.004,2,swap=True);area((kx-.2,-3.55,1.615),(0,0,0),3.4,.05,14,WARM);area((kx-.2,-3.55,2.115),(0,0,0),3.4,.05,7,WARM)
q_=random.Random(7);y=-5.15
while y<-1.95:
    h_=q_.uniform(.09,.24);rr=q_.uniform(.035,.07);[lambda:lathe(kx-.17,y,1.66,[(0,0),(rr,0),(rr*1.15,h_*.4),(rr*.8,h_*.8),(rr*.45,h_),(rr*.35,h_*.95)],q_.choice([cer,teal,clay,white])),lambda:cyl(kx-.17,y,1.66,1.66+h_*.7,rr*.9,q_.choice([white,cer,oak]))][q_.randrange(2)]();y+=q_.uniform(.17,.42)
cyl(kx-.13,-3.6,.90,1.24,.013,steel);arc_=arc(0,0,.10,.124,0,math.pi,-.012,.012,steel,0);arc_.rotation_euler=(math.pi/2,0,0);arc_.location=(kx-.242,-3.6,1.24);cyl(kx-.355,-3.6,1.17,1.24,.012,steel)
box((kx-.52,-4.9,.90),(kx-.08,-4.3,.906),scr,.002,1);lathe(kx-.3,-2.3,.9,vz,teal);cyl(kx-.25,-2.6,.90,.915,.16,oak)
# island
box((6.12,-4.75,0),(6.74,-2.05,.86),navy,.004,2);box((6.02,-4.82,.86),(6.80,-1.98,.92),stone,.006,3);box((6.02,-4.82,0),(6.80,-4.76,.86),stone);box((6.02,-2.04,0),(6.80,-1.98,.86),stone)
lathe(6.42,-2.7,.92,[(0,.01),(.10,.01),(.17,.07),(.18,.075),(.16,.06),(.09,.02),(0,.02)],oak)
for i,(dx,dy) in enumerate(((0,0),(.08,.02),(-.05,.07),(-.04,-.07),(.02,.0))):sphere(6.42+dx,-2.7+dy,.985+(.05 if i==4 else 0),.042,clay)
box((3.0,LY0,.0),(3.02,LY0+.01,.01),dk)
for x,y in((1.4,-1.7),(1.4,-5.0),(3.3,-3.3),(3.7,-1.2),(3.7,-5.4),(6.4,-1.3),(6.4,-3.4),(6.4,-5.6)):spot(x,y,46)
# --- bathroom
bx0,bx1,by0,by1=X+.15,LX,0,3.6
box((bx1-.012,by0,0),(bx1-.001,by1,3),stone2,s=.45);box((bx0,by1-.012,0),(bx1,by1-.001,3),stone,s=.45);box((bx0,by0+.001,0),(bx1,by0+.012,3),stone2,s=.45)
coved(bx0,bx1,by0,by1,.42,9)
def tub(x,y,a,b,h):
    bm=bmesh.new();n=72;Rg=[]
    def ring(sa,sb,z):
        o_=[]
        for i in range(n):t=6.28318*i/n;c_,s_=math.cos(t),math.sin(t);e_=2/2.5;zz=z+(.075*abs(s_)**3 if z>h*.8 else 0);o_.append(bm.verts.new((x+sa*math.copysign(abs(c_)**e_,c_),y+sb*math.copysign(abs(s_)**e_,s_),zz)))
        Rg.append(o_)
    for u_,z in((.70,0),(.78,.02),(.86,h*.35),(.95,h*.75),(1,h*.97),(.995,h),(.965,h),(.955,h*.96),(.90,h*.7),(.80,h*.4),(.64,h*.26),(.3,h*.23)):ring(a*u_,b*u_+(b-a)*.0,z)
    for p_,q in zip(Rg,Rg[1:]):
        for i in range(n):bm.faces.new((p_[i],p_[(i+1)%n],q[(i+1)%n],q[i]))
    bm.faces.new(Rg[-1]);return obj('tub',bm,white,True)
tub(6.95,2.15,.42,.88,.56)
cyl(6.35,2.9,0,.95,.014,brass);ar=arc(0,0,.10,.126,0,math.pi/2*1.1,-.012,.012,brass,0);ar.rotation_euler=(math.pi/2,0,0);ar.location=(6.45,2.9,.95) ;ar.scale=(-1,1,1);cyl(6.35,2.9,0,.012,.06,brass)
# niche + ledge behind tub
box((7.45,1.05,.0),(bx1-.012,3.25,.70),navy,.006,2);box((7.43,1.03,.70),(bx1-.012,3.27,.73),stone,.004,2)
for y,h_,rr,m_ in((1.35,.24,.05,navy),(1.52,.15,.045,cer),(2.75,.09,.035,linen),(2.87,.13,.035,linen),(3.0,.07,.035,linen)):cyl(7.6,y,.73,.73+h_,rr,m_)
box((bx1-.05,1.25,1.15),(bx1-.012,3.05,2.05),black,.004,2);box((bx1-.056,1.28,1.18),(bx1-.049,3.02,2.02),mirror);area((bx1-.03,2.15,2.09),(P,.5,0),.04,1.8,6,WARM);area((bx1-.03,2.15,1.12),(0,-.4,0),.04,1.8,4,WARM)
# vanity on the north wall
vx0,vx1=4.75,6.05;vy=by1-.012
box((vx0,vy-.48,.34),(vx1,vy,.80),dk,.003,1);x=vx0
while x<vx1-.02:box((x,vy-.505,.34),(x+.030,vy-.478,.80),oak,.003,2,s=.5);x+=.0435
box((vx0-.02,vy-.52,.80),(vx1+.02,vy,.85),stone2,.005,3);lathe(5.4,vy-.27,.85,[(0,.012),(.14,.012),(.20,.10),(.205,.125),(.197,.128),(.185,.10),(.12,.03),(0,.025)],white);cyl(5.4,vy-.05,1.12,1.135,.02,brass);box((5.39,vy-.22,1.12),(5.41,vy-.02,1.14),brass,.004,2)
o=cyl(0,0,-.012,.012,.45,mirror);o.rotation_euler=(P/2,0,0);o.location=(5.4,vy-.05,1.62);o=cyl(0,0,-.01,.01,.462,brass);o.rotation_euler=(P/2,0,0);o.location=(5.4,vy-.036,1.62)
ring=arc(0,0,.40,.43,0,6.283,-.004,.004,mat('halo',emit=WARM2,es=11),0);ring.rotation_euler=(P/2,0,0);ring.location=(5.4,vy-.018,1.62)
for i,m_ in enumerate((linen,cream,linen)):box((4.82,vy-.42,.852+i*.055),(5.10,vy-.14,.90+i*.055),m_,.022,5)
lathe(5.85,vy-.22,.85,vz,cer);branches(5.85,vy-.22,1.11,6,9,(.2,.38));area((5.4,vy-.25,.33),(0,0,0),1.2,.05,3,WARM)
cyl(6.05,1.25,0,.40,.17,oak);box((5.93,1.13,.40),(6.17,1.37,.46),linen,.025,5);box((4.95,.55,0),(6.15,1.15,.02),cream,.008,2)
pot(7.35,.5,.17,.38,cer);plant(7.35,.5,.34,1.15,40,8)
for x,y in((5.4,2.5),(6.95,1.4),(6.95,2.8),(5.4,1.0)):spot(x,y,24)
# --- balcony
box((-2.5,LY0,-.12),(-.2,Y,-.02),deck);y=LY0
while y<Y:box((-2.48,y,-.02),(-.2,y+.135,0),deck,.003,1);y+=.142
box((-2.5,LY0,-.30),(-2.42,Y,.05),white,.004,1);gl=mat('rglass',(.9,.96,1),0,trans=1);y=LY0
while y<Y-.1:box((-2.47,y+.01,.05),(-2.455,min(y+1.42,Y),1.05),glass);y+=1.43
box((-2.495,LY0,1.05),(-2.43,Y,1.08),black,.004,2);area((-2.3,-1,.02),(P,0,P/2),11,.03,9,WARM)
def lounge(x,y,a):
    g=bpy.data.objects.new('e',None);C.objects.link(g);b4=set(C.objects)
    for dx in(-.30,.30):
        for dy in(-.30,.32):cyl(dx,dy,0,.34,.014,black)
        box((dx-.02,-.36,.52),(dx+.02,.36,.55),oak,.006,3)
        for dy in(-.30,.32):cyl(dx,dy,.34,.52,.014,black)
    box((-.31,-.36,.27),(.31,.36,.31),oak,.006,2);box((-.28,-.33,.31),(.28,.36,.44),cream,.05,6);b_=box((-.28,-.07,-.30),(.28,.07,.30),cream,.06,6);b_.location=(0,-.36,.68);b_.rotation_euler=(.28,0,0)
    for o in set(C.objects)-b4:o.parent=g
    g.location=(x,y,0);g.rotation_euler=(0,0,a)
lounge(-1.35,-4.4,1.35);lounge(-1.4,-2.7,1.85)
lathe(-1.45,-3.55,0,[(0,0),(.15,0),(.13,.04),(.10,.40),(.24,.42),(.25,.44),(.24,.455),(0,.455)],stone2);lathe(-1.45,-3.55,.455,[(0,0),(.04,0),(.055,.04),(.04,.1),(.02,.11),(.018,.08)],clay)
sphere(-1.7,-5.6,.13,.13,glow);sphere(-1.45,-5.75,.09,.09,glow)
for y,sd in((-6.15,21),(-1.35,22),(.9,23)):pot(-.75,y,.22,.46,dk);plant(-.75,y,.42,1.3,48,sd)
box((-2.6,LY0-.15,2.86),(0,Y+.15,3.0),ceil,name='bceil')
for y in(-5.2,-2.6,.6):spot(-1.2,y,20,z=2.82)

# wide dusk backdrop, mirrored at the sides and curved round the open end of the balcony
v_=bpy.data.objects['view'];me=v_.data;bm=bmesh.new();u=bm.loops.layers.uv.verify();pts=[(-16,88),(-16,-24)]+[(-16+34*(1-math.cos(t*.13)),-24-34*math.sin(t*.13)) for t in range(1,13)];d_=0;prev=None
for i,(x,y) in enumerate(pts):
    if i:d_+=math.hypot(x-pts[i-1][0],y-pts[i-1][1])
    cur=(bm.verts.new((x,y,-11.8)),bm.verts.new((x,y,16.2)),(56-d_)/56)
    if prev:
        f=bm.faces.new((prev[0],cur[0],cur[1],prev[1]))
        for l,uv in zip(f.loops,((prev[2]+1,0),(cur[2]+1,0),(cur[2]+1,1),(prev[2]+1,1))):l[u].uv=uv
    prev=cur
bm.to_mesh(me)
for n_ in v_.data.materials[0].node_tree.nodes:
    if n_.type=='TEX_IMAGE':n_.extension='MIRROR'
