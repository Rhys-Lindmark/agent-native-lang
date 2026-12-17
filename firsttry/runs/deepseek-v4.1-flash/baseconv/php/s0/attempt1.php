<?php

function parseBase(string $s): ?int {
    if ($s === '' || !preg_match('/^[0-9]+$/', $s)) return null;
    if (strlen($s) > 1 && $s[0] === '0') return null;
    $v = (int)$s;
    if ($v < 2 || $v > 36) return null;
    // check no overflow in int parse (shouldn't happen for reasonable input, but be safe)
    if ((string)$v !== $s) return null;
    return $v;
}

function digitVal(string $c): ?int {
    $o = ord($c);
    if ($o >= 48 && $o <= 57) return $o - 48;
    if ($o >= 65 && $o <= 90) return $o - 55;
    if ($o >= 97 && $o <= 122) return $o - 87;
    return null;
}

function toBase(int|string $value, int $base): string {
    // value is a non-negative integer < 2^64, may be represented as string if large
    if ($value === 0 || $value === '0') return '0';
    $digits = '0123456789abcdefghijklmnopqrstuvwxyz';
    $result = '';
    if (is_int($value)) {
        while ($value > 0) {
            $result = $digits[$value % $base] . $result;
            $value = intdiv($value, $base);
        }
    } else {
        // string big number division
        $num = $value;
        while ($num !== '0' && $num !== '') {
            $rem = 0;
            $q = '';
            $len = strlen($num);
            for ($i = 0; $i < $len; $i++) {
                $cur = $rem * 10 + (ord($num[$i]) - 48);
                $q .= chr(intdiv($cur, $base) + 48);
                $rem = $cur % $base;
            }
            $q = ltrim($q, '0');
            if ($q === '') $q = '0';
            $result = $digits[$rem] . $result;
            $num = $q;
        }
    }
    return $result;
}

function processLine(string $line): string {
    // tokens separated by single spaces; exactly three tokens
    $parts = explode(' ', $line);
    if (count($parts) !== 3) return 'ERR';
    [$fs, $ts, $d] = $parts;
    $f = parseBase($fs);
    if ($f === null) return 'ERR';
    $t = parseBase($ts);
    if ($t === null) return 'ERR';
    if ($d === '') return 'ERR';
    // validate digits
    $len = strlen($d);
    $vals = [];
    for ($i = 0; $i < $len; $i++) {
        $v = digitVal($d[$i]);
        if ($v === null || $v >= $f) return 'ERR';
        $vals[] = $v;
    }
    // compute value, checking overflow against 2^64
    // 2^64 = 18446744073709551616
    $limit = '18446744073709551616';
    // We'll accumulate as string decimal using base conversion to decimal, checking overflow.
    // Simpler: accumulate big integer as decimal string.
    $acc = '0';
    foreach ($vals as $v) {
        // acc = acc * f + v
        $acc = bigMulAdd($acc, $f, $v);
        if (cmpBig($acc, $limit) >= 0) return 'OVERFLOW';
    }
    // acc is decimal string of value
    // convert to base t
    if ($acc === '0') return '0';
    return toBase($acc, $t);
}

function bigMulAdd(string $num, int $mul, int $add): string {
    // num * mul + add, num is decimal string non-negative
    $result = '';
    $carry = $add;
    $len = strlen($num);
    for ($i = $len - 1; $i >= 0; $i--) {
        $cur = (ord($num[$i]) - 48) * $mul + $carry;
        $result = chr($cur % 10 + 48) . $result;
        $carry = intdiv($cur, 10);
    }
    while ($carry > 0) {
        $result = chr($carry % 10 + 48) . $result;
        $carry = intdiv($carry, 10);
    }
    $result = ltrim($result, '0');
    if ($result === '') $result = '0';
    return $result;
}

function cmpBig(string $a, string $b): int {
    $a = ltrim($a, '0'); if ($a === '') $a = '0';
    $b = ltrim($b, '0'); if ($b === '') $b = '0';
    if (strlen($a) !== strlen($b)) return strlen($a) < strlen($b) ? -1 : 1;
    return strcmp($a, $b) <=> 0;
}

$stdin = fopen('php://stdin', 'r');
$out = [];
while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if ($line === '') continue;
    $out[] = processLine($line);
}
fclose($stdin);
echo implode("\n", $out);
if (!empty($out)) echo "\n";
exit(0);
