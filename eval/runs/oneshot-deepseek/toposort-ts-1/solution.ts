async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  for await (const chunk of Deno.stdin.readable) {
    chunks.push(chunk);
  }
  let totalLen = 0;
  for (const c of chunks) totalLen += c.length;
  const buf = new Uint8Array(totalLen);
  let off = 0;
  for (const c of chunks) {
    buf.set(c, off);
    off += c.length;
  }
  const input = decoder.decode(buf);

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

  for (const rawLine of input.split("\n")) {
    const line = rawLine.trim();
    if (line === "") continue;
    const colonIdx = line.indexOf(":");
    if (colonIdx === -1) continue;
    const name = line.slice(0, colonIdx).trim();
    if (name === "") continue;
    const rest = line.slice(colonIdx + 1).trim();
    const depSet = ensure(name);
    if (rest !== "") {
      for (const tok of rest.split(/\s+/)) {
        if (tok === "") continue;
        depSet.add(tok);
        ensure(tok);
      }
    }
  }

  if (deps.size === 0) {
    return;
  }

  // Build reverse adjacency: for each task, list of tasks that depend on it.
  const dependents = new Map<string, string[]>();
  for (const name of deps.keys()) {
    dependents.set(name, []);
  }
  const indeg = new Map<string, number>();
  for (const [name, depSet] of deps) {
    indeg.set(name, depSet.size);
    for (const d of depSet) {
      dependents.get(d)!.push(name);
    }
  }

  // Min-heap of ready tasks (lexicographically smallest first)
  const heap: string[] = [];
  const cmp = (a: string, b: string): number => (a < b ? -1 : a > b ? 1 : 0);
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
      for (;;) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let smallest = i;
        if (l < n && cmp(heap[l], heap[smallest]) < 0) smallest = l;
        if (r < n && cmp(heap[r], heap[smallest]) < 0) smallest = r;
        if (smallest === i) break;
        [heap[smallest], heap[i]] = [heap[i], heap[smallest]];
        i = smallest;
      }
    }
    return top;
  };

  for (const [name, d] of indeg) {
    if (d === 0) push(name);
  }

  const out: string[] = [];
  while (heap.length > 0) {
    const name = pop();
    out.push(name);
    for (const dependent of dependents.get(name)!) {
      const nd = indeg.get(dependent)! - 1;
      indeg.set(dependent, nd);
      if (nd === 0) push(dependent);
    }
  }

  if (out.length !== deps.size) {
    await Deno.stdout.write(new TextEncoder().encode("CYCLE\n"));
  } else {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + (out.length > 0 ? "\n" : "")));
  }
}

await main();
