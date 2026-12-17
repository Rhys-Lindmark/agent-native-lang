<?php

function fail(): void {
    echo "ERR\n";
    exit(0);
}

$input = stream_get_contents(STDIN);
if ($input === false) {
    fail();
}

// Split into lines, keeping track of content. We only need the first R+1 lines.
// But first line must be well-formed: "R C".
$lines = preg_split("/\r\n|\n|\r/", $input);
if ($lines === false || count($lines) === 0) {
    fail();
}

$first = $lines[0];
if (!preg_match('/^(\d+) (\d+)$/', $first, $m)) {
    fail();
}

$R = (int)$m[1];
$C = (int)$m[2];

if ($R < 1 || $R > 300 || $C < 1 || $C > 300) {
    fail();
}

// We need R rows after the first line.
if (count($lines) < $R + 1) {
    fail();
}

$grid = [];
$startPos = null;
$endPos = null;
$startCount = 0;
$endCount = 0;

for ($i = 0; $i < $R; $i++) {
    $row = $lines[$i + 1];
    if (strlen($row) !== $C) {
        fail();
    }
    // Validate characters
    for ($j = 0; $j < $C; $j++) {
        $ch = $row[$j];
        if ($ch !== '.' && $ch !== '#' && $ch !== 'S' && $ch !== 'E') {
            fail();
        }
        if ($ch === 'S') {
            $startCount++;
            $startPos = [$i, $j];
        } elseif ($ch === 'E') {
            $endCount++;
            $endPos = [$i, $j];
        }
    }
    $grid[] = $row;
}

if ($startCount !== 1 || $endCount !== 1) {
    fail();
}

// BFS
$dist = array_fill(0, $R, array_fill(0, $C, -1));
[$sr, $sc] = $startPos;
[$er, $ec] = $endPos;

$dist[$sr][$sc] = 0;
$queue = [[$sr, $sc]];
$head = 0;

$dirs = [[-1, 0], [1, 0], [0, -1], [0, 1]];

while ($head < count($queue)) {
    [$r, $c] = $queue[$head++];
    if ($r === $er && $c === $ec) {
        break;
    }
    $d = $dist[$r][$c];
    foreach ($dirs as [$dr, $dc]) {
        $nr = $r + $dr;
        $nc = $c + $dc;
        if ($nr < 0 || $nr >= $R || $nc < 0 || $nc >= $C) {
            continue;
        }
        if ($grid[$nr][$nc] === '#') {
            continue;
        }
        if ($dist[$nr][$nc] !== -1) {
            continue;
        }
        $dist[$nr][$nc] = $d + 1;
        $queue[] = [$nr, $nc];
    }
}

echo $dist[$er][$ec] . "\n";
exit(0);
