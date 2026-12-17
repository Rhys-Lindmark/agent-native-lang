const MOD = 1000000007;

function main(): void {
  const data = new Uint8Array(1 << 20);
  let len = 0;
  let cap = data.length;
  const buf = data;

  // Read all of stdin.
  const chunks: Uint8Array[] = [];
  let total = 0;
  const tmp = new Uint8Array(1 << 16);
  while (true) {
    const n = Deno.stdin.readSync(tmp);
    if (n === null) break;
    chunks.push(tmp.slice(0, n));
    total += n;
  }
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }

  let pos = 0;
  const readInt = (): number => {
    while (pos < all.length && all[pos] <= 32) pos++;
    let neg = false;
    if (all[pos] === 45) { neg = true; pos++; }
    let x = 0;
    while (pos < all.length && all[pos] > 32) {
      x = x * 10 + (all[pos] - 48);
      pos++;
    }
    return neg ? -x : x;
  };

  const N = readInt();
  const M = readInt();

  // Adjacency list using arrays.
  const head = new Int32Array(N + 1).fill(-1);
  const nextEdge = new Int32Array(M);
  const toEdge = new Int32Array(M);
  const wEdge = new Float64Array(M);

  for (let i = 0; i < M; i++) {
    const u = readInt();
    const v = readInt();
    const w = readInt();
    toEdge[i] = v;
    wEdge[i] = w;
    nextEdge[i] = head[u];
    head[u] = i;
  }

  const Q = readInt();
  const out: string[] = [];

  const INF = Infinity;
  const dist = new Float64Array(N + 1);
  const cnt = new Float64Array(N + 1); // store as numbers, mod applied
  const visited = new Uint8Array(N + 1);

  for (let qi = 0; qi < Q; qi++) {
    const s = readInt();
    const t = readInt();

    // Dijkstra
    for (let i = 1; i <= N; i++) {
      dist[i] = INF;
      cnt[i] = 0;
      visited[i] = 0;
    }
    dist[s] = 0;
    cnt[s] = 1;

    // Binary heap
    const heapDist: number[] = [];
    const heapNode: number[] = [];
    const heapSize = { v: 0 };

    const push = (d: number, n: number): void => {
      let i = heapSize.v++;
      heapDist[i] = d;
      heapNode[i] = n;
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (heapDist[p] < heapDist[i] || (heapDist[p] === heapDist[i] && heapNode[p] <= heapNode[i])) break;
        // swap
        const td = heapDist[p]; heapDist[p] = heapDist[i]; heapDist[i] = td;
        const tn = heapNode[p]; heapNode[p] = heapNode[i]; heapNode[i] = tn;
        i = p;
      }
    };

    const pop = (): number => {
      const top = heapNode[0];
      heapSize.v--;
      const last = heapSize.v;
      if (last > 0) {
        heapDist[0] = heapDist[last];
        heapNode[0] = heapNode[last];
        let i = 0;
        while (true) {
          const l = 2 * i + 1;
          if (l >= last) break;
          const r = l + 1;
          let m = l;
          if (r < last && (heapDist[r] < heapDist[l] || (heapDist[r] === heapDist[l] && heapNode[r] < heapNode[l]))) m = r;
          if (heapDist[i] < heapDist[m] || (heapDist[i] === heapDist[m] && heapNode[i] <= heapNode[m])) break;
          const td = heapDist[m]; heapDist[m] = heapDist[i]; heapDist[i] = td;
          const tn = heapNode[m]; heapNode[m] = heapNode[i]; heapNode[i] = tn;
          i = m;
        }
      }
      return top;
    };

    push(0, s);

    while (heapSize.v > 0) {
      const u = pop();
      if (visited[u]) continue;
      visited[u] = 1;
      const du = dist[u];
      const cu = cnt[u];
      for (let e = head[u]; e !== -1; e = nextEdge[e]) {
        const v = toEdge[e];
        const nd = du + wEdge[e];
        if (nd < dist[v]) {
          dist[v] = nd;
          cnt[v] = cu;
          push(nd, v);
        } else if (nd === dist[v]) {
          cnt[v] = (cnt[v] + cu) % MOD;
        }
      }
    }

    if (dist[t] === INF) {
      out.push("-1 0");
    } else {
      out.push(`${dist[t]} ${cnt[t] % MOD}`);
    }
  }

  const enc = new TextEncoder();
  Deno.stdout.writeSync(enc.encode(out.join("\n") + "\n"));
}

main();
