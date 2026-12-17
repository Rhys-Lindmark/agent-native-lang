const MOD = 1000000007n;

function main(): void {
  const data = new Uint8Array(1 << 20);
  let len = 0;
  while (true) {
    const n = Deno.stdin.readSync(data.subarray(len));
    if (n === null) break;
    len += n;
    if (len === data.length) {
      // grow
      const nd = new Uint8Array(data.length * 2);
      nd.set(data);
      // can't reassign const, use a different approach
      break;
    }
  }
  // simpler: read all via readAllSync
}

// Use Deno.stdin.readAllSync equivalent
function readAll(): string {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(1 << 16);
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) { all.set(c, off); off += c.length; }
  return new TextDecoder().decode(all);
}

function solve(): void {
  const input = readAll();
  const tokens = input.split(/\s+/).filter((t) => t.length > 0);
  let idx = 0;
  const nextInt = (): number => Number(tokens[idx++]);

  const N = nextInt();
  const M = nextInt();

  // adjacency: for each node, list of [to, w]
  const adjHead: number[] = new Array(N + 1).fill(-1);
  const edgeTo: number[] = new Array(M);
  const edgeW: number[] = new Array(M);
  const edgeNext: number[] = new Array(M);
  for (let i = 0; i < M; i++) {
    const u = nextInt();
    const v = nextInt();
    const w = nextInt();
    edgeTo[i] = v;
    edgeW[i] = w;
    edgeNext[i] = adjHead[u];
    adjHead[u] = i;
  }

  const Q = nextInt();
  const queries: [number, number][] = [];
  for (let i = 0; i < Q; i++) {
    const s = nextInt();
    const t = nextInt();
    queries.push([s, t]);
  }

  const out: string[] = [];

  // Dijkstra from each distinct source
  const INF = Number.MAX_SAFE_INTEGER;
  const dist = new Float64Array(N + 1);
  const cnt = new BigInt64Array(N + 1);
  const done = new Uint8Array(N + 1);

  // simple binary heap
  const heapSize = N * 4 + 10;
  const heapDist = new Float64Array(heapSize);
  const heapNode = new Int32Array(heapSize);

  for (const [s, t] of queries) {
    // reset
    for (let i = 1; i <= N; i++) { dist[i] = INF; cnt[i] = 0n; done[i] = 0; }
    dist[s] = 0;
    cnt[s] = 1n;

    let hs = 0;
    heapDist[hs] = 0; heapNode[hs] = s; hs++;

    while (hs > 0) {
      // pop min
      const d0 = heapDist[0];
      const u = heapNode[0];
      hs--;
      if (hs > 0) {
        heapDist[0] = heapDist[hs];
        heapNode[0] = heapNode[hs];
        // sift down
        let i = 0;
        while (true) {
          const l = 2 * i + 1;
          const r = 2 * i + 2;
          let m = i;
          if (l < hs && heapDist[l] < heapDist[m]) m = l;
          if (r < hs && heapDist[r] < heapDist[m]) m = r;
          if (m === i) break;
          const td = heapDist[i]; heapDist[i] = heapDist[m]; heapDist[m] = td;
          const tn = heapNode[i]; heapNode[i] = heapNode[m]; heapNode[m] = tn;
          i = m;
        }
      }
      if (done[u]) continue;
      done[u] = 1;
      if (d0 > dist[u]) continue;

      let e = adjHead[u];
      while (e !== -1) {
        const v = edgeTo[e];
        const nd = d0 + edgeW[e];
        if (nd < dist[v]) {
          dist[v] = nd;
          cnt[v] = cnt[u];
          // push
          let i = hs;
          heapDist[i] = nd; heapNode[i] = v; hs++;
          while (i > 0) {
            const p = (i - 1) >> 1;
            if (heapDist[p] <= heapDist[i]) break;
            const td = heapDist[i]; heapDist[i] = heapDist[p]; heapDist[p] = td;
            const tn = heapNode[i]; heapNode[i] = heapNode[p]; heapNode[p] = tn;
            i = p;
          }
        } else if (nd === dist[v]) {
          cnt[v] = (cnt[v] + cnt[u]) % MOD;
        }
        e = edgeNext[e];
      }
    }

    if (dist[t] === INF) {
      out.push("-1 0");
    } else {
      out.push(`${dist[t]} ${cnt[t]}`);
    }
  }

  const enc = new TextEncoder();
  Deno.stdout.writeSync(enc.encode(out.join("\n") + "\n"));
}

solve();
