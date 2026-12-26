"""Richtige Haende: Handteller, vier Finger und Daumen als weiches Feld, daraus ein eigenes feines Netz.
Achsen: D = vom Handgelenk zu den Fingern, F = nach vorn (Daumenseite), I = nach innen zum Koerper (Handflaeche)."""
import math,numpy as np
from skimage.measure import marching_cubes
def teile(L,dick=1.):
    """Liste von Kapseln (Anfang, Ende, Radius Anfang, Radius Ende, Abflachung) in (D,F,I)"""
    T=[('teller',(-.10,0,0),(.12,.0,0),.118*dick,.125*dick,.80),('teller',(.10,.045,0),(.44,.085,.01),.105,.088,.72),('teller',(.10,-.03,0),(.43,-.075,.01),.105,.082,.72),('ballen',(.12,.09,.03),(.30,.13,.035),.075,.062,1.)]
    for f,l,r,s in ((.128,.36,.050,5),(.045,.40,.052,1),(-.040,.375,.050,-3),(-.118,.30,.045,-8)):
        d,i=.44,.008;w=8.;p=(d,f,i)
        for k,(a,z) in enumerate(((.42,10),(.32,22),(.26,20))):
            w+=z*.8;q=(p[0]+l*a*math.cos(math.radians(w)),p[1]+l*a*math.sin(math.radians(s)),p[2]+l*a*math.sin(math.radians(w)));T.append(('finger',p,q,r*(1-.07*k),r*(.95-.09*k),1.));p=q
    p=(.13,.10,.03)
    for (a,b,c),r in (((.17,.115,.045),.064),((.155,.045,.03),.057),((.095,.01,.012),.050)): q=(p[0]+a,p[1]+b,p[2]+c);T.append(('daumen',p,q,r,r*.92,1.));p=q
    return [(n,np.array(a)*L,np.array(b)*L,ra*L,rb*L,f) for n,a,b,ra,rb,f in T]
def feld(P,T,k=1.6):
    """Abstand (positiv = innen) an Punkten P (n,3)"""
    aus=np.full(len(P),-99.)
    for n,a,b,ra,rb,fl in T:
        d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);q=P-(a+t[:,None]*d);q=q*np.array([1,1,1/fl]);f=ra+t*(rb-ra)-np.linalg.norm(q,axis=1);kk=k*(2.6 if n in('teller','ballen') else 1);h=np.clip(.5+.5*(f-aus)/kk,0,1);aus=aus*(1-h)+f*h+kk*h*(1-h)
    return aus
def hand(L,gelenk,dick=1.):
    """Punkte (n,3) in (D,F,I) und Dreiecke; gelenk = Radius des Unterarms am Handgelenk"""
    T=teile(L,dick);T[0]=('teller',np.array([-.26,0,0])*L,T[0][2],gelenk*.93,.118*L,.9);s=1.0;ax=[np.arange(a*L,b*L,s) for a,b in((-.62,1.05),(-.32,.42),(-.24,.42))];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    F=feld(G,T).reshape([len(a) for a in ax]);v,t,_,_=marching_cubes(F,0);return v*s+np.array([a[0] for a in ax]),t,T
def tuschen(P,N,T,L,haut,strich=.55):
    """Hautfarbe je Punkt (BGR): dunkler in den Fugen, waermer an Spitzen und Knoecheln, heller Nagel"""
    ao=np.zeros(len(P))
    for r,g in((.05,.6),(.10,.4)): f=feld(P+N*r*L,T);ao+=g*np.clip((f+r*L)/(r*L),0,1)
    c=np.repeat(haut[None].astype(float),len(P),0);warm=np.clip((P[:,0]/L-.62)/.25,0,1)*.5+np.exp(-((P[:,0]/L-.46)/.05)**2)*(N[:,2]<0)*.5;c*=1-warm[:,None]*np.array([.16,.09,.0])
    c*=(1-strich*np.clip(ao*1.5-.12,0,1))[:,None];c*=(1-.10*np.clip(N[:,2],0,1))[:,None]
    # Naegel: letztes Glied, Rueckseite
    enden=[T[i] for i in range(len(T)) if (T[i][0] in('finger','daumen')) and (i+1==len(T) or T[i+1][0]!=T[i][0] or np.linalg.norm(T[i+1][1]-T[i][2])>1e-6)]
    for n,a,b,ra,rb,_ in enden:
        d=(b-a)/np.linalg.norm(b-a);aus=np.array([0,0,-1.]) if n=='finger' else np.array([-.25,.35,-.9]);aus=aus-d*(aus@d);aus/=np.linalg.norm(aus);m=b+aus*rb*.9+d*rb*.15;q=P-m;l=q@d;s=np.cross(d,aus);e=(l/(rb*.95))**2+((q@s)/(rb*.66))**2;ok=(e<1)&(N@aus>.35);c[ok]=c[ok]*.35+np.minimum(haut*1.10+np.array([26,18,8]),255)*.65
    return c.clip(0,255)
