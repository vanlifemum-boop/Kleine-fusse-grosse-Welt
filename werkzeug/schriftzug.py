"""Zeichnet den Schriftzug: kleine Zeile, grosse Zeile, das o ist die Weltkugel, daneben laufen kleine Fussspuren.
Aufruf: python3 werkzeug/schriftzug.py schrift.woff2 ziel.svg   (Schrift: Shrikhand, Open Font License). Schreibt auch -hell.svg fuer den Seitenfuss und -lang.svg fuer die Kopfleiste"""
import sys,math,re
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
def lade(p,achsen=None):
    f=TTFont(p)
    if achsen:
        from fontTools.varLib.instancer import instantiateVariableFont
        f=instantiateVariableFont(f,achsen)
    return f
def kern(f,a,b):
    # einfache Paare aus GPOS
    k=0
    if 'GPOS' not in f: return 0
    for l in f['GPOS'].table.LookupList.Lookup:
        for s in l.SubTable:
            if s.LookupType==9: s=s.ExtSubTable
            if s.LookupType!=2 or a not in s.Coverage.glyphs: continue
            if s.Format==1:
                for r in s.PairSet[s.Coverage.glyphs.index(a)].PairValueRecord:
                    if r.SecondGlyph==b and r.Value1: return getattr(r.Value1,'XAdvance',0) or 0
            else:
                c1=s.ClassDef1.classDefs.get(a,0);c2=s.ClassDef2.classDefs.get(b,0);v=s.Class1Record[c1].Class2Record[c2].Value1
                if v and getattr(v,'XAdvance',0): return v.XAdvance
    return k
def zeile(f,text,gr,x,y,enger=0,bogen=None):
    """bogen=(mitte_x,radius): Grundlinie folgt einem Kreis. Gibt Pfade und Kaesten zurueck"""
    gs=f.getGlyphSet();cm=f.getBestCmap();q=gr/f['head'].unitsPerEm;o=[];vor=None
    for ch in text:
        g=cm[ord(ch)]
        if vor: x+=(kern(f,vor,g)+enger)*q
        w=gs[g].width*q;bp=BoundsPen(gs);gs[g].draw(bp)
        if bogen:
            mx,r=bogen;a=(x+w/2-mx)/r;c,s=math.cos(a),math.sin(a);cx,cy=mx+r*s,y+r-r*c  # Mitte des Zeichens auf dem Bogen
            t=(q*c,q*s,q*s,-q*c,cx-w/2*c,cy-w/2*s)
        else: t=(q,0,0,-q,x,y)
        p=SVGPathPen(gs,lambda v:('%.1f'%v).rstrip('0').rstrip('.'));gs[g].draw(TransformPen(p,t));o.append((ch,p.getCommands(),t,bp.bounds));x+=w;vor=g
    return o,x
def kugel(cx,cy,r,dreh=0):
    # kleine Erde: Meer, Afrika und Europa vereinfacht, Lichtkante
    L=['M-.28-.93C-.1-1 .2-1 .38-.9C.42-.78 .3-.72 .34-.6C.44-.5 .3-.42 .2-.44C.12-.4 .16-.3 .04-.3C-.02-.38-.1-.42-.16-.36C-.28-.3-.4-.34-.38-.46C-.3-.52-.34-.6-.26-.66C-.2-.74-.36-.82-.28-.93Z',
       'M-.42-.2C-.3-.28-.1-.26 .02-.22C.16-.2 .3-.22 .36-.1C.42 .04 .56 .06 .56 .14C.46 .22 .4 .3 .36 .42C.32 .6 .2 .78 .08 .78C-.04 .76-.04 .58-.08 .44C-.1 .3-.06 .2-.18 .16C-.34 .18-.52 .12-.56-.02C-.56-.12-.48-.14-.42-.2Z',
       'M.62-.62C.74-.56 .86-.4 .92-.2C.86-.14 .8-.22 .74-.1C.66-.12 .64-.28 .56-.32C.5-.42 .54-.54 .62-.62Z','M-.94-.1C-.86-.02-.8 .12-.84 .3C-.92 .3-.97 .1-.94-.1Z','M.6 .4C.68 .36 .74 .42 .7 .52C.62 .56 .56 .48 .6 .4Z']
    return f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({dreh}) scale({r:.2f})"><circle r="1" fill="#1f7fc4"/><path d="{"".join(L)}" fill="#7cc257"/><path d="M-.62-.62A.88 .88 0 0 1 .1-.87" fill="none" stroke="#fff" stroke-width=".09" stroke-linecap="round" opacity=".75"/><circle r=".955" fill="none" stroke="#143a57" stroke-width=".09"/></g>'
def fuss(x,y,s,dreh,links):
    # ein Kinderfuss als Abdruck, Zehen zeigen nach oben. Der rechte Fuss hat den grossen Zeh links
    m=-1 if links else 1
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({dreh:.1f}) scale({s*m:.2f} {s:.2f})"><g><path d="M-7.2-3.500C-8.400 2-5.200 5.500-4.900 10.500C-4.700 15.500-2.800 18.500 .6 18.500C4.100 18.500 5.800 15.600 5.500 11.500C5.200 7 8.800 3.500 8.500-2.600C8.200-7.200 4.200-9.200-.4-9C-4.200-8.800-6.600-6.800-7.2-3.500Z"/><circle cx="-5" cy="-13.600" r="3.500"/><circle cx="1.300" cy="-14.600" r="2.400"/><circle cx="5.900" cy="-13" r="2.050"/><circle cx="9.400" cy="-10" r="1.750"/><circle cx="11.700" cy="-6.300" r="1.500"/></g></g>'
def spuren(B,gr,n=4,schritt=75,s=1.72):
    """Schritte rechts neben der kleinen Zeile, auf einem Bogen ueber dem Wort Welt. Linker und rechter Fuss im Wechsel, mit Luft dazwischen"""
    cy=B*2.1;r=cy+gr*1.12;o='';w0=math.asin((B*.79-B/2)/r)
    for i in range(n): w=w0+i*schritt/r;q=r+(21 if i%2 else -21);o+=fuss(B/2+q*math.sin(w),cy-q*math.cos(w),s,90+math.degrees(w)+(-6 if i%2 else 6),i%2)
    return o
def bau(f,ziel,blau='#143a57',rot='#c9301f',kompakt=False,f2=None):
    f2=f2 or f;gr=200
    L2,x2=zeile(f,'große Welt',gr,0,0,-14);B=x2
    klein=gr*.62;L1,x1=zeile(f2,'Kleine Füße,',klein,0,0,-4)
    R=B*2.1;y1=-gr*.86
    v0=(B-x1)/2-B*.11
    L2,_=zeile(f,'große Welt',gr,0,0,-14,(B/2,R));L1,_=zeile(f2,'Kleine Füße,',klein,v0,y1,-4,(B/2,R+gr*.86))
    o=[];kug=''
    for ch,p,t,b in L2:
        if ch=='o':
            cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2;X=t[0]*cx+t[2]*cy+t[4];Y=t[1]*cx+t[3]*cy+t[5];r=(b[3]-b[1])/2*abs(math.hypot(t[0],t[1]))*1.12;kug=kugel(X,Y,r,-14)
        else: o.append(p)
    n1=len([1 for q in L1 if q[1]]);g1=''.join(f'<path class="b" style="--n:{i}" d="{q}"/>' for i,q in enumerate(q for _,q,_,_ in L1 if q));o=[q for q in o if q];g2=''.join(f'<path class="b" style="--n:{n1+i+(1 if i>1 else 0)}" d="{q}"/>' for i,q in enumerate(o));kug=f'<g class="kugel" style="--n:{n1+2}">{kug}</g>'
    sp=spuren(B,gr)
    ys=-gr*1.62;h=gr*2.32
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-14:.0f} {ys:.0f} {B+34:.0f} {h:.0f}" role="img" aria-label="Kleine Füße, große Welt"><g fill="{blau}">{g1}</g><g fill="{rot}">{g2}</g>{kug}<g class="spur" fill="{blau}">{sp}</g></svg>'
    open(ziel,'w',encoding='utf-8').write(re.sub(r'(\d)\.00\b',r'\1',svg))
def lang(f,ziel,blau='#143a57',rot='#c9301f'):
    # eine Zeile fuer die Kopfleiste
    gr=100;A,x=zeile(f,'Kleine Füße, ',gr,0,0,-8);C,x=zeile(f,'große Welt',gr,x,0,-8);kug='';g=''
    for ch,p,t,b in C:
        if ch=='o': r=(b[3]-b[1])/2*t[0]*1.12;kug=kugel((b[0]+b[2])/2*t[0]+t[4],-(b[1]+b[3])/2*t[0],r,-14)
        else: g+=p
    open(ziel,'w',encoding='utf-8').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -84 {x+4:.0f} 112"><path fill="{blau}" d="{"".join(p for _,p,_,_ in A)}"/><path fill="{rot}" d="{g}"/>{kug}</svg>')
if __name__=='__main__':
    ac=dict(p.split('=') for p in sys.argv[3].split(',')) if len(sys.argv)>3 else None
    f=lade(sys.argv[1],{k:float(v) for k,v in ac.items()} if ac else None);z=sys.argv[2];bau(f,z);bau(f,z.replace('.svg','-hell.svg'),'#fff','#ffc83d');lang(f,z.replace('.svg','-lang.svg'))
