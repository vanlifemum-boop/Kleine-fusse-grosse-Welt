# Eigener Besucherzähler

Zählt Besuche, Seitenaufrufe und Verweildauer. Gespeichert werden nur Summen je Tag und Seite, keine Personen.

Der Zähler braucht Webhosting mit **PHP ab 8.0** und SQLite (haben die meisten Webhosting-Pakete). Auf GitHub Pages läuft er nicht, dort bleibt er einfach still.

1. Den ganzen Website-Ordner hochladen, `zaehler` gehört dazu.
2. Im Ordner `zaehler` eine Datei `passwort.php` anlegen mit: `<?php return 'dein-langes-passwort';` (mindestens 10 Zeichen, nie bei GitHub hochladen).
3. `deine-seite.de/zaehler/` aufrufen und anmelden.

Prüfen: `deine-seite.de/zaehler/daten/.ht.statistik.sqlite` darf sich nicht öffnen lassen.
