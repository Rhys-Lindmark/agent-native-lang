import { createInterface } from 'node:readline';
import { stdin, stdout } from 'node:process';

const MOD = 1000000007;

type Edge = { v: number, w: number };
type Graph = Edge[][];

const readInt = (line: string): number => {
  const val = parseInt(line.trim(), 10);
  if (isNaN(val)) throw new Error('ERR');
  return val;
};

const main = async () => {
  const rl = createInterface({ input: stdin, output: stdout, terminal: false });
  const lines: string[] = [];
  for await (const line of rl) lines.push(line);

  const parse = (): { N: number, edges: [number, number, number][], queries: [number, number][] } => {
    if (lines.length < 1) throw new Error('ERR');
    const [N, M] = [readInt(lines[0]), readInt(lines[1])];
    if (N < 1 || N > 3000 || M < 0 || M > 10000 || lines.length < 2 + M + 1 + 1) throw new Error('ERR');

    const edges: [number, number, number][] = [];
    for (let i = 0; i < M; i++) {
      const [u, v, w] = [readInt(lines[2 + i]), readInt(lines[2 + i + 1]), readInt(lines[2 + i + 2])];
      if (u < 1 || u > N || v < 1 || v > N || w < 1 || w > 1000000000) throw new Error('ERR');
      edges.push([u, v, w]);
    }

    if (lines.length < 2 + M + 1) throw new Error('ERR');
    const Q = readInt(lines[2 + M]);
    if (Q < 0 || Q > 10 || lines.length < 2 + M + 1 + 1 + Q) throw new Error('ERR');

    const queries: [number, number][] = [];
    for (let i = 0; i < Q; i++) {
      if (lines.length < 2 + M + 1 + 1 + i) throw new Error('ERR');
      const [s, t] = [readInt(lines[2 + M + 1 + i]), readInt(lines[2 + M + 1 + i + 1])];
      if (s < 1 || s > N || t < 1 || t > N) throw new Error('ERR');
      queries.push([s, t]);
    }

    return { N, edges, queries };
  };

  const { edges, queries } = parse();
  const maxNode = Math.max(...edges.flatMap(e => [e[0], e[1]]));
  const N = maxNode;
  const g: Graph = Array.from({ length: N + 1 }, () => []);
  for (const [u, v, w] of edges) g[u].push({ v, w });

  const dijkstra = (s: number): [number[], number[]] => {
    const dist: number[] = Array(N + 1).fill(Infinity);
    const ways: number[] = Array(N + 1).fill(0);
    dist[s] = 0;
    ways[s] = 1;

    const pq: [number, number][] = [[0, s]];
    while (pq.length) {
      // Proper min-heap extraction
      pq.sort((a, b) => a[0] - b[0]);
      const [d, u] = pq.shift()!;
      if (d !== dist[u]) continue;

      for (const { v, w } of g[u]) {
        if (dist[v] > dist[u] + w) {
          dist[v] = dist[u] + w;
          ways[v] = ways[u];
          pq.push([dist[v], v]);
        } else if (dist[v] === dist[u] + w) {
          ways[v] = (ways[v] + ways[u]) % MOD;
        }
      }
    }

    return [dist, ways];
  };

  for (const [s, t] of queries) {
    const [dist, ways] = dijkstra(s);
    if (dist[t] === Infinity) {
      console.log('-1 0');
    } else {
      console.log(`${dist[t]} ${ways[t]}`);
    }
  }
  process.exit(0);
};

main().catch(() => {
  console.log('ERR');
  process.exit(0);
});
