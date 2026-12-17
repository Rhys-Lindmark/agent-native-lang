<?php

$stdin = fopen('php://stdin', 'r');
if ($stdin === false) {
    fwrite(STDOUT, "ERR\n");
    exit(0);
}

$first = fgets($stdin);
if ($first === false) {
    exit(0);
}

$capacity = (int)trim($first);

// Doubly linked list implemented with arrays for O(1) operations.
// Nodes are indexed by integer ids.
$head = -1; // most recently used
$tail = -1; // least recently used

$prev = [];
$next = [];
$keyOf = [];
$valOf = [];
$nodeOfKey = [];
$nextNodeId = 0;

function detach($id) {
    global $prev, $next, $head, $tail;
    $p = $prev[$id];
    $n = $next[$id];
    if ($p !== -1) {
        $next[$p] = $n;
    } else {
        $head = $n;
    }
    if ($n !== -1) {
        $prev[$n] = $p;
    } else {
        $tail = $p;
    }
    $prev[$id] = -1;
    $next[$id] = -1;
}

function attachFront($id) {
    global $prev, $next, $head, $tail;
    $prev[$id] = -1;
    $next[$id] = $head;
    if ($head !== -1) {
        $prev[$head] = $id;
    }
    $head = $id;
    if ($tail === -1) {
        $tail = $id;
    }
}

while (($line = fgets($stdin)) !== false) {
    $line = trim($line);
    if ($line === '') {
        continue;
    }
    $parts = explode(' ', $line);
    $cmd = $parts[0];

    if ($cmd === 'GET') {
        $k = $parts[1] ?? '';
        if (isset($nodeOfKey[$k])) {
            $id = $nodeOfKey[$k];
            fwrite(STDOUT, $valOf[$id] . "\n");
            detach($id);
            attachFront($id);
        } else {
            fwrite(STDOUT, "-1\n");
        }
    } elseif ($cmd === 'PUT') {
        $k = $parts[1] ?? '';
        $v = $parts[2] ?? '';
        if ($capacity === 0) {
            continue;
        }
        if (isset($nodeOfKey[$k])) {
            $id = $nodeOfKey[$k];
            $valOf[$id] = $v;
            detach($id);
            attachFront($id);
        } else {
            if (count($nodeOfKey) >= $capacity) {
                $evict = $tail;
                if ($evict !== -1) {
                    $evictKey = $keyOf[$evict];
                    detach($evict);
                    unset($nodeOfKey[$evictKey], $prev[$evict], $next[$evict], $keyOf[$evict], $valOf[$evict]);
                }
            }
            $id = $nextNodeId++;
            $prev[$id] = -1;
            $next[$id] = -1;
            $keyOf[$id] = $k;
            $valOf[$id] = $v;
            $nodeOfKey[$k] = $id;
            attachFront($id);
        }
    }
}

exit(0);
