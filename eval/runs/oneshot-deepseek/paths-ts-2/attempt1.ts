const MOD = 1000000007;

const data = await (async () => {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(1 << 16);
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
  return new TextDecoder().decode(all);
})();

const tokens = data.split(/\s+/).filter((s) => s.length > 0);
let pos = 0;
const nextInt = (): number => Number(tokens[pos++]);

const N = nextInt();
const M = nextInt();

type Edge = { to: number; w: number };
const adj: Edge[][] = Array.from({ length: N + 1 }, () => []);

for (let i = 0; i < M; i++) {
  const u = nextInt();
  const v = nextInt();
  const w = nextInt();
  adj[u].push({ to: v, w });
}

const Q = nextInt();
const queries: [number, number][] = [];
for (let i = 0; i < Q; i++) {
  const s = nextInt();
  const t = nextInt();
  queries.push([s, t]);
}

function dijkstra(src: number, dst: number): [number, number] {
  if (src === dst) return [0, 1];
  const INF = Infinity;
  const dist = new Float64Array(N + 1).fill(INF);
  const cnt = new Int32Array(N + 1).fill(0);
  const visited = new Uint8Array(N + 1);

  // Binary heap
  const heapDist: number[] = [];
  const heapNode: number[] = [];

  const push = (d: number, v: number): void => {
    heapDist.push(d);
    heapNode.push(v);
    let i = heapDist.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (heapDist[p] <= heapDist[i]) break;
      [heapDist[p], heapDist[i]] = [heapDist[i], heapDist[p]];
      [heapNode[p], heapNode[i]] = [heapNode[i], heapNode[p]];
      i = p;
    }
  };

  const pop = (): [number, number] => {
    const d = heapDist[0];
    const v = heapNode[0];
    const last = heapDist.length - 1;
    heapDist[0] = heapDist[last];
    heapNode[0] = heapNode[last];
    heapDist.pop();
    heapNode.pop();
    let i = 0;
    const len = heapDist.length;
    while (true) {
      const l = 2 * i + 1;
      const r = 2 * i + 2;
      let smallest = i;
      if (l < len && heapDist[l] < heapDist[smallest]) smallest = l;
      if (r < len && heapDist[r] < heapDist[smallest]) smallest = r;
      if (smallest === i) break;
      [heapDist[smallest], heapDist[i]] = [heapDist[i], heapDist[smallest]];
      [heapNode[smallest], heapNode[i]] = [heapNode[i], heapNode[smallest]];
      i = smallest;
    }
    return [d, v];
  };

  dist[src] = 0;
  cnt[src] = 1;
  push(0, src);

  while (heapDist.length > 0) {
    const [d, u] = pop();
    if (visited[u]) continue;
    if (d > dist[u]) continue;
    visited[u] = 1;
    if (u === dst) break;
    for (const e of adj[u]) {
      const nd = d + e.w;
      if (nd < dist[e.to]) {
        dist[e.to] = nd;
        cnt[e.to] = cnt[u];
        push(nd, e.to);
      } else if (nd === dist[e.to]) {
        cnt[e.to] = (cnt[e.to] + cnt[u]) % MOD;
      }
    }
  }

  if (dist[dst] === INF) return [-1, 0];
  return [dist[dst], cnt[dst]];
}

const out: string[] = [];
for (const [s, t] of queries) {
  const [d, c] = dijkstra(s, t);
  out.push(`${d} ${c}`);
}

await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
