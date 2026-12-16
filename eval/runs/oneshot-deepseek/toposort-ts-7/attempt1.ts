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
    if (colon === -1) continue;
    const name = line.substring(0, colon).trim();
    if (name === "") continue;
    const rest = line.substring(colon + 1).trim();
    const myDeps = ensure(name);
    if (rest !== "") {
      for (const tok of rest.split(/\s+/)) {
        if (tok === "") continue;
        myDeps.add(tok);
        ensure(tok);
      }
    }
  }

  // Kahn's algorithm with lexicographic min-heap on ready nodes.
  const indegree = new Map<string, number>();
  const dependents = new Map<string, string[]>();
  for (const name of deps.keys()) {
    indegree.set(name, 0);
    dependents.set(name, []);
  }
  for (const [name, ds] of deps) {
    for (const d of ds) {
      indegree.set(name, (indegree.get(name) ?? 0) + 1);
      dependents.get(d)!.push(name);
    }
  }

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
      while (true) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let m = i;
        if (l < heap.length && cmp(heap[l], heap[m]) < 0) m = l;
        if (r < heap.length && cmp(heap[r], heap[m]) < 0) m = r;
        if (m === i) break;
        [heap[m], heap[i]] = [heap[i], heap[m]];
        i = m;
      }
    }
    return top;
  };

  for (const [name, deg] of indegree) {
    if (deg === 0) push(name);
  }

  const out: string[] = [];
  while (heap.length > 0) {
    const n = pop();
    out.push(n);
    for (const dep of dependents.get(n)!) {
      const nd = (indegree.get(dep) ?? 0) - 1;
      indegree.set(dep, nd);
      if (nd === 0) push(dep);
    }
  }

  if (out.length !== deps.size) {
    await Deno.stdout.write(new TextEncoder().encode("CYCLE\n"));
  } else if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

await main();
