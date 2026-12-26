"""Zerlegt das Foto an der Schiffstuer in drei Ebenen: Ausblick, Rahmen, Thadeo. Nichts wird dazuerfunden, nur getrennt."""
import sys,numpy as np,cv2
foto,maske,out=sys.argv[1:4];im=cv2.imread(foto);a=cv2.imread(maske,cv2.IMREAD_UNCHANGED)[...,3];H,W=a.shape
g=np.full((H,W),cv2.GC_PR_BGD,np.uint8);g[a>90]=cv2.GC_PR_FGD;g[a>235]=cv2.GC_FGD;g[a<4]=cv2.GC_BGD
g[405:585,185:345]=np.where(g[405:585,185:345]==cv2.GC_FGD,cv2.GC_FGD,cv2.GC_PR_BGD);g[385:565,790:975]=np.where(g[385:565,790:975]==cv2.GC_FGD,cv2.GC_FGD,cv2.GC_PR_BGD)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2YCrCb);haut=((hsv[...,1]>146)&(hsv[...,2]<122)&(hsv[...,0]>70)).astype(np.uint8);z=np.zeros_like(haut);z[405:560,195:270]=1;z[388:560,815:972]=1;h=cv2.morphologyEx(haut*z,cv2.MORPH_OPEN,np.ones((3,3)));g[h>0]=cv2.GC_PR_FGD
cv2.grabCut(im,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);b=np.isin(g,(1,3)).astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(b);b=(l==1+np.argmax(s[1:,4])).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((5,5)));
for q in ([(745,484),(840,500),(893,502),(896,440),(907,400),(930,388),(930,532),(890,548),(800,549),(750,540)],[(204,414),(222,412),(262,498),(262,552),(232,548),(204,480)]): cv2.fillPoly(b,[np.array(q)],1)
kind=cv2.GaussianBlur((b*255).astype(np.uint8),(0,0),1.3)
auf=np.zeros((H,W),np.uint8);cv2.fillPoly(auf,[np.array([[219,0],[221,14],[923,14],[917,822],[244,826]])],255);auf=cv2.GaussianBlur(auf,(0,0),1.6)
fuell=cv2.inpaint(cv2.resize(im,(600,600)),cv2.dilate(cv2.resize(b,(600,600)),np.ones((13,13))),9,cv2.INPAINT_TELEA);fuell=cv2.resize(cv2.GaussianBlur(fuell,(0,0),2),(W,H));m=cv2.GaussianBlur(cv2.dilate(b,np.ones((17,17))).astype(np.float32),(0,0),4)[...,None];aus=(im*(1-m)+fuell*m).astype(np.uint8)
q=[cv2.IMWRITE_WEBP_QUALITY,86];cv2.imwrite(out+'/ausblick.webp',aus[0:850,200:950],q)
ra=im.copy();dk=cv2.dilate(b,np.ones((9,9)));r2=cv2.inpaint(im,dk*(auf<200).astype(np.uint8),7,cv2.INPAINT_TELEA);cv2.imwrite(out+'/rahmen.webp',np.dstack([r2,255-auf]),q);cv2.imwrite(out+'/thadeo.webp',np.dstack([im,kind]),q)
