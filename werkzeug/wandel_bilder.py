"""Zu jedem Reisefoto eine Tuschezeichnung und eine bunte Zeichnung (assets/wandel). Aufruf: python3 werkzeug/wandel_bilder.py [name ...]"""
import os,sys,glob,cv2,numpy as np
W=os.path.dirname(os.path.abspath(__file__));os.chdir(os.path.dirname(W));sys.path.insert(0,W)
from concurrent.futures import ProcessPoolExecutor
from comic import *;from welt import WELT
OPT={os.path.basename(s['datei'])[:-4]:s for z in WELT for s in z['szenen']}
Q=lambda n:[cv2.IMWRITE_WEBP_QUALITY,n]
def rechne(im,s):
    q=heller(im)
    if s.get('kontrast'): L=cv2.cvtColor(q,cv2.COLOR_BGR2LAB);L[...,0]=cv2.createCLAHE(1.7,(4,4)).apply(L[...,0]);q=cv2.cvtColor(L,cv2.COLOR_LAB2BGR)
    ti=tusche(q,schwarz=s.get('schwarz',.27));return ti,farbe(q,ti)
def papier(ti): return (np.array([246,253,255])*ti[...,None]+np.array([34,21,20])*(1-ti[...,None])).astype(np.uint8)
def klein(b): f=min(1,880/max(b.shape[:2]));return cv2.resize(b,None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
def mach(p):
    n=os.path.basename(p)[:-4];im=cv2.imread(p);f=1360/max(im.shape[:2]);im=cv2.resize(im,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC);ti,bu=rechne(im,OPT.get(n,{}))
    cv2.imwrite(f'assets/wandel/{n}.webp',klein(im),Q(78));cv2.imwrite(f'assets/wandel/{n}-tusche.webp',klein(papier(ti)),Q(62));cv2.imwrite(f'assets/wandel/{n}-bunt.webp',klein(bu),Q(76))
def tuer():
    L={n:cv2.imread(f'assets/film/{n}.webp',cv2.IMREAD_UNCHANGED) for n in('ausblick','rahmen','thadeo')}
    for n,b in L.items():
        if b.shape[2]==3: b=np.dstack([b,np.full(b.shape[:2],255,np.uint8)])
        a=b[...,3:]/255.;v=(b[...,:3]*a+np.array([150,190,200])*(1-a)).astype(np.uint8);ti,bu=rechne(v,OPT.get('genua-piratenschiff-entdecken',{}))
        cv2.imwrite(f'assets/film/{n}-tusche.webp',np.dstack([papier(ti),b[...,3]]),Q(60));cv2.imwrite(f'assets/film/{n}-bunt.webp',np.dstack([bu,b[...,3]]),Q(76))
if __name__=='__main__':
    os.makedirs('assets/wandel',exist_ok=True);L=[p for p in sorted(glob.glob('assets/reisefotos/*.jpg')) if len(sys.argv)<2 or os.path.basename(p)[:-4] in sys.argv[1:]]
    with ProcessPoolExecutor(4) as ex: list(ex.map(mach,L))
    if len(sys.argv)<2: tuer()
    print(len(L),'Fotos')
