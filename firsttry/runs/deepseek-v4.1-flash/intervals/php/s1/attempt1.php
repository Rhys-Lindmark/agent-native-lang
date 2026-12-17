<?php

$lines = file('php://stdin', FILE_IGNORE_NEW_LINES);
$n = (int)trim($lines[0] ?? '0');

if ($n <= 0) {
    exit(0);
}

$intervals = [];
for ($i = 1; $i <= $n; $i++) {
    $parts = preg_split('/\s+/', trim($lines[$i] ?? ''));
    $a = (int)$parts[0];
    $b = (int)$parts[1];
    $intervals[] = [$a, $b];
}

usort($intervals, function ($x, $y) {
    return $x[0] <=> $y[0];
});

$merged = [];
$cur = $intervals[0];
$count = count($intervals);

for ($i = 1; $i < $count; $i++) {
    $next = $intervals[$i];
    if ($next[0] <= $cur[1] + 1) {
        if ($next[1] > $cur[1]) {
            $cur[1] = $next[1];
        }
    } else {
        $merged[] = $cur;
        $cur = $next;
    }
}
$merged[] = $cur;

$out = '';
foreach ($merged as $m) {
    $out .= $m[0] . ' ' . $m[1] . "\n";
}
echo $out;

exit(0);
