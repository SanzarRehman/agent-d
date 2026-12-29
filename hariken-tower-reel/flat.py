# full flat = bedroom from bed.py + living/dining/kitchen, bathroom, balcony (all joined by real doorways)
s=open('bed.py').read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
r("box((X,0,0),(X+.15,Y,3),wall);box((0,-.15,0),(X,0,3),wall)","""W2=[((X,0,0),(X+.15,.45,3)),((X,1.4,0),(X+.15,Y,3)),((X,.45,2.3),(X+.15,1.4,3)),((0,-.15,0),(3.25,0,3)),((4.2,-.15,0),(X+.15,0,3)),((3.25,-.15,2.3),(4.2,0,3))]
for a_,c_ in W2:box(a_,c_,wall)
""")
r("S.world=bpy.data.worlds.new('w')","exec(open('flat_more.py').read())\nS.world=bpy.data.worlds.new('w')")
r("curtain(3.35,4.35,1);curtain(.12,.85,2)","curtain(3.35,4.35,1);curtain(.12,.85,2);curtain(-1.25,-.35,3);curtain(-6.45,-5.6,4)")
s=s.replace('\n;box','\nbox')
exec(compile(s,'flat','exec'))
