const MOD = 1000000007n;

function main(): void {
  const data = new Uint8Array(1 << 20);
  let len = 0;
  // Read all stdin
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
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }

  // Tokenize
  let pos = 0;
  const tokens: number[] = [];
  const L = all.length;
  while (pos < L) {
    while (pos < L && all[pos] <= 32) pos++;
    if (pos >= L) break;
    let sign = 1;
    if (all[pos] === 45) { sign = -1; pos++; }
    let num = 0;
    while (pos < L && all[pos] > 32) {
      num = num * 10 + (all[pos] - 48);
      pos++;
    }
    tokens.push(sign * num);
  }

  let ti = 0;
  const N = tokens[ti++];
  const M = tokens[ti++];

  // Build adjacency: edges as arrays
  const eu = new Int32Array(M);
  const ev = new Int32Array(M);
  const ew = new Float64Array(M);
  const head = new Int32Array(N + 1).fill(-1);
  const next = new Int32Array(M);

  for (let i = 0; i < M; i++) {
    const u = tokens[ti++];
    const v = tokens[ti++];
    const w = tokens[ti++];
    eu[i] = u;
    ev[i] = v;
    ew[i] = w;
    next[i] = head[u];
    head[u] = i;
  }

  const Q = tokens[ti++];
  const queries: [number, number][] = [];
  for (let i = 0; i < Q; i++) {
    const s = tokens[ti++];
    const t = tokens[ti++];
    queries.push([s, t]);
  }

  const out: string[] = [];

  // For each query run Dijkstra from s
  // N up to 3000, M up to 10000, Q up to 10
  for (let qi = 0; qi < Q; qi++) {
    const [s, t] = queries[qi];

    const dist = new Float64Array(N + 1).fill(Infinity);
    const cnt = new BigInt64Array(N + 1).fill(0n);
    const done = new Uint8Array(N + 1);

    dist[s] = 0;
    cnt[s] = 1n;

    // Simple binary heap
    // We'll use a min-heap of [dist, node]
    const heapD: number[] = [];
    const heapN: number[] = [];

    const push = (d: number, n: number) => {
      heapD.push(d);
      heapN.push(n);
      let i = heapD.length - 1;
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (heapD[p] <= heapD[i]) break;
        // swap
        let td = heapD[p]; heapD[p] = heapD[i]; heapD[i] = td;
        let tn = heapN[p]; heapN[p] = heapN[i]; heapN[i] = tn;
        i = p;
      }
    };

    const pop = (): [number, number] => {
      const d = heapD[0];
      const n = heapN[0];
      const last = heapD.length - 1;
      heapD[0] = heapD[last];
      heapN[0] = heapN[last];
      heapD.pop();
      heapN.pop();
      let i = 0;
      const sz = heapD.length;
      while (true) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let smallest = i;
        if (l < sz && heapD[l] < heapD[smallest]) smallest = l;
        if (r < sz && heapD[r] < heapD[smallest]) smallest = r;
        if (smallest === i) break;
        let td = heapD[smallest]; heapD[smallest] = heapD[i]; heapD[i] = td;
        let tn = heapN[smallest]; heapN[smallest] = heapN[i]; heapN[i] = tn;
        i = smallest;
      }
      return [d, n];
    };

    push(0, s);

    while (heapD.length > 0) {
      const [d, u] = pop();
      if (done[u]) continue;
      done[u] = 1;
      if (d > dist[u]) continue;
      for (let e = head[u]; e !== -1; e = next[e]) {
        const v = ev[e];
        const nd = d + ew[e];
        if (nd < dist[v]) {
          dist[v] = nd;
          cnt[v] = cnt[u];
          push(nd, v);
        } else if (nd === dist[v]) {
          cnt[v] = (cnt[v] + cnt[u]) % MOD;
        }
      }
    }

    if (dist[t] === Infinity) {
      out.push("-1 0");
    } else {
      out.push(`${dist[t]} ${cnt[t]}`);
    }
  }

  Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
}

main();
