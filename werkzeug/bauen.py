#!/usr/bin/env python3
"""Baut alle HTML-Seiten. Aufruf im Hauptordner: python3 werkzeug/bauen.py
Inhalte: werkzeug/daten.py (Ziele, Tipps, Buecher), inhalt/*.html (Texte), Buch-*.md (Geschichten)."""
import html,json,os,re,sys
W=os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.dirname(W)); sys.path.insert(0,W)
from daten import *
from embleme import EMBLEM,STEMPEL
LEBT={x[:-4] for x in os.listdir('assets/lebendig')} # Fotos mit Videoschleife, siehe werkzeug/lebendig.py
from fotos import fotos; fotos()
from momente import MOMENTE,SCHNITT,ERZAEHLT
from rezepte import REZEPTE
from kueste import karte as KUESTE
from reiseweg import wegkarte,autozug
e=html.escape; Z={z['id']:z for z in ZIELE}; B={b['id']:b for b in BUECHER}
NAV=[('reiseplaner.html','Reiseplaner'),('ziele.html','Reiseziele'),('buecherregal.html','Geschichten'),('weltkarte.html','Weltkarte'),('ausmalbilder.html','Ausmalen')]
MEHR=[('thadeos-welt.html','Thadeos Welt'),('camper.html','Camperabenteuer'),('rezepte.html','Camperküche'),('reisen.html','Traumreisen'),('reisearten.html','Unterwegs mit …'),('ratgeber.html','Ratgeber'),('videos.html','Videos'),('shop.html','Shop'),('ueber-uns.html','Über uns')]
LOGO='<svg viewBox="0 0 48 48"><rect width="48" height="48" rx="14" fill="#ffc83d"/><g fill="none" stroke="#143a57" stroke-width="2" stroke-linecap="round"><circle cx="24" cy="26" r="13"/><path d="M11 26h26M24 13q-11 13 0 26M24 13q11 13 0 26"/></g></svg>'
def foto(p,alt='',lage='',k='',lazy=True): return f'<img src="assets/{p}" alt="{e(alt)}"{f" class={k!r}" if k else ""}{f" style={chr(34)}object-position:{lage}{chr(34)}" if lage else ""}{" loading=lazy" if lazy else ""}>'
def zbild(z,alt='',lazy=True): return foto(z['bild'],alt,z['lage'],lazy=lazy)
def mini(b): return f'<span class="mini" style="--bf:{b["farbe"]}">{EMBLEM[b["id"]]}</span>'
def stempel(z): return f'<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="47"/>{STEMPEL[z["id"]]}</svg>'
def frage(i): return f'<details class="frage"><summary><small>Frage für kleine Füße</small>{e(FRAGEN[i][0])}</summary><p>{e(FRAGEN[i][1])}</p></details>'
def pass_(): return f'<div class="reisepass"><div class="pass-kopf"><h2>Euer Stempelpass</h2><p>Auf jeder Reiseziel-Seite könnt ihr einen Stempel abholen. <b data-stempelzahl>0 von {len(ZIELE)}</b> habt ihr schon.</p></div><div class="pass-seiten">'+''.join(f'<a class="stempelfeld" data-stempel="{z["id"]}" href="ziel-{z["id"]}.html#stempel">{stempel(z)}<span>{z["name"]}</span></a>' for z in ZIELE)+'</div></div>'
# Auf der Startseite steht alles untereinander, das Menue springt dort nur zum passenden Abschnitt
NAV_START=[('#ziele','Reiseziele'),('#planen','Reise planen'),('#geschichten','Geschichten'),('#kinder','Für Kinder'),('#ausmalen','Ausmalen'),('#fotos','Fotos')]
ORT_=lambda i:Z[i]['name'] if i in Z else 'Krakau'
KLAPP_Z=sorted([(z['name'],f"ziel-{z['id']}.html") for z in ZIELE if len(z['name'])<10 and 'nach' not in z],key=lambda x:x[0]!='Krakau') # laengere Namen passen nicht auf die Klapptafel
KLAPP=f'<a class="klapp" href="ziel-krakau.html" aria-label="Kommt mit nach Krakau" data-ziele="{e(json.dumps(KLAPP_Z,ensure_ascii=False))}"><b aria-hidden="true">Kommt mit nach</b><span aria-hidden="true">'+''.join(f'<i>{c}</i>' for c in 'KRAKAU'.ljust(max(len(n) for n,_ in KLAPP_Z)).replace(' ','\u00a0'))+'</span></a>'
# Laufband: zweimal derselbe Text, damit es ohne Sprung weiterlaeuft. Reine Zierde, steht deshalb nicht im Vorlesetext
def band(L,sek,k=''): return f'<div class="laufband {k}" style="--lauf:{sek}s" aria-hidden="true"><p>'+''.join(f'<span>{e(x)}</span>' for x in L)*2+'</p></div>'
from besucht import BESUCHT
BAND_ORTE=sorted({x[0] for x in BESUCHT if all(ord(c)<256 or c in 'Łł' for c in x[0])}|{z['name'] for z in ZIELE},key=lambda n:n.translate(str.maketrans('ŁÄÖÜ','LAOU')))
def seite(datei,titel,desc,main,aktiv=None,js=(),klasse='',kopf=''):
    haupt=NAV_START if datei=='index.html' else NAV
    mehr=[('weltkarte.html','Weltkarte')]+MEHR if datei=='index.html' else MEHR
    aktiv=aktiv or datei; li=lambda L:''.join(f'<li><a href="{h}"{" aria-current=page" if h==aktiv else ""}>{t}</a></li>' for h,t in L)
    t=titel if datei=='index.html' else f'{titel} | Kleine Füße, große Welt'
    out=f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><!-- Testfassung: vor der echten Veroeffentlichung entfernen -->
<title>{e(t)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#bfe6f8">
<meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website">
<link rel="icon" href="assets/logo.svg" type="image/svg+xml">
<link rel="preload" href="assets/schrift/caprasimo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/styles.css">{kopf}
</head>
<body class="{klasse}">
<a class="skip-link" href="#main">Zum Inhalt springen</a>
<header class="kopf"><div class="kopf-in">
<a class="marke" href="index.html"><img src="assets/schriftzug-lang.svg" width="300" height="28" alt="Kleine Füße, große Welt"></a>
<button class="menue-knopf" aria-expanded="false" aria-controls="menue"><span></span>Menü</button>
<nav id="menue" aria-label="Hauptmenü"><ul>{li(haupt)}<li class="mehr"><button aria-expanded="false" aria-controls="mehr">Mehr</button><ul id="mehr">{li(mehr)}</ul></li></ul></nav>
</div></header>
<main id="main">
{main}
</main>
<footer class="fuss"><p class="fuss-karte"><img src="assets/schriftzug-hell.svg" width="860" height="464" alt="Kleine Füße, große Welt" loading="lazy"></p>{KLAPP}{band(BAND_ORTE,140)}<div class="container fuss-in">
<div><p>Mama, Thadeo und Bobo entdecken die Welt. Ihr könnt mitkommen.</p></div>
<nav aria-label="Seiten"><h2>Entdecken</h2><ul>{li(NAV)}</ul></nav><nav aria-label="Weitere Seiten"><h2>Mehr</h2><ul>{li(MEHR)}</ul></nav>
<div><h2>Rechtliches</h2><ul><li><a href="impressum.html">Impressum</a></li><li><a href="datenschutz.html">Datenschutz</a></li></ul><p class="klein">Links mit * sind Werbung. Bucht ihr darüber, bekommen wir eine kleine Provision. Für euch bleibt der Preis gleich.</p></div>
</div></footer>
<script src="assets/partner.js"></script><script src="assets/main.js"></script><script src="assets/schrift.js"></script><script src="assets/zaehler.js" defer></script>{''.join(f'<script {"type=module " if j in("film","globus","welt","kinderwelt") else ""}src="assets/{j}.js"></script>' for j in js)}
</body>
</html>
'''
    out=re.sub(r'<img src="assets/reisefotos/([\w-]+)\.jpg"',lambda m:m[0]+(f' data-lebt="assets/lebendig/{m[1]}.mp4"' if m[1] in LEBT else ''),out)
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
BUCHCOVER={"genua-aquarium", "genua-auswanderermuseum", "genua-blaue-route", "genua-piratenschiff", "genua-rote-route", "pisa"}
def buchkarte(b,gross=False):
    slug=b['datei'].removeprefix('buch-').removesuffix('.html')
    if slug in BUCHCOVER:
        deckel=f'<span class="buch-deckel buch-deckel--bild"><img src="assets/buchcover/{slug}.webp" alt="Buchcover: {e(b["titel"])}" width="900" height="1200" loading="lazy" decoding="async"></span>'
    else:
        deckel=f'''<span class="buch-deckel"><span class="buch-titel">{e(b['titel']).replace('Auswanderermuseum','Auswanderer&shy;museum')}</span>{EMBLEM[b['id']]}<span class="buch-reihe">Thadeo &amp; Bobo</span></span>'''
    return f'''<a class="buch" href="{b['datei']}" style="--bf:{b['farbe']}"><span class="buch-koerper">{deckel}</span><span class="buch-info"><strong>{e(b['titel']).replace('Auswanderermuseum','Auswanderer&shy;museum')}</strong><span>{e(b['unter'])}</span><span class="zeit">{b['min']} Min. Vorlesen · {Z[b['ort']]['name']}</span></span></a>'''
for i,b in enumerate(BUECHER):
    n=BUECHER[(i+1)%len(BUECHER)]; z=Z[b['ort']]; body=''
    for k in b['kap']: body+=f'<section class="kapitel" id="{k["id"]}"><h2>{inline(k["t"])}</h2><p class="kap-zeit">{min_(k["w"])} Min.</p>'+''.join(f'<p>{inline(x)}</p>' if a=='p' else f'<aside class="factbox">{inline(x)}</aside>' for a,x in k['p'])+'</section>'
    ld=json.dumps({"@context":"https://schema.org","@type":"Book","name":b['titel'],"inLanguage":"de","isPartOf":"Thadeo & Bobo entdecken die Welt","about":z['name']},ensure_ascii=False)
    seite(b['datei'],b['titel'],f"{b['unter']}: eine Vorlesegeschichte mit Thadeo, Mama und Bobo aus {z['name']}. {b['min']} Minuten zum Vorlesen, in Kapiteln.",f'''
<section class="buch-kopf" style="--bf:{b['farbe']}"><div class="container buch-kopf-in"><div><p class="ort-zeile"><a href="ziel-{z['id']}.html">{z['name']}, {z['land']}</a></p><h1>{e(b['titel'])}</h1><p class="lead">{e(b['unter'])}. {b['min']} Minuten zum Vorlesen, aufgeteilt in {len(b['kap'])} kurze Kapitel.</p><p><a class="btn btn--primary" href="#{b['kap'][0]['id']}">Geschichte anfangen</a></p></div><span class="emblem">{EMBLEM[b['id']]}</span></div></section>
<div class="leser" data-buch="{b['id']}"><div class="leser-leiste" role="toolbar" aria-label="Lesen einstellen"><button data-tu="vorlesen" aria-pressed="false">Vorlesen lassen</button><button data-tu="kleiner" aria-label="Schrift kleiner">A−</button><button data-tu="groesser" aria-label="Schrift größer">A+</button><button data-tu="nacht" aria-pressed="false">Nachtlicht</button><details class="kapitel-wahl"><summary>Kapitel</summary><ol>{''.join(f'<li><a href="#{k["id"]}">{inline(k["t"])}</a> <span>{min_(k["w"])} Min.</span></li>' for k in b['kap'])}</ol></details><div class="leser-balken"><i></i></div></div>
<article class="text">{body}<p class="ende">Ende</p></article></div>
<section class="section weiter"><div class="container"><h2>Und jetzt?</h2><div class="weiter-in"><a class="karte-quer" href="ziel-{z['id']}.html">{zbild(z)}<span><strong>{z['name']} selbst erleben</strong>Was wir dort gemacht haben und was ihr mit Kindern noch entdecken könnt.</span></a><a class="karte-quer" href="{n['datei']}">{mini(n)}<span><strong>Nächste Geschichte: {e(n['titel'])}</strong>{e(n['unter'])}.</span></a></div></div></section>''','buecherregal.html',['leser'],'seite-buch',f'<script type="application/ld+json">{ld}</script>')
seite('buecherregal.html','Geschichten zum Vorlesen','Sechs Vorlesegeschichten mit Thadeo, Mama und Bobo aus Genua und Pisa. Kostenlos lesen, in kurzen Kapiteln, mit Vorlesefunktion und Nachtlicht.',f'''
<section class="titel-himmel"><div class="container zwei"><div><h1>Geschichten, die euch mitnehmen</h1><p class="lead">Thadeo stellt kluge Fragen, Mama weiß fast alles, und Bobo ist immer dabei. Jede Geschichte spielt an einem Ort, den ihr wirklich besuchen könnt.</p></div>{foto('reisefotos/genua-bustour-bobo-angeschnallt.jpg','Thadeo hat Bobo im Bus angeschnallt','50% 40%',lazy=False)}</div></section>
<section class="section"><div class="container"><div class="filter-zeile" role="group" aria-label="Wofür interessiert sich dein Kind?"><span>Mein Kind mag</span>{''.join(f'<button class="chip" data-mag="{k}" aria-pressed="false">{t}</button>' for k,t in (('tiere','Tiere'),('schiffe','Schiffe'),('fahrzeuge','Fahrzeuge'),('geschichte','Alte Zeiten'),('meer','Meer')))}</div><div class="regal">{''.join(f'<div data-m="{b["m"]}">{buchkarte(b)}</div>' for b in BUECHER)}</div></div></section>
<section class="section oben-weg" id="krimi"><div class="container cta-zeile bald"><div><h2>Bald ermittelt Thadeo</h2><p class="lead">Thadeo sitzt unterwegs am Fenster, setzt seinen kleinen Hut auf, und schon beginnt in seinem Kopf ein Fall. Wir denken uns gerade solche Krimi-Rätsel für Kinder aus, zum Vorlesen und Mitraten. Auf die Idee sind wir an der Nordsee gekommen.</p></div><a class="btn btn--gold" href="ziel-carolinensiel.html#krimi">Wie es dazu kam</a></div></section>
<section class="section blau"><div class="container drei-tipps"><div><h2>So macht Vorlesen Spaß</h2></div><div><h3>Abends vor dem Ausflug</h3><p>Erst die Geschichte, dann der Ort. Am nächsten Tag kennt euer Kind den Turm schon.</p></div><div><h3>Kapitel für Kapitel</h3><p>Ein Kapitel dauert meist nur zwei bis vier Minuten. Das passt auch vor den Mittagsschlaf.</p></div><div><h3>Mit Nachtlicht</h3><p>Der dunkle Lesemodus ist sanft für müde Augen, und die Schrift könnt ihr größer stellen.</p></div></div></section>''',js=['leser'])
# ---------- Thadeos Welt: vom Foto zur bunten Zeichnung, eine Seite je Stadt
from welt import WELT
WL=lambda i:f'<a class="btn btn--hell" href="{WD(i)}">Als Zeichnung ansehen</a>' if any(c['id']==i for c in WELT) else ''
WD=lambda i:'krakau.html' if i=='krakau' else f'welt-{i}.html'
FRAGEN['krakau']=('Warum hört der Trompeter mitten im Lied auf?','Zu jeder vollen Stunde spielt oben im Turm der Marienkirche eine Trompete. Eine alte Sage erzählt: Ein Wächter warnte die Stadt so vor Feinden, bis ihn ein Pfeil traf. Darum bricht die Melodie bis heute plötzlich ab.')
for n,c in enumerate(WELT):
    S=c['szenen'];w=WELT[(n+1)%len(WELT)];T=[(S[0]['titel'],S[0]['text'],''),('… und die Welt wird gezeichnet','Strich für Strich, erst einmal nur in Schwarz und Weiß.',''),(f"Willkommen in Thadeos {c['name']}",'Die Farbe läuft hinein, und ab jetzt bleibt alles gezeichnet.',frage(c['id']))]+[(s['titel'],s['text']+(f' <small>Vorlage: {s["quelle"]}</small>' if s.get('quelle') else ''),'') for s in S[1:]]
    kn='<div class="knoepfe">'+(f'<a class="btn" href="ziel-{c["id"]}.html">{e(c["name"])} wirklich besuchen</a>' if c['id'] in Z else '')+f'<a class="btn btn--hell" href="{WD(w["id"])}">Weiter nach {w["name"]}</a></div>';T[-1]=(T[-1][0],T[-1][1],T[-1][2]+kn)
    D=json.dumps([dict(id=s['id'],m=s['mitte'],foto=int(bool(s.get('foto')))) for s in S],separators=(',',':'))
    seite(WD(c['id']),f"Thadeos {c['name']}",f"Ein Foto aus {c['name']} wird zur Zeichnung und bekommt dann Farbe.",f'<section class="krk" style="height:{(len(T)-1)*70+100}vh" data-szenen="{e(D)}"><div class="krk-buehne"><img class="krk-ersatz" src="assets/welt/{S[0]["id"]}-{"foto"}.webp" alt="{e(S[0]["text"])}"><canvas aria-hidden="true"></canvas>'+''.join(f'<div class="krk-text"><h{1 if i==0 else 2}>{a}</h{1 if i==0 else 2}><p>{b_}</p>{x}</div>' for i,(a,b_,x) in enumerate(T))+'</div></section>','krakau.html',['welt'],'seite-globus')
seite('thadeos-welt.html','Thadeos Welt','Alle Orte, an denen wir waren, als bunte Zeichnung.','<section class="titel-himmel"><div class="container"><h1>Thadeos Welt</h1><p class="lead">Sucht euch eine Stadt aus. Aus dem Foto wird eine Zeichnung, und ihr seid mittendrin.</p></div></section><section class="section oben-weg"><div class="container zielgitter">'+''.join(f'<a class="zielkarte weltkarte-bild" href="{WD(c["id"])}"><figure><img src="assets/welt/{c["szenen"][0]["id"]}-foto.webp" alt="" loading="lazy" style="object-position:{c["szenen"][0]["mitte"][0]*100:g}% {c["szenen"][0]["mitte"][1]*100:g}%"><img src="assets/welt/{c["szenen"][0]["id"]}-bunt.webp" alt="" loading="lazy" style="object-position:{c["szenen"][0]["mitte"][0]*100:g}% {c["szenen"][0]["mitte"][1]*100:g}%"></figure><strong>{c["name"]}</strong></a>' for c in WELT)+'</div></section>')

# ---------- Reiseziele
def pins():
    try: from PIL import Image,ImageOps
    except ImportError: return
    os.makedirs('assets/pins',exist_ok=True)
    for z in ZIELE:
        im=ImageOps.exif_transpose(Image.open('assets/'+z['bild'])).convert('RGB'); s=min(im.size); x,y=(float(v.strip('%'))/100 for v in z['lage'].split()); l=int((im.width-s)*x); o=int((im.height-s)*y)
        im.crop((l,o,l+s,o+s)).resize((132,132),Image.LANCZOS).save(f"assets/pins/{z['id']}.webp",quality=82)
pins()
IN=dict(tiere='Tiere',schiffe='Schiffe',fahrzeuge='Fahrzeuge',geschichte='Alte Zeiten',meer='Meer',natur='Draußen toben',museum='Mitmachen')
ZT=dict(k='1 bis 2 Stunden',h='Halber Tag',g='Ganzer Tag')
def tipp(t): return f'''<article class="tipp" data-ab="{t['ab']}" data-drin="{int(t['drin'])}" data-m="{' '.join(t['m'])}"><h3>{e(t['t'])}</h3><p>{e(t['x'])}</p><p class="tipp-zeile"><span>Ab {t['ab']} {'Jahr' if t['ab']==1 else 'Jahren'}</span><span>{ZT[t['z']]}</span><span>{'Drinnen' if t['drin'] else 'Draußen'}</span></p>{f'<a href="{t["u"]}" rel="noopener" target="_blank">Zur offiziellen Seite</a>' if t['u'] else ''}</article>'''
def booking(z):
  o=z.get('schlaf',z['name'])
  return f'''<aside class="schlafen"><div><h2>Schlafen in {o}</h2><p>Mit Kindern zählen kurze Wege, ein Kinderbett und Frühstück. Schaut, was zu euren Daten frei ist.</p></div><a class="btn btn--gold" data-booking="{o}" href="https://www.booking.com/searchresults.de.html?ss={o}" rel="nofollow noopener" target="_blank">Unterkünfte bei Booking.com ansehen</a></aside>'''
ALT={i['file']:i['alt'] for i in json.load(open('assets/reisefotos/manifest.json'))['images']}
HOER='<span class="hoer" aria-hidden="true"><svg viewBox="0 0 24 24"><path class="los" d="M8 5.500v13l11-6.500z"/><path class="an" d="M8 6v12M15.500 6v12"/></svg></span>'
def ton_(i,n): return f' data-ton="assets/stimmen/{i}-moment-{n}.mp3"' if os.path.exists(f'assets/stimmen/{i}-moment-{n}.mp3') else ''
def bilderbuch(i):
    fig=lambda n,f,t,x:f'<figure class="moment"><button class="moment-bild" type="button" aria-pressed="false" aria-label="Vorlesen: {e(t)}"{ton_(i,n)}><img src="assets/reisefotos/{f}" alt="{e(ALT[f])}" loading="lazy"{f' style="aspect-ratio:{SCHNITT[f][0]};object-fit:cover;object-position:{SCHNITT[f][1]}"' if f in SCHNITT else ''}>{HOER}</button><figcaption><h3>{e(t)}</h3><p>{e(x)}</p></figcaption></figure>'
    G=[[None,None,[]]];n=0
    for m in MOMENTE[i]:
        if isinstance(m,str): k,t=m[3:].split('|');G.append([k,t,[]])
        else: n+=1;G[-1][2].append(fig(n,*m))
    buch=lambda F:f'<div class="bilderbuch" data-n="{len(F)}">{"".join(F)}</div>'
    return '<p class="bilderbuch-tipp">Tippt ein Bild an, dann wird die Geschichte dazu vorgelesen.</p>'+''.join(buch(F) if not k else f'<section class="etappe" id="{k}"><h3>{e(t)}</h3>{buch(F)}</section>' for k,t,F in G if F)
def erzaehlt(i,vor=False):
    def st(q):
        l,b=q.get('l'),q.get('bild');txt='<div class="erzaehltes">'+''.join(f'<p>{e(p)}</p>' for p in q['P'])+(f'<p><a class="btn btn--hell" href="{l[0]}">{e(l[1])}</a></p>' if l else '')+'</div>'
        if b=='wegkarte': txt=f'<div class="mit-karte">{txt}{wegkarte("ziel-"+i+".html")}</div>'
        return (autozug() if b=='autozug' else '')+f'<section class="etappe" id="{q["k"]}"><h3>{e(q["t"])}</h3>{txt}</section>'
    return ''.join(st(q) for q in ERZAEHLT.get(i,[]) if q.get('vor',False)==vor)
for z in ZIELE:
    er=[t for t in z['tipps'] if t['erlebt']]; no=[t for t in z['tipps'] if not t['erlebt']]; bs=[B[i] for i in z['buecher'] if B[i]['ort']==z['id']]
    nach=[(b if a==z['id'] else a,h) for a,b,h in WEGE if z['id'] in(a,b)]
    fs=[x for x in z['foto'] if 'reisefotos/'+x[0]!=z['bild']] or z['foto']
    erl=f'''<section class="section"><div class="container{" erlebt" if fs else ""}">{"<div class=polaroids>" if fs else ""}{''.join(f'<figure class="polaroid"><img src="assets/reisefotos/{f}" alt="{e(a)}" loading="lazy"><figcaption>{e(a)}</figcaption></figure>' for f,a in fs)}{"</div>" if fs else ""}<div><h2>Das haben wir erlebt</h2><p class="lead">{e(z['erlebt'])}</p>{'<h3>Diese Orte kennen wir</h3><div class="tipps eng">'+''.join(map(tipp,er))+'</div>' if er else ''}</div></div></section>''' if z['erlebt'] else ''
    if z['id'] in MOMENTE: erl=f'<section class="section"><div class="container"><h2>Das haben wir erlebt</h2><p class="lead">{e(z["erlebt"])}</p>{KUESTE() if z["id"]=="ostsee" else ""}{erzaehlt(z["id"],True)}{bilderbuch(z["id"])}{erzaehlt(z["id"])}'+('<h3 class="orte-titel">Diese Orte kennen wir</h3><div class="tipps">'+''.join(map(tipp,er))+'</div>' if er else '')+'</div></section>'
    st=lambda h:('%g'%h).replace('.25',' ¼').replace('.5',' ½').replace('0.75','¾').replace('.75',' ¾')
    seite(f"ziel-{z['id']}.html",f"{z['name']} mit Kindern",f"{z['name']} mit Kindern: was wir erlebt haben, kindgerechte Museen und Ausflüge mit Altersangabe, Tipps für Regen und Anreise.",f'''
<section class="titel-himmel"><div class="container zwei"><div><p class="ort-zeile"><a href="ziele.html">Alle Reiseziele</a></p><h1>{z['name']}</h1><p class="lead"><strong>{e(z['claim'])}.</strong> {e(z['text'])}</p><p class="knoepfe"><a class="btn btn--primary" href="reiseplaner.html?ziel={z['id']}">Reise hierher planen</a><a class="btn btn--hell" href="weltkarte.html#{z['id']}">Auf der Weltkarte</a>{WL(z['id'])}</p></div>{zbild(z,z['foto'][0][1] if z['foto'] else z['name']+' auf der Karte',False)}</div></section>
{erl}
<section class="kinder" id="stempel"><div class="container kinder-in"><div>{frage(z['id'])}</div><div class="stempel-holen"><button class="stempelfeld" data-stempel="{z['id']}" data-holen aria-pressed="false">{stempel(z)}<span>{z['name']}</span></button><p><b data-stempeltext>Tippt auf den Stempel!</b><a href="ausmalbilder.html#pass">Zum Stempelpass</a></p></div></div></section>
<section class="section blau"><div class="container"><h2>{'Das könnt ihr noch erleben' if z['erlebt'] else 'Das könnt ihr hier erleben'}</h2><div class="filter-zeile" role="group" aria-label="Tipps filtern"><label>Alter deines Kindes <output>alle</output><input type="range" min="0" max="12" value="0" data-alter></label><button class="chip" data-regen aria-pressed="false">Nur für Regentage</button></div><div class="tipps" data-tippliste>{''.join(map(tipp,no))}</div><p class="leer" hidden>Dafür haben wir hier noch keinen Tipp. Stell das Alter höher oder nimm den Regenfilter heraus.</p><p class="klein">Öffnungszeiten, Preise und Altersregeln ändern sich. Bitte vor dem Ausflug auf der offiziellen Seite nachsehen.</p></div></section>
{f'<section class="section"><div class="container"><h2>Die Geschichte dazu</h2><div class="regal">{"".join(map(buchkarte,bs))}</div></div></section>' if bs else ''}
<section class="section"><div class="container"><h2>So kommt ihr hin</h2><div class="anreise">{''.join(f'<div><h3>{n}</h3><p>{e(z["anreise"][k])}</p></div>' for k,n in (('auto','Mit dem Auto'),('camper','Mit dem Camper'),('zug','Mit dem Zug'),('flug','Mit dem Flugzeug')))}</div>{'<p class="lead weiterweg">Gut zu verbinden mit '+', '.join(f'<a href="ziel-{i}.html">{Z[i]["name"]}</a> (etwa {st(h)} Std. Fahrt)' for i,h in nach)+'. Pausen kommen dazu.</p>' if nach else ''}{booking(z)}</div></section>''','ziele.html',['ziele']+(['erzaehl'] if z['id'] in MOMENTE else []))
def zielkarte(z): return f'''<a class="zielkarte" href="ziel-{z['id']}.html">{f'<figure>{zbild(z)}</figure>'}<strong>{z['name']}</strong><span>{e(z['claim'])}</span></a>'''
seite('ziele.html','Reiseziele mit Kindern',f"{len(ZIELE)} Reiseziele für Familien: {', '.join(z['name'] for z in ZIELE[:-1])} und {ZIELE[-1]['name']}. Mit Tipps nach Alter und Wetter.",f'''
<section class="titel-himmel"><div class="container mitte"><h1>Orte, die bleiben</h1><p class="lead">Zu jedem Ort findet ihr zwei Dinge sauber getrennt: was wir selbst erlebt haben, und was ihr mit Kindern noch entdecken könnt.</p></div></section><section class="section oben-weg"><div class="container zielgitter">{''.join(map(zielkarte,ZIELE))}</div></section>
<section class="section blau"><div class="container cta-zeile"><div><h2>Noch unentschlossen?</h2><p class="lead">Sagt dem Reiseplaner, wie alt euer Kind ist und was es liebt. Er schlägt ein Ziel, die Tage und die passende Geschichte vor.</p></div><a class="btn btn--primary" href="reiseplaner.html">Reise planen</a></div></section>''')
daten=dict(ziele=[{k:z[k] for k in('id','name','land','bild','lage','claim','anreise','buecher','tipps','nach') if k in z} for z in ZIELE],wege=WEGE,buecher=[dict(id=b['id'],datei=b['datei'],titel=b['titel'],unter=b['unter'],ort=b['ort'],emblem=EMBLEM[b['id']],farbe=b['farbe'],m=b['m'].split(),min=b['min'],kap=[dict(t=k['t'],id=k['id'],min=min_(k['w'])) for k in b['kap']]) for b in BUECHER])
open('assets/reisedaten.js','w',encoding='utf-8').write('/* Automatisch aus werkzeug/daten.py erzeugt */\nwindow.REISE='+json.dumps(daten,ensure_ascii=False,separators=(',',':'))+';\n')
# ---------- Camper
seite('camper.html','Camperabenteuer','Von der Messe in den eigenen Urlaub auf Rädern: Mama und Thadeo sehen sich Camper an, holen einen in Gorzów ab, kochen in der Schiebetür und wachen am See auf.',f'''
<section class="titel-himmel"><div class="container zwei"><div><h1>Unser Haus hat Räder</h1><p class="lead">Ein Camper ist Küche, Schlafzimmer und Aussichtsturm in einem. Wir haben uns viele angeschaut, und dann ging es los.</p><p class="knoepfe"><a class="btn btn--primary" href="reiseplaner.html">Camperreise planen</a><a class="btn btn--hell" href="ratgeber-herbstcamping.html">Tipps für den Herbst</a></p></div>{foto('reisefotos/gorzow-camper-abholen.jpg',ALT['gorzow-camper-abholen.jpg'],'50% 60%',lazy=False)}</div></section>
<section class="section"><div class="container"><h2>Von der Messe auf die Straße</h2><p class="lead">Auf den großen Messen kann man in jeden Camper hineinklettern, in alle Schränke gucken und im Bett probeliegen. Abgeholt haben wir unseren dann in Polen.</p>{bilderbuch('camper')}</div></section>
<section class="section blau"><div class="container zwei-gleich"><div class="wiese">{foto('reisefotos/loewenzahnwiese.jpg',ALT['loewenzahnwiese.jpg'],'50% 60%')}</div><div><h2>Das Beste liegt am Weg</h2><p class="lead">Mit dem Camper hält man einfach an, wo es schön ist. Zum Beispiel an einer Wiese voller Löwenzahn.</p><details class="frage"><summary><small>Frage für kleine Füße</small>Warum wird aus Löwenzahn eine Pusteblume?</summary><p>Wenn die gelbe Blüte fertig ist, macht sie zu. Danach öffnet sie sich noch einmal, und jeder Samen hat einen kleinen Fallschirm. So reist er mit dem Wind weiter, ganz ohne Camper.</p></details></div></div></section>
<section class="section"><div class="container wegweiser"><div><h2>Thadeo kocht mit</h2><p class="lead">Gurkenquark mit Crackern ist sein Lieblingsessen im Camper. Es braucht keinen Herd, nur ein Tablett und jemanden, der kräftig ziehen kann. Und wenn wir mehr Zeit haben, rollen wir Sushi.</p><p class="knoepfe"><a class="btn btn--gold" href="rezepte.html">Zum Gurkenquark</a><a class="btn btn--hell" href="rezepte.html#sushi">Zum Sushi</a></p></div><a href="rezepte.html" tabindex="-1" aria-hidden="true">{foto('reisefotos/rezept-thadeo-zieht.jpg','','50% 40%')}</a></div></section>
<section class="section"><div class="container drei-tipps"><div><h2>Vor dem Losfahren</h2></div><div><h3>Eine Nacht zur Probe</h3><p>Schlaft zuerst einmal ganz in der Nähe von zu Hause im Camper. Dann merkt ihr, was noch fehlt.</p></div><div><h3>Jeder hat sein Fach</h3><p>Ein eigenes Fach für jedes Kind, und nichts liegt beim Fahren lose herum. Auch Bobo hat seinen Platz.</p></div><div><h3>Kürzer fahren, öfter halten</h3><p>Plant lieber zwei kurze Etappen als eine lange. Ein Spielplatz am Weg rettet fast jeden Tag.</p></div></div></section>''','camper.html',['erzaehl'])
# ---------- Startseite
from besucht import BESUCHT
def rez_ld(r): return '\n<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':'Recipe','name':f"{r['name']} {r['unter'][0].lower()+r['unter'][1:]}",'description':r['text'],'image':'assets/reisefotos/'+r['bild'],'totalTime':f"PT{r['minuten']}M",'recipeYield':r['menge'][4:],'recipeIngredient':[f'{a} {b}' for a,b in r['zutaten']],'recipeInstructions':[{'@type':'HowToStep','name':t,'text':x} for _,t,x in r['schritte']]},ensure_ascii=False)+'</script>'
def rezept(r,n):
    h='h1' if n==0 else 'h2';u='h2' if n==0 else 'h3';ander=[x for x in REZEPTE if x is not r]
    bild=lambda f,t:f'<img src="assets/rezept/{f}" alt="Zeichnung: {e(t)}" width="600" height="600" loading="lazy">' if f.endswith('.svg') else f'<img src="assets/reisefotos/{f}" alt="{e(ALT[f])}" loading="lazy">'
    return f'''
<section class="{'titel-himmel' if n==0 else 'section rezept-zwei'}" id="{r['id']}"><div class="container rezept-kopf"><div><{h}>{r['name']}</{h}><p class="lead"><strong>{r['unter']}.</strong> {e(r['text'])}</p><p class="tipp-zeile"><span>{r['zeit']}</span><span>{r['menge']}</span><span>{r['herd']}</span></p>{''.join(f'<p class="knoepfe"><a class="btn btn--hell" href="#{x["id"]}">Oder lieber {x["name"]}?</a></p>' for x in ander) if n==0 else ''}<{u}>{r['titel']}</{u}><ul class="zutaten">{''.join(f'<li><label><input type="checkbox"><b>{a}</b><span>{b}</span></label></li>' for a,b in r['zutaten'])}</ul></div>{foto('reisefotos/'+r['bild'],ALT[r['bild']],r['lage'],lazy=n>0)}</div></section>
<section class="section"><div class="container"><{u}{'' if n==0 else ' class="orte-titel"'}>So wird es gemacht</{u}><p class="bilderbuch-tipp">Tippt ein Bild an, dann wird der Schritt vorgelesen. So bleiben die Hände frei.</p><div class="bilderbuch zubereitung">{''.join(f'<figure class="moment"><button class="moment-bild" type="button" aria-pressed="false" aria-label="Vorlesen: {e(t)}"{ton_("rezept-"+r["id"],k)}>{bild(f,t)}{HOER}</button><figcaption><h3>{e(t)}</h3><p>{e(x)}</p></figcaption></figure>' for k,(f,t,x) in enumerate(r['schritte'],1))}</div></div></section>
<section class="section blau"><div class="container drei-tipps"><div><h2>{'Kleine Küchentricks' if n==0 else 'Tricks fürs Rollen'}</h2></div>{''.join(f'<div><h3>{a}</h3><p>{b}</p></div>' for a,b in r['tipps'])}</div></section>'''
seite('rezepte.html','Camperküche',f"{' und '.join(r['name'] for r in REZEPTE)}: Rezepte aus der Camperküche mit Bildern zum Nachmachen und Aufgaben für Kinder.",''.join(rezept(r,n) for n,r in enumerate(REZEPTE))+'''
<section class="section"><div class="container cta-zeile"><div><h2>Satt und reisefertig?</h2><p class="lead">So sieht unser Leben auf Rädern aus.</p></div><a class="btn btn--primary" href="camper.html">Camperabenteuer ansehen</a></div></section>''',None,['erzaehl'],'',''.join(map(rez_ld,REZEPTE)))
ORTE_JSON=json.dumps([[n,lo,la,l,w] for n,l,lo,la,w in BESUCHT],ensure_ascii=False,separators=(',',':'))
_N=[(n,l,i) for i,(n,lo,la,l,w) in enumerate(json.loads(ORTE_JSON))]+[(z['name'],z['land'],z['id']) for z in ZIELE]
ALLE_ORTE=''.join(f'<div><h3>{l}</h3><p>'+''.join(f'<button type="button" data-besucht="{i}" aria-pressed="false">{n}</button>' if isinstance(i,int) else f'<a href="ziel-{i}.html">{n}</a>' for n,l2,i in sorted(_N) if l2==l)+'</p></div>' for l in sorted({x[1] for x in _N},key=lambda l:(-sum(x[1]==l for x in _N),l)))
man={i['file']:i['alt'] for i in json.load(open('assets/reisefotos/manifest.json'))['images']}
ROUTE=[('sylt','Wo der Wind wohnt'),('carolinensiel','Eine Tür, hinter der das Meer wohnt'),('kiel','Huckepack vor dem Leuchtturm'),('cuxhaven','Eine Badewanne im Watt'),('hamburg','Kräne, Container und die kleinste große Welt'),('billund','Ein Drache mit Eierschale auf dem Kopf'),('danzig','Große Schiffe mitten in der Stadt'),('kaschubei','Eine Bank, die am Wasser schaukelt'),('ostsee','Ein buntes Boot am Ende der Welt'),('masuren','Ein Herz zum Hineinklettern'),('bialystok','Mit der kleinen Bahn in den Urwald'),('warschau','Eine Meerjungfrau mit Schwert'),('krakau','Der Drache spuckt wirklich Feuer'),('szaflary','Baden in einem heißen Bach'),('energylandia','Weihnachten im Freizeitpark'),('bielsko','Ein Hund aus tausend Lichtern'),('zabrze','Mit rotem Helm tief unter die Stadt'),('breslau','Wer findet die meisten Zwerge?'),('dresden','Glück aus Backpflaumen'),('leipzig','Märchen im Schnee'),('berlin','285 Stufen bis zur goldenen Frau'),('wolfsburg','Ein Löwe sucht Tiere im Automuseum'),('muenchehagen','Bloß nicht umdrehen!'),('koeln','Alle rufen Kamelle!'),('metz','Ein Drache hängt über der Straße'),('drachenfels','Wo der Drache gewohnt haben soll'),('wien','Laufen auf einer riesigen Hand'),('salzburg','Brunnen, die Streiche spielen'),('bodensee','Fisch vom Lagerfeuer'),('venedig','Die Straßen sind aus Wasser'),('florenz','Kunst zum Anfassen'),('rom','Sonne durch zweitausend Jahre'),('pisa','Warum fällt er nicht um?'),('genua','Piraten, Paläste und ganz viel Hafen'),('barcelona','Ein Drache aus lauter Scherben'),('paris','Kopf an Kopf vor Sacré-Cœur')]
def reisekarte(i,titel):
    z=Z[i];b=next((B[k] for k in z['buecher'] if B[k]['ort']==i),None)
    return f'''<article class="reise-karte" data-ort="{z['lon']},{z['lat']}" data-name="{z['name']}"><a href="ziel-{i}.html" tabindex="-1" aria-hidden="true">{zbild(z)}</a><div><p class="reise-ort">{z['name']}</p><h3>{e(titel)}</h3><p class="reise-links"><a class="btn" href="ziel-{i}.html" aria-label="{z['name']} entdecken">Entdecken</a>{f'<a href="{b["datei"]}">Geschichte</a>' if b else ''}</p></div></article>'''
ALBUM=[('versailles-mit-dir','Versailles','Vor dem Schloss, Wind in den Haaren','paris'),('genua-piratenschiff-mit-dir','Genua','Zwei kleine Menschen, ein großes Schiff','genua'),('sylt-aquarium','Sylt','Auge in Auge mit der Schildkröte','sylt'),('paris-louvre','Paris','Pause am Louvre','paris'),('salzburg-winter','Salzburg','Quatsch machen gehört dazu','salzburg')]
MAL=[('camper', 'Mit dem Camper unterwegs', 'ratgeber-herbstcamping.html'), ('zug-durch-die-berge', 'Mit dem Zug durch die Berge', 'reisearten.html#zug'), ('flug-ueber-wolken', 'Über den Wolken', 'reisearten.html#flugzeug'), ('sandburg-am-meer', 'Eine Sandburg am Meer', 'ziele.html'), ('krakau', 'Mama und Thadeo in Krakau', 'ziel-krakau.html'), ('genua', 'Mama und Thadeo in Genua', 'ziel-genua.html'), ('pisa', 'Mama und Thadeo in Pisa', 'ziel-pisa.html'), ('paris', 'Mama und Thadeo in Paris', 'ziel-paris.html'), ('rom', 'Mama und Thadeo in Rom', 'ziel-rom.html'), ('florenz', 'Mama und Thadeo in Florenz', 'ziel-florenz.html'), ('venedig', 'Mama und Thadeo in Venedig', 'ziel-venedig.html'), ('salzburg', 'Mama und Thadeo in Salzburg', 'ziel-salzburg.html'), ('sylt', 'Mama und Thadeo auf Sylt', 'ziel-sylt.html'), ('hamburg', 'Mama und Thadeo in Hamburg', 'ziel-hamburg.html'), ('danzig', 'Mama und Thadeo in Danzig', 'ziel-danzig.html'), ("berge-bergsee", "Picknick am Bergsee", "ziele.html"), ("berge-wanderung", "Bergwanderung", "ziele.html"), ("bialystok", "Białystok", "ziel-bialystok.html"), ("breslau", "Breslau", "ziel-breslau.html"), ("hajnowka", "Hajnówka", "ziele.html"), ("kaschubei", "Camping Kitowscy, Kaschubei", "ziel-kaschubei.html"), ("kolobrzeg", "Kołobrzeg", "ziele.html"), ("legoland", "Billund – Bausteinpark", "ziel-billund.html"), ("ligurien", "Ligurische Küste", "ziele.html"), ("meer-hafen", "Segelboote im Hafen", "ziele.html"), ("meer-muscheln", "Muscheln an der Küste", "ziele.html"), ("moviepark", "Movie Park", "ziele.html"), ("muenchehagen", "Dinosaurierpark Münchehagen", "ziel-muenchehagen.html"), ("sirmione", "Sirmione am Gardasee", "ziele.html"), ("strandurlaub-sandburg", "Sandburg bauen", "ziele.html"), ("strandurlaub-strandtag", "Drachen am Strand", "ziele.html"), ("urlaub-regenpause", "Spielzeit im Camper", "ziele.html"), ("urlaub-wohnmobil", "Camping mit dem Wohnmobil", "ratgeber-herbstcamping.html"), ("versailles", "Versailles", "ziele.html")]
KW=['sylt','hamburg','danzig','krakau','salzburg','venedig','florenz','rom','pisa','genua','paris']
GLEICHE_ZEIT={'florenz':'rom','venedig':'rom','hamburg':'sylt','danzig':'sylt'} # laut Familie dieselbe Reisezeit: fehlende Personen von dort uebernehmen
def kw_figuren(i):
    # Figuren der Stadt: assets/figuren/{stadt}-{person}.glb, gebaut aus ihrem Avatar-Blatt. Fehlt jemand auf dem Blatt, kommt Bobo mit
    da=lambda n:os.path.exists(f'assets/figuren/{n}.glb')
    L=[next(f'{o}-{w}' for o in(i,GLEICHE_ZEIT.get(i)) if da(f'{o}-{w}')) for w in('thadeo','mama') if da(f'{i}-{w}') or da(f'{GLEICHE_ZEIT.get(i)}-{w}')] or (['thadeo','mama'] if i=='krakau' else [])
    return L+['venedig-bobo'] # Bobo laeuft in jeder Stadt mit
from bobo import BOBO
from tipp import TIPP,FAHRTEN
_wer={'T':'Thadeo','M':'Mama','B':'Bobo'}
def _teile(o,k,u): # ein Text zum Antippen: [(wer,datei,text)], bei mehreren Sprechern mit a, b, c am Ende
    L=u.split(' | ');return [(t[0],f"{k}{'abc'[j] if len(L)>1 else ''}",t[3:]) for j,t in enumerate(L)]
def kw_tipp(o,ding,vor=''): # [Kuerzel, Name, Ziel, Texte, Fahrt]
    k,n,ziel,L=ding[:4];return [k,n,list(ziel),[[[w,t] for w,_,t in _teile(o,f'{vor}{k}-{i}',u)] for i,u in enumerate(L,1)],ding[4] if len(ding)>4 else None]
def kw_alle(o): # alle Tipp-Texte einer Stadt samt Fahrt, fuer Aufnahmen und SPRECHTEXTE.md
    A=[x for d in TIPP.get(o,[]) for i,u in enumerate(d[3],1) for x in _teile(o,f'{d[0]}-{i}',u)]
    for f,F in FAHRTEN.items():
        if F['stadt']==o: A+=[x for i,u in enumerate(F['halte'],1) for x in _teile(o,f'{f}-halt-{i}',u)]+[x for d in F['dinge'] for i,u in enumerate(d[2],1) for x in _teile(o,f'{f}-{d[0]}-{i}',u)]
    return A
def kw_ort(i):
    n='Krakau' if i=='krakau' else Z[i]['name'];satz='Das ist Krakau. Oben im Turm der Marienkirche spielt jede Stunde eine Trompete.' if i=='krakau' else f"Das ist {n}: {Z[i]['claim']}."
    return dict(id=i,name=n,frage=FRAGEN[i][0],antwort=FRAGEN[i][1],satz=satz,bobo=BOBO[i],figuren=kw_figuren(i),link='ziel-hamburg.html' if i=='hamburg' else WD(i),tipp=[kw_tipp(i,d) for d in TIPP.get(i,[])],ton=[k for k in ['frage','antwort','satz','bobo-1','bobo-2','bobo-3']+[x[1] for x in kw_alle(i)] if os.path.exists(f'assets/stimmen/{i}-{k}.mp3')])
KW_=[kw_ort(i) for i in KW]
# Alle Texte der Kinderwelt zum Einsprechen, immer passend zur Seite
_t=lambda o:[('Thadeo',f"{o['id']}-frage",o['frage']),('Mama',f"{o['id']}-antwort",o['antwort']),('Mama',f"{o['id']}-satz",o['satz'])]+[('Bobo',f"{o['id']}-bobo-{n+1}",x) for n,x in enumerate(o['bobo'])]+[(_wer[w],f"{o['id']}-{k}",t) for w,k,t in kw_alle(o['id'])]
_a=[x for o in KW_ for x in _t(o)];_z={w:sum(len(x[2]) for x in _a if x[0]==w) for w in('Thadeo','Mama','Bobo')}
_buch={i:[x for x in L if isinstance(x,tuple)] for i,L in MOMENTE.items()}|{'rezept-'+r['id']:r['schritte'] for r in REZEPTE}
open('SPRECHTEXTE.md','w',encoding='utf-8').write('# Sprechtexte für die Kinderwelt\n\nWird bei jedem Bauen automatisch neu geschrieben. Jede Aufnahme als MP3 unter dem angegebenen Namen in den Ordner `assets/stimmen/` legen, danach die Seite neu bauen. Fehlt eine Aufnahme, liest so lange die Stimme des Geräts vor.\n\n'+', '.join(f'{w}: {n} Zeichen' for w,n in _z.items())+'.\n'+''.join(f"\n## {o['name']}\n\n| Wer | Dateiname | Text |\n|---|---|---|\n"+''.join(f'| {w} | `{d}.mp3` | {x} |\n' for w,d,x in _t(o)) for o in KW_)+f"\n# Bilderbuch auf den Seiten der Reiseziele\n\nWird beim Antippen eines Bildes vorgelesen. Zusammen {sum(len(x[1])+len(x[2]) for L in _buch.values() for x in L)} Zeichen.\n"+''.join(f"\n## {Z[i]['name'] if i in Z else 'Camper' if i=='camper' else 'Rezept: '+next(r['name'] for r in REZEPTE if 'rezept-'+r['id']==i)}\n\n| Dateiname | Text |\n|---|---|\n"+''.join(f'| `{i}-moment-{n}.mp3` | {t}. {x} |\n' for n,(_,t,x) in enumerate(L,1)) for i,L in _buch.items()))
KW_FAHRTEN={k:dict(start=F['start'],ziel=F['ziel'],knopf=F['knopf'],zurueck=F['zurueck'],ende=F['ende'],halte=[[[w,t] for w,_,t in _teile('','',u)] for u in F['halte']],dinge=[[d[0],d[1],[[[w,t] for w,_,t in _teile('','',u)] for u in d[2]]] for d in F['dinge']]) for k,F in FAHRTEN.items()}
KINDERWELT=f'''<section class="kinderwelt" id="kinderwelt" data-v="0" aria-label="Thadeos Welt für Kinder"><div class="kw-buehne"><canvas aria-hidden="true"></canvas><div class="kw-nebel" aria-hidden="true"></div><div class="kw-titel"><h2>Und jetzt kommen die Kinder!</h2><p>Gleich landen wir in Thadeos Welt.</p></div><div class="kw-punkte"></div><button class="kw-hinweis" type="button">Tippt an, was funkelt</button><button class="kw-ton" type="button" aria-pressed="true"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/><path class="an" d="M15 9q2.4 3 0 6M17.6 6.6q4.4 5.4 0 10.8"/><path class="aus" d="M16 9.5l5 5m0-5l-5 5"/></svg><span>Ton</span></button>
<div class="kw-blase" role="status" hidden><small></small> <em></em><p></p><div><button class="weiter" type="button">Weiter</button><button class="los" type="button" hidden></button><a></a></div><button class="zu" type="button" aria-label="Sprechblase schließen">×</button></div>
<div class="kw-leiste"><button data-weg="-1" type="button" aria-label="Zurück zur letzten Stadt">‹</button><div class="kw-orte">{''.join(f'<button type="button" data-ort="{o["id"]}">{o["name"]}</button>' for o in KW_)}</div><button data-weg="1" type="button" aria-label="Weiter zur nächsten Stadt">›</button></div><div class="kw-fahrt" hidden><p><b></b><span aria-hidden="true"></span><i></i></p><button type="button"></button></div></div>
<div class="kw-liste container"><h2>Fragen für kleine Füße</h2>{''.join(frage(i) for i in KW)}</div><script type="application/json">{json.dumps(dict(orte=KW_,fahrten=KW_FAHRTEN),ensure_ascii=False).replace('</','<'+chr(92)+'/')}</script></section>'''
FERIEN=[('oster','Osterferien'),('sommer','Sommerferien'),('herbst','Herbstferien'),('weihnacht','Weihnachtsferien'),('winter','Winterferien'),('frei','Keine Ferien')]
ANLASS=[('urlaub','Familienurlaub'),('kurz','Kurze Auszeit'),('geburtstag','Geburtstag'),('grosseltern','Mit Oma und Opa'),('erste','Unsere erste große Reise')]
wahl=lambda n,L,an:'<div class="mag-wahl">'+''.join(f'<label><input type="radio" name="{n}" value="{k}"{" checked" if k==an else ""}><span>{t}</span></label>' for k,t in L)+'</div>'
# kleine Zeichen, die je nach Ferien durch den Planer schweben
SCHWEBT='<div class="schwebt" aria-hidden="true">'+''.join(f'<i style="--x:{(i*37+11)%97}%;--d:{(i*53)%17+13}s;--v:-{(i*29)%23}s;--g:{.7+(i*31%10)/12:.2f}"><svg viewBox="0 0 24 24"><path class="oster" d="M12 2C7 2 4.500 9 4.500 14.200A7.500 7.300 0 0 0 19.500 14.200C19.500 9 17 2 12 2ZM5.800 11l2.600 2 2.400-2 2.400 2 2.400-2 2.600 2"/><path class="sommer" d="M12 7a5 5 0 1 0 .01 0M12 1v3M12 20v3M1 12h3M20 12h3M4.200 4.200l2.100 2.100M17.700 17.700l2.100 2.100M4.200 19.800l2.100-2.100M17.700 6.300l2.100-2.100"/><path class="herbst" d="M12 22V9M12 2C5 6 3 12 6 17c2 2 4 2 6 2s4 0 6-2c3-5 1-11-6-15ZM12 14l-4-3M12 12l4-3"/><path class="schnee" d="M12 1v22M2.500 6.500l19 11M21.500 6.500l-19 11M9 3l3 3 3-3M9 21l3-3 3 3M3 10l4-1-1-4M21 14l-4 1 1 4M21 10l-4-1 1-4M3 14l4 1-1 4"/></svg></i>' for i in range(14))+'</div>'
ZUG=open('assets/schriftzug.svg',encoding='utf-8').read().replace('<svg ','<svg class="zug da sicht" width="860" height="464" ',1)
PFEIL='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v15M5 12.5l7 7 7-7"/></svg>'
seite('index.html','Kleine Füße, große Welt: Reisen mit Kindern und Geschichten dazu','Reisen mit Kindern planen und die passende Vorlesegeschichte dazu finden. Mit Reiseplaner nach Alter, echten Erlebnissen und Tipps für Familien.',f'''
<div class="film"><div class="film-weg" aria-hidden="true"><div class="film-himmel"><img class="film-welt" src="assets/film/welt.webp" alt=""><canvas></canvas><svg class="schnur"><path/></svg><div class="nadel"><span></span></div></div><script type="application/json">{ORTE_JSON}</script></div>
<section class="start"><h1>{ZUG}</h1><div class="tuer-fenster"><div class="tuer-bild"><img src="assets/film/tuer.webp" width="1200" height="1200" alt="Thadeo mit Strohhut und rotem Rucksack steht in der Tür eines Piratenschiffs und schaut hinaus auf die Weltkugel"></div></div>
<div class="start-text"><p>Reiseziele, Geschichten zum Vorlesen und ein Reiseplaner für Familien. Von Mama, Thadeo und Teddy Bobo.</p><p class="knoepfe"><a class="btn" href="#planen">Reise planen</a><a class="btn btn--hell" href="#geschichten">Geschichten lesen</a></p></div><a class="runter" href="#ziele"><span>Hier geht es weiter</span>{PFEIL}</a></section>
<section class="reise" id="ziele"><div class="reise-kopf container"><h2 class="gross" data-schrift="reisen">Wohin wollt ihr?</h2><p>Karte zur Seite wischen und hinfliegen.</p></div><div class="reise-unten"><div class="reise-pfeile container"><a href="ziele.html">Alle Reiseziele</a><button type="button" data-weg="-1" aria-label="Voriger Ort">‹</button><button type="button" data-weg="1" aria-label="Nächster Ort">›</button></div><div class="reise-karten" tabindex="0" role="group" aria-label="{len(ROUTE)} Reiseziele zum Durchwischen">{''.join(reisekarte(*x) for x in ROUTE)}</div></div></section></div>
<section class="section planer-start" id="planen" data-ferien="sommer">{SCHWEBT}<div class="container"><h2 class="gross" data-schrift="huepf">Ein paar Fragen, dann steht eure Reise</h2><form class="schnellplaner" id="planer" data-kurz action="reiseplaner.html"><input type="hidden" name="ziel" value=""><fieldset class="breit"><legend>Welche Ferien plant ihr?</legend>{wahl("ferien",FERIEN,"sommer")}</fieldset><fieldset class="breit"><legend>Was habt ihr vor?</legend>{wahl("anlass",ANLASS,"urlaub")}</fieldset><fieldset><legend>Wie alt ist dein Kind?</legend><div class="alter-wahl">{''.join(f'<label><input type="radio" name="alter" value="{v}"{" checked" if v==4 else ""}><span>{x}</span></label>' for v,x in ((1,'0–1'),(2,'2–3'),(4,'4–5'),(6,'6–8'),(9,'9–12')))}</div></fieldset><fieldset class="breit"><legend>Was liebt es gerade?</legend><div class="mag-wahl">{''.join(f'<label><input type="checkbox" name="mag" value="{k}"{" checked" if k=="schiffe" else ""}><span>{x}</span></label>' for k,x in IN.items())}</div></fieldset><fieldset><legend>Wie viele Tage habt ihr?</legend><div class="alter-wahl">{''.join(f'<label><input type="radio" name="tage" value="{v}"{" checked" if v==3 else ""}><span>{v}</span></label>' for v in (2,3,4,5,7))}</div></fieldset><button class="btn btn--primary btn--gross">Zeig uns unsere Reise</button></form></div></section>
<div class="container plan-hier" id="ergebnis" aria-live="polite" hidden></div>
<section class="section regal-start" id="geschichten"><div class="container"><div class="kopfzeile"><h2 class="gross" data-schrift="blatt">Gleich eine Geschichte?</h2><a href="buecherregal.html">Alle Geschichten ansehen</a></div><div class="regal reihe">{''.join(buchkarte(B[i]) for i in ('piraten','rote','aquarium','pisa','blaue','museum'))}</div></div></section>
<div id="kinder">{KINDERWELT}</div>
<section class="kinder"><div class="container">{pass_()}</div></section>
<section class="section" id="ausmalen"><div class="container"><div class="kopfzeile"><h2 class="gross" data-schrift="malen">Stifte raus!</h2><a href="ausmalbilder.html">Alle Ausmalbilder</a></div><div class="malreihe reihe">{''.join(f'<a href="assets/ausmalbilder/{n}.pdf" download><img class="blatt" src="assets/ausmalbilder/{n}-klein.webp" alt="Ausmalbild: {x}" loading="lazy"><strong>{x}</strong><span>PDF herunterladen</span></a>' for n,x,u in MAL)}</div></div></section>
{band(['Koffer packen','Bobo anschnallen','Sind wir schon da?','Fenster runter','Noch ein Eis','Füße ins Meer','Nur noch ein Kapitel','Gute Nacht, Welt'],46)}<section class="section blau" id="fotos"><div class="container"><h2 class="gross" data-schrift="foto">Wirklich dort gewesen</h2><p class="lead">Keine Models, keine Bilddatenbank. Nur wir zwei und Bobo.</p><div class="album reihe">{''.join(f'<a class="a{i+1}" href="ziel-{z}.html"><figure><img src="assets/reisefotos/{f}.jpg" alt="{e(man[f+".jpg"])}" loading="lazy"></figure><strong>{o}</strong><span>{x}</span></a>' for i,(f,o,x,z) in enumerate(ALBUM))}</div></div></section>
<section class="section"><div class="container drei-wege"><a href="weltkarte.html">{foto('bilder/karte-toskana.webp')}<strong>Die Weltkarte</strong><span>Alle Orte auf einer Erde, die ihr drehen könnt.</span></a><a href="thadeos-welt.html">{foto('welt/krakau-1-bunt.webp') if os.path.exists('assets/welt/krakau-1-bunt.webp') else foto(f'welt/{WELT[0]["szenen"][0]["id"]}-bunt.webp')}<strong>Thadeos Welt</strong><span>Aus unseren Fotos werden bunte Zeichnungen.</span></a><a href="ratgeber.html">{foto('reisefotos/herbstreise-see-kuerbisbank.jpg',lage='50% 60%')}<strong>Gut zu wissen</strong><span>Praktisches für unterwegs, von der Packliste bis zum Herbstcamping.</span></a></div></section>''',js=['reisedaten','planer','film','kinderwelt'],klasse='seite-start')
# ---------- Planer, Globus, Malen
seite('reiseplaner.html','Reiseplaner für Familien','Plant eure Familienreise: Alter, Interessen und Tage eingeben und einen Tagesplan mit kindgerechten Ausflügen, Packliste und passender Vorlesegeschichte bekommen.',f'''
<section class="titel-himmel schmal"><div class="container mitte"><h1>Eure Reise, passend zum Kind</h1><p class="lead">Ihr sagt, wer mitkommt und welche Ferien ihr habt. Wir stellen Tage, Regenplan, Packliste und die richtige Geschichte zusammen.</p></div></section>
<div class="container planer"><form id="planer" autocomplete="off"><fieldset><legend>Wer kommt mit?</legend><label class="feld">Name des Kindes, wenn du magst<input name="name" maxlength="24" placeholder="Zum Beispiel Lena"></label><label class="feld">Alter <output id="alter-aus">4 Jahre</output><input type="range" name="alter" min="0" max="12" value="4"></label></fieldset>
<fieldset><legend>Was liebt dein Kind?</legend><div class="mag-wahl">{''.join(f'<label><input type="checkbox" name="mag" value="{k}"><span>{t}</span></label>' for k,t in IN.items())}</div></fieldset>
<fieldset><legend>Welche Ferien plant ihr?</legend>{wahl("ferien",FERIEN,"sommer")}</fieldset><fieldset><legend>Was habt ihr vor?</legend>{wahl("anlass",ANLASS,"urlaub")}<label class="feld">Dauer <output id="tage-aus">3 Tage</output><input type="range" name="tage" min="2" max="10" value="3"></label></fieldset>
<fieldset><legend>Wie seid ihr unterwegs?</legend><div class="mag-wahl">{''.join(f'<label><input type="radio" name="wie" value="{k}"{" checked" if k=="auto" else ""}><span>{t}</span></label>' for k,t in (('auto','Auto'),('camper','Camper'),('zug','Zug'),('flug','Flugzeug')))}</div></fieldset>
<fieldset><legend>Wohin?</legend><select name="ziel" aria-label="Reiseziel"><option value="">Schlagt uns etwas vor</option>{''.join(f'<option value="{z["id"]}">{z["name"]}</option>' for z in ZIELE)}</select></fieldset><p class="klein">Alles bleibt auf deinem Gerät. Wir speichern und senden nichts davon.</p></form><div id="ergebnis" aria-live="polite"><noscript>Der Reiseplaner braucht JavaScript. Unsere <a href="ziele.html">Reiseziele</a> könnt ihr auch so ansehen.</noscript></div></div>''',js=['reisedaten','planer'],klasse='seite-planer')
seite('weltkarte.html','Thadeos Weltkarte','Ein drehbarer 3D-Globus mit allen Reisezielen von Mama und Thadeo. Ort antippen und Geschichten und Tipps für Familien finden.',f'''
<section class="globus"><canvas aria-label="Drehbarer Globus. Die Orte stehen auch als Liste daneben."></canvas><div class="globus-schilder" aria-hidden="true"></div>
<div class="globus-tafel"><h1>Thadeos Weltkarte</h1><p class="globus-hinweis">Dreht den Globus mit dem Finger oder der Maus und tippt ein Foto oder einen Ort an.</p><div class="globus-orte">{''.join(f'<button data-ziel="{z["id"]}" data-name="{z["name"]}" data-lon="{z["lon"]}" data-lat="{z["lat"]}" data-bild="assets/pins/{z["id"]}.webp" aria-pressed="false">{z["name"]}</button>' for z in ZIELE)}</div>{''.join(f'<article class="ziel-karte" data-fuer="{z["id"]}" hidden>{zbild(z)}<h2>{z["name"]}</h2><p>{e(z["claim"])}.</p><p class="knoepfe"><a class="btn btn--primary" href="ziel-{z["id"]}.html">Ansehen</a>'+(f'<a class="btn btn--hell" href="{B[z["buecher"][0]]["datei"]}">Geschichte</a>' if z['buecher'] and B[z['buecher'][0]]['ort']==z['id'] else '')+'</p></article>' for z in ZIELE)}<article class="ziel-karte" data-fuer="mehr" hidden><small></small><h2></h2><p></p></article></div><script type="application/json">{ORTE_JSON}</script><div class="globus-zoom"><button data-zoom="+" aria-label="Näher heran">+</button><button data-zoom="-" aria-label="Weiter weg">−</button></div><a class="globus-runter" href="#kinderwelt">Zum Kinderbereich</a></section><section class="section blau"><div class="container"><h2>Hier waren wir schon</h2><p class="lead">{len(_N)} Orte in {len({x[1] for x in _N})} Ländern. Tippt einen an, dann dreht sich die Weltkugel dorthin.</p><div class="alle-orte">{ALLE_ORTE}</div></div></section>{KINDERWELT}''',js=['globus','kinderwelt'],klasse='seite-globus')
seite('ausmalbilder.html','Ausmalbilder zum Ausdrucken','34 kostenlose Ausmalbilder als PDF: Reiseziele, Ausflüge, Berge, Meer, Strand und Urlaub.',f'''
<section class="titel-himmel schmal"><div class="container mitte"><h1>Stifte raus!</h1><p class="lead">34 Bilder aus Thadeos Welt. Einfach herunterladen, ausdrucken und losmalen, ganz ohne Anmeldung.</p><p><a class="btn btn--primary" href="downloads/index.html">Alle Reise-Downloads entdecken</a></p></div></section><section class="section oben-weg"><div class="container malgitter">{''.join(f'<article><a class="blatt" href="assets/ausmalbilder/{n}.pdf" download><img src="assets/ausmalbilder/{n}-klein.webp" alt="Ausmalbild: {t}" loading="lazy"></a><h2>{t}</h2><p class="knoepfe"><a class="btn btn--primary" href="assets/ausmalbilder/{n}.pdf" download>PDF herunterladen</a><a href="{u}">Mehr dazu</a></p></article>' for n,t,u in MAL)}</div></section><section class="kinder" id="pass"><div class="container">{pass_()}</div></section>''')
from downloads_index import build_download_index
build_download_index('downloads','downloads/index.html')
# ---------- Uebrige Seiten aus inhalt/
def frag(n):
    t=open(f'inhalt/{n}.html',encoding='utf-8').read()
    # Werbeplaetze ohne echten Link erscheinen nicht auf der Seite, bleiben aber in inhalt/ vorbereitet
    t=re.sub(r'<div class="affiliate">(?:(?!</div>\s*(?:</div>|\n)).)*?href="#".*?</p>\s*</div>','',t,flags=re.S)
    t=re.sub(r'\{\{emblem:(\w+):(#\w+)\}\}',lambda m:f'<span class="mini" style="--bf:{m[2]}">{EMBLEM[m[1]]}</span>',t)
    return t
R=[('reisen','Traumreisen','Erzählte Traumreisen für Familien, filterbar nach Jahreszeit, Fahrzeug und Region.',['filter']),('reise-beispiel','Herbstzauber in der Toskana','Eine erzählte Traumreise mit dem Camper durch die herbstliche Toskana.',[]),('reisearten','Unterwegs mit Zug, Camper, Flugzeug und Auto','Tipps für jede Art zu reisen mit kleinen Kindern.',[]),('ratgeber','Ratgeber für Reisen mit Kindern','Praktisches für Familienreisen: Packliste, Herbstcamping und mehr.',[]),('ratgeber-herbstcamping','Herbstcamping mit Kindern','Tipps für warme Nächte, Regentage und die richtige Ausrüstung beim Herbstcamping mit Kindern.',[]),('videos','Videos','Kurze Videos aus Thadeos Welt.',[]),('shop','Shop','Bücher und Reisebegleiter von Kleine Füße, große Welt.',[]),('ueber-uns','Über uns','Wer hinter Kleine Füße, große Welt steckt.',[]),('impressum','Impressum','Impressum von Kleine Füße, große Welt.',[]),('datenschutz','Datenschutz','Datenschutzerklärung von Kleine Füße, große Welt.',[])]
for n,t,d,js in R: seite(n+'.html',t,d,frag(n),{'reise-beispiel':'reisen.html','ratgeber-herbstcamping':'ratgeber.html'}.get(n),js,'seite-alt')
# Dateien mit Pruefzahl verlinken, damit nach jeder Aenderung sofort die neue Fassung erscheint
import hashlib,glob
pz=lambda p:hashlib.md5(open(p,'rb').read()).hexdigest()[:8]
_h={}
for f in glob.glob('*.html')+glob.glob('downloads/*.html'):
    def _v(m):
        p=os.path.normpath(os.path.join(os.path.dirname(f),m[1]))
        if not os.path.exists(p): return m[0]
        _h[p]=_h.get(p) or pz(p);return f'{m[1]}?v={_h[p]}"'
    t=open(f,encoding='utf-8').read();n_=re.sub(r'((?:\.\./)*assets/[\w./-]+\.(?:js|css|svg))(?:\?v=\w+)?"',_v,t).replace('data-v="0"','data-v="'+hashlib.md5(''.join(pz(q) for q in sorted(glob.glob('assets/figuren/*'))).encode()).hexdigest()[:8]+'"')
    if n_!=t: open(f,'w',encoding='utf-8').write(n_)
open('assets/logo.svg','w').write(LOGO.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" '))
print('fertig:',len([f for f in os.listdir('.') if f.endswith('.html')]),'Seiten,',{b['id']:(b['w'],b['min'],len(b['kap'])) for b in BUECHER})
