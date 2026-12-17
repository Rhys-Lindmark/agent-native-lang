#![allow(non_snake_case)]
use std::collections::BinaryHeap;
use std::io::{self, Read, Write};

const MOD: i64 = 1000000007;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut tokens = input.split_whitespace().map(|s| s.parse::<i64>().unwrap());
    let N = tokens.next().unwrap() as usize;
    let M = tokens.next().unwrap() as usize;

    let mut adj = vec![vec![]; N];
    for _ in 0..M {
        let u = (tokens.next().unwrap() - 1) as usize;
        let v = (tokens.next().unwrap() - 1) as usize;
        let w = tokens.next().unwrap();
        adj[u].push((v, w));
    }

    let Q = tokens.next().unwrap() as usize;
    let mut queries = vec![];
    for _ in 0..Q {
        let s = (tokens.next().unwrap() - 1) as usize;
        let t = (tokens.next().unwrap() - 1) as usize;
        queries.push((s, t));
    }

    let mut out = String::new();
    for &(s, t) in &queries {
        let (dist, count) = dijkstra(&adj, N, s, t);
        if dist == i64::MAX {
            out.push_str("-1 0\n");
        } else {
            out.push_str(&format!("{} {}\n", dist, count % MOD));
        }
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}

fn dijkstra(adj: &Vec<Vec<(usize, i64)>>, N: usize, s: usize, t: usize) -> (i64, i64) {
    let mut dist = vec![i64::MAX; N];
    let mut count = vec![0; N];
    dist[s] = 0;
    count[s] = 1;

    let mut heap = BinaryHeap::new();
    heap.push((0, s));

    while let Some((d, u)) = heap.pop() {
        if d > dist[u] { continue; }
        if u == t {
            return (dist[u], count[u]);
        }
        for &(v, w) in &adj[u] {
            let new_dist = d + w;
            if new_dist < dist[v] {
                dist[v] = new_dist;
                count[v] = count[u];
                heap.push((-new_dist, v));
            } else if new_dist == dist[v] {
                count[v] = (count[v] + count[u]) % MOD;
            }
        }
    }
    (dist[t], count[t])
}
