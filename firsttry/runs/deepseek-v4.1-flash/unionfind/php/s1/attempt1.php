<?php

$stdin = fopen('php://stdin', 'r');
$stdout = fopen('php://stdout', 'w');

$line = fgets($stdin);
if ($line === false) {
    exit(0);
}
$n = (int)trim($line);

$parent = array_fill(0, $n + 1, 0);
$size = array_fill(0, $n + 1, 0);
for ($i = 1; $i <= $n; $i++) {
    $parent[$i] = $i;
    $size[$i] = 1;
}
$groupCount = $n;

function findRoot(&$parent, $x) {
    $root = $x;
    while ($parent[$root] !== $root) {
        $root = $parent[$root];
    }
    while ($parent[$x] !== $root) {
        $next = $parent[$x];
        $parent[$x] = $root;
        $x = $next;
    }
    return $root;
}

while (($line = fgets($stdin)) !== false) {
    $line = trim($line);
    if ($line === '') {
        continue;
    }
    $tokens = explode(' ', $line);
    $cmd = $tokens[0];

    if ($cmd === 'U') {
        $a = (int)$tokens[1];
        $b = (int)$tokens[2];
        if ($a < 1 || $a > $n || $b < 1 || $b > $n) {
            fwrite($stdout, "ERR\n");
            continue;
        }
        $ra = findRoot($parent, $a);
        $rb = findRoot($parent, $b);
        if ($ra !== $rb) {
            if ($size[$ra] < $size[$rb]) {
                $tmp = $ra; $ra = $rb; $rb = $tmp;
            }
            $parent[$rb] = $ra;
            $size[$ra] += $size[$rb];
            $groupCount--;
        }
    } elseif ($cmd === 'Q') {
        $a = (int)$tokens[1];
        $b = (int)$tokens[2];
        if ($a < 1 || $a > $n || $b < 1 || $b > $n) {
            fwrite($stdout, "ERR\n");
            continue;
        }
        if (findRoot($parent, $a) === findRoot($parent, $b)) {
            fwrite($stdout, "YES\n");
        } else {
            fwrite($stdout, "NO\n");
        }
    } elseif ($cmd === 'S') {
        $a = (int)$tokens[1];
        if ($a < 1 || $a > $n) {
            fwrite($stdout, "ERR\n");
            continue;
        }
        $ra = findRoot($parent, $a);
        fwrite($stdout, $size[$ra] . "\n");
    } elseif ($cmd === 'C') {
        fwrite($stdout, $groupCount . "\n");
    }
}

exit(0);
