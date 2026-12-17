<?php

function parse_version(string $line): ?array {
    // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    // MAJOR, MINOR, PATCH: decimal integers, no leading zero (0 ok), up to 30 digits
    // PRERELEASE: dot-separated identifiers, [0-9A-Za-z-]+, numeric-only must not have leading zero (0 ok)
    // BUILD: dot-separated identifiers, [0-9A-Za-z-]+, leading zeros allowed
    if ($line === '') return null;

    $len = strlen($line);
    $pos = 0;

    // Parse numeric part: MAJOR.MINOR.PATCH
    $nums = [];
    for ($i = 0; $i < 3; $i++) {
        $start = $pos;
        while ($pos < $len && $line[$pos] >= '0' && $line[$pos] <= '9') {
            $pos++;
        }
        $digits = substr($line, $start, $pos - $start);
        if ($digits === '') return null;
        if (strlen($digits) > 30) return null;
        // no leading zero unless exactly "0"
        if ($digits[0] === '0' && strlen($digits) > 1) return null;
        $nums[] = $digits;
        if ($i < 2) {
            if ($pos >= $len || $line[$pos] !== '.') return null;
            $pos++;
        }
    }

    $prerelease = null;
    $build = null;

    if ($pos < $len && $line[$pos] === '-') {
        $pos++;
        $start = $pos;
        while ($pos < $len && $line[$pos] !== '+') {
            $pos++;
        }
        $pre = substr($line, $start, $pos - $start);
        if ($pre === '') return null;
        $ids = explode('.', $pre);
        foreach ($ids as $id) {
            if ($id === '') return null;
            $idlen = strlen($id);
            $allDigits = true;
            for ($k = 0; $k < $idlen; $k++) {
                $c = $id[$k];
                if (!(($c >= '0' && $c <= '9') || ($c >= 'A' && $c <= 'Z') || ($c >= 'a' && $c <= 'z') || $c === '-')) {
                    return null;
                }
                if ($c < '0' || $c > '9') $allDigits = false;
            }
            if ($allDigits) {
                if ($id[0] === '0' && $idlen > 1) return null;
            }
        }
        $prerelease = $ids;
    }

    if ($pos < $len && $line[$pos] === '+') {
        $pos++;
        $start = $pos;
        while ($pos < $len) {
            $pos++;
        }
        $b = substr($line, $start, $pos - $start);
        if ($b === '') return null;
        $ids = explode('.', $b);
        foreach ($ids as $id) {
            if ($id === '') return null;
            $idlen = strlen($id);
            for ($k = 0; $k < $idlen; $k++) {
                $c = $id[$k];
                if (!(($c >= '0' && $c <= '9') || ($c >= 'A' && $c <= 'Z') || ($c >= 'a' && $c <= 'z') || $c === '-')) {
                    return null;
                }
            }
        }
        $build = $ids;
    }

    if ($pos !== $len) return null;

    return [$nums, $prerelease, $build];
}

function cmp_int_str(string $a, string $b): int {
    // compare numeric strings of arbitrary length (no leading zeros guaranteed for MAJOR/MINOR/PATCH)
    $la = strlen($a);
    $lb = strlen($b);
    if ($la !== $lb) return $la < $lb ? -1 : 1;
    return strcmp($a, $b) <=> 0;
}

function cmp_prerelease(array $a, array $b): int {
    $na = count($a);
    $nb = count($b);
    $n = min($na, $nb);
    for ($i = 0; $i < $n; $i++) {
        $ia = $a[$i];
        $ib = $b[$i];
        $da = ctype_digit($ia);
        $db = ctype_digit($ib);
        if ($da && $db) {
            $c = cmp_int_str($ia, $ib);
            if ($c !== 0) return $c;
        } elseif ($da && !$db) {
            return -1;
        } elseif (!$da && $db) {
            return 1;
        } else {
            $c = strcmp($ia, $ib);
            if ($c !== 0) return $c < 0 ? -1 : 1;
        }
    }
    if ($na !== $nb) return $na < $nb ? -1 : 1;
    return 0;
}

function cmp_versions(array $va, array $vb): int {
    // va = [nums, prerelease, build]
    for ($i = 0; $i < 3; $i++) {
        $c = cmp_int_str($va[0][$i], $vb[0][$i]);
        if ($c !== 0) return $c;
    }
    $pa = $va[1];
    $pb = $vb[1];
    if ($pa === null && $pb === null) return 0;
    if ($pa === null) return 1;  // no prerelease > prerelease
    if ($pb === null) return -1;
    return cmp_prerelease($pa, $pb);
}

$stdin = stream_get_contents(STDIN);
$lines = explode("\n", $stdin);
// handle possible trailing empty from split
if (count($lines) > 0 && end($lines) === '' && substr($stdin, -1) === "\n") {
    array_pop($lines);
}
// Actually simpler: split on "\n", strip "\r" at end of each line
$lines = array_map(function($l) {
    if ($l !== '' && substr($l, -1) === "\r") $l = substr($l, 0, -1);
    return $l;
}, explode("\n", $stdin));
if (count($lines) > 0 && end($lines) === '' && substr($stdin, -1) === "\n") {
    array_pop($lines);
}

$valid = [];
$invalidCount = 0;
$idx = 0;
foreach ($lines as $line) {
    if ($line === '') continue;
    $parsed = parse_version($line);
    if ($parsed === null) {
        $invalidCount++;
    } else {
        $valid[] = [$line, $parsed, $idx];
    }
    $idx++;
}

usort($valid, function($x, $y) {
    $c = cmp_versions($x[1], $y[1]);
    if ($c !== 0) return $c;
    return $x[2] <=> $y[2];
});

$out = '';
foreach ($valid as $v) {
    $out .= $v[0] . "\n";
}
$out .= "invalid " . $invalidCount . "\n";
echo $out;
exit(0);
