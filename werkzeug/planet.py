"""Malt den Boden von Thadeos Planeten (assets/figuren/boden.webp, Deckkraft 0 = Wasser) und die Wolken der Weltkugel (assets/erde/wolken.webp)."""
import numpy as np,cv2,os
from PIL import Image
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/assets/'
ORTE=['sylt','hamburg','danzig','krakau','salzburg','venedig','florenz','rom','pisa','genua','paris'];N=len(ORTE);SEK=11.5;R=N*SEK/2/np.pi;B,H=5120,560;Z0,Z1=-8.,5.
def rausch(h,w,g,s,gh=None):
    gh=gh or g;r=np.random.default_rng(s).standard_normal((int(h/gh)+4,max(3,int(round(w/g))))).astype(np.float32);r=np.concatenate([r]*3,1);k=cv2.resize(r,(w*3,int((int(h/gh)+4)*gh)),interpolation=cv2.INTER_CUBIC);return k[:h,w:2*w]
fbm=lambda s,g,o=5:sum(rausch(H,B,g/2**i,s+i)*.55**i for i in range(o))
z=np.linspace(Z0,Z1,H)[:,None]*np.ones((1,B));x=np.linspace(0,2*np.pi*R,B,endpoint=False)[None]*np.ones((H,1));L=2*np.pi*R;f=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float);gl=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def dx(i): d=x-i*L/N;return (d+L/2)%L-L/2
n1,n2,n3=fbm(1,220),fbm(11,60),fbm(21,14,3);c=f('#86bf5b')*np.ones((H,B,3));mix=lambda c,k,w:c*(1-w[...,None])+f(k)*w[...,None]
c=mix(c,'#a3cf68',gl(-.4,1.2,n1)*.75);c=mix(c,'#6cad50',gl(.2,1.5,n2)*.6)
for i,o in enumerate(ORTE):
    d=np.abs(dx(i));w=1-gl(4.6,6.6,d+n2*.35)
    if o in('florenz','rom','pisa'): c=mix(c,'#c6c46c',w*.62);c=mix(c,'#b2b95d',w*gl(0,1,n2)*.5)
    if o=='salzburg': c=mix(c,'#5fa658',w*.6)
    if o=='sylt': c=mix(c,'#f2dfae',w);c=mix(c,'#e6cf97',w*gl(.1,1.4,n2)*.7)
    if o in('hamburg','danzig','genua','venedig','krakau','paris'):
        p=(1-gl(5.0,5.9,d+n2*.2))*(1-gl(2.0,2.6,z+n2*.15));c=mix(c,{'krakau':'#dccfb6','paris':'#a5cc74'}.get(o,'#d9cdb8'),p*.95);fu=((np.floor(x/.42+np.floor(z/.24)%2*.5)*7+np.floor(z/.24)*13)%5)/5;c*=1-.07*(p*(o!='paris')*fu)[...,None]
# Weg rund um die Welt
r=np.abs(z-.15-.18*np.sin(x*2*np.pi/L*7))+n2*.07;w=1-gl(1.0,1.22,r);c=mix(c,'#f3e2b8',w);c=mix(c,'#e4cb95',(gl(.75,1.0,r)*w)*.7);c=mix(c,'#fbf0d2',(1-gl(.05,.5,r))*w*.6)
rn=np.random.default_rng(5);im=np.clip(c+n3[...,None]*4.5,0,255).astype(np.uint8).copy()
for _ in range(5200): # Halme und Bluemchen
    a,b=rn.integers(0,B),rn.integers(0,H);zz=Z0+(Z1-Z0)*b/H
    if abs(zz-.15)<1.35: continue
    q=im[b,a].astype(int);v=rn.integers(-24,20);k=tuple(int(np.clip(t+v,0,255)) for t in q);cv2.line(im,(a,b),(a+int(rn.integers(-4,5)),b-int(rn.integers(4,11))),k,1,cv2.LINE_AA)
for _ in range(1500):
    a,b=rn.integers(4,B-4),rn.integers(0,H);zz=Z0+(Z1-Z0)*b/H;q=im[b,a].astype(int)
    if abs(zz-.15)<1.4 or q[1]<q[0]+18: continue
    cv2.circle(im,(int(a),int(b)),int(rn.integers(1,3)),[(255,255,255),(255,214,80),(255,140,120),(190,170,240)][rn.integers(0,4)],-1,cv2.LINE_AA)
wa=np.zeros((H,B))
def becken(o,z0,z1,b,rand=.35):
    global wa
    d=np.abs(dx(ORTE.index(o)));q=np.minimum(np.minimum((z-z0),(z1-z))/rand,(b-d)/(rand*2))+n2*.28;wa=np.maximum(wa,gl(0,.5,q))
becken('hamburg',-3.35,-1.45,5.9);becken('danzig',-3.0,-1.45,5.6);becken('venedig',-3.2,-1.4,5.6);becken('genua',-6.6,-1.45,5.3);becken('sylt',-9,-6.9,6.0)
wa=np.maximum(wa,gl(0,.5,(z-3.15)/.4+n2*.35)) # vorn liegt das Meer
ufer=np.clip(cv2.GaussianBlur(wa.astype(np.float32),(0,0),9)*2.2,0,1)*(wa<.5);i2=mix(im.astype(float),'#f4e6bd',ufer*.85)
a=np.dstack([np.clip(i2,0,255),255*(1-wa)]).astype(np.uint8);Image.fromarray(a,'RGBA').save(W+'figuren/boden.webp',quality=80,alpha_quality=70,method=6,exact=True)
Image.fromarray(a,'RGBA').resize((2560,280),Image.LANCZOS).save(W+'figuren/boden-mittel.webp',quality=80,alpha_quality=70,method=6,exact=True)
# ---- Wolken: verwirbeltes Rauschen, als Graubild
w,h=1536,768;yy,xx=np.mgrid[:h,:w].astype(np.float32);lat=(.5-(yy+.5)/h)*np.pi;fb=lambda s,g,o:sum(rausch(h,w,g/2**i,s+i,g/2**i*.62)*.56**i for i in range(o));a1,a2=fb(40,260,4),fb(60,260,4);q=fb(80,190,7);q=cv2.remap(np.concatenate([q]*3,1),xx+w+a1*46,np.clip(yy+a2*30,0,h-1),cv2.INTER_LINEAR);band=.35*np.cos(lat*6)+.25*np.cos(lat*2)-.1;fein=fb(120,34,6);fein=cv2.remap(np.concatenate([fein]*3,1),xx+w+a1*46+q*9,np.clip(yy+a2*30+q*6,0,h-1),cv2.INTER_LINEAR);gross=1/(1+np.exp(-(q*1.1+band+.3*a1-.55)*2.4));k=np.clip(gross*(.62+.42*fein)-.12,0,1)*1.15;k*=np.clip((np.pi/2-np.abs(lat))/.25,0,1)
Image.fromarray((k*255).astype(np.uint8)).save(W+'erde/wolken.webp',quality=72,method=6)
for n in('figuren/boden','figuren/boden-mittel','erde/wolken'): print(n,os.path.getsize(W+n+'.webp')//1024,'KB')
