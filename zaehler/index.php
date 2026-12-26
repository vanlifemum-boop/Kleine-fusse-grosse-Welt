<?php
// Statistik nur fuer die Betreiberin. Passwort steht in passwort.php (siehe LIESMICH.md).
require __DIR__ . '/gemeinsam.php';
header('Cache-Control: no-store'); header('X-Robots-Tag: noindex'); header('X-Frame-Options: DENY');
session_name('kfgw_statistik');
session_set_cookie_params(['httponly' => true, 'samesite' => 'Strict', 'secure' => !empty($_SERVER['HTTPS'])]);
session_start();
$pw = is_file(__DIR__ . '/passwort.php') ? (string)(include __DIR__ . '/passwort.php') : '';
$fehler = '';
if (isset($_POST['raus'])) { $_SESSION = []; session_destroy(); header('Location: ./'); exit; }
if (isset($_POST['pw']) && is_string($_POST['pw'])) {
    if (strlen($pw) >= 10 && hash_equals($pw, $_POST['pw'])) { session_regenerate_id(true); $_SESSION['ok'] = 1; header('Location: ./'); exit; }
    sleep(1); $fehler = 'Das Passwort stimmt nicht.';
}
$h = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES);
$zahl = fn($n) => number_format($n, 0, ',', '.');
$zeit = function ($s) { $s = (int)round($s); return $s < 60 ? "$s Sek." : intdiv($s, 60) . ' Min. ' . ($s % 60) . ' Sek.'; };
?><!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Statistik</title><link rel="stylesheet" href="../assets/styles.css">
<style>body{background:var(--luft)}.s{width:min(1000px,100% - 2rem);margin:2rem auto 4rem}.s h1{font-size:2.6rem}.kopfz{display:flex;flex-wrap:wrap;justify-content:space-between;gap:1rem;align-items:center}.kz{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;margin:1.2rem 0}.kz div,.k{background:#fff;border-radius:20px;padding:1.2rem 1.4rem}.kz b{display:block;font:700 2.1rem/1.15 var(--text)}.k{margin-top:1rem}.k h2{font-size:1.4rem}.z a{margin-right:.4rem;padding:.5em .9em;border-radius:12px;background:#fff;font-weight:700;text-decoration:none;display:inline-block}.z a[aria-current]{background:var(--tinte);color:#fff}
.b{display:flex;align-items:flex-end;gap:2px;height:180px;border-bottom:1px solid var(--linie)}.b span{flex:1;height:100%;display:flex;align-items:flex-end;justify-content:center;position:relative}.b i{display:block;width:100%;max-width:24px;background:#1d7fae;border-radius:4px 4px 0 0}.b span:hover i{background:var(--tinte)}.b em{display:none;position:absolute;bottom:100%;left:50%;transform:translateX(-50%);background:var(--tinte);color:#fff;font-style:normal;font-size:.9rem;white-space:nowrap;padding:.4em .7em;border-radius:9px;z-index:2}.b span:hover em{display:block}.b span:nth-child(-n+3) em{left:0;transform:none}.b span:nth-last-child(-n+3) em{left:auto;right:0;transform:none}.ax{display:flex;justify-content:space-between;color:var(--tinte2);font-size:.92rem}
.t{overflow-x:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:.55em .5em;border-bottom:1px solid var(--linie)}th:first-child,td:first-child{text-align:left}form.p{max-width:380px;margin:18vh auto;background:#fff;border-radius:24px;padding:2rem}form.p input{width:100%;font:inherit;padding:.7em;border:3px solid var(--linie);border-radius:14px;margin:.4rem 0 1rem}</style></head><body>
<?php if (empty($_SESSION['ok'])): ?>
<form class="p" method="post"><h1 style="font-size:2rem">Statistik</h1><?php if (strlen($pw) < 10): ?><p>Es ist noch kein Passwort eingerichtet (mindestens 10 Zeichen). Wie das geht, steht in LIESMICH.md.</p><?php else: ?><label>Passwort<input type="password" name="pw" autocomplete="current-password" required autofocus></label><?= $fehler ? "<p><strong>{$h($fehler)}</strong></p>" : '' ?><button class="btn">Anmelden</button><?php endif ?></form>
<?php else:
$tage = in_array((int)($_GET['tage'] ?? 30), [7, 30, 90, 365], true) ? (int)($_GET['tage'] ?? 30) : 30;
$ab = date('Y-m-d', strtotime('-' . ($tage - 1) . ' days')); $db = datenbank();
$q = $db->prepare('SELECT tag, SUM(aufrufe) a, SUM(besuche) b, SUM(sekunden) s FROM summe WHERE tag>=? GROUP BY tag'); $q->execute([$ab]); $je = [];
foreach ($q->fetchAll(PDO::FETCH_ASSOC) as $r) $je[$r['tag']] = $r;
$q = $db->prepare('SELECT seite, SUM(aufrufe) a, SUM(besuche) b, SUM(sekunden) s FROM summe WHERE tag>=? GROUP BY seite ORDER BY a DESC'); $q->execute([$ab]); $seiten = $q->fetchAll(PDO::FETCH_ASSOC);
$A = array_sum(array_column($seiten, 'a')); $B = array_sum(array_column($seiten, 'b')); $S = array_sum(array_column($seiten, 's'));
// Bei einem Jahr nach Monaten zusammenfassen
$bal = []; for ($i = $tage - 1; $i >= 0; $i--) { $d = date('Y-m-d', strtotime("-$i days")); $k = $tage > 90 ? date('m.Y', strtotime($d)) : date('d.m.', strtotime($d)); $bal[$k] = ($bal[$k] ?? 0) + (int)($je[$d]['b'] ?? 0); } $max = max(1, max($bal)); ?>
<div class="s"><div class="kopfz"><h1>Eure Besucher</h1><form method="post"><button class="btn btn--hell" name="raus">Abmelden</button></form></div>
<p class="z"><?php foreach ([7 => '7 Tage', 30 => '30 Tage', 90 => '90 Tage', 365 => '1 Jahr'] as $k => $n) echo "<a href=\"?tage=$k\"" . ($k === $tage ? ' aria-current="page"' : '') . ">$n</a>" ?></p>
<div class="kz"><div>Besuche<b><?= $zahl($B) ?></b></div><div>Seitenaufrufe<b><?= $zahl($A) ?></b></div><div>Verweildauer je Besuch<b><?= $B ? $zeit($S / $B) : '–' ?></b></div><div>Seiten je Besuch<b><?= $B ? number_format($A / $B, 1, ',', '.') : '–' ?></b></div></div>
<section class="k"><h2>Besuche <?= $tage > 90 ? 'pro Monat' : 'pro Tag' ?></h2><p class="klein">Höchster Wert: <?= $zahl(max($bal)) ?></p><div class="b" role="img" aria-label="Balken: Besuche im Zeitraum"><?php foreach ($bal as $k => $v) echo '<span><i style="height:' . round($v / $max * 100, 1) . "%\"></i><em>{$h($k)}: {$zahl($v)} " . ($v === 1 ? 'Besuch' : 'Besuche') . '</em></span>' ?></div><div class="ax"><span><?= $h(array_key_first($bal)) ?></span><span><?= $h(array_key_last($bal)) ?></span></div></section>
<section class="k"><h2>Beliebteste Seiten</h2><div class="t"><table><tr><th>Seite</th><th>Aufrufe</th><th>Als Einstieg</th><th>Verweildauer je Aufruf</th></tr><?php foreach ($seiten as $r) { $tx = is_file("../{$r['seite']}") && preg_match('/<title>(.*?)( \| .*)?<\/title>/s', file_get_contents("../{$r['seite']}"), $m) ? html_entity_decode($m[1]) : $r['seite']; echo "<tr><td>{$h($tx)}</td><td>{$zahl($r['a'])}</td><td>{$zahl($r['b'])}</td><td>" . ($r['a'] ? $zeit($r['s'] / $r['a']) : '–') . '</td></tr>'; } ?></table></div><?= $seiten ? '' : '<p>Noch keine Besuche in diesem Zeitraum.</p>' ?></section>
<p class="klein">Ein Besuch beginnt, wenn jemand von außen auf die Seite kommt. Es werden keine Personen erkannt: Wer zweimal am Tag kommt, zählt zweimal.</p></div>
<?php endif ?></body></html>
