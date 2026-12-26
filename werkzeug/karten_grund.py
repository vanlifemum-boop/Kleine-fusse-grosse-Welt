"""Comic-Landkarten aus den Erdbildern: grund.webp (Europa, zarter Seitenhintergrund) und welt-fuss.webp (Weltkarte unten).
Aufruf im Hauptordner: python3 werkzeug/karten_grund.py"""
import cv2,numpy as np,os
os.makedirs('assets/karten',exist_ok=True)
hexf=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
def land(im,glatt):
    b,g,r=[im[...,i].astype(np.float32) for i in range(3)];m=(b<r*1.12+6).astype(np.float32)
    m=cv2.GaussianBlur(m,(0,0),glatt);m=(m>.5).astype(np.uint8)
    for w in(0,1):  # Kruemel und Seen aufraeumen
        n,l,st,_=cv2.connectedComponentsWithStats(m if w==0 else 1-m);k=st[:,4]<glatt*glatt*22;k[0]=False;m[k[l]]=w
    return m
def male(im,m,see,farben,rand,strich,flut):
    H,W=m.shape;v=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(0,0),W/330).astype(np.float32);q=np.quantile(v[m>0],[.2,.45,.7,.9]);o=np.zeros((H,W,3),np.float32)+hexf(see)
    d=cv2.distanceTransform(1-m,cv2.DIST_L2,5)
    for i,(w,f) in enumerate(flut): o[(d<w*strich)&(m==0)]=hexf(f)
    s=np.digitize(v,q)
    for i,f in enumerate(farben): o[(m>0)&(s==i)]=hexf(f)
    if rand: k=cv2.morphologyEx(m,cv2.MORPH_GRADIENT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(strich,strich)));k=cv2.GaussianBlur(k.astype(np.float32),(0,0),.8)[...,None];o=o*(1-k)+hexf(rand)*k
    return o
ORTE=dict(Sylt=(8.31,54.9),Hamburg=(9.99,53.55),Danzig=(18.65,54.35),Krakau=(19.94,50.06),Salzburg=(13.05,47.8),Venedig=(12.33,45.44),Rom=(12.5,41.9),Florenz=(11.25,43.77),Pisa=(10.4,43.72),Genua=(8.93,44.41),Paris=(2.35,48.86))
def route(o,ort,farbe,r,ab):
    P=[ort(*p) for p in ORTE.values()];P.append(P[0]);rest=0
    for a,b in zip(P,P[1:]):
        a,b=np.array(a),np.array(b);n=np.array([-(b-a)[1],(b-a)[0]])*.16;L=np.linalg.norm(b-a);k=int(max(2,L/ab))
        for i in range(k+1): t=i/k;p=a+(b-a)*t+n*np.sin(np.pi*t);cv2.circle(o,(int(p[0]*16),int(p[1]*16)),int(r*16),farbe,-1,cv2.LINE_AA,4)
    return P
eu=cv2.imread('assets/erde/erde-europa.webp',cv2.IMREAD_UNCHANGED);H,W=eu.shape[:2];tag=cv2.imread('assets/erde/erde-tag.webp');TH,TW=tag.shape[:2]
# Rand der Europakarte ist durchsichtig: darunter die grosse Karte
x0,x1,y0,y1=[int(round(v)) for v in((-16+180)/360*TW,(32+180)/360*TW,(90-62)/180*TH,(90-32)/180*TH)];un=cv2.resize(tag[y0:y1,x0:x1],(W,H),interpolation=cv2.INTER_CUBIC);a=eu[...,3:4]/255.;e=(eu[...,:3]*a+un*(1-a)).astype(np.uint8)
m=me=land(e,3.2);g=male(e,m,'#c3e6f7',['#f6e3ae','#f9e9bd','#fbefcc','#fdf4da','#fff8e6'],'#9fcfe4',5,[(16,'#d2eef9'),(8,'#def4fb')])
ort=lambda lon,lat:((lon+16)/48*W,(62-lat)/30*H);u=g.astype(np.uint8).copy();P=route(u,ort,(178,204,250),5,26)
for p in P: cv2.circle(u,(int(p[0]),int(p[1])),17,(255,255,255),-1,cv2.LINE_AA);cv2.circle(u,(int(p[0]),int(p[1])),11,(140,176,248),-1,cv2.LINE_AA)
u=u[0:H,int(W*.16):int(W*.16)+H];cv2.imwrite('assets/karten/grund.webp',cv2.resize(u,(1500,1500),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,72])
t=tag[int((90-78)/180*TH):int((90+56)/180*TH)];m=land(t,2.2);f=male(t,m,'#0f67a0',['#f2a93b','#f8bb45','#ffcb55','#ffdc85','#fff0c4'],'#0b2b45',5,[(20,'#1777b2'),(10,'#2b8fc7')]).astype(np.uint8)
cv2.imwrite('assets/karten/welt-fuss.webp',cv2.resize(f,(2000,int(2000*f.shape[0]/f.shape[1])),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
# Kugel: Weltkarte und Europa in Naturfarben, aber gezeichnet
N=['#4fae6a','#7cc266','#b3d169','#f3cf6b','#f8e3a4'];mg=land(tag,2.2);mg[int(TH*(90+63)/180):]=cv2.dilate(mg[int(TH*(90+63)/180):],np.ones((9,9)))
gw=male(tag,mg,'#2f9fdb',N,'#12395a',4,[(18,'#4db4e6'),(9,'#7ccbf0')]).astype(np.uint8);ge=male(e,me,'#2f9fdb',N,'#12395a',5,[(26,'#4db4e6'),(13,'#7ccbf0')]).astype(np.uint8)
S=lambda n,b,s,q:cv2.imwrite('assets/erde/'+n+'.webp',cv2.resize(b,s,interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,q])
ga=np.dstack([ge,eu[...,3]])
S('comic',gw,(4096,2048),78);S('comic-mittel',gw,(2048,1024),78);S('comic-europa',ga,(3072,1920),78);S('comic-europa-mittel',ga,(2048,1280),76)
# kleine Erdbilder fuer den schnellen Start und fuers Handy
from PIL import Image
for n,z,s,q in (('tag','klein',(1024,512),62),): Image.open(f'assets/erde/erde-{n}.webp').resize(s,Image.LANCZOS).save(f'assets/erde/erde-{n}-{z}.webp',quality=q,method=6)
