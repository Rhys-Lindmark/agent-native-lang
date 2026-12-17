<?php

$stdin = fopen('php://stdin', 'r');
$pairs = [')' => '(', ']' => '[', '}' => '{', '>' => '<'];

while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if ($line === '') {
        continue;
    }

    $stack = []; // each entry: [char, column]
    $maxDepth = 0;
    $errCol = null;
    $len = strlen($line);

    for ($i = 0; $i < $len; $i++) {
        $ch = $line[$i];
        $col = $i + 1;

        if ($ch === '(' || $ch === '[' || $ch === '{' || $ch === '<') {
            $stack[] = [$ch, $col];
            $depth = count($stack);
            if ($depth > $maxDepth) {
                $maxDepth = $depth;
            }
        } elseif ($ch === ')' || $ch === ']' || $ch === '}' || $ch === '>') {
            if (empty($stack)) {
                $errCol = $col;
                break;
            }
            $top = $stack[count($stack) - 1];
            if ($top[0] !== $pairs[$ch]) {
                $errCol = $col;
                break;
            }
            array_pop($stack);
        }
    }

    if ($errCol !== null) {
        echo "ERR $errCol\n";
    } elseif (!empty($stack)) {
        $top = $stack[count($stack) - 1];
        echo "ERR {$top[1]}\n";
    } else {
        echo "OK $maxDepth\n";
    }
}

fclose($stdin);
exit(0);
