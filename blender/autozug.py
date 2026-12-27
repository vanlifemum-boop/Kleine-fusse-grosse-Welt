"""Autozug ueber das Watt und die Faehre nach Roemoe. Aufruf: python3 blender/autozug.py ZIELORDNER [zug|damm|watt|marken ...]
Alle Ansichten parallel projiziert und genau von der Seite, damit die Streifen nahtlos weiterlaufen."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,math,random; from bausteine import *; from orte import *; import buehne
A=lambda b,x,y,z=0,r=0,s=1: b.at(T((x,y,z))@R(0,0,r)@S(s))
L=10.4; PPU=175; TILT=15   # Laenge des Dammstuecks (40 Schwellen), Bildpunkte je Einheit, Blick von oben
def achse(b,x,r=.17):
    for y in(-.3,.3): rad(b,x,y+.05,r,r,.09)
def lok(b,c='#d63b35'):
    b.box(0,0,.26,2.7,.78,.16,'#33475c',.04); b.box(0,0,.4,2.62,.8,.78,c,.12); b.box(0,0,.62,2.66,.82,.09,'#ffffff',.02); b.box(-.05,0,1.16,2.3,.68,.1,'#8f9aa5',.04)
    for x in(-.62,-.3,.02): b.box(x,-.405,.78,.24,.02,.26,'#a62a28',.02); [b.box(x,-.418,.82+.07*i,.2,.012,.02,'#7d1f20',0) for i in range(3)]
    b.box(.52,-.405,.8,.26,.03,.28,'#8fc7e4',.04); b.box(-1.02,-.405,.8,.24,.03,.28,'#8fc7e4',.04); b.box(.86,-.41,.46,.24,.02,.64,'#c22f2c',.03); b.box(.86,-.42,.82,.17,.02,.22,'#8fc7e4',.03)
    b.box(1.29,0,.78,.06,.62,.3,'#8fc7e4',.05,rot=R(0,-10)); b.box(1.33,0,.3,.08,.74,.12,'#33475c',.03)
    for y in(-.27,.27): b.ball(1.31,y,.54,.045,.075,.075,'#fff3c4',glow=True)
    for x in(-.35,.35): b.cyl(x,0,1.24,.11,.09,.1,'#6b7885',16)
    for x in(-.95,-.52,.52,.95): achse(b,x)
FARBEN=['#2f7fa6','#f2b632','#3f7d63','#eef3f6','#c8593c','#7fb4cf']
def wagen(b,f,oben=True):
    b.box(0,0,.27,3.5,.84,.1,'#33475c',.03); b.box(0,0,.36,3.5,.86,.05,'#dfe6eb',.01); b.box(0,-.43,.29,3.4,.02,.06,'#f2b632',.005)
    for x in(-1.35,-.95,.95,1.35): achse(b,x,.14)
    for i,x in enumerate((-.86,.86)): auto(A(b,x,0,.38,0,.92),FARBEN[f[i]])
    if oben:
        for x in(-1.7,0,1.7):
            for y in(-.41,.41): b.box(x,y,.4,.07,.05,1.02,'#e9eef2',.015)
        for x in(-1.7,1.7): b.rohr((x,-.41,.44),(x*.62,-.41,1.38),.022,'#e9eef2',6)
        b.box(0,0,1.4,3.52,.88,.08,'#e9eef2',.02); b.box(0,-.445,1.405,3.5,.012,.07,'#d63b35',0)
        for i,x in enumerate((-.86,.86)): auto(A(b,x,0,1.46,0,.92),FARBEN[f[i+2]])
        for y in(-.42,.42):
            b.rohr((-1.74,y,1.68),(1.74,y,1.68),.016,'#ffffff',6)
            for i in range(8): b.rohr((-1.72+.4914*i,y,1.47),(-1.72+.4914*i,y,1.68),.013,'#ffffff',6)
def flach(b):
    b.box(0,0,.27,3.5,.84,.1,'#33475c',.03); b.box(0,0,.36,3.5,.86,.05,'#dfe6eb',.01); b.box(0,-.43,.29,3.4,.02,.06,'#f2b632',.005)
    for x in(-1.35,-.95,.95,1.35): achse(b,x,.14)
    camper(A(b,-.75,0,.4,0,.95),'#3f9ec2'); auto(A(b,.98,0,.38,0,.92),'#d9705a')
def kupplung(b,x): b.box(x,0,.3,.28,.12,.06,'#33475c',.01)
def zug_ganz(b):
    b=A(b,0,0,.09); lok(A(b,5.95,0)); x=2.72
    for f in((0,3,1,4),(2,1,0,2)): wagen(A(b,x,0),f); kupplung(b,x+1.82); x-=3.66
    flach(A(b,x,0)); kupplung(b,x+1.82)
def welle_(x,y,per,saat):
    r=random.Random(saat); h=0
    for k in range(1,8):
        for _ in range(2): a=r.uniform(0,6.28); q=r.uniform(-1,1)*k*.5; h+=math.sin(2*math.pi*k*x/per+q*y+a)*(.62/k**.75)
    return h
def boden(name,per,y0,y1,mitte,hoch,saat,col='#c3ac85',dunkel='#a08a66',nx=360,ny=90,rand=None):
    """Wattboden, der sich nach per Einheiten wiederholt; Wasser steht bei z=0"""
    bm=bmesh.new(); la=bm.loops.layers.float_color.new('Col'); n=nx*2; V=[]
    for j in range(ny+1):
        y=y0+(y1-y0)*j/ny; Z=[]
        for i in range(n+1):
            x=-per+2*per*i/n; h=welle_(x,y*1.5,per,saat); rip=.10*math.sin(9*y+1.4*math.sin(2*math.pi*3*x/per)+.8*math.sin(2*math.pi*7*x/per))
            z=mitte+hoch*(math.tanh(h*1.5)+rip*(h>0)); 
            if rand: z=rand(y,z)
            Z.append(bm.verts.new((x,y,z)))
        V.append(Z)
    a,d=lin(col),lin(dunkel)
    for j in range(ny):
        for i in range(n):
            f=bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i])); f.smooth=True
            for l in f.loops: t=min(1,max(0,(l.vert.co.z+.02)/.1)); l[la]=[d[k]*(1-t)+a[k]*t for k in range(3)]+[1]
    me=bpy.data.meshes.new(name); bm.to_mesh(me); me.materials.append(mats()['matt']); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def wasser(y0,y1,z=0,c='#69b4d2',b=40):
    me=bpy.data.meshes.new('wasser'); me.from_pydata([(-b,y0,z),(b,y0,z),(b,y1,z),(-b,y1,z)],[],[(0,1,2,3)]); m=bpy.data.materials.new('wasser'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=lin(c); p.inputs['Roughness'].default_value=.22; me.materials.append(m); o=bpy.data.objects.new('wasser',me); bpy.context.scene.collection.objects.link(o)
def damm(b):
    """Bahndamm: oben Schotter und Gleis, davor Gras und eine Steinkante"""
    P=[(-1.75,-.62),(-.62,-.02),(.62,-.02),(1.75,-.62)]; b.poly(P,3*L,'#8fbf74',R(0,0,90)); b.box(0,0,-.05,3*L,1.12,.05,'#b8b0a4',0)
    r=random.Random(4); S_=[]
    for i in range(150): S_.append((r.uniform(0,L),r.uniform(-1.98,-1.42),r.uniform(.1,.2),r.randrange(99),r.choice(('#a9b4bd','#95a1ab','#bcc5cb','#8a96a0'))))
    for i in range(150): S_.append((r.uniform(0,L),r.choice((-1,1))*r.uniform(.42,.56),r.uniform(.025,.045),r.randrange(99),r.choice(('#a59d91','#c9c2b7','#958d82'))))
    for x,y,g,q,c in S_:
        z=-.62+(1.75-abs(y))*.53 if g>.08 else -.02
        for k in(-1,0,1): stein(A(b,x+k*L-L/2,y,max(z,-.66)-g*.12,q*37),g,q,c)
    for i in range(70):
        x,y,h,q=r.uniform(0,L),r.uniform(-1.3,-.68),r.uniform(.1,.2),r.random(); z=-.62+(1.75-abs(y))*.53
        for k in(-1,0,1):
            for j in range(4): a=j*1.7+q*6; b.rohr((x+k*L-L/2+.03*math.cos(a),y+.02*math.sin(a),z-.02),(x+k*L-L/2+.1*math.cos(a),y+.05*math.sin(a),z+h),.014,('#6aa35a','#7db368','#a8c678')[int(q*3)],5,r2=.003)
    gl=A(b,0,0,.0)
    for i in range(int(3*L/.26)): gl.box(-1.5*L+.13+.26*i,0,0,.1,.86,.04,'#8a5a3c',.01)
    for y in(-.26,.26): gl.box(0,y,.04,3*L,.045,.05,'#aab6bf',.01)
def faehre(b):
    n=30; l=4.6
    for i in range(n):
        t=(i+.5)/n; w=.62*min(1,(1-abs(2*t-1)**5)+.12); x=-l/2+l*t
        b.box(x,0,0,l/n+.012,w*2,.2,'#c8393c',.01); b.box(x,0,.2,l/n+.012,w*2+.04,.42,'#2f5f8f',.02); b.box(x,0,.6,l/n+.012,w*2+.07,.06,'#ffffff',.015)
    for i in range(3):
        for y in(-.24,): auto(A(b,-1.75+.0*i+1.0*i-.05,y,.56,0,.55),FARBEN[(i*2+1)%6]) if i!=1 else None
    b.box(.0,0,.62,1.9,1.08,.42,'#ffffff',.06); [b.box(-.72+.29*i,-.55,.74,.18,.02,.17,'#8fc7e4',.03) for i in range(6)]
    b.box(.1,0,1.04,1.5,.94,.34,'#fff8ea',.06); [b.box(-.46+.28*i,-.48,1.12,.18,.02,.16,'#ffd98a',.03,glow=True) for i in range(5)]
    b.box(.42,0,1.38,.62,.98,.32,'#ffffff',.06); b.box(.42,-.495,1.48,.52,.02,.15,'#33475c',.02); b.box(.735,0,1.48,.02,.86,.15,'#33475c',.02)
    b.box(-.38,0,1.36,.36,.4,.46,'#2f5f8f',.07); b.box(-.38,0,1.66,.38,.42,.1,'#f2b632',.03); b.rohr((.42,0,1.68),(.42,0,2.1),.025,'#ffffff')
    for x in(-2.12,2.12): b.box(x,0,.66,.05,1.0,.34,'#ffffff',.02)
def kamera(sc,cx,cz,breite,w,h,samples,**k):
    t=math.radians(TILT); buehne.szene(sc,(cx,-30*math.cos(t),cz+30*math.sin(t)),(cx,0,cz),50,w,h,samples,transparent=True,**k); c=sc.camera.data; c.type='ORTHO'; c.ortho_scale=breite if w>=h else breite*h/w; c.clip_end=200
def neu(): bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); return bpy.context.scene
def los(sc,p): sc.render.filepath=p; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; bpy.ops.render.render(write_still=True)
SONNE=dict(winkel=(42,14,24),sonne=2.7,hell=.88)
def male(was,out,grob=1):
    q=lambda v:int(round(v/grob)); sa=48 if grob==1 else 12
    sc=neu(); b=Bau()
    if was=='zug':
        zug_ganz(b); b.fertig('zug'); me=bpy.data.meshes.new('s'); me.from_pydata([(-9,-.62,-.02),(9,-.62,-.02),(9,.62,-.02),(-9,.62,-.02)],[],[(0,1,2,3)]); o=bpy.data.objects.new('s',me); sc.collection.objects.link(o); o.is_shadow_catcher=True
        kamera(sc,0,1.2,14.8,q(2590),q(560),sa,**SONNE)
    elif was=='damm':
        damm(b); b.fertig('damm'); boden('watt',L,-9,-1.3,.03,.17,11,nx=300,ny=140).location.z=-.56; wasser(-10,-1.3,-.56)
        kamera(sc,0,-.93,L+.8,q((L+.8)*PPU),q(380),sa,**SONNE)
    elif was=='watt':
        P=20.8; boden('watt',P,-3,15,.0,.2,23,nx=360,ny=150); wasser(-4,60,b=60); kamera(sc,0,2.2,P+1.6,q((P+1.6)*90),q(400),sa,**SONNE)
    elif was=='ferne':
        for x,h,saat in((-2.6,.34,3),(-1.5,.5,8),(-.3,.42,5),(1.0,.52,11),(2.2,.4,2),(2.9,.26,7)): b.ball(x,.3,0,.95,.5,h,'#ead9b0',rough=.18,seed=saat,sub=4,boden=0); b.ball(x+.1,.25,h*.55,.62,.4,h*.55,'#a9c283',rough=.25,seed=saat+1,sub=3,boden=0)
        leuchtturm(A(b,.9,-.2,.2,0,.62),2.2); reethaus(A(b,-1.0,-.3,.12,6,.55)); reethaus(A(b,2.2,-.3,.1,-8,.45)); b.fertig('ferne'); kamera(sc,.1,1.12,8.0,q(900),q(290),sa,**SONNE)
    elif was=='wolke': wolke(A(b,-.12,0,0),1.05); b.fertig('w'); kamera(sc,0,.02,2.3,q(420),q(220),sa,**SONNE)
    else:
        {'marke-zug':lambda:(lok(A(b,1.75,0)),wagen(A(b,-1.5,0),(0,3,1,4)),kupplung(b,.32)),'marke-faehre':lambda:faehre(b),'marke-auto':lambda:auto(b,'#2f7fa6')}[was](); b.fertig(was)
        br,cz=dict([('marke-zug',(6.8,1.1)),('marke-faehre',(5.0,.95)),('marke-auto',(1.9,.52))])[was]; h=dict([('marke-zug',.42),('marke-faehre',.52),('marke-auto',.66)])[was]; kamera(sc,0,cz,br,q(420),q(420*h),sa,**SONNE)
    los(sc,os.path.join(out,was+'.png'))
if __name__=='__main__':
    out=os.path.abspath(sys.argv[1]); grob=4 if 'probe' in sys.argv else 1
    for w in [a for a in sys.argv[2:] if a!='probe'] or ['zug','damm','watt','ferne','wolke','marke-zug','marke-faehre','marke-auto']: male(w,out,grob)
