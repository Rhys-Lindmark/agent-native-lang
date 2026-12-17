const MOD = 1000000007;

async function main(): Promise<void> {
  const buf = new Uint8Array(1 << 20);
  let len = 0;
  while (true) {
    const n = await Deno.stdin.read(buf.subarray(len));
    if (n === null) break;
    len += n;
    if (len === buf.length) break;
  }
  const text = new TextDecoder().decode(buf.subarray(0, len)).trim();
  const input = text.length === 0 ? [] : text.split(/\s+/).map(Number);

  let idx = 0;
  const N = input[idx++];
  const M = input[idx++];

  const adj: [number, number][][] = Array.from({ length: N }, () => []);
  for (let i = 0; i < M; i++) {
    const u = input[idx++] - 1;
    const v = input[idx++] - 1;
    const w = input[idx++];
    adj[u].push([v, w]);
  }

  const Q = input[idx++];
  const out: string[] = [];

  for (let qi = 0; qi < Q; qi++) {
    const s = input[idx++] - 1;
    const t = input[idx++] - 1;

    const dist = new Array<number>(N).fill(Infinity);
    const cnt = new Array<number>(N).fill(0);
    const visited = new Array<boolean>(N).fill(false);

    dist[s] = 0;
    cnt[s] = 1;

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

await main();
