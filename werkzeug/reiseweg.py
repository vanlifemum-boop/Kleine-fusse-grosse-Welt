"""Unsere Fahrt nach Sylt und weiter ins Legoland: bewegte Autozug-Szene und Streckenkarte mit echten Umrissen (Natural Earth, vereinfacht).
Die Bilder unter assets/autozug kommen aus blender/autozug.py."""
FEST='M265 665L260 654L258 652L251 652L242 656L240 652L250 645L240 617L236 610L227 604L211 590L201 585L202 572L189 542L187 528L188 516L195 492L192 489L196 474L186 435L187 418L199 378L163 373L161 397L159 400L156 400L148 410L144 413L139 412L135 406L132 393L135 355L141 345L153 343L166 346L172 353L165 357L160 364L161 370L195 376L201 374L200 364L195 346L191 324L189 301L192 288L192 277L184 229L179 219L172 214L161 211L141 210L127 206L114 195L87 155L87 151L94 150L94 146L88 144L81 144L74 145L69 150L66 157L67 162L76 171L71 173L67 178L74 180L82 185L89 193L92 202L88 203L52 174L45 169L27 166L23 162L22 154L39 110L48 68L49 47L35 -55'
INSELN=['M102 474L100 493L111 502L125 506L190 503L183 508L145 506L132 515L128 517L107 517L103 511L97 510L85 519L82 535L83 572L81 580L79 581L77 574L81 504L106 429L119 413L133 421L115 422L112 424L121 425L123 432L120 439L108 446L103 454L99 464z','M137 268L130 271L122 262L115 250L105 225L103 214L106 206L116 204L118 219L123 222L129 221L133 225L133 231L129 243L134 263z','M143 574L160 575L167 579L172 588L172 592L164 610L155 610L147 606L140 609L130 606L112 595L118 585L125 578L133 575z']
FAHRT='M35 -55L49 11L50 24L52 25L66 18L98 -5L112 -26L110 -55z'  # Ringkoebing Fjord
SCHIENE='M243 556C226 550 212 540 200 533S191 512 184 505L145 505Q112 507 92 496'
INSEL='M92 496Q97 478 100 464T120 437'
SEE='M126 436C138 440 146 428 154 404'
STRASSE='M156 398Q148 372 163 373L198 377Q222 376 225 352L225 276C226 232 246 196 262 160S300 92 332 66'
HALTE=[('Niebüll',243,556,14,7,'start',''),('Sylt',92,496,-18,8,'end','ziel-sylt.html'),('List',122,437,-22,-6,'end',''),('Rømø',156,398,-28,-22,'end',''),('Legoland',332,66,0,-20,'middle','ziel-billund.html')]
def wegkarte(hier=''):
    wellen=''.join(f'<path class="welle" style="--v:{v}s" d="M{x} {y}q6-7 12 0t12 0 12 0"/>' for x,y,v in((18,250,0),(52,318,-2),(14,392,-4),(40,560,-1),(150,318,-3),(140,466,-2.5),(12,90,-5)))
    def halt(n,x,y,dx,dy,an,z):
        k=f'<circle class="flaeche" cx="{x}" cy="{y}" r="26"/><circle class="ring" cx="{x}" cy="{y}" r="6.5"/><text x="{x+dx}" y="{y+dy}" text-anchor="{an}">{n}</text>'
        return f'<a href="{z}" class="halt-punkt">{k}</a>' if z and hier not in z or (z and not hier) else f'<g class="halt-punkt">{k}</g>'
    fz=lambda k,d,b,h,sp='':f'<g class="fahrzeug {k}" style="offset-path:path(\'{d}\')" aria-hidden="true"><image href="assets/autozug/marke-{k.split()[0][3:]}.webp" x="{-b/2}" y="{-h+5}" width="{b}" height="{h}"{sp}/></g>'
    return f'''<div class="kuestenkarte wegkarte"><svg viewBox="0 0 432 624" role="group" aria-label="Karte: mit dem Autozug von Niebüll nach Sylt, mit der Fähre von List nach Rømø und mit dem Auto weiter ins Legoland">{wellen}<path class="land" d="{FEST}L700 -55L700 665z"/>{''.join(f'<path class="land" d="{i}"/>' for i in INSELN)}<path class="meer" d="{FAHRT}"/><path class="weg schiene" d="{SCHIENE}"/><path class="weg" d="{INSEL}"/><path class="weg see" d="{SEE}"/><path class="weg" d="{STRASSE}"/>{''.join(halt(*h) for h in HALTE)}{fz('fz-zug',SCHIENE,92,39,' transform="scale(-1 1)"')}{fz('fz-auto insel',INSEL,30,20)}{fz('fz-faehre',SEE,58,30)}{fz('fz-auto land',STRASSE,40,26)}</svg></div>'''
def autozug():
    return '''<div class="autozug" role="img" aria-label="Ein roter Zug mit Autos auf zwei Etagen fährt auf einem Damm durch das Watt"><i class="az-wolke w1"></i><i class="az-wolke w2"></i><i class="az-wolke w3"></i><div class="az-ferne"></div><div class="az-watt"></div><div class="az-damm"></div><img class="az-zug" src="assets/autozug/zug.webp" alt="" width="2590" height="560"></div>'''
