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

  // Parse
  const deps = new Map<string, Set<string>>();
  const ensure = (name: string): Set<string> => {
    let s = deps.get(name);
    if (s === undefined) {
      s = new Set<string>();
      deps.set(name, s);
    }
    return s;
  };

  const lines = text.split("\n");
  for (let raw of lines) {
    // strip trailing \r if present
    if (raw.endsWith("\r")) raw = raw.slice(0, -1);
    if (raw.trim() === "") continue;
    const colonIdx = raw.indexOf(":");
    if (colonIdx < 0) continue; // shouldn't happen per spec; ignore
    const name = raw.slice(0, colonIdx).trim();
    if (name === "") continue;
    const rest = raw.slice(colonIdx + 1).trim();
    const nameDeps = ensure(name);
    if (rest !== "") {
      for (const tok of rest.split(/\s+/)) {
        if (tok === "") continue;
        nameDeps.add(tok);
        ensure(tok);
      }
    }
  }

  // Kahn's algorithm with lexicographic min selection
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

  // Min-heap keyed by byte-value lexicographic comparison
  const cmp = (a: string, b: string): number => {
    const ba = new TextEncoder().encode(a);
    const bb = new TextEncoder().encode(b);
    const len = Math.min(ba.length, bb.length);
    for (let i = 0; i < len; i++) {
      if (ba[i] !== bb[i]) return ba[i] - bb[i];
    }
    return ba.length - bb.length;
  };

  const heap: string[] = [];
  const push = (x: string): void => {
    heap.push(x);
    let i = heap.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (cmp(heap[p], heap[i]) <= 0) break;
      [heap[p], heap[i]] = [heap[i], heap[p]];
      i = p;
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
        const r = 2 * i + 2;
        let m = i;
        if (l < n && cmp(heap[l], heap[m]) < 0) m = l;
        if (r < n && cmp(heap[r], heap[m]) < 0) m = r;
        if (m === i) break;
        [heap[m], heap[i]] = [heap[i], heap[m]];
        i = m;
      }
    }
    return top;
  };

  for (const [name, d] of indeg) {
    if (d === 0) push(name);
  }

  const order: string[] = [];
  while (heap.length > 0) {
    const cur = pop();
    order.push(cur);
    for (const dep of dependents.get(cur)!) {
      const nd = indeg.get(dep)! - 1;
      indeg.set(dep, nd);
      if (nd === 0) push(dep);
    }
  }

  if (order.length !== deps.size) {
    await Deno.stdout.write(new TextEncoder().encode("CYCLE\n"));
  } else {
    let out = "";
    for (const name of order) out += name + "\n";
    await Deno.stdout.write(new TextEncoder().encode(out));
  }
}

await main();
