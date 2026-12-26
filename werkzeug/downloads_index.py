"""Generate an isolated download index for review. Does not change other website pages.
Example: python download_index.py /path/to/checkout/downloads /path/to/staging/index.html
Only existing matching PDF/WEBP pairs from the exact MD deliverables are listed.
"""
from pathlib import Path
import html,sys

def build_download_index(D, OUT):
    D=Path(D); OUT=Path(OUT); E=html.escape
    cities=dict(krakau="Krakau",genua="Genua",pisa="Pisa",paris="Paris",rom="Rom",florenz="Florenz",venedig="Venedig",salzburg="Salzburg",sylt="Sylt",hamburg="Hamburg",danzig="Danzig")
    groups=[
     ("Reisetagebücher", [("reisetagebuch","Mein Reisetagebuch","Ein Heft für eure Reise.")] + [(f"reisetagebuch-{k}",v,"Zum Malen, Aufkleben und Erinnern.") for k,v in cities.items()]),
     ("Packlisten",[("packliste-familie","Familien-Packliste","Zum Abhaken."),("packliste-vanlife-kleinkind","Vanlife mit Kleinkind","Zum Abhaken.")]),
     ("Such- und Wimmelbilder",[(f"wimmelbild-{k}",v,"Finde acht Dinge. Lösung auf Seite 2.") for k,v in cities.items()]),
     ("Reise-Rätsel und Bingo",[("reise-bingo","Reise-Bingo","Vier Karten für unterwegs."),("raetselheft-autofahrt","Rätselheft für die Autofahrt","Mit Lösungsblatt.")]),
     ("Postkarten",[(f"postkarten-{k}",v,"Vier Karten, Originalgröße 148 × 105 mm.") for k,v in cities.items()]),
     ("Sticker",[(f"sticker-{k}",v,"Zwölf Motive zum Ausschneiden.") for k,v in cities.items()]),
     ("Sammelkarten",[("sammelkarten-staedte","Sammelkarten zu elf Städten","Vorder- und Rückseiten zum Ausschneiden.")]),
     ("Weitere Reisespiele",[("reise-memo","Reise-Memo","18 Seiten · Motive und Spielregeln."),("reise-domino","Reise-Domino","7 Seiten · Spielen und entdecken."),("reisequartett","Reisequartett","8 Seiten · Stadt- und Sehenswürdigkeitenkarten."),("bilderraetsel","Bilderrätsel","7 Seiten · Mit Lösungen.")]),
     ("Reisehefte für sechs Länder",[("reisehefte-laender-uebersicht","Übersicht: sechs Länder","Alle Länderhefte im Überblick."),("reiseheft-deutschland","Deutschland","15 Seiten · Lesen, malen und spielen."),("reiseheft-daenemark","Dänemark","13 Seiten · Lesen, malen und spielen."),("reiseheft-frankreich","Frankreich","13 Seiten · Lesen, malen und spielen."),("reiseheft-italien","Italien","18 Seiten · Lesen, malen und spielen."),("reiseheft-oesterreich","Österreich","13 Seiten · Lesen, malen und spielen."),("reiseheft-polen","Polen","18 Seiten · Lesen, malen und spielen.")]),
     ("Malvorlagen zum Urlaub",[("malvorlagen-berge","Berge","Zwei Ausmalbilder."),("malvorlagen-meer","Meer","Zwei Ausmalbilder."),("malvorlagen-strandurlaub","Strandurlaub","Zwei Ausmalbilder."),("malvorlagen-urlaub","Urlaub","Zwei Ausmalbilder.")]),
     ("Musik und Entdecken",[("mozart-salzburg","Mozart in Salzburg","9 Seiten · Geschichte, Musik, Spiele und Lösungen.")])
    ]
    sections=[]
    for title,items in groups:
     cards=[]
     for slug,name,desc in items:
      pdf=D/(slug+".pdf"); pic=D/(slug+".webp")
      if not (pdf.is_file() and pic.is_file()):continue
      mb=f"{pdf.stat().st_size/1024/1024:.1f}".replace(".",",")
      cards.append(f'<article><a class="preview" href="{E(pdf.name)}" download aria-label="{E(title)}: {E(name)} als PDF"><img src="{E(pic.name)}" alt="Vorschau: {E(name)}" loading="lazy" decoding="async" width="2480" height="3508"></a><div class="info"><h3>{E(name)}</h3><p>{E(desc)}</p><a class="btn" href="{E(pdf.name)}" download>PDF herunterladen · {mb} MB</a></div></article>')
     if cards:sections.append(f'<section><h2>{E(title)}</h2><div class="grid">'+''.join(cards)+'</div></section>')
    OUT.write_text('''<!doctype html>
    <html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>Downloads | Kleine Füße, große Welt</title><link rel="icon" href="../assets/logo.svg" type="image/svg+xml">
    <style>
    @font-face{font-family:Caprasimo;src:url(../assets/schrift/caprasimo.woff2) format("woff2");font-display:swap}
    :root{color:#143a57;background:#fff;font-family:system-ui,-apple-system,sans-serif;line-height:1.55}*{box-sizing:border-box}body{margin:0}a{color:inherit}header{background:#bfe6f8;padding:1.2rem max(1.2rem,calc((100vw - 1200px)/2));display:flex;align-items:center;justify-content:space-between;gap:1rem}header strong{font-family:Caprasimo,Georgia,serif;font-size:1.1rem}header a{text-decoration:none}main,footer{max-width:1200px;padding:1.2rem;margin:auto}.hero{padding:1.5rem 1.8rem;border-radius:20px;background:#edf8ff}h1,h2{font-family:Caprasimo,Georgia,serif;font-weight:400;line-height:1.22}h1{font-size:clamp(2rem,4vw,3.8rem);margin:.3rem 0}h2{font-size:clamp(1.6rem,3vw,2.4rem);margin:1rem 0}section{margin:2.5rem 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:1.2rem}article{display:flex;flex-direction:column;border:1px solid #cde2ed;border-radius:16px;overflow:hidden;background:#fff;box-shadow:0 6px 20px #143a5710}.preview{display:block;background:#edf8ff;padding:.75rem}.preview img{display:block;width:100%;height:auto;aspect-ratio:210/297;object-fit:contain;box-shadow:0 2px 6px #143a5720}.info{padding:1rem;display:flex;flex-direction:column;flex:1}.info h3{margin:0;font-size:1.2rem}.info p{margin:.5rem 0 1rem}.btn{display:block;text-decoration:none;background:#ffc83d;padding:.65rem .85rem;font-weight:700;border-radius:10px;margin-top:auto;text-align:center}.btn:focus-visible,header a:focus-visible,.preview:focus-visible{outline:3px solid #143a57;outline-offset:3px}footer{padding-block:2rem;color:#486577;border-top:1px solid #cde2ed}.print{padding:.75rem 1rem;background:#fff;border-left:4px solid #ffc83d}.skip-link{position:absolute;left:8px;top:-50px;background:#fff;padding:.5rem;z-index:2}.skip-link:focus{top:8px}
    @media(max-width:500px){header{flex-wrap:wrap}.hero{padding:1rem}.grid{grid-template-columns:1fr 1fr;gap:.6rem}.info{padding:.65rem}.btn{font-size:.85rem;padding:.65rem .35rem}.info h3{font-size:1rem}}
    </style></head><body><a class="skip-link" href="#main">Zum Inhalt springen</a><header><strong><a href="../index.html">Kleine Füße, große Welt</a></strong><a href="../ausmalbilder.html">Zurück zu Ausmalen</a></header><main id="main"><div class="hero"><h1>Mitnehmen, spielen, entdecken!</h1><p>Kostenlose Reise-Downloads zum Ausdrucken.</p><p class="print"><strong>Druck-Tipp:</strong> Papierformat DIN A4. Bei Karten und Stickern 100 % bzw. tatsächliche Größe wählen, nicht an die Seite anpassen.</p></div>'''+''.join(sections)+'''</main><footer><strong>Kleine Füße, große Welt</strong> · <a href="../impressum.html">Impressum</a> · <a href="../datenschutz.html">Datenschutz</a></footer></body></html>''',encoding="utf-8")
    return sum(s.count('<article>') for s in sections)

if __name__ == "__main__":
    print(build_download_index(sys.argv[1], sys.argv[2]), "PDF preview pairs")
