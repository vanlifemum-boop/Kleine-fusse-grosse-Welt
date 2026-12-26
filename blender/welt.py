"""Baut den kleinen Planeten und die Globus-Symbole und exportiert sie als GLB.
Aufruf: python welt.py ZIELORDNER"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; from bausteine import *; from orte import *
from dioramen import pinie
RAD=10.0; N=7; SCHRITT=360/N
def frame(a,b,h=0,dreh=0,s=1):
    a,b=math.radians(a),math.radians(b)
    n=Vector((math.cos(b)*math.sin(a),math.sin(b),math.cos(b)*math.cos(a)))
    r=Vector((math.cos(a),0,-math.sin(a))); v=n.cross(r)
    m=Matrix((r,v,n)).transposed().to_4x4()
    return T(n*(RAD+h))@m@R(0,0,dreh)@S(s)
F={k:Vector(lin(v)[:3]) for k,v in dict(gras='#8ccb78',gras2='#a8d582',sand='#f2dfb2',stadt='#efdcb6',meer='#46a9cf',tief='#2f8dbb',herbst='#d3a24f',herbst2='#c58a3f',weg='#f6e7c3',steg='#b98452').items()}
def dist(a,k): return abs((a-k*SCHRITT+180)%360-180)
def zone(a,b,n):
    """liefert Farbe und Hoehe"""
    k=int(round(a/SCHRITT))%N; d=dist(a,k)/(SCHRITT/2); q=d+n*.35
    c,h=F['gras'].lerp(F['gras2'],.5+n),0.0
    if k==1 and q<.98:
        c=F['sand']
        if b>13+n*6 or q>.80 and b>3: c,h=F['meer'],-.22
    if k==3 and q<.9: c=F['stadt']
    if k==4 and q<.97: c,h=(F['meer'],-.22)
    if k==4 and q>.86 and q<.97: c,h=F['sand'],-.1
    if k==6 and q<1.02: c=F['herbst'].lerp(F['herbst2'],.5+n)
    if abs(b+7)<2.1+n*.5:
        c,h=(F['steg'],.0) if k==4 and q<.93 else (F['weg'],.012)
    return c,h
def boden():
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1)
    for v in bm.verts: v.co.normalize()
    ang=lambda c:(math.degrees(math.atan2(c.x,c.z))%360,math.degrees(math.asin(max(-1,min(1,c.y)))))
    for v in bm.verts:
        a,b=ang(v.co); n=noise.noise(v.co*3.1)*.6; _,h=zone(a,b,n)
        fern=max(0,min(1,(abs(b)-26)/20)); h+=fern*noise.noise(v.co*2.3+Vector((5,1,2)))*.55
        v.co*=RAD+h
    me=bpy.data.meshes.new('boden'); bm.to_mesh(me); at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    farben=[]
    for v in me.vertices:
        c=v.co.normalized(); a,b=ang(c); farben.append(zone(a,b,noise.noise(c*3.1)*.6)[0])
    for l in me.loops: at.data[l.index].color=(*farben[l.vertex_index],1)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mats()['matt'])
    o=bpy.data.objects.new('boden',me); bpy.context.scene.collection.objects.link(o)
def P(b,k,da,lat,h=0,dreh=0,s=1): return b.at(frame(k*SCHRITT+da,lat,h,dreh,s))
def huelle(name,fn):
    # Leeres Elternobjekt haelt Drehpunkt und Groesse fest (die Komprimierung veraendert Mesh-Knoten)
    q=Bau(); fn(q); k=q.fertig(name+'_m'); o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o); k.parent=o
    return o
def welt():
    boden(); r=random.Random(7); b=Bau()
    # 0 Zuhause
    haus(P(b,0,-9,9,0,8),1.7,1.1,1.25,'#fff3dc','#c8593c',2,'#2f7fa6',dh=.6); laub(P(b,0,-17,12),1.9,'#6fb07a',2); laub(P(b,0,13,14),2.0,'#7dbb83',5); camper(P(b,0,8,8,0,-6,1.05)); tulpen(P(b,0,-4,1),26,1.6,.35)
    for i in range(9): P(b,0,-15+1.6*i,2.4).box(0,0,0,.09,.05,.34,'#ffffff',.02)
    # 1 Insel
    leuchtturm(P(b,1,8,7,0,0,1.0),2.7); reethaus(P(b,1,-6,8,0,8,1.05)); duene(P(b,1,-14,4),1.0,3); duene(P(b,1,14.5,2.5),.8,5); strandkorb(P(b,1,1.5,2,0,-10)); strandkorb(P(b,1,4.8,1.6,0,12),'#c8393c'); boot(P(b,1,-2,22,-.16,20,1.1),'#f2b632')
    # 2 Turm
    eiffel(P(b,2,2,9,0,0,.98),4.1)
    for i,(x,y) in enumerate(((-13,6),(-9.5,10),(12,8),(15,5),(-15,12),(10,15))): laub(P(b,2,x,y),1.35,'#6fb07a' if i%2 else '#86c087',i)
    P(b,2,-5.5,.8).box(0,0,.2,.8,.24,.05,'#a4673c',.02); [P(b,2,-5.5+q,.8).box(0,0,0,.06,.2,.2,'#33475c',.01) for q in(-1.6,1.6)]
    tulpen(P(b,2,10,1),30,1.7,.35,3)
    # 3 Stadt
    for x,c in((-12.5,'#e9a07c'),(-3.6,'#d9705a'),(5.2,'#f2c76a'),(14,'#e58a86')): palazzo(P(b,3,x,9.5,-.03),c)
    for x,h in((-17.5,1.7),(9.8,1.5),(-8,1.4)): palme(P(b,3,x,3),h)
    # 4 Hafen
    pfahl_=[(-15,-3.6),(-7,-3.6),(1,-3.6),(9,-3.6),(17,-3.6)]
    for x,y in pfahl_: P(b,4,x,y,-.25).cyl(0,0,0,.07,.07,.55,'#7a5136',10)
    for i in range(46): P(b,4,-22.4+i,-7,.0).box(0,0,-.03,.145,.76,.06,'#c29060' if i%3 else '#ad7a4a',.01)
    # 5 Pisa
    pisa(P(b,5,4,8,0,0,1.08)); zypresse(P(b,5,-13,8),2.0); zypresse(P(b,5,-10.5,10),2.4); zypresse(P(b,5,-15.5,11),1.8); haus(P(b,5,-5,11,0,6),1.3,.9,.85,'#fbf5e6',et=1); busch(P(b,5,12,4)); busch(P(b,5,14,6),'#5f9c72',.32,2); tulpen(P(b,5,-7,1.4),26,1.5,.35,8)
    # 6 Lagerfeuer
    camper(P(b,6,-6,7,0,6,1.12)); zelt(P(b,6,9.5,7,0,-16,1.1)); feuer(P(b,6,3.4,1.6,0,0,1.1))
    for i,(x,y,h,c) in enumerate(((-15,8,2.0,'#e08a2c'),(-10,14,2.3,'#d0552f'),(2,14,2.2,'#edb23a'),(8,13,2.0,'#d0552f'),(15,8,1.9,'#e08a2c'))): laub(P(b,6,x,y),h,c,i)
    tanne(P(b,6,-19,4),1.8); tanne(P(b,6,19,5),1.7)
    # Zwischenland und Rueckseite
    for i in range(150):
        a,lat=r.uniform(0,360),r.choice((-1,1))*r.uniform(17,64); k=int(round(a/SCHRITT))%N; d=dist(a,k)
        if lat>0 and lat<24 and d<20: continue
        if k==4 or (k==1 and lat>8): continue
        m=b.at(frame(a,lat,-.04,r.uniform(0,360)))
        if k==6: laub(m,r.uniform(1.1,1.7),r.choice(('#e08a2c','#d0552f','#edb23a')),i)
        elif r.random()<.45: tanne(m,r.uniform(1.0,1.8),r.choice(('#3f7d63','#4f8f70')))
        elif r.random()<.8: laub(m,r.uniform(.9,1.5),r.choice(('#6fb07a','#86c087')),i)
        else: stein(m,r.uniform(.15,.4),i)
    for a,lat,h in((26,27,2.3),(78,30,2.0),(130,28,2.4),(232,30,2.2),(284,28,2.6),(340,29,2.0)): berg(b.at(frame(a,lat,-.1)),h,int(a))
    for i in range(70):
        a=r.uniform(0,360); k=int(round(a/SCHRITT))%N
        if k==4: continue
        lat=r.uniform(-16,-10); m=b.at(frame(a,lat))
        if k==1: r.random()<.3 and stein(m,.12,i,'#cbbd9a')
        elif r.random()<.35: busch(m,r.choice(('#6aa86f','#7fbf7a')) if k!=6 else '#c98a34',r.uniform(.14,.24),i)
        elif r.random()<.6: tulpen(m,7,.5,.25,i)
        else: stein(m,.14,i)
    b.fertig('land')
    def einzeln(name,fn,m=None):
        o=huelle(name,fn)
        if m is not None: o.matrix_world=m
        return o
    einzeln('schiff',schiff,frame(4*SCHRITT+1,10,-.3,10,1.18)); einzeln('boot1',boot,frame(4*SCHRITT-15,2,-.2,-12,1.15)); einzeln('boot2',lambda q:boot(q,'#c8593c'),frame(4*SCHRITT+15,3,-.2,16,1.15))
    einzeln('bus',bus,frame(3*SCHRITT+1,2.6,.01,0,1.0)); einzeln('flamme',flamme,frame(6*SCHRITT+3.4,1.6,.02,0,1.15))
    einzeln('mama',lambda q:mama(q,True),frame(-5,-2.2,0,14,1.12))
    for i,s_ in enumerate((1,.8,.62)): einzeln('wolke%d'%i,lambda q,s_=s_:wolke(q,s_))
    # Thadeo mit beweglichen Gliedern, blickt nach -y (Kamera); Drehung in der Seite
    th_=bpy.data.objects.new('thadeo',None); bpy.context.scene.collection.objects.link(th_)
    def glied(name,fn,pos,rot=(0,0,0)):
        o=einzeln(name,fn); o.parent=th_; o.location=pos; o.rotation_euler=[math.radians(x) for x in rot]
    glied('rumpf',thadeo_rumpf,(0,0,0)); glied('beinL',bein,(-.085,0,.375)); glied('beinR',bein,(.085,0,.375)); glied('armL',arm,(-.185,0,.71)); glied('armR',arm,(.185,0,.71))
def neu(): bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
def raus(p): bpy.ops.export_scene.gltf(filepath=p,export_format='GLB',export_yup=True,export_apply=False,export_vertex_color='MATERIAL',export_animations=False,export_texcoords=False)
if __name__=='__main__':
    out=sys.argv[1]; neu(); welt(); raus(out+'/welt.glb')
    neu()
    for n,f in dict(genua=lambda q:schiff(q.at(S(.62))),pisa=pisa,paris=lambda q:eiffel(q,3.2),rom=lambda q:kolosseum(q.at(S(.72))),venedig=lambda q:(gondel(q.at(S(1.1)))),hamburg=lambda q:welle(q),sylt=lambda q:leuchtturm(q,2.3),salzburg=lambda q:festung(q.at(S(.72))),florenz=lambda q:haus(q,1.2,1.0,1.0,'#f0cf9a'),flieger=flugzeug).items():
        huelle(n,f)
    raus(out+'/symbole.glb')
