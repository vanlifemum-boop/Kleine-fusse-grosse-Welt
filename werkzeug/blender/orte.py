"""Modelliert die Wahrzeichen und die Natur fuer Thadeos Welt und schreibt assets/figuren/orte.bin.
Aufruf: python3 werkzeug/blender/orte.py   Masse in Metern der Spielwelt (Mama ist 1,66 hoch). -y ist vorn."""
import bpy,bmesh,math,os,random
from mathutils import Vector,Matrix,noise
H=os.path.dirname(os.path.abspath(__file__));AUS=os.path.dirname(os.path.dirname(H))+'/assets/figuren/orte.bin';bpy.ops.wm.read_factory_settings(use_empty=True);pi=math.pi;s,c=math.sin,math.cos
def rgb(h): h=h.lstrip('#');h=h if len(h)==6 else ''.join(z*2 for z in h);v=[int(h[i:i+2],16)/255 for i in(0,2,4)];return [((q+.055)/1.055)**2.4 if q>.04045 else q/12.92 for q in v]+[1]
mt=bpy.data.materials.new('Farbe');mt.use_nodes=True;n=mt.node_tree;a=n.nodes.new('ShaderNodeVertexColor');a.layer_name='Farbe';n.links.new(a.outputs['Color'],n.nodes['Principled BSDF'].inputs['Base Color']);n.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
import numpy as np
class Teil:
    def __init__(q,name): q.b=bmesh.new();q.l=q.b.loops.layers.float_color.new('Farbe');q.u=q.b.loops.layers.uv.new('Art');q.mitte=0.;q.art=None;q.n=name;q.m=Matrix()
    def fl(q,vs,col,wert=1.):
        try: f=q.b.faces.new(vs)
        except ValueError: return
        k=rgb(col) if isinstance(col,str) else col
        a=q.art if q.art is not None else ART.get(col,3) if isinstance(col,str) else 3
        for l in f.loops: l[q.l]=[min(1,x*wert) for x in k[:3]]+[1];l[q.u].uv=(q.mitte,a)
        return f
    def v(q,p): return q.b.verts.new(q.m@Vector(p))
    def kiste(q,x,y,z,b,t,h,col,oben=1.,fase=0): # Mitte x,y, Unterkante z
        b/=2;t/=2;V=[q.v((x+i*b*k,y+j*t*k,z+u*h)) for u,k in((0,1),(1,oben)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
        for f in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): q.fl([V[i] for i in f],col)
    def giebel(q,x,y,z,b,t,h,col,laengs=False): # Satteldach; laengs: First laeuft in x
        b/=2;t/=2;A=[(-b,-t,0),(b,-t,0),(b,t,0),(-b,t,0)]+([(-b,0,h),(b,0,h)] if laengs else [(0,-t,h),(0,t,h)]);V=[q.v((x+i,y+j,z+k)) for i,j,k in A]
        for f in(((0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)) if laengs else ((0,1,4),(2,3,5),(1,2,5,4),(3,0,4,5))): q.fl([V[i] for i in f],col)
    def dreh(q,pr,col,n=20,x=0,y=0,z=0,w0=0,sx=1,sy=1): # Profil [(r,h[,farbe])] um die Achse
        R=[]
        for p in pr: R.append([q.v((x+p[0]*sx*c(w0+2*pi*i/n),y+p[0]*sy*s(w0+2*pi*i/n),z+p[1])) for i in range(n)] if p[0]>1e-4 else [q.v((x,y,z+p[1]))])
        for k,(A,B) in enumerate(zip(R,R[1:])):
            f=pr[k+1][2] if len(pr[k+1])>2 else col
            for i in range(n):
                j=(i+1)%n
                if len(A)>1 and len(B)>1: q.fl([A[i],A[j],B[j],B[i]],f)
                elif len(A)>1: q.fl([A[i],A[j],B[0]],f)
                elif len(B)>1: q.fl([A[0],B[j],B[i]],f)
    def stab(q,a,b,r,col,n=4,r2=None):
        a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);r2=r if r2 is None else r2;A=[q.v(a+(u*c(2*pi*i/n+.785)+w*s(2*pi*i/n+.785))*r) for i in range(n)];B=[q.v(b+(u*c(2*pi*i/n+.785)+w*s(2*pi*i/n+.785))*r2) for i in range(n)]
        for i in range(n): q.fl([A[i],A[(i+1)%n],B[(i+1)%n],B[i]],col)
        q.fl(A[::-1],col);q.fl(B,col)
    def bogen(q,x,y,z,b,h,col,spitz=0,n=6,rahmen=None,re=(1,0,0)): # Fenster oder Tor als Flaeche vor der Wand
        re=Vector(re);no=re.cross(Vector((0,0,1)));o=Vector((x,y,z))
        def fl(b,h,col,vor):
            r=b/2;P=[(-r,0),(r,0),(r,h-r*(1+spitz))]+[(r*c(pi*i/n),h-r*(1+spitz)+r*s(pi*i/n)*(1+spitz)) for i in range(1,n)]+[(-r,h-r*(1+spitz))];q.fl([q.v(o+re*i+Vector((0,0,j))+no*vor) for i,j in P],col)
        if rahmen: fl(b+.09,h+.06,rahmen,.012)
        fl(b,h,col,.024)
    def kugel(q,x,y,z,r,col,sx=1,sy=1,sz=1,u=12,vv=8,rau=0,sa=0,dunkel=.75):
        R=[]
        for j in range(vv+1):
            t=pi*j/vv;Z=[]
            for i in range(u if 0<j<vv else 1):
                p=Vector((s(t)*c(2*pi*i/u),s(t)*s(2*pi*i/u),-c(t)));k=1+rau*noise.noise(p*1.7+Vector((sa,sa*2,0)));Z.append(q.v((x+p.x*r*sx*k,y+p.y*r*sy*k,z+p.z*r*sz*k)))
            R.append(Z)
        for j in range(vv):
            A,B=R[j],R[j+1];w=dunkel+(1-dunkel)*(j/(vv-1))
            for i in range(u):
                k=(i+1)%u;q.fl(([A[0],B[k],B[i]] if len(A)==1 else [A[i],A[k],B[0]] if len(B)==1 else [A[i],A[k],B[k],B[i]]),col,w)
    def fertig(q,glatt=38):
        q.b.normal_update();me=bpy.data.meshes.new(q.n);q.b.to_mesh(me);me.materials.append(mt);o=bpy.data.objects.new(q.n,me);bpy.context.scene.collection.objects.link(o);me.color_attributes.active_color=me.color_attributes['Farbe'];bpy.context.view_layer.objects.active=o
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True);(me.shade_smooth() if glatt>=180 else bpy.ops.object.shade_smooth_by_angle(angle=math.radians(glatt))) if glatt else None;return o
# Oberflaeche je Farbe: 0 glatt, 1 Backstein, 2 Dachziegel, 3 Putz, 4 Quader, 5 Holz, 6 Laub, 7 Reet, 8 Glas (gemalt in quellen/kinderwelt.js)
ART={c_:a for a,L in {0:'#fff #ffffff #fdfdfb #fffaf0 #2b2f36 #e8b83a #e2b13c #c8372d #ffc83d #f7fbfd #2f2522 #2c1a10 #ffd977',1:'#a4523c #b3593f #a9503a #8f4434 #9c4a36 #b0563e #8f4030',2:'#b5553c #cf6b45 #8a4a3a #7a3f30 #a5513b #9a5a48 #8a5a48 #c4552f #5b6a74 #6b7780',4:'#efe6d2 #e4d3ae #e3cfa6 #cbb186 #f4ecdc #d8d0c0 #f0dfba #cfc0a0 #c4b596 #f7f0e0 #fbf5e8 #d9cfb8 #cdbfa6 #f4ead6 #e8dcc2 #d6c39c',5:'#5a3d2b #3e2a1e #a5672f #7c4a28 #5b3520 #6b4426 #8a6242 #7a5638 #5b3d2a #6f4d37 #4a3024 #c99a5b',7:'#b49a6e',8:'#3a4654 #39505f #4b5b63 #40586a #4d7f9e #4a5f70 #5e9cbc #7fb4d0 #98c8de #6ba3c2 #86b9d3 #d9eef8 #5d88a5'}.items() for c_ in L.split()}
DU='#3a4654';ST='#efe6d2';SA='#e4d3ae';ZI='#b5553c';ZD='#cf6b45'
def haus(q,x,y,b,h,f,et=3,ach=3,t=1.,dach='first',df=None,laden=None,rahmen='#fdf8ea',tuer='#5b3d2a',spitz=0.,vorn=True,dh=None):
    # Ein Haus: steht fuer sich, Sockel reicht in den Boden, damit es auf der runden Erde gerade steht
    q.mitte=x;df=df or ZI;q.kiste(x,y,-.7,b,t,h+.7,f);q.kiste(x,y,-.7,b+.05,t+.05,.86,'#d8d0c0');fr=y-t/2
    if dach=='first': q.kiste(x,y,h,b+.1,t+.12,.07,rahmen);q.giebel(x,y,h+.07,b+.12,t+.16,dh or .42,df,True);q.kiste(x+b*.24,y+.1,h+.2,.13,.13,.42,f)
    elif dach=='giebel': q.giebel(x,y,h,b+.06,t+.06,dh or b*.72,df);q.giebel(x,fr+.03,h,b,.1,(dh or b*.72)-.03,f)
    elif dach=='stufe':
        n=5
        for k in range(n): q.kiste(x,fr+.06,h+k*.15,b*(1-k/n),.12,.16,f);q.kiste(x,fr+.06,h+k*.15+.15,b*(1-k/n)+.03,.15,.03,rahmen)
        q.giebel(x,y+.06,h,b*.94,t,.68,df)
    elif dach=='mansarde':
        q.kiste(x,y,h,b+.08,t+.1,.07,rahmen);q.kiste(x,y,h+.07,b,t,.52,'#5b6a74',.8);q.kiste(x,y,h+.59,b*.78,t*.78,.1,'#6b7780',.6)
        for i in range(ach): xx=x-b/2+b*(i+.5)/ach;xx=x+(xx-x)*.86;q.kiste(xx,fr+.1,h+.12,b/ach*.44,.16,.34,rahmen);q.kiste(xx,fr+.015,h+.16,b/ach*.3,.02,.24,DU)
    elif dach=='schweif':
        q.giebel(x,y+.05,h,b*.94,t,.66,df);P=[(-.5,0),(.5,0),(.5,.1),(.34,.2),(.3,.42),(.16,.5),(.13,.66),(0,.74),(-.13,.66),(-.16,.5),(-.3,.42),(-.34,.2),(-.5,.1)];q.fl([q.v((x+i*b,fr-.01,h+j)) for i,j in P],f);q.fl([q.v((x+i*b,fr+.09,h+j)) for i,j in P[::-1]],f)
        for (i,j),(k,l) in zip(P[2:],P[3:]+P[:0]): q.stab((x+i*b,fr+.02,h+j),(x+k*b,fr+.02,h+l),.028,rahmen)
        q.kugel(x,fr+.02,h+.8,.05,'#e8b83a',u=6,vv=4)
    elif dach=='flach': q.kiste(x,y,h,b+.1,t+.1,.1,rahmen);q.kiste(x,y,h+.1,b*.9,t*.9,.06,df)
    if not vorn: return
    eh=(h-.25)/et
    for e in range(et):
        z=.32+e*eh
        if e: q.kiste(x,fr-.01,z-.1,b+.02,.06,.035,rahmen)
        for i in range(ach):
            xx=x-b/2+b*(i+.5)/ach;w=min(.2,b/ach*.46);hh=min(.42,eh*.64)
            if e==0 and i==ach//2: q.bogen(xx,fr-.03,.0,w*1.35,.52,tuer,spitz,rahmen=rahmen);continue
            q.bogen(xx,fr,z,w,hh,DU,spitz,rahmen=rahmen) if spitz else (q.kiste(xx,fr-.005,z-.02,w+.07,.05,hh+.06,rahmen),q.kiste(xx,fr-.02,z,w,.04,hh,DU),q.kiste(xx,fr-.045,z,.014,.01,hh,rahmen),q.kiste(xx,fr-.045,z+hh*.6,w,.01,.014,rahmen))
            if laden: [q.kiste(xx+d*(w*.5+.075),fr-.02,z,.075,.03,hh,laden) for d in(-1,1)]
def zeile(q,L,y,**k): # Haeuserzeile: [(x,b,h,farbe[,mehr])]
    for e in L: haus(q,e[0],y,e[1],e[2],e[3],**{**k,**(e[4] if len(e)>4 else {})})
def saeule(q,x,y,z,h,r=.07,col='#f7f0e0'): q.dreh([(r*1.35,0),(r*1.35,.06),(r,.08),(r*.86,h-.1),(r*1.4,h-.04),(r*1.4,h)],col,10,x,y,z)
# ---- Pisa
q=Teil('pisa');q.dreh([(0,0),(1.7,0),(1.7,.1),(0,.1)],'#d9cfb8',28);q.m=Matrix.Translation((0,0,.1))@Matrix.Rotation(math.radians(5),4,'Y')
q.dreh([(1.06,0),(1.06,.12),(.94,.14),(.94,1.0),(1.02,1.02),(1.02,1.1),(.72,1.1)],ST,28)
for i in range(14):
    w=2*pi*i/14;q.bogen(.95*c(w),.95*s(w),.2,.3,.72,'#cfc0a0' if i%4 else '#7a5a3c',re=(-s(w),c(w),0));q.stab((1*c(w+.224),1*s(w+.224),.14),(1*c(w+.224),1*s(w+.224),1.),.045,'#f7f0e0',5)
for k in range(6):
    z=1.1+k*.52;q.dreh([(.7,z),(.7,z+.44),(.93,z+.44),(.95,z+.52),(.7,z+.52)],'#c4b596' ,24)
    q.dreh([(.93,z+.35),(.93,z+.44),(.86,z+.44),(.86,z+.35),(.93,z+.35)],ST,24)
    for i in range(20): w=2*pi*(i+.5*(k%2))/20;q.stab((.89*c(w),.89*s(w),z),(.89*c(w),.89*s(w),z+.37),.033,'#fbf5e8',5)
z=4.22;q.dreh([(.95,z-.01),(.64,z),(.64,z+.62),(.7,z+.64),(.7,z+.72),(.55,z+.72),(.5,z+.66),(0,z+.66)],ST,24)
for i in range(8): w=2*pi*i/8+.2;q.bogen(.65*c(w),.65*s(w),z+.1,.24,.44,'#6d6250',re=(-s(w),c(w),0))
q.m=Matrix()
WE='#f4ecdc';q.mitte=-3.6;X=-3.6;q.kiste(X,1.3,-.7,2.5,2.2,2.6,WE);q.giebel(X,1.3,1.9,2.6,2.3,.62,'#8d9aa0');q.kiste(X,.18,1.85,2.5,.14,.1,'#fff')
for i in range(5): q.bogen(X-1.+i*.5,.2,.06,.34,1.0 if i!=2 else 1.1,'#8a7a62' if i%2 else '#5b4634',rahmen='#fff');[saeule(q,X-1.25+i*.5,.12,.0,1.2,.045) for _ in(0,)]
q.kiste(X,.3,1.9,2.4,.2,.5,WE);q.giebel(X,.3,2.38,1.5,.2,.62,WE);q.giebel(X,.24,2.38,1.6,.06,.68,'#fff');q.kugel(X,.3,3.12,.05,'#e8b83a',u=6,vv=4)
for e,(n_,z_) in enumerate(((13,1.32),(11,1.93),(6,2.4))):
    for i in range(n_): saeule(q,X+(i-(n_-1)/2)*.185,.1,z_,.34 if e else .42,.028)
    q.kiste(X,.12,z_+(.34 if e else .42),.185*n_+.05,.16,.05,'#fff');q.bogen(X,.17,z_,.185*n_*.9,.3,'#a99a80',n=3) if 0 else None
q.dreh([(.62,1.9),(.62,2.55),(.68,2.6),(.6,2.95),(.4,3.3),(.1,3.5),(0,3.6)],'#9aa6a8',18,X+.4,1.9)
q.mitte=3.7;X=3.7;q.dreh([(1.12,-.7),(1.12,1.0),(1.18,1.03),(1.18,1.1),(1.02,1.12),(1.02,1.75),(1.1,1.78),(1.1,1.86),(1.0,1.9),(.86,2.4),(.55,2.85),(.2,3.1),(.16,3.3),(0,3.42)],WE,26,X,.9)
for i in range(16): w=2*pi*i/16;q.bogen(X+1.13*c(w),.9+1.13*s(w),.12,.3,.78,'#7a5a3c' if i==12 else '#d6c39c',re=(-s(w),c(w),0),rahmen='#fff');saeule(q,X+1.14*c(w+.196),.9+1.14*s(w+.196),0,1.0,.04);q.bogen(X+1.03*c(w),.9+1.03*s(w),1.2,.16,.44,DU,.4,re=(-s(w),c(w),0),rahmen='#fff');q.giebel(X+1.1*c(w),.9+1.1*s(w),1.86,.2,.05,.24,'#fff') if abs(s(w)+1)<1e-6 else None
q.fertig(30)
# ---- Paris
q=Teil('paris');E='#8a6a4e';E2='#a07d5e';hw=lambda h:1.32*math.exp(-h*.62)+.045;br=lambda h:max(.045,.42*math.exp(-h*.5));HO=6.2;LV=[0,.35,.7,1.05,1.4,1.75,2.1,2.5,2.9,3.35,3.8,4.3,4.8,5.3,5.8]
for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):
    q.kiste(i*(hw(0)-.2),j*(hw(0)-.2),0,.6,.6,.16,'#d8cdb8',.9)
    for h0,h1 in zip(LV,LV[1:]):
        P=lambda h,a,b:Vector((i*(hw(h)-a*br(h)),j*(hw(h)-b*br(h)),h+.14));r=.036 if h0<2.4 else .028
        if h0>=2.5: q.stab(P(h0,0,0),P(h1,0,0),r*1.1,E);A=Vector((i*hw(h0),j*hw(h0),h0+.14));k=(-j if i==j else i,j if i==j else i);B1=Vector((-i*hw(h1),j*hw(h1),h1+.14)) if i==j else Vector((i*hw(h1),-j*hw(h1),h1+.14));q.stab(A,B1,r*.62,E2);B0=Vector((-i*hw(h1),j*hw(h1),h1+.14)) if i==j else Vector((i*hw(h1),-j*hw(h1),h1+.14));A2=Vector((B0.x/hw(h1)*hw(h0),B0.y/hw(h1)*hw(h0),h0+.14));q.stab(A2,Vector((i*hw(h1),j*hw(h1),h1+.14)),r*.62,E2);continue
        Q=[(0,0),(1,0),(1,1),(0,1)]
        for u in range(4): a,b=Q[u],Q[(u+1)%4];q.stab(P(h0,*a),P(h1,*a),r,E);q.stab(P(h0,*a),P(h1,*b),r*.6,E2);q.stab(P(h0,*b),P(h1,*a),r*.6,E2);q.stab(P(h1,*a),P(h1,*b),r*.7,E)
for h,b in((1.08,1.62),(2.2,.86)): q.kiste(0,0,h+.08,b,b,.12,'#6f5238');q.kiste(0,0,h+.2,b*.92,b*.92,.1,E2)
for a in range(4):
    R=Matrix.Rotation(a*pi/2,4,'Z');q.m=R;L=[(.86*c(pi*i/10),-1.0+.12*s(pi*i/10),.28+.82*s(pi*i/10)) for i in range(11)]
    for u,v in zip(L,L[1:]): q.stab(u,v,.05,E2)
q.m=Matrix();q.kiste(0,0,5.86,.3,.3,.14,'#6f5238');q.dreh([(.13,6.),(.12,6.2),(0,6.32)],E,8);q.stab((0,0,6.3),(0,0,6.75),.02,E)
CR='#efe3c8';zeile(q,[(-5.1,1.25,2.35,CR),(-3.75,1.35,2.55,'#ece0c6'),(3.75,1.35,2.5,'#f1e6ce'),(5.1,1.25,2.3,'#e9dcc0')],-.3,et=4,ach=4,dach='mansarde',tuer='#2f5d50')
zeile(q,[(-3.0,1.1,1.9,'#e6dac2'),(3.0,1.1,1.95,'#e8dcc4'),(-1.9,1.1,1.7,'#eadfc9'),(1.9,1.1,1.75,'#e4d8bf')],3.6,et=3,ach=3,dach='mansarde')
for x in(-2.35,2.35): q.mitte=x;q.dreh([(.09,-.2),(.09,.12),(.045,.18),(.03,1.25),(.07,1.3)],'#2f4f4a',8,x,-1.5);q.dreh([(.06,1.3),(.12,1.55),(.13,1.58),(.02,1.72)],'#fff1b8',6,x,-1.5);q.kugel(x,-1.5,1.75,.03,'#2f4f4a',u=5,vv=4)
q.fertig(20)
# ---- Rom
q=Teil('rom');AX,BY,NB=2.55,1.75,32;T1='#e3cfa6';T2='#cbb186'
def ell(w,k,z): return Vector((AX*k*c(w),BY*k*s(w),z))
q.dreh([(0,.06),(1.08,.06),(1.1,0)],'#d6c39c',NB,sx=AX,sy=BY)
for i in range(NB):
    w0,w1=2*pi*i/NB,2*pi*(i+1)/NB;wm=(w0+w1)/2;vorn=-c(wm-4.1);hoch=(c(wm-4.35)<.62);st=4 if hoch else 2;k=1 if hoch else .86
    for t in range(st):
        z=.06+t*.56;hh=.56 if t<3 else .6;A,B,C,D=ell(w0,k,z),ell(w1,k,z),ell(w1,k,z+hh),ell(w0,k,z+hh);q.fl([q.v(p) for p in(A,B,C,D)],T1,1-.04*((i*7+t*3)%4));m=(A+B)/2;re=(B-A).normalized();no=re.cross(Vector((0,0,1)))
        if t<3: q.bogen(m.x,m.y,z+.05,.27*k,.4,'#6b4f36',re=re,n=5)
        else: q.kiste(m.x+no.x*.0,m.y+no.y*.0,z+.22,.1,.1,.14,'#7a5d40')
        q.stab(ell(w0,k*1.012,z),ell(w0,k*1.012,z+hh),.035,'#f0dfba');q.stab(ell(w0,k*1.02,z+hh),ell(w1,k*1.02,z+hh),.04,'#f0dfba')
    z=.06+(st*.56 if st<4 else 3*.56+.6);q.fl([q.v(p) for p in(ell(w0,k,z),ell(w1,k,z),ell(w1,k-.13,z),ell(w0,k-.13,z))],T1);q.fl([q.v(p) for p in(ell(w0,k-.13,z),ell(w1,k-.13,z),ell(w1,k-.16,.9),ell(w0,k-.16,.9))],T2)
    for t in range(4): a=.7-t*.13;q.fl([q.v(p) for p in(ell(w0,a+.13,1.0-t*.2),ell(w1,a+.13,1.0-t*.2),ell(w1,a,.8-t*.2),ell(w0,a,.8-t*.2))],T2,1-.08*(t%2))
q.mitte=-4.1;X=-4.1
for x,b in((-1.02,.42),(-.42,.3),(.42,.3),(1.02,.42)): q.kiste(X+x,-.2,-.7,b,.8,2.2 if abs(x)<.9 else 1.95,T1)
q.kiste(X,-.2,1.5,2.5,.8,.12,'#f0dfba');q.kiste(X,-.2,1.62,2.35,.74,.62,T1);q.kiste(X,-.2,2.24,2.5,.84,.1,'#f0dfba');q.kiste(X,-.58,1.72,1.0,.03,.4,'#cbb186')
for sx in(-1,1): q.kiste(X+sx*.72,-.2,1.05,.6,.8,.45,T1);q.bogen(X+sx*.72,-.595,-.02,.34,1.0,'#6b4f36',rahmen='#f0dfba')
q.bogen(X,-.595,-.02,.56,1.42,'#8a6d4a',rahmen='#f0dfba')
for x in(-1.2,-.42,.42,1.2): saeule(q,X+x,-.72,-.02,1.5,.06)
for x,h in((3.55,1.7),(3.95,1.7),(4.35,1.7),(4.85,1.0)): q.mitte=4.1;q.kiste(x,.2,-.7,.3,.3,.75,'#e8dcc2');saeule(q,x,.2,.05,h,.085)
q.mitte=4.1;q.kiste(3.95,.2,1.75,1.12,.3,.16,'#f0dfba');q.giebel(3.95,.2,1.91,1.12,.26,.26,T1)
# Petersdom weit hinten
q.m=Matrix.Translation((-4.6,-2.6,-.1))@Matrix.Scale(1.5,4);q.mitte=-.25;q.kiste(2.9,5.2,-.7,2.6,.8,2.2,'#e8dcc2');q.dreh([(.72,1.5),(.72,2.1),(.8,2.14),(.74,2.5),(.55,2.95),(.25,3.25),(.16,3.3),(.16,3.55),(0,3.75)],'#b9c4c8',18,2.9,5.2);[q.kiste(2.9+.74*c(w_),5.2+.74*s(w_),1.55,.05,.05,.5,'#fff') for w_ in [2*pi*i/16 for i in range(16)]]
q.fertig(15)
# ---- Venedig
q=Teil('venedig')
def palazzo(x,y,b,h,f,etagen,ach,spitz=.6):
    q.mitte=x;q.kiste(x,y,-.7,b,1.0,h+.7,f);q.kiste(x,y,h,b+.14,1.14,.1,'#f2e6cf');q.giebel(x,y,h+.1,b+.1,1.1,.34,ZI,True);q.kiste(x,y,0,b+.04,1.04,.2,'#d8d0c0')
    for e in range(etagen):
        z=.35+e*(h-.35)/etagen;q.kiste(x,y-.52,z-.08,b*.94,.08,.05,'#f7efdd')
        for i in range(ach): xx=x-b/2+b*(i+.5)/ach;q.bogen(xx,y-.5,z,b/ach*.52,(h-.35)/etagen*.76,'#39505f' if (e or i!=ach//2) else '#5b3d2a',spitz,rahmen='#fbf4e4')
palazzo(-2.3,.5,1.5,2.6,'#d98f6a',3,4);palazzo(-.75,.6,1.4,3.1,'#ecc787',3,4);palazzo(2.75,.5,1.3,2.75,'#c9705a',3,4);palazzo(-3.95,.5,1.3,2.3,'#e6b48c',3,3);palazzo(-5.1,.6,.9,2.7,'#c98a6a',3,2);palazzo(4.0,.55,1.1,2.35,'#efd3a0',3,3);palazzo(5.1,.5,.95,2.8,'#d98f6a',3,2)
q.mitte=1.05
L=[(-1.0+2.0*i/12,.15+.95*s(pi*i/12)) for i in range(13)];x0=1.05
for sy in(-.55,.55):
    for (a,h),(b,g) in zip(L,L[1:]): V=[q.v((x0+a,sy,h+.1)),q.v((x0+b,sy,g+.1)),q.v((x0+b,sy,g+.42)),q.v((x0+a,sy,h+.42))];q.fl(V if sy<0 else V[::-1],'#f4ead6');q.stab((x0+a,sy,h+.46),(x0+b,sy,g+.46),.05,'#fffaf0')
for (a,h),(b,g) in zip(L,L[1:]): q.fl([q.v((x0+a,-.55,h+.14)),q.v((x0+b,-.55,g+.14)),q.v((x0+b,.55,g+.14)),q.v((x0+a,.55,h+.14))],'#cdbfa6');q.fl([q.v((x0+a,.55,h+.1)),q.v((x0+b,.55,g+.1)),q.v((x0+b,-.55,g+.1)),q.v((x0+a,-.55,h+.1))],'#a99a80')
# Bogengang auf der Bruecke
for sy in(-.38,.38):
    for i in range(-4,5):
        if i==0: continue
        x=x0+i*.2;g=.15+.95*math.cos(max(-1,min(1,i*.2))*pi/2)+.14;q.kiste(x,sy,g,.17,.2,.4,'#f4ead6');q.bogen(x,sy-.1,g+.03,.11,.3,'#8a6a4e',n=5)
for i in range(-4,5):
    a_,b_=x0+i*.2-.1,x0+i*.2+.1;f_=lambda v:.15+.95*math.cos(max(-1,min(1,v-x0))*pi/2)+.54
    for sy in(-1,1): q.fl([q.v(p) for p in [(a_,sy*.52,f_(a_)),(b_,sy*.52,f_(b_)),(b_,0,f_(b_)+.2),(a_,0,f_(a_)+.2)][::sy*-1]],ZI)
q.kiste(x0,0,1.24,.36,1.12,.62,'#fbf5e8');q.bogen(x0,-.565,1.26,.22,.5,'#8a6a4e',rahmen='#fff');q.giebel(x0,0,1.86,.44,1.16,.2,ZI)
q.mitte=-1.0;q.kiste(-1.0,3.4,-.7,.62,.62,4.3,'#a4523c');q.kiste(-1.0,3.4,3.6,.7,.7,.08,'#fff');q.kiste(-1.0,3.4,3.68,.6,.6,.5,'#f4ead6');[q.bogen(-1.0+d,3.09,3.72,.12,.36,DU) for d in(-.18,0,.18)];q.kiste(-1.0,3.4,4.18,.66,.66,.3,'#a4523c');q.kiste(-1.0,3.4,4.48,.62,.62,.95,'#7fb09a',.03);q.kugel(-1.0,3.4,5.45,.05,'#e8b83a',u=6,vv=4)
zeile(q,[(-2.9,1.1,2.9,'#e0a37c'),(.5,1.1,2.5,'#e9c79a'),(1.7,1.1,2.8,'#d9896c'),(2.9,1.1,3.1,'#efd6a8'),(-4.1,1.1,2.7,'#e8c08e')],3.3,et=3,ach=3,laden='#4f7d5f')
for x in(-1.9,-1.55,2.2): 
    q.mitte=x
    for k in range(7): q.dreh([(.05,k*.2),(.05,k*.2+.2)],('#c8372d','#fff')[k%2],6,x,-1.25)
    q.kugel(x,-1.25,1.45,.075,'#e8b83a',u=8,vv=5)
q.fertig()
q=Teil('gondel');n=16
R=[]
for i in range(n+1):
    t=i/n*2-1;b=.3*(1-abs(t)**2.4)+.012;h=.12+.62*abs(t)**5+.1*t*t;R.append([q.v((t*1.75,-b,h+.16)),q.v((t*1.75,-b*.55,h-.06 if abs(t)<.9 else h)),q.v((t*1.75,b*.55,h-.06 if abs(t)<.9 else h)),q.v((t*1.75,b,h+.16)),q.v((t*1.75,b*.8,h+.1)),q.v((t*1.75,-b*.8,h+.1))])
for A,B in zip(R,R[1:]):
    for k in range(6): q.fl([A[k],B[k],B[(k+1)%6],A[(k+1)%6]],('#1d222b','#15191f','#1d222b','#c9a24a','#7a3b2c','#c9a24a')[k])
q.kiste(1.72,0,.98,.05,.03,.34,'#d9dde2');[q.kiste(1.8,0,1.0+.055*k,.14,.025,.03,'#d9dde2') for k in range(5)];q.kiste(.15,0,.24,.36,.34,.12,'#b3262b');q.kiste(-.12,0,.24,.09,.36,.4,'#8c1c22');q.fertig()
# ---- Florenz
q=Teil('florenz');q.mitte=0;W='#f4ecdc';G='#7c9a86'
q.kiste(-.3,.4,-.7,3.0,1.5,2.4,W);q.giebel(-.3,.4,1.7,3.1,1.6,.42,ZI,True);q.dreh([(1.35,0),(1.35,2.1),(1.42,2.12),(1.42,2.2),(1.2,2.2)],W,8,1.05,.3,w0=pi/8);q.dreh([(1.2,2.2),(1.2,2.75),(1.3,2.78),(1.3,2.88),(1.2,2.9)],W,8,1.05,.3,w0=pi/8)
K=[(1.2*c(a)**.9 if a<1.45 else .2,2.9+1.45*s(a)) for a in [i*1.45/9 for i in range(10)]];q.dreh(K+[(.2,4.36)],'#c4552f',8,1.05,.3,w0=pi/8)
for i in range(8):
    w=pi/8+i*pi/4
    for (r,z),(r2,z2) in zip(K,K[1:]): q.stab((1.05+r*c(w),.3+r*s(w),z),(1.05+r2*c(w),.3+r2*s(w),z2),.045,'#fbf4e6')
    w+=pi/8;q.dreh([(0,0),(.2,0),(.2,.02)],'#4b5b63',10,0,0) if 0 else q.bogen(1.05+1.115*c(w),.3+1.115*s(w),2.32,.34,.36,'#4b5b63',n=8,rahmen=G,re=(-s(w),c(w),0));q.bogen(1.05+1.25*c(w),.3+1.25*s(w),.9,.22,.8,'#4b5b63',.7,rahmen=G,re=(-s(w),c(w),0))
q.dreh([(.24,4.34),(.24,4.75),(.3,4.78),(.02,5.15)],W,8,1.05,.3);q.kugel(1.05,.3,5.2,.08,'#e8b83a',u=8,vv=6)
for z in(.35,.75,1.2,1.6): q.kiste(-.3,-.36,z,3.0,.03,.05,G)
for i in range(4): q.bogen(-1.5+i*.55,-.36,.45,.2,.95,'#4b5b63',.7,rahmen=G)
q.mitte=-2.35;q.kiste(-2.35,-.1,-.7,.86,.86,4.6,'#f3dfd0')
for z in(.9,1.8,2.7,3.6): q.kiste(-2.35,-.1,z,.93,.93,.07,G)
for z,h in((1.95,.6),(2.85,.65)): 
    for d in(-.18,.18): q.bogen(-2.35+d,-.53,z,.17,h,'#4b5b63',.7,rahmen='#e0a996')
q.kiste(-2.35,-.1,3.9,1.02,1.02,.14,'#f7ead9');q.kiste(-2.35,-.1,4.04,.8,.8,.12,ZI,.3)
q.mitte=4.25;X=4.25;BS='#cfae7c';q.kiste(X,.6,-.7,1.7,1.2,2.6,BS);q.kiste(X,.6,1.9,1.9,1.4,.42,BS);[q.kiste(X-.84+i*.24,-.06,2.32,.14,.14,.14,BS) for i in range(8)];q.kiste(X-.1,.3,2.32,.36,.36,1.5,BS);q.kiste(X-.1,.3,3.82,.52,.52,.3,BS);[q.kiste(X-.1+d,.08,4.12,.1,.08,.1,BS) for d in(-.2,0,.2)];q.kiste(X-.1,.3,4.12,.3,.3,.3,BS);q.kiste(X-.1,.3,4.42,.36,.36,.36,'#8a5a48',.05)
for e in(0,1): [q.bogen(X-.6+i*.3,0,.75+e*.62,.15,.34,DU,rahmen='#f0dfba') for i in range(5)]
q.bogen(X-.2,0,0,.3,.6,'#5b3d2a',rahmen='#f0dfba')
for i in range(9): q.bogen(X-.8+i*.2,-.1,1.92,.13,.2,'#8a6d4a')
q.mitte=-4.2;zeile(q,[(-4.3,1.0,1.7,'#eec58b'),(-5.2,.9,2.0,'#e6b27a')],.2,et=3,ach=3,laden='#5d7a56');zeile(q,[(-3.4,1.1,1.6,'#f0d09a'),(-.6,1.1,1.8,'#e8bd85'),(3.0,1.0,1.7,'#efcb95')],3.2,et=2,ach=3,laden='#5d7a56')
q.fertig(25)
# ---- Genua: das Piratenschiff im Alten Hafen
q=Teil('genua');n=14;R=[]
for i in range(n+1):
    t=i/n;x=-1.9+3.8*t;b=.62*math.sin(min(1,(1-t)*2.6+.02)*pi/2)*(0.86+.14*t);auf=.28*t**3+.75*max(0,.32-t)/.32*(1 if t<.32 else 0)*.9;R.append([(x,-b*.35,.02),(x,-b*.92,.42),(x,-b,.8),(x,-b*.93,1.05+auf)])
C=['#5b3520','#7c4a28','#a5672f','#5b3520'];V=[[q.v(p) for p in L]+[q.v((p[0],-p[1],p[2])) for p in L[::-1]] for L in R]
for A,B in zip(V,V[1:]):
    for k,f in((0,0),(1,1),(2,2),(4,2),(5,1),(6,0),(7,3),(3,-1)): q.fl([A[k],B[k],B[(k+1)%8],A[(k+1)%8]],'#c99a5b' if f<0 else C[f])
q.fl(V[0][::-1],'#7c4a28');q.fl(V[-1],'#7c4a28')
for sy in(-1,1):
    for A,B in zip(R,R[1:]): q.stab((A[2][0],sy*(abs(A[2][1])+.01),A[2][2]),(B[2][0],sy*(abs(B[2][1])+.01),B[2][2]),.035,'#e2b13c');q.stab((A[3][0],sy*abs(A[3][1]),A[3][2]),(B[3][0],sy*abs(B[3][1]),B[3][2]),.04,'#e2b13c')
    for i in range(6): q.kiste(-1.1+i*.42,sy*.6,.52,.17,.05,.16,'#2c1a10')
for j in range(3): q.bogen(-1.905,-.28+j*.28,1.18,.17,.3,'#ffd977',re=(0,-1,0),rahmen='#e2b13c')
q.stab((1.75,0,1.2),(2.75,0,1.75),.05,'#6b4426',6,.03);q.kugel(2.0,0,1.05,.13,'#e2b13c',1,.7,1.5,8,6)
for x,h in((-1.15,2.7),(0,3.6),(1.1,3.0)):
    q.stab((x,0,.9),(x,0,h+.7),.055,'#6b4426',6,.03);m=.62*h/3.2
    for z,b in((1.75*h/3.2+.15,1.),(2.75*h/3.2+.15,.78)):
        q.stab((x,-b*.95,z+m*.5),(x,b*.95,z+m*.5),.035,'#6b4426',5);S=[[q.v((x+.24*s(pi*u/4)*(1-.2*abs(j)),j*b*(.86+.1*(1-u/4)),z+m*.5-u/4*m*1.15)) for j in(-1,-.5,0,.5,1)] for u in range(5)]
        for A,B in zip(S,S[1:]):
            for k in range(4): q.fl([A[k],A[k+1],B[k+1],B[k]],'#f6ecd4');
        S=[[q.v((x+.24*s(pi*u/4)*(1-.2*abs(j))-.012,j*b*(.86+.1*(1-u/4)),z+m*.5-u/4*m*1.15)) for j in(-1,-.5,0,.5,1)] for u in range(5)]
        for A,B in zip(S,S[1:]):
            for k in range(4): q.fl([B[k],B[k+1],A[k+1],A[k]],'#e9dcbd')
    F=[q.v(p) for p in((x,0,h+.68),(x-.45,.02,h+.6),(x-.42,0,h+.42),(x,0,h+.44))];q.fl(F,'#c8372d');q.fl([q.v(p.co.copy()) for p in F[::-1]],'#c8372d')
    for sy in(-1,1): q.stab((x-.25,sy*.6,1.1),(x,0,h),.012,'#4a3423',3);q.stab((x+.2,sy*.58,1.1),(x,0,h),.012,'#4a3423',3)
q.fertig(30)
q=Teil('genua-stadt');FG=['#e98d6b','#f0c06d','#e7a08c','#f3d79a','#d9775c','#efb27c','#e8c9a0','#cf8a72'];random.seed(8)
for r_,(y_,n_,h0) in enumerate(((.2,11,2.2),(1.8,10,2.9),(3.4,9,3.7))):
    for i in range(n_): b_=1.02;x_=-5.4+i*(10.8/(n_-1));haus(q,x_,y_,b_,h0+random.random()*.55,FG[(i*3+r_*2)%8],3 if r_==0 else 4,3,dach='first' if (i+r_)%3 else 'flach',laden='#4f7d5f' if i%2 else '#5b7f9a',dh=.3)
q.mitte=-4.4;X=-4.4;q.kiste(X,-1.2,-.7,1.0,.9,1.0,'#cbb186');q.kiste(X,-1.2,.3,.5,.5,1.7,'#e8dcc2');q.kiste(X,-1.2,2.0,.68,.68,.1,'#fff');q.kiste(X,-1.2,2.1,.38,.38,1.2,'#e8dcc2');q.kiste(X,-1.2,3.3,.54,.54,.08,'#fff');q.dreh([(.15,3.38),(.15,3.7),(.18,3.72),(0,3.95)],'#ffe9a3',10,X,-1.2);q.kiste(X,-1.47,1.2,.24,.02,.36,'#fff');q.kiste(X,-1.485,1.26,.07,.02,.24,'#c8372d');q.kiste(X,-1.487,1.35,.2,.02,.07,'#c8372d')
q.fertig(25)
# ---- Hamburg: Elbphilharmonie und eine Hafenbarkasse
q=Teil('hamburg');q.kiste(0,.4,-.7,3.5,1.7,2.2,'#a4523c')
for z in range(4):
    for i in range(12): q.kiste(-1.6+i*.29,-.46,.16+z*.34,.11,.03,.17,'#4a2c26')
q.kiste(0,.4,1.5,3.35,1.6,.14,'#e9f1f5');n=22;ho=lambda x:1.35+.34*abs(s((x+1.75)*2.05))+.42*max(0,x/1.75)**2+.2*max(0,-x/1.75)
for k in range(n):
    a,b=-1.75+3.5*k/n,-1.75+3.5*(k+1)/n;A,B=1.64+ho(a),1.64+ho(b)
    for y,o in((-.45,1),(1.25,-1)): V=[q.v((a,y,1.64)),q.v((b,y,1.64)),q.v((b,y,B)),q.v((a,y,A))];q.fl(V[::o],('#7fb4d0','#98c8de','#6ba3c2')[k%3])
    q.fl([q.v((a,-.5,A)),q.v((b,-.5,B)),q.v((b,1.3,B)),q.v((a,1.3,A))],'#f7fbfd');q.stab((a,-.47,A),(b,-.47,B),.035,'#fff')
    for z in range(5):
        h=1.7+z*.3
        if h+.2<min(A,B): q.kiste((a+b)/2,-.46,h,3.5/n*.62,.02,.18,'#d9eef8' if (k*3+z*5)%4 else '#fff3c4')
for x in(-1.75,1.75): A=1.64+ho(x);V=[q.v((x,-.45,1.64)),q.v((x,1.25,1.64)),q.v((x,1.25,A)),q.v((x,-.45,A))];q.fl(V if x>0 else V[::-1],'#86b9d3')
def speicher(x,b,h,et):
    q.mitte=x;q.kiste(x,.6,-.7,b,1.3,h+.7,'#9c4a36');q.giebel(x,.6,h,b+.08,1.4,.5,'#6f9a8a',True);q.kiste(x,-.02,-.7,b*.3,.2,h+1.0,'#b0563e');q.giebel(x,.0,h+.3,b*.34,.3,.42,'#6f9a8a');q.kiste(x,-.13,h+.2,.05,.3,.05,'#2b2f36')
    for e in range(et):
        z=.2+e*(h-.2)/et;q.kiste(x,-.06,z-.07,b+.02,.04,.035,'#e8dcc2');q.kiste(x,-.13,z,b*.14,.02,.34,'#3f6b5c')
        for d in(-.4,-.24,.24,.4): q.bogen(x+d*b,-.05,z,b*.085,.32,DU,rahmen='#e8dcc2')
speicher(-3.05,1.6,2.3,4);speicher(-4.75,1.6,2.5,4);speicher(3.05,1.6,2.45,4);speicher(4.75,1.6,2.25,4)
q.mitte=-2.2;X=-2.2;q.kiste(X,4.2,-.7,.95,.95,3.2,'#a4523c');q.kiste(X,4.2,2.5,1.05,1.05,.1,'#6f9a8a');q.kiste(X,4.2,2.6,.78,.78,.7,'#5f8a7c');q.kiste(X,3.8,2.72,.4,.03,.4,'#fff');q.dreh([(.42,3.3),(.42,3.9),(.52,3.94),(.4,4.2),(.18,4.4),(.12,4.8),(0,5.5)],'#6f9a8a',12,X,4.2);[q.stab((X+.44*c(w_),4.2+.44*s(w_),3.3),(X+.44*c(w_),4.2+.44*s(w_),3.92),.03,'#e8dcc2') for w_ in [2*pi*i/10 for i in range(10)]]
for x in(3.0,4.3): # Hafenkraene
    q.mitte=x;K_='#3f7ea6';[q.stab((x+a*.34,4.6+b_*.3,-.5),(x+a*.24,4.6+b_*.2,2.7),.05,K_) for a in(-1,1) for b_ in(-1,1)];q.kiste(x,4.6,2.7,.62,.6,.4,'#e24b3a');q.stab((x,4.6,3.0),(x-1.1,4.4,4.5),.06,K_);q.stab((x,4.6,3.1),(x+.5,4.6,3.6),.05,K_);q.stab((x+.5,4.6,3.6),(x-1.1,4.4,4.5),.015,'#2b2f36');q.stab((x-1.1,4.4,4.5),(x-1.1,4.4,3.2),.012,'#2b2f36')
q.fertig(25)
q=Teil('barkasse');R=[]
for i in range(11): t=i/10*2-1;b=.34*(1-max(0,t)**3)*(1-.25*max(0,-t)**4)+.01;R.append([q.v((t*1.05,-b,.42+.1*max(0,t))),q.v((t*1.0,-b*.6,0)),q.v((t*1.0,b*.6,0)),q.v((t*1.05,b,.42+.1*max(0,t)))])
for A,B in zip(R,R[1:]):
    for k in range(4): q.fl([A[k],B[k],B[(k+1)%4],A[(k+1)%4]],('#1f5f8f','#a5332a','#1f5f8f','#d9b27a')[k])
q.fl(R[0][::-1],'#1f5f8f');q.kiste(-.2,0,.42,.95,.44,.34,'#fff');[q.kiste(-.55+i*.24,0,.52,.15,.46,.17,'#4d7f9e') for i in range(4)];q.kiste(-.2,0,.76,1.08,.52,.05,'#e24b3a');q.dreh([(.06,.8),(.06,1.05)],'#ffc83d',8,-.45,0);q.fertig()
# ---- Danzig: Krantor
q=Teil('danzig')
for x in(-.82,.82):
    q.dreh([(.62,0),(.6,2.15),(.68,2.2),(.68,2.36),(.6,2.38)],'#a9503a',18,x,0);q.dreh([(.7,2.38),(.34,3.1),(0,3.35)],'#7a3f30',18,x,0)
    for z in(.7,1.5):
        for w in(-1.9,-1.25): q.bogen(x+.6*c(w),.6*s(w),z,.17,.34,'#2f2a2a',re=(-s(w),c(w),0))
q.kiste(0,.15,0,1.1,.9,1.0,'#8f4434');q.bogen(0,-.31,0,.62,.85,'#2f2522')
for z,v in((1.0,0),(1.8,.16),(2.6,.34)): q.kiste(0,-.1-v/2,z,1.02,1.2+v,.8,'#5a3d2b');q.kiste(0,-.1-v/2,z,1.1,1.28+v,.08,'#3e2a1e');[q.kiste(-.42+i*.21,-.71-v,z+.08,.03,.03,.72,'#6f4d37') for i in range(5)]
q.giebel(0,-.28,3.4,1.3,1.9,1.15,'#4a3024');q.stab((0,-1.1,3.3),(0,-1.1,1.9),.02,'#d8c9a5',4);q.kiste(0,-1.1,1.6,.34,.3,.3,'#c08a4a')
zeile(q,[(-3.7,.86,2.4,'#d98a5f'),(-4.6,.86,2.15,'#f0dcb0',dict(dach='stufe')),(-5.45,.8,2.45,'#9fb79a'),(4.72,.8,2.6,'#c9705a',dict(dach='stufe')),(5.45,.78,2.2,'#dfe6e0')],.4,t=.9,et=3,ach=3,dach='schweif')
BK='#b0563e';X=-3.3;q.mitte=X;q.kiste(X,3.7,-.7,1.5,1.4,6.0,BK);q.giebel(X,3.7,5.3,1.5,1.45,.62,'#8a4a3a',True);[q.kiste(X+a*.68,3.7+b_*.62,5.15,.2,.2,.8,BK) for a in(-1,1) for b_ in(-1,1)];[q.dreh([(.15,5.95),(0,6.4)],'#6f9a8a',4,X+a*.68,3.7+b_*.62,w0=.785) for a in(-1,1) for b_ in(-1,1)];[q.bogen(X+d,2.99,z_,.26,.95,DU,.7,rahmen='#e8dcc2') for d in(-.36,.36) for z_ in(2.6,4.0)];q.kiste(X,2.98,3.78,1.52,.05,.07,'#e8dcc2');q.kiste(X+2.6,4.0,-.7,3.7,1.3,4.1,BK);q.giebel(X+2.6,4.0,3.4,3.8,1.4,1.0,'#8a4a3a',True);[q.bogen(X+1.2+k_*.6,3.34,1.7,.28,1.4,DU,.7,rahmen='#e8dcc2') for k_ in range(6)]
# Rechtstaedtisches Rathaus: schlanker Turm mit gruener Spitze und goldener Figur
X=1.75;q.mitte=X;q.kiste(X,2.9,-.7,.92,.92,5.0,'#a9503a');[q.bogen(X+d,2.43,z_,.17,.6,DU,.6,rahmen='#e8dcc2') for d in(-.2,.2) for z_ in(2.7,3.45)];q.kiste(X,2.9,4.3,1.02,1.02,.08,'#e8dcc2');q.kiste(X,2.42,3.62+.42,.36,.03,.0,'#fff');[q.dreh([(.11,4.38),(.11,4.75),(0,5.05)],'#6f9a8a',6,X+a*.43,2.9+b_*.43) for a in(-1,1) for b_ in(-1,1)];q.dreh([(.36,4.38),(.36,4.85,'#a9503a'),(.42,4.88),(.24,5.2),(.2,5.25),(.2,5.6),(.25,5.62),(.13,5.85),(.12,6.1),(.05,6.5),(.0,7.2)],'#6f9a8a',8,X,2.9);q.kugel(X,2.9,7.2,.07,'#e8b83a',u=8,vv=5)
# Stockturm (altes Gefaengnis) mit Peinkammer davor
X=3.3;q.mitte=X;BR='#a4523c';q.kiste(X,1.25,-.7,1.35,1.2,4.5,BR);q.kiste(X,1.25,3.8,1.5,1.35,.12,'#e8dcc2');q.kiste(X,1.25,3.92,1.42,1.28,.34,BR)
for a in(-1,1):
    for b_ in(-1,1): q.dreh([(.02,3.45),(.17,3.7),(.17,4.4),(.21,4.42),(0,4.95)],'#8a4a3a',8,X+a*.7,1.25+b_*.62);q.dreh([(.171,3.7),(.171,4.4)],BR,8,X+a*.7,1.25+b_*.62)
A_=[(X-.68,.63,4.26),(X+.68,.63,4.26),(X+.68,1.87,4.26),(X-.68,1.87,4.26)];B_=[(X-.2,1.1,5.35),(X+.2,1.1,5.35),(X+.2,1.4,5.35),(X-.2,1.4,5.35)];VA=[q.v(t_) for t_ in A_];VB=[q.v(t_) for t_ in B_];[q.fl([VA[k_],VA[(k_+1)%4],VB[(k_+1)%4],VB[k_]],'#8a4a3a') for k_ in range(4)];q.dreh([(.17,5.35),(.17,5.62),(.23,5.64),(0,6.05)],'#6f9a8a',8,X,1.25);q.stab((X,1.25,6.0),(X,1.25,6.35),.012,'#2b2f36')
[q.bogen(X+d,.64,z_,.16,.34,'#2f2a2a',rahmen='#e8dcc2') for d in(-.36,0,.36) for z_ in(2.35,3.05)]
q.kiste(X,.15,-.7,1.7,1.0,2.35,'#b0563e');q.kiste(X,-.36,.78,1.74,.04,.06,'#e8dcc2');q.kiste(X,-.36,1.6,1.74,.05,.07,'#e8dcc2')
for d in(-.45,.45):
    q.kiste(X+d,-.32,1.65,.76,.08,.28,'#b0563e');q.kiste(X+d,-.32,1.93,.5,.08,.24,'#b0563e');q.giebel(X+d,-.32,2.17,.5,.08,.26,'#e8dcc2');[q.kiste(X+d+k_,-.36,z_,.05,.05,.13,'#efe6d2') for k_,z_ in((-.34,1.93),(.34,1.93),(-.22,2.17),(.22,2.17))];q.bogen(X+d,-.37,1.78,.16,.3,DU,rahmen='#efe6d2');q.giebel(X+d,.2,1.6,.78,1.0,.55,'#8a4a3a')
[q.bogen(X+d,-.355,z_,.17,.42,DU,rahmen='#efe6d2') for d in(-.58,-.25,.25,.58) for z_ in(1.0,)];[q.bogen(X+d,-.355,.28,.17,.36,DU,rahmen='#efe6d2') for d in(-.58,.58)];q.bogen(X,-.355,0,.42,.7,'#2f2522',rahmen='#efe6d2')
for x,f,h in((-2.75,'#e3b45c',2.2),(-1.9,'#7fa58c',2.5),(1.95,'#d77a62',2.45),):
    q.mitte=x;q.kiste(x,.4,-.7,.8,.9,h+.7,f)
    for k in range(4): q.kiste(x,.0,h+k*.16,.8-k*.2,.1,.16,f)
    q.giebel(x,.45,h,.8,.8,.62,ZI);q.kugel(x,.0,h+.72,.06,'#f7efdd',u=6,vv=4)
    for e in range(3): [q.kiste(x+d,-.06,.55+e*.56,.16,.03,.32,'#fdf8ea') for d in(-.22,0,.22)];[q.kiste(x+d,-.075,.57+e*.56,.12,.03,.28,'#40586a') for d in(-.22,0,.22)]
    q.bogen(x,-.05,0,.2,.42,'#5b3d2a',rahmen='#fdf8ea')
q.fertig(30)
# ---- Sylt: Leuchtturm, Friesenhaus, Strandkoerbe
q=Teil('sylt');x=-1.5;q.mitte=x;q.dreh([(.62,0),(.52,1.5,'#fdfdfb'),(.48,2.1,'#2b2f36'),(.42,3.2,'#fdfdfb'),(.6,3.25,'#2b2f36'),(.6,3.32,'#2b2f36'),(.34,3.32,'#2b2f36'),(.34,3.72,'#ffe9a3'),(.42,3.74,'#2b2f36'),(.0,4.12,'#2b2f36')],'#fff',20,x,.3)
for i in range(12): w=2*pi*i/12;q.stab((x+.57*c(w),.3+.57*s(w),3.3),(x+.57*c(w),.3+.57*s(w),3.52),.014,'#2b2f36',4)
q.bogen(x,-.31,0,.26,.55,'#2b2f36',rahmen='#d8dde0');[q.bogen(x,.3-.5+z*.03,z,.13,.25,'#4a5f70') for z in(1.1,2.45)]
q.mitte=1.2;q.kiste(1.2,.7,-.7,2.0,1.1,1.45,'#a4523c');q.giebel(1.2,.7,.73,2.3,1.5,1.0,'#b49a6e',True);q.kiste(1.2,.35,.7,.6,.6,.5,'#a4523c');q.giebel(1.2,.35,1.2,.75,.8,.45,'#b49a6e');q.bogen(1.2,.145,0,.28,.6,'#2f6ea0',rahmen='#fff')
for d in(-.72,-.42,.42,.72): q.kiste(1.2+d,.14,.25,.2,.03,.32,'#fff');q.kiste(1.2+d,.125,.27,.15,.03,.28,'#40586a')
for X,Y,b in((4.6,.9,1.7),(-4.7,1.2,1.8)): # weitere Friesenhaeuser
    q.mitte=X;q.kiste(X,Y,-.7,b,1.0,1.35,'#fdfdfb' if X<0 else '#a4523c');q.giebel(X,Y,.63,b+.3,1.4,.95,'#b49a6e',True);q.kiste(X,Y-.35,.6,.5,.5,.42,'#fdfdfb' if X<0 else '#a4523c');q.giebel(X,Y-.35,1.02,.64,.7,.4,'#b49a6e');q.bogen(X,Y-.51,0,.24,.5,'#2f6ea0',rahmen='#fff');q.kiste(X+b*.3,Y,1.35,.16,.16,.4,'#a4523c')
    for d in(-.6,-.34,.34,.6): q.kiste(X+d,Y-.52,.2,.19,.03,.3,'#fff');q.kiste(X+d,Y-.535,.22,.14,.03,.26,'#40586a')
for i in range(7): # Lattenzaun
    x_=.1+i*.36;q.mitte=1.2;q.kiste(x_,-.62,-.2,.06,.04,.56,'#fff');q.kiste(x_+.1,-.6,.18,.36,.02,.04,'#fff') if i<6 else None
q.fertig(30)
q=Teil('strandkorb')
for f,y,z,b,t,h in(('#fdfdfb',0,0,.92,.7,.42),('#e9d9b4',.16,.42,.92,.4,.92)): q.kiste(0,y,z,b,t,h,f,.97)
q.kiste(0,-.02,.42,.78,.34,.1,'#2f78b5')
for i in range(6): q.kiste(-.325+i*.13,-.05,.52,.125,.03,.62,('#2f78b5','#fff')[i%2])
q.kiste(0,-.14,1.2,.92,.42,.16,'#e9d9b4');[q.kiste(-.38+i*.127,-.36,1.1,.127,.03,.17,('#2f78b5','#fff')[i%2]) for i in range(7)];[q.kiste(d,-.12,.42,.08,.44,.8,'#e9d9b4') for d in(-.42,.42)];q.fertig(20)
# ---- Salzburg
q=Teil('salzburg');n=26
def fels(x,y,r,h,col,oben):
    R=[]
    for j in range(8):
        t=j/7;R.append([q.v((x+(r*(1-t*.52)*(1+.2*noise.noise(Vector((3*c(2*pi*i/n),3*s(2*pi*i/n),t*3))))*c(2*pi*i/n)),y+(r*.62*(1-t*.5)*(1+.2*noise.noise(Vector((3*c(2*pi*i/n),3*s(2*pi*i/n),t*3+5))))*s(2*pi*i/n)),h*t**.8)) for i in range(n)])
    for j,(A,B) in enumerate(zip(R,R[1:])):
        for i in range(n): q.fl([A[i],A[(i+1)%n],B[(i+1)%n],B[i]],(('#6f9a55','#5f8b4b','#9a9a8c','#7ea062','#a5a497')[(i*3+j*5)%5]) if j<6 else '#7ea062')
    q.fl(R[-1],oben)
q.mitte=.35;fels(.35,.9,2.6,2.3,'#7ea062','#86a86a');z=2.25;F='#f1ead9'
q.kiste(.35,.9,z,2.1,1.0,.6,F);q.kiste(.15,.95,z+.6,1.35,.8,.55,F);q.giebel(.15,.95,z+1.15,1.45,.9,.35,'#8a8f92',True);q.kiste(1.05,.8,z,.55,.7,1.2,F);q.kiste(1.05,.8,z+1.2,.62,.78,.42,'#8a5a48',.1)
for x,y,h in((-.75,.6,1.0),(1.45,.55,.8),(-.35,.5,.75)): q.dreh([(.24,0),(.24,h),(.3,h),(0,h+.45,'#8a5a48')],F,12,x,y,z)
for i in range(9): q.kiste(-.5+i*.2,.39,z+.25,.07,.03,.14,DU)
for i in range(6): q.kiste(-.35+i*.2,.54,z+.8,.07,.03,.16,DU)
q.kiste(.35,.38,z-.1,2.5,.12,.32,F);[q.kiste(-.85+i*.2,.34,z+.22,.1,.1,.09,F) for i in range(13)]
G='#7fb09a';q.mitte=-1.5;q.kiste(-1.5,-.55,-.7,1.5,1.0,1.75,'#f6efe0');q.giebel(-1.5,-.55,1.05,1.6,1.1,.35,G,True)
for x in(-2.15,-.85): q.kiste(x,-.95,0,.46,.46,1.75,'#fbf5e8');q.kiste(x,-.95,1.75,.54,.54,.07,'#e2d6bd');q.dreh([(.24,1.82),(.29,1.98),(.2,2.14),(.09,2.24),(.1,2.34),(0,2.5)],G,12,x,-.95);q.bogen(x,-1.18,1.2,.16,.36,DU);q.bogen(x,-1.18,.35,.16,.36,DU)
q.dreh([(.4,1.1),(.4,1.5),(.46,1.52),(.38,1.78),(.2,1.95),(.09,2.0),(.09,2.15),(0,2.25)],G,16,-1.5,-.45);[q.bogen(-1.5+d,-1.05,0,.18,.45,'#5b4634',rahmen='#e2d6bd') for d in(-.3,0,.3)]
for x,f in((.15,'#f0c9a0'),(.8,'#cfe0d4'),(1.45,'#f3e2b0'),(2.1,'#e6b8a8')):
    haus(q,x,-.75,.62,1.25+.12*math.sin(x*5),f,3,3,t=.7,df='#9a5a48',dh=.3)
zeile(q,[(-3.0,.9,1.5,'#f3e2b0'),(-3.95,.9,1.7,'#e6b8a8'),(-4.9,.9,1.45,'#cfe0d4'),(2.95,.8,1.55,'#f6efe0'),(3.8,.8,1.35,'#f0c9a0'),(4.65,.8,1.6,'#d8dfe8')],-.6,t=.8,et=3,ach=3,df='#8a5a48',dh=.34)
q.mitte=3.9;X=3.9;q.kiste(X,1.0,-.7,.7,.7,2.9,'#f6efe0');q.dreh([(.42,2.2),(.46,2.5),(.3,2.75),(.12,2.9),(.13,3.05),(0,3.35)],G,12,X,1.0);q.bogen(X,.64,1.5,.2,.45,DU,rahmen='#e2d6bd')
q.fertig(25)
# ---- Krakau: Marienkirche und Tuchhallen
q=Teil('krakau');K='#b3593f';q.mitte=-1.2
q.kiste(-1.2,.5,-.7,1.7,2.0,2.6,K);q.giebel(-1.2,.5,1.9,1.8,2.1,1.0,'#8a4a3a');
q.kiste(-1.95,-.5,0,.72,.72,3.6,K);q.kiste(-.45,-.5,0,.72,.72,3.0,K)
for z in(.9,1.8,2.7): q.kiste(-1.95,-.5,z,.78,.78,.06,'#e9d9bd');q.kiste(-.45,-.5,z,.78,.78,.06,'#e9d9bd')
q.dreh([(.42,3.6),(.42,4.05),(.47,4.07),(.34,4.15),(.0,5.55)],'#5f6b66',8,-1.95,-.5,w0=pi/8);[q.dreh([(.09,3.95),(.09,4.25),(0,4.75)],'#5f6b66',6,-1.95+.36*c(pi/4*i),-.5+.36*s(pi/4*i)) for i in range(8)];q.dreh([(.17,4.72),(.19,4.8),(.13,4.86)],'#e8b83a',10,-1.95,-.5)
q.dreh([(.4,3.0),(.42,3.25),(.3,3.45),(.15,3.55),(.15,3.72),(.2,3.75),(0,4.05)],'#5f6b66',8,-.45,-.5,w0=pi/8);q.kugel(-1.95,-.5,5.58,.06,'#e8b83a',u=6,vv=4)
for x in(-1.95,-.45):
    for z in(1.05,1.95,2.8): 
        if z<2.5 or x<-1: q.bogen(x,-.86,z,.2,.58,'#3b2c2c',.8,rahmen='#e9d9bd')
q.bogen(-1.2,-.5,.95,.5,1.35,'#5d88a5',.7,rahmen='#e9d9bd');q.bogen(-1.2,-.5,0,.46,.75,'#4a3020',.4,rahmen='#e9d9bd')
q.mitte=1.75;q.kiste(1.75,.2,-.7,2.7,1.1,1.85,'#f0d9a6');q.kiste(1.75,.2,1.15,2.8,1.2,.09,'#fff6e0');q.kiste(1.75,.2,1.24,2.6,.95,.34,'#f0d9a6')
for i in range(9): q.bogen(.6+i*.288,-.35,.08,.2,.62,'#6d4c36',rahmen='#fff6e0')
for i in range(10): q.kiste(.48+i*.283,-.3,1.58,.17,.12,.2,'#fff6e0',.5)
q.giebel(1.75,.25,1.56,2.5,.8,.4,'#a5513b',True);q.kiste(1.75,-.38,0,.72,.3,1.7,'#f6e4b8');q.giebel(1.75,-.38,1.7,.76,.34,.36,'#a5513b');q.bogen(1.75,-.53,0,.36,.8,'#5a3a28',rahmen='#fff6e0')
q.mitte=4.0;X=4.0;q.kiste(X,.5,-.7,.95,.95,3.9,K);[q.kiste(X,.5,z_,1.0,1.0,.06,'#e9d9bd') for z_ in(1.0,2.1,3.15)];[q.bogen(X,.02,z_,.24,.6,DU,.6,rahmen='#e9d9bd') for z_ in(1.3,2.35)];q.dreh([(.56,3.2),(.6,3.4),(.42,3.65),(.24,3.75),(.24,4.0),(.3,4.05),(.1,4.35),(0,4.75)],'#5f6b66',8,X,.5,w0=pi/8);q.stab((X,.03,2.95),(X,-.03,2.95),.2,'#e8b83a',16);q.stab((X,.03,2.95),(X,-.045,2.95),.17,'#fff',16);q.kiste(X,-.05,2.94,.02,.01,.14,'#2b2f36');q.kiste(X+.04,-.05,2.94,.1,.01,.02,'#2b2f36')
zeile(q,[(-3.2,.95,2.2,'#efcf8f'),(-4.2,.95,2.5,'#e6b7a0'),(-5.2,.95,2.1,'#cfdcc8'),(5.2,.9,2.3,'#f0dcb4')],.5,et=3,ach=3,dach='flach',df='#a5513b')
zeile(q,[(.4,1.05,2.3,'#e9c48d'),(1.5,1.05,2.6,'#dba78c'),(2.6,1.05,2.4,'#efe0bd'),(3.6,.9,2.2,'#cbd8d8')],3.6,et=3,ach=3,dach='flach',df='#a5513b')
for x_ in(-3.0,3.0): q.mitte=x_;q.stab((x_,-1.15,-.1),(x_,-1.15,1.2),.03,'#2f4f4a',6);q.kugel(x_,-1.15,1.3,.1,'#fff1b8',u=8,vv=6)
q.fertig(25)
# ---- Natur und Fahrzeuge
random.seed(4)
for name,t in(('baum1',((0,0,1.55,.72),(-.42,.1,1.25,.5),(.42,-.05,1.3,.52),(.1,-.3,1.15,.45))),('baum2',((0,0,1.9,.62),(.3,.1,1.45,.55),(-.32,-.05,1.4,.52)))):
    q=Teil(name);q.stab((0,0,-.05),(0,0,1.2),.11,'#8a6242',7,.07);q.stab((0,0,.75),(.3,0,1.15),.045,'#8a6242',5);q.art=6;[q.kugel(x,y,z,r,('#5fa84f','#6fb65a','#569a4a','#7cc064')[i] if name=='baum1' else ('#8abf4f','#79b049','#9acb5c')[i],1,1,.92,14,10,.34,i+1,.66) for i,(x,y,z,r) in enumerate(t)];q.fertig(180)
q=Teil('pinie');q.stab((0,0,-.1),(.08,0,1.7),.1,'#8a6242',7,.07);[q.stab((.08,0,1.55),(x_,y_,2.0),.045,'#8a6242',5) for x_,y_ in((.55,.1),(-.45,-.1),(.1,.4))];q.art=6;[q.kugel(x_,y_,z_,r_,f_,1.25,1.1,.5,14,8,.25,i,.6) for i,(x_,y_,z_,r_,f_) in enumerate(((.05,0,2.15,.75,'#4f8f4b'),(.6,.1,2.05,.5,'#5b9f55'),(-.55,-.05,2.08,.52,'#478645')))];q.fertig(180)
q=Teil('duene');q.art=3;n_=20;R=[]
for j in range(7): t_=j/6;R.append([q.v((2.4*(1-t_**1.5)*c(2*pi*i/n_)+.5*t_,1.2*(1-t_**1.4)*s(2*pi*i/n_),-.25+1.15*t_**.8*(1+.12*s(3*2*pi*i/n_)))) for i in range(n_)])
for j in range(6): [q.fl([R[j][i],R[j][(i+1)%n_],R[j+1][(i+1)%n_],R[j+1][i]],'#f0dba6') for i in range(n_)]
q.fertig(180)
q=Teil('kliff');q.art=3;n_=26;R=[]
for j in range(6): t_=j/5;R.append([q.v((-3+6*i/n_,.5*t_+.18*noise.noise(Vector((i*.6,t_*2,1))),-.4+1.9*t_*(.75+.3*noise.noise(Vector((i*.35,0,4)))+.1*s(i*.5)))) for i in range(n_+1)])
for j in range(5): [q.fl([R[j][i],R[j][i+1],R[j+1][i+1],R[j+1][i]],('#c98154','#d9966a','#c47a50','#b96f49','#9cb56a')[j]) for i in range(n_)]
B_=[q.v((-3+6*i/n_,2.2,.6)) for i in range(n_+1)];[q.fl([R[5][i],R[5][i+1],B_[i+1],B_[i]],'#9cb56a') for i in range(n_)]
q.fertig(60)
q=Teil('zypresse');q.stab((0,0,-.05),(0,0,.4),.07,'#7a5638',6);q.art=6;q.dreh([(0,.18),(.24,.4),(.3,.9),(.24,1.7),(.12,2.35),(0,2.75)],'#3f7a4b',9);q.fertig(60)
q=Teil('tanne');q.stab((0,0,-.05),(0,0,.5),.09,'#7a5638',6);q.art=6;[q.dreh([(0,.3+i*.5),(.72-i*.17,.34+i*.5),(.06,1.05+i*.52)],('#3f7f56','#478a5e','#529668','#5fa374')[i],10) for i in range(4)];q.fertig(30)
q=Teil('busch');q.art=6;[q.kugel(x,y,.2,r,f,1,1,.85,11,7,.3,i,.62) for i,(x,y,r,f) in enumerate(((0,0,.34,'#68ad55'),(.32,.05,.25,'#7bbd62'),(-.3,-.03,.27,'#5b9f4e')))];q.fertig(180)
for name,fb in(('blume1','#ff6b57'),('blume2','#ffc83d'),('blume3','#ffffff'),('blume4','#8f7ae0')):
    q=Teil(name);q.art=0
    for i,(x,y,h) in enumerate(((0,0,.42),(.16,.07,.32),(-.13,.1,.34),(.05,-.13,.27))):
        q.stab((x,y,-.02),(x*1.15,y*1.1,h),.013,'#4f9a4a',3);X,Y=x*1.15,y*1.1
        for k in range(6): w=k*pi/3+i;o=Vector((X,Y-.01,h+.025));A=[o+Vector((c(w+d)*r,s(w+d)*r*.8-.012*(r>.03),s(w+d)*r*.45+.012*(r>.06))) for d,r in((-.3,.03),(-.42,.082),(0,.108),(.42,.082),(.3,.03))];q.fl([q.v(p) for p in A],fb,1-.06*(k%2));q.fl([q.v(p) for p in A[::-1]],fb,.85)
        q.kugel(X,Y-.02,h+.04,.034,'#ffc83d' if fb!='#ffc83d' else '#a3480f',1,1,.8,5,4)
        a=[q.v(p) for p in((x,y,h*.3),(x+.11,y-.02,h*.55),(x+.02,y-.02,h*.5))];q.fl(a,'#5fae55');q.fl([q.v(p.co.copy()) for p in a[::-1]],'#5fae55')
    q.fertig(70)
import random as _r
q=Teil('kahlbaum');_z=_r.Random(4)
def ast(a,ri,l,r,tief):
    b=a+ri*l;q.stab(tuple(a),tuple(b),r,'#7d6250' if tief else '#6f5545',5 if tief<2 else 4,r*.62)
    if tief<3:
        for k in range(3 if tief<2 else 2):
            w=k*2.1+_z.random()*1.3+tief;n=(ri*(1.05 if tief else .95)+Vector((math.cos(w),math.sin(w),.28))*(.62+.2*_z.random())).normalized();ast(a+ri*l*(.72+.28*(k==0) if tief else .8+.1*k),n,l*(.62+.14*_z.random()),r*.58,tief+1)
q.art=0;ast(Vector((0,0,-.05)),Vector((.03,0,1)).normalized(),1.05,.1,0);q.fertig(60)
q=Teil('schneemann');q.art=0;q.kugel(0,0,.3,.36,'#fbfdff',1,1,.92,18,12,0,0,.9);q.kugel(0,0,.76,.26,'#fbfdff',1,1,.95,16,10,0,0,.92);q.kugel(0,0,1.13,.19,'#fdfeff',1,1,1,16,10,0,0,.94)
q.stab((0,-.17,1.12),(0,-.42,1.09),.035,'#f08a2c',7,.004);[q.kugel(d,-.172,1.19,.021,'#2b2f36',1,1,1,6,5) for d in(-.07,.07)];[q.kugel(0,-.25+.0*k,.7+.13*k,.024,'#2b2f36',1,1,1,6,5) for k in range(2)]
q.stab((.2,0,.82),(.56,-.04,1.06),.018,'#6f5545',4,.01);q.stab((-.2,0,.82),(-.56,-.04,1.0),.018,'#6f5545',4,.01);q.dreh([(.2,.93),(.225,.97),(.2,1.0)],'#c8372d',16);q.kiste(.12,-.21,.68,.09,.03,.28,'#c8372d')
q.dreh([(.2,1.27),(.2,1.29),(.13,1.3),(.125,1.47),(0,1.48)],'#2b2f36',14);q.dreh([(.133,1.31),(.133,1.35)],'#c8372d',14);q.fertig(40)
q=Teil('kuerbis');q.art=0
for i in range(8):
    w=i*math.pi/4;q.kugel(.11*math.cos(w),.11*math.sin(w),.15,.13,'#ef8a2b' if i%2 else '#f59b3c',1,1,1.12,8,7,0,0,.72)
q.stab((0,0,.27),(.03,0,.38),.028,'#6b7a3a',5,.018);q.fertig(60)
q=Teil('gras');q.art=0
for i in range(9):
    w=i*2.4;r=.03+.02*i;x,y=r*c(w),r*s(w);h=.24+.12*random.random();a=[q.v(p) for p in((x-.022,y,-.02),(x+.022,y,-.02),(x+.05*c(w),y+.04*s(w),h))];q.fl(a,'#74b85a' if i%2 else '#8ac96c');q.fl([q.v(p.co.copy()) for p in a[::-1]],'#74b85a')
q.fertig(0)
q=Teil('wolke');q.art=0;[q.kugel(x,y,z,r,'#ffffff',1.15,1,.8,14,10,.16,i,.92) for i,(x,y,z,r) in enumerate(((0,0,.1,.62),(.65,.05,0,.44),(-.66,0,0,.47),(.25,-.1,.32,.42),(-.28,.1,.3,.44),(1.1,0,-.1,.28),(-1.12,0,-.1,.28)))];q.fertig(180)
q=Teil('flugzeug');q.art=0;q.dreh([(0,-1.5),(.12,-1.42),(.26,-1.1),(.3,-.4),(.3,.5),(.2,1.2),(.07,1.7),(0,1.75)],'#ffffff',14);me=q.fertig(60);me.data.transform(Matrix.Rotation(-pi/2,4,'Y'))
q=Teil('fluegel');q.art=0
for sy in(-1,1):
    for x0,x1,x2,x3,y,z0,z1,f in((.45,-.15,-.55,-.3,1.75,-.06,.08,'#ff6b57'),(-1.2,-1.5,-1.75,-1.62,.62,.1,.14,'#ff6b57')):
        A=[(x0,0,z0),(x1,0,z0),(x2,sy*y,z1),(x3,sy*y,z1)];V=[q.v(p) for p in A]+[q.v((p[0],p[1],p[2]+.05)) for p in A];
        for k in((0,1,2,3),(7,6,5,4),(0,3,7,4),(1,0,4,5),(2,1,5,6),(3,2,6,7)): q.fl([V[i] for i in(k if sy>0 else k[::-1])],f)
    q.dreh([(.11,0),(.11,.4),(.08,.42)],'#d8e4ec',8,0,0) if 0 else q.stab((.35,sy*.72,-.1),(-.12,sy*.72,-.1),.1,'#dfe9f0',8,.075)
A=[(-1.15,0,.22),(-1.62,0,.16),(-1.85,0,.85),(-1.62,0,.85)];[q.fl([q.v((p[0],y,p[2])) for p in(A if y<0 else A[::-1])],'#ffc83d') for y in(-.03,.03)];[q.kiste(1.0-i*.24,sy*.285,.06,.1,.04,.11,'#3f7ea6') for i in range(9) for sy in(-1,1)];q.kiste(1.28,0,.1,.12,.3,.1,'#27506b');q.fertig(30)
q=Teil('camper');q.art=0;q.kiste(0,0,.3,2.3,1.0,.62,'#ff7d68');q.kiste(-.08,0,.92,2.1,.96,.62,'#fff8ea',.94);q.kiste(-.2,0,1.54,1.3,.7,.12,'#e9e2d2');q.kiste(0,-.505,.88,2.3,.02,.07,'#fff');[q.kiste(-.78+i*.52,-.475,1.03,.42,.03,.34,'#5e9cbc') for i in range(4)];[q.kiste(-.78+i*.52,.475,1.03,.42,.03,.34,'#5e9cbc') for i in range(4)];q.kiste(.96,0,1.02,.06,.8,.38,'#5e9cbc');q.kiste(1.14,0,.36,.08,.95,.12,'#e8e8e4');[q.kugel(1.16,d,.66,.09,'#fff1b8',.5,1,1,8,6) for d in(-.33,.33)]
q.fertig(30)
q=Teil('rad');q.art=0;[q.stab((0,-.09,0),(0,.09,0),r,f,14) for r,f in((.27,'#2f3338'),)];[q.stab((0,-.1,0),(0,.1,0),r,f,10) for r,f in((.14,'#e8e8e4'),)];q.fertig(30)
# ---- Tipp-Welt: Dinge zum Antippen und Mitfahren
import random
q=Teil('neptun');q.art=4;q.dreh([(.78,0),(.8,.1),(.74,.14),(.74,.3),(.82,.34),(.8,.4),(.68,.4),(.66,.3),(0,.3)],'#cdbfa6',12);q.art=8;q.dreh([(.67,.34),(0,.345)],'#7fb8d8',16);q.art=4;q.dreh([(.2,.3),(.16,.5),(.1,.62),(.3,.74),(.32,.8),(.14,.84),(.12,1.0),(.18,1.04),(0,1.05)],'#e4d3ae',10)
q.art=0;BZ='#4f6d5f';q.stab((-.07,0,1.04),(-.06,-.02,1.32),.045,BZ,7,.06);q.stab((.08,-.05,1.04),(.06,0,1.32),.045,BZ,7,.06);q.dreh([(.09,1.3),(.12,1.4),(.1,1.5),(.15,1.66),(.13,1.74),(.05,1.78)],BZ,9);q.kugel(0,-.01,1.86,.085,BZ,u=9,vv=7);q.dreh([(.09,1.9),(.1,1.96),(.07,1.93)],'#e8b83a',7);q.kugel(0,-.07,1.8,.055,'#5f7f70',1,.7,1.3,8,6);q.stab((.13,0,1.7),(.26,-.05,1.5),.035,BZ,6);q.stab((.26,-.05,1.5),(.33,-.1,1.66),.03,BZ,6);q.stab((-.13,0,1.7),(-.2,-.06,1.5),.035,BZ,6);q.stab((-.2,-.06,1.5),(-.13,-.14,1.4),.03,BZ,6);q.stab((.33,-.1,1.05),(.33,-.1,2.1),.016,'#e8b83a',6);q.stab((.25,-.1,2.08),(.41,-.1,2.08),.014,'#e8b83a',5);[q.stab((.33+d,-.1,2.08),(.33+d,-.1,2.26),.013,'#e8b83a',5,.004) for d in(-.08,0,.08)];q.kiste(0,.08,1.3,.2,.05,.4,'#5f7f70');q.fertig(50)
# Ausflugsschiff: Bug zeigt nach rechts, vorn freies Deck fuer die Familie (Deckhoehe .92)
q=Teil('schiff');q.art=0;n=26;R=[]
for i in range(n+1):
    t=i/n*2-1;b=1.12*(1-max(0,t-.25)**2.2*1.75)*(1-.12*max(0,-t)**6);b=max(b,.03);x_=t*4.1;bu=.42*max(0,t-.35)**2;R.append([q.v((x_+bu*.5,-b,1.05+bu)),q.v((x_+bu*.3,-b*.97,.62+bu*.8)),q.v((x_+bu*.1,-b*.9,.3+bu*.4)),q.v((x_-bu*.6,-b*.62,-.35)),q.v((x_-bu*.6,b*.62,-.35)),q.v((x_+bu*.1,b*.9,.3+bu*.4)),q.v((x_+bu*.3,b*.97,.62+bu*.8)),q.v((x_+bu*.5,b,1.05+bu)),q.v((x_+bu*.45,b*.94,1.05+bu)),q.v((x_+bu*.45,b*.94,.92+bu*.7)),q.v((x_+bu*.45,-b*.94,.92+bu*.7)),q.v((x_+bu*.45,-b*.94,1.05+bu))])
FA=('#ffffff','#1f5f8f','#a5332a','#a5332a','#a5332a','#1f5f8f','#ffffff','#f2f5f7','#f2f5f7','#c99a63','#f2f5f7','#f2f5f7')
for A,B in zip(R,R[1:]):
    for k in range(12): q.art=5 if k==9 else 0;q.fl([A[k],B[k],B[(k+1)%12],A[(k+1)%12]],FA[k])
q.art=0;q.fl(R[0][::-1],'#ffffff')
def reling(x0,x1,y,z,n_): # Gelaender
    for i in range(n_+1): x_=x0+(x1-x0)*i/n_;q.stab((x_,y,z),(x_,y,z+.42),.016,'#ffffff',6)
    for h in(.2,.42): q.stab((x0,y,z+h),(x1,y,z+h),.018 if h>.3 else .011,'#ffffff' if h<.3 else '#c99a63',6)
for sy in(-1,1): reling(-.35,1.55,sy*1.03,1.05,6)
def kante(t): b=1.12*(1-max(0,t-.25)**2.2*1.75);bu=.42*max(0,t-.35)**2;return (t*4.1+bu*.5,max(b,.03)*.95,1.05+bu)
for sy in(-1,1):
    L_=[kante(.38+k_*.115) for k_ in range(6)]
    for a,b in zip(L_,L_[1:]):
        q.stab((a[0],sy*a[1],a[2]),(a[0],sy*a[1],a[2]+.42),.016,'#ffffff',6)
        for h in(.2,.42): q.stab((a[0],sy*a[1],a[2]+h),(b[0],sy*b[1],b[2]+h),.018 if h>.3 else .011,'#ffffff' if h<.3 else '#c99a63',6)
q.kiste(-2.25,0,.92,2.9,1.8,.95,'#ffffff');q.kiste(-2.25,0,1.87,3.2,2.05,.07,'#1f5f8f');[q.kiste(-3.4+i*.5,sy*.905,1.25,.36,.03,.4,'#5e9cbc') for i in range(5) for sy in(-1,1)];q.kiste(-.8,0,1.2,.03,1.3,.45,'#5e9cbc');q.kiste(-.795,-.55,.95,.03,.36,.0,'#fff')
q.kiste(-1.35,0,1.94,.95,1.2,.62,'#ffffff');q.kiste(-.87,0,2.12,.03,1.0,.34,'#5e9cbc');[q.kiste(-1.35,sy*.61,2.12,.7,.03,.32,'#5e9cbc') for sy in(-1,1)];q.kiste(-1.35,0,2.56,1.15,1.36,.06,'#1f5f8f');q.dreh([(.24,1.94),(.22,2.75)],'#ffc83d',12,-2.6,0);q.dreh([(.225,2.6),(.225,2.75),(.16,2.75),(.16,2.6)],'#1f5f8f',12,-2.6,0)
for sy in(-1,1): reling(-3.8,-2.0,sy*.98,1.94,5)
q.stab((-1.35,0,2.6),(-1.35,0,3.7),.025,'#dfe6ea',6);[q.stab((-1.35,0,3.65),(x_,0,z_),.006,'#8a969e',4) for x_,z_ in((3.9,1.6),(-3.8,2.4))]
for k_,f_ in((0,'#ffffff'),(1,'#d8344a')): # Fahne Polens am Heck
    V=[q.v((-3.95-u*.62,.04*s(u*5),2.55-k_*.19-v*.19-.05*u)) for v in(0,1) for u in(0,.33,.66,1)];[q.fl([V[i],V[i+1],V[i+5],V[i+4]],f_) for i in range(3)]
q.stab((-3.95,0,1.05),(-3.95,0,2.6),.018,'#c99a63',6)
for x_ in(-.1,1.1,2.0): # Rettungsringe an der Reling
    for i in range(12): a,b=2*pi*i/12,2*pi*(i+1)/12;q.stab((x_+.16*c(a),-1.1,1.24+.16*s(a)),(x_+.16*c(b),-1.1,1.24+.16*s(b)),.036,('#ffffff','#e24b3a')[i//3%2],6)
q.fertig(40)
q=Teil('kai');q.kiste(0,0,-.7,12.4,2.6,.71,'#cdbfa6');[q.dreh([(.09,0),(.07,.14),(.12,.2),(0,.24)],'#2b2f36',8,x_,-1.1) for x_ in(-5,-3,3,5)];q.fertig(30)
# Leuchtturm von Hel: achteckig, roter Backstein
q=Teil('helturm');q.dreh([(.78,0),(.8,.12,'#e8dcc2'),(.74,.14),(.5,4.3),(.56,4.34,'#e8dcc2'),(.64,4.5,'#e8dcc2'),(.64,4.56,'#e8dcc2'),(.36,4.56,'#e8dcc2')],'#a4523c',8,w0=pi/8);q.art=0;q.dreh([(.34,4.56),(.34,5.05)],'#ffe9a3',12);[q.stab((.35*c(a),.35*s(a),4.56),(.35*c(a),.35*s(a),5.06),.018,'#2b2f36') for a in [2*pi*i/8 for i in range(8)]];q.dreh([(.42,5.05),(.4,5.12),(.12,5.45),(.05,5.5),(.05,5.62),(0,5.7)],'#2b2f36',12);[q.stab((.6*c(a),.6*s(a),4.56),(.6*c(a),.6*s(a),4.82),.013,'#2b2f36') for a in [2*pi*i/16 for i in range(16)]];[q.stab((.6*c(2*pi*i/16),.6*s(2*pi*i/16),4.82),(.6*c(2*pi*(i+1)/16),.6*s(2*pi*(i+1)/16),4.82),.014,'#2b2f36') for i in range(16)];q.art=None;q.bogen(0,-.74,0,.3,.62,'#5b3d2a',rahmen='#e8dcc2');[q.bogen(0,-.72+.056*z_*.99,z_,.15,.32,DU,rahmen='#e8dcc2') for z_ in(1.4,2.5,3.5)];q.kiste(1.5,.3,0,1.6,1.1,.85,'#fdfdfb');q.giebel(1.5,.3,.85,1.8,1.3,.6,'#a5513b',True);[q.bogen(1.5+d,-.26,.25,.2,.4,DU,rahmen='#ffffff') for d in(-.45,.45)];q.bogen(1.5,-.26,0,.24,.55,'#2f6ea0',rahmen='#ffffff');q.fertig(35)
# Robbe, liegt mit erhobenem Kopf, schaut nach links
q=Teil('robbe');q.art=0;GR='#7c8791';n=14;R=[]
for i in range(n+1):
    t=i/n;x_=-.62+1.36*t;rr=.02+.235*max(0,s(pi*min(1,.07+t*.93)))**.7*(1-.35*t);z_=.2+.3*max(0,1-t*3.2)**1.4-.07*t;R.append([q.v((x_-.05*max(0,1-t*4),rr*c(2*pi*k/12),max(.0,z_+rr*(.9 if s(2*pi*k/12)>0 else .75)*s(2*pi*k/12)))) for k in range(12)])
for A,B in zip(R,R[1:]): [q.fl([A[k],B[k],B[(k+1)%12],A[(k+1)%12]],GR,1.0 if s(2*pi*(k+.5)/12)>-.2 else 1.55) for k in range(12)]
q.fl(R[0],GR);q.kugel(-.66,0,.56,.165,GR,1.05,.95,.95,12,9);q.kugel(-.8,0,.52,.085,'#a9b3bb',1,1.15,.8,9,6);q.kugel(-.875,0,.555,.026,'#1c2126',u=7,vv=5);[q.kugel(-.745,sy*.095,.61,.03,'#14181c',u=8,vv=6) for sy in(-1,1)];[q.kugel(-.762,sy*.112,.622,.009,'#ffffff',u=5,vv=4) for sy in(-1,1)];[q.stab((-.83,sy*.05,.52),(-.86,sy*.2,.5+d),.004,'#eef2f5',3) for sy in(-1,1) for d in(-.03,.02)];[q.kugel(-.2,sy*.27,.07,.15,GR,1.3,.8,.28,9,5) for sy in(-1,1)];[q.kugel(.84,sy*.09,.08,.13,GR,1.35,.6,.25,9,5) for sy in(-1,1)];random.seed(4);[q.kugel(-.3+random.random()*.8,(random.random()-.5)*.3,.36-.12*random.random(),.03,'#5f6a74',1.3,1,.5,6,4) for _ in range(9)];q.fertig(180)
q=Teil('boje');q.art=0;q.dreh([(.0,-.2),(.3,-.1),(.34,.12),(.12,.3),(.07,.9),(.14,.92),(.14,1.02),(0,1.12)],'#e24b3a',12);q.dreh([(.345,.02),(.345,.12),(.3,.16)],'#ffffff',12);q.fertig(40)
q=Teil('segelboot');q.art=0;R=[]
for i in range(11): t=i/10*2-1;b=.3*(1-max(0,t)**2.2)*(1-.3*max(0,-t)**4)+.01;R.append([q.v((t*1.1,-b,.3+.1*max(0,t))),q.v((t*1.0,-b*.55,-.12)),q.v((t*1.0,b*.55,-.12)),q.v((t*1.1,b,.3+.1*max(0,t)))])
for A,B in zip(R,R[1:]): [q.fl([A[k],B[k],B[(k+1)%4],A[(k+1)%4]],('#ffffff','#c8372d','#ffffff','#c99a63')[k]) for k in range(4)]
q.fl(R[0][::-1],'#ffffff');q.stab((.1,0,.3),(.1,0,3.0),.022,'#c99a63',6);n=6
for (a,b,cc,f_) in(((.06,2.95),(.06,.55),(-1.05,.55),'#fdfdfb'),((.16,2.6),(.16,.5),(1.08,.45),'#ffe9a3')):
    V=[[q.v((a[0]+(b[0]-a[0])*v+(cc[0]-b[0])*v*u,.16*s(pi*u)*v*(1.2-v)*1.6,a[1]+(b[1]-a[1])*v+(cc[1]-b[1])*v*u)) for u in [i/n for i in range(n+1)]] for v in [j/n+.001 for j in range(n+1)]]
    for A,B in zip(V,V[1:]): [q.fl([A[i],A[i+1],B[i+1],B[i]],f_) for i in range(n)]
q.fertig(60)
# Hafenkran der Danziger Werft: gruen, hoch, mit Ausleger
q=Teil('werftkran');q.art=0;GN='#5f9a7c';[q.stab((a*.55,b_*.5,0),(a*.34,b_*.32,2.2),.07,GN) for a in(-1,1) for b_ in(-1,1)];[q.stab((-.5*k_,b_*.45,.4),(.42*k_,b_*.4,1.6),.03,GN) for k_ in(-1,1) for b_ in(-1,1)];q.kiste(0,0,2.2,.95,.9,.14,GN);q.kiste(.18,0,2.34,.9,.66,.7,'#e8dcc2');q.kiste(-.22,-.2,2.5,.2,.4,.36,'#5e9cbc')
for sy in(-.16,.16): q.stab((0,sy,2.9),(-2.1,sy*.3,4.9),.045,GN);q.stab((.25,sy,3.0),(-.2,sy,4.1),.04,GN);q.stab((-.2,sy,4.1),(-2.1,sy*.3,4.9),.018,'#2b2f36')
[q.stab((-.3*k_-.1,-.15,2.95+.29*k_),(-.3*k_-.35,.15,3.2+.29*k_),.018,GN) for k_ in range(6)];q.stab((-2.1,0,4.9),(-2.1,0,2.4),.012,'#2b2f36');q.kiste(-2.1,0,2.2,.16,.12,.2,'#ffc83d');q.fertig(30)
# Seebruecke von Sopot: langer weisser Holzsteg mit Lampen
q=Teil('molo');[q.stab((x_,y_,-.7),(x_,y_,.62),.06,'#fdfdfb',6) for x_ in [-5.4+k_*1.2 for k_ in range(10)] for y_ in(-.7,.7)];q.kiste(0,0,.6,11.6,1.7,.1,'#c99a63');q.art=0
for y_ in(-.8,.8):
    for k_ in range(24): x_=-5.7+k_*11.4/23;q.stab((x_,y_,.7),(x_,y_,1.12),.022,'#ffffff',4)
    [q.stab((-5.75,y_,h),(5.75,y_,h),.026,'#ffffff',4) for h in(.9,1.12)]
for x_ in(-4.6,-2.3,0,2.3,4.6): q.stab((x_,.72,.7),(x_,.72,2.1),.028,'#ffffff',6);q.kugel(x_,.72,2.16,.1,'#fff1b8',u=8,vv=6)
q.art=None;q.kiste(4.6,0,.7,1.5,1.3,.9,'#fdfdfb');q.giebel(4.6,0,1.6,1.8,1.6,.5,'#a5513b',True);[q.bogen(4.6+d,-.66,.95,.28,.5,DU,rahmen='#ffffff') for d in(-.4,.4)];q.fertig(30)
q=Teil('sandbank');q.art=3;q.kugel(0,0,-.32,1.0,'#efd9a4',2.6,1.1,.52,22,10,.12,3,.92);q.fertig(180)
q=Teil('fischerboot');q.art=0;R=[]
for i in range(13): t=i/12*2-1;b=.42*(1-max(0,t)**2.6)*(1-.25*max(0,-t)**4)+.01;R.append([q.v((t*1.35,-b,.46+.28*max(0,t)**2)),q.v((t*1.2,-b*.6,-.1)),q.v((t*1.2,b*.6,-.1)),q.v((t*1.35,b,.46+.28*max(0,t)**2))])
for A,B in zip(R,R[1:]): [q.fl([A[k],B[k],B[(k+1)%4],A[(k+1)%4]],('#e8b83a','#1f5f8f','#e8b83a','#c99a63')[k]) for k in range(4)]
q.fl(R[0][::-1],'#e8b83a');q.kiste(-.45,0,.42,.6,.5,.6,'#ffffff');q.kiste(-.14,0,.66,.03,.4,.26,'#5e9cbc');q.kiste(-.45,-.255,.66,.36,.02,.24,'#5e9cbc');q.kiste(-.45,0,1.02,.72,.62,.05,'#e24b3a');q.stab((.25,0,.4),(.25,0,1.7),.025,'#c99a63',6);q.stab((.25,0,1.6),(.95,0,.95),.018,'#c99a63',5);[q.stab((-.3+.1*k_,.0,1.07),(-.3+.1*k_,.0,1.07+.3),.008,('#e24b3a','#1f5f8f')[k_%2],4) for k_ in range(3)];q.fertig(40)
# Bobos Ausruestung
q=Teil('ruder');q.art=5;q.stab((0,0,0),(0,0,2.5),.022,'#8a5a34',7);q.kiste(0,0,-.55,.13,.03,.6,'#8a5a34',.8);q.fertig(30)
q=Teil('strohhut');q.art=7;q.dreh([(0,.115),(.12,.11),(.135,.02),(.137,.0),(.27,-.012),(.27,.002),(.14,.016)],'#ecc979',22);q.art=0;q.dreh([(.1385,.012),(.1375,.05)],'#c8372d',22);q.kiste(.13,.05,-.0,.02,.05,.045,'#c8372d');q.fertig(60)
q=Teil('muetze');q.art=0;q.dreh([(0,.13),(.13,.125),(.185,.085),(.145,.045),(.14,.0)],'#ffffff',22);q.dreh([(.143,.0),(.147,.05)],'#1b3350',22);V=[[q.v((.146*rr*c(w_),-.146*rr*s(w_)-.0,.012-.03*(rr-1)*2.4)) for w_ in [pi*(.12+.76*i/10) for i in range(11)]] for rr in(1.,1.25,1.5)];[q.fl([A[i],A[i+1],B[i+1],B[i]],'#14181c') for A,B in zip(V,V[1:]) for i in range(10)];q.kugel(0,-.15,.05,.024,'#e8b83a',1,.4,1,8,6);q.fertig(60)
# ---- Salzburg: goldene Kugel mit Mann (Sphaera) und das grosse Schachfeld daneben
q=Teil('sphaera');q.art=4;q.kiste(0,0,0,.62,.62,.2,'#cdbfa6');q.art=0;q.kugel(0,0,.74,.58,'#e8b83a',1,1,1,26,18,0,0,.62);q.stab((-.045,0,1.28),(-.045,0,1.56),.04,'#23272e',7,.045);q.stab((.045,0,1.28),(.045,0,1.56),.04,'#23272e',7,.045);q.dreh([(.085,1.54),(.1,1.7),(.115,1.84),(.05,1.9)],'#ffffff',9,sy=.7);[q.stab((sx*.1,0,1.83),(sx*.125,-.02,1.56),.026,'#ffffff',6) for sx in(-1,1)];q.kugel(0,0,1.985,.075,'#e2b08a',u=9,vv=7);q.kugel(0,.012,2.01,.076,'#5a3d2b',1,1,.86,9,7);q.fertig(60)
q=Teil('schachbrett');q.art=4
for i in range(8):
    for j in range(8): q.kiste(-.875+i*.25,-.875+j*.25,-.05,.25,.25,.075,('#3b3f46','#f7f0e0')[(i+j)%2])
q.fertig(20)
W_,S_='#fbf5e8','#2b2f36'
for name,pr in(('bauer',[(.085,0),(.09,.03),(.05,.07),(.035,.17),(.055,.185),(.03,.2),(.05,.24),(.045,.29),(0,.315)]),('koenig',[(.1,0),(.105,.035),(.06,.08),(.045,.3),(.075,.33),(.04,.35),(.07,.46),(.055,.48),(0,.5)]),('turm',[(.095,0),(.1,.035),(.065,.08),(.055,.24),(.08,.27),(.08,.35),(.055,.35),(.055,.31),(0,.31)])):
    for h_,f_ in(('w',W_),('s',S_)):
        q=Teil(name+'-'+h_);q.art=0;q.dreh(pr,f_,12)
        if name=='koenig': q.kiste(0,0,.5,.025,.025,.1,f_);q.kiste(0,0,.54,.075,.025,.025,f_)
        q.fertig(50)
for h_,f_ in(('w',W_),('s',S_)):
    q=Teil('springer-'+h_);q.art=0;q.dreh([(.095,0),(.1,.035),(.06,.08),(.055,.13)],f_,12);KP=[(-.05,.12),(.075,.12),(.085,.24),(.06,.34),(.015,.4),(-.01,.43),(-.02,.39),(-.085,.335),(-.125,.275),(-.105,.245),(-.04,.27),(-.055,.2)]
    for sy in(-1,1): q.fl([q.v((x_,sy*.036,z_)) for x_,z_ in(KP if sy<0 else KP[::-1])],f_)
    for a,b in zip(KP,KP[1:]+KP[:1]): q.fl([q.v((a[0],-.036,a[1])),q.v((a[0],.036,a[1])),q.v((b[0],.036,b[1])),q.v((b[0],-.036,b[1]))],f_)
    q.fertig(35)
# Rialtobruecke quer ueber den Kanal: man faehrt darunter durch (Bogen laeuft in die Tiefe)
q=Teil('kanalbruecke');L=[(-2.3+4.6*i/16,.1+1.75*s(pi*i/16)) for i in range(17)]
for sx in(-.8,.8):
    for (a,h),(b,g) in zip(L,L[1:]): V=[q.v((sx,a,h+.12)),q.v((sx,b,g+.12)),q.v((sx,b,g+.62)),q.v((sx,a,h+.62))];q.fl(V if sx>0 else V[::-1],'#f4ead6');q.stab((sx,a,h+.68),(sx,b,g+.68),.07,'#fffaf0');q.stab((sx*1.02,a,h+.14),(sx*1.02,b,g+.14),.04,'#e2d6bd')
for (a,h),(b,g) in zip(L,L[1:]): q.fl([q.v((-.8,a,h+.4)),q.v((.8,a,h+.4)),q.v((.8,b,g+.4)),q.v((-.8,b,g+.4))],'#cdbfa6');q.fl([q.v((-.8,b,g+.12)),q.v((.8,b,g+.12)),q.v((.8,a,h+.12)),q.v((-.8,a,h+.12))],'#a99a80')
[q.kiste(0,sy*2.55,-.7,1.9,.6,1.5,'#e4d3ae') for sy in(-1,1)];q.fertig(30)
q=Teil('pfahl');q.art=0;[q.dreh([(.06,-.5+k*.24),(.06,-.26+k*.24)],('#c8372d','#fff')[k%2],8) for k in range(9)];q.kugel(0,0,1.72,.09,'#e8b83a',u=8,vv=5);q.fertig(40)
# Markusplatz: Dogenpalast und Loewensaeule fuer die Gondelfahrt
q=Teil('dogenpalast');q.kiste(0,1.0,0,4.9,1.0,1.6,'#e4d3ae');q.kiste(0,.8,-.7,5.0,1.5,.72,'#e4d3ae');q.kiste(0,.9,1.55,5.0,1.4,1.75,'#efc9b0')
for i in range(13): x_=-2.4+i*.4;q.dreh([(.07,0),(.055,.06),(.055,.66),(.08,.72)],'#fbf5e8',8,x_,.12);q.bogen(x_+.2,.3,0,.34,.74,'#6b5a4a',.35) if i<12 else None
q.kiste(0,.75,.72,5.0,1.4,.12,'#fbf5e8')
for i in range(25): x_=-2.4+i*.2;q.stab((x_,.1,.84),(x_,.1,1.3),.025,'#fbf5e8',6);q.bogen(x_+.1,.3,.84,.16,.52,'#6b5a4a',.5) if i<24 else None
q.kiste(0,.75,1.36,5.0,1.42,.2,'#fbf5e8')
for i in range(6): q.bogen(-2.05+i*.82,.19,1.9,.34,.86,DU,.5,rahmen='#fffaf0')
random.seed(2)
for i in range(24):
    for j in range(8):
        if (i+j)%4==0: q.kiste(-2.4+i*.208,.192,1.6+j*.2,.1,.012,.1,'#d98f7a')
[q.kiste(-2.45+i*.245,.22,3.3,.1,.08,.26,'#fffaf0',.4) for i in range(21)];q.fertig(30)
q=Teil('loewensaeule');q.dreh([(.32,0),(.32,.14),(.22,.16),(.22,.3),(.14,.34),(.12,2.5),(.2,2.62),(.2,2.72),(0,2.72)],'#cdbfa6',14);q.art=0;GO='#e2b13c';q.kugel(0,0,2.98,.17,GO,1.7,.75,.85,12,8);q.kugel(-.3,0,3.16,.14,GO,1,1,1,12,8);q.kugel(-.42,0,3.12,.06,GO,1,1,.8,8,6);[q.stab((x_,sy*.07,2.94),(x_-.02,sy*.08,2.72),.035,GO,6) for x_ in(-.2,.2) for sy in(-1,1)];q.stab((.26,0,3.0),(.46,0,3.26),.02,GO,6)
for sy in(-1,1):
    V=[q.v(p_) for p_ in((-.1,sy*.1,3.06),(.12,sy*.1,3.06),(.36,sy*.2,3.4),(.08,sy*.2,3.5),(-.02,sy*.16,3.34))];q.fl(V if sy<0 else V[::-1],'#ffd977')
q.fertig(60)
# ---- Landschaft fuer die Schiffsfahrt nach Hel
def rohr(q,P,R,col,n=10,flach=1.): # weicher Schlauch durch die Punkte P mit den Radien R
    P=[Vector(p_) for p_ in P];L=[];auf=Vector((0,1,0))
    for i,p_ in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=auf;w=d.cross(u).normalized();L.append([q.v(p_+(u*c(2*pi*k/n)*flach+w*s(2*pi*k/n))*R[i]) for k in range(n)] if R[i]>1e-3 else [q.v(p_)])
    for k,(A,B) in enumerate(zip(L,L[1:])):
        f=col if isinstance(col,str) else col[k%len(col)]
        for i in range(n):
            j=(i+1)%n
            if len(A)>1 and len(B)>1: q.fl([A[i],A[j],B[j],B[i]],f)
            elif len(A)>1: q.fl([A[i],A[j],B[0]],f)
            elif len(B)>1: q.fl([A[0],B[j],B[i]],f)
def glatt(P,k=4): # Catmull-Rom
    P=[P[0]]+P+[P[-1]];A=[]
    for i in range(1,len(P)-2):
        for j in range(k):
            t=j/k;A.append(tuple(.5*(2*b+(c_-a)*t+(2*a-5*b+4*c_-d)*t*t+(3*b-a-3*c_+d)*t**3) for a,b,c_,d in zip(P[i-1],P[i],P[i+1],P[i+2])))
    return A+[tuple(P[-2])]
for name,B_,T_,sand,F_ in(('ufer',13,8,.9,('#efd9a4','#c9c47e','#9cb56a','#8fae62')),('strand',17,11,3.6,('#f3e0ae','#efd9a4','#e6cf98','#a9b56e'))):
    q=Teil(name);q.art=3;nx,ny=34,12;R=[]
    for j in range(ny+1):
        t_=j/ny;y_=T_*t_**1.3;R.append([])
        for i in range(nx+1):
            u_=i/nx*2-1;rand=(1-abs(u_)**5);w_=.28*noise.noise(Vector((u_*4,t_*3,7)));vor=.55*(1-rand)*2.2+.35*s(u_*5+1);R[-1].append(q.v((u_*B_/2,y_+vor*(1-t_)-.2,-.45+rand*(.5*min(1,y_/.9)**.75+.1*min(1,y_/sand)+.62*max(0,min(1,(y_-sand)/2.4)))+w_*rand*min(1,y_/2))))
    for j in range(ny):
        y_=T_*((j+.5)/ny)**1.3;f_=F_[0] if y_<sand*.55 else F_[1] if y_<sand*1.05 else F_[2] if y_<sand+2.6 else F_[3]
        for i in range(nx): q.fl([R[j][i],R[j][i+1],R[j+1][i+1],R[j+1][i]],f_)
    q.fertig(180)
q=Teil('westerplatte');q.art=6;q.dreh([(2.6,-.3),(2.1,.55),(1.3,1.1),(.7,1.25),(0,1.26)],'#8fae62',18,sy=.7);q.art=4;q.kiste(0,0,1.1,.95,.8,.25,'#cdbfa6')
for k_,(b_,t_,h_) in enumerate(((.7,.56,.9),(.6,.5,.9),(.52,.44,.8),(.58,.5,.55),(.66,.54,.5))): q.kiste([0,.03,-.02,.02,0][k_],0,1.33+sum((.9,.9,.8,.55,.5)[:k_]),b_,t_,h_,'#bdb7ab')
q.kiste(0,-.02,4.98,.44,.4,.4,'#bdb7ab');q.fertig(30)
q=Teil('greifstein');q.art=4;q.kugel(0,0,.42,.62,'#a7a39b',1.15,.62,1.15,14,10,.22,5,.8);q.art=0;q.kiste(0,-.36,.28,.62,.05,.34,'#f2ead6');[q.kiste(0,-.39,.36+k_*.075,b_,.012,.032,'#2b2f36') for k_,b_ in enumerate((.36,.46,.3))]
GF='#2b2f36';q.kugel(0,-.375,.83,.11,GF,1.1,.2,1,10,7);q.kugel(-.11,-.38,.95,.055,GF,1,.25,1,8,6);q.stab((-.155,-.385,.95),(-.2,-.385,.93),.018,GF,4,.004);[q.stab((.0,-.38,.88),(.05+k_*.055,-.38,1.06-k_*.03),.022,GF,4,.01) for k_ in range(4)];[q.stab((x_,-.38,.78),(x_-.03,-.38,.66),.02,GF,4) for x_ in(-.07,.07)];q.stab((.1,-.38,.82),(.2,-.38,.93),.012,GF,4);q.fertig(40)
q=Teil('neptun-hel');q.art=4;q.dreh([(.42,0),(.42,.12),(.34,.14),(.34,.5),(.4,.53),(.4,.6),(0,.61)],'#cdbfa6',8);q.art=0;BZ='#3f5a4e';rohr(q,glatt([(-.1,0,.6),(-.13,-.03,.85),(-.08,-.01,1.12)]),[.075,.07,.065,.066,.07,.075,.08,.085,.09],BZ,8);rohr(q,glatt([(.13,-.08,.6),(.13,-.1,.86),(.06,-.01,1.12)]),[.07,.066,.062,.066,.07,.075,.08,.085,.09],BZ,8);[q.kugel(x_,y_,.63,.06,BZ,1,1.7,.6,8,5) for x_,y_ in((-.1,-.05),(.13,-.13))]
q.dreh([(.1,1.05),(.155,1.14),(.14,1.3),(.18,1.48),(.21,1.62),(.15,1.7),(.06,1.75)],BZ,12,0,0,sy=.72);q.kugel(0,-.02,1.87,.1,BZ,.95,1.02,1.15,12,9);q.kugel(0,-.09,1.79,.085,'#56786a',1.05,.75,1.25,9,7);q.kugel(0,.03,1.92,.115,'#56786a',1,.95,.95,10,7);rohr(q,glatt([(.19,0,1.6),(.31,-.04,1.42),(.38,-.14,1.58)]),[.065,.06,.055,.052,.05,.047,.045,.043,.04],BZ,8);rohr(q,glatt([(-.19,0,1.6),(-.36,-.1,1.52),(-.5,-.2,1.6)]),[.065,.06,.055,.052,.05,.047,.045,.043,.04],BZ,8);q.kugel(-.54,-.22,1.62,.05,BZ,1.3,1,.6,8,5)
q.stab((.4,-.15,.62),(.4,-.15,2.25),.02,'#7f9a8c',7);q.stab((.29,-.15,2.22),(.51,-.15,2.22),.018,'#7f9a8c',6);[q.stab((.4+d,-.15,2.22),(.4+d,-.15,2.46),.017,'#7f9a8c',6,.003) for d in(-.1,0,.1)];q.kiste(0,.05,.98,.34,.2,.2,'#56786a',.8);q.fertig(60)
q=Teil('boot-tuerkis');q.art=0;R=[]
for i in range(17): t=i/16*2-1;b=.5*(1-max(0,t)**2.6)*(1-.35*max(0,-t)**4)+.012;k_=.34*max(0,t)**2+.1*max(0,-t)**2;R.append([q.v((t*1.5,-b,.62+k_)),q.v((t*1.42,-b*.85,.36+k_*.7)),q.v((t*1.25,-b*.4,.08)),q.v((t*1.25,b*.4,.08)),q.v((t*1.42,b*.85,.36+k_*.7)),q.v((t*1.5,b,.62+k_)),q.v((t*1.44,b*.86,.62+k_)),q.v((t*1.3,b*.5,.24)),q.v((t*1.3,-b*.5,.24)),q.v((t*1.44,-b*.86,.62+k_))])
for A,B in zip(R,R[1:]): [q.fl([A[k],B[k],B[(k+1)%10],A[(k+1)%10]],('#22a6a4','#1b8f96','#1b8f96','#1b8f96','#22a6a4','#f6efe0','#b98a56','#a87a48','#b98a56','#f6efe0')[k]) for k in range(10)]
q.fl(R[0][::-1],'#1b8f96');random.seed(12)
for k_ in range(13): x_=-1.05+k_*.165;t_=x_/1.5;b_=.5*(1-max(0,t_)**2.6);z_=.42+.13*random.random()+.3*max(0,t_)**2;q.kugel(x_,-b_*(.86+(z_-.42)*.55)-.012,z_,.028+.026*random.random(),'#d8f3f2',1,.25,1,9,6)
[q.kiste(x_,0,.44,.16,.74,.04,'#b98a56') for x_ in(-.55,.3)];[q.kiste(x_,0,-.02,.12,.9,.13,'#7a5638') for x_ in(-.7,.6)];q.fertig(50)
# ---- Grosse Gondel zum Mitfahren (Bug rechts)
q=Teil('gondel-gross');q.art=0;n=40;R=[];SW='#1d2127'
for i in range(n+1):
    t=i/n*2-1;b=.66*(1-abs(t)**2.3)+.02;h=.02+1.0*abs(t)**6+.16*t*t;x_=t*4.0;R.append([q.v((x_,-b,h+.46)),q.v((x_*.995,-b*.93,h+.26)),q.v((x_*.985,-b*.55,h-.12)),q.v((x_*.985,b*.55,h-.12)),q.v((x_*.995,b*.93,h+.26)),q.v((x_,b,h+.46)),q.v((x_,b*.88,h+.47)),q.v((x_,b*.8,h+.12)),q.v((x_,-b*.8,h+.12)),q.v((x_,-b*.88,h+.47))])
for i,(A,B) in enumerate(zip(R,R[1:])):
    for k in range(10): q.fl([A[k],B[k],B[(k+1)%10],A[(k+1)%10]],(SW,SW,SW,SW,SW,'#3a4048','#14171b','#5b3520','#14171b','#3a4048')[k])
q.fl(R[0][::-1],SW);q.fl(R[-1],SW)
for sy in(-1,1): # goldene Zierleiste und Seepferdchen
    for i in range(6,n-6):
        A,B=[(i_/n*2-1) for i_ in(i,i+1)];f_=lambda t:(t*4.0,sy*(.66*(1-abs(t)**2.3)+.034),.02+1.0*abs(t)**6+.16*t*t+.37);q.stab(f_(A),f_(B),.012,'#e2b13c',4)
    rohr(q,glatt([(1.0,sy*.6,.5),(1.12,sy*.6,.66),(.98,sy*.6,.78),(1.1,sy*.6,.9),(1.2,sy*.6,.84)]),[.05-.0022*k_ for k_ in range(17)],'#e2b13c',7)
for a,b,t0,t1 in((.52,.97,.52,.97),(-.97,-.5,-.97,-.5)): # Deck vorn und hinten
    P_=[]
    for k_ in range(9): t=a+(b-a)*k_/8;w_=.6*(1-abs(t)**2.3);h=.02+1.0*abs(t)**6+.16*t*t+.44;P_.append((q.v((t*4,-w_,h)),q.v((t*4,0,h+.05)),q.v((t*4,w_,h))))
    for A,B in zip(P_,P_[1:]): q.fl([A[0],B[0],B[1],A[1]],'#2a2f37');q.fl([A[1],B[1],B[2],A[2]],'#2a2f37')
FE='#dfe5ea' # Ferro: Eisen am Bug mit sechs Zacken
q.stab((3.93,0,.55),(4.12,0,1.5),.05,FE,6);q.stab((4.12,0,1.5),(4.06,0,1.86),.05,FE,6,.06);q.kugel(4.02,0,1.92,.17,FE,1.2,.28,.62,12,8);[q.kiste(4.17+.028*k_,0,.86+k_*.125,.27,.035,.06,FE) for k_ in range(6)];q.kiste(3.9,0,1.18,.22,.035,.06,FE)
rohr(q,glatt([(-3.86,0,1.0),(-4.05,0,1.35),(-3.95,0,1.62)]),[.05]*9,SW,7);q.kugel(-3.94,0,1.66,.07,'#e2b13c',u=8,vv=6)
RT='#b3202c' # Sitzbank mit rotem Samt
q.kiste(-.28,0,.2,.34,1.0,.3,RT);q.kiste(-.62,0,.2,.14,1.06,.95,RT);q.kugel(-.62,0,1.15,.5,RT,.14,1.05,.42,16,8);rohr(q,[(-.55,.53*c(a),1.14+.24*s(a)) for a in [pi*i/12 for i in range(13)]],[.026]*13,'#e2b13c',6);[q.kiste(x_,sy*.5,.18,.9,.12,.36,'#2a2f37') for x_ in(.1,) for sy in(-1,1)]
q.stab((-2.3,-.42,.62),(-2.3,-.42,.95),.045,'#8a5a34',7);q.stab((-2.3,-.42,.95),(-2.2,-.46,1.06),.04,'#8a5a34',7);q.stab((-2.3,-.42,.95),(-2.42,-.46,1.03),.035,'#8a5a34',7);q.fertig(45)
q=Teil('decke');q.art=0;n=18;R=[]
for i in range(n+1): # rote Decke ueber den Knien
    u_=i/n*2-1;R.append([q.v((u_*.5,-y_,z_+.014*s(u_*9+y_*7)-.07*abs(u_)**3)) for y_,z_ in((.0,.17),(.1,.2),(.24,.18),(.32,.11),(.345,.05),(.35,-.25))])
for A,B in zip(R,R[1:]): [q.fl([A[k],B[k],B[k+1],A[k+1]][::-1],('#c8372d','#c8372d','#c23229','#e8b83a','#c8372d')[k]) for k in range(5)]
q.fertig(180)
q=Teil('palazzi');_t=random.Random(3);FV=['#e6b48c','#d98f6a','#efd3a0','#c9705a','#ecc787','#c98a6a','#f0d9b8','#d9896c'];X=-6.0;k_=0
while X<5.6:
    b_=1.05+_t.random()*.55;h_=2.2+_t.random()*1.15;palazzo(X+b_/2,.5+_t.random()*.12,b_-.05,h_,FV[k_%8],3,3 if b_<1.35 else 4,(.6,.0,.9)[k_%3]);X+=b_;k_+=1
zeile(q,[(-5+i*1.25,1.1,2.8+.5*_t.random(),FV[(i*3+1)%8]) for i in range(9)],3.0,et=3,ach=3,laden='#4f7d5f')
q.kiste(0,-.16,-.7,12.6,.5,.74,'#cdbfa6')
for x_ in(-4.2,-.6,3.1): q.mitte=x_;q.kiste(x_,-.55,-.7,.7,.5,.72,'#e4d3ae');q.kiste(x_,-.8,-.7,.7,.3,.6,'#cdbfa6')
q.fertig(30)
q=Teil('waesche') # Waesche an der Leine ueber dem Kanal
for i in range(12): a,b=[(-2.4+4.8*k/12,3.0-.28*s(pi*k/12)) for k in(i,i+1)];q.stab((0,a[0],a[1]),(0,b[0],b[1]),.01,'#8a8f94',4)
q.art=0
for i,(f_,w_,h_) in enumerate((('#ffffff',.42,.5),('#8fc1dd',.3,.36),('#e24b3a',.3,.4),('#ffc83d',.4,.34),('#ffffff',.3,.5),('#7fb09a',.34,.38),('#f2b8a0',.3,.42))): a=-1.8+i*.6;z_=3.0-.28*s(pi*(a+2.4)/4.8);V=[q.v((.03*s(k*2),a+w_*(k/3-.5),z_-h_*j)) for j in(0,1) for k in range(4)];[q.fl([V[k],V[k+1],V[k+5],V[k+4]],f_) for k in range(3)]
q.fertig(50)
q=Teil('markusturm');q.kiste(0,0,-.7,.95,.95,5.4,'#a4523c');[q.kiste(d,-.48,.2,.09,.04,4.3,'#b3593f') for d in(-.3,-.1,.1,.3)];q.kiste(0,0,4.7,1.1,1.1,.12,'#fff');q.kiste(0,0,4.82,.95,.95,.75,'#f4ead6');[q.bogen(d,-.48,4.88,.15,.55,DU) for d in(-.3,-.1,.1,.3)];q.kiste(0,0,5.57,1.05,1.05,.1,'#fff');q.kiste(0,0,5.67,.95,.95,.5,'#a4523c');q.kiste(0,0,6.17,.95,.95,1.5,'#7fb09a',.03);q.art=0;q.kugel(0,0,7.72,.08,'#e8b83a',u=8,vv=5);q.stab((0,0,7.75),(0,0,8.0),.035,'#e8b83a',5,.02);[q.stab((0,0,7.93),(sy*.12,.02,8.02),.03,'#e8b83a',4,.008) for sy in(-1,1)];q.fertig(30)
# ---- Der Drache von Krakau auf seinem Felsen. Maul bei (-.62, -.16, 1.92)
q=Teil('drache');q.art=4;q.kugel(0,.05,.12,.6,'#cbb186',1.25,.85,.7,14,9,.25,2,.8);q.art=0;DR=('#55634d','#5f6e55','#4c5945')
P=glatt([(1.05,.25,.42),(.98,-.1,.3),(.62,-.18,.36),(.3,0,.5),(.14,.02,.78),(.12,0,1.1),(.02,0,1.38),(-.12,-.02,1.62),(-.14,-.06,1.86),(-.3,-.1,2.0)],4);nr=len(P);RR=[.004+.21*s(pi*min(1,(i/(nr-1))*1.15))**1.15+.045*(i/(nr-1)) for i in range(nr)];RR[-1]=.115;rohr(q,P,RR,DR,12,.95)
for i in range(3,nr-3,2): # Zacken auf dem Ruecken
    a,b=Vector(P[i-1]),Vector(P[i+1]);d=(b-a).normalized();n_=Vector((d.z,0,-d.x));n_=n_ if n_.x>0 or n_.z>.3 else -n_;m_=Vector(P[i])+n_*RR[i]*.9;q.stab(m_,m_+n_*.13+d*.03,.05,'#39452f',4,.004)
q.kugel(-.36,-.11,2.03,.15,DR[1],1.1,.9,.85,12,8);q.kiste(-.55,-.14,2.0,.32,.17,.09,DR[1],.85);q.kiste(-.51,-.13,1.86,.26,.15,.05,DR[2]);[q.kugel(-.69,-.14+sy*.05,2.09,.022,'#2b2f36',u=6,vv=4) for sy in(-1,1)];[q.kugel(-.42,-.11+sy*.105,2.11,.04,'#ffc83d',u=8,vv=6) for sy in(-1,1)];[q.kugel(-.45,-.11+sy*.128,2.115,.018,'#14181c',u=6,vv=4) for sy in(-1,1)];[q.stab((-.29,-.1+sy*.09,2.13),(-.12,-.1+sy*.16,2.36),.035,'#39452f',5,.006) for sy in(-1,1)];[q.stab((-.68+k_*.07,-.14+sy*.07,2.0),(-.68+k_*.07,-.14+sy*.07,1.95),.014,'#f4ead6',4,.003) for k_ in range(4) for sy in(-1,1)]
for sy in(-1,1):
    rohr(q,glatt([(.14,sy*.12,.72),(.0,sy*.3,.66),(-.06,sy*.3,.42)]),[.13,.13,.12,.11,.1,.085,.075,.07,.07],DR[0],9);[q.stab((-.08,sy*.3+d,.43),(-.2,sy*.3+d*1.6,.4),.032,DR[2],5,.008) for d in(-.05,0,.05)]
    for z_,x_ in((1.12,-.02),(1.38,-.06)): rohr(q,glatt([(x_+.04,sy*.14,z_),(x_-.14,sy*.25,z_-.05),(x_-.3,sy*.2,z_+.06)]),[.06,.055,.05,.047,.044,.04,.037,.034,.03],DR[1],7);[q.stab((x_-.3,sy*.2+d,z_+.06),(x_-.4,sy*.2+d*1.8,z_+.09),.016,'#39452f',4,.004) for d in(-.03,0,.03)]
q.fertig(60)
# ---- Klein verpacken: Punkte als int16, Normalen als int8, Farben als uint8, alles gzip. Gelesen von quellen/orte.js
import numpy as np,gzip,json
# Was nur auf den Fahrten vorkommt, liegt in einer eigenen Datei und wird erst beim Einsteigen geladen
UNTERWEGS='kai helturm robbe boje segelboot werftkran molo sandbank fischerboot ruder strohhut muetze kanalbruecke pfahl dogenpalast loewensaeule ufer strand westerplatte greifstein neptun-hel boot-tuerkis gondel-gross decke palazzi waesche markusturm'.split()
alle=list(bpy.data.objects)
for AUS,OB in((AUS,[o for o in alle if o.name not in UNTERWEGS]),(AUS.replace('orte.bin','fahrt.bin'),[o for o in alle if o.name in UNTERWEGS])):
    kopf=[];dat=b'';ges=0
    for o in OB:
        m=o.data;m.calc_loop_triangles();nl=len(m.loops);P=np.zeros(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',P);P=P.reshape(-1,3);LV=np.zeros(nl,np.int32);m.loops.foreach_get('vertex_index',LV);NO=np.array([q.vector[:] for q in m.corner_normals],np.float32);C=np.zeros(nl*4,np.float32);m.color_attributes['Farbe'].data.foreach_get('color',C);C=C.reshape(-1,4)[:,:3];UV=np.zeros(nl*2,np.float32);m.uv_layers['Art'].data.foreach_get('uv',UV);UV=UV.reshape(-1,2);T=np.array([q.loops[:] for q in m.loop_triangles],np.int32)
        P=np.c_[P[:,0],P[:,2],-P[:,1]];NO=np.c_[NO[:,0],NO[:,2],-NO[:,1]];g=float(np.abs(P).max());srgb=np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-9)**(1/2.4)-.055)
        A=np.c_[np.round(P[LV]/g*32767),np.round(NO*127),np.round(srgb*255),np.round(UV[:,0]*1000),np.round(UV[:,1])].astype(np.int32);U,inv=np.unique(A,axis=0,return_inverse=True);I=inv.reshape(-1)[T].astype(np.uint16);assert len(U)<65536;ges+=len(T);print(o.name,len(T),len(U))
        kopf.append([o.name,round(g,5),len(U),I.size]);dat+=U[:,:3].astype('<i2').T.tobytes()+U[:,3:6].astype(np.int8).T.tobytes()+U[:,6:9].astype(np.uint8).T.tobytes()+U[:,9].astype('<i2').tobytes()+U[:,10].astype(np.uint8).tobytes()+I.astype('<u2').tobytes()
    k=json.dumps(kopf,separators=(',',':')).encode();k+=b' '*((-len(k))%4);open(AUS,'wb').write(gzip.compress(len(k).to_bytes(4,'little')+k+dat,9,mtime=0));print('Dreiecke',ges,os.path.getsize(AUS)//1024,'KB')
