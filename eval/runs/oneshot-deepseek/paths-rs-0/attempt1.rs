use std::io::{self, Read, Write};
use std::collections::BinaryHeap;
use std::cmp::Reverse;

const MOD: u64 = 1_000_000_007;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<u64>().unwrap());

    let n = it.next().unwrap() as usize;
    let m = it.next().unwrap() as usize;

    let mut adj: Vec<Vec<(usize, u64)>> = vec![Vec::new(); n + 1];
    for _ in 0..m {
        let u = it.next().unwrap() as usize;
        let v = it.next().unwrap() as usize;
        let w = it.next().unwrap();
        adj[u].push((v, w));
    }

    let q = it.next().unwrap() as usize;

    let mut out = String::new();

    for _ in 0..q {
        let s = it.next().unwrap() as usize;
        let t = it.next().unwrap() as usize;

        // Dijkstra from s
        let inf = u64::MAX;
        let mut dist = vec![inf; n + 1];
        let mut cnt = vec![0u64; n + 1];
        let mut done = vec![false; n + 1];

        dist[s] = 0;
        cnt[s] = 1;

        let mut heap: BinaryHeap<Reverse<(u64, usize)>> = BinaryHeap::new();
        heap.push(Reverse((0, s)));

        while let Some(Reverse((d, u))) = heap.pop() {
            if done[u] {
                continue;
            }
            if d > dist[u] {
                continue;
            }
            done[u] = true;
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

        if dist[t] == inf {
            out.push_str("-1 0\n");
        } else {
            out.push_str(&format!("{} {}\n", dist[t], cnt[t] % MOD));
        }
    }

    io::stdout().write_all(out.as_bytes()).unwrap();
}
