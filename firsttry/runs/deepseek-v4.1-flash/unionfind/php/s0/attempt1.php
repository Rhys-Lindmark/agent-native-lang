<?php

$input = stream_get_contents(STDIN);
$lines = preg_split('/\r?\n/', $input);

$n = 0;
$idx = 0;
$count = count($lines);

// Read first non-empty line as N
while ($idx < $count) {
    $line = trim($lines[$idx]);
    $idx++;
    if ($line === '') continue;
    $n = (int)$line;
    break;
}

$parent = [];
$size = [];
for ($i = 1; $i <= $n; $i++) {
    $parent[$i] = $i;
    $size[$i] = 1;
}
$groupCount = $n;

function find(&$parent, $x) {
    while ($parent[$x] !== $x) {
        $parent[$x] = $parent[$parent[$x]];
        $x = $parent[$x];
    }
    return $x;
}

$out = [];

while ($idx < $count) {
    $line = $lines[$idx];
    $idx++;
    $line = trim($line);
    if ($line === '') continue;
    $tokens = explode(' ', $line);
    $cmd = $tokens[0];

    if ($cmd === 'U') {
        $a = (int)$tokens[1];
        $b = (int)$tokens[2];
        if ($a < 1 || $a > $n || $b < 1 || $b > $n) {
            $out[] = 'ERR';
            continue;
        }
        $ra = find($parent, $a);
        $rb = find($parent, $b);
        if ($ra !== $rb) {
            if ($size[$ra] < $size[$rb]) {
                $t = $ra; $ra = $rb; $rb = $t;
            }
            $parent[$rb] = $ra;
            $size[$ra] += $size[$rb];
            $groupCount--;
        }
    } elseif ($cmd === 'Q') {
        $a = (int)$tokens[1];
        $b = (int)$tokens[2];
        if ($a < 1 || $a > $n || $b < 1 || $b > $n) {
            $out[] = 'ERR';
            continue;
        }
        $ra = find($parent, $a);
        $rb = find($parent, $b);
        $out[] = ($ra === $rb) ? 'YES' : 'NO';
    } elseif ($cmd === 'S') {
        $a = (int)$tokens[1];
        if ($a < 1 || $a > $n) {
            $out[] = 'ERR';
            continue;
        }
        $ra = find($parent, $a);
        $out[] = (string)$size[$ra];
    } elseif ($cmd === 'C') {
        $out[] = (string)$groupCount;
    }
}

echo implode("\n", $out);
if (!empty($out)) echo "\n";

exit(0);
