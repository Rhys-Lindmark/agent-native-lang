/// <reference types="node" />

import { createInterface } from 'node:readline/promises';
import { stdin, stdout } from 'node:process';

type QueryResult = 'YES' | 'NO' | 'ERR' | number;

class UnionFind {
    private parent: Int32Array;
    private size: Uint32Array;
    private count: number;

    constructor(n: number) {
        if (n < 1 || n > 200_000) {
            throw new Error('N must be between 1 and 200000');
        }
        this.parent = new Int32Array(n + 1);
        this.size = new Uint32Array(n + 1).fill(1);
        this.count = n;
        for (let i = 1; i <= n; i++) {
            this.parent[i] = i;
        }
    }

    private find(x: number): number {
        if (x < 1 || x > this.parent.length - 1) return -1;
        let root = x;
        while (root !== this.parent[root]) {
            root = this.parent[root];
        }
        // Path compression
        while (x !== root) {
            const next = this.parent[x];
            this.parent[x] = root;
            x = next;
        }
        return root;
    }

    union(a: number, b: number): QueryResult {
        const rootA = this.find(a);
        const rootB = this.find(b);
        if (rootA === -1 || rootB === -1) return 'ERR';
        if (rootA === rootB) return 'ERR';

        // Union by size
        if (this.size[rootA] < this.size[rootB]) {
            this.parent[rootA] = rootB;
            this.size[rootB] += this.size[rootA];
        } else {
            this.parent[rootB] = rootA;
            this.size[rootA] += this.size[rootB];
        }
        this.count--;
        return undefined as unknown as QueryResult;
    }

    query(a: number, b: number): QueryResult {
        const rootA = this.find(a);
        const rootB = this.find(b);
        if (rootA === -1 || rootB === -1) return 'ERR';
        return rootA === rootB ? 'YES' : 'NO';
    }

    sizeOf(a: number): QueryResult {
        const rootA = this.find(a);
        if (rootA === -1) return 'ERR';
        return this.size[rootA];
    }

    countGroups(): QueryResult {
        return this.count;
    }
}

async function main(): Promise<void> {
    const rl = createInterface({ input: stdin, output: stdout });
    try {
        const firstLine = await rl.question('');
        const N = parseInt(firstLine.trim(), 10);
        if (isNaN(N) || N < 1 || N > 200_000) {
            console.error('ERR');
            process.exit(0);
        }

        const uf = new UnionFind(N);
        let line: string;
        while ((line = await rl.question('')) !== '') {
            const parts = line.trim().split(/\s+/);
            if (parts.length === 0) continue;

            const cmd = parts[0];
            const a = parts.length > 1 ? parseInt(parts[1], 10) : undefined;
            const b = parts.length > 2 ? parseInt(parts[2], 10) : undefined;

            let result: QueryResult;
            switch (cmd) {
                case 'U':
                    if (a === undefined || b === undefined || isNaN(a) || isNaN(b)) {
                        result = 'ERR';
                    } else {
                        result = uf.union(a, b);
                    }
                    break;
                case 'Q':
                    if (a === undefined || b === undefined || isNaN(a) || isNaN(b)) {
                        result = 'ERR';
                    } else {
                        result = uf.query(a, b);
                    }
                    break;
                case 'S':
                    if (a === undefined || isNaN(a)) {
                        result = 'ERR';
                    } else {
                        result = uf.sizeOf(a);
                    }
                    break;
                case 'C':
                    result = uf.countGroups();
                    break;
                default:
                    result = 'ERR';
            }

            if (result !== undefined) {
                console.log(result);
            }
        }
    } finally {
        rl.close();
    }
}

main().catch(err => {
    console.error(err);
    process.exit(1);
});
