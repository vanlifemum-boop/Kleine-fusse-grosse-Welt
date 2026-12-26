<?php
// Eigener Zaehler: speichert ausschliesslich Summen je Tag und Seite. Keine IP, keine Kennung, keine Uhrzeit.
date_default_timezone_set('Europe/Berlin');
function datenbank(): PDO {
    $ordner = __DIR__ . '/daten';
    if (!is_dir($ordner)) { mkdir($ordner, 0700, true); }
    if (!file_exists("$ordner/.htaccess")) { file_put_contents("$ordner/.htaccess", "Require all denied\n"); }
    $db = new PDO("sqlite:$ordner/.ht.statistik.sqlite", null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_TIMEOUT => 3]);
    $db->exec('CREATE TABLE IF NOT EXISTS summe (tag TEXT, seite TEXT, aufrufe INTEGER DEFAULT 0, besuche INTEGER DEFAULT 0, sekunden INTEGER DEFAULT 0, PRIMARY KEY (tag, seite))');
    return $db;
}
