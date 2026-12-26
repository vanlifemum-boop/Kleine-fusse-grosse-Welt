"""Foto -> Tuschezeichnung und Comicfarbe, im Stil der Krakau-Zeichnung. Rein rechnerisch, nichts wird dazuerfunden."""
import cv2,numpy as np
def tusche(im,s=1.0,tau=.965,schwarz=.30,phi=18):
    """XDoG entlang der Kantenrichtung, dazu volle Flaechen in den Schatten"""
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);haut=((h[...,0]<19)|(h[...,0]>172))&(h[...,1]>38)&(h[...,1]<185)&(h[...,2]>72)&(im[...,2].astype(int)>im[...,1].astype(int)+9)
    haut=cv2.morphologyEx(haut.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)));haut=cv2.GaussianBlur(cv2.morphologyEx(haut,cv2.MORPH_CLOSE,np.ones((9,9))).astype(np.float32),(0,0),2*s)
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);g=cv2.createCLAHE(1.6,(6,6)).apply(g);g=cv2.bilateralFilter(g,9,30,7).astype(np.float32)/255
    # Richtungsfeld
    gx=cv2.Sobel(g,5,1,0);gy=cv2.Sobel(g,5,0,1);E,F,G=[cv2.GaussianBlur(x,(0,0),3.2*s) for x in(gx*gx,gx*gy,gy*gy)]
    th=.5*np.arctan2(2*F,E-G);nx,ny=np.cos(th).astype(np.float32),np.sin(th).astype(np.float32);tx,ty=-ny,nx
    H,W=g.shape;X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));R=lambda im,x,y:cv2.remap(im,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    a=b=0;wa=wb=0;s1=1.15*s;s2=s1*1.6
    for k in range(-int(3*s2)-1,int(3*s2)+2):
        v=R(g,X+nx*k,Y+ny*k);e1=np.exp(-k*k/(2*s1*s1));e2=np.exp(-k*k/(2*s2*s2));a=a+v*e1;b=b+v*e2;wa+=e1;wb+=e2
    d=a/wa-tau*b/wb;q=d.copy();w=1.
    for r in(1,-1):
        x,y=X.copy(),Y.copy();dx,dy=tx*r,ty*r
        for k in range(1,int(6*s)+1):
            x+=dx;y+=dy;ex=np.exp(-k*k/(2*(3*s)**2));q+=R(d,x,y)*ex;ux,uy=R(tx,x,y),R(ty,x,y);sg=np.sign(ux*dx+uy*dy);sg[sg==0]=1;dx,dy=ux*sg,uy*sg
        w+=sum(np.exp(-k*k/(2*(3*s)**2)) for k in range(1,int(6*s)+1))
    q/=w;lin=np.where(q>0.012,1,1+np.tanh(phi*5*(q-.012)))
    m=cv2.GaussianBlur(g,(0,0),2.2*s);fl=1/(1+np.exp(-(m-schwarz*(1-.55*np.clip(haut,0,1)))*60))
    o=np.minimum(lin,fl);o=cv2.GaussianBlur(o.astype(np.float32),(0,0),.9*s);o=np.clip((o-.5)*6+.5,0,1)
    # Kruemel weg
    b=(o<.5).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(b);k=st[:,4]<26*s*s;k[0]=False;o[k[l]]=1
    return o
def farbe(im,ti,person=None):
    S=im.shape[1],im.shape[0];kl=cv2.resize(im,(S[0]//2,S[1]//2),interpolation=cv2.INTER_AREA);ms=cv2.pyrMeanShiftFiltering(kl,10,22);ms=cv2.bilateralFilter(ms,9,40,9);ms=cv2.resize(ms,S,interpolation=cv2.INTER_CUBIC)
    h=cv2.cvtColor(ms,cv2.COLOR_BGR2HSV).astype(np.float32);haut=cv2.GaussianBlur(((h[...,0]<16)&(h[...,1]>40)&(h[...,1]<150)&(h[...,2]>95)).astype(np.float32)*(1 if person is None else person),(0,0),7)
    V=h[...,2]/255;x=V*6;st=(np.floor(x)+np.clip((x-np.floor(x)-.5)/.12+.5,0,1))/6;h[...,2]=np.clip((st*.7+V*.3)**.74*1.08*(1+.08*haut),0,1)*255;h[...,1]=np.clip(h[...,1]*(1.55-.45*haut)+6*(1-haut),0,232)
    c=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32);t=1-ti
    voll=cv2.GaussianBlur(cv2.erode((t>.6).astype(np.uint8),np.ones((15,15))).astype(np.float32),(0,0),6);voll=np.clip(cv2.dilate(voll,np.ones((9,9)))*1.6,0,1)[...,None]
    tn=np.array([52,28,26],np.float32);tn=tn*(1-voll*.55)+(c*.42+tn*.5)*voll*.55
    return np.clip(c*(1-t[...,None])+tn*t[...,None],0,255).astype(np.uint8)

def heller(im):
    m=np.median(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY))/255
    if m>=.44: return im
    g=max(.62,np.log(.46)/np.log(max(m,.05)));return (255*(im/255.)**g).astype(np.uint8)
def himmel(im):
    """Zusammenhaengende helle oder blaue, ruhige Flaeche ab dem oberen Rand"""
    b,g,r=[im[...,i].astype(np.float32) for i in range(3)];gr=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32);k=cv2.GaussianBlur(np.hypot(cv2.Sobel(gr,5,1,0),cv2.Sobel(gr,5,0,1)),(0,0),2)
    m=(((b>r+6)&(b>=g-2)&(b>105))|((gr>168)&(b>r-10)))&(k<34);m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)));n,l,st,_=cv2.connectedComponentsWithStats(m);o=np.zeros_like(m)
    for i in range(1,n):
        if st[i,1]<4 and st[i,4]>m.size*.012: o[l==i]=1
    o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((9,9)));return cv2.GaussianBlur(cv2.erode(o,np.ones((31,31))).astype(np.float32),(0,0),9)
