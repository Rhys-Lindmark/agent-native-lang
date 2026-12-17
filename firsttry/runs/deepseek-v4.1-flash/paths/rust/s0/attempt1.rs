use std::io::{self, Read};
use std::collections::BinaryHeap;
use std::cmp::Reverse;

const MOD: u64 = 1_000_000_007;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut it = input.split_whitespace();
    let n: usize = it.next().unwrap().parse().unwrap();
    let m: usize = it.next().unwrap().parse().unwrap();
    let mut adj = vec![Vec::new(); n];
    for _ in 0..m {
        let u: usize = it.next().unwrap().parse::<usize>().unwrap() - 1;
        let v: usize = it.next().unwrap().parse::<usize>().unwrap() - 1;
        let w: u64 = it.next().unwrap().parse().unwrap();
        adj[u].push((v, w));
    }
    let q: usize = it.next().unwrap().parse().unwrap();
    let mut out = String::new();
    for _ in 0..q {
        let s: usize = it.next().unwrap().parse::<usize>().unwrap() - 1;
        let t: usize = it.next().unwrap().parse::<usize>().unwrap() - 1;
        let (dist, ways) = dijkstra(&adj, s);
        if dist[t] == u64::MAX {
            out.push_str("-1 0\n");
        } else {
            out.push_str(&format!("{} {}\n", dist[t], ways[t]));
        }
    }
    print!("{}", out);
}

fn dijkstra(adj: &Vec<Vec<(usize, u64)>>, s: usize) -> (Vec<u64>, Vec<u64>) {
    let n = adj.len();
    let mut dist = vec![u64::MAX; n];
    let mut ways = vec![0u64; n];
    dist[s] = 0;
    ways[s] = 1;
    let mut heap = BinaryHeap::new();
    heap.push((Reverse(0u64), s));
    while let Some((Reverse(d), u)) = heap.pop() {
        if d > dist[u] {
            continue;
        }
        for &(v, w) in &adj[u] {
            let nd = d + w;
            if nd < dist[v] {
                dist[v] = nd;
                ways[v] = ways[u];
                heap.push((Reverse(nd), v));
            } else if nd == dist[v] {
                ways[v] = (ways[v] + ways[u]) % MOD;
            }
        }
    }
    (dist, ways)
}
