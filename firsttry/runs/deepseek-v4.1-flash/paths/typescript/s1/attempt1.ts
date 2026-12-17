import * as fs from "fs";

const MOD = 1000000007;

function main(): void {
  const data = fs.readFileSync(0, "utf8");
  const tokens = data.split(/\s+/).filter((x) => x.length > 0);
  let idx = 0;
  const nextInt = (): number => {
    return parseInt(tokens[idx++], 10);
  };

  const N = nextInt();
  const M = nextInt();

  // Build adjacency list
  const adj: { to: number; w: number }[][] = new Array(N + 1);
  for (let i = 0; i <= N; i++) adj[i] = [];
  for (let i = 0; i < M; i++) {
    const u = nextInt();
    const v = nextInt();
    const w = nextInt();
    adj[u].push({ to: v, w });
  }

  const Q = nextInt();
  const queries: { s: number; t: number }[] = [];
  for (let i = 0; i < Q; i++) {
    const s = nextInt();
    const t = nextInt();
    queries.push({ s, t });
  }

  const out: string[] = [];

  // Cache results per source
  const cache = new Map<number, { dist: Float64Array; cnt: Float64Array }>();

  for (const { s, t } of queries) {
    let res = cache.get(s);
    if (!res) {
      res = dijkstra(s, N, adj);
      cache.set(s, res);
    }
    const d = res.dist[t];
    if (d === Infinity) {
      out.push("-1 0");
    } else {
      out.push(`${d} ${res.cnt[t]}`);
    }
  }

  process.stdout.write(out.join("\n") + (out.length > 0 ? "\n" : ""));
}

function dijkstra(
  src: number,
  N: number,
  adj: { to: number; w: number }[][]
): { dist: Float64Array; cnt: Float64Array } {
  const dist = new Float64Array(N + 1).fill(Infinity);
  const cnt = new Float64Array(N + 1);
  const visited = new Uint8Array(N + 1);

  dist[src] = 0;
  cnt[src] = 1;

  // Simple binary heap
  // We'll use arrays as a heap of [dist, node]
  const heapD: number[] = [];
  const heapN: number[] = [];

  const push = (d: number, n: number): void => {
    heapD.push(d);
    heapN.push(n);
    let i = heapD.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (heapD[p] > heapD[i] || (heapD[p] === heapD[i] && heapN[p] > heapN[i])) {
        // swap
        let td = heapD[p]; heapD[p] = heapD[i]; heapD[i] = td;
        let tn = heapN[p]; heapN[p] = heapN[i]; heapN[i] = tn;
        i = p;
      } else break;
    }
  };

  const pop = (): [number, number] => {
    const d = heapD[0];
    const n = heapN[0];
    const lastD = heapD.pop()!;
    const lastN = heapN.pop()!;
    if (heapD.length > 0) {
      heapD[0] = lastD;
      heapN[0] = lastN;
      let i = 0;
      const len = heapD.length;
      while (true) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let smallest = i;
        if (l < len && (heapD[l] < heapD[smallest] || (heapD[l] === heapD[smallest] && heapN[l] < heapN[smallest]))) smallest = l;
        if (r < len && (heapD[r] < heapD[smallest] || (heapD[r] === heapD[smallest] && heapN[r] < heapN[smallest]))) smallest = r;
        if (smallest !== i) {
          let td = heapD[smallest]; heapD[smallest] = heapD[i]; heapD[i] = td;
          let tn = heapN[smallest]; heapN[smallest] = heapN[i]; heapN[i] = tn;
          i = smallest;
        } else break;
      }
    }
    return [d, n];
  };

  push(0, src);

  while (heapD.length > 0) {
    const [d, u] = pop();
    if (visited[u]) continue;
    if (d > dist[u]) continue;
    visited[u] = 1;

    for (const e of adj[u]) {
      const v = e.to;
      const nd = d + e.w;
      if (nd < dist[v]) {
        dist[v] = nd;
        cnt[v] = cnt[u];
        push(nd, v);
      } else if (nd === dist[v]) {
        cnt[v] = (cnt[v] + cnt[u]) % MOD;
      }
    }
  }

  // Convert counts to integers
  const cntInt = new Float64Array(N + 1);
  for (let i = 0; i <= N; i++) cntInt[i] = cnt[i];
  return { dist, cnt: cntInt };
}

main();
