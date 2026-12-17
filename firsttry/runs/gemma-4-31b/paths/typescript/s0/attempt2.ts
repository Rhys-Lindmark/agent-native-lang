import * as fs from 'node:fs';

/**
 * Since no external npm packages are allowed and we must provide a single file,
 * we implement a Min-Heap for Dijkstra's algorithm internally.
 */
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
        const bottom = this.heap.pop()!;
        if (this.size() > 0) {
            this.heap[0] = bottom;
            this.bubbleDown();
        }
        return top;
    }

    size(): number {
        return this.heap.length;
    }

    private bubbleUp() {
        let index = this.heap.length - 1;
        while (index > 0) {
            let parentIndex = Math.floor((index - 1) / 2);
            if (this.compare(this.heap[index], this.heap[parentIndex]) < 0) {
                const temp = this.heap[index];
                this.heap[index] = this.heap[parentIndex];
                this.heap[parentIndex] = temp;
                index = parentIndex;
            } else break;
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

            if (smallest !== index) {
                const temp = this.heap[index];
                this.heap[index] = this.heap[smallest];
                this.heap[smallest] = temp;
                index = smallest;
            } else break;
        }
    }
}

interface Edge {
    to: number;
    weight: number;
}

function solve() {
    let input: string;
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        return;
    }
    
    const tokens = input.split(/\s+/);
    let cursor = 0;
    // Remove leading empty token if it exists
    if (tokens[0] === "") cursor++;

    const nextInt = () => {
        if (cursor >= tokens.length) return NaN;
        return parseInt(tokens[cursor++], 10);
    };

    const N = nextInt();
    const M = nextInt();
    if (isNaN(N) || isNaN(M)) return;

    const adj: Edge[][] = Array.from({ length: N + 1 }, () => []);

    for (let i = 0; i < M; i++) {
        const u = nextInt();
        const v = nextInt();
        const w = nextInt();
        if (isNaN(u) || isNaN(v) || isNaN(w)) break;
        adj[u].push({ to: v, weight: w });
    }

    const Q = nextInt();
    if (isNaN(Q)) return;
    const MOD = 1000000007;

    for (let q = 0; q < Q; q++) {
        const s = nextInt();
        const t = nextInt();
        if (isNaN(s) || isNaN(t)) break;

        if (s === t) {
            process.stdout.write(`0 1\n`);
            continue;
        }

        // Use Float64Array for distances to handle large weights and Infinity
        const dist = new Float64Array(N + 1).fill(Infinity);
        const count = new Int32Array(N + 1).fill(0);
        const pq = new MinHeap<{node: number, d: number}>((a, b) => a.d - b.d);

        dist[s] = 0;
        count[s] = 1;
        pq.push({ node: s, d: 0 });

        while (pq.size() > 0) {
            const current = pq.pop()!;
            const u = current.node;
            const d = current.d;

            if (d > dist[u]) continue;
            // We cannot break early at u === t because we need the total count 
            // of all shortest paths, and other paths of the same length might 
            // arrive via different edges. However, Dijkstra guarantees 
            // that once a node is popped, its distance is finalized.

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
            process.stdout.write(`-1 0\n`);
        } else {
            process.stdout.write(`${dist[t]} ${count[t]}\n`);
        }
    }
}

solve();
