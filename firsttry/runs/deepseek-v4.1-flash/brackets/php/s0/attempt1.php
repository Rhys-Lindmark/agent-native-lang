<?php
$stdin = fopen('php://stdin', 'r');
$out = fopen('php://stdout', 'w');

$pairs = ['(' => ')', '[' => ']', '{' => '}', '<' => '>'];
$closers = [')' => '(', ']' => '[', '}' => '{', '>' => '<'];

while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if ($line === '') {
        continue;
    }

    $stack = [];      // each entry: [char, column]
    $maxDepth = 0;
    $errorCol = null;
    $len = strlen($line);

    for ($i = 0; $i < $len; $i++) {
        $ch = $line[$i];
        if (isset($pairs[$ch])) {
            $stack[] = [$ch, $i + 1];
            $depth = count($stack);
            if ($depth > $maxDepth) {
                $maxDepth = $depth;
            }
        } elseif (isset($closers[$ch])) {
            if (empty($stack)) {
                $errorCol = $i + 1;
                break;
            }
            $top = $stack[count($stack) - 1];
            if ($top[0] !== $closers[$ch]) {
                $errorCol = $i + 1;
                break;
            }
            array_pop($stack);
        }
    }

    if ($errorCol === null && !empty($stack)) {
        $top = $stack[count($stack) - 1];
        $errorCol = $top[1];
    }

    if ($errorCol !== null) {
        fwrite($out, "ERR $errorCol\n");
    } else {
        fwrite($out, "OK $maxDepth\n");
    }
}

fclose($stdin);
fclose($out);
exit(0);
