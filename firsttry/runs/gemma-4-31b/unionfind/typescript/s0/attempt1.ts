import * as readline from 'node:readline';

/**
 * Disjoint Set Union (DSU) implementation.
 * Uses path compression and union by size.
 */
class DSU {
    private parent: Int32Array;
    private size: Int32Array;
    public numGroups: number;

    constructor(n: number) {
        this.parent = new Int32Array(n + 1);
        this.size = new Int32Array(n + 1);
        this.numGroups = n;
        for (let i = 1; i <= n; i++) {
            this.parent[i] = i;
            this.size[i] = 1;
        }
    }

    find(i: number): number {
        while (this.parent[i] !== i) {
            this.parent[i] = this.parent[this.parent[i]]; // Path compression
            i = this.parent[i];
        }
        return i;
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
}

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false
    });

    let n = 0;
    let dsu: DSU | null = null;
    let firstLine = true;

    for await (const line of rl) {
        const trimmed = line.trim();
        if (!trimmed) continue;

        if (firstLine) {
            const nVal = parseInt(trimmed, 10);
            if (!isNaN(nVal)) {
                n = nVal;
                dsu = new DSU(n);
                firstLine = false;
            }
            continue;
        }

        const tokens = trimmed.split(/\s+/);
        const cmd = tokens[0];

        if (cmd === 'U') {
            const a = parseInt(tokens[1], 10);
            const b = parseInt(tokens[2], 10);
            if (isNaN(a) || isNaN(b) || a < 1 || a > n || b < 1 || b > n) {
                process.stdout.write('ERR\n');
            } else {
                dsu?.union(a, b);
            }
        } else if (cmd === 'Q') {
            const a = parseInt(tokens[1], 10);
            const b = parseInt(tokens[2], 10);
            if (isNaN(a) || isNaN(b) || a < 1 || a > n || b < 1 || b > n) {
                process.stdout.write('ERR\n');
            } else {
                process.stdout.write(dsu?.find(a) === dsu?.find(b) ? 'YES\n' : 'NO\n');
            }
        } else if (cmd === 'S') {
            const a = parseInt(tokens[1], 10);
            if (isNaN(a) || a < 1 || a > n) {
                process.stdout.write('ERR\n');
            } else {
                process.stdout.write((dsu?.getSize(a) || 0).toString() + '\n');
            }
        } else if (cmd === 'C') {
            process.stdout.write((dsu?.numGroups || 0).toString() + '\n');
        } else {
            // Ignore unknown commands or handle as ERR if strict
        }
    }
}

main().catch(() => {
    process.exit(0);
});
