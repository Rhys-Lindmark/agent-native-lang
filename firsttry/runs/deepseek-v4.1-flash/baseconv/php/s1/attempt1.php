<?php

function parseBase(string $s): ?int {
    if ($s === '' || !preg_match('/^[0-9]+$/', $s)) return null;
    if (strlen($s) > 1 && $s[0] === '0') return null;
    // no leading zeros; but "0" itself would be invalid since base must be 2..36
    if ($s === '0') return null;
    // avoid overflow when converting
    if (strlen($s) > 2) return null; // bases max 36, so 2 digits max
    $v = (int)$s;
    if ($v < 2 || $v > 36) return null;
    return $v;
}

function digitValue(string $c): ?int {
    $o = ord($c);
    if ($o >= 48 && $o <= 57) return $o - 48; // 0-9
    if ($o >= 65 && $o <= 90) return $o - 65 + 10; // A-Z
    if ($o >= 97 && $o <= 122) return $o - 97 + 10; // a-z
    return null;
}

function toBaseString(string $decimal, int $base): string {
    if ($decimal === '0') return '0';
    $digits = '0123456789abcdefghijklmnopqrstuvwxyz';
    $result = '';
    // repeated division on decimal string
    while ($decimal !== '0') {
        $rem = 0;
        $quotient = '';
        $len = strlen($decimal);
        for ($i = 0; $i < $len; $i++) {
            $cur = $rem * 10 + (ord($decimal[$i]) - 48);
            $q = intdiv($cur, $base);
            $rem = $cur % $base;
            if ($quotient !== '' || $q !== 0) {
                $quotient .= chr($q + 48);
            }
        }
        $result = $digits[$rem] . $result;
        $decimal = $quotient === '' ? '0' : $quotient;
    }
    return $result;
}

function compareDecimal(string $a, string $b): int {
    // compare non-negative decimal strings without leading zeros
    $la = strlen($a); $lb = strlen($b);
    if ($la !== $lb) return $la <=> $lb;
    return strcmp($a, $b) <=> 0;
}

$LIMIT = '18446744073709551616'; // 2^64

$stdin = fopen('php://stdin', 'r');
$stdout = fopen('php://stdout', 'w');

while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    $tokens = explode(' ', $line);
    if (count($tokens) !== 3) {
        fwrite($stdout, "ERR\n");
        continue;
    }
    [$fs, $ts, $ds] = $tokens;

    $F = parseBase($fs);
    $T = parseBase($ts);
    if ($F === null || $T === null) {
        fwrite($stdout, "ERR\n");
        continue;
    }

    if ($ds === '') {
        fwrite($stdout, "ERR\n");
        continue;
    }

    // validate digits and compute value in base F as decimal string
    $value = '0';
    $valid = true;
    $len = strlen($ds);
    for ($i = 0; $i < $len; $i++) {
        $dv = digitValue($ds[$i]);
        if ($dv === null || $dv >= $F) {
            $valid = false;
            break;
        }
        // value = value * F + dv, using string arithmetic
        // multiply decimal string by F
        $carry = 0;
        $newVal = '';
        for ($j = strlen($value) - 1; $j >= 0; $j--) {
            $prod = (ord($value[$j]) - 48) * $F + $carry;
            $newVal = chr(($prod % 10) + 48) . $newVal;
            $carry = intdiv($prod, 10);
        }
        while ($carry > 0) {
            $newVal = chr(($carry % 10) + 48) . $newVal;
            $carry = intdiv($carry, 10);
        }
        // add dv
        $carry = $dv;
        $k = strlen($newVal) - 1;
        $res = '';
        while ($k >= 0 || $carry > 0) {
            $d = ($k >= 0 ? (ord($newVal[$k]) - 48) : 0) + $carry;
            $res = chr(($d % 10) + 48) . $res;
            $carry = intdiv($d, 10);
            $k--;
        }
        // strip leading zeros
        $res = ltrim($res, '0');
        if ($res === '') $res = '0';
        $value = $res;
    }

    if (!$valid) {
        fwrite($stdout, "ERR\n");
        continue;
    }

    if (compareDecimal($value, $LIMIT) >= 0) {
        fwrite($stdout, "OVERFLOW\n");
        continue;
    }

    fwrite($stdout, toBaseString($value, $T) . "\n");
}

fclose($stdin);
fclose($stdout);
exit(0);
