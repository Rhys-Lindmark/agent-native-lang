const fs = require('fs');

function main() {
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    input = '';
  }

  const lines = input.split('\n');
  const deps = new Map(); // name -> Set of deps
  const allNames = new Set();

  function ensure(name) {
    if (!deps.has(name)) deps.set(name, new Set());
  }

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (line === '') continue;
    const colonIdx = line.indexOf(':');
    if (colonIdx === -1) {
      // No colon: treat whole line as a task with no deps? Spec says lines are of form name: deps
      // We'll treat as name with empty deps.
      const name = line.split(/\s+/)[0];
      ensure(name);
      allNames.add(name);
      continue;
    }
    const namePart = line.slice(0, colonIdx).trim();
    const depPart = line.slice(colonIdx + 1).trim();
    if (namePart === '') continue;
    ensure(namePart);
    allNames.add(namePart);
    if (depPart !== '') {
      for (const d of depPart.split(/\s+/)) {
        if (d === '') continue;
        ensure(d);
        allNames.add(d);
        deps.get(namePart).add(d);
      }
    }
  }

  if (allNames.size === 0) {
    process.stdout.write('');
    return;
  }

  // Build reverse graph: dep -> dependents
  const dependents = new Map();
  for (const n of allNames) dependents.set(n, []);
  const indegree = new Map();
  for (const n of allNames) indegree.set(n, 0);

  for (const [name, dset] of deps) {
    for (const d of dset) {
      dependents.get(d).push(name);
      indegree.set(name, indegree.get(name) + 1);
    }
  }

  // Kahn's algorithm with lexicographic min-heap
  const heap = [];
  function push(x) {
    heap.push(x);
    let i = heap.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (heap[p] <= heap[i]) break;
      [heap[p], heap[i]] = [heap[i], heap[p]];
      i = p;
    }
  }
  function pop() {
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
    if (indegree.get(n) === 0) push(n);
  }

  const result = [];
  while (heap.length > 0) {
    const n = pop();
    result.push(n);
    for (const m of dependents.get(n)) {
      const nd = indegree.get(m) - 1;
      indegree.set(m, nd);
      if (nd === 0) push(m);
    }
  }

  if (result.length !== allNames.size) {
    process.stdout.write('CYCLE\n');
  } else {
    process.stdout.write(result.join('\n') + '\n');
  }
}

main();
