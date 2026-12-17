<?php

$lines = file('php://stdin', FILE_IGNORE_NEW_LINES);
if ($lines === false) {
    $lines = [];
}

$deps = [];      // name => set of dependency names
$allTasks = [];  // name => true

function addTask(string $name): void {
    global $deps, $allTasks;
    if (!isset($allTasks[$name])) {
        $allTasks[$name] = true;
        $deps[$name] = [];
    }
}

foreach ($lines as $line) {
    $line = trim($line);
    if ($line === '') {
        continue;
    }
    $colonPos = strpos($line, ':');
    if ($colonPos === false) {
        // Malformed line; treat whole line as a task with no deps? Task says form name: deps.
        // We'll treat it as a task name alone.
        $name = $line;
        addTask($name);
        continue;
    }
    $name = trim(substr($line, 0, $colonPos));
    $rest = trim(substr($line, $colonPos + 1));
    addTask($name);
    if ($rest !== '') {
        $parts = preg_split('/\s+/', $rest);
        foreach ($parts as $p) {
            if ($p === '') continue;
            addTask($p);
            $deps[$name][$p] = true;
        }
    }
}

// Build reverse adjacency: for each task, list of dependents
$dependents = [];
foreach ($allTasks as $t => $_) {
    $dependents[$t] = [];
}
$inDegree = [];
foreach ($allTasks as $t => $_) {
    $inDegree[$t] = count($deps[$t]);
    foreach ($deps[$t] as $d => $__) {
        $dependents[$d][] = $t;
    }
}

// Kahn's algorithm with min-heap (use array + sort each time, or SplMinHeap)
$heap = new SplMinHeap();
foreach ($inDegree as $t => $deg) {
    if ($deg === 0) {
        $heap->insert($t);
    }
}

$order = [];
while (!$heap->isEmpty()) {
    $t = $heap->extract();
    $order[] = $t;
    foreach ($dependents[$t] as $dep) {
        $inDegree[$dep]--;
        if ($inDegree[$dep] === 0) {
            $heap->insert($dep);
        }
    }
}

if (count($order) !== count($allTasks)) {
    echo "CYCLE\n";
} else {
    foreach ($order as $t) {
        echo $t, "\n";
    }
}

exit(0);
