"""Modelliert die Wahrzeichen und die Natur fuer Thadeos Welt und schreibt assets/figuren/orte.bin.
Aufruf: python3 werkzeug/blender/orte.py   Masse in Metern der Spielwelt (Mama ist 1,66 hoch). -y ist vorn."""
import bpy,bmesh,math,os,random
from mathutils import Vector,Matrix,noise
H=os.path.dirname(os.path.abspath(__file__));AUS=os.path.dirname(os.path.dirname(H))+'/assets/figuren/orte.bin';bpy.ops.wm.read_factory_settings(use_empty=True);pi=math.pi;s,c=math.sin,math.cos
def rgb(h): h=h.lstrip('#');h=h if len(h)==6 else ''.join(z*2 for z in h);v=[int(h[i:i+2],16)/255 for i in(0,2,4)];return [((q+.055)/1.055)**2.4 if q>.04045 else q/12.92 for q in v]+[1]
mt=bpy.data.materials.new('Farbe');mt.use_nodes=True;n=mt.node_tree;a=n.nodes.new('ShaderNodeVertexColor');a.layer_name='Farbe';n.links.new(a.outputs['Color'],n.nodes['Principled BSDF'].inputs['Base Color']);n.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
class Teil:
    def __init__(q,name): q.b=bmesh.new();q.l=q.b.loops.layers.float_color.new('Farbe');q.n=name;q.m=Matrix()
    def fl(q,vs,col,wert=1.):
        try: f=q.b.faces.new(vs)
        except ValueError: return
        k=rgb(col) if isinstance(col,str) else col
        for l in f.loops: l[q.l]=[min(1,x*wert) for x in k[:3]]+[1]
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
DU='#3a4654';ST='#efe6d2';SA='#e4d3ae';ZI='#b5553c';ZD='#cf6b45'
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
q.fertig()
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
q.m=Matrix();q.kiste(0,0,5.86,.3,.3,.14,'#6f5238');q.dreh([(.13,6.),(.12,6.2),(0,6.32)],E,8);q.stab((0,0,6.3),(0,0,6.75),.02,E);q.fertig(20)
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
q.fertig(15)
# ---- Venedig
q=Teil('venedig')
def palazzo(x,y,b,h,f,etagen,ach,spitz=.6):
    q.kiste(x,y,0,b,1.0,h,f);q.kiste(x,y,h,b+.14,1.14,.1,'#f2e6cf');q.giebel(x,y,h+.1,b+.1,1.1,.34,ZI,True);q.kiste(x,y,0,b+.04,1.04,.2,'#d8d0c0')
    for e in range(etagen):
        z=.35+e*(h-.35)/etagen;q.kiste(x,y-.52,z-.08,b*.94,.08,.05,'#f7efdd')
        for i in range(ach): xx=x-b/2+b*(i+.5)/ach;q.bogen(xx,y-.5,z,b/ach*.52,(h-.35)/etagen*.76,'#39505f' if (e or i!=ach//2) else '#5b3d2a',spitz,rahmen='#fbf4e4')
palazzo(-2.3,.5,1.5,2.6,'#d98f6a',3,4);palazzo(-.75,.6,1.4,3.1,'#ecc787',3,4);palazzo(2.75,.5,1.5,2.75,'#c9705a',3,4)
L=[(-1.0+2.0*i/12,.15+.95*s(pi*i/12)) for i in range(13)];x0=1.05
for sy in(-.55,.55):
    for (a,h),(b,g) in zip(L,L[1:]): V=[q.v((x0+a,sy,h+.1)),q.v((x0+b,sy,g+.1)),q.v((x0+b,sy,g+.42)),q.v((x0+a,sy,h+.42))];q.fl(V if sy<0 else V[::-1],'#f4ead6');q.stab((x0+a,sy,h+.46),(x0+b,sy,g+.46),.05,'#fffaf0')
for (a,h),(b,g) in zip(L,L[1:]): q.fl([q.v((x0+a,-.55,h+.14)),q.v((x0+b,-.55,g+.14)),q.v((x0+b,.55,g+.14)),q.v((x0+a,.55,h+.14))],'#cdbfa6');q.fl([q.v((x0+a,.55,h+.1)),q.v((x0+b,.55,g+.1)),q.v((x0+b,-.55,g+.1)),q.v((x0+a,-.55,h+.1))],'#a99a80')
for x in(-1.9,-1.55,2.2): 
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
q=Teil('florenz');W='#f4ecdc';G='#7c9a86'
q.kiste(-.3,.4,0,3.0,1.5,1.7,W);q.giebel(-.3,.4,1.7,3.1,1.6,.42,ZI,True);q.dreh([(1.35,0),(1.35,2.1),(1.42,2.12),(1.42,2.2),(1.2,2.2)],W,8,1.05,.3,w0=pi/8);q.dreh([(1.2,2.2),(1.2,2.75),(1.3,2.78),(1.3,2.88),(1.2,2.9)],W,8,1.05,.3,w0=pi/8)
K=[(1.2*c(a)**.9 if a<1.45 else .2,2.9+1.45*s(a)) for a in [i*1.45/9 for i in range(10)]];q.dreh(K+[(.2,4.36)],'#c4552f',8,1.05,.3,w0=pi/8)
for i in range(8):
    w=pi/8+i*pi/4
    for (r,z),(r2,z2) in zip(K,K[1:]): q.stab((1.05+r*c(w),.3+r*s(w),z),(1.05+r2*c(w),.3+r2*s(w),z2),.045,'#fbf4e6')
    w+=pi/8;q.dreh([(0,0),(.2,0),(.2,.02)],'#4b5b63',10,0,0) if 0 else q.bogen(1.05+1.115*c(w),.3+1.115*s(w),2.32,.34,.36,'#4b5b63',n=8,rahmen=G,re=(-s(w),c(w),0));q.bogen(1.05+1.25*c(w),.3+1.25*s(w),.9,.22,.8,'#4b5b63',.7,rahmen=G,re=(-s(w),c(w),0))
q.dreh([(.24,4.34),(.24,4.75),(.3,4.78),(.02,5.15)],W,8,1.05,.3);q.kugel(1.05,.3,5.2,.08,'#e8b83a',u=8,vv=6)
for z in(.35,.75,1.2,1.6): q.kiste(-.3,-.36,z,3.0,.03,.05,G)
for i in range(4): q.bogen(-1.5+i*.55,-.36,.45,.2,.95,'#4b5b63',.7,rahmen=G)
q.kiste(-2.35,-.1,0,.86,.86,3.9,'#f3dfd0')
for z in(.9,1.8,2.7,3.6): q.kiste(-2.35,-.1,z,.93,.93,.07,G)
for z,h in((1.95,.6),(2.85,.65)): 
    for d in(-.18,.18): q.bogen(-2.35+d,-.53,z,.17,h,'#4b5b63',.7,rahmen='#e0a996')
q.kiste(-2.35,-.1,3.9,1.02,1.02,.14,'#f7ead9');q.kiste(-2.35,-.1,4.04,.8,.8,.12,ZI,.3);q.fertig(25)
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
# ---- Hamburg: Elbphilharmonie und eine Hafenbarkasse
q=Teil('hamburg');q.kiste(0,.4,0,3.5,1.7,1.5,'#a4523c')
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
for x,f,h in((-2.75,'#e3b45c',2.2),(-1.9,'#7fa58c',2.5),(1.95,'#d77a62',2.45),(2.8,'#8fb3cf',2.15)):
    q.kiste(x,.4,0,.8,.9,h,f)
    for k in range(4): q.kiste(x,.0,h+k*.16,.8-k*.2,.1,.16,f)
    q.giebel(x,.45,h,.8,.8,.62,ZI);q.kugel(x,.0,h+.72,.06,'#f7efdd',u=6,vv=4)
    for e in range(3): [q.kiste(x+d,-.06,.55+e*.56,.16,.03,.32,'#fdf8ea') for d in(-.22,0,.22)];[q.kiste(x+d,-.075,.57+e*.56,.12,.03,.28,'#40586a') for d in(-.22,0,.22)]
    q.bogen(x,-.05,0,.2,.42,'#5b3d2a',rahmen='#fdf8ea')
q.fertig(30)
# ---- Sylt: Leuchtturm, Friesenhaus, Strandkoerbe
q=Teil('sylt');x=-1.5;q.dreh([(.62,0),(.52,1.5,'#fdfdfb'),(.48,2.1,'#2b2f36'),(.42,3.2,'#fdfdfb'),(.6,3.25,'#2b2f36'),(.6,3.32,'#2b2f36'),(.34,3.32,'#2b2f36'),(.34,3.72,'#ffe9a3'),(.42,3.74,'#2b2f36'),(.0,4.12,'#2b2f36')],'#fff',20,x,.3)
for i in range(12): w=2*pi*i/12;q.stab((x+.57*c(w),.3+.57*s(w),3.3),(x+.57*c(w),.3+.57*s(w),3.52),.014,'#2b2f36',4)
q.bogen(x,-.31,0,.26,.55,'#2b2f36',rahmen='#d8dde0');[q.bogen(x,.3-.5+z*.03,z,.13,.25,'#4a5f70') for z in(1.1,2.45)]
q.kiste(1.2,.7,0,2.0,1.1,.75,'#a4523c');q.giebel(1.2,.7,.73,2.3,1.5,1.0,'#b49a6e',True);q.kiste(1.2,.35,.7,.6,.6,.5,'#a4523c');q.giebel(1.2,.35,1.2,.75,.8,.45,'#b49a6e');q.bogen(1.2,.145,0,.28,.6,'#2f6ea0',rahmen='#fff')
for d in(-.72,-.42,.42,.72): q.kiste(1.2+d,.14,.25,.2,.03,.32,'#fff');q.kiste(1.2+d,.125,.27,.15,.03,.28,'#40586a')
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
fels(.35,.9,2.6,2.3,'#7ea062','#86a86a');z=2.25;F='#f1ead9'
q.kiste(.35,.9,z,2.1,1.0,.6,F);q.kiste(.15,.95,z+.6,1.35,.8,.55,F);q.giebel(.15,.95,z+1.15,1.45,.9,.35,'#8a8f92',True);q.kiste(1.05,.8,z,.55,.7,1.2,F);q.kiste(1.05,.8,z+1.2,.62,.78,.42,'#8a5a48',.1)
for x,y,h in((-.75,.6,1.0),(1.45,.55,.8),(-.35,.5,.75)): q.dreh([(.24,0),(.24,h),(.3,h),(0,h+.45,'#8a5a48')],F,12,x,y,z)
for i in range(9): q.kiste(-.5+i*.2,.39,z+.25,.07,.03,.14,DU)
for i in range(6): q.kiste(-.35+i*.2,.54,z+.8,.07,.03,.16,DU)
G='#7fb09a';q.kiste(-1.5,-.55,0,1.5,1.0,1.05,'#f6efe0');q.giebel(-1.5,-.55,1.05,1.6,1.1,.35,G,True)
for x in(-2.15,-.85): q.kiste(x,-.95,0,.46,.46,1.75,'#fbf5e8');q.kiste(x,-.95,1.75,.54,.54,.07,'#e2d6bd');q.dreh([(.24,1.82),(.29,1.98),(.2,2.14),(.09,2.24),(.1,2.34),(0,2.5)],G,12,x,-.95);q.bogen(x,-1.18,1.2,.16,.36,DU);q.bogen(x,-1.18,.35,.16,.36,DU)
q.dreh([(.4,1.1),(.4,1.5),(.46,1.52),(.38,1.78),(.2,1.95),(.09,2.0),(.09,2.15),(0,2.25)],G,16,-1.5,-.45);[q.bogen(-1.5+d,-1.05,0,.18,.45,'#5b4634',rahmen='#e2d6bd') for d in(-.3,0,.3)]
for x,f in((.15,'#f0c9a0'),(.8,'#cfe0d4'),(1.45,'#f3e2b0'),(2.1,'#e6b8a8')):
    q.kiste(x,-.75,0,.6,.7,1.15,f);q.giebel(x,-.75,1.15,.66,.78,.38,'#9a5a48',True);[q.kiste(x+d,-1.105,.3+e*.42,.12,.02,.22,DU) for d in(-.15,.15) for e in(0,1)]
q.fertig(25)
# ---- Krakau: Marienkirche und Tuchhallen
q=Teil('krakau');K='#b3593f'
q.kiste(-1.2,.5,0,1.7,2.0,1.9,K);q.giebel(-1.2,.5,1.9,1.8,2.1,1.0,'#8a4a3a');
q.kiste(-1.95,-.5,0,.72,.72,3.6,K);q.kiste(-.45,-.5,0,.72,.72,3.0,K)
for z in(.9,1.8,2.7): q.kiste(-1.95,-.5,z,.78,.78,.06,'#e9d9bd');q.kiste(-.45,-.5,z,.78,.78,.06,'#e9d9bd')
q.dreh([(.42,3.6),(.42,4.05),(.47,4.07),(.34,4.15),(.0,5.55)],'#5f6b66',8,-1.95,-.5,w0=pi/8);[q.dreh([(.09,3.95),(.09,4.25),(0,4.75)],'#5f6b66',6,-1.95+.36*c(pi/4*i),-.5+.36*s(pi/4*i)) for i in range(8)];q.dreh([(.17,4.72),(.19,4.8),(.13,4.86)],'#e8b83a',10,-1.95,-.5)
q.dreh([(.4,3.0),(.42,3.25),(.3,3.45),(.15,3.55),(.15,3.72),(.2,3.75),(0,4.05)],'#5f6b66',8,-.45,-.5,w0=pi/8);q.kugel(-1.95,-.5,5.58,.06,'#e8b83a',u=6,vv=4)
for x in(-1.95,-.45):
    for z in(1.05,1.95,2.8): 
        if z<2.5 or x<-1: q.bogen(x,-.86,z,.2,.58,'#3b2c2c',.8,rahmen='#e9d9bd')
q.bogen(-1.2,-.5,.95,.5,1.35,'#5d88a5',.7,rahmen='#e9d9bd');q.bogen(-1.2,-.5,0,.46,.75,'#4a3020',.4,rahmen='#e9d9bd')
q.kiste(1.75,.2,0,2.7,1.1,1.15,'#f0d9a6');q.kiste(1.75,.2,1.15,2.8,1.2,.09,'#fff6e0');q.kiste(1.75,.2,1.24,2.6,.95,.34,'#f0d9a6')
for i in range(9): q.bogen(.6+i*.288,-.35,.08,.2,.62,'#6d4c36',rahmen='#fff6e0')
for i in range(10): q.kiste(.48+i*.283,-.3,1.58,.17,.12,.2,'#fff6e0',.5)
q.giebel(1.75,.25,1.56,2.5,.8,.4,'#a5513b',True);q.kiste(1.75,-.38,0,.72,.3,1.7,'#f6e4b8');q.giebel(1.75,-.38,1.7,.76,.34,.36,'#a5513b');q.bogen(1.75,-.53,0,.36,.8,'#5a3a28',rahmen='#fff6e0');q.fertig(25)
# ---- Natur und Fahrzeuge
random.seed(4)
for name,t in(('baum1',((0,0,1.55,.72),(-.42,.1,1.25,.5),(.42,-.05,1.3,.52),(.1,-.3,1.15,.45))),('baum2',((0,0,1.9,.62),(.3,.1,1.45,.55),(-.32,-.05,1.4,.52)))):
    q=Teil(name);q.stab((0,0,-.05),(0,0,1.2),.11,'#8a6242',7,.07);q.stab((0,0,.75),(.3,0,1.15),.045,'#8a6242',5);[q.kugel(x,y,z,r,('#5fa84f','#6fb65a','#569a4a','#7cc064')[i] if name=='baum1' else ('#8abf4f','#79b049','#9acb5c')[i],1,1,.92,14,10,.34,i+1,.66) for i,(x,y,z,r) in enumerate(t)];q.fertig(180)
q=Teil('zypresse');q.stab((0,0,-.05),(0,0,.4),.07,'#7a5638',6);q.dreh([(0,.18),(.24,.4),(.3,.9),(.24,1.7),(.12,2.35),(0,2.75)],'#3f7a4b',9);q.fertig(60)
q=Teil('tanne');q.stab((0,0,-.05),(0,0,.5),.09,'#7a5638',6);[q.dreh([(0,.3+i*.5),(.72-i*.17,.34+i*.5),(.06,1.05+i*.52)],('#3f7f56','#478a5e','#529668','#5fa374')[i],10) for i in range(4)];q.fertig(30)
q=Teil('busch');[q.kugel(x,y,.2,r,f,1,1,.85,11,7,.3,i,.62) for i,(x,y,r,f) in enumerate(((0,0,.34,'#68ad55'),(.32,.05,.25,'#7bbd62'),(-.3,-.03,.27,'#5b9f4e')))];q.fertig(180)
for name,fb in(('blume1','#ff6b57'),('blume2','#ffc83d'),('blume3','#ffffff'),('blume4','#8f7ae0')):
    q=Teil(name)
    for i,(x,y,h) in enumerate(((0,0,.42),(.16,.07,.32),(-.13,.1,.34),(.05,-.13,.27))):
        q.stab((x,y,-.02),(x*1.15,y*1.1,h),.013,'#4f9a4a',3);X,Y=x*1.15,y*1.1
        for k in range(6): w=k*pi/3+i;o=Vector((X,Y-.01,h+.025));A=[o+Vector((c(w+d)*r,s(w+d)*r*.8-.012*(r>.03),s(w+d)*r*.45+.012*(r>.06))) for d,r in((-.3,.03),(-.42,.082),(0,.108),(.42,.082),(.3,.03))];q.fl([q.v(p) for p in A],fb,1-.06*(k%2));q.fl([q.v(p) for p in A[::-1]],fb,.85)
        q.kugel(X,Y-.02,h+.04,.034,'#ffc83d' if fb!='#ffc83d' else '#a3480f',1,1,.8,5,4)
        a=[q.v(p) for p in((x,y,h*.3),(x+.11,y-.02,h*.55),(x+.02,y-.02,h*.5))];q.fl(a,'#5fae55');q.fl([q.v(p.co.copy()) for p in a[::-1]],'#5fae55')
    q.fertig(70)
q=Teil('gras')
for i in range(9):
    w=i*2.4;r=.03+.02*i;x,y=r*c(w),r*s(w);h=.24+.12*random.random();a=[q.v(p) for p in((x-.022,y,-.02),(x+.022,y,-.02),(x+.05*c(w),y+.04*s(w),h))];q.fl(a,'#74b85a' if i%2 else '#8ac96c');q.fl([q.v(p.co.copy()) for p in a[::-1]],'#74b85a')
q.fertig(0)
q=Teil('wolke');[q.kugel(x,y,z,r,'#ffffff',1.15,1,.8,14,10,.16,i,.92) for i,(x,y,z,r) in enumerate(((0,0,.1,.62),(.65,.05,0,.44),(-.66,0,0,.47),(.25,-.1,.32,.42),(-.28,.1,.3,.44),(1.1,0,-.1,.28),(-1.12,0,-.1,.28)))];q.fertig(180)
q=Teil('flugzeug');q.dreh([(0,-1.5),(.12,-1.42),(.26,-1.1),(.3,-.4),(.3,.5),(.2,1.2),(.07,1.7),(0,1.75)],'#ffffff',14);me=q.fertig(60);me.data.transform(Matrix.Rotation(-pi/2,4,'Y'))
q=Teil('fluegel')
for sy in(-1,1):
    for x0,x1,x2,x3,y,z0,z1,f in((.45,-.15,-.55,-.3,1.75,-.06,.08,'#ff6b57'),(-1.2,-1.5,-1.75,-1.62,.62,.1,.14,'#ff6b57')):
        A=[(x0,0,z0),(x1,0,z0),(x2,sy*y,z1),(x3,sy*y,z1)];V=[q.v(p) for p in A]+[q.v((p[0],p[1],p[2]+.05)) for p in A];
        for k in((0,1,2,3),(7,6,5,4),(0,3,7,4),(1,0,4,5),(2,1,5,6),(3,2,6,7)): q.fl([V[i] for i in(k if sy>0 else k[::-1])],f)
    q.dreh([(.11,0),(.11,.4),(.08,.42)],'#d8e4ec',8,0,0) if 0 else q.stab((.35,sy*.72,-.1),(-.12,sy*.72,-.1),.1,'#dfe9f0',8,.075)
A=[(-1.15,0,.22),(-1.62,0,.16),(-1.85,0,.85),(-1.62,0,.85)];[q.fl([q.v((p[0],y,p[2])) for p in(A if y<0 else A[::-1])],'#ffc83d') for y in(-.03,.03)];[q.kiste(1.0-i*.24,sy*.285,.06,.1,.04,.11,'#3f7ea6') for i in range(9) for sy in(-1,1)];q.kiste(1.28,0,.1,.12,.3,.1,'#27506b');q.fertig(30)
q=Teil('camper');q.kiste(0,0,.3,2.3,1.0,.62,'#ff7d68');q.kiste(-.08,0,.92,2.1,.96,.62,'#fff8ea',.94);q.kiste(-.2,0,1.54,1.3,.7,.12,'#e9e2d2');q.kiste(0,-.505,.88,2.3,.02,.07,'#fff');[q.kiste(-.78+i*.52,-.475,1.03,.42,.03,.34,'#5e9cbc') for i in range(4)];[q.kiste(-.78+i*.52,.475,1.03,.42,.03,.34,'#5e9cbc') for i in range(4)];q.kiste(.96,0,1.02,.06,.8,.38,'#5e9cbc');q.kiste(1.14,0,.36,.08,.95,.12,'#e8e8e4');[q.kugel(1.16,d,.66,.09,'#fff1b8',.5,1,1,8,6) for d in(-.33,.33)]
q.fertig(30)
q=Teil('rad');[q.stab((0,-.09,0),(0,.09,0),r,f,14) for r,f in((.27,'#2f3338'),)];[q.stab((0,-.1,0),(0,.1,0),r,f,10) for r,f in((.14,'#e8e8e4'),)];q.fertig(30)
q=Teil('moewe');q.kugel(0,0,0,.13,'#ffffff',2.0,.8,.8,10,6);q.kugel(.27,0,.06,.075,'#ffffff',1.1,1,1,8,6);q.stab((.33,0,.05),(.43,0,.03),.02,'#f2a33a',4,.004);q.fertig(80)
for sy,nm in((1,'moewe-l'),(-1,'moewe-r')):
    q=Teil(nm);A=[(.12,0,0),(-.12,0,0),(-.16,sy*.38,.05),(.08,sy*.36,.05)];B=[(.08,sy*.36,.05),(-.16,sy*.38,.05),(-.2,sy*.74,-.02)]
    for L,f in((A,'#eef3f6'),(B,'#8d9aa5')): q.fl([q.v(p) for p in L],f);q.fl([q.v((p[0],p[1],p[2]-.012)) for p in L[::-1]],f)
    q.fertig(0)
# ---- Klein verpacken: Punkte als int16, Normalen als int8, Farben als uint8, alles gzip. Gelesen von quellen/orte.js
import numpy as np,gzip,json
kopf=[];dat=b'';ges=0
for o in bpy.data.objects:
    m=o.data;m.calc_loop_triangles();nl=len(m.loops);P=np.zeros(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',P);P=P.reshape(-1,3);LV=np.zeros(nl,np.int32);m.loops.foreach_get('vertex_index',LV);NO=np.array([q.vector[:] for q in m.corner_normals],np.float32);C=np.zeros(nl*4,np.float32);m.color_attributes['Farbe'].data.foreach_get('color',C);C=C.reshape(-1,4)[:,:3];T=np.array([q.loops[:] for q in m.loop_triangles],np.int32)
    P=np.c_[P[:,0],P[:,2],-P[:,1]];NO=np.c_[NO[:,0],NO[:,2],-NO[:,1]];g=float(np.abs(P).max());srgb=np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-9)**(1/2.4)-.055)
    A=np.c_[np.round(P[LV]/g*32767),np.round(NO*127),np.round(srgb*255)].astype(np.int32);U,inv=np.unique(A,axis=0,return_inverse=True);I=inv.reshape(-1)[T].astype(np.uint16);assert len(U)<65536;ges+=len(T)
    kopf.append([o.name,round(g,5),len(U),I.size]);dat+=U[:,:3].astype('<i2').T.tobytes()+U[:,3:6].astype(np.int8).T.tobytes()+U[:,6:].astype(np.uint8).T.tobytes()+I.astype('<u2').tobytes()
k=json.dumps(kopf,separators=(',',':')).encode();k+=b' '*((-len(k))%4);open(AUS,'wb').write(gzip.compress(len(k).to_bytes(4,'little')+k+dat,9,mtime=0));print('Dreiecke',ges,os.path.getsize(AUS)//1024,'KB')
