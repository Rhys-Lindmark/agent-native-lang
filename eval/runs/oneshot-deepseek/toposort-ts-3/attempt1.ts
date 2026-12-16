async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const raw = decoder.decode(await Deno.stdin.readable ? await readAll(Deno.stdin) : new Uint8Array());
  const lines = raw.split("\n");

  const deps = new Map<string, Set<string>>();
  const allNames = new Set<string>();

  const ensure = (name: string): Set<string> => {
    let s = deps.get(name);
    if (s === undefined) {
      s = new Set<string>();
      deps.set(name, s);
    }
    allNames.add(name);
    return s;
  };

  for (const line of lines) {
    const trimmed = line.trim();
    if (trimmed === "") continue;
    const colonIdx = trimmed.indexOf(":");
    if (colonIdx === -1) {
      // No colon: treat entire line as a task with no deps? Task says form `name: deps`.
      // Be safe: treat as name with empty deps.
      ensure(trimmed);
      continue;
    }
    const name = trimmed.slice(0, colonIdx).trim();
    const rest = trimmed.slice(colonIdx + 1).trim();
    const depSet = ensure(name);
    if (rest !== "") {
      for (const d of rest.split(/\s+/)) {
        if (d === "") continue;
        ensure(d);
        depSet.add(d);
      }
    }
  }

  // Kahn's algorithm with lexicographic tie-breaking.
  // indegree = number of dependencies not yet emitted.
  const indegree = new Map<string, number>();
  const dependents = new Map<string, Set<string>>();
  for (const name of allNames) {
    indegree.set(name, 0);
    dependents.set(name, new Set());
  }
  for (const [name, ds] of deps) {
    indegree.set(name, ds.size);
    for (const d of ds) {
      dependents.get(d)!.add(name);
    }
  }

  // Min-heap by byte order.
  const heap: string[] = [];
  const less = (a: string, b: string): boolean => {
    // Compare by byte value (UTF-8). Names are ASCII letters/digits/underscore,
    // so JS string comparison matches byte order.
    return a < b;
  };
  const push = (x: string): void => {
    heap.push(x);
    let i = heap.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (less(heap[i]!, heap[p]!)) {
        [heap[i], heap[p]] = [heap[p]!, heap[i]!];
        i = p;
      } else break;
    }
  };
  const pop = (): string | undefined => {
    if (heap.length === 0) return undefined;
    const top = heap[0]!;
    const last = heap.pop()!;
    if (heap.length > 0) {
      heap[0] = last;
      let i = 0;
      const n = heap.length;
      while (true) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let m = i;
        if (l < n && less(heap[l]!, heap[m]!)) m = l;
        if (r < n && less(heap[r]!, heap[m]!)) m = r;
        if (m === i) break;
        [heap[i], heap[m]] = [heap[m]!, heap[i]!];
        i = m;
      }
    }
    return top;
  };

  for (const name of allNames) {
    if (indegree.get(name) === 0) push(name);
  }

  const order: string[] = [];
  while (true) {
    const n = pop();
    if (n === undefined) break;
    order.push(n);
    for (const dep of dependents.get(n)!) {
      const v = indegree.get(dep)! - 1;
      indegree.set(dep, v);
      if (v === 0) push(dep);
    }
  }

  const out = order.length === allNames.size ? order.join("\n") + (order.length > 0 ? "\n" : "") : "CYCLE\n";
  await Deno.stdout.write(new TextEncoder().encode(out));
}

async function readAll(r: ReadableStream<Uint8Array>): Promise<Uint8Array> {
  const chunks: Uint8Array[] = [];
  let total = 0;
  const reader = r.getReader();
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    if (value) {
      chunks.push(value);
      total += value.length;
    }
  }
  const out = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    out.set(c, off);
    off += c.length;
  }
  return out;
}

await main();
