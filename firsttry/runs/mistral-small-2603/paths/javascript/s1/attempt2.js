const readline = require('readline');
const rl = readline.createInterface({ input: process.stdin, output: process.stdout, terminal: false });

let lines = [];
rl.on('line', line => lines.push(line.trim()));
rl.on('close', () => {
    const tokens = lines.join(' ').split(/\s+/).filter(t => t !== '');

    let idx = 0;
    const readNum = () => +tokens[idx++];
    const readArr = n => {
        const arr = [];
        for (let i = 0; i < n; i++) arr.push(readNum());
        return arr;
    };

    const N = readNum();
    const M = readNum();
    const edges = [];
    for (let i = 0; i < M; i++) {
        const u = readNum();
        const v = readNum();
        const w = readNum();
        edges.push([u, v, w]);
    }

    const Q = readNum();
    const queries = [];
    for (let i = 0; i < Q; i++) {
        const s = readNum();
        const t = readNum();
        queries.push([s, t]);
    }

    const MOD = 1000000007;
    const INF = 1e18;

    // Initialize distances and counts
    const dist = Array.from({ length: N + 1 }, () => new Map());
    const count = Array.from({ length: N + 1 }, () => new Map());

    for (let u = 1; u <= N; u++) {
        for (let v = 1; v <= N; v++) {
            dist[u].set(v, INF);
        }
        dist[u].set(u, 0);
        count[u].set(u, 1);
    }

    // Build adjacency list with parallel edges preserved
    const adj = Array.from({ length: N + 1 }, () => []);
    for (const [u, v, w] of edges) {
        adj[u].push([v, w]);
    }

    // Floyd-Warshall adapted for small N (up to 3000)
    // Use map iteration to avoid storing full NxN matrix
    for (let k = 1; k <= N; k++) {
        // Collect all nodes reachable from k
        const fromKDist = dist[k];
        const fromKCount = count[k];
        const fromKNodes = Array.from(fromKDist.keys()).filter(v => fromKDist.get(v) < INF);

        for (let u = 1; u <= N; u++) {
            if (dist[u].get(k) === INF) continue;
            for (const v of fromKNodes) {
                const newDist = dist[u].get(k) + fromKDist.get(v);
                if (newDist < dist[u].get(v)) {
                    dist[u].set(v, newDist);
                    count[u].set(v, (count[u].get(v) || 0) * fromKCount.get(v) % MOD);
                } else if (newDist === dist[u].get(v)) {
                    count[u].set(v, (count[u].get(v) + (count[u].get(v) || 0) * fromKCount.get(v)) % MOD);
                }
            }
        }
    }

    // Process queries
    for (const [s, t] of queries) {
        if (dist[s].get(t) === INF) {
            console.log('-1 0');
        } else {
            console.log(`${dist[s].get(t)} ${count[s].get(t)}`);
        }
    }

    process.exit(0);
});
