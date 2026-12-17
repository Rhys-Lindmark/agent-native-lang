'use strict';

const fs = require('fs');

const input = fs.readFileSync(0, 'utf8');
const lines = input.split('\n');

let idx = 0;
while (idx < lines.length && lines[idx].trim() === '') idx++;

const n = parseInt(lines[idx++].trim(), 10);

const parent = new Int32Array(n + 1);
const size = new Int32Array(n + 1);
for (let i = 1; i <= n; i++) {
  parent[i] = i;
  size[i] = 1;
}

let groupCount = n;

function find(x) {
  while (parent[x] !== x) {
    parent[x] = parent[parent[x]];
    x = parent[x];
  }
  return x;
}

function valid(v) {
  return Number.isInteger(v) && v >= 1 && v <= n;
}

const out = [];

for (; idx < lines.length; idx++) {
  const line = lines[idx];
  if (line === undefined) break;
  const trimmed = line.trim();
  if (trimmed === '') continue;
  const parts = trimmed.split(' ');
  const cmd = parts[0];

  if (cmd === 'C') {
    out.push(String(groupCount));
  } else if (cmd === 'S') {
    const a = Number(parts[1]);
    if (!valid(a)) {
      out.push('ERR');
    } else {
      out.push(String(size[find(a)]));
    }
  } else if (cmd === 'Q') {
    const a = Number(parts[1]);
    const b = Number(parts[2]);
    if (!valid(a) || !valid(b)) {
      out.push('ERR');
    } else {
      out.push(find(a) === find(b) ? 'YES' : 'NO');
    }
  } else if (cmd === 'U') {
    const a = Number(parts[1]);
    const b = Number(parts[2]);
    if (!valid(a) || !valid(b)) {
      out.push('ERR');
    } else {
      let ra = find(a);
      let rb = find(b);
      if (ra !== rb) {
        if (size[ra] < size[rb]) {
          const t = ra; ra = rb; rb = t;
        }
        parent[rb] = ra;
        size[ra] += size[rb];
        groupCount--;
      }
    }
  }
}

process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
