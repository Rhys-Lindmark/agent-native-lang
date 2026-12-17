const MOD = 1000000007;

function main(): void {
  const data = new Uint8Array(1 << 20);
  let dataLen = 0;
  // Read all stdin
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(1 << 16);
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let totalLen = 0;
  for (const c of chunks) totalLen += c.length;
  const all = new Uint8Array(totalLen);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  dataLen = totalLen;

  // Tokenizer
  let pos = 0;
  function nextInt(): number {
    while (pos < dataLen) {
      const c = all[pos];
      if (c === 32 || c === 10 || c === 13 || c === 9) pos++;
      else break;
    }
    let neg = false;
    if (pos < dataLen && all[pos] === 45) { neg = true; pos++; }
    let val = 0;
    while (pos < dataLen) {
      const c = all[pos];
      if (c >= 48 && c <= 57) {
        val = val * 10 + (c - 48);
        pos++;
      } else break;
    }
    return neg ? -val : val;
  }

  const N = nextInt();
  const M = nextInt();

  // Adjacency list using arrays
  const headArr = new Int32Array(N + 1).fill(-1);
  const toArr = new Int32Array(M);
  const wArr = new Int32Array(M);
  const nextArr = new Int32Array(M);

  for (let i = 0; i < M; i++) {
    const u = nextInt();
    const v = nextInt();
    const w = nextInt();
    toArr[i] = v;
    wArr[i] = w;
    nextArr[i] = headArr[u];
    headArr[u] = i;
  }

  const Q = nextInt();
  const queries: [number, number][] = [];
  for (let i = 0; i < Q; i++) {
    const s = nextInt();
    const t = nextInt();
    queries.push([s, t]);
  }

  // For each query, run Dijkstra from s
  // Use a simple binary heap
  const INF = Number.MAX_SAFE_INTEGER;

  // Heap arrays (reused per query)
  const heapNode = new Int32Array(M + N + 10);
  const heapDist = new Float64Array(M + N + 10);
  let heapSize = 0;

  function heapPush(node: number, dist: number): void {
    let i = heapSize++;
    heapNode[i] = node;
    heapDist[i] = dist;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (heapDist[p] <= heapDist[i]) break;
      // swap
      const tn = heapNode[p]; heapNode[p] = heapNode[i]; heapNode[i] = tn;
      const td = heapDist[p]; heapDist[p] = heapDist[i]; heapDist[i] = td;
      i = p;
    }
  }

  function heapPop(): number {
    const top = heapNode[0];
    heapSize--;
    if (heapSize > 0) {
      heapNode[0] = heapNode[heapSize];
      heapDist[0] = heapDist[heapSize];
      let i = 0;
      while (true) {
        const l = 2 * i + 1;
        const r = l + 1;
        let smallest = i;
        if (l < heapSize && heapDist[l] < heapDist[smallest]) smallest = l;
        if (r < heapSize && heapDist[r] < heapDist[smallest]) smallest = r;
        if (smallest === i) break;
        const tn = heapNode[smallest]; heapNode[smallest] = heapNode[i]; heapNode[i] = tn;
        const td = heapDist[smallest]; heapDist[smallest] = heapDist[i]; heapDist[i] = td;
        i = smallest;
      }
    }
    return top;
  }

  const dist = new Float64Array(N + 1);
  const cnt = new Int32Array(N + 1);
  const visited = new Uint8Array(N + 1);

  const outParts: string[] = [];

  for (const [s, t] of queries) {
    // reset
    for (let i = 1; i <= N; i++) {
      dist[i] = INF;
      cnt[i] = 0;
      visited[i] = 0;
    }
    heapSize = 0;
    dist[s] = 0;
    cnt[s] = 1;
    heapPush(s, 0);

    while (heapSize > 0) {
      const u = heapPop();
      if (visited[u]) continue;
      visited[u] = 1;
      const du = dist[u];
      let e = headArr[u];
      while (e !== -1) {
        const v = toArr[e];
        const nd = du + wArr[e];
        if (nd < dist[v]) {
          dist[v] = nd;
          cnt[v] = cnt[u];
          heapPush(v, nd);
        } else if (nd === dist[v]) {
          cnt[v] = (cnt[v] + cnt[u]) % MOD;
        }
        e = nextArr[e];
      }
    }

    if (dist[t] === INF) {
      outParts.push("-1 0");
    } else {
      outParts.push(`${dist[t]} ${cnt[t] % MOD}`);
    }
  }

  const encoder = new TextEncoder();
  Deno.stdout.writeSync(encoder.encode(outParts.join("\n") + "\n"));
}

main();
