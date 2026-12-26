"""Schneidet nur den Blick aus der Schiffstuer frei. Rahmen, Schwelle und Thadeo bleiben unveraendert das Originalfoto.
Aufruf: python3 blender/tuer_ausschnitt.py foto.jpg maske.npy ziel.webp"""
import sys,numpy as np,cv2
from PIL import Image
from pymatting import estimate_alpha_cf,estimate_foreground_ml
foto,maske,ziel=sys.argv[1:4]
a=np.asarray(Image.open(foto).convert('RGB'));H,W=a.shape[:2];y=np.load(maske)
def poly(*P,ss=4):
    m=np.zeros((H,W),np.uint8)
    for p in P: cv2.fillPoly(m,[np.round(np.array(p,np.float32)*16).astype(np.int32)],255,cv2.LINE_AA,4)
    return m
LA=[(215,430),(225,411),(232,411),(237,425),(245,447),(247,465),(250,478),(257,497),(262,494),(270,487),(285,483),(297,483),(305,485),(312,490),(315,498),(340,484),(370,465),(400,451),(440,440),(480,470),(462,490),(455,496),(440,504),(420,511),(400,519),(370,529),(345,536),(331,540),(330,560),(325,578),(315,582),(305,581),(306,565),(309,546),(300,544),(290,548),(270,554),(250,550),(240,545),(233,539),(215,537)]
RA=[(720,480),(766,480),(769,489),(785,495),(805,499),(830,498),(850,497),(870,498),(885,497),(893,493),(892,480),(896,465),(899,452),(899,440),(896,425),(897,417),(905,408),(917,399),(925,391),(932,388),(940,389),(940,526),(919,526),(900,532),(870,538),(843,541),(838,548),(836,560),(832,577),(822,575),(823,550),(820,541),(780,542),(740,544),(700,546)]
arm=poly(LA)|poly(RA)
nichts=poly([(612,190),(607,198),(621,209),(641,226),(655,244),(661,255),(660,281),(667,295),(681,300),(701,308),(716,320),(727,326),(737,338),(744,353),(742,371),(737,383),(732,397),(740,411),(757,411),(764,418),(764,456),(770,462),(771,484),(890,478),(890,190)])>127;nichts|=poly([(449,500),(463,498),(463,606),(447,606)])>127  # Haus und Seile neben der Schulter
koerper=(np.where(nichts,0,y)*255).astype(np.uint8)
K=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
sf=(cv2.erode((koerper>235).astype(np.uint8),K(4))|cv2.erode((arm>200).astype(np.uint8),K(3)))>0
sf|=cv2.erode(((koerper>200)|(arm>128)).astype(np.uint8),K(4))>0
um=cv2.dilate(((koerper>40)|(arm>60)).astype(np.uint8),K(4))>0
t=np.full((H,W),.5);t[~um]=0;t[sf]=1
al=estimate_alpha_cf(a/255.,t);al=np.clip((al-.22)/.72,0,1)
n,l,s,_=cv2.connectedComponentsWithStats((al>.3).astype(np.uint8));g=l==1+np.argmax(s[1:,4]);al*=cv2.dilate(g.astype(np.uint8),K(2))
offen=poly([(226,-9),(227,14),(923,14),(921,600),(916,822),(243,826),(231,600),(229,540),(229,300)])/255.
offen=cv2.GaussianBlur(offen,(0,0),.8);offen[:12]=0
F=estimate_foreground_ml(a/255.,al);v=1-(1-al)*offen
wo=(offen*(al<.995)*(al>0))[...,None]>.01
rgb=np.where(wo,F*255,a).clip(0,255).astype(np.uint8)
Image.fromarray(np.dstack([rgb,(v*255).astype(np.uint8)])).save(ziel,quality=90,method=6,exact=True)
if len(sys.argv)>4:
    for i,b in enumerate([(130,170,232),(40,60,40)]):
        z=(rgb*v[...,None]+np.array(b)*(1-v[...,None])).astype(np.uint8);Image.fromarray(z).save(f'{sys.argv[4]}{i}.png')
    Image.fromarray(cv2.resize(z[120:650,180:960],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)).save(sys.argv[4]+'z.png')
