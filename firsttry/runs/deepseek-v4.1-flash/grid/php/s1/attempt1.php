<?php

$stdin = file_get_contents('php://stdin');
$lines = explode("\n", $stdin);

$first = $lines[0] ?? '';
if (!preg_match('/^(\d+) (\d+)$/', $first, $m)) {
    echo "ERR\n";
    exit(0);
}
$R = (int)$m[1];
$C = (int)$m[2];

if ($R < 1 || $R > 300 || $C < 1 || $C > 300) {
    echo "ERR\n";
    exit(0);
}

$grid = [];
$sCount = 0;
$eCount = 0;
$sPos = null;
$ePos = null;

for ($i = 0; $i < $R; $i++) {
    $row = $lines[$i + 1] ?? null;
    if ($row === null) {
        echo "ERR\n";
        exit(0);
    }
    // remove trailing \r if present
    if (substr($row, -1) === "\r") {
        $row = substr($row, 0, -1);
    }
    if (strlen($row) !== $C) {
        echo "ERR\n";
        exit(0);
    }
    if (preg_match('/[^.#SE]/', $row)) {
        echo "ERR\n";
        exit(0);
    }
    for ($j = 0; $j < $C; $j++) {
        $ch = $row[$j];
        if ($ch === 'S') {
            $sCount++;
            $sPos = [$i, $j];
        } elseif ($ch === 'E') {
            $eCount++;
            $ePos = [$i, $j];
        }
    }
    $grid[] = $row;
}

if ($sCount !== 1 || $eCount !== 1) {
    echo "ERR\n";
    exit(0);
}

// BFS
$dist = array_fill(0, $R, array_fill(0, $C, -1));
[$sr, $sc] = $sPos;
[$er, $ec] = $ePos;
$dist[$sr][$sc] = 0;
$queue = [[$sr, $sc]];
$head = 0;

$dr = [-1, 1, 0, 0];
$dc = [0, 0, -1, 1];

while ($head < count($queue)) {
    [$r, $c] = $queue[$head++];
    if ($r === $er && $c === $ec) {
        break;
    }
    for ($k = 0; $k < 4; $k++) {
        $nr = $r + $dr[$k];
        $nc = $c + $dc[$k];
        if ($nr < 0 || $nr >= $R || $nc < 0 || $nc >= $C) continue;
        if ($grid[$nr][$nc] === '#') continue;
        if ($dist[$nr][$nc] !== -1) continue;
        $dist[$nr][$nc] = $dist[$r][$c] + 1;
        $queue[] = [$nr, $nc];
    }
}

echo $dist[$er][$ec] . "\n";
exit(0);
