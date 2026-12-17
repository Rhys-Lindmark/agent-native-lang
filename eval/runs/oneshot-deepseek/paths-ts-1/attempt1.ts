const MOD = 1000000007;

function main(): void {
  const data = new Uint8Array(1 << 25);
  let len = 0;
  while (true) {
    const n = Deno.stdin.readSync(new Uint8Array(1 << 16));
    if (n === null) break;
    if (len + n > data.length) {
      const nd = new Uint8Array(Math.max(data.length * 2, len + n));
      nd.set(data.subarray(0, len));
      // @ts-ignore
      data = nd;
    }
    data.set(n, len);
    len += n;
  }

  const nums: number[] = [];
  let i = 0;
  while (i < len) {
    while (i < len && data[i] <= 32) i++;
    if (i >= len) break;
    let sign = 1;
    if (data[i] === 45) { sign = -1; i++; }
    let v = 0;
    while (i < len && data[i] > 32) {
      v = v * 10 + (data[i] - 48);
      i++;
    }
    nums.push(sign * v);
  }

  let pos = 0;
  const N = nums[pos++];
  const M = nums[pos++];

  // adjacency lists
  const head: number[] = new Array(N + 1).fill(-1);
  const to: number[] = new Array(M);
  const wt: number[] = new Array(M);
  const nxt: number[] = new Array(M);

  for (let e = 0; e < M; e++) {
    const u = nums[pos++];
    const v = nums[pos++];
    const w = nums[pos++];
    to[e] = v;
    wt[e] = w;
    nxt[e] = head[u];
    head[u] = e;
  }

  const Q = nums[pos++];

  // Dijkstra with path counting
  const INF = Number.MAX_SAFE_INTEGER;
  const dist: Float64Array = new Float64Array(N + 1);
  const cnt: Float64Array = new Float64Array(N + 1);
  // binary heap
  const hNode: Int32Array = new Int32Array(M + N + 10);
  const hDist: Float64Array = new Float64Array(M + N + 10);
  let hSize = 0;

  function heapPush(node: number, d: number): void {
    let idx = hSize++;
    hNode[idx] = node;
    hDist[idx] = d;
    while (idx > 0) {
      const p = (idx - 1) >> 1;
      if (hDist[p] <= hDist[idx]) break;
      const tn = hNode[p]; hNode[p] = hNode[idx]; hNode[idx] = tn;
      const td = hDist[p]; hDist[p] = hDist[idx]; hDist[idx] = td;
      idx = p;
    }
  }

  function heapPop(): void {
    hSize--;
    hNode[0] = hNode[hSize];
    hDist[0] = hDist[hSize];
    let idx = 0;
    while (true) {
      const l = idx * 2 + 1;
      const r = l + 1;
      let smallest = idx;
      if (l < hSize && hDist[l] < hDist[smallest]) smallest = l;
      if (r < hSize && hDist[r] < hDist[smallest]) smallest = r;
      if (smallest === idx) break;
      const tn = hNode[smallest]; hNode[smallest] = hNode[idx]; hNode[idx] = tn;
      const td = hDist[smallest]; hDist[smallest] = hDist[idx]; hDist[idx] = td;
      idx = smallest;
    }
  }

  const out: string[] = [];

  for (let q = 0; q < Q; q++) {
    const s = nums[pos++];
    const t = nums[pos++];

    for (let i2 = 1; i2 <= N; i2++) { dist[i2] = INF; cnt[i2] = 0; }
    hSize = 0;
    dist[s] = 0;
    cnt[s] = 1;
    heapPush(s, 0);

    while (hSize > 0) {
      const u = hNode[0];
      const du = hDist[0];
      heapPop();
      if (du > dist[u]) continue;
      let e = head[u];
      while (e !== -1) {
        const v = to[e];
        const nd = du + wt[e];
        if (nd < dist[v]) {
          dist[v] = nd;
          cnt[v] = cnt[u];
          heapPush(v, nd);
        } else if (nd === dist[v]) {
          cnt[v] = (cnt[v] + cnt[u]) % MOD;
        }
        e = nxt[e];
      }
    }

    if (dist[t] === INF) {
      out.push("-1 0");
    } else {
      out.push(`${dist[t]} ${cnt[t] % MOD}`);
    }
  }

  Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
}

main();
