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

    // adjacency list
    let mut adj: Vec<Vec<(usize, u64)>> = vec![Vec::new(); n + 1];
    for _ in 0..m {
        let u = it.next().unwrap() as usize;
        let v = it.next().unwrap() as usize;
        let w = it.next().unwrap();
        adj[u].push((v, w));
    }

    let q = it.next().unwrap() as usize;
    let mut queries = Vec::with_capacity(q);
    for _ in 0..q {
        let s = it.next().unwrap() as usize;
        let t = it.next().unwrap() as usize;
        queries.push((s, t));
    }

    let mut out = String::new();

    for &(s, t) in &queries {
        // Dijkstra with path counting
        let mut dist = vec![INF; n + 1];
        let mut count = vec![0u64; n + 1];
        let mut visited = vec![false; n + 1];

        dist[s] = 0;
        count[s] = 1;

        // Binary heap of (dist, node) — use Reverse for min-heap
        let mut heap: BinaryHeap<Reverse<(u64, usize)>> = BinaryHeap::new();
        heap.push(Reverse((0, s)));

        while let Some(Reverse((d, u))) = heap.pop() {
            if visited[u] {
                continue;
            }
            if d > dist[u] {
                continue;
            }
            visited[u] = true;

            for &(v, w) in &adj[u] {
                let nd = d.saturating_add(w);
                if nd < dist[v] {
                    dist[v] = nd;
                    count[v] = count[u];
                    heap.push(Reverse((nd, v)));
                } else if nd == dist[v] {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }

        if dist[t] == INF {
            out.push_str("-1 0\n");
        } else {
            out.push_str(&format!("{} {}\n", dist[t], count[t] % MOD));
        }
    }

    io::stdout().write_all(out.as_bytes()).unwrap();
}
