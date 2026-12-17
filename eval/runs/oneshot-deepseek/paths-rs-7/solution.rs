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

    let out = io::stdout();
    let mut out = out.lock();

    // Cache per source
    let mut last_s: Option<usize> = None;
    let mut dist: Vec<u64> = Vec::new();
    let mut cnt: Vec<u64> = Vec::new();

    for (s, t) in queries {
        if last_s != Some(s) {
            let (d, c) = dijkstra(&adj, n, s);
            dist = d;
            cnt = c;
            last_s = Some(s);
        }

        if dist[t] == u64::MAX {
            writeln!(out, "-1 0").unwrap();
        } else {
            writeln!(out, "{} {}", dist[t], cnt[t]).unwrap();
        }
    }
}

fn dijkstra(adj: &Vec<Vec<(usize, u64)>>, n: usize, s: usize) -> (Vec<u64>, Vec<u64>) {
    let mut dist = vec![u64::MAX; n + 1];
    let mut cnt = vec![0u64; n + 1];
    let mut settled = vec![false; n + 1];

    dist[s] = 0;
    cnt[s] = 1;

    let mut heap: BinaryHeap<Reverse<(u64, usize)>> = BinaryHeap::new();
    heap.push(Reverse((0, s)));

    while let Some(Reverse((d, u))) = heap.pop() {
        if settled[u] {
            continue;
        }
        if d > dist[u] {
            continue;
        }
        settled[u] = true;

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
