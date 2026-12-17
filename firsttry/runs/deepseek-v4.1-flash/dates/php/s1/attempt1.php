<?php

function isLeap(int $y): bool {
    return ($y % 4 === 0 && $y % 100 !== 0) || $y % 400 === 0;
}

function daysInMonth(int $y, int $m): int {
    static $dim = [31,28,31,30,31,30,31,31,30,31,30,31];
    if ($m === 2 && isLeap($y)) return 29;
    return $dim[$m - 1];
}

function parseDate(string $s): ?array {
    if (!preg_match('/^(\d{4})-(\d{2})-(\d{2})$/', $s, $m)) return null;
    $y = (int)$m[1]; $mo = (int)$m[2]; $d = (int)$m[3];
    if ($y < 1 || $y > 9999) return null;
    if ($mo < 1 || $mo > 12) return null;
    if ($d < 1 || $d > daysInMonth($y, $mo)) return null;
    return [$y, $mo, $d];
}

// Days since 0001-01-01 (day 0 = 0001-01-01). Range: 0 .. 3652058
function toDays(int $y, int $m, int $d): int {
    // days before year y
    $yy = $y - 1;
    $days = $yy * 365 + intdiv($yy, 4) - intdiv($yy, 100) + intdiv($yy, 400);
    static $cum = [0,31,59,90,120,151,181,212,243,273,304,334];
    $days += $cum[$m - 1];
    if ($m > 2 && isLeap($y)) $days += 1;
    $days += $d - 1;
    return $days;
}

function fromDays(int $n): ?array {
    // binary search year
    $lo = 1; $hi = 9999;
    while ($lo < $hi) {
        $mid = intdiv($lo + $hi + 1, 2);
        if (toDays($mid, 1, 1) <= $n) $lo = $mid; else $hi = $mid - 1;
    }
    $y = $lo;
    $rem = $n - toDays($y, 1, 1);
    $m = 1;
    while (true) {
        $dm = daysInMonth($y, $m);
        if ($rem < $dm) break;
        $rem -= $dm;
        $m++;
    }
    return [$y, $m, $rem + 1];
}

function fmt(array $d): string {
    return sprintf('%04d-%02d-%02d', $d[0], $d[1], $d[2]);
}

function weekdayName(int $n): string {
    // 0001-01-01 is Monday. day 0 -> Monday
    $names = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
    return $names[$n % 7];
}

$MIN_DAY = 0;
$MAX_DAY = toDays(9999, 12, 31);

$stdin = fopen('php://stdin', 'r');
$stdout = fopen('php://stdout', 'w');

while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if (trim($line) === '') continue;
    $parts = explode(' ', $line);
    $ok = true;
    $out = null;

    if (count($parts) === 3 && $parts[1] === '+') {
        $d = parseDate($parts[0]);
        if ($d === null || !preg_match('/^-?\d+$/', $parts[2])) {
            $ok = false;
        } else {
            $n = (int)$parts[2];
            $base = toDays($d[0], $d[1], $d[2]);
            $res = $base + $n;
            if ($res < $MIN_DAY || $res > $MAX_DAY) $ok = false;
            else {
                $r = fromDays($res);
                $out = fmt($r);
            }
        }
    } elseif (count($parts) === 3 && $parts[1] === '-') {
        $d1 = parseDate($parts[0]);
        $d2 = parseDate($parts[2]);
        if ($d1 === null || $d2 === null) $ok = false;
        else {
            $out = (string)(toDays($d1[0],$d1[1],$d1[2]) - toDays($d2[0],$d2[1],$d2[2]));
        }
    } elseif (count($parts) === 2 && $parts[0] === 'weekday') {
        $d = parseDate($parts[1]);
        if ($d === null) $ok = false;
        else {
            $out = weekdayName(toDays($d[0],$d[1],$d[2]));
        }
    } else {
        $ok = false;
    }

    fwrite($stdout, ($ok && $out !== null ? $out : 'ERR') . "\n");
}

exit(0);
