const MOD = 1000000007;

function main(): void {
  const input = Deno.readTextFileSync("/dev/stdin").trim().split(/\s+/).map(Number);
  let idx = 0;
  const N = input[idx++];
  const M = input[idx++];

  const edges: [number, number, number][] = [];
  for (let i = 0; i < M; i++) {
    const u = input[idx++] - 1;
    const v = input[idx++] - 1;
    const w = input[idx++];
    edges.push([u, v, w]);
  }

  const Q = input[idx++];
  const queries: [number, number][] = [];
  for (let i = 0; i < Q; i++) {
    const s = input[idx++] - 1;
    const t = input[idx++] - 1;
    queries.push([s, t]);
  }

  // Group edges by source
  const adj: [number, number][][] = Array.from({ length: N }, () => []);
  for (const [u, v, w] of edges) {
    adj[u].push([v, w]);
  }

  const out: string[] = [];

  for (const [s, t] of queries) {
    const dist = new Array<number>(N).fill(Infinity);
    const cnt = new Array<number>(N).fill(0);
    const visited = new Array<boolean>(N).fill(false);

    dist[s] = 0;
    cnt[s] = 1;

    // Dijkstra with path counting
    for (let iter = 0; iter < N; iter++) {
      let u = -1;
      let best = Infinity;
      for (let i = 0; i < N; i++) {
        if (!visited[i] && dist[i] < best) {
          best = dist[i];
          u = i;
        }
      }
      if (u === -1) break;
      visited[u] = true;

      for (const [v, w] of adj[u]) {
        const nd = dist[u] + w;
        if (nd < dist[v]) {
          dist[v] = nd;
          cnt[v] = cnt[u];
        } else if (nd === dist[v]) {
          cnt[v] = (cnt[v] + cnt[u]) % MOD;
        }
      }
    }

    if (dist[t] === Infinity) {
      out.push("-1 0");
    } else {
      out.push(`${dist[t]} ${cnt[t] % MOD}`);
    }
  }

  console.log(out.join("\n"));
}

main();
