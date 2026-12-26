"""Rechnet aus Reisefotos die Bilder fuer „Thadeos Welt“: foto, tusche (R=Strich, G=Himmel, B=Wasser), bunt.
Aufruf im Hauptordner: python3 werkzeug/welt_bilder.py [name ...]   Szenen stehen in werkzeug/welt.py"""
import os,sys,cv2,numpy as np
W=os.path.dirname(os.path.abspath(__file__));os.chdir(os.path.dirname(W));sys.path.insert(0,W)
from concurrent.futures import ProcessPoolExecutor
from comic import *;from welt import WELT;from zeichnungen import ZU,passend,ohne_foto
def mach(s):
    n=os.path.basename(s['datei'])[:-4];gross=lambda x,z:cv2.resize(x,z,interpolation=cv2.INTER_CUBIC)
    if n in ZU or s.get('ort'):
        # Eigene Zeichnungen aus assets/animation
        if s.get('ort'): bu,t=ohne_foto(s['ort']);im=bu
        else: im,t,bu,_=passend(n)
        f=1360/max(bu.shape[:2]);z=(int(bu.shape[1]*f),int(bu.shape[0]*f));im,t,bu=gross(im,z),gross(t,z),gross(bu,z);w,h=z;ti=((cv2.cvtColor(t,cv2.COLOR_BGR2GRAY).astype(np.float32)-12)/232).clip(0,1)
    else:
        im=cv2.imread(s['datei']);f=1360/max(im.shape[:2]);im=cv2.resize(im,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC);h,w=im.shape[:2];q=heller(im)
        if s.get('kontrast'): L=cv2.cvtColor(q,cv2.COLOR_BGR2LAB);L[...,0]=cv2.createCLAHE(1.7,(4,4)).apply(L[...,0]);q=cv2.cvtColor(L,cv2.COLOR_LAB2BGR)
        ti=tusche(q,schwarz=s.get('schwarz',.27));bu=farbe(q,ti)
    hi=himmel(im) if s.get('himmel',1) else np.zeros((h,w),np.float32);wa=np.zeros((h,w),np.float32)
    if s.get('wasser'):
        cv2.fillPoly(wa,[np.array([[int(x*w),int(y*h)] for x,y in p],np.int32) for p in s['wasser']],1.);wa=cv2.GaussianBlur(wa,(0,0),8)
    o='assets/welt/'+s['id'];os.makedirs('assets/welt',exist_ok=True);Q=lambda n:[cv2.IMWRITE_WEBP_QUALITY,n]
    if s.get('foto'): cv2.imwrite(o+'-foto.webp',im,Q(80))
    cv2.imwrite(o+'-bunt.webp',bu,Q(80));cv2.imwrite(o+'-tusche.webp',cv2.merge([(x*255).clip(0,255).astype(np.uint8) for x in(wa,hi,ti)]),Q(82))
    v=bu.copy().astype(np.float32);v+=hi[...,None]*np.array([-60,-60,90])+wa[...,None]*np.array([-40,90,-40]);return s['id'],cv2.resize(v.clip(0,255).astype(np.uint8),(int(330*w/h),330)),cv2.resize(cv2.merge([(ti*255).astype(np.uint8)]*3),(int(330*w/h),330),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    L=[s for z in WELT for s in z['szenen'] if len(sys.argv)<2 or s['id'] in sys.argv[1:] or z['id'] in sys.argv[1:]]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(mach,L))
    if os.environ.get('PRUEF'):
        Z=[];r=[];b=0
        for n,v,t in R:
            z=np.hstack([v,t]);cv2.putText(z,n,(6,18),0,.55,(0,0,255),2)
            if b+z.shape[1]>1950: Z.append(np.hstack(r));r=[];b=0
            r.append(z);b+=z.shape[1]
        Z.append(np.hstack(r));B=max(x.shape[1] for x in Z);cv2.imwrite(os.environ['PRUEF'],np.vstack([cv2.copyMakeBorder(x,0,4,0,B-x.shape[1],cv2.BORDER_CONSTANT) for x in Z]))
    print(len(R),'Szenen')
