const readline = require('readline');
const { stdin, stdout } = require('process');

const rl = readline.createInterface({
  input: stdin,
  output: stdout,
  terminal: false
});

class UnionFind {
  constructor(n) {
    this.parent = Array.from({ length: n + 1 }, (_, i) => i);
    this.size = Array.from({ length: n + 1 }, () => 1);
    this.groupCount = n;
  }

  find(x) {
    if (this.parent[x] !== x) {
      this.parent[x] = this.find(this.parent[x]);
    }
    return this.parent[x];
  }

  union(a, b) {
    const rootA = this.find(a);
    const rootB = this.find(b);
    if (rootA === rootB) return;

    if (this.size[rootA] < this.size[rootB]) {
      [rootA, rootB] = [rootB, rootA];
    }

    this.parent[rootB] = rootA;
    this.size[rootA] += this.size[rootB];
    this.groupCount--;
  }

  sameGroup(a, b) {
    return this.find(a) === this.find(b);
  }

  getSize(a) {
    const root = this.find(a);
    return this.size[root];
  }

  getGroupCount() {
    return this.groupCount;
  }
}

let n = 0;
let uf = null;
let outputLines = [];

rl.on('line', (line) => {
  if (n === 0) {
    n = parseInt(line.trim(), 10);
    if (isNaN(n) || n < 1 || n > 200000) {
      console.error('ERR');
      process.exit(0);
    }
    uf = new UnionFind(n);
    return;
  }

  if (!line.trim()) return;

  const parts = line.trim().split(/\s+/);
  const cmd = parts[0];
  const a = parts.length > 1 ? parseInt(parts[1], 10) : null;
  const b = parts.length > 2 ? parseInt(parts[2], 10) : null;

  if (a !== null && (isNaN(a) || a < 1 || a > n)) {
    outputLines.push('ERR');
    return;
  }
  if (b !== null && (isNaN(b) || b < 1 || b > n)) {
    outputLines.push('ERR');
    return;
  }

  switch (cmd) {
    case 'U':
      if (a === null || b === null) {
        outputLines.push('ERR');
        break;
      }
      uf.union(a, b);
      break;
    case 'Q':
      if (a === null || b === null) {
        outputLines.push('ERR');
        break;
      }
      outputLines.push(uf.sameGroup(a, b) ? 'YES' : 'NO');
      break;
    case 'S':
      if (a === null) {
        outputLines.push('ERR');
        break;
      }
      outputLines.push(String(uf.getSize(a)));
      break;
    case 'C':
      outputLines.push(String(uf.getGroupCount()));
      break;
    default:
      outputLines.push('ERR');
  }
});

rl.on('close', () => {
  console.log(outputLines.join('\n'));
  process.exit(0);
});
