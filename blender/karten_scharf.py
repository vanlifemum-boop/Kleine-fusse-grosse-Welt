"""Scharfe Karten: Natural Earth I (Farben, Kuesten, Fluesse) mit Hoehendaten (Terrain Tiles) fuer das Relief. Beides frei nutzbar.
Aufruf: python3 blender/karten_scharf.py natural-earth.tif hoehe-ordner ziel-ordner"""
import sys,numpy as np,cv2,os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
tif,hoe,out=sys.argv[1:4]
ne=np.asarray(Image.open(tif))[...,:3];P=ne.shape[1]/360
LON,LAT=(-16,32),(32,62);W,H=4096,2560
lon=LON[0]+(np.arange(W)+.5)/W*48;lat=LAT[1]-(np.arange(H)+.5)/H*30
X,Y=np.meshgrid(((lon+180)*P-.5).astype(np.float32),((90-lat)*P-.5).astype(np.float32))
x0,y0=int(X.min())-2,int(Y.min())-2;st=ne[y0:int(Y.max())+3,x0:int(X.max())+3]
c=cv2.remap(st,X-x0,Y-y0,cv2.INTER_CUBIC).astype(np.float32)/255
# Hoehen, Zoom 7
tx,ty=range(58,76),range(35,53);h=np.zeros((len(ty)*256,len(tx)*256),np.float32)
for i,x in enumerate(tx):
    for j,y in enumerate(ty):
        q=np.asarray(Image.open(f'{hoe}/{x}-{y}.png').convert('RGB')).astype(np.float32);h[j*256:j*256+256,i*256:i*256+256]=q[...,0]*256+q[...,1]+q[...,2]/256-32768
n=128*256;mx=(lon+180)/360*n-58*256-.5;s=np.sin(np.radians(lat));my=(.5-np.log((1+s)/(1-s))/(4*np.pi))*n-35*256-.5
MX,MY=np.meshgrid(mx.astype(np.float32),my.astype(np.float32));h=cv2.remap(h,MX,MY,cv2.INTER_LINEAR);h=np.maximum(h,0)
def rel(s,k):
    g=cv2.GaussianBlur(h,(0,0),s);gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)/8;return np.tanh((gx+gy)*k)
sh=rel(1.0,.010)*.30+rel(4,.02)*.22
def farbe(c,sh=None):
    r,g,b=c[...,0],c[...,1],c[...,2];see=np.clip((b-r)*9-.35,0,1)
    hell=c.mean(2,keepdims=True);gr=np.clip((g/np.maximum(r,.01)-.965)/.06,0,1)[...,None];eis=np.clip((hell-.86)/.08,0,1)*np.clip((b-r+.03)*30,0,1)[...,None]
    k=np.clip((hell-.52)/.40,0,1);W1=np.array([.20,.42,.19])*(1-k)+np.array([.66,.74,.40])*k;T1=np.array([.66,.52,.33])*(1-k)+np.array([.93,.82,.60])*k
    L=W1*gr+T1*(1-gr);L=L*.8+.2*(hell+(c-hell)*1.5);L=L*(1-eis)+c*eis
    if sh is not None:L=np.clip(L*(1-sh[...,None]),0,1)
    m=hell[...,0];t=np.clip((m-.56)/.2,0,1)[...,None];S=np.array([.07,.33,.58])*(1-t)+np.array([.25,.62,.82])*t
    return np.clip(L*(1-see[...,None])+S*see[...,None],0,1),see
E,see=farbe(c,sh)
# etwas nachschaerfen, zarter heller Saum an den Kuesten
E=np.clip(E+(E-cv2.GaussianBlur(E,(0,0),1.4))*.55,0,1)
r=np.minimum.reduce([np.arange(W)[None]*np.ones((H,1)),(W-1-np.arange(W))[None]*np.ones((H,1)),np.arange(H)[:,None]*np.ones((1,W)),(H-1-np.arange(H))[:,None]*np.ones((1,W))]);al=np.clip(r/240,0,1);al=al*al*(3-2*al)
Image.fromarray(np.dstack([E*255,al*255]).astype(np.uint8)).save(out+'/erde-europa.webp',quality=80,method=5,exact=True)
w=np.asarray(Image.fromarray(ne).resize((4096,2048),Image.LANCZOS)).astype(np.float32)/255;w,_=farbe(w);w=np.clip(w+(w-cv2.GaussianBlur(w,(0,0),1.2))*.4,0,1)
G=Image.fromarray((w*255).astype(np.uint8));G.save(out+'/erde-tag.webp',quality=80,method=5);G.resize((3072,1536),Image.LANCZOS).save(out+'/erde-tag-mittel.webp',quality=80,method=5);G.resize((1024,512),Image.LANCZOS).save(out+'/erde-tag-klein.webp',quality=78,method=5)
