const MOD = 1000000007n;

function main(): void {
  const data = new Uint8Array(1 << 20);
  let len = 0;
  while (true) {
    const n = Deno.stdin.readSync(data.subarray(len));
    if (n === null) break;
    len += n;
    if (len === data.length) break;
  }
  const text = new TextDecoder().decode(data.subarray(0, len));
  const tokens = text.split(/\s+/).filter((t) => t.length > 0);
  let idx = 0;
  const nextInt = (): number => {
    return parseInt(tokens[idx++], 10);
  };

  const N = nextInt();
  const M = nextInt();

  // Build adjacency list
  const head = new Int32Array(N + 1).fill(-1);
  const toArr = new Int32Array(M);
  const wArr = new Float64Array(M);
  const nextArr = new Int32Array(M);

  for (let i = 0; i < M; i++) {
    const u = nextInt();
    const v = nextInt();
    const w = nextInt();
    toArr[i] = v;
    wArr[i] = w;
    nextArr[i] = head[u];
    head[u] = i;
  }

  const Q = nextInt();
  const queries: Array<[number, number]> = [];
  for (let i = 0; i < Q; i++) {
    const s = nextInt();
    const t = nextInt();
    queries.push([s, t]);
  }

  const INF = Infinity;
  const dist = new Float64Array(N + 1);
  const count = new Float64Array(N + 1); // will hold BigInt as number? No, use BigInt array
  const countBig = new Array<bigint>(N + 1).fill(0n);
  const visited = new Uint8Array(N + 1);

  // Simple binary heap for Dijkstra
  class MinHeap {
    keys: number[] = [];
    vals: number[] = [];
    size = 0;

    push(key: number, val: number): void {
      let i = this.size++;
      this.keys[i] = key;
      this.vals[i] = val;
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (this.keys[p] <= this.keys[i]) break;
        [this.keys[p], this.keys[i]] = [this.keys[i], this.keys[p]];
        [this.vals[p], this.vals[i]] = [this.vals[i], this.vals[p]];
        i = p;
      }
    }

    pop(): [number, number] | null {
      if (this.size === 0) return null;
      const key = this.keys[0];
      const val = this.vals[0];
      this.size--;
      if (this.size > 0) {
        this.keys[0] = this.keys[this.size];
        this.vals[0] = this.vals[this.size];
        let i = 0;
        while (true) {
          const l = 2 * i + 1;
          const r = 2 * i + 2;
          let smallest = i;
          if (l < this.size && this.keys[l] < this.keys[smallest]) smallest = l;
          if (r < this.size && this.keys[r] < this.keys[smallest]) smallest = r;
          if (smallest === i) break;
          [this.keys[smallest], this.keys[i]] = [this.keys[i], this.keys[smallest]];
          [this.vals[smallest], this.vals[i]] = [this.vals[i], this.vals[smallest]];
          i = smallest;
        }
      }
      return [key, val];
    }
  }

  const outParts: string[] = [];

  for (let qi = 0; qi < Q; qi++) {
    const [s, t] = queries[qi];

    for (let i = 0; i <= N; i++) {
      dist[i] = INF;
      countBig[i] = 0n;
      visited[i] = 0;
    }
    dist[s] = 0;
    countBig[s] = 1n;

    const heap = new MinHeap();
    heap.push(0, s);

    while (true) {
      const top = heap.pop();
      if (top === null) break;
      const [d, u] = top;
      if (visited[u]) continue;
      if (d > dist[u]) continue;
      visited[u] = 1;

      let e = head[u];
      while (e !== -1) {
        const v = toArr[e];
        const w = wArr[e];
        const nd = d + w;
        if (nd < dist[v]) {
          dist[v] = nd;
          countBig[v] = countBig[u];
          heap.push(nd, v);
        } else if (nd === dist[v]) {
          countBig[v] = (countBig[v] + countBig[u]) % MOD;
        }
        e = nextArr[e];
      }
    }

    if (dist[t] === INF) {
      outParts.push("-1 0");
    } else {
      outParts.push(`${dist[t]} ${countBig[t].toString()}`);
    }
  }

  const out = outParts.join("\n") + "\n";
  Deno.stdout.writeSync(new TextEncoder().encode(out));
}

main();
