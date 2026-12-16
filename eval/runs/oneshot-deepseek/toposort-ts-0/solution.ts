const decoder = new TextDecoder();

async function readAll(): Promise<Uint8Array> {
  const chunks: Uint8Array[] = [];
  const reader = Deno.stdin.readable.getReader();
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    if (value) chunks.push(value);
  }
  reader.releaseLock();
  let total = 0;
  for (const c of chunks) total += c.length;
  const out = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    out.set(c, off);
    off += c.length;
  }
  return out;
}

const bytes = await readAll();
const text = decoder.decode(bytes);

// Parse
const deps = new Map<string, Set<string>>();
const nameRe = /^[A-Za-z0-9_]+$/;

function addTask(name: string): Set<string> {
  let s = deps.get(name);
  if (!s) {
    s = new Set<string>();
    deps.set(name, s);
  }
  return s;
}

for (const rawLine of text.split("\n")) {
  const line = rawLine.trim();
  if (line === "") continue;
  const colon = line.indexOf(":");
  if (colon < 0) continue; // malformed line; ignore
  const name = line.slice(0, colon).trim();
  if (!nameRe.test(name)) continue;
  const rest = line.slice(colon + 1).trim();
  const s = addTask(name);
  if (rest !== "") {
    for (const dep of rest.split(/\s+/)) {
      if (dep === "") continue;
      if (!nameRe.test(dep)) continue;
      addTask(dep);
      s.add(dep);
    }
  }
}

// Kahn's algorithm with a sorted ready list (lexicographic by byte value)
const indegree = new Map<string, number>();
const dependents = new Map<string, Set<string>>();

for (const name of deps.keys()) {
  indegree.set(name, 0);
  dependents.set(name, new Set<string>());
}

for (const [name, ds] of deps) {
  for (const d of ds) {
    indegree.set(name, (indegree.get(name) ?? 0) + 1);
    dependents.get(d)!.add(name);
  }
}

function cmp(a: string, b: string): number {
  const n = Math.min(a.length, b.length);
  for (let i = 0; i < n; i++) {
    const ca = a.charCodeAt(i);
    const cb = b.charCodeAt(i);
    if (ca !== cb) return ca - cb;
  }
  return a.length - b.length;
}

const ready: string[] = [];
for (const [name, deg] of indegree) {
  if (deg === 0) ready.push(name);
}
ready.sort(cmp);

const output: string[] = [];
let processed = 0;
const total = deps.size;

while (ready.length > 0) {
  const name = ready.shift()!;
  output.push(name);
  processed++;
  const outs = dependents.get(name)!;
  const newlyReady: string[] = [];
  for (const dep of outs) {
    const d = (indegree.get(dep) ?? 0) - 1;
    indegree.set(dep, d);
    if (d === 0) newlyReady.push(dep);
  }
  for (const n of newlyReady) {
    let lo = 0;
    let hi = ready.length;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (cmp(ready[mid], n) < 0) lo = mid + 1;
      else hi = mid;
    }
    ready.splice(lo, 0, n);
  }
}

if (processed !== total) {
  console.log("CYCLE");
} else if (output.length > 0) {
  console.log(output.join("\n"));
}
