"""Richtige Haende: Handteller, vier Finger und Daumen als weiches Feld, daraus ein eigenes feines Netz.
Achsen: D = vom Handgelenk zu den Fingern, F = nach vorn (Daumenseite), I = nach innen zum Koerper (Handflaeche)."""
import math,numpy as np
from skimage.measure import marching_cubes
def teile(L,kind=False):
    """Liste von Kapseln (Name, Anfang, Ende, Radius Anfang, Radius Ende, Abflachung) in (D,F,I); locker haengende Hand, Finger leicht gekruemmt"""
    k=1.10 if kind else 1.;T=[('teller',(.0,0,0),(.17,.005,0),.078,.110,.76),('teller',(.10,.055,.0),(.415,.098,.004),.092,.070,.70),('teller',(.10,.0,0),(.425,.010,.0),.098,.074,.72),('teller',(.10,-.045,0),(.395,-.088,.006),.090,.066,.72),('ballen',(.08,.085,.028),(.27,.135,.042),.066,.050,1.),('ballen',(.10,-.060,.026),(.30,-.082,.026),.056,.046,1.)]
    # Zeige-, Mittel-, Ring- und kleiner Finger: Ansatz quer, Ansatz laengs, Laenge, Radius, Spreizung, Kruemmung
    for f,d,l,r,s,w in ((.134,.405,.400,.0465,.2,4.),(.048,.425,.440,.0480,-.2,6.),(-.038,.410,.410,.0460,-.4,9.),(-.117,.375,.325,.0405,-1.2,12.)):
        l*=.92 if kind else 1.;r*=k;p=(d,f,.004)
        for n,(a,z,r0,r1) in enumerate(((.46,0.,1.,.93),(.30,15.,.95,.87),(.24,10.,.87,.76))):
            w+=z;q=(p[0]+l*a*math.cos(math.radians(w)),p[1]+l*a*math.sin(math.radians(s)),p[2]+l*a*math.sin(math.radians(w)));T.append(('finger',p,q,r*r0,r*r1,1.));p=q
    p=(.12,.105,.038) # Daumen: liegt vorn am Zeigefinger an und zeigt nach unten
    for (a,b,c),r0,r1 in (((.150,.092,.030),.062,.054),((.150,.040,.022),.054,.049),((.110,.004,.012),.049,.040)): q=(p[0]+a,p[1]+b,p[2]+c);T.append(('daumen',p,q,r0*k,r1*k,1.));p=q
    return [(n,np.array(a)*L,np.array(b)*L,ra*L,rb*L,f) for n,a,b,ra,rb,f in T]
def feld(P,T,k=1.6):
    """Abstand (positiv = innen) an Punkten P (n,3): jeder Finger fuer sich, an der Handflaeche weich angewachsen, zwischen den Fingern bleibt die Fuge"""
    def eins(a,b,ra,rb,fl):
        d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);q=(P-(a+t[:,None]*d))*np.array([1,1,1/fl]);return ra+t*(rb-ra)-np.linalg.norm(q,axis=1)
    def weich(a,b,kk): h=np.clip(.5+.5*(b-a)/kk,0,1);return a*(1-h)+b*h+kk*h*(1-h)
    G=[];letzt=None
    for n,a,b,ra,rb,fl in T:
        f=eins(a,b,ra,rb,fl)
        if n in('teller','ballen','arm'): 
            if not G: G.append(f)
            else: G[0]=weich(G[0],f,k*3.4)
        elif letzt is not None and letzt[0]==n and np.linalg.norm(letzt[1]-a)<1e-6: G[-1]=weich(G[-1],f,k*.9)
        else: G.append(f)
        letzt=(n,b)
    aus=G[0]
    for f in G[1:]: aus=np.maximum(aus,weich(G[0],f,k*2.2))
    return aus
def hand(L,arm,rI,rF,bloss,kind=False):
    """Punkte (n,3) in (D,F,I) und Dreiecke; arm = Richtung des Unterarms (zur Hand hin), rI und rF = Halbmesser am Handgelenk"""
    T=teile(L,kind);f_=(1.07,1.0,.50) if bloss else (.80,.74,.34);T.insert(0,('arm',-np.array(arm)*f_[2]*L,np.array(arm)*.03*L,rF*f_[1],rF*f_[0],rI/rF));s=.8;ax=[np.arange(a*L,b*L,s) for a,b in((-.80,1.05),(-.34,.42),(-.30,.42))];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    F=feld(G,T).reshape([len(a) for a in ax]);v,t,_,_=marching_cubes(F,0);return v*s+np.array([a[0] for a in ax]),t,T
def tuschen(P,N,T,L,haut,strich=.55):
    """Hautfarbe je Punkt (BGR): dunkler in den Fugen, waermer an Spitzen und Knoecheln, heller Nagel"""
    ao=np.zeros(len(P))
    for r,g in((.05,.6),(.10,.4)): f=feld(P+N*r*L,T);ao+=g*np.clip((f+r*L)/(r*L),0,1)
    c=np.repeat(haut[None].astype(float),len(P),0);warm=np.clip((P[:,0]/L-.62)/.25,0,1)*.5+np.exp(-((P[:,0]/L-.46)/.05)**2)*(N[:,2]<0)*.5;c*=1-warm[:,None]*np.array([.16,.09,.0])
    ao=np.minimum(ao,.5)*np.clip((P[:,0]/L+.02)/.12,0,1);c*=(1-strich*np.clip(ao*1.35-.16,0,1))[:,None];c*=(1-.08*np.clip(N[:,2],0,1)*np.clip((P[:,0]/L+.02)/.12,0,1))[:,None]
    # Naegel: letztes Glied, Rueckseite
    enden=[T[i] for i in range(len(T)) if (T[i][0] in('finger','daumen')) and (i+1==len(T) or T[i+1][0]!=T[i][0] or np.linalg.norm(T[i+1][1]-T[i][2])>1e-6)]
    for n,a,b,ra,rb,_ in enden:
        d=(b-a)/np.linalg.norm(b-a);aus=np.array([0,0,-1.]) if n=='finger' else np.array([-.25,.35,-.9]);aus=aus-d*(aus@d);aus/=np.linalg.norm(aus);m=b+aus*rb*.9+d*rb*.15;q=P-m;l=q@d;s=np.cross(d,aus);e=(l/(rb*.95))**2+((q@s)/(rb*.66))**2;ok=(e<1)&(N@aus>.35);c[ok]=c[ok]*.35+np.minimum(haut*1.10+np.array([26,18,8]),255)*.65
    return c.clip(0,255)
