const fs = require('fs');

function solve() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const tokens = input.trim().split(/\s+/).map(Number);
    let idx = 0;
    
    if (tokens.length === 0) return;
    
    const N = tokens[idx++];
    const M = tokens[idx++];
    
    // Adjacency list: adj[u] = array of [v, w]
    const adj = new Array(N + 1);
    for (let i = 1; i <= N; i++) {
        adj[i] = [];
    }
    
    for (let i = 0; i < M; i++) {
        const u = tokens[idx++];
        const v = tokens[idx++];
        const w = tokens[idx++];
        adj[u].push([v, w]);
    }
    
    const Q = tokens[idx++];
    const queries = [];
    for (let i = 0; i < Q; i++) {
        const s = tokens[idx++];
        const t = tokens[idx++];
        queries.push([s, t]);
    }
    
    const MOD = 1000000007n;
    
    // For each query, run Dijkstra from s
    // Since Q <= 10 and N <= 3000, M <= 10000, this is feasible.
    // We need shortest path distance and count of shortest paths.
    
    function dijkstra(start) {
        const dist = new Array(N + 1).fill(Infinity);
        const count = new Array(N + 1).fill(0n);
        
        dist[start] = 0;
        count[start] = 1n;
        
        // Priority queue: [distance, node]
        // Using a simple binary heap implementation or sorting approach.
        // Given constraints, we can use a standard priority queue pattern.
        // Let's implement a min-heap.
        
        const heap = []; // elements: [dist, node]
        
        function push(d, node) {
            heap.push([d, node]);
            let i = heap.length - 1;
            while (i > 0) {
                const parent = Math.floor((i - 1) / 2);
                if (heap[parent][0] > heap[i][0]) {
                    [heap[parent], heap[i]] = [heap[i], heap[parent]];
                    i = parent;
                } else {
                    break;
                }
            }
        }
        
        function pop() {
            if (heap.length === 0) return null;
            const top = heap[0];
            const last = heap.pop();
            if (heap.length > 0) {
                heap[0] = last;
                let i = 0;
                while (true) {
                    let smallest = i;
                    const left = 2 * i + 1;
                    const right = 2 * i + 2;
                    if (left < heap.length && heap[left][0] < heap[smallest][0]) {
                        smallest = left;
                    }
                    if (right < heap.length && heap[right][0] < heap[smallest][0]) {
                        smallest = right;
                    }
                    if (smallest !== i) {
                        [heap[i], heap[smallest]] = [heap[smallest], heap[i]];
                        i = smallest;
                    } else {
                        break;
                    }
                }
            }
            return top;
        }
        
        push(0, start);
        
        while (heap.length > 0) {
            const [d, u] = pop();
            
            if (d > dist[u]) continue;
            
            for (const [v, w] of adj[u]) {
                const nd = d + w;
                if (nd < dist[v]) {
                    dist[v] = nd;
                    count[v] = count[u];
                    push(nd, v);
                } else if (nd === dist[v]) {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }
        
        return { dist, count };
    }
    
    // Precompute for all unique sources to avoid redundant work
    const sourceCache = {};
    
    const outputLines = [];
    
    for (const [s, t] of queries) {
        if (!sourceCache[s]) {
            sourceCache[s] = dijkstra(s);
        }
        
        const { dist, count } = sourceCache[s];
        
        if (dist[t] === Infinity) {
            outputLines.push('-1 0');
        } else {
            outputLines.push(`${dist[t]} ${count[t]}`);
        }
    }
    
    console.log(outputLines.join('\n'));
}

try {
    solve();
} catch (e) {
    console.error(e.message);
    process.exit(0);
}
