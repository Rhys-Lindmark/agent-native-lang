use std::io::{self, Read, Write};
use std::collections::BinaryHeap;
use std::cmp::Reverse;

const MOD: u64 = 1_000_000_007;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<i64>().unwrap());

    let n = it.next().unwrap() as usize;
    let m = it.next().unwrap() as usize;

    // adjacency: (to, weight)
    let mut adj: Vec<Vec<(usize, i64)>> = vec![Vec::new(); n + 1];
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

    for (s, t) in queries {
        if s == t {
            out.push_str("0 1\n");
            continue;
        }

        let mut dist: Vec<i64> = vec![i64::MAX; n + 1];
        let mut cnt: Vec<u64> = vec![0; n + 1];
        dist[s] = 0;
        cnt[s] = 1;

        // min-heap: (dist, node)
        let mut heap: BinaryHeap<Reverse<(i64, usize)>> = BinaryHeap::new();
        heap.push(Reverse((0, s)));

        // We use a simple approach: process nodes in order of distance,
        // but multiple edges may require re-pushing. Standard Dijkstra with
        // counting: pop min; if popped dist > current dist, skip; else
        // relax edges. Counts accumulate when equal distance found.
        // To correctly handle counting with parallel edges, we must not
        // skip processing equal-distance neighbors; but since we process
        // each node once popped with its minimal distance, we can accumulate
        // counts into neighbors before they are popped. However, a neighbor
        // may be popped before all its predecessors are processed if it has
        // equal distance to some predecessor... Actually Dijkstra with
        // non-negative weights: when we pop a node, its dist is final. Any
        // other node with equal dist can still contribute to it? No—if a
        // node u has dist d and v has dist d and edge u->v has weight 0, then
        // v could get contributions after being popped. Weights are >= 1,
        // so equal-dist predecessors cannot exist (edge weight >= 1 means
        // dist[u] + w > dist[u], so any predecessor of v has strictly smaller
        // dist than v, unless v == s). Thus when we pop v, all predecessors
        // have already been popped. Good.

        while let Some(Reverse((d, u))) = heap.pop() {
            if d > dist[u] {
                continue;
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

        if dist[t] == i64::MAX {
            out.push_str("-1 0\n");
        } else {
            out.push_str(&format!("{} {}\n", dist[t], cnt[t] % MOD));
        }
    }

    io::stdout().write_all(out.as_bytes()).unwrap();
}
