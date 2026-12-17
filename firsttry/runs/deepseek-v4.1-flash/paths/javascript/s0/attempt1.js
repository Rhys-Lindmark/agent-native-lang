'use strict';

const MOD = 1000000007;

function main() {
  const data = require('fs').readFileSync(0, 'utf8');
  const tokens = data.split(/\s+/).filter(Boolean).map(Number);
  let idx = 0;

  const N = tokens[idx++];
  const M = tokens[idx++];

  // Build adjacency list
  const adj = Array.from({ length: N + 1 }, () => []);
  for (let i = 0; i < M; i++) {
    const u = tokens[idx++];
    const v = tokens[idx++];
    const w = tokens[idx++];
    adj[u].push([v, w]);
  }

  const Q = tokens[idx++];
  const queries = [];
  for (let i = 0; i < Q; i++) {
    const s = tokens[idx++];
    const t = tokens[idx++];
    queries.push([s, t]);
  }

  // Cache results per source
  const cache = new Map();

  function dijkstra(src) {
    if (cache.has(src)) return cache.get(src);

    const dist = new Float64Array(N + 1).fill(Infinity);
    const count = new Int32Array(N + 1);
    const visited = new Uint8Array(N + 1);

    dist[src] = 0;
    count[src] = 1;

    // Simple binary heap
    const heap = [];
    function push(d, v) {
      heap.push([d, v]);
      let i = heap.length - 1;
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (heap[p][0] <= heap[i][0]) break;
        const tmp = heap[p]; heap[p] = heap[i]; heap[i] = tmp;
        i = p;
      }
    }
    function pop() {
      const top = heap[0];
      const last = heap.pop();
      if (heap.length > 0) {
        heap[0] = last;
        let i = 0;
        const n = heap.length;
        while (true) {
          let l = 2 * i + 1, r = 2 * i + 2, smallest = i;
          if (l < n && heap[l][0] < heap[smallest][0]) smallest = l;
          if (r < n && heap[r][0] < heap[smallest][0]) smallest = r;
          if (smallest === i) break;
          const tmp = heap[i]; heap[i] = heap[smallest]; heap[smallest] = tmp;
          i = smallest;
        }
      }
      return top;
    }

    push(0, src);

    while (heap.length > 0) {
      const [d, u] = pop();
      if (visited[u]) continue;
      visited[u] = 1;
      if (d > dist[u]) continue;

      const edges = adj[u];
      for (let k = 0; k < edges.length; k++) {
        const v = edges[k][0];
        const w = edges[k][1];
        const nd = d + w;
        if (nd < dist[v]) {
          dist[v] = nd;
          count[v] = count[u];
          push(nd, v);
        } else if (nd === dist[v]) {
          count[v] = (count[v] + count[u]) % MOD;
        }
      }
    }

    cache.set(src, { dist, count });
    return { dist, count };
  }

  const out = [];
  for (let i = 0; i < Q; i++) {
    const [s, t] = queries[i];
    const { dist, count } = dijkstra(s);
    if (dist[t] === Infinity) {
      out.push('-1 0');
    } else {
      out.push(dist[t] + ' ' + count[t]);
    }
  }

  process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
}

main();
