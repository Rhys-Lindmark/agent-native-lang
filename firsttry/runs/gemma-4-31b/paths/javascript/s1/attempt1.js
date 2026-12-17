"use strict";

const fs = require('fs');

/**
 * Dijkstra's algorithm to find the shortest path and the number of ways to reach it.
 * Since N is up to 3000 and Q is small, running Dijkstra Q times is efficient enough.
 * Using a Min-Priority Queue for Dijkstra.
 */

function solve() {
    const input = fs.readFileSync(0);
    let offset = 0;

    function readInt() {
        let num = 0;
        while (offset < input.length && (input[offset] < 48 || input[offset] > 57)) offset++;
        if (offset >= input.length) return null;
        while (offset < input.length && input[offset] >= 48 && input[offset] <= 57) {
            num = num * 10 + (input[offset] - 48);
            offset++;
        }
        return num;
    }

    const N = readInt();
    const M = readInt();
    if (N === null) return;

    const adj = Array.from({ length: N + 1 }, () => []);
    for (let i = 0; i < M; i++) {
        const u = readInt();
        const v = readInt();
        const w = readInt();
        adj[u].push({ to: v, weight: w });
    }

    const Q = readInt();
    const MOD = 1000000007;

    for (let q = 0; q < Q; q++) {
        const s = readInt();
        const t = readInt();

        if (s === t) {
            process.stdout.write("0 1\n");
            continue;
        }

        const dist = new Float64Array(N + 1).fill(Infinity);
        const count = new Int32Array(N + 1).fill(0);
        const visited = new Uint8Array(N + 1);

        dist[s] = 0;
        count[s] = 1;

        // Simple Binary Heap for Priority Queue
        const pq = new MinHeap((a, b) => a.d < b.d);
        pq.push({ d: 0, u: s });

        while (!pq.isEmpty()) {
            const { d, u } = pq.pop();

            if (visited[u]) continue;
            visited[u] = 1;

            if (u === t) break; // Optimization: reached target

            for (const edge of adj[u]) {
                const v = edge.to;
                const weight = edge.weight;
                const newDist = d + weight;

                if (newDist < dist[v]) {
                    dist[v] = newDist;
                    count[v] = count[u];
                    pq.push({ d: newDist, u: v });
                } else if (newDist === dist[v]) {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }

        if (dist[t] === Infinity) {
            process.stdout.write("-1 0\n");
        } else {
            process.stdout.write(`${dist[t]} ${count[t]}\n`);
        }
    }
}

class MinHeap {
    constructor(compare) {
        this.data = [];
        this.compare = compare;
    }
    isEmpty() { return this.data.length === 0; }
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
