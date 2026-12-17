<?php
declare(strict_types=1);

$MOD = 1000000007;

function main(): void {
    $data = stream_get_contents(STDIN);
    if ($data === false) { echo "ERR\n"; return; }
    $tokens = preg_split('/\s+/', trim($data));
    $idx = 0;
    $n = (int)$tokens[$idx++];
    $m = (int)$tokens[$idx++];

    $adj = array_fill(0, $n + 1, []);
    for ($i = 0; $i < $m; $i++) {
        $u = (int)$tokens[$idx++];
        $v = (int)$tokens[$idx++];
        $w = (int)$tokens[$idx++];
        $adj[$u][] = [$v, $w];
    }

    $q = (int)$tokens[$idx++];
    $out = [];

    // Cache results for identical (s,t) pairs
    $cache = [];

    for ($qi = 0; $qi < $q; $qi++) {
        $s = (int)$tokens[$idx++];
        $t = (int)$tokens[$idx++];
        $key = $s . ',' . $t;
        if (isset($cache[$key])) {
            $out[] = $cache[$key];
            continue;
        }

        if ($s === $t) {
            $res = "0 1";
            $cache[$key] = $res;
            $out[] = $res;
            continue;
        }

        // Dijkstra with path counting
        $INF = PHP_INT_MAX;
        $dist = array_fill(0, $n + 1, $INF);
        $cnt = array_fill(0, $n + 1, 0);
        $dist[$s] = 0;
        $cnt[$s] = 1;

        // Use SplPriorityQueue with negative priority (max-heap -> min)
        $pq = new SplPriorityQueue();
        $pq->setExtractFlags(SplPriorityQueue::EXTR_BOTH);
        $pq->insert([$s, 0], 0); // [node, distance], priority = -dist

        while (!$pq->isEmpty()) {
            $item = $pq->extract();
            [$node, $d] = $item['data'];
            $negd = $item['priority'];
            // Because priorities may collide, verify
            $d = -$negd;
            if ($d > $dist[$node]) continue;
            if ($d === $dist[$node]) {
                // process edges
            } else {
                continue;
            }

            foreach ($adj[$node] as [$v, $w]) {
                $nd = $d + $w;
                if ($nd < $dist[$v]) {
                    $dist[$v] = $nd;
                    $cnt[$v] = $cnt[$node];
                    $pq->insert([$v, $nd], -$nd);
                } elseif ($nd === $dist[$v]) {
                    $cnt[$v] = ($cnt[$v] + $cnt[$node]) % $MOD;
                }
            }
        }

        if ($dist[$t] === $INF) {
            $res = "-1 0";
        } else {
            $res = $dist[$t] . ' ' . $cnt[$t];
        }
        $cache[$key] = $res;
        $out[] = $res;
    }

    echo implode("\n", $out) . "\n";
}

main();
exit(0);
