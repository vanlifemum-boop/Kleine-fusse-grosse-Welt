"""Macht aus den grossen Bildern in bilder-zum-bearbeiten/ die verkleinerten fuer die Seite (assets/reisefotos/, hoechstens 1200 Punkte).
Wird ein Bild dort unter demselben Namen ersetzt, entsteht beim naechsten Bauen die neue Fassung. Ortsangaben und Kameradaten bleiben draussen."""
import glob,hashlib,json,os
VON,NACH,STAND='bilder-zum-bearbeiten','assets/reisefotos','werkzeug/fotos-stand.json'
def fotos():
    try: from PIL import Image,ImageOps
    except ImportError: return
    alt=json.load(open(STAND)) if os.path.exists(STAND) else {}; neu={}
    for p in sorted(glob.glob(VON+'/*.jpg')):
        n=os.path.basename(p); neu[n]=hashlib.sha1(open(p,'rb').read()).hexdigest()
        if alt.get(n)==neu[n] and os.path.exists(f'{NACH}/{n}'): continue
        im=ImageOps.exif_transpose(Image.open(p)); icc=im.info.get('icc_profile'); im=im.convert('RGB'); im.thumbnail((1200,1200),Image.LANCZOS)
        im.save(f'{NACH}/{n}',quality=84,optimize=True,progressive=True,**({'icc_profile':icc} if icc else {}))
    json.dump(neu,open(STAND,'w'),indent=1)
