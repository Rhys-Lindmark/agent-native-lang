<?php

$lines = file('php://stdin', FILE_IGNORE_NEW_LINES);
if ($lines === false) {
    $lines = [];
}

$deps = [];      // name => set of dependencies
$allNames = [];  // name => true

foreach ($lines as $line) {
    $line = trim($line);
    if ($line === '') {
        continue;
    }
    $parts = explode(':', $line, 2);
    $name = trim($parts[0]);
    if ($name === '') {
        continue;
    }
    if (!isset($deps[$name])) {
        $deps[$name] = [];
    }
    $allNames[$name] = true;
    if (isset($parts[1])) {
        $depStr = trim($parts[1]);
        if ($depStr !== '') {
            foreach (preg_split('/\s+/', $depStr) as $dep) {
                if ($dep === '') {
                    continue;
                }
                $deps[$name][$dep] = true;
                $allNames[$dep] = true;
                if (!isset($deps[$dep])) {
                    $deps[$dep] = [];
                }
            }
        }
    }
}

if (empty($allNames)) {
    exit(0);
}

// Kahn's algorithm with lexicographic min-heap
$indegree = [];
foreach ($allNames as $n => $_) {
    $indegree[$n] = 0;
}
foreach ($deps as $n => $set) {
    $indegree[$n] = count($set);
}

// Build reverse adjacency: dep -> list of dependents
$dependents = [];
foreach ($allNames as $n => $_) {
    $dependents[$n] = [];
}
foreach ($deps as $n => $set) {
    foreach ($set as $d => $_) {
        $dependents[$d][] = $n;
    }
}

// Min-heap on name (byte comparison)
$heap = new SplMinHeap();
foreach ($indegree as $n => $deg) {
    if ($deg === 0) {
        $heap->insert($n);
    }
}

$order = [];
while (!$heap->isEmpty()) {
    $n = $heap->extract();
    $order[] = $n;
    foreach ($dependents[$n] as $m) {
        $indegree[$m]--;
        if ($indegree[$m] === 0) {
            $heap->insert($m);
        }
    }
}

if (count($order) !== count($allNames)) {
    echo "CYCLE\n";
    exit(0);
}

foreach ($order as $n) {
    echo $n, "\n";
}

exit(0);
