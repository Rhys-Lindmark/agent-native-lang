const MOD = 1000000007;

function main(): void {
  const data = new Uint8Array(1 << 20);
  let pos = 0;
  let len = 0;
  const buf: number[] = [];

  function readAll(): void {
    // Read all stdin into buffer
    const chunks: Uint8Array[] = [];
    const tmp = new Uint8Array(1 << 16);
    while (true) {
      const n = Deno.stdin.readSync(tmp);
      if (n === null) break;
      chunks.push(tmp.slice(0, n));
    }
    let total = 0;
    for (const c of chunks) total += c.length;
    const all = new Uint8Array(total);
    let off = 0;
    for (const c of chunks) {
      all.set(c, off);
      off += c.length;
    }
    // Parse integers
    let i = 0;
    const L = all.length;
    while (i < L) {
      while (i < L && (all[i] === 32 || all[i] === 10 || all[i] === 13 || all[i] === 9)) i++;
      if (i >= L) break;
      let neg = false;
      if (all[i] === 45) { neg = true; i++; }
      let num = 0;
      while (i < L && all[i] >= 48 && all[i] <= 57) {
        num = num * 10 + (all[i] - 48);
        i++;
      }
      buf.push(neg ? -num : num);
    }
  }

  readAll();

  let idx = 0;
  const N = buf[idx++];
  const M = buf[idx++];

  // adjacency as arrays
  const head: number[] = new Array(N + 1).fill(-1);
  const to: number[] = new Array(M);
  const wt: number[] = new Array(M);
  const nxt: number[] = new Array(M);

  for (let e = 0; e < M; e++) {
    const u = buf[idx++];
    const v = buf[idx++];
    const w = buf[idx++];
    to[e] = v;
    wt[e] = w;
    nxt[e] = head[u];
    head[u] = e;
  }

  const Q = buf[idx++];
  const queries: [number, number][] = [];
  for (let q = 0; q < Q; q++) {
    const s = buf[idx++];
    const t = buf[idx++];
    queries.push([s, t]);
  }

  const INF = Number.MAX_SAFE_INTEGER;
  const dist = new Float64Array(N + 1);
  const cnt = new Float64Array(N + 1);
  const done = new Uint8Array(N + 1);

  const out: string[] = [];

  for (const [s, t] of queries) {
    // reset
    for (let i = 0; i <= N; i++) {
      dist[i] = INF;
      cnt[i] = 0;
      done[i] = 0;
    }
    dist[s] = 0;
    cnt[s] = 1;

    // Dijkstra with binary heap
    // heap stores vertex ids; keyed by dist
    const heapV: number[] = [];
    const heapD: number[] = [];

    function push(v: number, d: number): void {
      heapV.push(v);
      heapD.push(d);
      let i = heapV.length - 1;
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (heapD[p] <= heapD[i]) break;
        const tv = heapV[p]; heapV[p] = heapV[i]; heapV[i] = tv;
        const td = heapD[p]; heapD[p] = heapD[i]; heapD[i] = td;
        i = p;
      }
    }

    function pop(): number {
      const top = heapV[0];
      const last = heapV.length - 1;
      heapV[0] = heapV[last];
      heapD[0] = heapD[last];
      heapV.pop();
      heapD.pop();
      let i = 0;
      const size = heapV.length;
      while (true) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let smallest = i;
        if (l < size && heapD[l] < heapD[smallest]) smallest = l;
        if (r < size && heapD[r] < heapD[smallest]) smallest = r;
        if (smallest === i) break;
        const tv = heapV[smallest]; heapV[smallest] = heapV[i]; heapV[i] = tv;
        const td = heapD[smallest]; heapD[smallest] = heapD[i]; heapD[i] = td;
        i = smallest;
      }
      return top;
    }

    push(s, 0);

    while (heapV.length > 0) {
      const d = heapD[0];
      const u = pop();
      if (done[u]) continue;
      if (d > dist[u]) continue;
      done[u] = 1;
      // process edges
      let e = head[u];
      while (e !== -1) {
        const v = to[e];
        const w = wt[e];
        const nd = d + w;
        if (nd < dist[v]) {
          dist[v] = nd;
          cnt[v] = cnt[u];
          push(v, nd);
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

  const encoder = new TextEncoder();
  Deno.stdout.writeSync(encoder.encode(out.join("\n") + "\n"));
}

main();
