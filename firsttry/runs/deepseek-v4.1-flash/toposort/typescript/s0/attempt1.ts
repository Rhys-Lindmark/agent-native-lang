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

  for (const raw of lines) {
    const line = raw.trim();
    if (line === "") continue;
    const colon = line.indexOf(":");
    if (colon < 0) {
      // No colon: treat entire line as a task name with no deps? Task says lines are `name: deps`.
      // Be lenient: treat as task with no deps.
      ensure(line);
      continue;
    }
    const name = line.slice(0, colon).trim();
    if (name === "") continue;
    const rest = line.slice(colon + 1).trim();
    const depSet = ensure(name);
    if (rest !== "") {
      for (const d of rest.split(/\s+/)) {
        if (d !== "") depSet.add(d);
      }
    }
  }

  // Ensure dependency-only names are tasks too.
  for (const [, ds] of deps) {
    for (const d of ds) ensure(d);
  }

  // Kahn's algorithm with lexicographically smallest ready task first.
  // Build reverse edges: dependents[dep] = set of tasks that depend on dep.
  const dependents = new Map<string, Set<string>>();
  const indegree = new Map<string, number>();
  for (const name of deps.keys()) {
    indegree.set(name, 0);
    dependents.set(name, new Set());
  }
  for (const [name, ds] of deps) {
    indegree.set(name, ds.size);
    for (const d of ds) {
      dependents.get(d)!.add(name);
    }
  }

  // Min-heap of ready tasks (byte order).
  const heap: string[] = [];
  const less = (a: string, b: string): boolean => a < b;
  const push = (x: string): void => {
    heap.push(x);
    let i = heap.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (less(heap[i], heap[p])) {
        const t = heap[i]; heap[i] = heap[p]; heap[p] = t;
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
      for (;;) {
        const l = 2 * i + 1, r = 2 * i + 2;
        let m = i;
        if (l < heap.length && less(heap[l], heap[m])) m = l;
        if (r < heap.length && less(heap[r], heap[m])) m = r;
        if (m === i) break;
        const t = heap[i]; heap[i] = heap[m]; heap[m] = t;
        i = m;
      }
    }
    return top;
  };

  for (const [name, deg] of indegree) {
    if (deg === 0) push(name);
  }

  const out: string[] = [];
  const total = deps.size;
  while (heap.length > 0) {
    const n = pop();
    out.push(n);
    for (const dep of dependents.get(n)!) {
      const nd = indegree.get(dep)! - 1;
      indegree.set(dep, nd);
      if (nd === 0) push(dep);
    }
  }

  if (out.length !== total) {
    process.stdout.write("CYCLE\n");
  } else {
    if (out.length > 0) process.stdout.write(out.join("\n") + "\n");
  }
}

main();
