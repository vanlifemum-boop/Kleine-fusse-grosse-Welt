"""Der Titelschrift Caprasimo fehlen die polnischen Buchstaben (Łódź, Świateł, Gorący). Dieses Werkzeug setzt sie aus den
Buchstaben und Zeichen der Schrift zusammen: Akzent aus é, Punkt und Häkchen aus werkzeug/caprasimo-extra.woff2, Strich gezeichnet.
Aufruf im Hauptordner: python3 werkzeug/polnische-buchstaben.py (braucht fontTools und brotli)"""
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.areaPen import AreaPen
S='assets/schrift/'
f=TTFont(S+'caprasimo.woff2');x=TTFont('werkzeug/caprasimo-extra.woff2').getGlyphSet()
z=f.getGlyphSet();R=lambda gs,n:(lambda r:(gs[n].draw(r),r)[1])(DecomposingRecordingPen(gs))
akzent=R(z,'acutecomb');AKZENT=R(z,'glyph00152');punkt=R(x,'dotaccent');haken=R(x,'ogonek')
o=subset.Options();o.layout_features=[];s=subset.Subsetter(o);basis='LlAaEeCcNnSsZz';s.populate(text=basis+'ÀÁÂÃÄÅàáâãäå');s.subset(f)
gs=f.getGlyphSet();gl=f['glyf'];hm=f['hmtx'];u=f['head'].unitsPerEm;alt=f.getBestCmap();platz=[alt[ord(c)] for c in 'ÀÁÂÃÄÅàáâãäå'];cmap={};neu={}
def strich(g):
    b=gl[g];a=AreaPen(gs);gs[g].draw(a)
    if g=='l': cx=(b.xMin+b.xMax)/2;cy=b.yMax*.5;br=(b.xMax-b.xMin)*.62
    else: cx=b.xMin+(b.xMax-b.xMin)*.33;cy=b.yMax*.5;br=(b.xMax-b.xMin)*.40
    st=u*.075;st2=br*.52;P=[(cx-br,cy-st2-st),(cx+br,cy+st2-st),(cx+br,cy+st2+st),(cx-br,cy-st2+st)]
    ar=sum(P[i][0]*P[(i+1)%4][1]-P[(i+1)%4][0]*P[i][1] for i in range(4))
    if (ar>0)!=(a.value>0): P.reverse()
    lo=min(0,min(q for q,_ in P)-10);p=TTGlyphPen(None);R(gs,g).replay(TransformPen(p,(1,0,0,1,-lo,0)));p.moveTo((round(P[0][0]-lo),round(P[0][1])))
    for q in P[1:]: p.lineTo((round(q[0]-lo),round(q[1])))
    p.closePath();return p.glyph(),round(max(hm[g][0]-lo,max(q for q,_ in P)-lo+10))
def dazu(g,teil,k,dx,dy):
    p=TTGlyphPen(None);R(gs,g).replay(p);teil.replay(TransformPen(p,(k,0,0,k,round(dx),round(dy))));return p.glyph(),hm[g][0]
mitte=lambda g:(gl[g].xMin+gl[g].xMax)/2
def mit_akzent(g): return dazu(g,AKZENT,1,mitte(g)-307+30,426) if g.isupper() else dazu(g,akzent,1,mitte(g)-302+30,66)
def mit_punkt(g): return dazu(g,punkt,.8,mitte(g)-584*.8,1476-1060*.8) if g.isupper() else dazu(g,punkt,.8,mitte(g)-584*.8,1120-1060*.8)
HAKEN=dict(a=1010,A=1370,e=640,E=1080) # x-Mitte, an der das Haekchen haengt
def mit_haken(g): return dazu(g,haken,.72,HAKEN[g]-512*.72,-6)
for c,(g,wie) in {'Ł':('L',strich),'ł':('l',strich),**{c:(g,mit_akzent) for c,g in zip('ĆćŃńŚśŹź','CcNnSsZz')},'Ż':('Z',mit_punkt),'ż':('z',mit_punkt),'Ą':('A',mit_haken),'ą':('a',mit_haken),'Ę':('E',mit_haken),'ę':('e',mit_haken)}.items(): neu[c]=wie(alt[ord(g)])
frei=[alt[ord(c)] for c in basis if c in 'Ll']+platz+[alt[ord(c)] for c in basis if c not in 'Ll']
fertig={}
for c,(G,w) in neu.items(): fertig[frei.pop(0)]=(c,G,w)
for g,(c,G,w) in fertig.items(): gl[g]=G;G.recalcBounds(gl);hm[g]=(w,G.xMin);cmap[ord(c)]=g
for t in f['cmap'].tables: t.cmap=dict(cmap)
s=subset.Subsetter(o);s.populate(unicodes=list(cmap));s.subset(f)
f.flavor='woff2';f.save(S+'caprasimo-erweitert.woff2');print(''.join(map(chr,TTFont(S+'caprasimo-erweitert.woff2').getBestCmap())))
