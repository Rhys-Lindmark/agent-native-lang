<?php

function parseVersion(string $line): ?array {
    if ($line === '') return null;
    // Full match
    if (!preg_match('/^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$/', $line, $m)) {
        return null;
    }
    $major = $m[1];
    $minor = $m[2];
    $patch = $m[3];
    // No leading zeros (unless single "0")
    foreach ([$major, $minor, $patch] as $num) {
        if (strlen($num) > 1 && $num[0] === '0') return null;
    }
    $pre = null;
    if (isset($m[4]) && $m[4] !== '') {
        $pre = explode('.', $m[4]);
        foreach ($pre as $id) {
            if ($id === '') return null;
            if (!preg_match('/^[0-9A-Za-z-]+$/', $id)) return null;
            if (ctype_digit($id) && strlen($id) > 1 && $id[0] === '0') return null;
        }
    }
    if (isset($m[5]) && $m[5] !== '') {
        $build = explode('.', $m[5]);
        foreach ($build as $id) {
            if ($id === '') return null;
            if (!preg_match('/^[0-9A-Za-z-]+$/', $id)) return null;
        }
    } elseif (array_key_exists(5, $m) && $m[5] === '') {
        // trailing '+' with nothing -> invalid (regex wouldn't match anyway)
        return null;
    }
    return [$major, $minor, $patch, $pre];
}

function cmpNumStr(string $a, string $b): int {
    // Compare numeric strings without leading zeros (except "0")
    $la = strlen($a); $lb = strlen($b);
    if ($la !== $lb) return $la <=> $lb;
    return strcmp($a, $b) <=> 0;
}

function cmpPre(?array $a, ?array $b): int {
    if ($a === null && $b === null) return 0;
    if ($a === null) return 1; // no prerelease > prerelease
    if ($b === null) return -1;
    $na = count($a); $nb = count($b);
    $n = min($na, $nb);
    for ($i = 0; $i < $n; $i++) {
        $x = $a[$i]; $y = $b[$i];
        $xd = ctype_digit($x); $yd = ctype_digit($y);
        if ($xd && $yd) {
            $c = cmpNumStr($x, $y);
        } elseif ($xd) {
            $c = -1;
        } elseif ($yd) {
            $c = 1;
        } else {
            $c = strcmp($x, $y) <=> 0;
        }
        if ($c !== 0) return $c;
    }
    return $na <=> $nb;
}

function cmpVer(array $a, array $b): int {
    $c = cmpNumStr($a[0], $b[0]);
    if ($c !== 0) return $c;
    $c = cmpNumStr($a[1], $b[1]);
    if ($c !== 0) return $c;
    $c = cmpNumStr($a[2], $b[2]);
    if ($c !== 0) return $c;
    return cmpPre($a[3], $b[3]);
}

$valid = [];
$invalid = 0;
$idx = 0;
while (($line = fgets(STDIN)) !== false) {
    $line = rtrim($line, "\r\n");
    if ($line === '') continue;
    $parsed = parseVersion($line);
    if ($parsed === null) {
        $invalid++;
    } else {
        $valid[] = ['line' => $line, 'key' => $parsed, 'idx' => $idx];
        $idx++;
    }
}

usort($valid, function ($a, $b) {
    $c = cmpVer($a['key'], $b['key']);
    if ($c !== 0) return $c;
    return $a['idx'] <=> $b['idx'];
});

$out = '';
foreach ($valid as $v) {
    $out .= $v['line'] . "\n";
}
$out .= "invalid $invalid\n";
echo $out;
exit(0);
