<?php

const ROMAN_VALUES = [
    'M' => 1000,
    'CM' => 900,
    'D' => 500,
    'CD' => 400,
    'C' => 100,
    'XC' => 90,
    'L' => 50,
    'XL' => 40,
    'X' => 10,
    'IX' => 9,
    'V' => 5,
    'IV' => 4,
    'I' => 1,
];

function intToRoman(int $n): string {
    $result = '';
    foreach (ROMAN_VALUES as $sym => $val) {
        while ($n >= $val) {
            $result .= $sym;
            $n -= $val;
        }
    }
    return $result;
}

function romanToInt(string $s): ?int {
    $n = 0;
    $len = strlen($s);
    $i = 0;
    while ($i < $len) {
        $matched = false;
        if ($i + 1 < $len) {
            $two = substr($s, $i, 2);
            if (isset(ROMAN_VALUES[$two]) && strlen($two) === 2) {
                $n += ROMAN_VALUES[$two];
                $i += 2;
                $matched = true;
            }
        }
        if (!$matched) {
            $one = $s[$i];
            if (!isset(ROMAN_VALUES[$one]) || strlen($one) !== 1) {
                return null;
            }
            $n += ROMAN_VALUES[$one];
            $i += 1;
        }
    }
    return $n;
}

function isValidIntToken(string $s): bool {
    if ($s === '') return false;
    if (!ctype_digit($s)) return false;
    if (strlen($s) > 1 && $s[0] === '0') return false;
    return true;
}

function isValidRoman(string $s, ?int &$value = null): bool {
    if ($s === '') return false;
    if (!preg_match('/^[IVXLCDM]+$/', $s)) return false;
    $val = romanToInt($s);
    if ($val === null) return false;
    if ($val < 1 || $val > 3999) return false;
    if (intToRoman($val) !== $s) return false;
    $value = $val;
    return true;
}

$stdin = fopen('php://stdin', 'r');
if ($stdin === false) {
    exit(0);
}

while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if (trim($line) === '') {
        continue;
    }
    // tokens separated by single spaces
    $tokens = explode(' ', $line);
    $cmd = $tokens[0] ?? '';
    $out = 'ERR';

    if ($cmd === 'toroman' && count($tokens) === 2) {
        $arg = $tokens[1];
        if (isValidIntToken($arg)) {
            $n = (int)$arg;
            if ($n >= 1 && $n <= 3999) {
                $out = intToRoman($n);
            }
        }
    } elseif ($cmd === 'fromroman' && count($tokens) === 2) {
        $arg = $tokens[1];
        $val = null;
        if (isValidRoman($arg, $val)) {
            $out = (string)$val;
        }
    } elseif ($cmd === 'add' && count($tokens) === 3) {
        $v1 = null;
        $v2 = null;
        if (isValidRoman($tokens[1], $v1) && isValidRoman($tokens[2], $v2)) {
            $sum = $v1 + $v2;
            if ($sum >= 1 && $sum <= 3999) {
                $out = intToRoman($sum);
            }
        }
    }

    fwrite(STDOUT, $out . "\n");
}

fclose($stdin);
exit(0);
