use std::io::{self, Read, Write};
use std::collections::BinaryHeap;
use std::cmp::Reverse;

const MOD: u64 = 1_000_000_007;
const INF: u64 = u64::MAX;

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
    let mut queries: Vec<(usize, usize)> = Vec::with_capacity(q);
    for _ in 0..q {
        let s: usize = it.next().unwrap().parse().unwrap();
        let t: usize = it.next().unwrap().parse().unwrap();
        queries.push((s, t));
    }

    let mut out = String::new();

    // Cache results for repeated source nodes.
    use std::collections::HashMap;
    let mut cache: HashMap<usize, (Vec<u64>, Vec<u64>)> = HashMap::new();

    for (s, t) in queries {
        if !cache.contains_key(&s) {
            let (dist, cnt) = dijkstra(&adj, s, n);
            cache.insert(s, (dist, cnt));
        }
        let (dist, cnt) = cache.get(&s).unwrap();
        if dist[t] == INF {
            out.push_str("-1 0\n");
        } else {
            out.push_str(&format!("{} {}\n", dist[t], cnt[t]));
        }
    }

    io::stdout().write_all(out.as_bytes()).unwrap();
}

fn dijkstra(adj: &Vec<Vec<(usize, u64)>>, src: usize, n: usize) -> (Vec<u64>, Vec<u64>) {
    let mut dist = vec![INF; n + 1];
    let mut cnt = vec![0u64; n + 1];
    let mut heap: BinaryHeap<Reverse<(u64, usize)>> = BinaryHeap::new();

    dist[src] = 0;
    cnt[src] = 1;
    heap.push(Reverse((0, src)));

    while let Some(Reverse((d, u))) = heap.pop() {
        if d > dist[u] {
            continue;
        }
        let cu = cnt[u];
        for &(v, w) in &adj[u] {
            let nd = d + w;
            if nd < dist[v] {
                dist[v] = nd;
                cnt[v] = cu;
                heap.push(Reverse((nd, v)));
            } else if nd == dist[v] {
                cnt[v] = (cnt[v] + cu) % MOD;
            }
        }
    }

    (dist, cnt)
}
