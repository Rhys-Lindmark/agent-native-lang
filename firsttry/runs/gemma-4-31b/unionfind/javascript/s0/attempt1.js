"use strict";

const fs = require('fs');

/**
 * Disjoint Set Union (DSU) implementation to handle connectivity queries.
 * Using path compression and union by size for optimal time complexity.
 */
function solve() {
    const input = fs.readFileSync(0);
    let offset = 0;

    function readString() {
        while (offset < input.length && input[offset] <= 32) offset++;
        if (offset >= input.length) return null;
        let start = offset;
        while (offset < input.length && input[offset] > 32) offset++;
        return input.slice(start, offset).toString();
    }

    function readInt() {
        const s = readString();
        return s ? parseInt(s, 10) : null;
    }

    const N = readInt();
    if (N === null) return;

    // parent[i] stores the parent of element i. If parent[i] == i, it's a root.
    const parent = new Int32Array(N + 1);
    // size[i] stores the size of the component if i is a root.
    const size = new Int32Array(N + 1);
    
    for (let i = 1; i <= N; i++) {
        parent[i] = i;
        size[i] = 1;
    }

    let numGroups = N;

    function find(i) {
        while (parent[i] !== i) {
            parent[i] = parent[parent[i]]; // Path halving
            i = parent[i];
        }
        return i;
    }

    function union(a, b) {
        let rootA = find(a);
        let rootB = find(b);
        if (rootA !== rootB) {
            // Union by size
            if (size[rootA] < size[rootB]) {
                [rootA, rootB] = [rootB, rootA];
            }
            parent[rootB] = rootA;
            size[rootA] += size[rootB];
            numGroups--;
        }
    }

    let output = "";
    const flushLimit = 10000;
    let commandsProcessed = 0;

    while (true) {
        const cmd = readString();
        if (cmd === null) break;

        if (cmd === 'U') {
            const a = readInt();
            const b = readInt();
            if (a === null || b === null || a < 1 || a > N || b < 1 || b > N) {
                output += "ERR\n";
            } else {
                union(a, b);
            }
        } else if (cmd === 'Q') {
            const a = readInt();
            const b = readInt();
            if (a === null || b === null || a < 1 || a > N || b < 1 || b > N) {
                output += "ERR\n";
            } else {
                output += (find(a) === find(b) ? "YES" : "NO") + "\n";
            }
        } else if (cmd === 'S') {
            const a = readInt();
            if (a === null || a < 1 || a > N) {
                output += "ERR\n";
            } else {
                output += size[find(a)] + "\n";
            }
        } else if (cmd === 'C') {
            output += numGroups + "\n";
        }

        // Periodically flush output to avoid huge string allocations
        if (output.length > flushLimit) {
            process.stdout.write(output);
            output = "";
        }
    }
    process.stdout.write(output);
}

solve();
