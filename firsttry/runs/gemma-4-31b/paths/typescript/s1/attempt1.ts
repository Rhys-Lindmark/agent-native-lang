import * as fs from 'node:fs';

/**
 * Shortest paths with path counts in a weighted directed graph.
 * Uses Dijkstra's algorithm for each query.
 * N <= 3000, M <= 10000, Q <= 10.
 */

const MOD = 1000000007n;

interface Edge {
    to: number;
    weight: number;
}

class MinHeap<T> {
    private heap: T[] = [];
    constructor(private compare: (a: T, b: T) => number) {}

    push(val: T) {
        this.heap.push(val);
        this.bubbleUp();
    }

    pop(): T | undefined {
        if (this.size() === 0) return undefined;
        const top = this.heap[0];
        const last = this.heap.pop()!;
        if (this.size() > 0) {
            this.heap[0] = last;
            this.bubbleDown();
        }
        return top;
    }

    size() { return this.heap.length; }

    private bubbleUp() {
        let index = this.heap.length - 1;
        while (index > 0) {
            let parent = Math.floor((index - 1) / 2);
            if (this.compare(this.heap[index], this.heap[parent]) >= 0) break;
            [this.heap[index], this.heap[parent]] = [this.heap[parent], this.heap[index]];
            index = parent;
        }
    }

    private bubbleDown() {
        let index = 0;
        while (true) {
            let left = 2 * index + 1;
            let right = 2 * index + 2;
            let smallest = index;

            if (left < this.heap.length && this.compare(this.heap[left], this.heap[smallest]) < 0) smallest = left;
            if (right < this.heap.length && this.compare(this.heap[right], this.heap[smallest]) < 0) smallest = right;
            if (smallest === index) break;

            [this.heap[index], this.heap[smallest]] = [this.heap[smallest], this.heap[index]];
            index = smallest;
        }
    }
}

function solve() {
    const input = fs.readFileSync(0);
    let offset = 0;

    function nextInt(): number | null {
        while (offset < input.length && (input[offset] < 48 || input[offset] > 57)) offset++;
        if (offset >= input.length) return null;
        let res = 0;
        while (offset < input.length && input[offset] >= 48 && input[offset] <= 57) {
            res = res * 10 + (input[offset] - 48);
            offset++;
        }
        return res;
    }

    const N = nextInt();
    const M = nextInt();
    if (N === null || M === null) return;

    const adj: Edge[][] = Array.from({ length: N + 1 }, () => []);
    for (let i = 0; i < M; i++) {
        const u = nextInt()!;
        const v = nextInt()!;
        const w = nextInt()!;
        adj[u].push({ to: v, weight: w });
    }

    const Q = nextInt();
    if (Q === null) return;

    for (let q = 0; q < Q; q++) {
        const s = nextInt()!;
        const t = nextInt()!;

        const dist = new Float64Array(N + 1).fill(Infinity);
        const count = new BigInt64Array(N + 1).fill(0n);
        
        dist[s] = 0;
        count[s] = 1n;

        const pq = new MinHeap<{node: number, d: number}>((a, b) => a.d - b.d);
        pq.push({ node: s, d: 0 });

        while (pq.size() > 0) {
            const { node: u, d } = pq.pop()!;
            if (d > dist[u]) continue;

            for (const edge of adj[u]) {
                const v = edge.to;
                const newDist = d + edge.weight;
                if (newDist < dist[v]) {
                    dist[v] = newDist;
                    count[v] = count[u];
                    pq.push({ node: v, d: newDist });
                } else if (newDist === dist[v]) {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }

        if (dist[t] === Infinity) {
            process.stdout.write("-1 0\n");
        } else {
            process.stdout.write(`${dist[t]} ${count[t].toString()}\n`);
        }
    }
}

solve();
