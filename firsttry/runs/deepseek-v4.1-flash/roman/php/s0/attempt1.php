<?php

function intToRoman(int $n): ?string {
    if ($n < 1 || $n > 3999) return null;
    $map = [
        1000 => 'M', 900 => 'CM', 500 => 'D', 400 => 'CD',
        100 => 'C', 90 => 'XC', 50 => 'L', 40 => 'XL',
        10 => 'X', 9 => 'IX', 5 => 'V', 4 => 'IV', 1 => 'I'
    ];
    $res = '';
    foreach ($map as $val => $sym) {
        while ($n >= $val) {
            $res .= $sym;
            $n -= $val;
        }
    }
    return $res;
}

function romanToInt(string $s): ?int {
    if ($s === '' || !preg_match('/^[IVXLCDM]+$/', $s)) return null;
    $map = ['I'=>1,'V'=>5,'X'=>10,'L'=>50,'C'=>100,'D'=>500,'M'=>1000];
    $len = strlen($s);
    $total = 0;
    for ($i = 0; $i < $len; $i++) {
        $cur = $map[$s[$i]];
        if ($i + 1 < $len && $map[$s[$i+1]] > $cur) {
            $total -= $cur;
        } else {
            $total += $cur;
        }
    }
    if ($total < 1 || $total > 3999) return null;
    // verify canonical
    if (intToRoman($total) !== $s) return null;
    return $total;
}

function isValidIntStr(string $s): bool {
    return $s !== '' && preg_match('/^[1-9][0-9]*$/', $s) === 1;
}

$stdin = fopen('php://stdin', 'r');
$stdout = fopen('php://stdout', 'w');

while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if (trim($line) === '') continue;
    $tokens = explode(' ', $line);
    $cmd = $tokens[0] ?? '';
    $out = 'ERR';

    if ($cmd === 'toroman' && count($tokens) === 2) {
        $arg = $tokens[1];
        if (isValidIntStr($arg)) {
            $n = (int)$arg;
            $r = intToRoman($n);
            if ($r !== null) $out = $r;
        }
    } elseif ($cmd === 'fromroman' && count($tokens) === 2) {
        $v = romanToInt($tokens[1]);
        if ($v !== null) $out = (string)$v;
    } elseif ($cmd === 'add' && count($tokens) === 3) {
        $a = romanToInt($tokens[1]);
        $b = romanToInt($tokens[2]);
        if ($a !== null && $b !== null) {
            $sum = $a + $b;
            $r = intToRoman($sum);
            if ($r !== null) $out = $r;
        }
    }

    fwrite($stdout, $out . "\n");
}

exit(0);
