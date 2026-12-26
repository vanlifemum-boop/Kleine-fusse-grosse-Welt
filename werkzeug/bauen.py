#!/usr/bin/env python3
"""Baut alle HTML-Seiten. Aufruf im Hauptordner: python3 werkzeug/bauen.py
Inhalte: werkzeug/daten.py (Ziele, Tipps, Buecher), inhalt/*.html (Texte), Buch-*.md (Geschichten)."""
import html,json,os,re,sys
W=os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.dirname(W)); sys.path.insert(0,W)
from daten import *
e=html.escape; Z={z['id']:z for z in ZIELE}; B={b['id']:b for b in BUECHER}
NAV=[('reiseplaner.html','Reiseplaner'),('ziele.html','Reiseziele'),('buecherregal.html','Geschichten'),('weltkarte.html','Weltkarte'),('ausmalbilder.html','Ausmalen')]
MEHR=[('reisen.html','Traumreisen'),('reisearten.html','Unterwegs mit …'),('ratgeber.html','Ratgeber'),('videos.html','Videos'),('shop.html','Shop'),('ueber-uns.html','Über uns')]
LOGO='<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="27" r="17" fill="#1d7fae"/><path d="M9 24c4-6 9-3 13-6s3-7 6-7.500c8 1.500 13 8 13 15.500-4 3-7-1-11 1s-3 7-8 7-9-4-13-10z" fill="#ffc93c"/><path d="M14 13h20l-2.500-1.500V7q-7.500-4-15 0v4.500z" fill="#f3dca4"/><path d="M16.500 11.500v-2h15v2z" fill="#e2573f"/></svg>'
def bild(n,alt='',k='',lazy=True): return f'<img src="assets/bilder/{n}.webp" alt="{e(alt)}"{f" class={k!r}" if k else ""}{" loading=lazy" if lazy else ""}>'
def seite(datei,titel,desc,main,aktiv=None,js=(),klasse='',kopf=''):
    aktiv=aktiv or datei; li=lambda L:''.join(f'<li><a href="{h}"{" aria-current=page" if h==aktiv else ""}>{t}</a></li>' for h,t in L)
    t=titel if datei=='index.html' else f'{titel} | Kleine Füße, große Welt'
    out=f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#8fd3f2">
<meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website">
<link rel="icon" href="assets/logo.svg" type="image/svg+xml">
<link rel="preload" href="assets/schrift/bagel-fat-one-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/styles.css">{kopf}
</head>
<body class="{klasse}">
<a class="skip-link" href="#main">Zum Inhalt springen</a>
<header class="kopf"><div class="kopf-in">
<a class="marke" href="index.html">{LOGO}<span>Kleine Füße,<br>große Welt</span></a>
<button class="menue-knopf" aria-expanded="false" aria-controls="menue"><span></span>Menü</button>
<nav id="menue" aria-label="Hauptmenü"><ul>{li(NAV)}<li class="mehr"><button aria-expanded="false" aria-controls="mehr">Mehr</button><ul id="mehr">{li(MEHR)}</ul></li></ul></nav>
</div></header>
<main id="main">
{main}
</main>
<footer class="fuss"><div class="container fuss-in">
<div><p class="fuss-marke">Kleine Füße,<br>große Welt</p><p>Mama, Thadeo und Bobo entdecken die Welt. Ihr könnt mitkommen.</p></div>
<nav aria-label="Seiten"><h2>Entdecken</h2><ul>{li(NAV)}</ul></nav><nav aria-label="Weitere Seiten"><h2>Mehr</h2><ul>{li(MEHR)}</ul></nav>
<div><h2>Rechtliches</h2><ul><li><a href="impressum.html">Impressum</a></li><li><a href="datenschutz.html">Datenschutz</a></li></ul><p class="klein">Links mit * sind Werbung. Bucht ihr darüber, bekommen wir eine kleine Provision. Für euch bleibt der Preis gleich.</p></div>
</div></footer>
<script src="assets/partner.js"></script><script src="assets/main.js"></script><script src="assets/zaehler.js" defer></script>{''.join(f'<script {"type=module " if j in("welt","globus") else ""}src="assets/{j}.js"></script>' for j in js)}
</body>
</html>
'''
    open(datei,'w',encoding='utf-8').write(out)
# ---------- Geschichten
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower().translate(str.maketrans({'ä':'ae','ö':'oe','ü':'ue','ß':'ss'}))).strip('-')
def inline(s): s=e(s,quote=False); s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s); s=re.sub(r'\*(.+?)\*',r'<em>\1</em>',s); return re.sub(r'„([^“"]*)"',r'„\1“',s)
def min_(w): return max(1,round(w/125))
def lies(b):
    t=open(b['md'],encoding='utf-8').read(); kap=[['Es geht los',[]]]
    for l in t.split('\n'):
        l=l.strip()
        if not l or l=='---' or l.startswith('# '): continue
        if l.startswith('## '): kap.append([l[3:].strip("'"),[]]); continue
        if l.startswith('🔎'): kap[-1][1].append(('fakt',l.lstrip('🔎 ').strip('*'))); continue
        kap[-1][1].append(('p',l))
    b['kap']=[dict(t=k,id=slug(k),p=p,w=sum(len(x[1].split()) for x in p)) for k,p in kap if p]; b['w']=sum(k['w'] for k in b['kap']); b['min']=min_(b['w'])
for b in BUECHER: lies(b)
def buchkarte(b,gross=False): return f'''<a class="buch" href="{b['datei']}" style="--bf:{b['farbe']}"><span class="buch-koerper"><span class="buch-deckel"><span class="buch-titel">{e(b['titel']).replace('Auswanderermuseum','Auswanderer&shy;museum')}</span>{bild(b['bild'])}<span class="buch-reihe">Thadeo &amp; Bobo</span></span></span><span class="buch-info"><strong>{e(b['titel'])}</strong><span>{e(b['unter'])}</span><span class="zeit">{b['min']} Min. Vorlesen · {Z[b['ort']]['name']}</span></span></a>'''
for i,b in enumerate(BUECHER):
    n=BUECHER[(i+1)%len(BUECHER)]; z=Z[b['ort']]; body=''
    for k in b['kap']: body+=f'<section class="kapitel" id="{k["id"]}"><h2>{inline(k["t"])}</h2><p class="kap-zeit">{min_(k["w"])} Min.</p>'+''.join(f'<p>{inline(x)}</p>' if a=='p' else f'<aside class="factbox">{inline(x)}</aside>' for a,x in k['p'])+'</section>'
    ld=json.dumps({"@context":"https://schema.org","@type":"Book","name":b['titel'],"inLanguage":"de","isPartOf":"Thadeo & Bobo entdecken die Welt","about":z['name']},ensure_ascii=False)
    seite(b['datei'],b['titel'],f"{b['unter']}: eine Vorlesegeschichte mit Thadeo, Mama und Bobo aus {z['name']}. {b['min']} Minuten zum Vorlesen, in Kapiteln.",f'''
<section class="buch-kopf" style="--bf:{b['farbe']}"><div class="container buch-kopf-in"><div><p class="ort-zeile"><a href="ziel-{z['id']}.html">{z['name']}, {z['land']}</a></p><h1>{e(b['titel'])}</h1><p class="lead">{e(b['unter'])}. {b['min']} Minuten zum Vorlesen, aufgeteilt in {len(b['kap'])} kurze Kapitel.</p><p><a class="btn btn--primary" href="#{b['kap'][0]['id']}">Geschichte anfangen</a></p></div>{bild(b['bild'],b['titel'],lazy=False)}</div></section>
<div class="leser" data-buch="{b['id']}"><div class="leser-leiste" role="toolbar" aria-label="Lesen einstellen"><button data-tu="vorlesen" aria-pressed="false">Vorlesen lassen</button><button data-tu="kleiner" aria-label="Schrift kleiner">A−</button><button data-tu="groesser" aria-label="Schrift größer">A+</button><button data-tu="nacht" aria-pressed="false">Nachtlicht</button><details class="kapitel-wahl"><summary>Kapitel</summary><ol>{''.join(f'<li><a href="#{k["id"]}">{inline(k["t"])}</a> <span>{min_(k["w"])} Min.</span></li>' for k in b['kap'])}</ol></details><div class="leser-balken"><i></i></div></div>
<article class="text">{body}<p class="ende">Ende</p></article></div>
<section class="section weiter"><div class="container"><h2>Und jetzt?</h2><div class="weiter-in"><a class="karte-quer" href="ziel-{z['id']}.html">{bild(z['bild'])}<span><strong>{z['name']} selbst erleben</strong>Was wir dort gemacht haben und was ihr mit Kindern noch entdecken könnt.</span></a><a class="karte-quer" href="{n['datei']}">{bild(n['bild'])}<span><strong>Nächste Geschichte: {e(n['titel'])}</strong>{e(n['unter'])}.</span></a></div></div></section>''','buecherregal.html',['leser'],'seite-buch',f'<script type="application/ld+json">{ld}</script>')
seite('buecherregal.html','Geschichten zum Vorlesen','Sechs Vorlesegeschichten mit Thadeo, Mama und Bobo aus Genua und Pisa. Kostenlos lesen, in kurzen Kapiteln, mit Vorlesefunktion und Nachtlicht.',f'''
<section class="titel-himmel"><div class="container zwei"><div><h1>Geschichten, die euch mitnehmen</h1><p class="lead">Thadeo stellt kluge Fragen, Mama weiß fast alles, und Bobo ist immer dabei. Jede Geschichte spielt an einem Ort, den ihr wirklich besuchen könnt.</p></div>{bild('buecher','Thadeo steht vor einer Reihe bunter Bücher',lazy=False)}</div></section>
<section class="section"><div class="container"><div class="filter-zeile" role="group" aria-label="Wofür interessiert sich dein Kind?"><span>Mein Kind mag</span>{''.join(f'<button class="chip" data-mag="{k}" aria-pressed="false">{t}</button>' for k,t in (('tiere','Tiere'),('schiffe','Schiffe'),('fahrzeuge','Fahrzeuge'),('geschichte','Alte Zeiten'),('meer','Meer')))}</div><div class="regal">{''.join(f'<div data-m="{b["m"]}">{buchkarte(b)}</div>' for b in BUECHER)}</div></div></section>
<section class="section blau"><div class="container drei-tipps"><div><h2>So macht Vorlesen Spaß</h2></div><div><h3>Abends vor dem Ausflug</h3><p>Erst die Geschichte, dann der Ort. Am nächsten Tag kennt euer Kind den Turm schon.</p></div><div><h3>Kapitel für Kapitel</h3><p>Ein Kapitel dauert meist nur zwei bis vier Minuten. Das passt auch vor den Mittagsschlaf.</p></div><div><h3>Mit Nachtlicht</h3><p>Der dunkle Lesemodus ist sanft für müde Augen, und die Schrift könnt ihr größer stellen.</p></div></div></section>''',js=['leser'])
# ---------- Reiseziele
IN=dict(tiere='Tiere',schiffe='Schiffe',fahrzeuge='Fahrzeuge',geschichte='Alte Zeiten',meer='Meer',natur='Draußen toben',museum='Mitmachen')
ZT=dict(k='1 bis 2 Stunden',h='Halber Tag',g='Ganzer Tag')
def tipp(t): return f'''<article class="tipp" data-ab="{t['ab']}" data-drin="{int(t['drin'])}" data-m="{' '.join(t['m'])}"><h3>{e(t['t'])}</h3><p>{e(t['x'])}</p><p class="tipp-zeile"><span>Ab {t['ab']} {'Jahr' if t['ab']==1 else 'Jahren'}</span><span>{ZT[t['z']]}</span><span>{'Drinnen' if t['drin'] else 'Draußen'}</span></p>{f'<a href="{t["u"]}" rel="noopener" target="_blank">Zur offiziellen Seite</a>' if t['u'] else ''}</article>'''
def booking(z): return f'''<aside class="schlafen"><div><h2>Schlafen in {z['name']}</h2><p>Mit Kindern zählen kurze Wege, ein Kinderbett und Frühstück. Schaut, was zu euren Daten frei ist.</p></div><a class="btn btn--gold" data-booking="{z['name']}" href="https://www.booking.com/searchresults.de.html?ss={z['name']}" rel="nofollow noopener" target="_blank">Unterkünfte bei Booking.com ansehen</a></aside>'''
for z in ZIELE:
    er=[t for t in z['tipps'] if t['erlebt']]; no=[t for t in z['tipps'] if not t['erlebt']]; bs=[B[i] for i in z['buecher'] if B[i]['ort']==z['id']]
    nach=[(b if a==z['id'] else a,h) for a,b,h in WEGE if z['id'] in(a,b)]
    st=lambda h:('%g'%h).replace('.25',' ¼').replace('.5',' ½')
    seite(f"ziel-{z['id']}.html",f"{z['name']} mit Kindern",f"{z['name']} mit Kindern: was wir erlebt haben, kindgerechte Museen und Ausflüge mit Altersangabe, Tipps für Regen und Anreise.",f'''
<section class="titel-himmel"><div class="container zwei"><div><p class="ort-zeile"><a href="ziele.html">Alle Reiseziele</a></p><h1>{z['name']}</h1><p class="lead"><strong>{e(z['claim'])}.</strong> {e(z['text'])}</p><p class="knoepfe"><a class="btn btn--primary" href="reiseplaner.html?ziel={z['id']}">Reise hierher planen</a><a class="btn btn--hell" href="weltkarte.html#{z['id']}">Auf der Weltkarte</a></p></div>{bild(z['bild'],z['name']+' als kleine Spielzeugwelt',lazy=False)}</div></section>
<section class="section"><div class="container erlebt"><div class="polaroids">{''.join(f'<figure class="polaroid"><img src="assets/reisefotos/{f}" alt="{e(a)}" loading="lazy"><figcaption>{e(a)}</figcaption></figure>' for f,a in z['foto'])}</div><div><h2>Das haben wir erlebt</h2><p class="lead">{e(z['erlebt'])}</p><h3>Diese Orte kennen wir</h3><div class="tipps eng">{''.join(map(tipp,er))}</div></div></div></section>
<section class="section blau"><div class="container"><h2>Das könnt ihr noch erleben</h2><div class="filter-zeile" role="group" aria-label="Tipps filtern"><label>Alter deines Kindes <output>alle</output><input type="range" min="0" max="12" value="0" data-alter></label><button class="chip" data-regen aria-pressed="false">Nur für Regentage</button></div><div class="tipps" data-tippliste>{''.join(map(tipp,no))}</div><p class="leer" hidden>Dafür haben wir hier noch keinen Tipp. Stell das Alter höher oder nimm den Regenfilter heraus.</p><p class="klein">Öffnungszeiten, Preise und Altersregeln ändern sich. Bitte vor dem Ausflug auf der offiziellen Seite nachsehen.</p></div></section>
{f'<section class="section"><div class="container"><h2>Die Geschichte dazu</h2><div class="regal">{"".join(map(buchkarte,bs))}</div></div></section>' if bs else ''}
<section class="section"><div class="container"><h2>So kommt ihr hin</h2><div class="anreise">{''.join(f'<div><h3>{n}</h3><p>{e(z["anreise"][k])}</p></div>' for k,n in (('auto','Mit dem Auto'),('camper','Mit dem Camper'),('zug','Mit dem Zug'),('flug','Mit dem Flugzeug')))}</div>{'<p class="lead weiterweg">Gut zu verbinden mit '+', '.join(f'<a href="ziel-{i}.html">{Z[i]["name"]}</a> (etwa {st(h)} Std. Fahrt)' for i,h in nach)+'. Pausen kommen dazu.</p>' if nach else ''}{booking(z)}</div></section>''','ziele.html',['ziele'])
def zielkarte(z): return f'''<a class="zielkarte" href="ziel-{z['id']}.html">{bild(z['bild'])}<strong>{z['name']}</strong><span>{e(z['claim'])}</span></a>'''
seite('ziele.html','Reiseziele mit Kindern','Neun Reiseziele, an denen wir mit Kind selbst waren: Genua, Pisa, Paris, Rom, Venedig, Florenz, Hamburg, Sylt und Salzburg. Mit Tipps nach Alter und Wetter.',f'''
<section class="titel-himmel"><div class="container mitte"><h1>Hier waren wir selbst</h1><p class="lead">Neun Orte, an denen Thadeo schon stand. Zu jedem findet ihr, was wir erlebt haben, und was ihr mit Kindern noch entdecken könnt.</p></div></section><section class="section oben-weg"><div class="container zielgitter">{''.join(map(zielkarte,ZIELE))}</div></section>
<section class="section blau"><div class="container cta-zeile"><div><h2>Noch unentschlossen?</h2><p class="lead">Sagt dem Reiseplaner, wie alt euer Kind ist und was es liebt. Er schlägt ein Ziel, die Tage und die passende Geschichte vor.</p></div><a class="btn btn--primary" href="reiseplaner.html">Reise planen</a></div></section>''')
daten=dict(ziele=[{k:z[k] for k in('id','name','land','bild','claim','anreise','buecher','tipps')} for z in ZIELE],wege=WEGE,buecher=[dict(id=b['id'],datei=b['datei'],titel=b['titel'],unter=b['unter'],ort=b['ort'],bild=b['bild'],farbe=b['farbe'],m=b['m'].split(),min=b['min'],kap=[dict(t=k['t'],id=k['id'],min=min_(k['w'])) for k in b['kap']]) for b in BUECHER])
open('assets/reisedaten.js','w',encoding='utf-8').write('/* Automatisch aus werkzeug/daten.py erzeugt */\nwindow.REISE='+json.dumps(daten,ensure_ascii=False,separators=(',',':'))+';\n')
# ---------- Startseite
ETAPPEN=[('Zuhause','Mama packt den Camper','Ein Junge mit Strohhut, ein Teddy im Rucksack und eine ganze Welt vor der Tür. Scrollt los und lauft mit!',None,None),
('Sylt','Wo der Wind wohnt','Leuchtturm, Strandkorb und Sand in den Sandalen. Bei Sturm geht es ins Aquarium.','ziel-sylt.html','Sylt entdecken'),
('Paris','Ein Turm zum Hochgucken','Thadeo legt den Kopf in den Nacken. Und noch ein Stück weiter.','ziel-paris.html','Paris entdecken'),
('Genua','Bobo wird angeschnallt','Erst der Teddy, dann die Stadt: Mit dem roten Bus geht es an alten Palästen vorbei.','buch-genua-rote-route.html','Die Rote Route lesen'),
('Hafen von Genua','Ein Schiff mit einem Geheimnis','Es sieht aus, als kämen gleich Piraten. Was wirklich dahintersteckt, findet Thadeo heraus.','buch-genua-piratenschiff.html','Das Piratenschiff lesen'),
('Pisa','Der Turm, der nicht gerade stehen will','Warum fällt er nicht um? Eine Frage, die sich zum Glück beantworten lässt.','buch-pisa.html','Die Pisa-Geschichte lesen'),
('Irgendwo im Wald','Gute Nacht, große Welt','Das Feuer knistert, im Camper brennt Licht. Zeit für eine Geschichte.','ratgeber-herbstcamping.html','Camping im Herbst'),
('Wieder daheim','Und wohin geht ihr?','Einmal um die Welt, und zum Abendessen zurück. Jetzt seid ihr dran.','reiseplaner.html','Eure Reise planen')]
FOTOS=[('genua-piratenschiff-entdecken.jpg','Genua','genua'),('paris-eiffelturm.jpg','Paris','paris'),('venedig-gondeln.jpg','Venedig','venedig'),('hamburg-am-hafen.jpg','Hamburg','hamburg'),('rom-kolosseum.jpg','Rom','rom'),('sylt-aquarium.jpg','Sylt','sylt'),('salzburg-winter.jpg','Salzburg','salzburg')]
man={i['file']:i['alt'] for i in json.load(open('assets/reisefotos/manifest.json'))['images']}
seite('index.html','Kleine Füße, große Welt: Reisen mit Kindern und Geschichten dazu','Reisen mit Kindern planen und die passende Vorlesegeschichte dazu finden. Mit Reiseplaner nach Alter, echten Erlebnissen und Tipps für Familien.',f'''
<section class="welt" data-modell="assets/welt/welt.glb" aria-label="Eine Reise um die kleine Welt"><div class="welt-buehne"><div class="welt-himmel"></div><div class="welt-titel"><h1>Kleine Füße, <span>große Welt</span></h1></div><canvas aria-hidden="true"></canvas><img class="welt-ersatz" src="assets/bilder/duo.webp" alt="Mama und Thadeo winken">
<div class="etappen">{''.join(f'<div class="etappe{" an" if i==0 else ""}"{"" if i==0 else " inert"}><p class="etappe-ort">{o}</p><h2>{t}</h2><p>{x}</p>'+(f'<a class="btn btn--primary" href="{u}">{k}</a>' if u else '<p class="knoepfe"><a class="btn btn--primary" href="reiseplaner.html">Reise planen</a><a class="btn btn--hell" href="buecherregal.html">Geschichten lesen</a></p>')+'</div>' for i,(o,t,x,u,k) in enumerate(ETAPPEN))}</div>
<ol class="welt-punkte" aria-label="Stationen">{''.join(f'<li><a href="#" aria-current="{"true" if i==0 else "false"}"><span>{o}</span></a></li>' for i,(o,*_) in enumerate(ETAPPEN[:7]))}</ol><p class="welt-weiter" aria-hidden="true"><i></i>Scrollen und loslaufen</p></div></section>
<section class="section planer-start"><div class="container"><h2 class="gross">Drei Fragen, dann steht eure Reise</h2><form class="schnellplaner" action="reiseplaner.html"><fieldset><legend>Wie alt ist dein Kind?</legend><div class="alter-wahl">{''.join(f'<label><input type="radio" name="alter" value="{v}"{" checked" if v==4 else ""}><span>{t}</span></label>' for v,t in ((1,'0–1'),(2,'2–3'),(4,'4–5'),(6,'6–8'),(9,'9–12')))}</div></fieldset><fieldset><legend>Was liebt es gerade?</legend><div class="mag-wahl">{''.join(f'<label><input type="checkbox" name="mag" value="{k}"{" checked" if k=="schiffe" else ""}><span>{t}</span></label>' for k,t in IN.items())}</div></fieldset><fieldset><legend>Wie viele Tage habt ihr?</legend><div class="alter-wahl">{''.join(f'<label><input type="radio" name="tage" value="{v}"{" checked" if v==3 else ""}><span>{v}</span></label>' for v in (2,3,4,5,7))}</div></fieldset><button class="btn btn--primary btn--gross">Zeig uns unsere Reise</button></form></div></section>
<section class="section regal-start"><div class="container"><div class="kopfzeile"><h2 class="gross">Gleich eine Geschichte?</h2><a href="buecherregal.html">Alle Geschichten ansehen</a></div><div class="regal">{''.join(buchkarte(B[i]) for i in ('piraten','aquarium','pisa','rote'))}</div></div></section>
<section class="section fotos-start"><div class="container"><h2 class="gross">Alles wirklich erlebt</h2><p class="lead">Die Welt oben ist gebaut, diese Tage waren echt.</p></div><div class="fotostreifen" tabindex="0" role="region" aria-label="Fotos von unseren Reisen">{''.join(f'<a class="polaroid" href="ziel-{i}.html"><img src="assets/reisefotos/{f}" alt="{e(man[f])}" loading="lazy"><span>{o}</span></a>' for f,o,i in FOTOS)}</div></section>
<section class="section blau"><div class="container drei-wege"><a href="weltkarte.html">{bild('flug')}<strong>Dreht den Globus</strong><span>Alle Orte auf einer Weltkarte, die ihr anfassen könnt.</span></a><a href="ausmalbilder.html"><img src="assets/malen/hafen.webp" alt="" loading="lazy" class="blatt"><strong>Malt mit</strong><span>Sechs Ausmalbilder aus Thadeos Welt, gleich zum Ausdrucken.</span></a><a href="ratgeber.html">{bild('camper')}<strong>Gut zu wissen</strong><span>Praktisches für unterwegs, von Packliste bis Herbstcamping.</span></a></div></section>''',js=['welt'],klasse='seite-start')
# ---------- Planer, Globus, Malen
seite('reiseplaner.html','Reiseplaner für Familien','Plant eure Familienreise: Alter, Interessen und Tage eingeben und einen Tagesplan mit kindgerechten Ausflügen, Packliste und passender Vorlesegeschichte bekommen.',f'''
<section class="titel-himmel schmal"><div class="container mitte"><h1>Eure Reise, passend zum Kind</h1><p class="lead">Ihr sagt, wer mitkommt. Wir stellen Tage, Regenplan, Packliste und die richtige Geschichte zusammen.</p></div></section>
<div class="container planer"><form id="planer" autocomplete="off"><fieldset><legend>Wer kommt mit?</legend><label class="feld">Name des Kindes, wenn du magst<input name="name" maxlength="24" placeholder="Zum Beispiel Lena"></label><label class="feld">Alter <output id="alter-aus">4 Jahre</output><input type="range" name="alter" min="0" max="12" value="4"></label></fieldset>
<fieldset><legend>Was liebt dein Kind?</legend><div class="mag-wahl">{''.join(f'<label><input type="checkbox" name="mag" value="{k}"><span>{t}</span></label>' for k,t in IN.items())}</div></fieldset>
<fieldset><legend>Wann und wie lange?</legend><div class="mag-wahl">{''.join(f'<label><input type="radio" name="zeit" value="{k}"{" checked" if k=="sommer" else ""}><span>{t}</span></label>' for k,t in (('fruehling','Frühling'),('sommer','Sommer'),('herbst','Herbst'),('winter','Winter')))}</div><label class="feld">Dauer <output id="tage-aus">3 Tage</output><input type="range" name="tage" min="2" max="10" value="3"></label></fieldset>
<fieldset><legend>Wie seid ihr unterwegs?</legend><div class="mag-wahl">{''.join(f'<label><input type="radio" name="wie" value="{k}"{" checked" if k=="auto" else ""}><span>{t}</span></label>' for k,t in (('auto','Auto'),('camper','Camper'),('zug','Zug'),('flug','Flugzeug')))}</div></fieldset>
<fieldset><legend>Wohin?</legend><select name="ziel" aria-label="Reiseziel"><option value="">Schlagt uns etwas vor</option>{''.join(f'<option value="{z["id"]}">{z["name"]}</option>' for z in ZIELE)}</select></fieldset><p class="klein">Alles bleibt auf deinem Gerät. Wir speichern und senden nichts davon.</p></form><div id="ergebnis" aria-live="polite"><noscript>Der Reiseplaner braucht JavaScript. Unsere <a href="ziele.html">Reiseziele</a> könnt ihr auch so ansehen.</noscript></div></div>''',js=['reisedaten','planer'],klasse='seite-planer')
seite('weltkarte.html','Thadeos Weltkarte','Ein drehbarer 3D-Globus mit allen Orten, an denen Mama und Thadeo waren. Ort antippen und Geschichten und Tipps für Familien finden.',f'''
<section class="globus" data-welt="assets/welt/globus-welt.webp" data-europa="assets/welt/globus-europa.webp" data-symbole="assets/welt/symbole.glb"><canvas aria-label="Drehbarer Globus. Die Orte stehen auch als Liste daneben."></canvas><div class="globus-schilder" aria-hidden="true"></div>
<div class="globus-tafel"><h1>Thadeos Weltkarte</h1><p class="globus-hinweis">Dreht den Globus mit dem Finger oder der Maus und tippt einen Ort an. Das kleine Flugzeug kennt den Weg.</p><div class="globus-orte">{''.join(f'<button data-ziel="{z["id"]}" data-name="{z["name"]}" data-lon="{z["lon"]}" data-lat="{z["lat"]}" aria-pressed="false">{z["name"]}</button>' for z in ZIELE)}</div>{''.join(f'<article class="ziel-karte" data-fuer="{z["id"]}" hidden>{bild(z["bild"])}<h2>{z["name"]}</h2><p>{e(z["claim"])}.</p><p class="knoepfe"><a class="btn btn--primary" href="ziel-{z["id"]}.html">Ansehen</a>'+(f'<a class="btn btn--hell" href="{B[z["buecher"][0]]["datei"]}">Geschichte</a>' if z['buecher'] and B[z['buecher'][0]]['ort']==z['id'] else '')+'</p></article>' for z in ZIELE)}</div><div class="globus-zoom"><button data-zoom="+" aria-label="Näher heran">+</button><button data-zoom="-" aria-label="Weiter weg">−</button></div></section>''',js=['globus'],klasse='seite-globus')
MAL=[('hafen','Das Piratenschiff im Hafen','buch-genua-piratenschiff.html'),('aquarium','Im Aquarium von Genua','buch-genua-aquarium.html'),('pisa','Der schiefe Turm von Pisa','buch-pisa.html'),('sylt','Ein Tag auf der Insel','ziel-sylt.html'),('camper','Unterwegs mit dem Camper','ratgeber-herbstcamping.html'),('zug','Mit dem Zug durch die Berge','reisearten.html#zug')]
seite('ausmalbilder.html','Ausmalbilder zum Ausdrucken','Sechs kostenlose Ausmalbilder aus Thadeos Welt als PDF: Piratenschiff, Aquarium, schiefer Turm, Insel, Camper und Zug.',f'''
<section class="titel-himmel schmal"><div class="container mitte"><h1>Stifte raus!</h1><p class="lead">Sechs Bilder aus Thadeos Welt. Einfach herunterladen, ausdrucken und losmalen, ganz ohne Anmeldung.</p></div></section><section class="section oben-weg"><div class="container malgitter">{''.join(f'<article><a class="blatt" href="assets/malen/{n}.pdf" download><img src="assets/malen/{n}.webp" alt="Ausmalbild: {t}" loading="lazy"></a><h2>{t}</h2><p class="knoepfe"><a class="btn btn--primary" href="assets/malen/{n}.pdf" download>PDF herunterladen</a><a href="{u}">Mehr dazu</a></p></article>' for n,t,u in MAL)}</div></section>''')
# ---------- Uebrige Seiten aus inhalt/
def frag(n):
    t=open(f'inhalt/{n}.html',encoding='utf-8').read()
    # Werbeplaetze ohne echten Link erscheinen nicht auf der Seite, bleiben aber in inhalt/ vorbereitet
    t=re.sub(r'<div class="affiliate">(?:(?!</div>\s*(?:</div>|\n)).)*?href="#".*?</p>\s*</div>','',t,flags=re.S)
    return t
R=[('reisen','Traumreisen','Erzählte Traumreisen für Familien, filterbar nach Jahreszeit, Fahrzeug und Region.',['filter']),('reise-beispiel','Herbstzauber in der Toskana','Eine erzählte Traumreise mit dem Camper durch die herbstliche Toskana.',[]),('reisearten','Unterwegs mit Zug, Camper, Flugzeug und Auto','Tipps für jede Art zu reisen mit kleinen Kindern.',[]),('ratgeber','Ratgeber für Reisen mit Kindern','Praktisches für Familienreisen: Packliste, Herbstcamping und mehr.',[]),('ratgeber-herbstcamping','Herbstcamping mit Kindern','Tipps für warme Nächte, Regentage und die richtige Ausrüstung beim Herbstcamping mit Kindern.',[]),('videos','Videos','Kurze Videos aus Thadeos Welt.',[]),('shop','Shop','Bücher und Reisebegleiter von Kleine Füße, große Welt.',[]),('ueber-uns','Über uns','Wer hinter Kleine Füße, große Welt steckt.',[]),('impressum','Impressum','Impressum von Kleine Füße, große Welt.',[]),('datenschutz','Datenschutz','Datenschutzerklärung von Kleine Füße, große Welt.',[])]
for n,t,d,js in R: seite(n+'.html',t,d,frag(n),{'reise-beispiel':'reisen.html','ratgeber-herbstcamping':'ratgeber.html'}.get(n),js,'seite-alt')
open('assets/logo.svg','w').write(LOGO.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" '))
print('fertig:',len([f for f in os.listdir('.') if f.endswith('.html')]),'Seiten,',{b['id']:(b['w'],b['min'],len(b['kap'])) for b in BUECHER})
