"""Erdtexturen: NASA Blue Marble (gemeinfrei, aus dem npm-Paket three-globe), Europa mit Natural-Earth-Kuesten geschaerft."""
import sys,json,numpy as np,cv2
src,geo,out=sys.argv[1:4]
tag=cv2.imread(src+'/earth-blue-marble.jpg').astype(np.float32)/255;top=cv2.imread(src+'/earth-topology.png',0).astype(np.float32)/255
def grad(a):  # etwas filmischer: tiefes Meer, warmes Land
    m=a.mean(2,keepdims=True);a=m+(a-m)*1.12;return np.clip(np.power(np.clip(a,0,1),.86)*1.06,0,1)
cv2.imwrite(out+'/erde-tag.webp',(grad(tag)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,80])
n=cv2.imread(src+'/earth-night.jpg');n=cv2.resize(n,(3072,1536),interpolation=cv2.INTER_AREA);cv2.imwrite(out+'/erde-nacht.webp',n,[cv2.IMWRITE_WEBP_QUALITY,74])
def land(d,W,H,box,ss=2):
    m=np.zeros((H*ss,W*ss),np.uint8);bx0,by0,bx1,by1=box
    for f in d:
        for p in f['p']:
            for j,r in enumerate(p):
                q=np.array([((a-bx0)/(bx1-bx0)*W*ss,(by1-b)/(by1-by0)*H*ss) for a,b in r])
                cv2.fillPoly(m,[np.round(q*8).astype(np.int32)],255 if j==0 else 0,cv2.LINE_AA,3)
    return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
w0,h0=4096,2048;ml=land(json.load(open(geo+'/w50.json')),w0,h0,(-180,-90,180,90),1);ml=cv2.erode(ml,np.ones((3,3)))
def nur(a,m,s):  # Farbe nur aus einem Bereich, nach aussen verlaengert
    r=np.zeros_like(a);g=np.zeros(m.shape,np.float32);rest=np.ones(m.shape,np.float32)
    for q in s:
        z=cv2.GaussianBlur(a*m[...,None],(0,0),q) if q else a*m[...,None];n=cv2.GaussianBlur(m,(0,0),q) if q else m
        t=np.clip(n*4,0,1)*rest;r+=z/np.maximum(n,1e-4)[...,None]*t[...,None];rest=rest-t
    return r+a*rest[...,None]
g=grad(tag);NL=nur(g,(ml>.9).astype(np.float32),(0,1.5,4,12));d=json.load(open(geo+'/w10.json'))
def stueck(box,W,H=None):
    x0,y0,x1,y1=box;k=W/(x1-x0);H=H or int(W*(y1-y0)/(x1-x0));ky=H/(y1-y0);M=land(d,W,H,box);q=k/64
    def crop(a,s):
        h,w=a.shape[:2];X=((np.arange(W)+.5)/k+x0+180)/360*w-.5;Y=(90-(y1-(np.arange(H)+.5)/ky))/180*h-.5
        xx,yy=np.meshgrid(X.astype(np.float32),Y.astype(np.float32));return cv2.remap(a,xx,yy,s)
    L=crop(NL,cv2.INTER_CUBIC);h=crop(cv2.GaussianBlur(top,(0,0),.6),cv2.INTER_CUBIC);h=cv2.GaussianBlur(h,(0,0),3*q);gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=5)*q;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=5)*q;sh=np.clip(1+(-gx-gy)*2.2,.62,1.4)
    rng=np.random.default_rng(4);ns=sum(cv2.resize(rng.standard_normal((int(H/s/q)+2,int(W/s/q)+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*a for s,a in ((1.4,.02),(2,.025),(5,.03),(14,.035),(50,.03)))
    L=np.clip(L*sh[...,None]*(1+ns)[...,None]*1.08,0,1);dist=cv2.distanceTransform((M<.5).astype(np.uint8),cv2.DIST_L2,5)/k
    tief=np.array([.30,.145,.045]);flach=np.array([.52,.36,.13]);t=np.exp(-dist/.35)*.55+np.exp(-dist/2.2)*.3;S=(tief+(flach-tief)*t[...,None])*(1+ns*.35)[...,None]
    A=S*(1-M[...,None])+L*M[...,None];kante=np.clip(cv2.GaussianBlur(M,(0,0),1.6*q)*(1-M)*2,0,1);return A+kante[...,None]*np.array([.16,.15,.10])
A=stueck((-16,32,32,62),3072);H,W=A.shape[:2]
r=np.minimum.reduce([np.arange(W)[None]*np.ones((H,1)),(W-1-np.arange(W))[None]*np.ones((H,1)),np.arange(H)[:,None]*np.ones((1,W)),(H-1-np.arange(H))[:,None]*np.ones((1,W))]);al=np.clip(r/260,0,1);al=al*al*(3-2*al)
cv2.imwrite(out+'/erde-europa.webp',np.dstack([np.clip(A,0,1)*255,al*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,78])
# Kartenbilder fuer Orte ohne eigenes Foto
for n,lo,la,b in (('allgaeu',10.3,47.5,17),('amsterdam',4.9,52.37,15),('kreta',24.9,35.25,13),('nuernberg',11.08,49.45,17),('toskana',11.2,43.4,14),('hamburg',10,53.55,15),('bali',115.1,-8.4,12)):
    c=np.cos(np.radians(la));hh=b*.75*c;W=1200;K=stueck((lo-b/2,la-hh*.55,lo+b/2,la+hh*.45),W,900);yy,xx=np.mgrid[0:900,0:W];K=K*np.clip(1.12-(((xx-600)/900)**2+((yy-420)/760)**2)*.75,.3,1.1)[...,None]
    K=np.clip(K,0,1)*255;K=K.astype(np.uint8).copy();p=(600*16,405*16);gold=(110,196,240)
    cv2.circle(K,p,9*16,gold,-1,cv2.LINE_AA,4);cv2.circle(K,p,26*16,gold,2,cv2.LINE_AA,4);cv2.circle(K,p,44*16,(150,205,232),1,cv2.LINE_AA,4)
    cv2.imwrite(f'{out}/../bilder/karte-{n}.webp',K,[cv2.IMWRITE_WEBP_QUALITY,80])
