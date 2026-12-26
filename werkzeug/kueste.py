"""Karte der polnischen Ostseekueste fuer ziel-ostsee.html: echte Umrisse (Laenge, Breite), stark vereinfacht. Ein Punkt antippen fuehrt zu den Bildern von dort."""
X=lambda lo:(lo-14.1)*177
Y=lambda la:(54.95-la)*303
KUESTE=[(14.0,53.92),(14.22,53.92),(14.45,53.93),(14.62,54.00),(14.8,54.06),(15.1,54.13),(15.58,54.18),(15.95,54.24),(16.25,54.33),(16.5,54.48),(16.85,54.59),(17.2,54.70),(17.55,54.77),(17.9,54.83),(18.2,54.84),(18.36,54.82),(18.5,54.768),(18.62,54.718),(18.72,54.66),(18.8,54.60),(18.825,54.588),(18.79,54.587),(18.75,54.615),(18.69,54.652),(18.6,54.697),(18.47,54.75),(18.41,54.765),(18.4,54.73),(18.46,54.66),(18.54,54.6),(18.54,54.52),(18.58,54.44),(18.68,54.405),(18.82,54.36),(18.95,54.352),(19.11,54.348),(19.35,54.37),(19.6,54.44),(19.85,54.5)]
WEG=[(14.35,53.87),(14.8,53.99),(15.55,54.12),(16.1,54.21),(16.6,54.44),(17.15,54.61),(17.6,54.70),(18.1,54.77),(18.34,54.76),(18.36,54.68),(18.45,54.5),(18.53,54.36),(18.8,54.29),(19.12,54.29)]
# Kennung, Name, Laenge, Breite, Schrift versetzt um (x, y), Ausrichtung, Ziel
HALTE=[('wolin','Wolin',14.45,53.935,-34,-30,'start','#wolin'),('kolberg','Kolberg',15.58,54.18,0,52,'middle','#kolberg'),('leba','Łeba',17.55,54.77,0,-24,'middle','#leba'),('chlapowo','Chłapowo',18.35,54.815,2,56,'end','#chlapowo'),('hel','Hel',18.81,54.6,20,12,'start','#hel'),('gdynia','Gdynia',18.545,54.5,-20,4,'end','#gdynia'),('danzig','Danzig',18.66,54.36,-18,28,'end','ziel-danzig.html'),('stegna','Stegna',19.11,54.348,0,54,'middle','#stegna')]
def glatt(P):
    P=[(X(a),Y(b)) for a,b in P]; s=f'M{P[0][0]:.0f} {P[0][1]:.0f}'
    for i in range(len(P)-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]; k=.13
        s+=f'C{b[0]+(c[0]-a[0])*k:.1f} {b[1]+(c[1]-a[1])*k:.1f} {c[0]-(d[0]-b[0])*k:.1f} {c[1]-(d[1]-b[1])*k:.1f} {c[0]:.1f} {c[1]:.1f}'
    return s
def karte():
    k,w=glatt(KUESTE),glatt(WEG)
    wellen=''.join(f'<path class="welle" style="--v:{v}s" d="M{x} {y}q8-9 16 0t16 0 16 0"/>' for x,y,v in((60,120,0),(205,60,-2),(330,150,-4),(395,20,-1),(480,75,-3),(905,40,-2.500),(945,95,-5),(700,-8,-4),(120,210,-3)))
    h=''.join(f'<a href="{z}" class="halt-punkt"><circle class="flaeche" cx="{X(lo):.0f}" cy="{Y(la):.0f}" r="{24 if i in('gdynia','danzig') else 34}"/><circle class="ring" cx="{X(lo):.0f}" cy="{Y(la):.0f}" r="9"/><text x="{X(lo)+dx:.0f}" y="{Y(la)+dy:.0f}" text-anchor="{an}">{n}</text></a>' for i,n,lo,la,dx,dy,an,z in HALTE)
    return f'''<nav class="kuestenkarte" aria-label="Unsere Orte an der polnischen Ostsee"><svg viewBox="0 -45 1000 400" role="group">{wellen}<path class="land" d="{k}L1030 400L-20 400z"/><path class="saum" d="{k}"/><path class="weg" d="{w}"/><g class="bulli" style="offset-path:path('{w}')" aria-hidden="true"><g class="bulli-in"><path fill="#7b2740" d="M-24-5v-15q0-6 6-6h27q5 0 8 5l6 10q2 2 2 5v1z"/><path fill="#fff" d="M-24-9h49v3h-49z"/><path fill="#bfe6f8" d="M-20-22h11v8h-11zM-6-22h11v8H-6zM8-22h2q3 0 5 3l3 5H8z"/><circle cx="-14" cy="-4" r="5.500" fill="#173a57"/><circle cx="14" cy="-4" r="5.500" fill="#173a57"/><circle cx="-14" cy="-4" r="2.200" fill="#fff"/><circle cx="14" cy="-4" r="2.200" fill="#fff"/></g></g>{h}</svg></nav>'''
