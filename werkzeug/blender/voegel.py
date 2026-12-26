"""Moewe, Stadttaube und Kraehe: jede Feder wird einzeln gemalt (Kiel, Aeste, weiche Kanten), daraus ein Bild je Art. Schreibt assets/figuren/voegel.glb
Aufruf: python3 -B werkzeug/blender/voegel.py      Netze je Art: -rumpf (Flug), -steht, -kopf, -schwanz, -fluegel (eine Seite, gebogen wird im Browser), -zu (angelegter Fluegel), -bein"""
import bpy,os,sys,math,cv2,numpy as np
H=os.path.dirname(os.path.abspath(__file__));AUS=os.path.dirname(os.path.dirname(H))+'/assets/figuren/voegel.glb';TMP=os.environ.get('ZWISCHEN','/tmp');rng=np.random.default_rng(7)
F=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)
mix=lambda a,b,t:a+(b-a)*np.clip(t,0,1)[...,None] if np.ndim(t) else a+(b-a)*min(1,max(0,t))
gl=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
AB,AH=1024,1360 # Bild je Art. Bereiche: (x0,y0,Breite,Hoehe)
OBEN=(0,0,1024,400);UNTEN=(0,400,1024,400);LEIB=(0,800,1024,220);ZU=(0,1032,640,226);SCHW=(654,1032,286,226);KLEIN=(0,1270,1024,90)
S=2 # doppelt so gross malen, dann verkleinern
def rausch(h,w,g):
    r=rng.normal(size=(max(2,h//g+2),max(2,w//g+2))).astype(np.float32);return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)
def feder(B,a,b,br,farbe,spitz=.5,kiel=.16,schatten=.34,rund=1.,seite=0.,aeste=.05,saum=None):
    """malt eine Feder von a (Kiel) nach b (Spitze). farbe(t,s) mit t 0..1 laengs, s -1..1 quer. B: Bild (h,w,4) Farbe 0..255, Deckung 0..1"""
    a=np.array(a,np.float32);b=np.array(b,np.float32);d=b-a;l=np.hypot(*d);d/=l;q=np.array([-d[1],d[0]]);r=br*1.5+6;x0,y0=np.floor(np.minimum(a,b)-r).astype(int);x1,y1=np.ceil(np.maximum(a,b)+r).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,B.shape[1]),min(y1,B.shape[0])
    if x1<=x0 or y1<=y0: return
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);u=(xx-a[0])*d[0]+(yy-a[1])*d[1];v=(xx-a[0])*q[0]+(yy-a[1])*q[1];t=u/l;v=v-seite*br*np.sin(np.clip(t,0,1)*math.pi)
    tt=np.clip(t,0,1);w=br*np.minimum(1,.55+tt*2.2)*np.where(tt>1-spitz,np.sqrt(np.clip(1-((tt-1+spitz)/spitz)**2,0,1))**rund,1)
    dist=np.minimum(w-np.abs(v),np.minimum((1-t)*l,(t+.03)*l));al=np.clip(dist/1.6+.5,0,1)
    if schatten: # weicher Schatten auf die Feder darunter
        sh=np.clip((w+br*.35-np.abs(v-br*.22))/(br*.5),0,1)*np.clip((1.02-t)*l/(br*.4),0,1)*np.clip((t+.02)*l/8,0,1);T=B[y0:y1,x0:x1];T[...,:3]*=(1-schatten*sh*(1-al))[...,None]
    s=np.clip(v/np.maximum(w,1e-3),-1,1);c=farbe(tt,s).astype(np.float32)
    licht=1+.07*(-s)-.10*np.abs(s)**4+aeste*np.sin((np.abs(v)*1.15+u*.75)*1.05)*(1-np.abs(s)**2)*.8;licht=licht-kiel*np.exp(-(v/(br*.06+.9))**2)*(tt<.97)+kiel*.6*np.exp(-((v+br*.10+1.2)/(br*.05+.8))**2)*(tt<.95)
    c=c*licht[...,None]
    if saum is not None: c=mix(c,saum,.75*gl(.80,.98,np.maximum(np.abs(s),1-(1-tt)*l/(br*1.3)))*(tt>.35))
    T=B[y0:y1,x0:x1];T[...,:3]=T[...,:3]*(1-al[...,None])+c*al[...,None];T[...,3]=np.maximum(T[...,3],al)
def einfarbig(c): c=F(c) if isinstance(c,str) else c;return lambda t,s:np.broadcast_to(c,t.shape+(3,))
ART={
 'moewe':dict(span=.82,arm=.42,tief=.155,hand=.165,decke='#a9b4be',arms='#a4afba',hand1='#a2adb8',spitze='#22252b',unten='#eef1f3',unten2='#dfe4e8',fleck='#ffffff',saum='#ffffff'),
 'taube':dict(span=.52,arm=.40,tief=.150,hand=.150,decke='#9fabb8',arms='#98a4b1',hand1='#7d8997',spitze='#4b545f',unten='#dce2e7',unten2='#bcc6cf',fleck=None,saum=None),
 'kraehe':dict(span=.58,arm=.40,tief=.170,hand=.175,decke='#2c313a',arms='#282d35',hand1='#24282f',spitze='#1c1f25',unten='#343a44',unten2='#2a2f37',fleck=None,saum='#434c5b')}
XV,XH=.075,-.225 # Fluegelbild: x von vorn (.075) bis hinten (-.225), y von 0 bis Spannweite
def fluegel(k,unten):
    A=ART[k];w,h=OBEN[2]*S,OBEN[3]*S;B=np.zeros((h,w,4),np.float32);B[...,:3]=F(A['unten2'] if unten else A['arms']);sp=A['span'];px=lambda x,y:(y/sp*w,(XV-x)/(XV-XH)*h);la=sp*A['arm'];sk=w/sp
    if unten: a1,h1,de=A['unten2'],A['unten2'],A['unten']
    else: a1,h1,de=A['arms'],A['hand1'],A['decke']
    # Vorderkante: am Arm leicht gewoelbt, an der Hand laeuft sie in die oberste Schwungfeder aus
    ws_=-math.tan(math.radians(12 if k=='moewe' else 7));y9=la*.94+.055*sp;kante=lambda y:np.where(y<la,.045+.012*np.sin(np.clip(y/la,0,1)*math.pi),.045+(ws_*(y-la))*gl(la*.9,la*1.5,np.asarray(y,np.float32)));vk=lambda y:float(kante(y))
    # Handschwingen von innen nach aussen, die aeusseren zuletzt darunter
    nh=10
    for i in range(nh-1,-1,-1):
        u=i/(nh-1);w_=math.radians(-78+u**.85*(78-(12 if k=='moewe' else 7)));l=A['hand']*.98+(sp-la-A['hand']*.98-.01)*u**.75;ya=la*.94+.10*sp*u*.55;xa=vk(ya)-.0175-.012*(1-u);xb=xa+l*math.sin(w_);yb=min(sp*.995,ya+l*math.cos(w_));basis,sz=F(h1),F(A['spitze']) if not unten else mix(F(A['spitze']),F(A['unten2']),.25 if k=='moewe' else .45)
        def fa(t,s,u=u,basis=basis,sz=sz):
            gr=(1.08-.62*u) if k=='moewe' else (.80-.35*u);c=mix(np.broadcast_to(basis,t.shape+(3,)),sz,gl(gr-.05,gr+.05,t+.05*s)*(1 if (k!='moewe' or u>.32) else 0))
            if A['fleck'] and u>.30: c=mix(c,F(A['fleck']),gl(.945,.965,t));c=mix(c,F(A['fleck']),(gl(.80,.82,t)*(1-gl(.885,.905,t))*(s>-.55)) if u>.85 else 0*t)
            return mix(c,F('#ffffff'),.16*np.clip(-s,0,1)) if not unten else c
        feder(B,px(xa,ya),px(xb,yb),(.0165+.004*(1-u))*sk,fa,spitz=.30,kiel=.22,schatten=.42,seite=.12)
    # Armschwingen
    na=13
    for i in range(na-1,-1,-1):
        u=(i+.5)/na;y=la*u;t_=A['tief']*(1.02-.05*u);f0=F(a1);sa=F(A['saum']) if A['saum'] else mix(F(a1),F('#ffffff'),.25)
        def fa(t,s,f0=f0): 
            c=np.broadcast_to(f0,t.shape+(3,))
            if k=='taube': c=mix(c,F('#333a44') if not unten else F('#8b96a2'),gl(.80,.84,t)*(1-gl(.93,.97,t)))
            return mix(c,sa,gl(.88,.93,t)) if k=='moewe' else c
        feder(B,px(vk(y)-.02,y),px(vk(y)-t_-.012,y+.012),la/na*.80*sk,fa,spitz=.26,kiel=.14,schatten=.30)
    # Deckfedern in vier Lagen, nach vorn immer kleiner
    for r_,(tief,nn,br) in enumerate(((.66,17,.74),(.47,21,.76),(.31,26,.80),(.17,30,.86))):
        yy=np.linspace(0,sp*(.70,.74,.78,.80)[r_],nn)
        for i in range(nn-1,-1,-1):
            y=yy[i];st=yy[1]-yy[0];aus_=max(0,(y-la)/(sp-la));t_=(A['tief'] if y<la else A['tief']*(1-.52*aus_))*tief;f0=F(de)*(1+rng.normal()*.018);x0=vk(y)+.004;sw=math.radians(-82+aus_*52);q=t_+.012
            def fa(t,s,f0=f0,r_=r_):
                c=np.broadcast_to(f0,t.shape+(3,))
                if k=='taube' and r_==0 and y<la*1.02: c=mix(c,F('#333a44') if not unten else c[0,0],gl(.72,.78,t)*(1-gl(.94,.98,t))) if not unten else c
                return c
            feder(B,px(x0,y),px(x0+q*math.sin(sw),y+q*math.cos(sw)),st*br*sk,fa,spitz=.55,kiel=.05,schatten=.17,aeste=.03,saum=mix(f0,F('#ffffff'),.16 if k!='kraehe' else .13))
    # Vorderkante: weich gerundet, kleine Federn
    yy,xx=np.mgrid[:h,:w].astype(np.float32);Y=xx/w*sp;X=XV-yy/h*(XV-XH);kn=kante(Y);d=kn+.001-X;rand=np.clip(d*sk/2+.5,0,1);inn=(d<.030)&(Y<sp*.86);f=F(de)*(1.05 if not unten else 1.)
    k_=(1-gl(.012,.030,d))*(1-gl(sp*.62,sp*.80,Y))*(d>0);B[...,:3]=mix(B[...,:3],f*(1+.03*rausch(h,w,10)[...,None]),k_);B[...,3]=np.where((d>0)&(d<.03)&(Y<sp*.72),1,B[...,3])*rand
    if k=='kraehe': B[...,:3]=mix(B[...,:3],F('#4d6482'),.16*gl(.3,.9,np.sin(Y*60+X*40)*.5+.5)*(.4 if unten else 1))
    return B
WE,GRA=F('#fdfdfc'),F('#a6b1bb')
def leib(k):
    """abgewickelter Rumpf mit Kopf: links Schwanz, rechts Schnabel, oben Ruecken, unten Bauch"""
    w,h=LEIB[2]*S,LEIB[3]*S;yy,xx=np.mgrid[:h,:w].astype(np.float32);x=xx/w;o=1-yy/h;r=rausch(h,w,26)*.5+rausch(h,w,70)*.5;ox=o+r*.012;X=x+r*.006
    if k=='moewe': c=np.broadcast_to(WE,(h,w,3))*1.;c=mix(c,F('#e3e7ea'),.55*gl(.35,.0,o));c=mix(c,GRA,gl(.60,.68,ox)*gl(.13,.20,X)*(1-gl(.545,.625,X)))
    elif k=='taube':
        c=mix(np.broadcast_to(F('#a4afbb'),(h,w,3))*1.,F('#8b97a5'),gl(.35,.8,o));c=mix(c,F('#dfe5ea'),gl(.62,.72,ox)*gl(.10,.14,X)*(1-gl(.22,.27,X)))
        hals=gl(.60,.68,X)*(1-gl(.80,.86,X));gr=.5+.5*np.sin(X*30+o*4+r*.25);c=mix(c,mix(np.broadcast_to(F('#5b8c80'),(h,w,3)),F('#80688c'),gl(.25,.75,gr*.6+(1-o)*.5)),hals*.72);c=mix(c,F('#66727f'),gl(.80,.88,X))
    else: c=mix(np.broadcast_to(F('#262a31'),(h,w,3))*1.,F('#3c4759'),.65*gl(.45,.95,o)*(.6+.4*np.sin(X*30+r)))
    # Federschuppen: versetzte Reihen, am Kopf fein, am Bauch flaumig
    B=np.dstack([c,np.ones((h,w))]).astype(np.float32);G=B[...,:3].copy();nr=46
    for i in range(nr): # vom Schwanz zum Kopf, damit die vorderen Federn ueber den hinteren liegen
        x0=.045+.80*i/(nr-1);f_=1-.62*float(gl(.55,.80,np.float32(x0)));nv=int(9/f_)
        for j in range(nv+1):
            y0=(j+.5*(i%2)+rng.normal()*.10)/nv;px_=min(w-1,max(0,int(x0*w)));py=min(h-1,max(0,int(y0*h)));f0=G[py,px_]*(1+rng.normal()*.012);oben=1-y0
            feder(B,((x0+.030*f_)*w,y0*h),((x0-.030*f_)*w,(y0+rng.normal()*.012)*h),h/nv*.66,einfarbig(f0),spitz=.6,kiel=.0,schatten=(.10 if k!='kraehe' else .16)*(.45+.55*oben),aeste=.025,saum=mix(f0,F('#ffffff'),.10 if k!='kraehe' else .09))
    c=mix(B[...,:3],G,.30+.5*gl(.80,.88,x))
    c=c*(1+.022*rausch(h,w,3)+.015*rausch(h,w,9))[...,None]
    return np.dstack([c,np.ones((h,w))])
def zu(k):
    """angelegter Fluegel: links vorn (Schulter), rechts hinten (Spitzen)"""
    A=ART[k];w,h=ZU[2]*S,ZU[3]*S;B=np.zeros((h,w,4),np.float32);B[...,:3]=F(A['decke']);P=lambda u,v:(u*w,v*h)
    if k=='moewe':
        for i in range(6): u=i/5;feder(B,P(.50+.03*i,.50+.05*i),P(.985-.055*i,.42+.055*i),h*.055,lambda t,s:mix(np.broadcast_to(F('#23262c'),t.shape+(3,)),F('#ffffff'),gl(.93,.955,t)),spitz=.22,kiel=.25,schatten=.4)
    else:
        for i in range(6): feder(B,P(.45+.03*i,.48+.05*i),P(.985-.05*i,.44+.06*i),h*.06,einfarbig(A['spitze']),spitz=.25,kiel=.2,schatten=.4,saum=mix(F(A['spitze']),F('#ffffff'),.15))
    n=11 # lange Armfedern, unten beginnend
    for i in range(n):
        v=.93-.70*i/(n-1);feder(B,P(.16,v*.86+.06),P(.83-.30*max(0,v-.23)/.70,v*.93+.02),h*.062,(lambda t,s:mix(np.broadcast_to(F('#a6b1bb'),t.shape+(3,)),F('#ffffff'),gl(.86,.90,t))) if k=='moewe' else (lambda t,s:mix(np.broadcast_to(F(A['arms']),t.shape+(3,)),F('#2b313a'),gl(.80,.83,t)*(1-gl(.945,.97,t)))) if k=='taube' else einfarbig(A['arms']),spitz=.2,kiel=.12,schatten=.3,saum=mix(F(A['arms']),F('#ffffff'),.22) if k=='kraehe' else None)
    for r_,(ue,nn,br,ll) in enumerate(((.60,10,.062,.30),(.46,12,.055,.25),(.33,13,.050,.21),(.21,14,.047,.17),(.11,14,.045,.13))):
        for i in range(nn):
            v=.90-.76*i/(nn-1);f0=F(A['decke'])*(1+rng.normal()*.02);ub=ue*(1.03-.24*max(0,v-.14)/.76)+.012*math.sin(v*9)
            def fa(t,s,f0=f0,r_=r_,v=v):
                c=np.broadcast_to(f0,t.shape+(3,))
                return mix(c,F('#2b313a'),gl(.66,.72,t)*(1-gl(.93,.97,t))) if k=='taube' and r_==0 and v>.22 else c
            feder(B,P(ub-ll,v*.9+.05),P(ub,v),h*br,fa,spitz=.5,kiel=.05,schatten=.2,aeste=.035,saum=mix(f0,F('#ffffff'),.2 if k!='kraehe' else .15))
    yy,xx=np.mgrid[:h,:w].astype(np.float32);u=xx/w;v=yy/h;ob=.10-.09*np.sin(np.clip(u/.5,0,1)*math.pi/2)+.40*gl(.55,1.02,u);un=.80+.17*np.sin(np.clip(u/.42,0,1)*math.pi/2)-.42*gl(.60,1.05,u)
    vorn=np.sqrt(np.clip(1-((.13-u)/.13).clip(0,1)**2,0,1));mi=.46;ob=mi-(mi-ob)*vorn;un=mi+(un-mi)*vorn;al=np.clip(np.minimum(v-ob,un-v)*h/3+.5,0,1);m=np.where(u<.30,al,B[...,3])>.5;pad=90;M=np.pad(m.astype(np.uint8),pad);M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(121,121)));M=cv2.GaussianBlur(M.astype(np.float32),(0,0),9)[pad:-pad,pad:-pad];gla=np.clip((M-.5)*14+.5,0,1);t=gl(.55,.68,u);B[...,3]=gla*(1-t)+B[...,3]*t;return B
def schwanz(k):
    w,h=SCHW[2]*S,SCHW[3]*S;B=np.zeros((h,w,4),np.float32);c={'moewe':'#fbfcfc','taube':'#8793a1','kraehe':'#262a32'}[k];B[...,:3]=F(c)
    for i in(0,11,1,10,2,9,3,8,4,7,5,6):
        q=(i-5.5)/5.5;feder(B,(w*.02,h*(.5+.10*q)),(w*(.97-.07*abs(q)),h*(.5+.38*q)),h*.062,(lambda t,s:mix(np.broadcast_to(F(c),t.shape+(3,)),F('#2f353e'),gl(.76,.81,t)*(1-gl(.965,.985,t)))) if k=='taube' else einfarbig(c),spitz=.16,kiel=.14,schatten=.22 if k!='moewe' else .13)
    return B
def klein(k):
    """Auge (Kreisbild), Schnabel oben und unten, Bein"""
    w,h=KLEIN[2]*S,KLEIN[3]*S;B=np.ones((h,w,4),np.float32);yy,xx=np.mgrid[:h,:w].astype(np.float32);r=np.hypot(xx-h/2,yy-h/2)/(h/2);ir=F({'moewe':'#f2d774','taube':'#e07a24','kraehe':'#3a2c22'}[k]);ri=F({'moewe':'#e0913a','taube':'#c9d1d6','kraehe':'#1a1c21'}[k])
    a=np.broadcast_to(ri,(h,w,3))*1.;a=mix(a,ir*(1),1-gl(.78,.82,r));a=mix(a,ir*.72,gl(.60,.80,r)*(1-gl(.78,.82,r)));a=mix(a,F('#0d0f13'),1-gl(.44,.48,r));a=mix(a,F('#ffffff'),1-gl(.13,.17,np.hypot(xx-h*.38,yy-h*.34)/(h/2)));B[...,:3]=a
    # Schnabel: Bereich h..h+3.4h, links Wurzel, rechts Spitze
    x=(xx-h*1.1)/(h*3.2);y=yy/h;s=(x>-.03)&(x<1.03);f={'moewe':'#eeb33c','taube':'#4a4d53','kraehe':'#1d2026'}[k];c=np.broadcast_to(F(f),(h,w,3))*(1.12-.30*y)[...,None];c=c*(1-.45*np.exp(-((y-.5)/.03)**2)*(x<.86))[...,None]
    if k=='moewe': c=mix(c,F('#cf3527'),np.exp(-(((x-.70)/.10)**2+((y-.78)/.16)**2)**2))
    if k=='taube': c=mix(c,F('#f3f0ea'),gl(.34,.26,x)*(y<.5))
    B[...,:3]=np.where(s[...,None],c,B[...,:3]);x=(xx-h*4.8)/(h*2);s=(x>0)&(x<1);f={'moewe':'#e8a6a0','taube':'#c94a40','kraehe':'#1f2228'}[k];c=np.broadcast_to(F(f),(h,w,3))*(1-.16*gl(.55,.9,(x*14)%1)-.18*y)[...,None];B[...,:3]=np.where(s[...,None],c,B[...,:3]);return B
def bild(k):
    G=np.zeros((AH,AB,4),np.float32)
    for (x,y,w,h),B in((OBEN,fluegel(k,0)),(UNTEN,fluegel(k,1)),(LEIB,leib(k)),(ZU,zu(k)),(SCHW,schwanz(k)),(KLEIN,klein(k))):
        B[...,:3]=B[...,:3].clip(0,255);m=B[...,3]>.35
        if not m.all(): # Farbe unter die durchsichtigen Raender ziehen, damit nichts dunkel ausfranst
            m_=cv2.erode(m.astype(np.uint8),np.ones((3,3)))>0;from scipy import ndimage as nd;i=nd.distance_transform_edt(~m_,return_distances=False,return_indices=True);C=B[i[0],i[1],:3];B[...,:3]=np.where(m_[...,None],B[...,:3],C)
        G[y:y+h,x:x+w]=cv2.resize(B,(w,h),interpolation=cv2.INTER_AREA)
    p=f'{TMP}/vogel-{k}.png';cv2.imwrite(p,np.dstack([G[...,2::-1],G[...,3:]*255]).clip(0,255).astype(np.uint8));return p
# ---------- Netze. Achsen in Blender: x vorn, y seitlich, z oben
bpy.ops.wm.read_factory_settings(use_empty=True);uv=lambda R,u,v:((R[0]+1.5+u*(R[2]-3))/AB,1-(R[1]+1.5+v*(R[3]-3))/AH)
class Netz:
    def __init__(q): q.V=[];q.U=[];q.P=[]
    def gitter(q,P,U,zu=False,dreh=False):
        """P,U: (a,b,3) und (a,b,2)"""
        n=len(q.V);a,b=P.shape[:2];q.V+=P.reshape(-1,3).tolist();q.U+=U.reshape(-1,2).tolist()
        for i in range(a-1):
            for j in range(b-1): f=[n+i*b+j,n+i*b+j+1,n+(i+1)*b+j+1,n+(i+1)*b+j];q.P.append(f[::-1] if dreh else f)
    def fertig(q,name,mt,v=lambda p:p):
        m=bpy.data.meshes.new(name);m.from_pydata([v(p) for p in q.V],[],q.P);l=m.uv_layers.new(name='UVMap');l.data.foreach_set('uv',np.array([q.U[i] for f in q.P for i in f],np.float32).ravel());m.materials.append(mt);m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));m.update();o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);print(name,len(m.polygons)*2);return o
def spline(R,m):
    R=np.array(R,float);n=len(R);O=[]
    for i in range((n-1)*m+1):
        k=min(n-2,i//m);t=(i-k*m)/m;a,b,c,d=R[max(0,k-1)],R[k],R[k+1],R[min(n-1,k+2)];p=.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3);p[0]=b[0]+(c[0]-b[0])*t;O.append(p)
    O=np.array(O);O[:,2:]=np.maximum(O[:,2:],.0015);return O
def leibnetz(q,R,K,n=28,dx=0,dz=0):
    P=spline(R,4);w=np.linspace(0,2*math.pi,n+1);k0,k1=K[0][0],K[-1][0];G=np.stack([np.stack([np.full(n+1,r[0]-dx),r[2]*np.sin(w),r[1]-dz+r[3]*np.cos(w)],-1) for r in P]);u=(P[:,0]-k0)/(k1-k0);U=np.array([[uv(LEIB,float(np.clip(a,0,1)),1-(.5+.5*math.cos(b))) for b in w] for a in u]);q.gitter(G,U)
def kugelauge(q,x,y,z,r):
    for s_ in(-1,1):
        T=np.linspace(0,math.pi*.5,6);A_=np.linspace(0,2*math.pi,17);n=np.array([.22,s_*.96,.12]);n/=np.linalg.norm(n);e1=np.array([1,0,0])-n*n[0];e1/=np.linalg.norm(e1);e2=np.cross(n,e1);e2*=np.sign(e2[2]);c=np.array([x,s_*y,z])
        G=np.array([[c+r*(math.sin(t)*(math.cos(a)*e1+math.sin(a)*e2)+math.cos(t)*n*.62) for a in A_] for t in T]);U=np.array([[uv((KLEIN[0],KLEIN[1],90,90),.5+.49*math.sin(t)*math.cos(a),.5-.49*math.sin(t)*math.sin(a)) for a in A_] for t in T]);q.gitter(G,U,dreh=s_>0)
def schnabel(q,k,x,z):
    L,hh,bb,hak={'moewe':(.088,.0155,.0115,.012),'taube':(.040,.0085,.0070,.006),'kraehe':(.072,.0165,.0110,.006)}[k];T=np.linspace(0,1,12);w=np.linspace(0,2*math.pi,15);R=(int(KLEIN[0]+90*1.1),KLEIN[1],int(90*3.2),90);G=[];U=[]
    for t in T:
        f=(1-t**2.4)**.75+.02;mz=z-hak*t**3-.004*t;G.append([[x-.012+(L+.012)*t,bb*f*math.sin(a),mz+hh*f*math.cos(a)*(1+.12*math.sin(t*2.6)*(1 if k=='moewe' else 0))] for a in w]);U.append([uv(R,t,.5-.5*math.cos(a)) for a in w])
    q.gitter(np.array(G),np.array(U))
def schwanznetz(q,x,z,l,b,schmal=1):
    na,nb=9,9;a=np.linspace(0,1,na);s=np.linspace(-1,1,nb);G=np.array([[[x-l*u,b*v*(.16+.84*u**.8)*schmal,z+.012*(1-v*v)*(1 if schmal==1 else 1.6)-.012*u] for v in s] for u in a]);U=np.array([[uv(SCHW,u,.5+.5*v*(.30+.70*u**.8)) for v in s] for u in a]);q.gitter(G,U,dreh=True)
K={'moewe':[(-.25,.012,.012,.01),(-.19,.006,.04,.032),(-.09,-.006,.076,.07),(.03,-.012,.088,.086),(.13,.002,.07,.074),(.195,.028,.047,.053),(.25,.045,.046,.049),(.295,.046,.04,.041),(.33,.037,.022,.023),(.342,.034,.013,.015)],
 'taube':[(-.2,.012,.014,.01),(-.15,.006,.044,.034),(-.07,-.008,.074,.066),(.03,-.014,.082,.08),(.11,.004,.062,.066),(.155,.034,.037,.041),(.195,.052,.034,.035),(.225,.05,.026,.028),(.242,.045,.011,.013)]}
K['kraehe']=[(x*1.12,z,b*.98,h*.95) for x,z,b,h in K['taube']]
MASS={}
for k in ART:
    A=ART[k];mt=bpy.data.materials.new(k);mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF'];im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(bild(k));nt.links.new(im.outputs['Color'],bs.inputs['Base Color']);nt.links.new(im.outputs['Alpha'],bs.inputs['Alpha']);mt.surface_render_method='BLENDED';R=K[k];hs=5 if k=='moewe' else 4;x_,z_=R[-1][:2];kx,kz,kb,kh=R[-3]
    sl,sb={'moewe':(.165,.085),'taube':(.150,.072),'kraehe':(.185,.080)}[k]
    q=Netz();leibnetz(q,R,R);schnabel(q,k,x_,z_);kugelauge(q,kx+.008,kb*.90,kz+.011,.0098 if k=='moewe' else .0088);schwanznetz(q,R[1][0]+.05,.010,sl+.05,sb);q.fertig(k+'-rumpf',mt)
    # Fluegel: flaches Gitter mit leichter Woelbung, oben und unten eigenes Bild
    nu,nv=33,13;ya=np.linspace(0,A['span'],nu);xa=np.linspace(XV-.010,XH+.014,nv);G=np.array([[[x,y,.020*math.exp(-((x-.02)/.05)**2)*(1-y/A['span']*.8)-.10*max(0,-.02-x)**1.3] for x in xa] for y in ya]);q=Netz()
    q.gitter(G+np.array([0,0,.0015]),np.array([[uv(OBEN,y/A['span'],(XV-x)/(XV-XH)) for x in xa] for y in ya]));q.gitter(G-np.array([0,0,.0015]),np.array([[uv(UNTEN,y/A['span'],(XV-x)/(XV-XH)) for x in xa] for y in ya]),dreh=True);q.fertig(k+'-fluegel',mt)
    # am Boden: aufgerichteter Koerper, Kopf fuer sich
    kip=math.radians(20 if k!='taube' else 16);hb=.17 if k!='taube' else .125;c,s=math.cos(kip),math.sin(kip);v=lambda p:(p[0]*c-p[2]*s,p[1],hb+p[0]*s+p[2]*c);q=Netz();leibnetz(q,R[:hs]+[(R[hs][0],R[hs][1],R[hs][2]*.97,R[hs][3]*.97)],R);schwanznetz(q,R[1][0]+.05,.004,sl+.02,sb,.42)
    P=spline(R,6);an=lambda x,i:float(np.interp(x,P[:,0],P[:,i]));L0,L1={'moewe':(.135,-.345),'taube':(.118,-.262),'kraehe':(.130,-.300)}[k];na,nb=40,16
    for sy in(-1,1):
        G=[];U=[]
        for a in range(na+1):
            u=a/na;x=L0+(L1-L0)*u;xb=max(x,R[0][0]+.03);hh,zc,bb=an(xb,3),an(xb,1),an(xb,2);hinten=gl(.55,1.,np.float32(u));hoch_=(.148 if k!='kraehe' else .155)*(1-.35*float(hinten));ob=zc+max(hh,.03)*.90+.012*float(hinten);r1=[];r2=[]
            for w in range(nb+1):
                t=w/nb;z=ob-hoch_*t;n_=max(-1,min(1,(z-zc)/hh));y=bb*math.sqrt(max(0,1-n_*n_));y=max(y,(.030*(1-float(hinten))+.012)*(.55+.45*math.sin(min(1,t*1.6)*math.pi/2)));w_=.0085*math.sin(math.pi*min(1,.10+t*.86))**.6*min(1,u*7+.15)+.0022;r1.append((x,sy*(y+w_),z));r2.append(uv(ZU,u,t))
            G.append(r1);U.append(r2)
        q.gitter(np.array(G),np.array(U),dreh=sy>0)
    q.fertig(k+'-steht',mt,v);hx,hz=R[hs][:2];q=Netz();r=R[hs];an_=[(hx-r[3]*.95*math.cos(w),hz-.002,r[2]*.96*math.sin(w)+.001,r[3]*.95*math.sin(w)+.001) for w in(.12,.5,.9,1.25)];leibnetz(q,an_+R[hs:],R,dx=hx,dz=hz);schnabel(q,k,x_-hx,z_-hz);kugelauge(q,kx+.008-hx,kb*.90,kz+.011-hz,.0098 if k=='moewe' else .0088);q.fertig(k+'-kopf',mt)
    # Bein: Lauf mit Gelenk und drei Zehen nach vorn, eine nach hinten
    q=Netz();RB=(int(KLEIN[0]+90*4.8)+2,KLEIN[1],176,90);fu=-(hb-.045)+.006
    def rohr(P,rr):
        w=np.linspace(0,2*math.pi,9);P=[np.array(p,float) for p in P];G=[];U=[]
        for i,p in enumerate(P):
            d=P[min(len(P)-1,i+1)]-P[max(0,i-1)];d/=np.linalg.norm(d);e=np.cross(d,[0,1.,0]) if abs(d[1])<.9 else np.cross(d,[1.,0,0]);e/=np.linalg.norm(e);f=np.cross(d,e);G.append([p+rr[i]*(math.cos(a)*e+math.sin(a)*f) for a in w]);U.append([uv(RB,i/(len(P)-1),.5-.5*math.cos(a)) for a in w])
        q.gitter(np.array(G),np.array(U))
    rohr([(0,0,.03),(.004,0,0),(-.006,0,fu*.45),(.004,0,fu)],[.016,.011,.0068,.0062])
    for d,l in((-.55,.040),(0,.047),(.55,.040),(math.pi,.022)): rohr([(.004,0,fu),(.004+l*.5*math.cos(d),l*.5*math.sin(d),fu+.001),(.004+l*math.cos(d),l*math.sin(d),fu-.004)],[.0055,.0048,.0016])
    q.fertig(k+'-bein',mt);MASS[k]=[round(hx*c-hz*s,4),round(hb+hx*s+hz*c,4)]
print(MASS);bpy.ops.export_scene.gltf(filepath=AUS,export_format='GLB',export_animations=False,export_image_format='WEBP',export_image_quality=90,export_yup=True);print(os.path.getsize(AUS)//1024,'KB')
