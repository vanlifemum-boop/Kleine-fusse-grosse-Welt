"""Zeichnet die Globus-Texturen (Welt + schaerferer Europa-Ausschnitt) aus Natural-Earth-Daten."""
import json,sys,math,random
from PIL import Image,ImageDraw,ImageFilter,ImageChops
def karte(daten,box,W,H,ss=2):
    x0,y0,x1,y1=box; fx=lambda lo:(lo-x0)/(x1-x0)*W*ss; fy=lambda la:(y1-la)/(y1-y0)*H*ss
    pal=['#9fd38a','#b5dc8c','#8bcb8f','#c4e08f','#a7d7a0']; hell='#fff6dd'
    land=Image.new('L',(W*ss,H*ss),0); farbe=Image.new('RGB',(W*ss,H*ss),'#5ab4d6'); d=ImageDraw.Draw(farbe); l=ImageDraw.Draw(land); lin=[]
    besucht={'Italy':'#ffd873','Germany':'#ffd873','France':'#ffd873','Austria':'#ffd873','Poland':'#ffd873'}
    for i,f in enumerate(daten):
        c=besucht.get(f['n'],pal[(i*7)%5]); c='#f7fbfd' if f['n'] in('Antarctica','Greenland') else c
        if f['n'] in('Egypt','Libya','Algeria','Saudi Arabia','Mali','Niger','Chad','Mauritania','Sudan'): c='#f0dca4'
        for p in f['p']:
            r=[(fx(a),fy(b)) for a,b in p[0]]
            if max(q[0] for q in r)<-9 or min(q[0] for q in r)>W*ss+9: continue
            d.polygon(r,fill=c); l.polygon(r,fill=255); lin.append(r)
            for loch in p[1:]:
                h=[(fx(a),fy(b)) for a,b in loch]; lin.append(h)
    for r in lin: d.line(r,fill=hell,width=max(1,int(1.5*ss)),joint='curve')
    farbe=farbe.resize((W,H),Image.LANCZOS); land=land.resize((W,H),Image.LANCZOS)
    # flaches Wasser an den Kuesten, Kante als weicher Schatten
    k=W/(x1-x0); see=Image.new('RGB',(W,H),'#4aa6cd'); fl=land.filter(ImageFilter.GaussianBlur(k*1.1)).point(lambda v:min(255,int(v*2.0))); see.paste(Image.new('RGB',(W,H),'#8fd6e6'),mask=fl)
    sch=ImageChops.offset(land,int(max(1,k*.10)),int(max(1,k*.16))).filter(ImageFilter.GaussianBlur(k*.09)).point(lambda v:int(v*.42)); see.paste(Image.new('RGB',(W,H),'#1c5f88'),mask=sch)
    see.paste(farbe,mask=land); return see,land.filter(ImageFilter.GaussianBlur(max(1,k*.05)))
if __name__=='__main__':
    q,out=sys.argv[1:3]
    a,_=karte(json.load(open(q+'/w50.json')),(-180,-90,180,90),4096,2048,2); a.save(out+'/globus-welt.webp',quality=82,method=6)
    b,_=karte(json.load(open(q+'/w10.json')),(-14,33,30,61),2464,1568,2); m=Image.new('L',b.size,0); ImageDraw.Draw(m).rectangle((70,70,b.width-70,b.height-70),fill=255); b.putalpha(m.filter(ImageFilter.GaussianBlur(28))); b.save(out+'/globus-europa.webp',quality=84,method=6)
