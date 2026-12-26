"""Baukasten der kleinen Welt: Figuren, Haeuser, Fahrzeuge, Natur (Blender/bpy)."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector, Euler, noise
T=Matrix.Translation
def R(x=0,y=0,z=0): return Euler((math.radians(x),math.radians(y),math.radians(z))).to_matrix().to_4x4()
def S(x,y=None,z=None):
    y=x if y is None else y; z=x if z is None else z
    return Matrix.Diagonal((x,y,z,1))
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1,)
MATS={}
def mats():
    if MATS and 'matt' in bpy.data.materials: return MATS
    for n,rough,em in (('matt',.72,0),('glow',.6,3.0)):
        m=bpy.data.materials.new(n); m.use_nodes=True
        nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
        a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'
        nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
        if em: b.inputs['Emission Color'].default_value=(1,.62,.22,1); b.inputs['Emission Strength'].default_value=em
        MATS[n]=m
    return MATS
class Bau:
    """Sammelt Grundkoerper in einem Mesh; M ist die aktuelle Lage."""
    def __init__(s): s.v=[];s.f=[];s.c=[];s.sm=[];s.g=[];s.M=Matrix()
    def at(s,m): b=Bau.__new__(Bau); b.__dict__=dict(s.__dict__); b.M=s.M@m; return b
    def _bm(s,bm,m,col,smooth,glow):
        o=len(s.v); M=s.M@m; bm.verts.ensure_lookup_table(); bm.verts.index_update()
        s.v.extend((M@v.co)[:] for v in bm.verts); c=lin(col)
        flip=M.determinant()<0
        for f in bm.faces:
            i=[o+v.index for v in f.verts]
            s.f.append(i[::-1] if flip else i); s.c.append(c); s.sm.append(smooth); s.g.append(1 if glow else 0)
        bm.free()
    def box(s,x,y,z,w,d,h,col,r=.03,rot=None,glow=False):
        """Quader, z = Unterkante"""
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
        bmesh.ops.transform(bm,matrix=S(w,d,h),verts=bm.verts)
        r=min(r,min(w,d,h)*.45)
        if r>0: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r,segments=2,profile=.5,affect='EDGES')
        s._bm(bm,T((x,y,z+h/2))@(rot or Matrix()),col,False,glow)
    def cyl(s,x,y,z,r1,r2,h,col,n=20,rot=None,glow=False,smooth=True):
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r1,radius2=max(r2,.0001),depth=h)
        e=[k for k in bm.edges if len(k.link_faces)==2 and k.calc_face_angle(0)>1.1]
        q=min(r1,h)*.12
        if e and r2>.01: bmesh.ops.bevel(bm,geom=e,offset=min(q,.04),segments=2,profile=.5,affect='EDGES')
        s._bm(bm,T((x,y,z))@(rot or Matrix())@T((0,0,h/2)),col,smooth,glow)
    def ball(s,x,y,z,rx,ry,rz,col,rot=None,glow=False,sub=3,rough=0,seed=0,boden=None):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
        if rough:
            for v in bm.verts: v.co*=1+rough*noise.noise(v.co*1.7+Vector((seed*7.1,seed*3.3,0)))
        if boden is not None:
            for v in bm.verts: v.co.z=max(v.co.z,(boden-z)/rz)
        s._bm(bm,T((x,y,z))@(rot or Matrix())@S(rx,ry,rz),col,True,glow)
    def rohr(s,p,q,r,col,n=8,r2=None):
        p,q=Vector(p),Vector(q); d=q-p
        s.cyl(*p,r,r if r2 is None else r2,d.length,col,n,rot=d.to_track_quat('Z','Y').to_matrix().to_4x4())
    def ring(s,x,y,z,R_,r,col,rot=None,n=24,k=8):
        bm=bmesh.new(); vs=[[bm.verts.new(((R_+r*math.cos(b))*math.cos(a),(R_+r*math.cos(b))*math.sin(a),r*math.sin(b))) for b in [2*math.pi*j/k for j in range(k)]] for a in [2*math.pi*i/n for i in range(n)]]
        for i in range(n):
            for j in range(k): bm.faces.new((vs[i][j],vs[(i+1)%n][j],vs[(i+1)%n][(j+1)%k],vs[i][(j+1)%k]))
        s._bm(bm,T((x,y,z))@(rot or Matrix()),col,True,False)
    def poly(s,pts,dicke,col,rot=None):
        """Flaeche in xz, in y extrudiert"""
        bm=bmesh.new(); a=[bm.verts.new((p[0],-dicke/2,p[1])) for p in pts]; f=bm.faces.new(a)
        e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,dicke,0),verts=[g for g in e['geom'] if isinstance(g,bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); s._bm(bm,rot or Matrix(),col,False,False)
    def fertig(s,name):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f)
        ms=mats(); me.materials.append(ms['matt'])
        if any(s.g): me.materials.append(ms['glow'])
        at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
        buf=[]
        for p in me.polygons: buf.extend(s.c[p.index]*p.loop_total)
        at.data.foreach_set('color',buf)
        me.polygons.foreach_set('use_smooth',s.sm); me.polygons.foreach_set('material_index',s.g)
        me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
HAUT='#f3c7a2'; BLOND='#ecca76'; STROH='#e8c98a'; HEMD='#9cc6e6'; HOSE='#33527a'; CREME='#f1e2c4'
def bobo_kopf(b):
    b.ball(0,0,0,.17,.155,.155,CREME)
    for x in(-.12,.12): b.ball(x,.01,.13,.062,.045,.062,CREME); b.ball(x,-.03,.13,.036,.02,.036,'#dcb98a')
    b.ball(0,-.13,-.035,.075,.06,.058,'#fbf3e0'); b.ball(0,-.19,-.012,.024,.018,.018,'#4a3226')
    for x in(-.062,.062): b.ball(x,-.137,.035,.018,.014,.02,'#2b1d18')
def thadeo_rumpf(b,sitzend=False):
    """blickt nach -y; Huefte bei z=.36"""
    b.ball(0,0,.42,.17,.135,.12,HOSE); b.cyl(0,0,.40,.185,.13,.36,HEMD,24)
    b.ball(0,0,.74,.13,.11,.06,HEMD)
    for z in(.5,.58,.66): b.ball(0,-.172+(z-.5)*.12,z,.012,.01,.012,'#ffffff')
    b.poly([(-.09,.74),(0,.66),(.09,.74),(.05,.78),(-.05,.78)],.05,'#c3def2',T((0,-.115,0)))
    for i in range(9):
        a=math.pi*(i/8); b.ball(.088*math.cos(a),-.055-.075*math.sin(a),.775-.03*math.sin(a),.017,.017,.017,'#d9861f')
    k=1.0
    b.ball(0,0,1.0,.245,.225,.235,HAUT)
    b.ball(0,.045,1.05,.262,.232,.235,BLOND,rough=.05)
    for i in range(7):
        x=-.165+.055*i; b.ball(x,-.185+abs(x)*.42,1.115,.042,.04,.075,BLOND,rot=R(12))
    for x in(-.235,.235): b.ball(x,0,.985,.035,.045,.055,HAUT)
    for x in(-.085,.085):
        b.ball(x,-.209,1.0,.026,.016,.034,'#33475c'); b.ball(x+.008,-.223,1.012,.009,.006,.01,'#ffffff')
        b.ball(x*1.65,-.186,.94,.04,.02,.028,'#f0a58c')
    b.ball(0,-.228,.962,.022,.022,.019,'#e9b08a')
    for i in range(7):
        a=(i-3)/3; b.ball(a*.045,-.214+abs(a)*.004,.905+a*a*.016,.011,.009,.009,'#b4574a')
    h=b.at(T((0,.025,1.165))@R(-7))
    h.cyl(0,0,0,.40,.385,.028,STROH,32); h.cyl(0,0,.02,.235,.195,.18,STROH,28); h.cyl(0,0,.025,.242,.236,.055,'#2f7fa6',28)
    r=b.at(T((0,.2,.42)))
    r.box(0,0,0,.31,.17,.31,'#e2a92f',.06); r.box(0,.09,.03,.2,.06,.14,'#c98d1c',.03)
    for x in(-.1,.1): b.rohr((x,.12,.73),(x,-.10,.74),.02,'#c98d1c'); b.rohr((x,-.10,.74),(x*1.15,-.15,.52),.02,'#c98d1c')
    bobo_kopf(b.at(T((.13,.24,.86))@R(0,8,-30)@S(.95)))
def bein(b):
    b.cyl(0,0,-.13,.072,.085,.16,HOSE,14); b.cyl(0,0,-.31,.045,.052,.2,HAUT,12)
    b.ball(0,-.03,-.325,.055,.1,.038,HAUT); b.box(0,-.03,-.362,.115,.215,.026,'#7b4a2a',.012); b.box(0,-.06,-.315,.118,.035,.026,'#a4673c',.01); b.box(0,.02,-.3,.115,.03,.024,'#a4673c',.01)
def arm(b):
    b.cyl(0,0,-.15,.052,.062,.17,HEMD,12); b.cyl(0,0,-.28,.035,.042,.15,HAUT,10); b.ball(0,-.01,-.3,.047,.05,.05,HAUT)
def thadeo_ganz(b,winkt=False,schritt=0):
    thadeo_rumpf(b)
    for x,s_ in((-.085,1),(.085,-1)): bein(b.at(T((x,0,.375))@R(s_*schritt)))
    arm(b.at(T((-.185,0,.71))@R(-schritt,18,0))); arm(b.at(T((.185,0,.71))@(R(0,-150,0) if winkt else R(schritt,-18,0))))
def mama(b,winkt=True):
    K='#e8b33c'
    for x in(-.075,.075): b.cyl(x,0,.03,.038,.05,.5,HAUT,12); b.box(x,-.035,0,.085,.2,.045,'#c0392f',.02)
    b.cyl(0,0,.38,.29,.135,.62,K,28); b.cyl(0,0,.96,.135,.165,.30,K,24); b.ball(0,0,1.26,.165,.12,.07,K); b.ring(0,0,.985,.135,.022,'#c0392f')
    b.cyl(0,0,1.26,.06,.055,.14,HAUT,12); b.ball(0,0,1.56,.205,.19,.225,HAUT)
    b.ball(0,.05,1.62,.235,.205,.215,BLOND); b.ball(0,.13,1.33,.215,.12,.33,BLOND,rough=.12)
    for x in(-.18,.18):
        for i in range(4): b.ball(x+.02*(-1)**i,.0+.02*i,1.55-.12*i,.075,.08,.09,BLOND)
    b.ball(-.07,-.13,1.725,.13,.07,.055,BLOND,rot=R(0,-22)); b.ball(.08,-.13,1.72,.12,.07,.05,BLOND,rot=R(0,24))
    for x in(-.088,.088): b.cyl(x,-.172,1.575,.083,.083,.026,'#3a2a2e',22,rot=R(90)); b.ball(x-.025,-.2,1.6,.018,.006,.012,'#b9c9d8')
    b.box(0,-.19,1.57,.05,.02,.018,'#3a2a2e',.005)
    b.ball(0,-.193,1.462,.046,.016,.02,'#c92f45'); b.ball(0,-.203,1.515,.018,.018,.016,'#e9b08a')
    def a(m): q=b.at(m); q.cyl(0,0,-.2,.04,.055,.22,K,12); q.cyl(0,0,-.42,.032,.04,.24,HAUT,10); q.ball(0,0,-.45,.042,.042,.055,HAUT)
    a(T((-.18,0,1.22))@R(0,16)); a(T((.18,0,1.22))@(R(0,-148) if winkt else R(0,-16)))
# --- Natur
def tanne(b,h=1.6,c='#3f7d63'):
    b.cyl(0,0,0,.07*h/1.6,.05,.35*h,'#7a5136',8)
    for i in range(4): t=i/4; b.cyl(0,0,h*(.18+.2*i),h*.30*(1-t*.62),h*.05*(1-t),h*.33,c,9,smooth=False,rot=R(0,0,i*23))
def laub(b,h=1.4,c='#e08a2c',seed=0):
    b.cyl(0,0,0,.075,.05,h*.5,'#7a5136',8)
    r=random.Random(seed)
    for i in range(4): b.ball(r.uniform(-.17,.17)*h,r.uniform(-.14,.14)*h,h*(.58+.12*i),h*(.29-.035*i),h*(.27-.03*i),h*(.24-.02*i),c,sub=2,rough=.35,seed=seed+i)
def zypresse(b,h=2.0): b.cyl(0,0,0,.05,.05,.2,'#7a5136',8); b.ball(0,0,h*.53,h*.13,h*.13,h*.48,'#2f6b57',rough=.18,sub=3)
def palme(b,h=1.8):
    p=Vector((0,0,0))
    for i in range(6): q=p+Vector((.035*i,0,h/6)); b.rohr(p,q,.075-.005*i,'#a77a4d',10); p=q
    for i in range(8):
        d=R(0,0,45*i)
        for j in range(5): b.at(T(p)@d).ball(.13+.15*j,0,.07+.05*j-.045*j*j,.12,.075-.008*j,.018,'#4d9a6a',rot=R(0,-14+22*j),sub=2)
    for i in range(3): b.ball(p.x+.08*math.cos(i*2.1),p.y+.08*math.sin(i*2.1),p.z-.05,.055,.055,.055,'#8b5a34',sub=2)
def busch(b,c='#6aa86f',r=.25,seed=0): b.ball(0,0,r*.5,r,r*.9,r*.75,c,rough=.3,seed=seed,sub=2)
def stein(b,r=.2,seed=0,c='#a9b4bd'): b.ball(0,0,r*.3,r,r*.8,r*.6,c,rough=.5,seed=seed,sub=1)
def wolke(b,s=1):
    for x,y,z,r in((0,0,0,.5),(.5,.05,-.06,.38),(-.5,0,-.08,.36),(.2,-.1,.24,.36),(-.22,.05,.2,.3),(.85,0,-.14,.22)): b.ball(x*s,y*s,z*s,r*s,r*s*.8,r*s*.72,'#ffffff')
def berg(b,h=2.2,seed=1,schnee=True):
    b.ball(0,0,0,h*.62,h*.55,h,'#7f94a6',rough=.28,seed=seed,sub=2,boden=0)
    if schnee: b.ball(0,0,h*.52,h*.40,h*.36,h*.52,'#ffffff',rough=.28,seed=seed+3,sub=2)
# --- Gebaeude
def fenster(b,x,y,z,w=.15,h=.21,rahmen='#ffffff',laden=None):
    b.box(x,y,z,w+.05,.03,h+.05,rahmen,.01); b.box(x,y-.015,z+.025,w,.03,h,'#ffd98a',.005,glow=True)
    if laden:
        for q in(-1,1): b.box(x+q*(w*.5+.065),y-.012,z+.01,.075,.03,h+.02,laden,.008)
def haus(b,w,d,h,c,dach='#c8593c',et=2,laden='#3f7d63',tuer='#33527a',dh=.42):
    b.box(0,0,0,w,d,h,c,.03)
    b.poly([(-w/2-.07,0),(w/2+.07,0),(0,dh)],d+.14,dach,T((0,0,h-.02)))
    n=max(2,int(w/.42)); eh=h/et
    for e in range(et):
        for i in range(n):
            x=-w/2+w*(i+.5)/n
            if e==0 and i==n//2: b.box(x,-d/2-.012,0,.2,.04,.36,tuer,.02); continue
            fenster(b,x,-d/2-.01,eh*e+eh*.36,laden=laden)
def palazzo(b,c='#d98a6c',w=1.5):
    d=.85; b.box(0,0,0,w,d,1.72,c,.03); b.box(0,0,1.7,w+.14,d+.14,.09,'#f6ead2',.02); b.box(0,0,.62,w+.05,d+.05,.05,'#f6ead2',.01); b.box(0,0,1.18,w+.05,d+.05,.045,'#f6ead2',.01)
    for i in range(5):
        x=-w/2+w*(i+.5)/5
        fenster(b,x,-d/2-.01,.76,.13,.27,'#f6ead2'); fenster(b,x,-d/2-.01,1.3,.13,.22,'#f6ead2')
        b.box(x,-d/2-.015,0,.17,.04,.42,'#7b4a3a' if i!=2 else '#33527a',.05)
def pisa(b,neig=5.5):
    b.cyl(0,0,0,.86,.84,.1,'#e9dfc9',36); q=b.at(T((0,0,.06))@R(0,neig)); W='#fbf5e6'
    q.cyl(0,0,0,.52,.52,.56,W,32)
    for i in range(12): a=i*math.tau/12; q.cyl(.525*math.cos(a),.525*math.sin(a),0,.03,.03,.5,'#fffdf6',8); 
    q.cyl(0,0,.55,.585,.585,.05,'#eadfc6',32); z=.6
    for e in range(6):
        q.cyl(0,0,z,.40,.40,.37,'#e6d6b6',28)
        for i in range(16): a=i*math.tau/16; q.cyl(.515*math.cos(a),.515*math.sin(a),z,.026,.026,.32,'#fffdf6',7)
        q.cyl(0,0,z+.31,.57,.57,.06,W,32); z+=.37
    q.cyl(0,0,z,.36,.36,.36,W,28); q.cyl(0,0,z+.34,.42,.42,.05,'#eadfc6',28)
    for i in range(8): a=i*math.tau/8+.2; q.ball(.355*math.cos(a),.355*math.sin(a),z+.17,.05,.05,.1,'#8a6f55',sub=2)
    q.cyl(0,0,z+.39,.012,.012,.42,'#8a6f55',6); q.box(.13,0,z+.62,.24,.012,.16,'#c8393c',.004)
def leuchtturm(b,h=2.6,c1='#c8393c',c2='#ffffff'):
    n=6
    for i in range(n):
        r=lambda t:.42-.17*t
        b.cyl(0,0,h*i/n,r(i/n),r((i+1)/n),h/n+.01,c1 if i%2==0 else c2,28)
    b.cyl(0,0,h,.34,.34,.05,'#33475c',28); b.cyl(0,0,h+.05,.17,.17,.28,'#ffe39a',20,glow=True); b.cyl(0,0,h+.33,.25,.02,.2,c1,24)
    for i in range(12): a=i*math.tau/12; b.cyl(.31*math.cos(a),.31*math.sin(a),h+.05,.009,.009,.13,'#33475c',5)
    b.ring(0,0,h+.18,.31,.011,'#33475c'); b.box(0,-.41,0,.2,.08,.38,'#33527a',.03)
def rad(b,x,y,z,r=.14,w=.1): b.cyl(x,y,z,r,r,w,'#2f3640',18,rot=R(90)); b.cyl(x,y-w*.0-.0,z,r*.5,r*.5,w+.02,'#e8edf0',14,rot=R(90))
def camper(b,c='#f2b632'):
    """faehrt nach +x, Breitseite zu -y"""
    b.box(0,0,.14,1.7,.78,.42,c,.12); b.box(-.03,0,.5,1.6,.74,.46,'#fff8ea',.14); b.box(0,0,.47,1.72,.80,.05,'#ffffff',.02)
    for x in(-.52,-.06,.38): b.box(x,-.365,.6,.36,.03,.24,'#8fc7e4',.05); 
    b.box(.765,0,.6,.05,.58,.26,'#8fc7e4',.03,rot=R(0,-8)); b.box(.18,-.395,.2,.40,.02,.62,'#fff3d2',.03) ; b.box(.18,-.405,.62,.28,.02,.2,'#8fc7e4',.03); b.box(.33,-.41,.45,.06,.03,.025,'#33475c',.01)
    for x in(-.52,.56):
        for y in(-.36,.36): rad(b,x,y+.05,.16,.17,.1)
    for y in(-.25,.25): b.ball(.86,y,.36,.04,.075,.075,'#fff3c4',glow=True)
    b.box(.87,0,.2,.06,.74,.08,'#ffffff',.03); b.box(-.87,0,.2,.06,.74,.08,'#ffffff',.03); b.ball(.862,0,.4,.02,.07,.07,'#ffffff')
    b.box(-.3,0,.95,.72,.5,.05,'#a4673c',.02); b.box(-.42,.05,1.0,.34,.3,.2,'#2f7fa6',.05); b.box(-.05,-.02,1.0,.26,.34,.15,'#c8593c',.05); b.cyl(.1,.2,1.03,.05,.05,.5,'#e8d3a8',10,rot=R(0,-90))
def bus(b):
    c='#d63b35'
    b.box(0,0,.13,2.0,.72,.56,c,.08); b.box(0,0,.66,2.0,.72,.07,'#fff3d2',.02); b.box(-.12,0,.7,1.76,.72,.22,c,.06); b.box(-.12,0,.9,1.66,.6,.03,'#8a5a3c',.01)
    for i in range(5): b.box(-.76+.36*i,-.355,.36,.3,.03,.24,'#8fc7e4',.03)
    b.box(.99,0,.36,.04,.6,.26,'#8fc7e4',.02); b.box(.8,-.36,.17,.22,.03,.44,'#33475c',.02)
    for i in range(4):
        for y in(-.17,.17): b.box(-.75+.36*i,y,.9,.09,.24,.24,'#2f7fa6',.03); b.box(-.66+.36*i,y,.9,.16,.24,.09,'#2f7fa6',.03)
    for x in(-.62,.62):
        for y in(-.33,.33): rad(b,x,y+.05,.15,.16,.1)
    for y in(-.24,.24): b.ball(1.0,y,.24,.03,.06,.06,'#fff3c4',glow=True)
def boot(b,c='#2f7fa6'):
    n=9; W=[0,.12,.19,.22,.22,.21,.18,.1,0]
    for i in range(n-1): x=-.55+1.1*(i+.5)/(n-1); w=(W[i]+W[i+1])/2; b.box(x,0,.02,1.12/(n-1),w*2+.02,.18,c,.02); b.box(x,0,.19,1.12/(n-1),w*2+.05,.04,'#ffffff',.01)
    b.box(-.12,0,.2,.1,.36,.03,'#a4673c',.01); b.box(.2,0,.2,.1,.36,.03,'#a4673c',.01)
def schiff(b):
    """Piratenschiff nach +x"""
    H='#8b4f2c'; n=14; L=3.0
    for i in range(n):
        t=(i+.5)/n; x=-L/2+L*t; w=.56*math.sin(math.pi*min(1,.22+.78*t*.98))**.55 if t<.97 else .1; w=.52*(1-max(0,(t-.6)/.42)**2)**.5 if t>.6 else .52-.10*(1-t/.6)
        z=.10+.22*max(0,(t-.72)/.28)**2; hh=.62+.16*max(0,(t-.7)/.3)+(.34 if t<.24 else 0)
        b.box(x,0,z,L/n+.012,w*1.55,.25,'#6f3d22',.02); b.box(x,0,z+.2,L/n+.012,w*2,hh-.2,H,.02); b.box(x,0,z+hh-.03,L/n+.014,w*2+.06,.06,'#e2a92f',.015); b.box(x,0,z+hh*.52,L/n+.014,w*2+.03,.05,'#e2a92f',.01)
    for i in range(5):
        for y in(-1,1): b.box(-.55+.36*i,y*.5,.5,.14,.05,.12,'#3b2418',.01); b.cyl(-.55+.36*i,y*.5,.56,.035,.04,.14,'#33475c',10,rot=R(90 if y<0 else -90))
    for y in(-.2,.2): b.box(-1.52,y,.72,.03,.22,.2,'#ffd98a',.02,glow=True)
    b.rohr((1.35,0,.9),(2.1,0,1.3),.045,'#5d3620'); b.ball(1.62,0,.86,.1,.09,.13,'#e2a92f'); b.rohr((1.45,0,.75),(1.72,0,.98),.07,'#e2a92f')
    for x,h,ss in((-.85,2.1,.75),(.05,2.9,1.0),(.85,2.3,.8)):
        b.cyl(x,0,.6,.055,.035,h,'#5d3620',10)
        for z,w,hh in((.95,1.15,.72),(1.72,.92,.6)):
            z*=ss*1.02; w*=ss; hh*=ss; b.rohr((x,-w/2-.08,z+.6+hh*.55),(x,w/2+.08,z+.6+hh*.55),.025,'#5d3620',6)
            bm=bmesh.new(); g=[[bm.verts.new((.05+.2*ss*math.sin(math.pi*i/6)*(.4+.6*math.cos((j-4)/4*1.2)), (-w/2+w*j/8)*(1+.12*(1-i/6)), z+.6-hh*.5+hh*1.05*i/6)) for j in range(9)] for i in range(7)]
            for i in range(6):
                for j in range(8): bm.faces.new((g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]))
            bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.02); b._bm(bm,T((x,0,0)),'#fff4dc' if ss<1 or z<1.5 else '#f2b632',True,False)
        b.box(x-.18,0,.6+h-.02,.34,.012,.2,'#d63b35',.004)
    b.cyl(.05,0,2.75,.1,.14,.14,'#8b4f2c',14)
def zelt(b,c='#e08a2c'): b.poly([(-.6,0),(.6,0),(0,.85)],1.1,c); b.poly([(-.26,0),(.26,0),(0,.62)],.03,'#5a3420',T((0,-.56,0)))
def feuer(b):
    for i in range(9): a=i*math.tau/9; b.at(T((.27*math.cos(a),.27*math.sin(a),0))).ball(0,0,.04,.08,.07,.06,'#9aa5ae',sub=1)
    for i in range(4): b.at(R(0,0,i*45+10)).cyl(-.22,0,.06,.04,.04,.44,'#6f4426',8,rot=R(0,90))
def flamme(b):
    for x,y,h,c in((0,0,.46,'#ff9c2b'),(.08,.03,.3,'#ffc246'),(-.08,-.03,.33,'#ff7a1f'),(0,-.05,.24,'#ffe08a')): b.ball(x,y,.08+h*.42,h*.26,h*.26,h*.52,c,glow=True)
def flugzeug(b):
    b.ball(0,0,0,1.0,.25,.26,'#ffffff'); b.box(.02,0,-.06,.42,2.3,.05,'#2f7fa6',.02); b.box(-.85,0,.05,.24,.8,.04,'#2f7fa6',.02); b.poly([(-1.02,.05),(-.68,.05),(-.92,.62),(-1.1,.62)],.05,'#f2b632')
    for i in range(6): b.ball(-.4+.17*i,-.235,.06,.045,.03,.05,'#8fc7e4')
    b.ball(.78,0,.12,.14,.16,.09,'#8fc7e4')
    for y in(-.55,.55): b.cyl(-.12,y,-.17,.09,.08,.36,'#f2b632',16,rot=R(0,90))
def zug(b,c='#2f7fa6'):
    def w(x,c,lok=False):
        b.box(x,0,.2,1.25,.66,.66,c,.09); b.box(x,0,.84,1.2,.56,.08,'#fff3d2',.03); b.box(x,0,.4,1.27,.68,.05,'#ffffff',.01)
        for i in range(3): b.box(x-.38+.38*i,-.325,.5,.27,.03,.24,'#ffd98a',.04,glow=True)
        for q in(-.38,.38):
            for y in(-.24,.24): rad(b,x+q,y+.05,.13,.13,.08)
    w(0,'#d63b35'); w(-1.36,'#f2b632'); b.box(1.12,0,.18,.95,.6,.3,'#33475c',.05); b.cyl(.85,0,.62,.25,.25,.86,c,24,rot=R(0,90)); b.box(.86,0,.2,.45,.66,.95,c,.06); b.box(.86,0,1.13,.58,.78,.07,'#33475c',.03); b.box(.86,-.33,.72,.25,.03,.26,'#ffd98a',.03,glow=True)
    b.cyl(1.48,0,.82,.07,.11,.32,'#33475c',16); b.ball(1.74,0,.62,.05,.09,.09,'#fff3c4',glow=True); b.ball(1.18,0,.86,.1,.1,.09,'#f2b632')
    for x in(.82,1.18,1.52):
        for y in(-.26,.26): rad(b,x,y+.05,.15,.15,.08)
    for i in range(4): b.ball(1.42-.26*i,.02*i,1.3+.16*i,.12+.045*i,.12+.04*i,.1+.035*i,'#ffffff')
def gleis(b,L=5):
    for i in range(int(L/.26)): b.box(-L/2+.13+.26*i,0,0,.1,.86,.04,'#8a5a3c',.01)
    for y in(-.26,.26): b.box(0,y,.04,L,.045,.05,'#aab6bf',.01)
def auto(b,c='#2f7fa6'):
    b.box(0,0,.14,1.5,.72,.34,c,.12); b.box(-.08,0,.45,.86,.62,.34,'#fff8ea',.13)
    for x in(-.27,.13): b.box(x,-.31,.5,.32,.03,.2,'#8fc7e4',.04)
    b.box(.36,0,.5,.04,.5,.2,'#8fc7e4',.02,rot=R(0,-14))
    for x in(-.47,.47):
        for y in(-.33,.33): rad(b,x,y+.05,.15,.16,.1)
    for y in(-.24,.24): b.ball(.74,y,.32,.04,.07,.07,'#fff3c4',glow=True)
    b.box(-.1,0,.8,.66,.5,.04,'#a4673c',.02); b.box(-.22,0,.84,.36,.4,.17,'#c8593c',.05); b.box(.1,.05,.84,.2,.32,.13,'#f2b632',.04)
