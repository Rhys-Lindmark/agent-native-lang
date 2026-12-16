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
    const name = line.slice(0, colon).trim();
    if (name === "") continue;
    const rest = line.slice(colon + 1).trim();
    const set = ensure(name);
    if (rest !== "") {
      for (const dep of rest.split(/\s+/)) {
        if (dep === "") continue;
        ensure(dep);
        set.add(dep);
      }
    }
  }

  // Compute in-degree: number of dependencies each task has.
  const indeg = new Map<string, number>();
  for (const [name, set] of deps) {
    indeg.set(name, set.size);
  }

  // Build reverse adjacency: for each dep, which tasks depend on it.
  const dependents = new Map<string, string[]>();
  for (const name of deps.keys()) {
    dependents.set(name, []);
  }
  for (const [name, set] of deps) {
    for (const dep of set) {
      dependents.get(dep)!.push(name);
    }
  }

  // Ready set: tasks with zero dependencies. Use a sorted structure.
  const ready: string[] = [];
  for (const [name, d] of indeg) {
    if (d === 0) ready.push(name);
  }
  ready.sort();

  const output: string[] = [];
  const visited = new Set<string>();

  // Simple binary min-heap or use sorted array insertion; sizes are modest.
  // We'll use a sorted array with binary search insertion.
  const insertSorted = (arr: string[], v: string): void => {
    let lo = 0;
    let hi = arr.length;
    while (lo < hi) {
      const mid = (lo + hi) >>> 1;
      if (arr[mid] < v) lo = mid + 1;
      else hi = mid;
    }
    arr.splice(lo, 0, v);
  };

  while (ready.length > 0) {
    const cur = ready.shift()!;
    if (visited.has(cur)) continue;
    visited.add(cur);
    output.push(cur);
    const ds = dependents.get(cur)!;
    for (const d of ds) {
      const nd = (indeg.get(d) ?? 0) - 1;
      indeg.set(d, nd);
      if (nd === 0) {
        insertSorted(ready, d);
      }
    }
  }

  if (visited.size !== deps.size) {
    await Deno.stdout.write(new TextEncoder().encode("CYCLE\n"));
    return;
  }

  if (output.length === 0) return;

  const out = output.join("\n") + "\n";
  await Deno.stdout.write(new TextEncoder().encode(out));
}

await main();
