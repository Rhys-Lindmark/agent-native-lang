import { readFileSync } from 'fs';
import { createInterface } from 'readline';

type Edge = { v: number, w: number };
type Graph = Edge[][];

const MOD = 1000000007;

function main() {
    const input = readFileSync(0, 'utf-8');
    const lines = input.trim().split('\n');
    const iter = lines[Symbol.iterator]();
    let next = () => {
        const line = iter.next().value;
        return line ? line.trim().split(/\s+/).map(Number) : [];
    };

    const [N, M] = next();
    const graph: Graph = Array.from({ length: N + 1 }, () => []);

    for (let i = 0; i < M; i++) {
        const [u, v, w] = next();
        graph[u].push({ v, w });
    }

    const Q = next()[0];
    const queries: [number, number][] = [];

    for (let i = 0; i < Q; i++) {
        const [s, t] = next();
        queries.push([s, t]);
    }

    for (const [s, t] of queries) {
        const dist: number[] = Array(N + 1).fill(Infinity);
        const count: number[] = Array(N + 1).fill(0);
        dist[s] = 0;
        count[s] = 1;

        const heap = new MinHeap<[number, number]>((a, b) => a[0] - b[0]);
        heap.push([0, s]);

        while (!heap.isEmpty()) {
            const [d, u] = heap.pop()!;
            if (d > dist[u]) continue;

            for (const { v, w } of graph[u]) {
                const newDist = d + w;
                if (newDist < dist[v]) {
                    dist[v] = newDist;
                    count[v] = count[u];
                    heap.push([newDist, v]);
                } else if (newDist === dist[v]) {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }

        if (dist[t] === Infinity) {
            console.log('-1 0');
        } else {
            console.log(`${dist[t]} ${count[t]}`);
        }
    }
}

class MinHeap<T> {
    private heap: T[] = [];
    private compare: (a: T, b: T) => number;

    constructor(compare: (a: T, b: T) => number) {
        this.compare = compare;
    }

    push(item: T) {
        this.heap.push(item);
        this.bubbleUp(this.heap.length - 1);
    }

    pop(): T | undefined {
        if (this.heap.length === 0) return undefined;
        const top = this.heap[0];
        const bottom = this.heap.pop()!;
        if (this.heap.length > 0) {
            this.heap[0] = bottom;
            this.sinkDown(0);
        }
        return top;
    }

    isEmpty(): boolean {
        return this.heap.length === 0;
    }

    private bubbleUp(pos: number) {
        const item = this.heap[pos];
        while (pos > 0) {
            const parentPos = (pos - 1) >> 1;
            const parent = this.heap[parentPos];
            if (this.compare(item, parent) >= 0) break;
            this.heap[pos] = parent;
            pos = parentPos;
        }
        this.heap[pos] = item;
    }

    private sinkDown(pos: number) {
        const item = this.heap[pos];
        const last = this.heap.length - 1;
        while (true) {
            let leftChild = (pos << 1) + 1;
            if (leftChild > last) break;
            let rightChild = leftChild + 1;
            let smallestChild = leftChild;
            if (rightChild <= last && this.compare(this.heap[rightChild], this.heap[leftChild]) < 0) {
                smallestChild = rightChild;
            }
            if (this.compare(item, this.heap[smallestChild]) <= 0) break;
            this.heap[pos] = this.heap[smallestChild];
            pos = smallestChild;
        }
        this.heap[pos] = item;
    }
}

main();
