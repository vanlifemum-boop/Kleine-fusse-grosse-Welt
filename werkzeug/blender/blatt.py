"""Liest ein Avatar-Modellblatt (vorn, halb, Seite je Person) und liefert freigestellte, gleich grosse Ansichten.
Jede Figur wird auf 820 Zeilen Hoehe gebracht (Zeile 20 Scheitel, Zeile 840 Sohle)."""
import cv2,numpy as np
from scipy import ndimage as nd
OBEN,SOHLE,HZ=20,840,860
def maske(b,tol=17):
    h,w=b.shape[:2];L=cv2.cvtColor(b,cv2.COLOR_BGR2LAB).astype(np.float32);yy,xx=np.mgrid[:h,:w].astype(np.float32);yy/=h;xx/=w;X=np.stack([np.ones_like(xx),xx,yy,xx*yy,xx**2,yy**2],-1);r=np.concatenate([L[:6].reshape(-1,3),L[:,:4].reshape(-1,3),L[:,-4:].reshape(-1,3)]);g=np.abs(L-np.median(r,0)).sum(-1)<40
    for _ in range(5):
        s=np.flatnonzero(g.ravel())[::97];c=np.linalg.lstsq(X.reshape(-1,6)[s],L.reshape(-1,3)[s],rcond=None)[0];G=(X.reshape(-1,6)@c).reshape(h,w,3);g=np.sqrt((((L-G)*np.array([.8,1.3,1.3]))**2).sum(-1))<tol
    # Bodenschatten: gleiche Farbe, nur dunkler, nur ganz unten
    da=np.sqrt(((L[...,1:]-G[...,1:])**2).sum(-1));z=(da<15)&(G[...,0]>L[...,0]-3)&(G[...,0]-L[...,0]<70);z[:int(h*.88)]=0;g|=z
    l,n=nd.label(g);q=nd.sum(g,l,range(1,n+1));bg=np.isin(l,[i+1 for i,v in enumerate(q) if v>60]);return nd.binary_opening(~bg,iterations=1)
def figuren(datei):
    """Liste von Personen: je (vorn, halb, seite) als (bild, maske, massstab)"""
    b=cv2.imread(datei);m=maske(b);l,n=nd.label(nd.binary_dilation(m,iterations=2));q=nd.sum(m,l,range(1,n+1));K=[]
    for i,s in enumerate(nd.find_objects(l)):
        if q[i]>b.size/3*.006: K.append((s[1].start,s,l==i+1))
    K.sort(key=lambda k:k[0]);A=[]
    for _,s,li in K:
        mm=(m&li)[s];r=np.flatnonzero(mm.sum(1)>3);y0,y1=r[0]+s[0].start,r[-1]+s[0].start;A.append((s[1].start,s[1].stop,y0,y1,li&m))
    # drei Ansichten je Person
    P=[A[i:i+3] for i in range(0,len(A)-2,3)];E=[]
    for dr in P:
        V=[];hh=np.median([a[3]-a[2] for a in dr])
        for x0,x1,y0,y1,li in dr:
            f=(SOHLE-OBEN)/(y1-y0);bw=int((x1-x0)*f)+80;M=np.float32([[f,0,40-x0*f],[0,f,OBEN-y0*f]]);V.append((cv2.warpAffine(b,M,(bw,HZ),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(li.astype(np.float32),M,(bw,HZ))>.5,f))
        E.append(V)
    return E,b.shape
if __name__=='__main__':
    import sys
    for d in sys.argv[2:]:
        E,sh=figuren(d);print(d.split('/')[-2],len(E),[[v[0].shape[1] for v in V] for V in E],[round(V[0][2],2) for V in E])
        T=[]
        for V in E:
            for i,(b,m,_) in enumerate(V):
                if i==1: continue
                k=b.copy();k[~m]=(255,0,255)
                for z in range(50,860,50): cv2.line(k,(0,z),(k.shape[1],z),(0,255,255) if z%100 else (0,0,255),1);cv2.putText(k,str(z),(0,z-2),0,.45,(0,0,255),1)
                for x in range(0,k.shape[1],50): cv2.line(k,(x,0),(x,860),(0,200,0),1)
                T.append(k)
        cv2.imwrite(f"{sys.argv[1]}/bl-{d.split('/')[-2]}.png",np.hstack(T))
