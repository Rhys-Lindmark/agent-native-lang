<?php

$sum = "0";
$maxPrefix = "0";
$current = "0";

function addBig(string $a, string $b): string {
    $negA = $a[0] === '-';
    $negB = $b[0] === '-';
    $absA = $negA ? substr($a, 1) : $a;
    $absB = $negB ? substr($b, 1) : $b;

    if ($negA === $negB) {
        $res = addAbs($absA, $absB);
        if ($res !== "0" && $negA) {
            return "-" . $res;
        }
        return $res;
    }

    $cmp = cmpAbs($absA, $absB);
    if ($cmp === 0) {
        return "0";
    }
    if ($cmp > 0) {
        $res = subAbs($absA, $absB);
        return ($negA && $res !== "0") ? "-" . $res : $res;
    } else {
        $res = subAbs($absB, $absA);
        return ($negB && $res !== "0") ? "-" . $res : $res;
    }
}

function addAbs(string $a, string $b): string {
    $i = strlen($a) - 1;
    $j = strlen($b) - 1;
    $carry = 0;
    $res = "";
    while ($i >= 0 || $j >= 0 || $carry) {
        $d = $carry;
        if ($i >= 0) $d += (int)$a[$i--];
        if ($j >= 0) $d += (int)$b[$j--];
        $res = ($d % 10) . $res;
        $carry = intdiv($d, 10);
    }
    $res = ltrim($res, '0');
    return $res === "" ? "0" : $res;
}

function subAbs(string $a, string $b): string {
    // assumes a >= b
    $i = strlen($a) - 1;
    $j = strlen($b) - 1;
    $borrow = 0;
    $res = "";
    while ($i >= 0) {
        $d = (int)$a[$i--] - $borrow;
        if ($j >= 0) $d -= (int)$b[$j--];
        if ($d < 0) {
            $d += 10;
            $borrow = 1;
        } else {
            $borrow = 0;
        }
        $res = $d . $res;
    }
    $res = ltrim($res, '0');
    return $res === "" ? "0" : $res;
}

function cmpAbs(string $a, string $b): int {
    $la = strlen($a);
    $lb = strlen($b);
    if ($la !== $lb) return $la <=> $lb;
    return strcmp($a, $b) <=> 0;
}

function cmpBig(string $a, string $b): int {
    $negA = $a[0] === '-';
    $negB = $b[0] === '-';
    if ($negA !== $negB) {
        return $negA ? -1 : 1;
    }
    if ($negA) {
        $absA = substr($a, 1);
        $absB = substr($b, 1);
        return -cmpAbs($absA, $absB);
    }
    return cmpAbs($a, $b);
}

while (($line = fgets(STDIN)) !== false) {
    $line = trim($line);
    if ($line === '') continue;
    // validate integer
    if (!preg_match('/^-?\d+$/', $line)) {
        echo "ERR\n";
        exit(0);
    }
    // normalize (remove leading zeros, handle -0)
    $neg = $line[0] === '-';
    $digits = $neg ? substr($line, 1) : $line;
    $digits = ltrim($digits, '0');
    if ($digits === '') {
        $x = "0";
    } else {
        $x = $neg ? "-" . $digits : $digits;
    }

    $sum = addBig($sum, $x);
    $current = addBig($current, $x);
    if (cmpBig($current, $maxPrefix) > 0) {
        $maxPrefix = $current;
    }
}

echo $sum . "\n";
echo $maxPrefix . "\n";
exit(0);
