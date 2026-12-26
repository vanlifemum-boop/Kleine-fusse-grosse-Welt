"""Goldene Linienzeichnungen fuer Buchdeckel und Karten. Alle 100x100, nur Linien, damit jede neue Geschichte in dieselbe Reihe passt."""
import math
P=lambda d:f'<path d="{d}"/>'
K=lambda x,y,r:f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}"/>'
R=lambda x,y,w,h,r=0:f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}"/>'
def wellen(y,x0=8,x1=92,n=6,h=3):
    s=(x1-x0)/n; return P(f'M{x0} {y}'+''.join(f'q{s/2:g} {-h*(1 if i%2 else -1)*1.4:g} {s:g} 0' for i in range(n)))
def rote():
    f=''.join(R(17+i*13.4,33,10,10,1) for i in range(5)); u=''.join(R(17+i*13.4,53,10,10,1) for i in range(4))
    return P('M12 30h76v44H12zM12 48.500h76M12 69h76M12 30l3-7h63l10 7')+f+u+R(71,53,11,21,1)+K(29,75,7)+K(29,75,2.4)+K(65,75,7)+K(65,75,2.4)+P('M4 82h92M20 23v-6h10v6M36 23v-6h10v6')
def blaue():
    h='';x=10
    for b,o in((13,34),(11,42),(14,28),(12,38),(13,32),(13,44)):
        h+=P(f'M{x} 66V{o}l{b/2:g} -6 {b/2:g} 6V66')+''.join(R(x+b/2-1.7,y,3.4,5,1.7) for y in range(o+5,60,10)); x+=b+.8
    return h+P('M6 66h88')+P('M38 82q12 6 24 0l-2.500 4.500H40.500zM50 82V69l8 10h-8')+wellen(76,6,34,2)+wellen(76,66,94,2)+wellen(92,14,86,6)
def piraten():
    return P('M10 66c6 1 10 2 14 6h46c6-1 10-6 18-12-1 12-6 20-14 24H28c-9-2-15-9-18-18zM70 72l3-9 15-3')+P('M30 72V16M50 72V10M69 64V20')+P('M20 24q10 5 20 0c2 7 2 11 0 17q-10 5-20 0c2-6 2-10 0-17zM18 47q12 5 24 0c2 7 2 11 0 16q-12 5-24 0c2-6 2-10 0-16zM40 18q10 5 20 0c2 8 2 12 0 18q-10 5-20 0c2-6 2-10 0-18zM38 42q12 5 24 0c2 8 2 13 0 20q-12 5-24 0c2-8 2-12 0-20zM64 27q6 3 13 0c1 6 1 10 0 14q-7 3-13 0c1-5 1-9 0-14z')+P('M50 10l9 3-9 3M30 16l7 2.500-7 2.500M10 66L2 58M2 58L30 20')+wellen(90,6,94,7)
def aquarium():
    return K(50,48,38)+P('M12 48q38 15 76 0M50 10q-24 38 0 76M50 10q24 38 0 76')+P('M27 45c8-10 24-11 34-1l9-6c-2 5-2 8 0 13l-9-5c-10 9-26 8-34-1zM40 38l5-7 6 7M41 51l3 6 5-5')+K(33,43.5,1)+K(68,28,2)+K(72,21,1.3)+K(65,20,1)+P('M30 89q20 6 40 0M36 94h28')
def museum():
    return P('M8 62h84l-9 18H18zM22 62V52h52v10M30 52v-8h36v8')+R(34,25,8,19)+R(50,25,8,19)+P('M34 31h8M50 31h8M38 21c-2-6 4-7 2-13M54 21c-2-6 5-7 3-13M82 62V34l-8 18M18 62V38l4 14')+''.join(K(26+i*8,69,1.8) for i in range(7))+wellen(88,6,94,7)
def pisa():
    s=P('M35 88h30M37 88V76h26v12')
    for i in range(6):
        y=66-i*10; s+=P(f'M35.500 {y+10}h29M36.500 {y+10}v-10h27v10')+''.join(P(f'M{38.500+j*4.7:g} {y+10}v-5.200q2.100-4 4.200 0v5.200') for j in range(5))
    s+=P('M35.500 16h29M40 16V7h20v9M39 7h22')+P('M46 88v-7q4-6 8 0v7')
    return f'<g transform="rotate(5.500 50 88)">{s}</g>'+P('M10 90h80M50 90V84')
def camper():
    return P('M8 72V36q0-7 7-7h50q5 0 8 5l9 16q8 2 9 9v13zM8 54h82M8 72h83')+R(16,37,16,11,2)+R(38,37,12,33,1)+P('M58 37h9l7 11H58z')+K(24,74,7)+K(24,74,2.4)+K(73,74,7)+K(73,74,2.4)+P('M4 82h92')
def flug():
    return P('M10 58l6-3 14 4 16-7L24 26l7-2 32 20 17-8c8-3 13-1 12 2s-4 6-9 8L40 64c-9 4-20 3-25 0zM48 60l-5 21 6-2 14-26M8 46h10M4 52h8')+P('M20 90q30-10 66-10')
def welt():
    return K(50,50,38)+P('M12 50h76M50 12v76M50 12q-34 38 0 76M50 12q34 38 0 76M19 30q31 12 62 0M19 70q31-12 62 0')
EMBLEM={k:f'<svg viewBox="0 0 100 100" aria-hidden="true">{f()}</svg>' for k,f in dict(rote=rote,blaue=blaue,piraten=piraten,aquarium=aquarium,museum=museum,pisa=pisa,camper=camper,flug=flug,welt=welt).items()}

# Stempelbilder fuer den Reisepass, ein Zeichen je Ort
STEMPEL=dict(
genua=P('M42 80l3-44h10l3 44zM40 36h20M44 36V24h12v12M42 24l8-8 8 8M28 80h44M46 52h8M45 66h10M60 28l16-5M60 32l16 4M40 28l-16-5M40 32l-16 4'),
pisa='<g transform="rotate(6 50 80)">'+P('M38 80V30h24v50M34 80h32M36 70h28M36 60h28M36 50h28M36 40h28M36 30h28M42 30v-9h16v9M46 80v-5q4-6 8 0v5')+'</g>',
paris=P('M50 14v10M47 24h6l2 20q3 20 17 36H60q-10-16-20 0H28q14-16 17-36zM42 46h16M37 60h26'),
rom=P('M18 78V46q0-10 32-14 32 4 32 14v32zM18 60h64M18 46q32 8 64 0')+''.join(P(f'M{x} 78v-8q4-6 8 0v8M{x} 58v-4q4-5 8 0v4') for x in(26,38,50,62)),
venedig=P('M14 56q8 14 36 14t34-22q2-6 4-8M14 56l-2-12M14 56h62M58 56l6-32M64 24q6 4 10 0M40 56l2-10h12l2 10')+wellen(80,14,86,5),
florenz=P('M28 58q2-28 22-32 20 4 22 32zM50 26v-6M46 20h8M46 20v-6h8v6M24 58h52v20H24zM36 57q2-20 14-30M64 57q-2-20-14-30M32 78V66q4-5 8 0v12M46 78V66q4-5 8 0v12M60 78V66q4-5 8 0v12'),
hamburg=K(50,22,6)+P('M50 28v52M34 40h32M20 56q4 24 30 24t30-24M20 56l-4 10M20 56l9 6M80 56l4 10M80 56l-9 6'),
danzig=P('M50 14q-24 30-24 44a24 24 0 0 0 48 0q0-14-24-44zM50 52v14M50 56l-8-6M50 56l8-6M50 62l-8 4M50 62l8 4')+K(50,49,3),
sylt=P('M30 44l4-12h32l4 12zM50 32v-8M34 44v32M66 44v32M34 58h32M38 58v18h24V58M22 80h56M42 32v12M50 32v12M58 32v12'),
salzburg=P('M10 78q22-6 28-26h26q8 18 26 26zM38 52V36h8v-8h10v8h8v16M38 36v-4M42 36v-4M46 28v-4M51 28v-4M56 28v-4M60 36v-4M64 36v-4M46 52v-8q4-5 8 0v8'))
