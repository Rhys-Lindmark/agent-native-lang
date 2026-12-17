const readline = require('readline');
const { stdin, stdout } = require('process');

const MOD = 1000000007;

class Graph {
  constructor(N) {
    this.N = N;
    this.adj = Array.from({ length: N + 1 }, () => []);
  }

  addEdge(u, v, w) {
    this.adj[u].push({ v, w });
  }
}

function solve() {
  const rl = readline.createInterface({ input: stdin, output: stdout });
  const lines = [];
  let state = 0;
  let N, M, Q;
  const edges = [];
  const queries = [];

  rl.on('line', (line) => {
    line = line.trim();
    if (!line) return;
    lines.push(line);
  });

  rl.on('close', () => {
    try {
      let idx = 0;
      [N, M] = lines[idx++].split(' ').map(Number);
      for (let i = 0; i < M; i++) {
        const [u, v, w] = lines[idx++].split(' ').map(Number);
        edges.push([u, v, w]);
      }
      Q = Number(lines[idx++]);
      for (let i = 0; i < Q; i++) {
        const [s, t] = lines[idx++].split(' ').map(Number);
        queries.push([s, t]);
      }

      const graph = new Graph(N);
      for (const [u, v, w] of edges) {
        graph.addEdge(u, v, w);
      }

      for (const [s, t] of queries) {
        const result = shortestPathsWithCounts(graph, s, t);
        console.log(result);
      }
    } catch (e) {
      console.error('ERR');
    } finally {
      process.exit(0);
    }
  });
}

function shortestPathsWithCounts(graph, s, t) {
  const { N, adj } = graph;
  const INF = Infinity;
  const dist = Array(N + 1).fill(INF);
  const count = Array(N + 1).fill(0);
  dist[s] = 0;
  count[s] = 1;

  const pq = [{ node: s, dist: 0 }];
  while (pq.length > 0) {
    const { node: u, dist: d } = pq.shift();
    if (d > dist[u]) continue;

    for (const { v, w } of adj[u]) {
      const newDist = d + w;
      if (newDist < dist[v]) {
        dist[v] = newDist;
        count[v] = count[u];
        pq.push({ node: v, dist: newDist });
      } else if (newDist === dist[v]) {
        count[v] = (count[v] + count[u]) % MOD;
      }
    }
  }

  if (dist[t] === INF) {
    return '-1 0';
  } else {
    return `${dist[t]} ${count[t]}`;
  }
}

solve();
