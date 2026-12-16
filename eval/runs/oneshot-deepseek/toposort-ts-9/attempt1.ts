async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let text = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    text += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  text += decoder.decode();

  const deps = new Map<string, Set<string>>();
  const ensure = (name: string): Set<string> => {
    let s = deps.get(name);
    if (!s) {
      s = new Set<string>();
      deps.set(name, s);
    }
    return s;
  };

  for (const rawLine of text.split("\n")) {
    const line = rawLine.trim();
    if (line === "") continue;
    const colon = line.indexOf(":");
    if (colon < 0) continue;
    const name = line.slice(0, colon).trim();
    if (name === "") continue;
    const rest = line.slice(colon + 1).trim();
    const myDeps = ensure(name);
    if (rest !== "") {
      for (const d of rest.split(/\s+/)) {
        if (d === "") continue;
        ensure(d);
        myDeps.add(d);
      }
    }
  }

  // Kahn's algorithm with lexicographic min-heap (byte order).
  const indeg = new Map<string, number>();
  const dependents = new Map<string, string[]>();
  for (const name of deps.keys()) {
    indeg.set(name, 0);
    dependents.set(name, []);
  }
  for (const [name, ds] of deps) {
    for (const d of ds) {
      indeg.set(name, (indeg.get(name) ?? 0) + 1);
      dependents.get(d)!.push(name);
    }
  }

  // Simple binary min-heap on strings using byte comparison.
  const cmp = (a: string, b: string): number => {
    const ab = new TextEncoder().encode(a);
    const bb = new TextEncoder().encode(b);
    const len = Math.min(ab.length, bb.length);
    for (let i = 0; i < len; i++) {
      if (ab[i] !== bb[i]) return ab[i] - bb[i];
    }
    return ab.length - bb.length;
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
        [heap[m], heap[i]] = [heap[i], heap[m]];
        i = m;
      }
    }
    return top;
  };

  for (const [name, d] of indeg) {
    if (d === 0) push(name);
  }

  const out: string[] = [];
  while (heap.length > 0) {
    const name = pop()!;
    out.push(name);
    for (const dep of dependents.get(name)!) {
      const nd = indeg.get(dep)! - 1;
      indeg.set(dep, nd);
      if (nd === 0) push(dep);
    }
  }

  const enc = new TextEncoder();
  if (out.length !== deps.size) {
    await Deno.stdout.write(enc.encode("CYCLE\n"));
  } else if (out.length > 0) {
    await Deno.stdout.write(enc.encode(out.join("\n") + "\n"));
  }
}

await main();
