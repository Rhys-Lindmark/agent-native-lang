'use strict';

const fs = require('fs');

function main() {
  const input = fs.readFileSync(0, 'utf8');
  const lines = input.split(/\r?\n/);

  const deps = new Map(); // name -> Set of deps
  const allNames = new Set();

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (line === '') continue;
    const colonIdx = line.indexOf(':');
    if (colonIdx === -1) {
      // No colon: treat as a task with no deps? Task says lines are `name: deps`.
      // Be lenient: treat whole line as name with no deps.
      const name = line;
      if (!isValidName(name)) {
        process.stdout.write('ERR\n');
        return;
      }
      allNames.add(name);
      if (!deps.has(name)) deps.set(name, new Set());
      continue;
    }
    const name = line.slice(0, colonIdx).trim();
    const rest = line.slice(colonIdx + 1).trim();
    if (!isValidName(name)) {
      process.stdout.write('ERR\n');
      return;
    }
    allNames.add(name);
    if (!deps.has(name)) deps.set(name, new Set());
    if (rest !== '') {
      const parts = rest.split(/\s+/);
      for (const p of parts) {
        if (p === '') continue;
        if (!isValidName(p)) {
          process.stdout.write('ERR\n');
          return;
        }
        allNames.add(p);
        deps.get(name).add(p);
      }
    }
  }

  // Ensure every name has an entry
  for (const n of allNames) {
    if (!deps.has(n)) deps.set(n, new Set());
  }

  // Kahn's algorithm with min-heap (simple sorted insertion / using array + sort each time is fine for typical sizes,
  // but let's use a binary heap for robustness).
  const indegree = new Map();
  const dependents = new Map(); // dep -> Set of names that depend on it

  for (const n of allNames) {
    indegree.set(n, 0);
    dependents.set(n, new Set());
  }

  for (const [name, depSet] of deps) {
    for (const d of depSet) {
      indegree.set(name, indegree.get(name) + 1);
      dependents.get(d).add(name);
    }
  }

  // Min-heap by byte value (JS string comparison is by UTF-16 code unit; for ASCII names it's equivalent to byte value).
  const heap = [];
  function heapPush(x) {
    heap.push(x);
    let i = heap.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (heap[p] <= heap[i]) break;
      [heap[p], heap[i]] = [heap[i], heap[p]];
      i = p;
    }
  }
  function heapPop() {
    const top = heap[0];
    const last = heap.pop();
    if (heap.length > 0) {
      heap[0] = last;
      let i = 0;
      const n = heap.length;
      while (true) {
        let l = 2 * i + 1;
        let r = 2 * i + 2;
        let smallest = i;
        if (l < n && heap[l] < heap[smallest]) smallest = l;
        if (r < n && heap[r] < heap[smallest]) smallest = r;
        if (smallest === i) break;
        [heap[i], heap[smallest]] = [heap[smallest], heap[i]];
        i = smallest;
      }
    }
    return top;
  }

  for (const n of allNames) {
    if (indegree.get(n) === 0) heapPush(n);
  }

  const order = [];
  while (heap.length > 0) {
    const n = heapPop();
    order.push(n);
    for (const dep of dependents.get(n)) {
      const d = indegree.get(dep) - 1;
      indegree.set(dep, d);
      if (d === 0) heapPush(dep);
    }
  }

  if (order.length !== allNames.size) {
    process.stdout.write('CYCLE\n');
    return;
  }

  process.stdout.write(order.join('\n') + (order.length > 0 ? '\n' : ''));
}

function isValidName(s) {
  return /^[A-Za-z0-9_]+$/.test(s);
}

main();
