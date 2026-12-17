'use strict';

const fs = require('fs');

function main() {
  const data = fs.readFileSync(0, 'utf8');
  const tokens = data.split(/\s+/).filter(t => t.length > 0);
  let idx = 0;
  const nextInt = () => Number(tokens[idx++]);

  const MOD = 1000000007;

  const N = nextInt();
  const M = nextInt();

  // adjacency list
  const adj = Array.from({ length: N + 1 }, () => []);
  for (let i = 0; i < M; i++) {
    const u = nextInt();
    const v = nextInt();
    const w = nextInt();
    adj[u].push([v, w]);
  }

  const Q = nextInt();
  const queries = [];
  for (let i = 0; i < Q; i++) {
    const s = nextInt();
    const t = nextInt();
    queries.push([s, t]);
  }

  const out = [];

  for (let qi = 0; qi < Q; qi++) {
    const [s, t] = queries[qi];

    // Dijkstra from s
    const INF = Infinity;
    const dist = new Array(N + 1).fill(INF);
    const cnt = new Array(N + 1).fill(0);
    const visited = new Uint8Array(N + 1);

    dist[s] = 0;
    cnt[s] = 1;

    // Simple binary heap
    const heap = [];
    const push = (d, node) => {
      heap.push([d, node]);
      let i = heap.length - 1;
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (heap[p][0] <= heap[i][0]) break;
        const tmp = heap[p];
        heap[p] = heap[i];
        heap[i] = tmp;
        i = p;
      }
    };
    const pop = () => {
      const top = heap[0];
      const last = heap.pop();
      if (heap.length > 0) {
        heap[0] = last;
        let i = 0;
        const n = heap.length;
        while (true) {
          let l = 2 * i + 1;
          let r = 2 * i + 2;
          let smallest = i;
          if (l < n && heap[l][0] < heap[smallest][0]) smallest = l;
          if (r < n && heap[r][0] < heap[smallest][0]) smallest = r;
          if (smallest === i) break;
          const tmp = heap[i];
          heap[i] = heap[smallest];
          heap[smallest] = tmp;
          i = smallest;
        }
      }
      return top;
    };

    push(0, s);

    while (heap.length > 0) {
      const [d, u] = pop();
      if (visited[u]) continue;
      visited[u] = 1;

      if (d > dist[u]) continue;

      const edges = adj[u];
      for (let e = 0; e < edges.length; e++) {
        const v = edges[e][0];
        const w = edges[e][1];
        const nd = d + w;
        if (nd < dist[v]) {
          dist[v] = nd;
          cnt[v] = cnt[u];
          push(nd, v);
        } else if (nd === dist[v]) {
          cnt[v] = (cnt[v] + cnt[u]) % MOD;
        }
      }
    }

    if (dist[t] === INF) {
      out.push('-1 0');
    } else {
      out.push(dist[t] + ' ' + cnt[t]);
    }
  }

  process.stdout.write(out.join('\n') + '\n');
}

main();
