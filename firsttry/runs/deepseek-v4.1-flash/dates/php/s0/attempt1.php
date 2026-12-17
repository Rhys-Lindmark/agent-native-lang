<?php

function isLeap(int $y): bool {
    return ($y % 4 === 0 && $y % 100 !== 0) || ($y % 400 === 0);
}

function daysInMonth(int $y, int $m): int {
    static $dim = [31,28,31,30,31,30,31,31,30,31,30,31];
    if ($m === 2) return isLeap($y) ? 29 : 28;
    return $dim[$m - 1];
}

function parseDate(string $s): ?array {
    if (!preg_match('/^(\d{4})-(\d{2})-(\d{2})$/D', $s, $m)) return null;
    $y = (int)$m[1]; $mo = (int)$m[2]; $d = (int)$m[3];
    if ($y < 1 || $y > 9999) return null;
    if ($mo < 1 || $mo > 12) return null;
    if ($d < 1 || $d > daysInMonth($y, $mo)) return null;
    return [$y, $mo, $d];
}

// Days since 0001-01-01 (which is day 0). Range: 0 .. 3652058
function toDays(int $y, int $m, int $d): int {
    $days = 0;
    // days in years before $y
    $y1 = $y - 1;
    $days += $y1 * 365;
    $days += intdiv($y1, 4) - intdiv($y1, 100) + intdiv($y1, 400);
    for ($i = 1; $i < $m; $i++) {
        $days += daysInMonth($y, $i);
    }
    $days += $d - 1;
    return $days;
}

function fromDays(int $n): ?array {
    if ($n < 0 || $n > 3652058) return null;
    // approximate year
    $y = intdiv($n, 366) + 1;
    if ($y < 1) $y = 1;
    if ($y > 9999) $y = 9999;
    while (true) {
        $start = toDays($y, 1, 1);
        if ($start > $n) { $y--; continue; }
        $nextStart = ($y < 9999) ? toDays($y + 1, 1, 1) : 3652059;
        if ($n < $nextStart) break;
        $y++;
        if ($y > 9999) return null;
    }
    $rem = $n - toDays($y, 1, 1);
    $m = 1;
    while (true) {
        $dim = daysInMonth($y, $m);
        if ($rem < $dim) break;
        $rem -= $dim;
        $m++;
    }
    return [$y, $m, $rem + 1];
}

function fmt(array $d): string {
    return sprintf('%04d-%02d-%02d', $d[0], $d[1], $d[2]);
}

$weekdays = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];

$lines = [];
while (($line = fgets(STDIN)) !== false) {
    $lines[] = $line;
}

$out = [];
foreach ($lines as $raw) {
    $line = rtrim($raw, "\r\n");
    if (trim($line) === '') continue;

    // Tokenize by single spaces strictly
    $tokens = explode(' ', $line);
    if (count($tokens) < 3) { $out[] = 'ERR'; continue; }

    if ($tokens[0] === 'weekday') {
        if (count($tokens) !== 2) { $out[] = 'ERR'; continue; }
        $d = parseDate($tokens[1]);
        if ($d === null) { $out[] = 'ERR'; continue; }
        $n = toDays($d[0], $d[1], $d[2]);
        // 0001-01-01 is Monday (proleptic Gregorian)
        $w = $n % 7;
        $out[] = $weekdays[$w];
        continue;
    }

    if (count($tokens) !== 3) { $out[] = 'ERR'; continue; }
    $op = $tokens[1];
    if ($op === '+') {
        $d = parseDate($tokens[0]);
        if ($d === null) { $out[] = 'ERR'; continue; }
        $ns = $tokens[2];
        if (!preg_match('/^-?\d+$/D', $ns)) { $out[] = 'ERR'; continue; }
        if (strlen(ltrim($ns, '-')) > 10) { $out[] = 'ERR'; continue; }
        $n = (int)$ns;
        $base = toDays($d[0], $d[1], $d[2]);
        $res = fromDays($base + $n);
        $out[] = $res === null ? 'ERR' : fmt($res);
        continue;
    }
    if ($op === '-') {
        $d1 = parseDate($tokens[0]);
        $d2 = parseDate($tokens[2]);
        if ($d1 === null || $d2 === null) { $out[] = 'ERR'; continue; }
        $n1 = toDays($d1[0], $d1[1], $d1[2]);
        $n2 = toDays($d2[0], $d2[1], $d2[2]);
        $out[] = (string)($n1 - $n2);
        continue;
    }
    $out[] = 'ERR';
}

echo implode("\n", $out);
if (!empty($out)) echo "\n";
exit(0);
