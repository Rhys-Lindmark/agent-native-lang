<?php

$lines = [];
$raw = stream_get_contents(STDIN);
if ($raw !== false && $raw !== '') {
    $parts = explode("\n", $raw);
    // If the content ends with a newline, the last element is an empty string
    // that does not correspond to an actual line. Remove it.
    if (substr($raw, -1) === "\n") {
        array_pop($parts);
    }
    $lines = $parts;
}

$numbers = [];
$count = count($lines);

for ($i = 0; $i < $count; $i++) {
    $line = $lines[$i];
    if ($line === '') {
        continue;
    }
    // Validate: optional '-' followed by one or more digits
    if (!preg_match('/^-?[0-9]+$/', $line)) {
        echo "ERR " . ($i + 1) . "\n";
        exit(0);
    }
    // Check range. Use string comparison to avoid overflow on big values.
    $neg = $line[0] === '-';
    $digits = $neg ? substr($line, 1) : $line;
    // Strip leading zeros for range check
    $digits = ltrim($digits, '0');
    if ($digits === '') {
        $digits = '0';
    }
    $limit = '1000000000';
    $tooBig = false;
    if (strlen($digits) > strlen($limit)) {
        $tooBig = true;
    } elseif (strlen($digits) === strlen($limit) && strcmp($digits, $limit) > 0) {
        $tooBig = true;
    }
    if ($tooBig) {
        echo "ERR " . ($i + 1) . "\n";
        exit(0);
    }
    $val = (int)$line;
    $numbers[] = $val;
}

if (count($numbers) === 0) {
    echo "EMPTY\n";
    exit(0);
}

$sum = 0;
foreach ($numbers as $v) {
    $sum += $v;
}
$n = count($numbers);
sort($numbers);
$min = $numbers[0];
$max = $numbers[$n - 1];
$median = $numbers[intdiv($n - 1, 2)];

// Mean as reduced fraction sum/n
$p = $sum;
$q = $n;
$g = gcd(abs($p), $q);
$p = intdiv($p, $g);
$q = intdiv($q, $g);
if ($q < 0) {
    $p = -$p;
    $q = -$q;
}

echo "sum $sum\n";
echo "min $min max $max\n";
echo "median $median\n";
echo "mean $p/$q\n";

function gcd(int $a, int $b): int {
    while ($b !== 0) {
        $t = $a % $b;
        $a = $b;
        $b = $t;
    }
    return $a === 0 ? 1 : $a;
}
