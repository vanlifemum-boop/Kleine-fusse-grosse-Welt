"""Die eigenen Zeichnungen aus assets/animation/orte (Tusche und Farbe) deckungsgleich zum Reisefoto.
passend(foto, ort) -> Foto, Tusche, Farbe im selben Ausschnitt. Pruefbild: python3 werkzeug/zeichnungen.py ausgabe.png"""
import os,sys,cv2,numpy as np
A='assets/animation/orte/'
# Das Foto hamburg-am-hafen.jpg zeigt Danzig (Museumsschiff Soldek), darum steht die Zeichnung bei Danzig.
ZU={'pisa-mit-dir':'pisa','genua-piratenschiff-mit-dir':'genua','rom-kolosseum-mit-dir':'rom','paris-louvre':'paris','versailles-mit-dir':'versailles','florenz-schmucktisch':'florenz','hamburg-am-hafen':'hamburg','sylt-mit-dir':'sylt','legoland-burg':'legoland','muenchehagen-thadeo':'muenchehagen','gdansk-am-wasser':'gdansk','salzburg-winter':'salzburg','krakau-mit-dir':'krakau'}
QUELLE={'krakau-mit-dir':'assets/krakau/foto.webp'}
def quelle(n): return QUELLE.get(n,f'assets/reisefotos/{n}.jpg')
def kante(b,s):
    g=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY) if b.ndim==3 else b
    g=cv2.createCLAHE(2,(6,6)).apply(g);g=cv2.GaussianBlur(g.astype(np.float32),(0,0),1.6);m=cv2.magnitude(cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1));m=np.minimum(m,np.percentile(m,97));m=cv2.GaussianBlur(m,(0,0),s);return (m-m.mean())/(m.std()+1e-6)
def lage(ziel,bild):
    """Affine Abbildung ziel -> bild (beide gleich gross), grob nach fein, bester von mehreren Startwerten."""
    h,w=ziel.shape[:2];best=(-1,None)
    for sk in(1,.94,1.06,.88):
        M=np.array([[sk,0,(1-sk)*w/2],[0,sk,(1-sk)*h/2]],np.float32)
        try:
            for s,n in((9,60),(4,60),(2,80)): c,M=cv2.findTransformECC(kante(ziel,s),kante(bild,s),M,cv2.MOTION_AFFINE,(3,n,1e-5),None,5)
        except cv2.error: continue
        if c>best[0]: best=(c,M)
    return best
def passend(n):
    ort=ZU[n];t=cv2.imread(A+ort+'/01-tusche.webp');b=cv2.imread(A+ort+'/02-farbe.webp');f=cv2.imread(quelle(n));H,W=b.shape[:2];k=560/max(H,W);kl=lambda x:cv2.resize(x,(int(W*k),int(H*k)),interpolation=cv2.INTER_AREA)
    F=cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA if f.shape[0]>H else cv2.INTER_CUBIC);T=cv2.resize(t,(W,H))
    ct,Mt=lage(kl(b),kl(T));cf,Mf=lage(kl(b),kl(F));z=1360/max(H,W);Z=(int(W*z),int(H*z));D=np.diag([1/k*1.,1/k,1])
    def hin(x,M):
        # Koordinaten: Ausgabe -> klein -> Quelle
        g=np.vstack([M,[0,0,1]]);S=np.diag([x.shape[1]/(W*k),x.shape[0]/(H*k),1])@g@np.diag([W*k/Z[0],H*k/Z[1],1]);fl=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP
        return cv2.warpAffine(x,S[:2],Z,flags=fl,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(np.ones(x.shape[:2],np.uint8),S[:2],Z,flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP)
    T2,m1=hin(t,Mt);F2,m2=hin(f,Mf);B2=cv2.resize(b,Z,interpolation=cv2.INTER_CUBIC);m=m1&m2;x0,y0,x1,y1=0,0,*Z
    while x1-x0>100 and y1-y0>100:
        # Rand wegschneiden, bis alle drei Bilder ganz gefuellt sind
        q=m[y0:y1,x0:x1];r=[1-q[:,0].mean(),1-q[:,-1].mean(),1-q[0].mean(),1-q[-1].mean()];i=int(np.argmax(r))
        if r[i]<=.002: break
        x0+=2*(i==0);x1-=2*(i==1);y0+=2*(i==2);y1-=2*(i==3)
    c=lambda x:x[y0:y1,x0:x1];return c(F2),c(T2),c(B2),(ct,cf,(x1-x0)/Z[0],(y1-y0)/Z[1])
def ohne_foto(ort):
    b=cv2.imread(A+ort+'/02-farbe.webp');t=cv2.imread(A+ort+'/01-tusche.webp');h,w=b.shape[:2];_,M=lage(b,cv2.resize(t,(w,h)));m=8
    return b[m:-m,m:-m],cv2.warpAffine(cv2.resize(t,(w,h)),M,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)[m:-m,m:-m]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(passend,ZU))
    Z=[];r=[];br=0
    for n,(f,t,b,g) in zip(ZU,R):
        print(n,'Tusche %.2f Foto %.2f Ausschnitt %.2f x %.2f'%g);h=300;v=lambda x:cv2.resize(x,(int(x.shape[1]*h/x.shape[0]),h),interpolation=cv2.INTER_AREA)
        # links Foto/Farbe als Schachbrett, rechts Tusche/Farbe
        a,c,d=v(f),v(t),v(b);yy,xx=np.mgrid[:h,:a.shape[1]];s=((yy//50+xx//50)%2)[...,None];q=np.hstack([a*s+d*(1-s),c*s+d*(1-s)]).astype(np.uint8);q=np.hstack([q,np.zeros((h,6,3),np.uint8)])
        if br+q.shape[1]>1950: Z.append(np.hstack(r));r=[];br=0
        r.append(q);br+=q.shape[1]
    Z.append(np.hstack(r));B=max(x.shape[1] for x in Z);cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(x,0,6,0,B-x.shape[1],cv2.BORDER_CONSTANT) for x in Z]))
