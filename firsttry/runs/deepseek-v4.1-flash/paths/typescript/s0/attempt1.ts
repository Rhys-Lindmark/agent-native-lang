import * as fs from "fs";

const MOD = 1000000007;

function main(): void {
  const data = fs.readFileSync(0, "utf8");
  const tokens = data.split(/\s+/).filter((x) => x.length > 0);
  let idx = 0;

  const N = parseInt(tokens[idx++], 10);
  const M = parseInt(tokens[idx++], 10);

  const edges: { u: number; v: number; w: number }[] = [];
  for (let i = 0; i < M; i++) {
    const u = parseInt(tokens[idx++], 10);
    const v = parseInt(tokens[idx++], 10);
    const w = parseInt(tokens[idx++], 10);
    edges.push({ u, v, w });
  }

  const Q = parseInt(tokens[idx++], 10);
  const queries: { s: number; t: number }[] = [];
  for (let i = 0; i < Q; i++) {
    const s = parseInt(tokens[idx++], 10);
    const t = parseInt(tokens[idx++], 10);
    queries.push({ s, t });
  }

  // Build adjacency list
  const adj: { to: number; w: number }[][] = [];
  for (let i = 0; i <= N; i++) adj.push([]);
  for (const e of edges) {
    adj[e.u].push({ to: e.v, w: e.w });
  }

  const outLines: string[] = [];

  for (const q of queries) {
    const s = q.s;
    const t = q.t;

    // Dijkstra from s
    const dist: number[] = new Array(N + 1).fill(Infinity);
    const count: number[] = new Array(N + 1).fill(0);
    const visited: boolean[] = new Array(N + 1).fill(false);

    dist[s] = 0;
    count[s] = 1;

    // Simple binary heap
    type HeapItem = { d: number; node: number };
    const heap: HeapItem[] = [];
    const push = (item: HeapItem): void => {
      heap.push(item);
      let i = heap.length - 1;
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (heap[p].d <= heap[i].d) break;
        const tmp = heap[p];
        heap[p] = heap[i];
        heap[i] = tmp;
        i = p;
      }
    };
    const pop = (): HeapItem | undefined => {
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
          let smallest = i;
          if (l < n && heap[l].d < heap[smallest].d) smallest = l;
          if (r < n && heap[r].d < heap[smallest].d) smallest = r;
          if (smallest === i) break;
          const tmp = heap[smallest];
          heap[smallest] = heap[i];
          heap[i] = tmp;
          i = smallest;
        }
      }
      return top;
    };

    push({ d: 0, node: s });

    while (heap.length > 0) {
      const cur = pop()!;
      const u = cur.node;
      if (visited[u]) continue;
      visited[u] = true;

      for (const e of adj[u]) {
        const v = e.to;
        if (visited[v]) continue;
        const nd = dist[u] + e.w;
        if (nd < dist[v]) {
          dist[v] = nd;
          count[v] = count[u];
          push({ d: nd, node: v });
        } else if (nd === dist[v]) {
          count[v] = (count[v] + count[u]) % MOD;
        }
      }
    }

    if (dist[t] === Infinity) {
      outLines.push("-1 0");
    } else {
      outLines.push(`${dist[t]} ${count[t] % MOD}`);
    }
  }

  process.stdout.write(outLines.join("\n") + "\n");
}

main();
