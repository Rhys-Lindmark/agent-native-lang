async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  const text = decoder.decode(all);

  const deps = new Map<string, Set<string>>();

  const ensure = (name: string): Set<string> => {
    let s = deps.get(name);
    if (s === undefined) {
      s = new Set<string>();
      deps.set(name, s);
    }
    return s;
  };

  for (const rawLine of text.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (line.length === 0) continue;
    const colon = line.indexOf(":");
    if (colon < 0) continue;
    const name = line.slice(0, colon).trim();
    if (name.length === 0) continue;
    const rest = line.slice(colon + 1).trim();
    const myDeps = ensure(name);
    if (rest.length > 0) {
      for (const d of rest.split(/\s+/)) {
        if (d.length === 0) continue;
        ensure(d);
        myDeps.add(d);
      }
    }
  }

  if (deps.size === 0) return;

  // Build reverse adjacency: dep -> dependents, and indegree = number of deps.
  const dependents = new Map<string, string[]>();
  const indegree = new Map<string, number>();
  for (const name of deps.keys()) {
    dependents.set(name, []);
    indegree.set(name, 0);
  }
  for (const [name, ds] of deps) {
    indegree.set(name, ds.size);
    for (const d of ds) {
      const arr = dependents.get(d)!;
      arr.push(name);
    }
  }

  // Min-heap of ready tasks, ordered by byte value.
  const heap: string[] = [];
  const less = (a: string, b: string): boolean => {
    const la = a.length, lb = b.length;
    const m = la < lb ? la : lb;
    for (let i = 0; i < m; i++) {
      const ca = a.charCodeAt(i);
      const cb = b.charCodeAt(i);
      if (ca !== cb) return ca < cb;
    }
    return la < lb;
  };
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
      const n = heap.length;
      while (true) {
        const l = 2 * i + 1;
        const r = l + 1;
        let smallest = i;
        if (l < n && less(heap[l], heap[smallest])) smallest = l;
        if (r < n && less(heap[r], heap[smallest])) smallest = r;
        if (smallest === i) break;
        const t = heap[i]; heap[i] = heap[smallest]; heap[smallest] = t;
        i = smallest;
      }
    }
    return top;
  };

  for (const [name, deg] of indegree) {
    if (deg === 0) push(name);
  }

  const out: string[] = [];
  let processed = 0;
  while (heap.length > 0) {
    const name = pop();
    out.push(name);
    processed++;
    for (const dep of dependents.get(name)!) {
      const nd = indegree.get(dep)! - 1;
      indegree.set(dep, nd);
      if (nd === 0) push(dep);
    }
  }

  if (processed !== deps.size) {
    await Deno.stdout.write(new TextEncoder().encode("CYCLE\n"));
    return;
  }

  const result = out.join("\n") + "\n";
  await Deno.stdout.write(new TextEncoder().encode(result));
}

await main();
