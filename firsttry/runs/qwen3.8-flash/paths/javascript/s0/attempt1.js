'use strict';

const MOD = 1000000007n;
const INF = Infinity;

function solve() {
    let input = '';
    const fs = require('fs');
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        return;
    }

    const tokens = input.split(/\s+/).filter(t => t.length > 0);
    if (tokens.length === 0) return;

    let idx = 0;
    function nextInt() {
        return parseInt(tokens[idx++], 10);
    }

    const N = nextInt();
    const M = nextInt();

    // Adjacency list: adj[u] = array of [v, w]
    const adj = new Array(N + 1);
    for (let i = 1; i <= N; i++) {
        adj[i] = [];
    }

    for (let i = 0; i < M; i++) {
        const u = nextInt();
        const v = nextInt();
        const w = nextInt();
        adj[u].push([v, w]);
    }

    const Q = nextInt();
    const queries = [];
    for (let i = 0; i < Q; i++) {
        const s = nextInt();
        const t = nextInt();
        queries.push([s, t]);
    }

    // Dijkstra with path counting
    function dijkstra(start, target) {
        const dist = new Float64Array(N + 1).fill(INF);
        const count = new BigUint64Array(N + 1); // will use modulo arithmetic manually
        
        // We need to track counts modulo MOD. Using regular numbers might lose precision.
        // Since MOD is ~1e9, and we add up many paths, we should use BigInt or careful modular addition.
        // Let's use an array of Numbers but perform mod at each step carefully.
        // Actually, number of shortest paths can be huge. Use BigInt for counts? 
        // Or store as Number and do % MOD after each addition. That works since a+b < 2*MOD fits in double exactly? 
        // No, intermediate sums before mod could overflow safe integer range if not done carefully.
        // Best: keep counts as Number, always apply % MOD after every addition.
        
        const cnt = new Array(N + 1).fill(0);
        
        dist[start] = 0;
        cnt[start] = 1;
        
        // Min-heap priority queue using binary heap implementation for efficiency
        // Each entry: [distance, node]
        const heap = [];
        
        function push(d, node) {
            heap.push([d, node]);
            let i = heap.length - 1;
            while (i > 0) {
                const parent = (i - 1) >> 1;
                if (heap[parent][0] <= heap[i][0]) break;
                [heap[parent], heap[i]] = [heap[i], heap[parent]];
                i = parent;
            }
        }
        
        function pop() {
            if (heap.length === 0) return null;
            const top = heap[0];
            const last = heap.pop();
            if (heap.length > 0) {
                heap[0] = last;
                let i = 0;
                const n = heap.length;
                while (true) {
                    let smallest = i;
                    const left = 2 * i + 1;
                    const right = 2 * i + 2;
                    if (left < n && heap[left][0] < heap[smallest][0]) smallest = left;
                    if (right < n && heap[right][0] < heap[smallest][0]) smallest = right;
                    if (smallest === i) break;
                    [heap[i], heap[smallest]] = [heap[smallest], heap[i]];
                    i = smallest;
                }
            }
            return top;
        }
        
        push(0, start);
        
        while (heap.length > 0) {
            const [d, u] = pop();
            
            if (d > dist[u]) continue;
            
            // Early exit if we reached the target and all remaining entries are >= d
            // But there might be other nodes at same distance that contribute to different paths? 
            // No, once we pop a node with final distance, its count is finalized only if no more equal-distance updates can come.
            // In standard Dijkstra with non-negative weights, when we pop a node, its shortest distance is confirmed.
            // However, multiple edges/nodes with same distance may still update counts for neighbors.
            // We cannot early-exit on popping target unless we know no more paths of same length exist through other nodes.
            // So we process until heap empty or we've processed all nodes with dist <= dist[target]? 
            // Actually simpler: just run full Dijkstra from start. N=3000, M=10000, Q<=10 so it's fine.
            
            for (const [v, w] of adj[u]) {
                const nd = d + w;
                if (nd < dist[v]) {
                    dist[v] = nd;
                    cnt[v] = cnt[u];
                    push(nd, v);
                } else if (nd === dist[v]) {
                    cnt[v] = (cnt[v] + cnt[u]) % MOD;
                }
            }
        }
        
        if (dist[target] === INF) {
            return [-1, 0];
        }
        return [dist[target], cnt[target]];
    }
    
    const outputLines = [];
    for (const [s, t] of queries) {
        const result = dijkstra(s, t);
        outputLines.push(`${result[0]} ${result[1]}`);
    }
    
    process.stdout.write(outputLines.join('\n') + '\n');
}

solve();
