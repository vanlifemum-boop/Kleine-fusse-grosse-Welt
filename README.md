# Kleine Füße, große Welt

Familienreisen, Reiseplaner und Vorlesegeschichten mit Thadeo, Mama und Bobo. Statische Website ohne fremde Dienste, Schriften und Bilder liegen alle hier.

## Etwas ändern

| Was | Wo |
|---|---|
| Reiseziele, Ausflugstipps, Bücherliste | `werkzeug/daten.py` |
| Geschichten | `Buch-*.md` |
| Texte der übrigen Seiten | `inhalt/*.html` |
| Booking-Partnernummer | `assets/partner.js` (sofort wirksam, Links werden automatisch als Werbung markiert) |
| Farben und Gestaltung | `assets/styles.css` |

Danach `python3 werkzeug/bauen.py` ausführen. Das erzeugt alle HTML-Seiten neu, deshalb die HTML-Dateien im Hauptordner nicht von Hand ändern.

## Gestaltung

- Nachtblau, Weiß, Messing. Titel in Bodoni Moda, Bedienung in Hanken Grotesk, Lesetexte in Literata.
- Bilder von Mama und Thadeo sind immer echte Fotos (`assets/reisefotos`). Orte ohne eigenes Foto bekommen eine Landkarte (`assets/bilder/karte-*.webp`), nie ein erfundenes Bild.
- Buchdeckel: Leinenfarbe (`farbe` in `daten.py`) plus goldene Linienzeichnung (`werkzeug/embleme.py`).
- `quellen/film.js` steuert die Startseite und lädt `quellen/film3d.js` (Weltkugel) nach. `film3d.js`, `globus.js` (Weltkarte) und `welt.js` (Verwandlung der Stadtseiten) werden mit esbuild und three.js nach `assets/` gebündelt, `film.js` nur verkleinert.
- `assets/wandel.js` macht aus echten Fotos eine Zeichnung und dann Farbe. Neue Fotos in `assets/reisefotos/` brauchen dafür einmal `python3 werkzeug/wandel_bilder.py`.
- `werkzeug/karten_grund.py` erzeugt die Landkarte hinter den Seiten, die Weltkarte in der Fußzeile und die gezeichnete Erde.
- `inhalt/videos.html` und `inhalt/shop.html` liegen bereit, erscheinen aber erst auf der Seite, wenn es Videos und Produkte gibt.
- `blender/erde_textur.py` erzeugt Erde und Landkarten (NASA Blue Marble, Natural Earth), `tuer_ebenen.py` die Ebenen des Titelbilds, `dioramen.py` die Ausmalbilder.

## Besucherzähler

Eigenes Programm im Ordner `zaehler`, Anleitung in `zaehler/LIESMICH.md`. Braucht Webhosting mit PHP.

## Vor der Veröffentlichung

- Zeile `noindex` in `werkzeug/bauen.py` entfernen (hält die Testfassung aus Suchmaschinen heraus).
- Die Ordner `manuskripte` und `hochladen` nicht mit auf den Server legen.

Impressum und Datenschutz mit echten Angaben ausfüllen.
