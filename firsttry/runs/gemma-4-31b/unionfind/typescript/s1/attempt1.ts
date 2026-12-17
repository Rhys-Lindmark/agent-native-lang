import * as fs from 'node:fs';

/**
 * Disjoint Set Union (DSU) implementation.
 * Uses path compression and union by size.
 */
class DSU {
    private parent: Int32Array;
    private size: Int32Array;
    private numGroups: number;

    constructor(n: number) {
        this.parent = new Int32Array(n + 1);
        this.size = new Int32Array(n + 1);
        for (let i = 1; i <= n; i++) {
            this.parent[i] = i;
            this.size[i] = 1;
        }
        this.numGroups = n;
    }

    find(i: number): number {
        if (this.parent[i] === i) return i;
        return this.parent[i] = this.find(this.parent[i]);
    }

    union(i: number, j: number): void {
        let rootI = this.find(i);
        let rootJ = this.find(j);
        if (rootI !== rootJ) {
            if (this.size[rootI] < this.size[rootJ]) {
                [rootI, rootJ] = [rootJ, rootI];
            }
            this.parent[rootJ] = rootI;
            this.size[rootI] += this.size[rootJ];
            this.numGroups--;
        }
    }

    getSize(i: number): number {
        return this.size[this.find(i)];
    }

    getCount(): number {
        return this.numGroups;
    }
}

function solve() {
    const input = fs.readFileSync(0);
    let offset = 0;

    function readString(): string | null {
        while (offset < input.length && input[offset] <= 32) offset++;
        if (offset >= input.length) return null;
        let start = offset;
        while (offset < input.length && input[offset] > 32) offset++;
        return input.slice(start, offset).toString();
    }

    function readInt(): number | null {
        const s = readString();
        return s ? parseInt(s, 10) : null;
    }

    const nVal = readInt();
    if (nVal === null) return;
    const N = nVal;
    const dsu = new DSU(N);

    let out = "";
    const flushLimit = 16384;

    while (true) {
        const cmd = readString();
        if (cmd === null) break;

        if (cmd === 'U') {
            const a = readInt();
            const b = readInt();
            if (a === null || b === null || a < 1 || a > N || b < 1 || b > N) {
                out += "ERR\n";
            } else {
                dsu.union(a, b);
            }
        } else if (cmd === 'Q') {
            const a = readInt();
            const b = readInt();
            if (a === null || b === null || a < 1 || a > N || b < 1 || b > N) {
                out += "ERR\n";
            } else {
                out += dsu.find(a) === dsu.find(b) ? "YES\n" : "NO\n";
            }
        } else if (cmd === 'S') {
            const a = readInt();
            if (a === null || a < 1 || a > N) {
                out += "ERR\n";
            } else {
                out += dsu.getSize(a) + "\n";
            }
        } else if (cmd === 'C') {
            out += dsu.getCount() + "\n";
        }

        if (out.length > flushLimit) {
            process.stdout.write(out);
            out = "";
        }
    }
    process.stdout.write(out);
}

solve();
