<?php

$stdin = fopen('php://stdin', 'r');
$stdout = fopen('php://stdout', 'w');

$first = fgets($stdin);
if ($first === false) {
    exit(0);
}
$C = (int)trim($first);

// LRU cache using a doubly linked list implemented with arrays for O(1) ops.
// We use PHP arrays as ordered maps: insertion order tracked manually via linked list.

$map = [];        // key => node index
$nodes = [];      // index => ['key'=>, 'val'=>, 'prev'=>, 'next'=>]
$head = -1;       // most recently used
$tail = -1;       // least recently used
$nextIdx = 0;

function detach(int $idx): void {
    global $nodes, $head, $tail;
    $prev = $nodes[$idx]['prev'];
    $next = $nodes[$idx]['next'];
    if ($prev !== -1) {
        $nodes[$prev]['next'] = $next;
    } else {
        $head = $next;
    }
    if ($next !== -1) {
        $nodes[$next]['prev'] = $prev;
    } else {
        $tail = $prev;
    }
    $nodes[$idx]['prev'] = -1;
    $nodes[$idx]['next'] = -1;
}

function pushFront(int $idx): void {
    global $nodes, $head, $tail;
    $nodes[$idx]['prev'] = -1;
    $nodes[$idx]['next'] = $head;
    if ($head !== -1) {
        $nodes[$head]['prev'] = $idx;
    }
    $head = $idx;
    if ($tail === -1) {
        $tail = $idx;
    }
}

function moveToFront(int $idx): void {
    global $head;
    if ($head === $idx) return;
    detach($idx);
    pushFront($idx);
}

while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if ($line === '') continue;

    // Parse command
    $sp1 = strpos($line, ' ');
    if ($sp1 === false) continue;
    $cmd = substr($line, 0, $sp1);

    if ($cmd === 'GET') {
        $k = substr($line, $sp1 + 1);
        if (isset($map[$k])) {
            $idx = $map[$k];
            fwrite($stdout, $nodes[$idx]['val'] . "\n");
            moveToFront($idx);
        } else {
            fwrite($stdout, "-1\n");
        }
    } elseif ($cmd === 'PUT') {
        $rest = substr($line, $sp1 + 1);
        $sp2 = strpos($rest, ' ');
        if ($sp2 === false) continue;
        $k = substr($rest, 0, $sp2);
        $v = substr($rest, $sp2 + 1);

        if ($C === 0) {
            continue;
        }

        if (isset($map[$k])) {
            $idx = $map[$k];
            $nodes[$idx]['val'] = $v;
            moveToFront($idx);
        } else {
            // Evict if needed
            if (count($map) >= $C) {
                $evictIdx = $tail;
                $evictKey = $nodes[$evictIdx]['key'];
                detach($evictIdx);
                unset($map[$evictKey]);
                unset($nodes[$evictIdx]);
            }
            $idx = $nextIdx++;
            $nodes[$idx] = ['key' => $k, 'val' => $v, 'prev' => -1, 'next' => -1];
            $map[$k] = $idx;
            pushFront($idx);
        }
    }
}

exit(0);
