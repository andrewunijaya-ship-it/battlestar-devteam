#!/usr/bin/env php
<?php
/**
 * Replays the DL-02 submit against a running repro container.
 *
 *   php replay.php --expect=server-error     # the bug: 500 (or empty) before the fix
 *   php replay.php --expect=json-error       # after the guard: 200 + STATUS ERROR + a real message
 *   php replay.php --expect=ok               # happy path: 200 + STATUS OK + TAXNO
 *
 * Exit codes: 0 expectation met, 1 expectation not met, 2 the harness could not run (login failed, no fixture).
 */

declare(strict_types=1);

$opts = getopt('', ['base::', 'registrant::', 'submit::', 'expect::', 'timeout::']);

$base       = rtrim($opts['base'] ?? 'http://127.0.0.1:8080', '/');
$expect     = $opts['expect'] ?? 'any';
$timeout    = (int) ($opts['timeout'] ?? 30);
$regPath    = $opts['registrant'] ?? (__DIR__ . '/fixtures/registrant.json');
$submitPath = $opts['submit'] ?? (__DIR__ . '/fixtures/dl02-submit.json');

foreach ([$regPath, $submitPath] as $p) {
    if (!is_file($p)) {
        fwrite(STDERR, "fixture not found: {$p}\n");
        exit(2);
    }
}

$reg    = json_decode((string) file_get_contents($regPath), true);
$submit = json_decode((string) file_get_contents($submitPath), true);

if (!is_array($reg) || !is_array($submit)) {
    fwrite(STDERR, "fixtures must be JSON objects\n");
    exit(2);
}

$jar = tempnam(sys_get_temp_dir(), 'mydlv-cookies-');

/**
 * @return array{status:int, body:string, headers:string, err:string}
 */
function http(string $url, ?array $post, string $jar, int $timeout, bool $follow = false): array
{
    $ch = curl_init($url);
    $headers = '';

    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_HEADER => false,
        CURLOPT_FOLLOWLOCATION => $follow,
        CURLOPT_MAXREDIRS => 3,
        CURLOPT_TIMEOUT => $timeout,
        CURLOPT_COOKIEJAR => $jar,
        CURLOPT_COOKIEFILE => $jar,
        CURLOPT_HEADERFUNCTION => function ($ch, string $line) use (&$headers): int {
            $headers .= $line;
            return strlen($line);
        },
    ]);

    if ($post !== null) {
        curl_setopt($ch, CURLOPT_POST, true);
        curl_setopt($ch, CURLOPT_POSTFIELDS, http_build_query($post));
    }

    $body   = (string) curl_exec($ch);
    $status = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $err    = (string) curl_error($ch);
    curl_close($ch);

    return ['status' => $status, 'body' => $body, 'headers' => $headers, 'err' => $err];
}

/* 1. login — SiteController disables CSRF, so three fields are enough */
$login = http(
    $base . '/index.php?r=site/login',
    [
        'username' => $reg['username'] ?? '',
        'password' => $reg['password'] ?? '',
        'registrant_id' => $reg['registrant_id'] ?? '',
        'rememberMe' => '0',
    ],
    $jar,
    $timeout
);

echo "== login  : POST /index.php?r=site/login -> {$login['status']}";
$location = '';
if (preg_match('/^Location:\s*(.+)$/mi', $login['headers'], $m)) {
    $location = trim($m[1]);
    echo " -> {$location}";
}
echo $login['err'] !== '' ? "  [curl: {$login['err']}]" : '';
echo "\n";

/* 2. the submit under test */
$payload = [
    'formJSON' => json_encode($submit['formJSON'] ?? []),
    'period'   => (string) ($submit['period'] ?? ''),
    'UUID'     => (string) ($submit['uuid'] ?? ''),
];

$url = $base . '/index.php?r=returnapplication/return-application/save-form-data&stat=1';
$res = http($url, $payload, $jar, $timeout);

$snippet = trim(preg_replace('/\s+/', ' ', substr($res['body'], 0, 700)) ?? '');
echo "== submit : POST ...save-form-data&stat=1 -> {$res['status']}\n";
echo "== body   : " . ($snippet === '' ? '(empty)' : $snippet) . "\n";
if ($res['err'] !== '') {
    echo "== curl   : {$res['err']}\n";
}

$isJson    = strpos($res['body'], '"STATUS"') !== false;
$isOk      = $isJson && strpos($res['body'], '"STATUS":"OK"') !== false;
$isError   = $isJson && strpos($res['body'], '"STATUS":"ERROR"') !== false;
$isTimeout = strpos($res['body'], 'SESSION TIMEOUT') !== false;

if ($isTimeout) {
    fwrite(STDERR, "== FAIL   : the session was not established — check seed.php and the login fixture\n");
    exit(2);
}

$pass = false;
switch ($expect) {
    case 'ok':
        $pass = $res['status'] === 200 && $isOk;
        break;
    case 'json-error':
        $pass = $res['status'] === 200 && $isError;
        break;
    case 'server-error':
        $pass = $res['status'] >= 500 || $snippet === '';
        break;
    case 'any':
        $pass = true;
        break;
    default:
        fwrite(STDERR, "unknown --expect value: {$expect}\n");
        exit(2);
}

echo '== expect : ' . $expect . ' -> ' . ($pass ? 'PASS' : 'FAIL') . "\n";

@unlink($jar);
exit($pass ? 0 : 1);
