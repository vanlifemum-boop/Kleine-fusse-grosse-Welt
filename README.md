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

## 3D-Welt

- `quellen/welt.js` (Startseite) und `quellen/globus.js` (Weltkarte), gebündelt mit esbuild und three.js nach `assets/`.
- `blender/` enthält alle Modelle als Python-Skripte für Blender 5: `welt.py` (Planet, Globus-Symbole), `dioramen.py` (Bilder, Ausmalbilder), `globus_textur.py` (Landkarten aus Natural Earth).

## Besucherzähler

Eigenes Programm im Ordner `zaehler`, Anleitung in `zaehler/LIESMICH.md`. Braucht Webhosting mit PHP.

## Vor der Veröffentlichung

Impressum und Datenschutz mit echten Angaben ausfüllen.
