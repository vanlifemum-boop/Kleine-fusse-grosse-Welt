import cv2,numpy as np
S=(1600,1200)
foto=cv2.imread('b.jpg');tu=cv2.imread('a.jpg',0)
# Ausrichtung: Tusche gegen Fotokanten
tu=cv2.resize(tu,S,interpolation=cv2.INTER_CUBIC);g=cv2.cvtColor(foto,cv2.COLOR_BGR2GRAY)
def kant(x): x=cv2.GaussianBlur(x.astype(np.float32),(0,0),3);gx=cv2.Sobel(x,5,1,0);gy=cv2.Sobel(x,5,0,1);m=np.hypot(gx,gy);return cv2.GaussianBlur(np.minimum(m,np.percentile(m,97)),(0,0),2)
M=np.eye(2,3,dtype=np.float32)
try:
    cc,M=cv2.findTransformECC(kant(g),kant(tu),M,cv2.MOTION_AFFINE,(3,120,1e-6),None,5);print('ecc',cc,M)
except cv2.error as e: print('ecc fehlgeschlagen')
tu=cv2.warpAffine(tu,M,S,flags=cv2.INTER_CUBIC+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
cv2.imwrite('tusche.png',tu)
# Personen
m=np.full((1200,1600),cv2.GC_BGD,np.uint8)
P=lambda L:np.array(L,np.int32)
aussen=P([(0,1200),(0,690),(20,570),(150,480),(320,385),(420,385),(440,300),(400,250),(400,130),(470,105),(520,40),(600,0),(790,0),(890,70),(930,190),(925,330),(1060,390),(1170,560),(1290,730),(1340,765),(1500,830),(1600,860),(1600,1200)])
innen=P([(0,1200),(0,760),(60,600),(180,510),(330,430),(440,420),(455,300),(425,235),(450,150),(500,130),(590,50),(760,20),(850,120),(870,300),(900,380),(1010,410),(1100,560),(1200,720),(1290,800),(1500,900),(1600,930),(1600,1200)])
cv2.fillPoly(m,[aussen],cv2.GC_PR_BGD);cv2.fillPoly(m,[innen],cv2.GC_PR_FGD)
m[cv2.fillPoly(np.zeros_like(m),[P([(900,390),(1000,410),(1090,560),(1190,720),(1290,810),(1290,1100),(800,1100),(800,420)])],1)>0]=cv2.GC_FGD
kern=cv2.erode((m==3).astype(np.uint8),np.ones((61,61)));m[kern>0]=cv2.GC_FGD
kl=cv2.resize(foto,(800,600));mk=cv2.resize(m,(800,600),interpolation=cv2.INTER_NEAREST)
cv2.grabCut(kl,mk,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
b=np.isin(mk,(1,3)).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(b);b=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((9,9)));b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((5,5)))
k=cv2.resize(cv2.GaussianBlur(b.astype(np.float32),(0,0),1),S,interpolation=cv2.INTER_CUBIC);k=np.clip((k-.35)/.4,0,1)
cv2.imwrite('wir_maske.png',(k*255).astype(np.uint8))
# Himmel
hsv=cv2.cvtColor(foto,cv2.COLOR_BGR2HSV);hi=((foto[...,0].astype(int)>foto[...,2].astype(int)+8)&(hsv[...,2]>120)|((hsv[...,1]<45)&(hsv[...,2]>190))).astype(np.uint8)
hi[430:]=0;hi=cv2.morphologyEx(hi,cv2.MORPH_CLOSE,np.ones((5,5)));n,l,s,_=cv2.connectedComponentsWithStats(hi)
hm=np.zeros_like(hi)
for i in range(1,n):
    if s[i,1]<10 and s[i,4]>3000: hm[l==i]=1
hm[(k>.5)]=0;cv2.imwrite('himmel_maske.png',hm*255)
v=foto.copy();v[k<.5]=v[k<.5]//2+np.array([0,90,0],np.uint8);v[hm>0]=(255,120,0);v[tu<90]=(0,0,255)
cv2.imwrite('pruef.jpg',v)

# ---------- Ebenen fuer die Seite
import os
Z='../kfgw/assets/krakau/';os.makedirs(Z,exist_ok=True)
kk=(k*255).astype(np.uint8);weit=cv2.dilate(kk,np.ones((13,13)))
def fuell(im): # Flaeche hinter den Personen grob fortsetzen
    a=cv2.resize(im,(400,300),interpolation=cv2.INTER_AREA);w=cv2.resize(weit,(400,300));f=cv2.inpaint(a,(w>10).astype(np.uint8),6,cv2.INPAINT_TELEA);f=cv2.resize(cv2.GaussianBlur(f,(0,0),2),S,interpolation=cv2.INTER_CUBIC);q=cv2.GaussianBlur(weit,(0,0),2).astype(float)[...,None]/255
    return (im*(1-q)+f*q).astype(np.uint8)
# Comicfarbe: glatte Flaechen, wenige Helligkeitsstufen, satte Toene
kl=cv2.resize(foto,(800,600),interpolation=cv2.INTER_AREA);ms=cv2.pyrMeanShiftFiltering(kl,14,26);ms=cv2.bilateralFilter(ms,9,40,9);ms=cv2.resize(ms,S,interpolation=cv2.INTER_CUBIC)
h=cv2.cvtColor(ms,cv2.COLOR_BGR2HSV).astype(np.float32);V=h[...,2]/255
n=6;x=V*n;st=(np.floor(x)+np.clip((x-np.floor(x)-.5)/.12+.5,0,1))/n;h[...,2]=np.clip((st*.75+V*.25)**.78*1.06,0,1)*255;haut=cv2.GaussianBlur(((h[...,0]<16)&(h[...,1]>40)&(h[...,1]<150)&(h[...,2]>95)&(k>.5)).astype(np.float32),(0,0),7);h[...,2]=np.clip(h[...,2]*(1+.1*haut),0,255);h[...,1]=np.clip(h[...,1]*(1.5-.42*haut)+8*(1-haut),0,235);co=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)
boden=np.zeros((1200,1600),np.float32);cv2.fillPoly(boden,[P([(1000,600),(1600,480),(1600,1000),(1200,900)])],1.);boden=(cv2.GaussianBlur(boden,(0,0),2)*(1-k))[...,None];co=co*(1-boden*.5)+np.array([150,205,250],np.float32)*boden*.5
ti=1-tu.astype(np.float32)/255;voll=cv2.GaussianBlur(cv2.erode((ti>.6).astype(np.uint8),np.ones((17,17))).astype(np.float32),(0,0),6);voll=np.clip(cv2.dilate(voll,np.ones((9,9)))*1.6,0,1)
dunkel=np.clip((105-cv2.GaussianBlur(cv2.cvtColor(foto,cv2.COLOR_BGR2GRAY),(0,0),5).astype(np.float32))/30,0,1);ti=ti*(1-voll*(1-dunkel)*.8);voll=voll*dunkel
tinte=np.array([52,28,26],np.float32);blau=np.array([128,62,34],np.float32)
sch=tinte*(1-voll[...,None]*.75)+blau*voll[...,None]*.75
com=co*(1-ti[...,None])+sch*ti[...,None];com=np.clip(com,0,255).astype(np.uint8)
tihg=ti*(1-cv2.GaussianBlur(weit,(0,0),2)/255.);ch=fuell(np.clip(co,0,255).astype(np.uint8)).astype(np.float32);ch=ch*(1-tihg[...,None])+tinte*tihg[...,None]
q=[cv2.IMWRITE_WEBP_QUALITY,84]
hm2=cv2.GaussianBlur(cv2.dilate(hm,np.ones((3,3))).astype(np.float32),(0,0),1.2);hinter=(cv2.resize(weit,S)>10);
# Himmel auch hinter den Koepfen fortsetzen
gr=np.zeros_like(hm2);cv2.fillPoly(gr,[P([(420,0),(940,0),(940,215),(690,215),(430,130)])],1.);hm2=np.where(hinter&(gr>0),1,hm2);hm2=cv2.GaussianBlur(hm2,(0,0),1)
cv2.imwrite(Z+'foto.webp',foto,q);cv2.imwrite(Z+'foto-hinten.webp',fuell(foto),[1 and cv2.IMWRITE_WEBP_QUALITY,76])
cv2.imwrite(Z+'bunt.webp',com,q);cv2.imwrite(Z+'bunt-hinten.webp',np.dstack([ch.clip(0,255).astype(np.uint8),((1-hm2)*255).clip(0,255).astype(np.uint8)]),q)
cv2.imwrite(Z+'ebenen.webp',cv2.merge([((1-tihg)*255).astype(np.uint8),kk,tu]),[cv2.IMWRITE_WEBP_QUALITY,90])
rosa=np.full((1200,1600,3),(180,120,255),np.uint8);p1=(com*k[...,None]+rosa*(1-k[...,None]))
p2=ch*(1-hm2[...,None])+np.array([240,190,90])*hm2[...,None]
cv2.imwrite('pruef.jpg',cv2.resize(np.hstack([p1,p2]).astype(np.uint8),(1800,675)))
