import * as fs from "node:fs";

function main(): void {
  const input = fs.readFileSync(0, "utf8");
  const lines = input.split(/\r?\n/);

  const deps = new Map<string, Set<string>>();

  const ensure = (name: string): Set<string> => {
    let s = deps.get(name);
    if (!s) {
      s = new Set<string>();
      deps.set(name, s);
    }
    return s;
  };

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (line === "") continue;

    const colonIdx = line.indexOf(":");
    if (colonIdx === -1) {
      // Malformed line; treat the whole line as a task with no deps.
      const name = line;
      if (!/^[A-Za-z0-9_]+$/.test(name)) {
        process.stdout.write("ERR\n");
        return;
      }
      ensure(name);
      continue;
    }

    const name = line.slice(0, colonIdx).trim();
    if (!/^[A-Za-z0-9_]+$/.test(name)) {
      process.stdout.write("ERR\n");
      return;
    }

    const depStr = line.slice(colonIdx + 1).trim();
    const set = ensure(name);

    if (depStr !== "") {
      const parts = depStr.split(/\s+/);
      for (const p of parts) {
        if (!/^[A-Za-z0-9_]+$/.test(p)) {
          process.stdout.write("ERR\n");
          return;
        }
        set.add(p);
        ensure(p);
      }
    }
  }

  if (deps.size === 0) {
    return;
  }

  // Build reverse adjacency: for each task, list of tasks that depend on it.
  const dependents = new Map<string, string[]>();
  const indegree = new Map<string, number>();

  for (const name of deps.keys()) {
    dependents.set(name, []);
    indegree.set(name, 0);
  }

  for (const [name, set] of deps) {
    indegree.set(name, set.size);
    for (const d of set) {
      dependents.get(d)!.push(name);
    }
  }

  // Kahn's algorithm with a min-heap by byte order.
  // Simple binary min-heap on strings compared by byte value.
  const heap: string[] = [];

  const cmp = (a: string, b: string): number => {
    // Compare by byte value (UTF-8). Names are ASCII, so code unit compare works,
    // but do explicit byte compare for safety.
    const ba = Buffer.from(a, "utf8");
    const bb = Buffer.from(b, "utf8");
    const n = Math.min(ba.length, bb.length);
    for (let i = 0; i < n; i++) {
      if (ba[i] !== bb[i]) return ba[i] - bb[i];
    }
    return ba.length - bb.length;
  };

  const push = (x: string): void => {
    heap.push(x);
    let i = heap.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (cmp(heap[i], heap[p]) < 0) {
        const t = heap[i];
        heap[i] = heap[p];
        heap[p] = t;
        i = p;
      } else break;
    }
  };

  const pop = (): string => {
    const top = heap[0];
    const last = heap.pop()!;
    if (heap.length > 0) {
      heap[0] = last;
      let i = 0;
      const n = heap.length;
      for (;;) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let smallest = i;
        if (l < n && cmp(heap[l], heap[smallest]) < 0) smallest = l;
        if (r < n && cmp(heap[r], heap[smallest]) < 0) smallest = r;
        if (smallest === i) break;
        const t = heap[i];
        heap[i] = heap[smallest];
        heap[smallest] = t;
        i = smallest;
      }
    }
    return top;
  };

  for (const [name, deg] of indegree) {
    if (deg === 0) push(name);
  }

  const result: string[] = [];
  while (heap.length > 0) {
    const name = pop();
    result.push(name);
    for (const dep of dependents.get(name)!) {
      const nd = indegree.get(dep)! - 1;
      indegree.set(dep, nd);
      if (nd === 0) push(dep);
    }
  }

  if (result.length !== deps.size) {
    process.stdout.write("CYCLE\n");
    return;
  }

  process.stdout.write(result.join("\n") + "\n");
}

main();
