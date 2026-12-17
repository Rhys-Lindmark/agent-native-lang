use std::io::{self, Read, Write};
use std::collections::BinaryHeap;
use std::cmp::Reverse;

const MOD: u64 = 1_000_000_007;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut it = input.split_whitespace();
    let n: usize = it.next().unwrap().parse().unwrap();
    let m: usize = it.next().unwrap().parse().unwrap();

    let mut adj: Vec<Vec<(usize, u64)>> = vec![Vec::new(); n + 1];
    for _ in 0..m {
        let u: usize = it.next().unwrap().parse().unwrap();
        let v: usize = it.next().unwrap().parse().unwrap();
        let w: u64 = it.next().unwrap().parse().unwrap();
        adj[u].push((v, w));
    }

    let q: usize = it.next().unwrap().parse().unwrap();
    let mut queries = Vec::with_capacity(q);
    for _ in 0..q {
        let s: usize = it.next().unwrap().parse().unwrap();
        let t: usize = it.next().unwrap().parse().unwrap();
        queries.push((s, t));
    }

    let mut out = String::new();
    for (s, t) in queries {
        let (dist, cnt) = dijkstra(&adj, n, s, t);
        if dist == u64::MAX {
            out.push_str("-1 0\n");
        } else {
            out.push_str(&format!("{} {}\n", dist, cnt));
        }
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}

fn dijkstra(adj: &Vec<Vec<(usize, u64)>>, n: usize, s: usize, t: usize) -> (u64, u64) {
    const INF: u64 = u64::MAX;
    let mut dist = vec![INF; n + 1];
    let mut cnt = vec![0u64; n + 1];
    let mut heap = BinaryHeap::new();
    dist[s] = 0;
    cnt[s] = 1;
    heap.push(Reverse((0u64, s)));

    while let Some(Reverse((d, u))) = heap.pop() {
        if d > dist[u] {
            continue;
        }
        if u == t {
            // We can't early-return if we want correct counts when equal distances
            // arrive later, but Dijkstra processes in nondecreasing distance order,
            // so once t is popped with its final distance, all equal-distance
            // predecessors have been processed. Still, later equal-distance
            // contributions to t would not change dist[t] but could change cnt[t].
            // However, any path of the same distance to t must come from a node
            // with distance <= d, already processed. So safe to continue.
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

    if dist[t] == INF {
        (INF, 0)
    } else {
        (dist[t], cnt[t])
    }
}
