<?php

$stdin = STDIN;

$tasks = []; // name => ['p' => int, 'seq' => int]
$seqCounter = 0;

while (($line = fgets($stdin)) !== false) {
    $line = trim($line);
    if ($line === '') continue;
    $parts = explode(' ', $line);
    $cmd = $parts[0];

    if ($cmd === 'ADD') {
        $name = $parts[1];
        $p = (int)$parts[2];
        if (isset($tasks[$name])) {
            echo "ERR\n";
        } else {
            $tasks[$name] = ['p' => $p, 'seq' => $seqCounter++];
            echo "OK\n";
        }
    } elseif ($cmd === 'RUN') {
        if (count($tasks) === 0) {
            echo "IDLE\n";
        } else {
            $best = null;
            foreach ($tasks as $name => $info) {
                if ($best === null
                    || $info['p'] > $tasks[$best]['p']
                    || ($info['p'] === $tasks[$best]['p'] && $info['seq'] < $tasks[$best]['seq'])) {
                    $best = $name;
                }
            }
            unset($tasks[$best]);
            echo $best . "\n";
        }
    } elseif ($cmd === 'PEEK') {
        if (count($tasks) === 0) {
            echo "IDLE\n";
        } else {
            $best = null;
            foreach ($tasks as $name => $info) {
                if ($best === null
                    || $info['p'] > $tasks[$best]['p']
                    || ($info['p'] === $tasks[$best]['p'] && $info['seq'] < $tasks[$best]['seq'])) {
                    $best = $name;
                }
            }
            echo $best . "\n";
        }
    } elseif ($cmd === 'BOOST') {
        $name = $parts[1];
        $d = (int)$parts[2];
        if (!isset($tasks[$name])) {
            echo "ERR\n";
        } else {
            $tasks[$name]['p'] += $d;
            $tasks[$name]['seq'] = $seqCounter++;
            echo "OK\n";
        }
    } elseif ($cmd === 'COUNT') {
        echo count($tasks) . "\n";
    }
}

exit(0);
