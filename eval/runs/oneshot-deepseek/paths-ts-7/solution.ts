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

  // adjacency list: for each node, list of [v, w]
  const adjHead: number[] = new Array(N + 1).fill(-1);
  const adjNext: number[] = new Array(M);
  const adjTo: number[] = new Array(M);
  const adjW: number[] = new Array(M);

  for (let i = 0; i < M; i++) {
    const u = nextInt();
    const v = nextInt();
    const w = nextInt();
    adjTo[i] = v;
    adjW[i] = w;
    adjNext[i] = adjHead[u];
    adjHead[u] = i;
  }

  const Q = nextInt();
  const queries: [number, number][] = [];
  for (let i = 0; i < Q; i++) {
    const s = nextInt();
    const t = nextInt();
    queries.push([s, t]);
  }

  const INF = Number.MAX_SAFE_INTEGER;
  const dist = new Float64Array(N + 1);
  const cnt = new BigInt64Array(N + 1);
  const visited = new Uint8Array(N + 1);

  // Simple binary heap
  class Heap {
    dists: Float64Array;
    nodes: Int32Array;
    size: number;
    constructor(cap: number) {
      this.dists = new Float64Array(cap);
      this.nodes = new Int32Array(cap);
      this.size = 0;
    }
    push(d: number, n: number): void {
      let i = this.size++;
      this.dists[i] = d;
      this.nodes[i] = n;
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (
          this.dists[p] < this.dists[i] ||
          (this.dists[p] === this.dists[i] && this.nodes[p] <= this.nodes[i])
        ) break;
        const td = this.dists[p];
        const tn = this.nodes[p];
        this.dists[p] = this.dists[i];
        this.nodes[p] = this.nodes[i];
        this.dists[i] = td;
        this.nodes[i] = tn;
        i = p;
      }
    }
    pop(): [number, number] {
      const d = this.dists[0];
      const n = this.nodes[0];
      this.size--;
      if (this.size > 0) {
        this.dists[0] = this.dists[this.size];
        this.nodes[0] = this.nodes[this.size];
        let i = 0;
        while (true) {
          const l = 2 * i + 1;
          const r = 2 * i + 2;
          let smallest = i;
          if (
            l < this.size &&
            (this.dists[l] < this.dists[smallest] ||
              (this.dists[l] === this.dists[smallest] &&
                this.nodes[l] < this.nodes[smallest]))
          ) smallest = l;
          if (
            r < this.size &&
            (this.dists[r] < this.dists[smallest] ||
              (this.dists[r] === this.dists[smallest] &&
                this.nodes[r] < this.nodes[smallest]))
          ) smallest = r;
          if (smallest === i) break;
          const td = this.dists[smallest];
          const tn = this.nodes[smallest];
          this.dists[smallest] = this.dists[i];
          this.nodes[smallest] = this.nodes[i];
          this.dists[i] = td;
          this.nodes[i] = tn;
          i = smallest;
        }
      }
      return [d, n];
    }
  }

  const out: string[] = [];

  for (const [s, t] of queries) {
    // Dijkstra from s
    for (let i = 1; i <= N; i++) {
      dist[i] = INF;
      cnt[i] = 0n;
      visited[i] = 0;
    }
    dist[s] = 0;
    cnt[s] = 1n;
    const heap = new Heap(M * 4 + 16);
    heap.push(0, s);

    while (heap.size > 0) {
      const [d, u] = heap.pop();
      if (visited[u]) continue;
      if (d > dist[u]) continue;
      visited[u] = 1;
      let e = adjHead[u];
      while (e !== -1) {
        const v = adjTo[e];
        const w = adjW[e];
        const nd = d + w;
        if (nd < dist[v]) {
          dist[v] = nd;
          cnt[v] = cnt[u];
          heap.push(nd, v);
        } else if (nd === dist[v]) {
          cnt[v] = (cnt[v] + cnt[u]) % MOD;
        }
        e = adjNext[e];
      }
    }

    if (dist[t] === INF) {
      out.push("-1 0");
    } else {
      out.push(`${dist[t]} ${cnt[t].toString()}`);
    }
  }

  const enc = new TextEncoder();
  Deno.stdout.writeSync(enc.encode(out.join("\n") + "\n"));
}

main();
