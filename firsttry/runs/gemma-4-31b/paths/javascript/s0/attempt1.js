"use strict";

const fs = require('fs');

/**
 * The problem asks for the shortest path distance and the number of shortest paths
 * between given source and target nodes in a weighted directed graph.
 * 
 * Constraints:
 * N <= 3000, M <= 10000, Q <= 10.
 * Since Q is small, we can run Dijkstra's algorithm for each query.
 * Weights are positive, so Dijkstra is appropriate.
 * 
 * Modulo for path counts: 1000000007.
 */

function solve() {
    const input = fs.readFileSync(0);
    let offset = 0;

    function nextInt() {
        while (offset < input.length && (input[offset] < 48 || input[offset] > 57)) {
            offset++;
        }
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
    if (N === null) return;

    const adj = Array.from({ length: N + 1 }, () => []);
    for (let i = 0; i < M; i++) {
        const u = nextInt();
        const v = nextInt();
        const w = nextInt();
        adj[u].push({ to: v, weight: w });
    }

    const Q = nextInt();
    const MOD = 1000000007;

    for (let q = 0; q < Q; q++) {
        const s = nextInt();
        const t = nextInt();

        if (s === t) {
            process.stdout.write("0 1\n");
            continue;
        }

        const dist = new Float64Array(N + 1).fill(Infinity);
        const paths = new Int32Array(N + 1);
        
        dist[s] = 0;
        paths[s] = 1;

        // Min-priority queue implementation using a binary heap
        const pq = new MinHeap((a, b) => a.d < b.d);
        pq.push({ d: 0, u: s });

        while (!pq.isEmpty()) {
            const { d, u } = pq.pop();

            if (d > dist[u]) continue;
            if (u === t) break; // Found shortest path to target

            for (const edge of adj[u]) {
                const v = edge.to;
                const weight = edge.weight;
                const newDist = d + weight;

                if (newDist < dist[v]) {
                    dist[v] = newDist;
                    paths[v] = paths[u];
                    pq.push({ d: newDist, u: v });
                } else if (newDist === dist[v]) {
                    paths[v] = (paths[v] + paths[u]) % MOD;
                }
            }
        }

        if (dist[t] === Infinity) {
            process.stdout.write("-1 0\n");
        } else {
            process.stdout.write(`${dist[t]} ${paths[t]}\n`);
        }
    }
}

class MinHeap {
    constructor(compare) {
        this.data = [];
        this.compare = compare;
    }
    isEmpty() {
        return this.data.length === 0;
    }
    push(val) {
        this.data.push(val);
        this.bubbleUp(this.data.length - 1);
    }
    pop() {
        if (this.data.length === 1) return this.data.pop();
        const top = this.data[0];
        this.data[0] = this.data.pop();
        this.bubbleDown(0);
        return top;
    }
    bubbleUp(idx) {
        while (idx > 0) {
            let parent = (idx - 1) >> 1;
            if (this.compare(this.data[idx], this.data[parent])) {
                [this.data[idx], this.data[parent]] = [this.data[parent], this.data[idx]];
                idx = parent;
            } else break;
        }
    }
    bubbleDown(idx) {
        while (true) {
            let left = (idx << 1) + 1;
            let right = (idx << 1) + 2;
            let smallest = idx;
            if (left < this.data.length && this.compare(this.data[left], this.data[smallest])) smallest = left;
            if (right < this.data.length && this.compare(this.data[right], this.data[smallest])) smallest = right;
            if (smallest !== idx) {
                [this.data[idx], this.data[smallest]] = [this.data[smallest], this.data[idx]];
                idx = smallest;
            } else break;
        }
    }
}

solve();
