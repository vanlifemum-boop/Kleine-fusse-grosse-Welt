# Kleine Füße, große Welt

Familienreisen, Reiseplaner und Vorlesegeschichten mit Thadeo, Mama und Bobo. Statische Website ohne fremde Dienste, Schriften und Bilder liegen alle hier.

## Etwas ändern

| Was | Wo |
|---|---|
| Reiseziele, Ausflugstipps, Bücherliste | `werkzeug/daten.py` |
| Bilder mit Geschichten auf den Reisezielseiten | `werkzeug/momente.py` |
| Rezepte der Camperküche | `werkzeug/rezepte.py` |
| Küstenkarte der polnischen Ostsee | `werkzeug/kueste.py` |
| Alle weiteren besuchten Orte (Punkte auf der Weltkarte) | `werkzeug/besucht.py` |
| Geschichten | `Buch-*.md` |
| Texte der übrigen Seiten | `inhalt/*.html` |
| Booking-Partnernummer | `assets/partner.js` (sofort wirksam, Links werden automatisch als Werbung markiert) |
| Farben und Gestaltung | `assets/styles.css` |

Danach `python3 werkzeug/bauen.py` ausführen. Das erzeugt alle HTML-Seiten neu, deshalb die HTML-Dateien im Hauptordner nicht von Hand ändern.

## Gestaltung

- Nachtblau, Weiß, Messing. Titel in Bodoni Moda, Bedienung in Hanken Grotesk, Lesetexte in Literata.
- Bilder von Mama und Thadeo sind immer echte Fotos (`assets/reisefotos`). Orte ohne eigenes Foto bekommen eine Landkarte (`assets/bilder/karte-*.webp`), nie ein erfundenes Bild.
- Buchdeckel: Leinenfarbe (`farbe` in `daten.py`) plus goldene Linienzeichnung (`werkzeug/embleme.py`).
- `quellen/film.js` steuert die Startseite und lädt `quellen/film3d.js` (Weltkugel) nach. `film3d.js`, `globus.js` (Weltkarte), `welt.js` (Thadeos Welt) und die gemeinsame Erde `erde.js` werden mit esbuild und three.js nach `assets/` gebündelt.
- `assets/animation/` enthält die eigenen Zeichnungen und Modellblätter. `werkzeug/zeichnungen.py` legt sie passgenau auf die Fotos, `werkzeug/welt_bilder.py` rechnet daraus die Bilder für Thadeos Welt.
- **Kinderbereich** (unten auf der Weltkarte): `quellen/kinderwelt.js`. **Jede Stadt hat eigene Figuren** mit Alter und Kleidung dieser Reise: `assets/figuren/{stadt}-{person}.glb`, Krakau nutzt `thadeo.glb` und `mama.glb`. Gebaut werden sie mit `werkzeug/blender/figur.py {stadt}-{person}` in Blender aus `assets/animation/orte/{stadt}/avatar-modellblatt.webp`. Neue Figur: Blatt dort ablegen (Vorder-, Halb- und Seitenansicht, ganze Figur mit Füßen, einfarbiger Hintergrund), Person in `werkzeug/blender/personen.py` eintragen, `figur.py` und `klein.sh` starten, danach `bauen.py`; die Seite nimmt sie von selbst. Fehlt ein Blatt oder eine Person, werden Figuren aus derselben Reisezeit genommen (`GLEICHE_ZEIT` in `bauen.py`: Florenz und Venedig wie Rom, Hamburg und Danzig wie Sylt), sonst begleitet Bobo die Stadt. Die Krakau-Figuren haben eigene Maße in `masse.py`, die Wahrzeichen `werkzeug/blender/orte.py`, den Boden `werkzeug/planet.py`. Zum Weiterarbeiten in Blender liegen alle Figuren als `.blend` mit Skelett und Bewegungen (Gehen, Stehen, Winken, Erzaehlen, Huepfen) in `assets/animation/blender/`.
- **Bewegte Fotos**: `werkzeug/lebendig.py` macht aus eigenen Fotos kurze Schleifen (`assets/lebendig/`). Nur Wasser, Wolken und Blätter bewegen sich, Menschen bleiben unverändert. Ein Foto mit gleichnamigem Video wird auf jeder Seite automatisch bewegt.
- `blender/erde_textur.py` erzeugt Erde und Landkarten (NASA Blue Marble, Natural Earth), `tuer_ebenen.py` die Ebenen des Titelbilds.
- **Ausmalbilder**: eigene Zeichnungen in `assets/ausmalbilder/`, je Motiv PDF und WebP. **Neue Downloads** werden nach `downloads/ANLEITUNG-DOWNLOADS.md` erstellt.
- **Köpfe der Figuren**: `quellen/kopf.js` zeigt immer die passende Originalzeichnung (vorn, halb, Seite) aus dem Modellblatt, damit Gesichter scharf bleiben.

## Besucherzähler

Eigenes Programm im Ordner `zaehler`, Anleitung in `zaehler/LIESMICH.md`. Braucht Webhosting mit PHP.

## Vor der Veröffentlichung

- Zeile `noindex` in `werkzeug/bauen.py` entfernen (hält die Testfassung aus Suchmaschinen heraus).
- Die Ordner `manuskripte` und `hochladen` nicht mit auf den Server legen.

Impressum und Datenschutz mit echten Angaben ausfüllen.
