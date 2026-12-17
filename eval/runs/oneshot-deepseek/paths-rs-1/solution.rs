use std::io::{self, Read, Write};
use std::collections::BinaryHeap;
use std::cmp::Reverse;

const MOD: u64 = 1_000_000_007;
const INF: u64 = u64::MAX;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<u64>().unwrap());

    let n = it.next().unwrap() as usize;
    let m = it.next().unwrap() as usize;

    // adjacency list: (to, weight)
    let mut adj: Vec<Vec<(usize, u64)>> = vec![Vec::new(); n + 1];
    for _ in 0..m {
        let u = it.next().unwrap() as usize;
        let v = it.next().unwrap() as usize;
        let w = it.next().unwrap();
        adj[u].push((v, w));
    }

    let q = it.next().unwrap() as usize;
    let mut queries: Vec<(usize, usize)> = Vec::with_capacity(q);
    for _ in 0..q {
        let s = it.next().unwrap() as usize;
        let t = it.next().unwrap() as usize;
        queries.push((s, t));
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for &(s, t) in &queries {
        let (dist, cnt) = dijkstra_with_count(&adj, n, s, t);
        if dist == INF {
            writeln!(out, "-1 0").unwrap();
        } else {
            writeln!(out, "{} {}", dist, cnt).unwrap();
        }
    }
}

fn dijkstra_with_count(
    adj: &Vec<Vec<(usize, u64)>>,
    n: usize,
    src: usize,
    dst: usize,
) -> (u64, u64) {
    let mut dist = vec![INF; n + 1];
    let mut cnt = vec![0u64; n + 1];

    dist[src] = 0;
    cnt[src] = 1;

    let mut heap: BinaryHeap<Reverse<(u64, usize)>> = BinaryHeap::new();
    heap.push(Reverse((0, src)));

    while let Some(Reverse((d, u))) = heap.pop() {
        if d > dist[u] {
            continue;
        }
        if u == dst {
            // We can't early-return here in general because we need to count
            // all shortest paths, but with the standard Dijkstra ordering,
            // once we pop dst with its final distance, all shortest paths
            // to dst have been processed. Actually, paths to dst are counted
            // when we relax edges into dst; the final pop of dst just means
            // its distance is settled. We can break because any further
            // relaxation into dst with equal distance would have already
            // been done (since equal-distance predecessors are popped before
            // or at same time... not strictly guaranteed with ties, but
            // since we process all nodes with d == dist[u], and any edge
            // into dst giving equal distance comes from a node with
            // dist <= dist[dst], it will be processed before dst is popped
            // only if we use strict "<" for the skip. Let's not early break
            // to be safe; continue processing.)
        }
        for &(v, w) in &adj[u] {
            let nd = d + w;
            if nd < dist[v] {
                dist[v] = nd;
                cnt[v] = cnt[u];
                heap.push(Reverse((nd, v)));
            } else if nd == dist[v] {
                cnt[v] = (cnt[v] + cnt[u]) % MOD;
            }
        }
    }

    (dist[dst], cnt[dst])
}
