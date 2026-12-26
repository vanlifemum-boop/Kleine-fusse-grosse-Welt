<?php
require __DIR__ . '/gemeinsam.php';
header('Cache-Control: no-store');
http_response_code(204);
if ($_SERVER['REQUEST_METHOD'] !== 'POST') exit;
// Nur Meldungen von der eigenen Seite
$von = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($von !== '' && parse_url($von, PHP_URL_HOST) !== explode(':', $_SERVER['HTTP_HOST'] ?? '')[0]) exit;
if (preg_match('/bot|crawl|spider|slurp|preview|lighthouse/i', $_SERVER['HTTP_USER_AGENT'] ?? 'bot')) exit;
$seite = is_string($_POST['s'] ?? null) ? $_POST['s'] : '';
if (!str_ends_with($seite, '.html')) $seite .= '.html';
// Nur Seiten zaehlen, die es wirklich gibt
if (!preg_match('/^[a-z0-9-]{1,80}\.html$/', $seite) || !is_file(dirname(__DIR__) . "/$seite")) exit;
$a = empty($_POST['a']) ? 0 : 1;
$n = $a && !empty($_POST['n']) ? 1 : 0;
$z = max(0, min(1800, (int)($_POST['z'] ?? 0)));
if (!$a && !$z) exit;
datenbank()->prepare('INSERT INTO summe VALUES (?,?,?,?,?) ON CONFLICT(tag,seite) DO UPDATE SET aufrufe=aufrufe+excluded.aufrufe, besuche=besuche+excluded.besuche, sekunden=sekunden+excluded.sekunden')->execute([date('Y-m-d'), $seite, $a, $n, $z]);
