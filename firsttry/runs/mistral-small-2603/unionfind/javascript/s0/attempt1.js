const readline = require('readline');
const fs = require('fs');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

class UnionFind {
  constructor(n) {
    this.parent = new Array(n + 1);
    this.size = new Array(n + 1).fill(1);
    this.count = n;

    for (let i = 1; i <= n; i++) {
      this.parent[i] = i;
    }
  }

  find(x) {
    if (this.parent[x] !== x) {
      this.parent[x] = this.find(this.parent[x]); // Path compression
    }
    return this.parent[x];
  }

  union(a, b) {
    const rootA = this.find(a);
    const rootB = this.find(b);

    if (rootA === rootB) return false; // Already in the same set

    // Union by size: smaller tree under larger tree
    if (this.size[rootA] < this.size[rootB]) {
      [rootA, rootB] = [rootB, rootA];
    }

    this.parent[rootB] = rootA;
    this.size[rootA] += this.size[rootB];
    this.count--;
    return true;
  }
}

let uf;
let n = 0;

rl.on('line', (line) => {
  if (line.trim() === '') return;

  const tokens = line.trim().split(/\s+/);
  const cmd = tokens[0];

  if (n === 0) {
    // First line is N
    n = parseInt(tokens[0], 10);
    if (n >= 1 && n <= 200000) {
      uf = new UnionFind(n);
    } else {
      n = -1; // Invalid N
    }
    return;
  }

  if (cmd === 'U') {
    const a = parseInt(tokens[1], 10);
    const b = parseInt(tokens[2], 10);

    if (
      isNaN(a) || isNaN(b) ||
      a < 1 || a > n ||
      b < 1 || b > n
    ) {
      console.log('ERR');
      return;
    }

    uf.union(a, b);
  } else if (cmd === 'Q') {
    const a = parseInt(tokens[1], 10);
    const b = parseInt(tokens[2], 10);

    if (
      isNaN(a) || isNaN(b) ||
      a < 1 || a > n ||
      b < 1 || b > n
    ) {
      console.log('ERR');
      return;
    }

    console.log(uf.find(a) === uf.find(b) ? 'YES' : 'NO');
  } else if (cmd === 'S') {
    const a = parseInt(tokens[1], 10);

    if (isNaN(a) || a < 1 || a > n) {
      console.log('ERR');
      return;
    }

    const root = uf.find(a);
    console.log(uf.size[root]);
  } else if (cmd === 'C') {
    console.log(uf.count);
  } else {
    console.log('ERR');
  }
});

rl.on('close', () => {
  process.exit(0);
});
