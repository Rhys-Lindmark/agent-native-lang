import * as fs from 'fs';

const MOD = 1000000007n;

function main(): void {
    const input = fs.readFileSync(0, 'utf8');
    const tokens = input.split(/\s+/).filter(s => s.length > 0);
    if (tokens.length === 0) return;

    let idx = 0;
    const N = parseInt(tokens[idx++]);
    const M = parseInt(tokens[idx++]);

    // Adjacency list: for each node u, list of [v, w]
    const adj: Array<Array<[number, number]>> = new Array(N + 1);
    for (let i = 0; i <= N; i++) {
        adj[i] = [];
    }

    for (let i = 0; i < M; i++) {
        const u = parseInt(tokens[idx++]);
        const v = parseInt(tokens[idx++]);
        const w = parseInt(tokens[idx++]);
        adj[u].push([v, w]);
    }

    const Q = parseInt(tokens[idx++]);
    const queries: Array<[number, number]> = [];
    for (let i = 0; i < Q; i++) {
        const s = parseInt(tokens[idx++]);
        const t = parseInt(tokens[idx++]);
        queries.push([s, t]);
    }

    const results: string[] = [];

    for (const [s, t] of queries) {
        if (s === t) {
            results.push("0 1");
            continue;
        }

        // Dijkstra with path counting
        // dist[v] = shortest distance from s to v
        // count[v] = number of shortest paths from s to v modulo MOD
        const dist: bigint[] = new Array(N + 1);
        const count: bigint[] = new Array(N + 1);
        const visited: boolean[] = new Array(N + 1);

        for (let i = 0; i <= N; i++) {
            dist[i] = -1n;
            count[i] = 0n;
            visited[i] = false;
        }

        dist[s] = 0n;
        count[s] = 1n;

        // Priority queue using array-based heap
        // We'll use a simple approach: since N is up to 3000 and M up to 10000,
        // we can use a binary heap. Let's implement a min-heap on (distance, node).
        type HeapEntry = { d: bigint; v: number };
        const heap: HeapEntry[] = [];

        function heapPush(entry: HeapEntry): void {
            heap.push(entry);
            let i = heap.length - 1;
            while (i > 0) {
                const parent = (i - 1) >> 1;
                if (heap[parent].d <= heap[i].d) break;
                [heap[parent], heap[i]] = [heap[i], heap[parent]];
                i = parent;
            }
        }

        function heapPop(): HeapEntry | undefined {
            if (heap.length === 0) return undefined;
            const top = heap[0];
            const last = heap.pop()!;
            if (heap.length > 0) {
                heap[0] = last;
                let i = 0;
                while (true) {
                    let smallest = i;
                    const left = 2 * i + 1;
                    const right = 2 * i + 2;
                    if (left < heap.length && heap[left].d < heap[smallest].d) {
                        smallest = left;
                    }
                    if (right < heap.length && heap[right].d < heap[smallest].d) {
                        smallest = right;
                    }
                    if (smallest === i) break;
                    [heap[smallest], heap[i]] = [heap[i], heap[smallest]];
                    i = smallest;
                }
            }
            return top;
        }

        heapPush({ d: 0n, v: s });

        while (heap.length > 0) {
            const { d, v } = heapPop()!;
            if (visited[v]) continue;
            visited[v] = true;

            if (v === t) {
                // We found the shortest path to t, but we need to ensure all nodes at same distance are processed?
                // Actually, in Dijkstra with path counting, once we pop t, its distance is final.
                // But counts might still be updated by other paths of the same length that haven't been processed yet?
                // No: when we pop a node, its distance is finalized. However, there could be multiple ways to reach
                // intermediate nodes with the same shortest distance. The standard approach processes nodes in order
                // of increasing distance. When we relax an edge from u to v, if dist[u] + w == dist[v], we add count[u] to count[v].
                // If dist[u] + w < dist[v], we update dist[v] and set count[v] = count[u].
                // Since we process nodes in non-decreasing order of distance, when we pop t, all nodes with distance < dist[t]
                // have been processed. Nodes with distance == dist[t] may not all have been popped yet, but they cannot contribute
                // to count[t] because edges have positive weights (w >= 1), so any predecessor of t must have distance < dist[t].
                // Therefore, when t is popped, its count is final.
                break;
            }

            for (const [to, w] of adj[v]) {
                if (visited[to]) continue;
                const nd = d + BigInt(w);
                if (dist[to] === -1n || nd < dist[to]) {
                    dist[to] = nd;
                    count[to] = count[v];
                    heapPush({ d: nd, v: to });
                } else if (nd === dist[to]) {
                    count[to] = (count[to] + count[v]) % MOD;
                }
            }
        }

        if (dist[t] === -1n) {
            results.push("-1 0");
        } else {
            results.push(`${dist[t]} ${count[t]}`);
        }
    }

    process.stdout.write(results.join("\n") + "\n");
}

main();
