#!/usr/bin/env php
<?php
/**
 * Prepares one registrant in the repro database so the DL-02 submit can be replayed.
 *
 * It never creates a user: it only rewrites a row that already exists in the scrubbed dump.
 * That keeps the fixture honest — the failure must reproduce on data that looks like production.
 *
 *   php seed.php                                  # login works, station code present
 *   php seed.php --no-station                     # dls_ai_application row exists, station code NULL
 *   php seed.php --no-app                         # no dls_ai_application row at all (null deref path)
 *   php seed.php --station=WPM                    # force a station code
 *
 * Exit codes: 0 seeded, 2 registrant not found in this dump, 1 other error.
 */

declare(strict_types=1);

$opts = getopt('', ['registrant::', 'station::', 'no-station', 'no-app', 'dsn::', 'user::', 'pass::']);

$fixturePath = $opts['registrant'] ?? (__DIR__ . '/fixtures/registrant.json');
if (!is_file($fixturePath)) {
    fwrite(STDERR, "fixture not found: {$fixturePath}\n");
    exit(1);
}
$reg = json_decode((string) file_get_contents($fixturePath), true);
if (!is_array($reg) || empty($reg['username']) || empty($reg['registrant_id'])) {
    fwrite(STDERR, "fixture must define username and registrant_id\n");
    exit(1);
}

$dsn  = $opts['dsn'] ?? (getenv('DB_DSN') ?: 'mysql:host=127.0.0.1;port=3306;dbname=jkdm');
$user = $opts['user'] ?? (getenv('DB_USER') ?: 'root');
$pass = $opts['pass'] ?? (getenv('DB_PASSWORD') ?: 'root');

try {
    $pdo = new PDO($dsn, $user, $pass, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    ]);
} catch (PDOException $e) {
    fwrite(STDERR, "cannot connect: {$e->getMessage()}\n");
    exit(1);
}

/* 1. make the account loggable: known password, active status */
$hash = password_hash((string) ($reg['password'] ?? 'Repro#2026'), PASSWORD_BCRYPT);
$sql = "UPDATE frontend_user SET password_hash = ?, status = 'A', active_fg = 'A'
        WHERE username = ? AND registrant_id = ?";
$st = $pdo->prepare($sql);
$st->execute([$hash, $reg['username'], $reg['registrant_id']]);

if ($st->rowCount() === 0) {
    fwrite(STDERR, "registrant not found in this dump: {$reg['username']} / {$reg['registrant_id']}\n");
    fwrite(STDERR, "edit fixtures/registrant.json to point at a test account that exists in the dump\n");
    exit(2);
}
echo "ok  frontend_user updated: {$reg['username']} ({$reg['registrant_id']})\n";

/* 2. shape the station-code condition */
$stationCode = $opts['station'] ?? ($reg['station_code'] ?? null);

if (isset($opts['no-app'])) {
    $st = $pdo->prepare('DELETE FROM dls_ai_application WHERE aiap_registrantid = ?');
    $st->execute([$reg['registrant_id']]);
    echo "ok  dls_ai_application rows removed: {$st->rowCount()} (null-deref path)\n";
} elseif (isset($opts['no-station'])) {
    $st = $pdo->prepare('UPDATE dls_ai_application SET aiap_primarydepaturecode = NULL WHERE aiap_registrantid = ?');
    $st->execute([$reg['registrant_id']]);
    echo "ok  station code cleared on {$st->rowCount()} row(s) (guard path)\n";
} elseif (!empty($stationCode)) {
    $st = $pdo->prepare('UPDATE dls_ai_application SET aiap_primarydepaturecode = ? WHERE aiap_registrantid = ?');
    $st->execute([$stationCode, $reg['registrant_id']]);
    echo "ok  station code '{$stationCode}' set on {$st->rowCount()} row(s)\n";
}

/* 3. say what the submit will meet */
$st = $pdo->prepare('SELECT COUNT(*) FROM dls_ai_application WHERE aiap_registrantid = ?');
$st->execute([$reg['registrant_id']]);
echo "ok  dls_ai_application rows for this registrant: {$st->fetchColumn()}\n";

$st = $pdo->prepare("SELECT COUNT(*) FROM return_application WHERE reap_registrantid = ? AND reap_period = ?");
$st->execute([$reg['registrant_id'], '202610']);
echo "ok  existing 202610 returns: {$st->fetchColumn()} (0 is the clean case)\n";
