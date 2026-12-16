// Topological sort with lexicographic tie-breaking (by byte value).
// Reads lines of form `name: dep1 dep2 ...` from stdin, writes sorted tasks to stdout.

async function readAllStdin(): Promise<string> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const out = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    out.set(c, off);
    off += c.length;
  }
  return new TextDecoder().decode(out);
}

function compareBytes(a: string, b: string): number {
  const enc = new TextEncoder();
  const ab = enc.encode(a);
  const bb = enc.encode(b);
  const n = Math.min(ab.length, bb.length);
  for (let i = 0; i < n; i++) {
    if (ab[i] !== bb[i]) return ab[i] - bb[i];
  }
  return ab.length - bb.length;
}

// Min-heap of strings ordered by byte value.
class MinHeap {
  private data: string[] = [];
  get size(): number {
    return this.data.length;
  }
  push(x: string): void {
    this.data.push(x);
    let i = this.data.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (compareBytes(this.data[i], this.data[p]) < 0) {
        const t = this.data[i];
        this.data[i] = this.data[p];
        this.data[p] = t;
        i = p;
      } else break;
    }
  }
  pop(): string | undefined {
    if (this.data.length === 0) return undefined;
    const top = this.data[0];
    const last = this.data.pop()!;
    if (this.data.length > 0) {
      this.data[0] = last;
      let i = 0;
      const n = this.data.length;
      while (true) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let smallest = i;
        if (l < n && compareBytes(this.data[l], this.data[smallest]) < 0) smallest = l;
        if (r < n && compareBytes(this.data[r], this.data[smallest]) < 0) smallest = r;
        if (smallest === i) break;
        const t = this.data[i];
        this.data[i] = this.data[smallest];
        this.data[smallest] = t;
        i = smallest;
      }
    }
    return top;
  }
}

const NAME_RE = /^[A-Za-z0-9_]+$/;

async function main(): Promise<void> {
  const input = await readAllStdin();
  const lines = input.split(/\r?\n/);

  // deps.get(name) = set of dependencies of name
  const deps = new Map<string, Set<string>>();
  const ensure = (name: string): Set<string> => {
    let s = deps.get(name);
    if (s === undefined) {
      s = new Set<string>();
      deps.set(name, s);
    }
    return s;
  };

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (line === "") continue;
    const colon = line.indexOf(":");
    if (colon === -1) continue; // ignore malformed lines
    const name = line.slice(0, colon).trim();
    if (!NAME_RE.test(name)) continue;
    const rest = line.slice(colon + 1).trim();
    const dset = ensure(name);
    if (rest !== "") {
      for (const tok of rest.split(/\s+/)) {
        if (tok === "") continue;
        if (!NAME_RE.test(tok)) continue;
        dset.add(tok);
        ensure(tok); // dependency-only names are still tasks
      }
    }
  }

  if (deps.size === 0) {
    return; // empty input prints nothing
  }

  // Build reverse edges: dependents.get(dep) = set of tasks that depend on dep.
  const dependents = new Map<string, Set<string>>();
  const indegree = new Map<string, number>();
  for (const name of deps.keys()) {
    dependents.set(name, new Set<string>());
    indegree.set(name, 0);
  }
  for (const [name, dset] of deps) {
    // dedupe handled by Set
    indegree.set(name, dset.size);
    for (const d of dset) {
      dependents.get(d)!.add(name);
    }
  }

  const heap = new MinHeap();
  for (const [name, deg] of indegree) {
    if (deg === 0) heap.push(name);
  }

  const order: string[] = [];
  while (heap.size > 0) {
    const cur = heap.pop()!;
    order.push(cur);
    for (const dep of dependents.get(cur)!) {
      const nd = indegree.get(dep)! - 1;
      indegree.set(dep, nd);
      if (nd === 0) heap.push(dep);
    }
  }

  if (order.length !== deps.size) {
    console.log("CYCLE");
    return;
  }

  console.log(order.join("\n"));
}

await main();
