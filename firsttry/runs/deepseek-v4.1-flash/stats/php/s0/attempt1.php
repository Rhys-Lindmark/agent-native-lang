<?php

declare(strict_types=1);

$lines = [];
$data = stream_get_contents(STDIN);
if ($data !== false) {
    // Split preserving all lines; a trailing newline does not create an extra empty line
    if ($data === '') {
        $lines = [];
    } else {
        $lines = explode("\n", $data);
        if (count($lines) > 0 && end($lines) === '') {
            // Check if the data ended with newline
            if (substr($data, -1) === "\n") {
                array_pop($lines);
            }
        }
    }
}

$n = count($lines);
$values = [];
$invalidAt = 0;

for ($i = 0; $i < $n; $i++) {
    $line = $lines[$i];
    if ($line === '') {
        continue;
    }
    // Validate: optional -, then one or more digits only
    if (!preg_match('/^-?[0-9]+$/', $line)) {
        $invalidAt = $i + 1;
        break;
    }
    $neg = false;
    $digits = $line;
    if ($digits[0] === '-') {
        $neg = true;
        $digits = substr($digits, 1);
    }
    // Strip leading zeros for magnitude check
    $trimmed = ltrim($digits, '0');
    if ($trimmed === '') {
        $trimmed = '0';
    }
    // Compare against 1000000000
    $limit = '1000000000';
    if (strlen($trimmed) > strlen($limit) || (strlen($trimmed) === strlen($limit) && strcmp($trimmed, $limit) > 0)) {
        $invalidAt = $i + 1;
        break;
    }
    $val = (int)$line;
    // PHP int is 64-bit, safe here
    $values[] = $val;
}

if ($invalidAt > 0) {
    echo "ERR $invalidAt\n";
    exit(0);
}

if (count($values) === 0) {
    echo "EMPTY\n";
    exit(0);
}

// Sort
sort($values, SORT_NUMERIC);
$count = count($values);

// Sum (may exceed 32-bit, use PHP int which is 64-bit)
$sum = 0;
foreach ($values as $v) {
    $sum += $v;
}

$min = $values[0];
$max = $values[$count - 1];
$median = $values[intdiv($count - 1, 2)];

// Mean as reduced fraction sum/count
$p = $sum;
$q = $count;

// Reduce fraction; handle sign
function gcd(int $a, int $b): int {
    $a = abs($a);
    $b = abs($b);
    while ($b !== 0) {
        $t = $a % $b;
        $a = $b;
        $b = $t;
    }
    return $a;
}

$g = gcd($p, $q);
if ($g > 0) {
    $p = intdiv($p, $g);
    $q = intdiv($q, $g);
}
if ($q < 0) {
    $p = -$p;
    $q = -$q;
}

echo "sum $sum\n";
echo "min $min max $max\n";
echo "median $median\n";
echo "mean $p/$q\n";

exit(0);
