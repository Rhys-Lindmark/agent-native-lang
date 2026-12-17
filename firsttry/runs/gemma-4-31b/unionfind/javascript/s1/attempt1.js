"use strict";

const fs = require('fs');

/**
 * Disjoint Set Union (DSU) implementation to handle connectivity queries.
 * Uses path compression and union by rank/size for efficiency.
 */
function solve() {
    const input = fs.readFileSync(0);
    let offset = 0;

    function nextString() {
        while (offset < input.length && input[offset] <= 32) offset++;
        if (offset >= input.length) return null;
        let start = offset;
        while (offset < input.length && input[offset] > 32) offset++;
        return input.slice(start, offset).toString();
    }

    const nStr = nextString();
    if (nStr === null) return;
    const N = parseInt(nStr, 10);

    // parent[i] stores the parent of element i.
    // size[i] stores the size of the component if i is the root.
    const parent = new Int32Array(N + 1);
    const size = new Int32Array(N + 1);
    for (let i = 1; i <= N; i++) {
        parent[i] = i;
        size[i] = 1;
    }

    let numGroups = N;

    function find(i) {
        let root = i;
        while (parent[root] !== root) {
            root = parent[root];
        }
        // Path compression
        while (parent[i] !== root) {
            let next = parent[i];
            parent[i] = root;
            i = next;
        }
        return root;
    }

    function union(i, j) {
        let rootI = find(i);
        let rootJ = find(j);
        if (rootI !== rootJ) {
            // Union by size
            if (size[rootI] < size[rootJ]) {
                [rootI, rootJ] = [rootJ, rootI];
            }
            parent[rootJ] = rootI;
            size[rootI] += size[rootJ];
            numGroups--;
        }
    }

    let output = "";
    const flushLimit = 10000;
    let flushCount = 0;

    while (true) {
        const cmd = nextString();
        if (cmd === null) break;

        if (cmd === 'U') {
            const a = parseInt(nextString(), 10);
            const b = parseInt(nextString(), 10);
            if (isNaN(a) || isNaN(b) || a < 1 || a > N || b < 1 || b > N) {
                output += "ERR\n";
            } else {
                union(a, b);
            }
        } else if (cmd === 'Q') {
            const a = parseInt(nextString(), 10);
            const b = parseInt(nextString(), 10);
            if (isNaN(a) || isNaN(b) || a < 1 || a > N || b < 1 || b > N) {
                output += "ERR\n";
            } else {
                output += (find(a) === find(b) ? "YES" : "NO") + "\n";
            }
        } else if (cmd === 'S') {
            const a = parseInt(nextString(), 10);
            if (isNaN(a) || a < 1 || a > N) {
                output += "ERR\n";
            } else {
                output += size[find(a)] + "\n";
            }
        } else if (cmd === 'C') {
            output += numGroups + "\n";
        }

        flushCount++;
        if (flushCount >= flushLimit) {
            process.stdout.write(output);
            output = "";
            flushCount = 0;
        }
    }
    process.stdout.write(output);
}

solve();
