import * as fs from 'fs';

const MOD = 1000000007n;

function solve(): void {
    const data = fs.readFileSync(0, 'utf8');
    const tokens = data.trim().split(/\s+/);
    let idx = 0;

    if (tokens.length === 0 || tokens[0] === '') {
        return;
    }

    const N = parseInt(tokens[idx++], 10);
    const M = parseInt(tokens[idx++], 10);

    interface Edge {
        to: number;
        w: number;
    }

    const adj: Edge[][] = Array.from({ length: N + 1 }, () => []);

    for (let i = 0; i < M; i++) {
        const u = parseInt(tokens[idx++], 10);
        const v = parseInt(tokens[idx++], 10);
        const w = parseInt(tokens[idx++], 10);
        adj[u].push({ to: v, w });
    }

    const Q = parseInt(tokens[idx++], 10);
    const queries: [number, number][] = [];
    for (let i = 0; i < Q; i++) {
        const s = parseInt(tokens[idx++], 10);
        const t = parseInt(tokens[idx++], 10);
        queries.push([s, t]);
    }

    // For each query, run Dijkstra from s
    const results: string[] = [];

    for (const [s, t] of queries) {
        // dist[v]: shortest distance from s to v
        // count[v]: number of shortest paths from s to v mod MOD
        const dist: bigint[] = new Array(N + 1).fill(BigInt(-1));
        const count: bigint[] = new Array(N + 1).fill(BigInt(0));

        // Priority queue: [distance, node]
        // We'll use a simple array-based heap or just sort. Given N=3000, a binary heap is fine.
        // Using an array and maintaining heap property manually for speed.
        
        type HeapItem = { d: bigint; v: number };
        const heap: HeapItem[] = [];

        function heapPush(item: HeapItem): void {
            heap.push(item);
            let i = heap.length - 1;
            while (i > 0) {
                const parent = (i - 1) >> 1;
                if (heap[parent].d <= heap[i].d) break;
                [heap[parent], heap[i]] = [heap[i], heap[parent]];
                i = parent;
            }
        }

        function heapPop(): HeapItem | undefined {
            if (heap.length === 0) return undefined;
            const top = heap[0];
            const last = heap.pop()!;
            if (heap.length > 0) {
                heap[0] = last;
                let i = 0;
                const len = heap.length;
                while (true) {
                    let smallest = i;
                    const left = 2 * i + 1;
                    const right = 2 * i + 2;
                    if (left < len && heap[left].d < heap[smallest].d) {
                        smallest = left;
                    }
                    if (right < len && heap[right].d < heap[smallest].d) {
                        smallest = right;
                    }
                    if (smallest === i) break;
                    [heap[smallest], heap[i]] = [heap[i], heap[smallest]];
                    i = smallest;
                }
            }
            return top;
        }

        dist[s] = BigInt(0);
        count[s] = BigInt(1);
        heapPush({ d: BigInt(0), v: s });

        while (heap.length > 0) {
            const { d, v } = heapPop()!;
            
            // If we already found a shorter path to v, skip
            if (d > dist[v]) continue;

            for (const edge of adj[v]) {
                const nd = d + BigInt(edge.w);
                const nv = edge.to;

                if (dist[nv] === BigInt(-1) || nd < dist[nv]) {
                    dist[nv] = nd;
                    count[nv] = count[v];
                    heapPush({ d: nd, v: nv });
                } else if (nd === dist[nv]) {
                    count[nv] = (count[nv] + count[v]) % MOD;
                }
            }
        }

        if (dist[t] === BigInt(-1)) {
            results.push("-1 0");
        } else {
            results.push(`${dist[t]} ${count[t]}`);
        }
    }

    process.stdout.write(results.join('\n') + '\n');
}

try {
    solve();
} catch (e) {
    console.error("ERR");
    process.exit(0);
}
process.exit(0);
