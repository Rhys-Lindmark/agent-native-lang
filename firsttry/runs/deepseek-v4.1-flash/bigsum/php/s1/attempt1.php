<?php

$sum = 0;
$prefix = 0;
$maxPrefix = 0;

while (($line = fgets(STDIN)) !== false) {
    $line = trim($line);
    if ($line === '') {
        continue;
    }
    $x = (int)$line;
    $sum += $x;
    $prefix += $x;
    if ($prefix > $maxPrefix) {
        $maxPrefix = $prefix;
    }
}

echo $sum . "\n";
echo $maxPrefix . "\n";
exit(0);
