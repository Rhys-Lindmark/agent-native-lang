<?php
declare(strict_types=1);

$MOD = 1000000007;

function main(): void {
    $data = stream_get_contents(STDIN);
    if ($data === false || trim($data) === '') {
        return;
    }
    $tokens = preg_split('/\s+/', trim($data));
    $pos = 0;
    $N = (int)$tokens[$pos++];
    $M = (int)$tokens[$pos++];

    $adj = array_fill(0, $N + 1, []);
    for ($i = 0; $i < $M; $i++) {
        $u = (int)$tokens[$pos++];
        $v = (int)$tokens[$pos++];
        $w = (int)$tokens[$pos++];
        $adj[$u][] = [$v, $w];
    }

    $Q = (int)$tokens[$pos++];
    $queries = [];
    for ($i = 0; $i < $Q; $i++) {
        $s = (int)$tokens[$pos++];
        $t = (int)$tokens[$pos++];
        $queries[] = [$s, $t];
    }

    $out = [];
    foreach ($queries as [$s, $t]) {
        [$dist, $cnt] = dijkstra($N, $adj, $s, $t, $MOD);
        if ($dist === null) {
            $out[] = "-1 0";
        } else {
            $out[] = $dist . ' ' . $cnt;
        }
    }
    echo implode("\n", $out) . "\n";
}

function dijkstra(int $N, array $adj, int $s, int $t, int $MOD): array {
    $INF = PHP_INT_MAX;
    $dist = array_fill(0, $N + 1, $INF);
    $cnt = array_fill(0, $N + 1, 0);
    $settled = array_fill(0, $N + 1, false);

    $dist[$s] = 0;
    $cnt[$s] = 1;

    // Use SplPriorityQueue with max-heap; store negative distance to simulate min-heap.
    $pq = new SplPriorityQueue();
    $pq->setExtractFlags(SplPriorityQueue::EXTR_BOTH);
    $pq->insert($s, 0);

    while (!$pq->isEmpty()) {
        $node = $pq->extract();
        $u = $node['data'];
        $d = -$node['priority'];

        if ($settled[$u]) {
            continue;
        }
        // Lazy deletion: if d is greater than current dist, skip
        if ($d > $dist[$u]) {
            continue;
        }
        $settled[$u] = true;

        if ($u === $t) {
            // We can stop early, but counts for t are final since settled.
            break;
        }

        foreach ($adj[$u] as [$v, $w]) {
            if ($settled[$v]) {
                continue;
            }
            $nd = $dist[$u] + $w;
            if ($nd < $dist[$v]) {
                $dist[$v] = $nd;
                $cnt[$v] = $cnt[$u];
                $pq->insert($v, -$nd);
            } elseif ($nd === $dist[$v]) {
                $cnt[$v] = ($cnt[$v] + $cnt[$u]) % $MOD;
            }
        }
    }

    if ($dist[$t] === $INF) {
        return [null, 0];
    }
    return [$dist[$t], $cnt[$t]];
}

main();
