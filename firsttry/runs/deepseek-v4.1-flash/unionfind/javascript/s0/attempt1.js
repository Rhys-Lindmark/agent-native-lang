'use strict';

const { readFileSync } = require('fs');

const input = readFileSync(0, 'utf8');
const lines = input.split('\n');

let idx = 0;
// Find first non-empty line for N
while (idx < lines.length && lines[idx].trim() === '') idx++;
const N = parseInt(lines[idx].trim(), 10);
idx++;

// Union-Find
const parent = new Int32Array(N + 1);
const size = new Int32Array(N + 1);
for (let i = 1; i <= N; i++) {
  parent[i] = i;
  size[i] = 1;
}
let groupCount = N;

function find(x) {
  while (parent[x] !== x) {
    parent[x] = parent[parent[x]];
    x = parent[x];
  }
  return x;
}

const out = [];

function isValid(v) {
  return Number.isInteger(v) && v >= 1 && v <= N;
}

for (; idx < lines.length; idx++) {
  const line = lines[idx];
  if (line === undefined) break;
  const trimmed = line.trim();
  if (trimmed === '') continue;

  const parts = trimmed.split(' ');
  const cmd = parts[0];

  if (cmd === 'U') {
    const a = Number(parts[1]);
    const b = Number(parts[2]);
    if (!isValid(a) || !isValid(b)) {
      out.push('ERR');
      continue;
    }
    const ra = find(a);
    const rb = find(b);
    if (ra !== rb) {
      if (size[ra] < size[rb]) {
        parent[ra] = rb;
        size[rb] += size[ra];
      } else {
        parent[rb] = ra;
        size[ra] += size[rb];
      }
      groupCount--;
    }
  } else if (cmd === 'Q') {
    const a = Number(parts[1]);
    const b = Number(parts[2]);
    if (!isValid(a) || !isValid(b)) {
      out.push('ERR');
      continue;
    }
    out.push(find(a) === find(b) ? 'YES' : 'NO');
  } else if (cmd === 'S') {
    const a = Number(parts[1]);
    if (!isValid(a)) {
      out.push('ERR');
      continue;
    }
    out.push(String(size[find(a)]));
  } else if (cmd === 'C') {
    out.push(String(groupCount));
  }
}

process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
