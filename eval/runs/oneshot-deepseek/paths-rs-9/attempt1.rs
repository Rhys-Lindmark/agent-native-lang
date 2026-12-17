use std::io::{self, Read, Write};
use std::cmp::Reverse;
use std::collections::BinaryHeap;

const MOD: u64 = 1_000_000_007;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<i64>().unwrap());

    let n = it.next().unwrap() as usize;
    let m = it.next().unwrap() as usize;

    let mut adj: Vec<Vec<(usize, u64)>> = vec![Vec::new(); n + 1];
    for _ in 0..m {
        let u = it.next().unwrap() as usize;
        let v = it.next().unwrap() as usize;
        let w = it.next().unwrap() as u64;
        adj[u].push((v, w));
    }

    let q = it.next().unwrap() as usize;
    let queries: Vec<(usize, usize)> = (0..q)
        .map(|_| {
            let s = it.next().unwrap() as usize;
            let t = it.next().unwrap() as usize;
            (s, t)
        })
        .collect();

    let mut out = String::new();
    for &(s, t) in &queries {
        let (dist, cnt) = dijkstra(&adj, n, s, t);
        if dist[t] == u64::MAX {
            out.push_str("-1 0\n");
        } else {
            out.push_str(&format!("{} {}\n", dist[t], cnt[t] % MOD));
        }
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}

fn dijkstra(adj: &Vec<Vec<(usize, u64)>>, n: usize, s: usize, t: usize) -> (Vec<u64>, Vec<u64>) {
    let mut dist = vec![u64::MAX; n + 1];
    let mut cnt = vec![0u64; n + 1];
    let mut done = vec![false; n + 1];

    dist[s] = 0;
    cnt[s] = 1;

    let mut heap = BinaryHeap::new();
    heap.push(Reverse((0u64, s)));

    while let Some(Reverse((d, u))) = heap.pop() {
        if done[u] {
            continue;
        }
        if d > dist[u] {
            continue;
        }
        done[u] = true;

        if u == t {
            // We can't early-break in general because other nodes with same dist could still
            // contribute paths to t via zero... but weights are >= 1 so once t is finalized,
            // no shorter path can appear. However, paths of equal length via other equal-dist
            // nodes could still be pending. Since we finalize t with minimal distance, and
            // all edge weights >= 1, any other path to t of equal length would come through
            // nodes with strictly smaller distance, which are already finalized (since d is
            // the min in heap). But a node v with dist[v] == d could have an edge to t of
            // weight 0 — not possible since w >= 1. So breaking early is safe.
            break;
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

    (dist, cnt)
}
