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

  for (const rawLine of text.split("\n")) {
    const line = rawLine.trim();
    if (line === "") continue;
    const colon = line.indexOf(":");
    let name: string;
    let rest: string;
    if (colon === -1) {
      // Treat entire line as a name with no deps? Task says form name: deps.
      // But be safe: treat as name alone.
      name = line;
      rest = "";
    } else {
      name = line.slice(0, colon).trim();
      rest = line.slice(colon + 1);
    }
    if (name === "") continue;
    const set = ensure(name);
    for (const tok of rest.split(/\s+/)) {
      if (tok === "") continue;
      set.add(tok);
      ensure(tok);
    }
  }

  // Kahn's algorithm with lexicographic min-heap (by byte value).
  // Compute indegree = number of dependencies not yet emitted.
  const indeg = new Map<string, number>();
  const dependents = new Map<string, string[]>();
  for (const name of deps.keys()) {
    indeg.set(name, 0);
    dependents.set(name, []);
  }
  for (const [name, ds] of deps) {
    indeg.set(name, ds.size);
    for (const d of ds) {
      dependents.get(d)!.push(name);
    }
  }

  // Min-heap on strings by byte value.
  const cmp = (a: string, b: string): number => {
    const la = a.length, lb = b.length;
    const n = la < lb ? la : lb;
    for (let i = 0; i < n; i++) {
      const ca = a.charCodeAt(i);
      const cb = b.charCodeAt(i);
      if (ca !== cb) return ca - cb;
    }
    return la - lb;
  };
  const heap: string[] = [];
  const push = (x: string): void => {
    heap.push(x);
    let i = heap.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (cmp(heap[p], heap[i]) <= 0) break;
      const t = heap[p]; heap[p] = heap[i]; heap[i] = t;
      i = p;
    }
  };
  const pop = (): string | undefined => {
    if (heap.length === 0) return undefined;
    const top = heap[0];
    const last = heap.pop()!;
    if (heap.length > 0) {
      heap[0] = last;
      let i = 0;
      const n = heap.length;
      while (true) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let m = i;
        if (l < n && cmp(heap[l], heap[m]) < 0) m = l;
        if (r < n && cmp(heap[r], heap[m]) < 0) m = r;
        if (m === i) break;
        const t = heap[m]; heap[m] = heap[i]; heap[i] = t;
        i = m;
      }
    }
    return top;
  };

  for (const [name, d] of indeg) {
    if (d === 0) push(name);
  }

  const out: string[] = [];
  while (true) {
    const cur = pop();
    if (cur === undefined) break;
    out.push(cur);
    for (const dep of dependents.get(cur)!) {
      const nd = indeg.get(dep)! - 1;
      indeg.set(dep, nd);
      if (nd === 0) push(dep);
    }
  }

  if (out.length !== deps.size) {
    await Deno.stdout.write(new TextEncoder().encode("CYCLE\n"));
  } else {
    if (out.length > 0) {
      await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
    }
  }
}

await main();
