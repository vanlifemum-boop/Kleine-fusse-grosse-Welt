"""Zeichnet die Bauteile fuer Thadeos Krakau als SVG mit Tuschestrich. Danach wandelt krakau_bilder.cjs sie in WebP um."""
import math,os,sys
A=sys.argv[1];os.makedirs(A,exist_ok=True);T='#1a1c34'
def p(d,f='none',w=5,s=T): return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}"/>'
def r(x,y,w,h,f,st=5): return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{f}" stroke="{T}" stroke-width="{st}"/>'
def k(x,y,a,f,st=5): return f'<circle cx="{x:g}" cy="{y:g}" r="{a:g}" fill="{f}" stroke="{T}" stroke-width="{st}"/>'
def raus(n,w,h,i,wob=5): open(f'{A}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><filter id="w" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="{wob}" xChannelSelector="R" yChannelSelector="G"/></filter><g filter="url(#w)" stroke-linejoin="round" stroke-linecap="round">{i}</g></svg>')
BE,HE,ZI,ZD='#f6d9a0','#fff0cd','#e2694a','#b9462f'
def ziegel(x,y,w,h):
    s=r(x,y,w,h,ZI)
    for j in range(int(h//16)):
        for i in range(int(w//34)):
            if (i*7+j*5)%4==0: s+=p(f'M{x+8+i*34+(j%2)*12:g} {y+12+j*16}h16','none',3,ZD)
    return s
def bogen(x,y,w,h,f,st=5): return p(f'M{x:g} {y+h:g}V{y+w*.55:g}Q{x+w*.06:g} {y+w*.12:g} {x+w/2:g} {y:g}Q{x+w*.94:g} {y+w*.12:g} {x+w:g} {y+w*.55:g}V{y+h:g}Z',f,st)
def spitze(x,y,g=1): return p(f'M{x-12*g:g} {y:g}h{24*g:g}l{-4*g:g} {-16*g:g}h{-16*g:g}z',HE,4)+k(x,y-27*g,11*g,'#8fb7a8',4)+p(f'M{x:g} {y-38*g:g}v{-18*g:g}','none',4)
# ---- Tuchhallen
W=2400;s=''
s+=r(20,330,W-40,350,BE);n=17;b=(W-60)/n
for i in range(n):
    x=30+i*b;s+=bogen(x+16,440,b-32,240,'#43305a');s+=p(f'M{x+34:g} 680V{560}q8-60 26-78','none',3,'#7d64a0');s+=r(x-9,520,20,160,HE,4)+r(x-15,508,32,16,HE,4)
    if i%3==1: s+=p(f'M{x+40:g} 680v-52h{b-80:g}v52',['#ffc83d','#ff6b57','#58c4b4'][i%9//3],4)+p(f'M{x+32:g} 628h{b-64:g}l-10-26H{x+42:g}z','#fff',4)
s+=r(8,672,W-16,22,HE);s+=r(14,316,W-28,26,HE)
for i in range(60): s+=p(f'M{30+i*39.5:g} 322l14 14m0-14l-14 14','none',2.5)
s+=ziegel(60,176,W-120,140)
for i in range(n):
    x=30+i*b
    if 0<i: s+=r(x-10,170,20,146,HE,4)
    if i%2==0 and i not in(8,): s+=r(x+b/2-20,214,40,72,HE,4)+r(x+b/2-11,224,22,52,'#4e8fc4',4)+p(f'M{x+b/2:g} 224v52M{x+b/2-11:g} 248h22','none',3)
s+=r(40,96,W-80,84,BE)
for i in range(34): s+=bogen(56+i*67.6,112,46,66,'#e3b877',4)
s+=p('M36 98'+''.join('q30-46 60-8t60 8' for _ in range(19))+f'L{W-40} 100H36z',HE,5)
for i in range(20): s+=spitze(44+i*121.5,72,1)
x=W/2-150;s+=r(x,60,300,620,HE)+bogen(x+75,420,150,260,'#43305a')+ziegel(x+20,200,60,120)+ziegel(x+220,200,60,120)+bogen(x+110,200,80,120,'#4e8fc4')+p(f'M{x+150} 200v120M{x+110} 260h80','none',4)+p(f'M{x-14} 62q60-6 74-70q90-52 180 0q14 64 74 70z',BE).replace('-8','-8')+k(W/2,28,24,'#4e8fc4')+spitze(x+4,58,1.1)+spitze(x+296,58,1.1)
raus('tuchhallen',W,820,f'<g transform="translate(0 118)">{s}</g>')
# ---- Marienkirche
s=ziegel(150,560,420,520)+p('M150 560L360 330l210 230z',ZI)
for i in range(5): s+=p(f'M{190+i*85} {545-(2-abs(i-2))*78}v-34l10-22 10 22v34z',HE,4)
def turm(x,w,o,u):
    t=ziegel(x,o,w,u-o)
    for j,y in enumerate(range(o+40,u-160,150)): t+=bogen(x+w*.2,y,w*.24,96,'#43305a',4)+bogen(x+w*.56,y,w*.24,96,'#43305a',4)+r(x-8,y+116,w+16,14,HE,4)
    return t
s+=turm(70,200,330,1080)+turm(450,200,470,1080)
s+=p('M60 330h220l-40-60H100z','#4a9b8c')+p('M112 272L170 20l58 252z','#3f8f80')+p('M170 20V-10','none',5)
for x,y in((84,262),(256,262),(120,236),(220,236)): s+=p(f'M{x-13} {y+30}v-44l13-60 13 60v44z','#5fb3a2',4)
s+=p('M138 160q32 18 64 0l6-26-18 14-20-24-20 24-18-14z','#ffc83d',4)
s+=p('M440 470h220q-4-60-60-78v-36q30-18-10-50-10-20-40-60-30 40-40 60-40 32-10 50v36q-56 18-60 78z','#4a9b8c')+k(550,238,9,'#ffc83d',4)
s+=bogen(290,820,140,260,'#6b3f2a')+p('M360 822v258M290 930h140','none',4)+k(360,690,52,'#4e8fc4')+p('M360 638v104M308 690h104M324 654l72 72M396 654l-72 72','none',4)+p('M282 1080v-22h156v22','#fff0cd')
raus('marienkirche',720,1090,s)
# ---- Rathausturm
s=ziegel(60,300,220,700)
for y in(360,560,760): s+=bogen(130,y,80,130,'#43305a',4)
s+=k(170,320,44,'#fff')+p('M170 320v-28M170 320l20 10','none',5)+r(44,280,252,24,HE)+r(52,500,236,18,HE,4)+r(52,700,236,18,HE,4)
s+=p('M50 280q4-70 72-86v-46q-40-20 0-60 30-14 48-70 18 56 48 70 40 40 0 60v46q68 16 72 86z','#4a9b8c')+p('M170 18V-6','none',5)+bogen(148,104,44,54,'#43305a',4)
raus('rathausturm',340,1010,s)
# ---- Buergerhaeuser
s='';x=10
for i,(f,h,w,g) in enumerate((('#ffb3a1',470,210,0),('#ffd66b',540,190,1),('#9fd8c6',450,230,2),('#f6a45c',560,200,1),('#b9c8f2',480,220,0),('#ffe3a0',520,200,2),('#f28d8d',460,220,1))):
    o=700-h;s+=r(x,o,w,h,f)
    if g==0: s+=p(f'M{x-8} {o}L{x+26} {o-74}H{x+w-26}L{x+w+8} {o}z','#d2553a')+r(x+w*.4,o-52,w*.2,40,HE,4)
    elif g==1: s+=p(f'M{x} {o}q20-6 22-40q34 0 38-40q{w/2-60} -30 {w-120} 0q4 40 38 40q2 34 22 40z',f)+k(x+w/2,o-38,14,'#4e8fc4',4)
    else: s+=p(f'M{x-6} {o}L{x+w/2} {o-110}L{x+w+6} {o}z','#c94f36')
    c=3;q=w/c
    for j in range(int((h-150)//98)):
        for l in range(c): s+=r(x+q*l+q*.24,o+26+j*98,q*.52,60,'#4e8fc4',4)+p(f'M{x+q*l+q*.5:g} {o+26+j*98}v60','none',3)+(p(f'M{x+q*l+q*.18:g} {o+90+j*98}h{q*.64:g}v10h-{q*.64:g}z',['#ff6b57','#58c46b'][(l+j)%2],3) if j==1 else '')
    s+=p(f'M{x+12} 596h{w-24}l14 40H{x-2}z',['#ff6b57','#2079b3','#58c4b4','#ffc83d'][i%4])+r(x+22,636,w*.42,64,'#fff3cf',4)+r(x+w*.62,636,w*.24,64,'#6b3f2a',4);x+=w
raus('haeuser',x+12,706,s)
# ---- Laufende Tiere
def bein(x,y,o,u,ph,f,w,huf,A0=.5):
    a=A0*math.sin(ph);kn=max(0,math.sin(ph+1.7))*.95;x1=x+o*math.sin(a);y1=y+o*math.cos(a);x2=x1+u*math.sin(a-kn);y2=y1+u*math.cos(a-kn);d=f'M{x:.1f} {y:.1f}L{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}'
    return p(d,'none',w+8)+p(d,'none',w,f)+p(f'M{x2-w*.6:.1f} {y2+3:.1f}h{w*1.5:.1f}l3 {w*.65:.1f}h{-w*1.9:.1f}z',huf,3)
def pferd(ph,f,d,feder):
    w=math.sin(2*ph)*2;s=bein(92,112,42,40,ph+3.5,d,14,T)+bein(204,108,42,42,ph+.4,d,13,T)
    s+=p(f'M74 88C48 84 40 118 {34+w*2} 158C56 146 66 128 80 104Z','#7a5236',5)
    s+=p('M72 100C60 74 86 60 112 66C140 74 164 72 184 60C200 46 210 28 222 16L226 0L237 13C254 20 262 38 274 54C280 64 270 74 259 70C247 66 240 60 235 62C230 80 224 96 216 108C200 124 170 122 142 118C110 126 80 124 72 100Z',f,5)
    s+=p('M184 60C196 44 206 24 224 8C216 34 212 48 200 70Z','#7a5236',4)+k(246,34,3.5,T,1)+p('M262 60l6 1M232 60q-6-10 2-26M234 34l32 8','none',4)+p('M150 68q-6 26 0 50M206 100q-14-10-14-34','none',7,'#d23f2e')+p(f'M226 2q-4-26 14-30q8 16-6 32z',feder,4)
    return s+bein(104,112,42,40,ph,f,15,T)+bein(194,110,42,42,ph+3.9,f,14,T)
def rad(x,y,R,a): return k(x,y,R,'none',13)+k(x,y,R,'none',6).replace(T,'#ffc83d')+''.join(p(f'M{x} {y}L{x+R*math.cos(a+i*math.pi/4):.1f} {y+R*math.sin(a+i*math.pi/4):.1f}','none',5) for i in range(8))+k(x,y,8,'#d23f2e',4)
def kutsche(i):
    ph=i/8*2*math.pi;h=math.sin(2*ph)*1.6;a=i/8*math.pi/4
    s=f'<g transform="translate(372 58)">{pferd(ph+1.1,"#e9dcc8","#cdbb9f","#2079b3")}</g>'+p('M300 176Q400 150 560 150','none',9)+p('M300 176Q400 150 560 150','none',4,'#ffc83d')
    s+=rad(108,232,52,a)+f'<g transform="translate(0 {h:.1f})">'+p('M46 118q-22 62 40 80h112q34 0 46-34h56l10-46h-30l-10 22h-46q-22 0-32-32z','#d23f2e')+p('M60 128q80 26 160 6','none',4,'#ffc83d')+p('M40 122q-34-92 66-104q-6 60 28 92z','#27507d')+p('M56 52q30 16 38 60M74 34q26 26 34 74','none',3,'#8fb4da')+p('M120 118h70v24h-78z','#ffc83d',4)
    s+=p('M268 116q-4-52 26-52t28 52z','#27507d')+p('M300 82q34 6 58 22','none',13)+p('M300 82q34 6 58 22','none',6,'#27507d')+k(296,46,19,'#ffd9b8',4)+p('M274 40q0-28 22-28t22 28z',T,4)+p('M266 40h62','none',6)+k(303,47,2,T,1)+p('M298 56q6 4 10-1','none',3)+'</g>'
    s+=rad(268,244,40,a*1.3)+f'<g transform="translate(396 72)">{pferd(ph,"#fffaf0","#dfd3c2","#ff6b57")}</g>'+p('M352 106Q500 90 610 118','none',3)
    return s
def bild(n,i): return f'<g transform="translate({(i%4)*n[0]} {(i//4)*n[1]})">'
raus('kutsche',2800,600,''.join(bild((700,300),i)+kutsche(i)+'</g>' for i in range(8)),2)
def dackel(i):
    ph=i/8*2*math.pi;s=bein(62,82,13,13,ph+3.4,'#a85f2f',9,'#a85f2f',.7)+bein(168,82,13,13,ph+.5,'#a85f2f',9,'#a85f2f',.7)
    s+=p(f'M44 66Q20 60 {14+4*math.sin(2*ph):.0f} {30+6*math.sin(2*ph):.0f}','none',14)+p(f'M44 66Q20 60 {14+4*math.sin(2*ph):.0f} {30+6*math.sin(2*ph):.0f}','none',6,'#c9773d')
    s+=p('M40 66q0-20 30-20h84q18-4 26-22q8-14 26-10l34 14q8 8-4 13l-26 2q-8 40-34 45H66q-26 0-26-22z','#c9773d')+p('M186 18q-18 8-14 38q16 6 22-14z','#8a4a22',4)+k(241,29,5,T,1)+k(212,24,3,T,1)+p('M168 52q14 12 34 2','none',7,'#d23f2e')
    return s+bein(74,84,13,13,ph,'#c9773d',10,'#c9773d',.7)+bein(158,84,13,13,ph+3.8,'#c9773d',10,'#c9773d',.7)
raus('dackel',1040,240,''.join(bild((260,120),i)+dackel(i)+'</g>' for i in range(8)),1)
def taube(i):
    if i<4:
        n=[0,10,22,8][i];s=p('M20 70q30-34 70-30q18-2 24 8l14 4-14 6q-6 30-40 34q-30 0-54-22z','#aebfd4')+p('M96 40q14 4 14 18-14 8-24 2z','#5fb39a',4)+p(f'M40 66q24-14 50 0q-14 22-50 0z','#7f93b0',4)+k(108,46,2.6,T,1)+p('M66 92v16M80 92v16M60 108h12M76 108h12','none',4,'#e2694a')
        return f'<g transform="rotate({n} 70 80)">{s}</g>' if n else s
    f=[-46,-14,22,-6][i-4];return p(f'M66 62Q50 {40+f} 26 {36+f*1.1:.0f}Q44 {66+f*.4:.0f} 84 70z','#7f93b0',4)+p('M14 74l22-6q30-14 62-6q16-6 24 4l12 5-13 5q-14 18-48 16q-28-2-59-18z','#aebfd4')+k(112,66,2.6,T,1)+p(f'M62 66Q60 {34+f} 40 {20+f*1.2:.0f}Q80 {40+f*.6:.0f} 92 68z','#dfe8f3',4)
raus('taube',600,240,''.join(bild((150,120),i)+taube(i)+'</g>' for i in range(8)),1)
# ---- Kleine Dinge
s=r(60,250,240,120,'#8a5a33')+''.join(k(80+i*25,246-(i%3)*12,17,['#ff6b57','#ffc83d','#f7a8d0','#fff','#b79bea'][i%5],4)+p(f'M{80+i*25} {262-(i%3)*12}v18','none',4,'#3d8b4f') for i in range(9))+p('M180 230V70','none',9)+p('M20 120Q180-40 340 120Q300 96 260 120Q220 96 180 120Q140 96 100 120Q60 96 20 120z','#ff6b57')+p('M180 40Q120 60 100 120Q140 96 180 120Q220 96 260 120Q240 60 180 40z','#fff',4)+p('M70 290h220M70 330h220','none',3)
raus('blumen',360,380,s)
s=r(40,120,220,130,'#4e9fd4')+p('M30 120h240l-16-44H46z','#ffc83d')+rad(90,258,30,0)+rad(210,258,30,0)+r(60,138,180,60,'#fff3cf',4)+''.join(k(88+i*31,168,12,'none',12)+k(88+i*31,168,12,'none',6).replace(T,'#d98a3d') for i in range(5))+p('M66 76V28h168v48','none',6)+p('M50 34q100-40 200 0l6 16H44z','#ff6b57')
raus('obwarzanek',300,300,s)
s=p('M50 330V110','none',16)+p('M50 330V110','none',7,'#3f6f8f')+p('M28 334h44l-8-24H36z','#3f6f8f')+p('M26 60h48l-8 50H34z','#ffe69a')+p('M18 60Q50 14 82 60z','#3f6f8f')+k(50,28,6,'#3f6f8f',4)
raus('laterne',100,340,s)
s=p('M150 14C54 14 14 84 22 150c8 60 70 96 96 136h64c26-40 88-76 96-136 8-66-32-136-128-136z','#ff6b57')+p('M150 14c-40 20-60 80-54 140 4 56 26 100 34 132h40c8-32 30-76 34-132 6-60-14-120-54-140z','#ffc83d')+p('M150 14v272','none',4)+p('M24 160q126 40 252 0','none',5)+p('M122 288l10 48M178 288l-10 48','none',4)+p('M124 336h52l-6 42h-40z','#a2602f')
raus('ballon',300,390,s)
s=p('M60 150q-44-2-40-40 6-34 44-30 10-52 64-48 40 2 52 36 44-14 62 20 44 0 40 36-4 26-34 26z','#fff')+p('M80 120q14-18 36-12M170 126q12-16 30-8','none',4,'#9fc6de')
raus('wolke',300,170,s)
s=p('M120 330V200','none',30)+p('M120 330V200','none',20,'#8a5a33')+p('M120 230q-90 10-100-60-6-50 40-62 0-64 62-70 58 6 62 66 48 14 40 66-14 66-104 60z','#6fc36a')+p('M70 130q20-24 44-12M130 180q26-6 34-28M84 190q14 12 30 6','none',4,'#3d8b4f')
raus('baum',240,340,s)
