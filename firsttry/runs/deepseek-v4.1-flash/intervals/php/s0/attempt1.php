<?php
// Read all input from stdin
$input = stream_get_contents(STDIN);
$lines = preg_split('/\r\n|\r|\n/', trim($input));

if (empty($lines) || $lines[0] === '') {
    exit(0);
}

$n = (int)$lines[0];
if ($n < 0 || $n > 100000) {
    echo "ERR\n";
    exit(0);
}

if ($n === 0) {
    exit(0);
}

$intervals = [];
for ($i = 1; $i <= $n; $i++) {
    if (!isset($lines[$i])) {
        echo "ERR\n";
        exit(0);
    }
    $parts = preg_split('/\s+/', trim($lines[$i]));
    if (count($parts) < 2) {
        echo "ERR\n";
        exit(0);
    }
    $a = (int)$parts[0];
    $b = (int)$parts[1];
    if ($a > $b) {
        echo "ERR\n";
        exit(0);
    }
    $intervals[] = [$a, $b];
}

// Sort by start, then end
usort($intervals, function ($x, $y) {
    if ($x[0] === $y[0]) {
        return $x[1] <=> $y[1];
    }
    return $x[0] <=> $y[0];
});

$merged = [];
$current = $intervals[0];

for ($i = 1; $i < count($intervals); $i++) {
    $next = $intervals[$i];
    // Merge if overlapping or adjacent (next start <= current end + 1)
    if ($next[0] <= $current[1] + 1) {
        if ($next[1] > $current[1]) {
            $current[1] = $next[1];
        }
    } else {
        $merged[] = $current;
        $current = $next;
    }
}
$merged[] = $current;

$out = [];
foreach ($merged as $iv) {
    $out[] = $iv[0] . ' ' . $iv[1];
}
echo implode("\n", $out);
if (count($out) > 0) {
    echo "\n";
}

exit(0);
